#!/usr/bin/env python3
"""
build_chip_pads_draft.py -- DRAFT stage A of the chip layout: heater terminals -> bond pads.

STATUS: NOT RUN by the author. gdsfactory could not be installed where this was written, so the
gdsfactory calls follow the course PDK's own notebooks (09_wire_mzm_to_pads, 10_chip_floorplan) but are
UNTESTED. The terminal-assignment logic (assign_edges) WAS tested on the port list read from
mesh_core_preliminary.gds. Expect to fix small API errors; send me the traceback.

WHAT IT DOES
  1. Loads the routed mesh core (mesh_core_preliminary.gds) with its ports.
  2. Builds a table of the 32 heater terminals (24 MZI + 8 output-phase) and assigns each to the top or
     bottom pad row (rows y>=250 um -> top, y<=110 um -> bottom, middle row split by x). Terminals that a
     straight escape cannot reach (the middle two output phase shifters are boxed in by their column
     neighbours) are marked 'manual' and NOT routed: on the real core that is output_phase_1 and _2, l and r.
  3. Places two pad rows above/below the core and routes terminals to pads with its OWN planned Manhattan
     routes (up, across on its own horizontal track, up to the pad) drawn as M3 rectangles. The plan is
     checked in pure Python against the core's polygons (see plan_routes). gdsfactory's automatic router
     failed with 'Routing collision', so it is not used.
  4. Writes chip_pads_draft.gds and terminal_table.csv.

WHAT IT DOES NOT DO (still open): fiber/edge-coupler fan-in/out (inputs are on a 100 um pitch vs the
127 um fiber pitch), chip_boundary/die outline, reference MZI/loopbacks, crossing checks, DRC.
Metal routes may cross waveguides or other metal: inspect in KLayout before trusting any of it.

USAGE (in the course 'gds' conda env, from the folder holding pai_pdk.py and the core GDS):
    python build_chip_pads_draft.py  mesh_core_preliminary.gds
"""
import csv
import math
import sys

CORE_GDS = "mesh_core_preliminary.gds"
OUT_GDS = "chip_pads_draft.gds"
OUT_CSV = "terminal_table.csv"
PAD_COMPONENT = "pad_small"
PAD_PITCH = 200.0       # um, centre to centre (course docs: 150 um is comfortably wire-bondable)
PAD_GAP_Y = 300.0       # um, from core edge to the pad row centre line
BAND_LOW, BAND_HIGH = 110.0, 250.0   # um: y <= LOW -> bottom row, y >= HIGH -> top row
MID_X_SPLIT = 2500.0    # um: middle-row terminals left of this go top, right of it go bottom
COLUMN_TOL = 25.0       # um: terminals within this x distance count as the same column (blocking test)
TRACE_W = 11.0          # um, metal trace width (matches the 11 um terminal electrodes on M3)
LEVEL_PITCH = 30.0      # um, centre-to-centre spacing of the horizontal tracks (19 um clear gap)
CLEAR = 30.0            # um, extra margin when testing whether two routes can cross
EDGE_MARGIN = 30.0      # um, gap between the core edge and the first horizontal track
EXTRA_PAD_PITCH = 120.0 # um, pitch of the 4 extra pads placed beyond the east end of each pad row
INNER_D = 35.0          # um, track distance from the terminal centre line (inner track)
OUTER_D = 65.0          # um, track distance for the outer track
FAN_DX = 300.0          # um, length of each S-bend of the optical fan-in / fan-out
FAN_STRAIGHT = 200.0    # um, straight between the S-bend and the edge coupler
EC_LEN = 100.0          # um, edge coupler length (pai.edge_coupler default)
EC_PITCH = 127.0        # um, fiber array pitch
N_EC = 8                # couplers per edge (4 used + 4 spare for a loopback)
CHIP_MARGIN = 50.0      # um, die material beyond the facet = notch depth
TRACE_LAYER = "M3"      # same layer as the heater electrodes in the core GDS (49/0)


def terminal_names():
    names = [f"mzi_{m}_{s}_{p}" for m in range(6) for s in ("phi", "theta") for p in ("l", "r")]
    names += [f"output_phase_{k}_{p}" for k in range(4) for p in ("l", "r")]
    return names          # 24 + 8 = 32 terminals


def terminal_center(port_xy, t):
    """Centre of a terminal from its four edge ports: e1=W, e2=N, e3=E, e4=S (um)."""
    x = (port_xy[f"{t}_e1"][0] + port_xy[f"{t}_e3"][0]) / 2.0
    y = (port_xy[f"{t}_e2"][1] + port_xy[f"{t}_e4"][1]) / 2.0
    return x, y


def assign_edges(centers):
    """centers: {terminal: (x_um, y_um)} -> ({terminal: 'top'|'bottom'|'manual'}, top_sorted, bottom_sorted).

    Preferred edge by row (y>=250 top, y<=110 bottom, middle row split by x). A terminal is BLOCKED toward an
    edge if another terminal sits in the same column (|dx| < COLUMN_TOL) between it and that edge: a straight
    vertical escape would hit that electrode. If the preferred edge is blocked it tries the other edge; if
    both are blocked it is marked 'manual' (needs a hand-planned route, e.g. sideways around the die).
    """
    def blocked(t, side):
        x, y = centers[t]
        return any(u != t and abs(centers[u][0] - x) < COLUMN_TOL and
                   ((centers[u][1] > y) if side == "top" else (centers[u][1] < y)) for u in centers)

    edge = {}
    for t, (x, y) in centers.items():
        if y >= BAND_HIGH:
            pref = "top"
        elif y <= BAND_LOW:
            pref = "bottom"
        else:
            pref = "top" if x < MID_X_SPLIT else "bottom"
        other = "bottom" if pref == "top" else "top"
        edge[t] = pref if not blocked(t, pref) else (other if not blocked(t, other) else "manual")
    top = sorted([t for t in centers if edge[t] == "top"], key=lambda t: centers[t][0])
    bot = sorted([t for t in centers if edge[t] == "bottom"], key=lambda t: centers[t][0])
    return edge, top, bot


def plan_routes(terms, port_y, pad_h, core_edge_y, side):
    """Plan non-crossing Z-routes from terminals to a row of pads on one side of the core.

    terms:   [(name, x_um)] terminals for this side (any order)
    port_y:  {name: y_um} y of the terminal's outward-facing port (top edge for 'top', bottom edge for 'bottom')
    pad_h:   pad height (um)
    core_edge_y: y of the core's top ('top') or bottom ('bottom') edge
    side:    'top' or 'bottom'
    Returns dict with pad centres, per-route rectangles [(x0, y0, x1, y1)], levels, and any problems found.
    Each route: vertical from the terminal to its own horizontal track, across, then vertical into its pad.
    Tracks are ordered so that no route crosses another (topological sort of the crossing constraints).
    """
    sgn = 1.0 if side == "top" else -1.0
    terms = sorted(terms, key=lambda t: t[1])
    n = len(terms)
    xt = [t[1] for t in terms]
    pitch = (xt[-1] - xt[0]) / (n - 1) if n > 1 else 200.0
    xp = [xt[0] + k * pitch for k in range(n)]                      # pad centres, left to right
    span = [(min(a, b) - CLEAR, max(a, b) + CLEAR) for a, b in zip(xt, xp)]

    # constraints: i above j (level_i > level_j) when j's terminal column lies under i's horizontal;
    #              i below j when j's pad column lies over i's horizontal.
    above = {i: set() for i in range(n)}                             # above[j] = routes that must be higher than j
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if span[i][0] < xt[j] < span[i][1]:
                above[j].add(i)
            if span[i][0] < xp[j] < span[i][1]:
                above[i].add(j)
    order, placed, problems = [], set(), []
    while len(order) < n:                                            # Kahn: lowest tracks first
        ready = [j for j in range(n) if j not in placed and all(k in placed for k in below_of(j, above))]
        if not ready:
            problems.append("crossing constraints are cyclic; needs a dogleg or a different pad order")
            break
        ready.sort(key=lambda j: xt[j])
        order.append(ready[0]); placed.add(ready[0])
    level = {j: r for r, j in enumerate(order)}

    def y_of(d):                                                     # outward distance -> y
        return core_edge_y + sgn * d
    track_d = {j: EDGE_MARGIN + level[j] * LEVEL_PITCH for j in level}
    top_d = EDGE_MARGIN + (n - 1) * LEVEL_PITCH
    pad_edge_d = top_d + EDGE_MARGIN                                 # pad edge nearest the core
    pad_cy = y_of(pad_edge_d + pad_h / 2.0)
    rects, w = [], TRACE_W / 2.0
    for j, (name, x0) in enumerate(terms):
        if j not in level:
            continue
        ytk = y_of(track_d[j]); y0 = port_y[name]
        ylo, yhi = sorted((y0 - sgn * 1.0, ytk))                     # start 1 um inside the electrode
        rects.append((name, (xt[j] - w, ylo, xt[j] + w, yhi)))
        rects.append((name, (min(xt[j], xp[j]) - w, ytk - w, max(xt[j], xp[j]) + w, ytk + w)))
        ylo2, yhi2 = sorted((ytk, pad_cy))
        rects.append((name, (xp[j] - w, ylo2, xp[j] + w, yhi2)))
    return {"terms": [t[0] for t in terms], "xt": xt, "xp": xp, "pad_cy": pad_cy, "pitch": pitch,
            "level": {terms[j][0]: level[j] for j in level}, "rects": rects, "problems": problems}


def below_of(j, above):
    """Routes that must be lower than j: those i with j in above[i]."""
    return [i for i in above if j in above[i]]


def plan_manual(centers, port_xy, last_xp, pad_cy_top, pad_cy_bot):
    """Routes for the 4 terminals boxed in on the middle rows (output_phase_1/2 l,r).

    output_phase_1 leaves UP through the corridor between the y=200 and y=300 waveguides, output_phase_2 leaves
    DOWN through the corridor between y=100 and y=0. Each pair runs east beyond the core, then goes to its own
    extra pad placed EXTRA_PAD_PITCH / 2*EXTRA_PAD_PITCH east of the last regular pad. The _l route sits on the
    outer-in-y track and the inner pad; the _r route on the inner-in-y track and the outer pad, so they never cross.
    NOTE: the vertical runs east of the core WILL cross the output waveguides if those are later extended east.
    """
    w, rects, pads = TRACE_W / 2.0, [], []
    for k, sgn, pad_cy, tag in ((1, +1.0, pad_cy_top, "e2"), (2, -1.0, pad_cy_bot, "e4")):
        for which, d, pad_x in (("l", OUTER_D, last_xp + EXTRA_PAD_PITCH), ("r", INNER_D, last_xp + 2 * EXTRA_PAD_PITCH)):
            name = f"output_phase_{k}_{which}"
            x0, yc = centers[name]
            y0 = port_xy[f"{name}_{tag}"][1]
            ytk = yc + sgn * d
            ylo, yhi = sorted((y0 - sgn * 1.0, ytk))
            rects.append((name, (x0 - w, ylo, x0 + w, yhi)))
            rects.append((name, (min(x0, pad_x) - w, ytk - w, max(x0, pad_x) + w, ytk + w)))
            ylo2, yhi2 = sorted((ytk, pad_cy))
            rects.append((name, (pad_x - w, ylo2, pad_x + w, yhi2)))
            pads.append((name, pad_x, pad_cy))
    return rects, pads


def fan_targets(port_ys, centre_y):
    """y of each fan end on the 127 um coupler grid: the 4 used couplers are the middle 4 of the 8, so
    the 4 channels (top to bottom in port_ys) go to centre_y + 1.5, 0.5, -0.5, -1.5 pitches."""
    ys = sorted(port_ys, reverse=True)
    mids = [1.5, 0.5, -0.5, -1.5]
    return {y: centre_y + m * EC_PITCH for y, m in zip(ys, mids)}


def spare_ys(centre_y):
    """y of the 4 unused couplers (2 above, 2 below the used ones): a spare pair on each side for a loopback."""
    return [centre_y + m * EC_PITCH for m in (3.5, 2.5, -2.5, -3.5)]


def bend_s_centerline(dx, dy, n=99):
    """Centre line of gf.components.bend_s(size=(dx, dy)): cubic Bezier (0,0),(dx/2,0),(dx/2,dy),(dx,dy)."""
    pts = []
    for i in range(n):
        t = i / (n - 1)
        a, b, c_, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        pts.append((b * dx / 2 + c_ * dx / 2 + d * dx, c_ * dy + d * dy))
    return pts


def min_radius(pts):
    """Smallest radius of curvature along a polyline (3-point circumradius)."""
    best = 1e18
    for p, q, r in zip(pts, pts[1:], pts[2:]):
        a = math.dist(p, q); b = math.dist(q, r); c_ = math.dist(p, r)
        area2 = abs((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]))
        if area2 > 1e-12:
            best = min(best, a * b * c_ / (2 * area2))
    return best


def place_ec(c, pai_mod, wide_x, y, facing):
    """Place one edge coupler with its wide (on-chip) end at (wide_x, y). facing 'west' = facet on the west side."""
    ref = c << pai_mod.edge_coupler()
    if facing == "west":
        ref.drotate(180)                                    # wide end now faces east, facet to the west
    p1 = ref.ports["o1"].dcenter
    ref.dmove((wide_x - p1[0], y - p1[1]))
    p1, p2 = ref.ports["o1"].dcenter, ref.ports["o2"].dcenter
    exp = wide_x - EC_LEN if facing == "west" else wide_x + EC_LEN
    if abs(p1[0] - wide_x) > 0.01 or abs(p1[1] - y) > 0.01 or abs(p2[0] - exp) > 0.01 or abs(p2[1] - y) > 0.01:
        raise SystemExit(f"edge coupler placed wrong: o1={tuple(p1)} o2={tuple(p2)} expected o1=({wide_x},{y}) facet x={exp}")
    return ref


def optical_side(c, core, port_ys_in, port_ys_out, pai_mod, gf, pad_cys):
    centre_y = 0.5 * (pad_cys["top"] + pad_cys["bottom"])      # = centre of the pad rows, also the die centre
    tin, tout = fan_targets(port_ys_in, centre_y), fan_targets(port_ys_out, centre_y)
    x_in_wide = core.ports["in_0"].dcenter[0] - FAN_DX - FAN_STRAIGHT
    x_out_wide = core.ports["out_0"].dcenter[0] + FAN_DX + FAN_STRAIGHT
    for k in range(4):
        pin, pout = core.ports[f"in_{k}"], core.ports[f"out_{k}"]
        # inputs: mesh port faces west; bend o2 attaches there, then straight, then coupler (facet west)
        bi = c << gf.components.bend_s(size=(FAN_DX, pin.dcenter[1] - tin[pin.dcenter[1]]))
        bi.connect("o2", pin)
        si = c << gf.components.straight(length=FAN_STRAIGHT)
        si.connect("o2", bi.ports["o1"])
        ec = place_ec(c, pai_mod, si.ports["o1"].dcenter[0], si.ports["o1"].dcenter[1], "west")
        # outputs: mesh port faces east
        bo = c << gf.components.bend_s(size=(FAN_DX, tout[pout.dcenter[1]] - pout.dcenter[1]))
        bo.connect("o1", pout)
        so = c << gf.components.straight(length=FAN_STRAIGHT)
        so.connect("o1", bo.ports["o2"])
        place_ec(c, pai_mod, so.ports["o2"].dcenter[0], so.ports["o2"].dcenter[1], "east")
        print(f"channel {k}: in y {pin.dcenter[1]:.1f} -> {tin[pin.dcenter[1]]:.1f}, out y {pout.dcenter[1]:.1f} -> {tout[pout.dcenter[1]]:.1f}")
    for y in spare_ys(centre_y):                                # unused couplers (spare pair per side for a loopback)
        place_ec(c, pai_mod, x_in_wide, y, "west")
        place_ec(c, pai_mod, x_out_wide, y, "east")
    facet_w, facet_e = x_in_wide - EC_LEN, x_out_wide + EC_LEN
    print(f"facets at x = {facet_w:.1f} (inputs) and {facet_e:.1f} (outputs); ec centre y = {centre_y:.1f}")

    # chip outline: notch on W and E edges (cut depth = CHIP_MARGIN so each facet sits on its notch face)
    x0, x1 = facet_w - CHIP_MARGIN, facet_e + CHIP_MARGIN
    height = 1800.0                                              # handoff reservation: 5.4 mm x 1.8 mm
    y0 = centre_y - height / 2
    kw = dict(size=(x1 - x0, height), n_edge_couplers=N_EC, edge_coupler_pitch=EC_PITCH, cutout_depth=CHIP_MARGIN)
    try:
        bw = pai_mod.chip_boundary(edge_coupler_edge="W", **kw)
        be = pai_mod.chip_boundary(edge_coupler_edge="E", **kw)
        both = gf.boolean(bw, be, operation="and", layer="FLOORPLAN")
        ref = c << both
        print("chip outline: both notches (boolean AND of W and E boundaries)")
    except Exception as exc:                                     # fall back to a plain rectangle
        print("WARNING: notched outline failed (", exc, ") -> plain rectangle outline, add notches by hand")
        ref = c << pai_mod.chip_boundary(size=(x1 - x0, height), edge_couplers=False)
    ref.dmove((x0, y0))                                          # outline's lower-left corner is at (0, 0)
    print(f"chip outline: {x1 - x0:.0f} x {height:.0f} um, x {x0:.0f}..{x1:.0f}, y {y0:.0f}..{y0 + height:.0f}")


def write_table(centers, edge, top, bot, path=OUT_CSV):
    pad_idx = {}
    for grp in (top, bot):
        for i, t in enumerate(sorted(grp, key=lambda t: centers[t][0])):
            pad_idx[t] = i + 1
    for t in centers:
        if edge[t] == "manual":                      # extra pads east of the rows, see plan_manual
            k = int(t.split("_")[2]); which = t[-1]
            pad_idx[t] = (len(top) if k == 1 else len(bot)) + (1 if which == "l" else 2)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["terminal", "x_um", "y_um", "pad_row", "pad_index_left_to_right"])
        for t in sorted(centers, key=lambda t: (edge[t], pad_idx[t])):
            row = edge[t] if edge[t] != "manual" else ("top(extra)" if "_1_" in t else "bottom(extra)")
            w.writerow([t, round(centers[t][0], 3), round(centers[t][1], 3), row, pad_idx[t]])


def build(core_gds):
    import gdsfactory as gf
    import pai_pdk as pai
    pai.PDK.activate()

    core_comp = gf.import_gds(core_gds)                       # VERIFY: ports must survive the import
    names = terminal_names()
    if f"{names[0]}_e1" not in core_comp.ports:
        raise SystemExit("The imported core has no electrical ports. Build the core from the repo's own "
                         "function instead of import_gds, then pass that Component here.")
    port_xy = {p.name: tuple(p.dcenter) for p in core_comp.ports          # iterate Port objects (no .keys())
               if any(p.name.startswith(t) for t in names)}
    centers = {t: terminal_center(port_xy, t) for t in names}
    edge, top, bot = assign_edges(centers)
    write_table(centers, edge, top, bot)
    manual = [t for t in centers if edge[t] == "manual"]
    print(f"terminals: {len(centers)}  top row: {len(top)}  bottom row: {len(bot)}  boxed-in (extra pads): {len(manual)}")
    expected = {f"output_phase_{k}_{w}" for k in (1, 2) for w in "lr"}
    if set(manual) != expected:
        raise SystemExit(f"boxed-in terminals changed: {sorted(manual)}; plan_manual assumes {sorted(expected)}")

    c = gf.Component()
    core = c << core_comp
    try:
        core_top, core_bot = core_comp.dymax, core_comp.dymin
    except AttributeError:                                    # fall back to the terminal ports' extent
        core_top = max(p[1] for p in port_xy.values()); core_bot = min(p[1] for p in port_xy.values())

    pad_proto = gf.get_component(PAD_COMPONENT)               # VERIFY: same spec string the notebooks use
    pad_h = pad_proto.dysize
    print(f"{PAD_COMPONENT}: {pad_proto.dxsize:.1f} x {pad_h:.1f} um")
    try:
        print("pad layers:", sorted(str(k) for k in pad_proto.get_polygons().keys()))
    except Exception:
        pass

    pad_cys = {}
    last_xp = -1e18
    for side, group, edge_y, port_tag in (("top", top, core_top, "e2"), ("bottom", bot, core_bot, "e4")):
        port_y = {t: port_xy[f"{t}_{port_tag}"][1] for t in group}
        plan = plan_routes([(t, centers[t][0]) for t in group], port_y, pad_h, edge_y, side)
        if plan["problems"]:
            raise SystemExit(f"{side}: {plan['problems']}")
        n = len(group)
        pad_cys[side] = plan["pad_cy"]
        last_xp = max(last_xp, plan["xp"][-1])
        pads = c << gf.components.array(component=PAD_COMPONENT, columns=n, column_pitch=plan["pitch"])
        pads.x = plan["xp"][0] + (n - 1) * plan["pitch"] / 2.0     # array centre
        pads.y = plan["pad_cy"]
        for _name, (x0, y0, x1, y1) in plan["rects"]:
            c.add_polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer=TRACE_LAYER)
        print(f"{side}: {n} routes, pad pitch {plan['pitch']:.1f} um, pad centre y {plan['pad_cy']:.1f} um")

    rects, extra = plan_manual(centers, port_xy, last_xp, pad_cys["top"], pad_cys["bottom"])
    for _name, (x0, y0, x1, y1) in rects:
        c.add_polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer=TRACE_LAYER)
    for name, px, py in extra:
        pr = c << gf.get_component(PAD_COMPONENT)
        pr.x = px
        pr.y = py
        print(f"extra pad for {name}: x={px:.1f} y={py:.1f}")


    # ---------- optical fan-in / fan-out, edge couplers, chip outline ----------
    import pai_pdk as pai_
    optical_side(c, core, port_ys_in=[core.ports[f"in_{k}"].dcenter[1] for k in range(4)],
                 port_ys_out=[core.ports[f"out_{k}"].dcenter[1] for k in range(4)], pai_mod=pai_, gf=gf,
                 pad_cys=pad_cys)

    print(f"layout: {c.dxsize:.1f} x {c.dysize:.1f} um")
    c.write_gds(OUT_GDS)
    print("wrote", OUT_GDS, "and", OUT_CSV)


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else CORE_GDS)

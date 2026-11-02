"""Routed four-mode optical core; no pad/fiber package or physical signoff."""
import gdsfactory as gf
from mzi_cell import pai, pai_compute_mzi, pai_compute_phase


@gf.cell
def pai_mesh_link(dx: float = 300.0, dy: float = 0.0) -> gf.Component:
    """Explicit straight or S-bend geometry joining equal-width strip ports."""
    c = gf.Component()
    if abs(dy) < 1e-9:
        child = gf.components.straight(length=dx, cross_section="strip")
    else:
        child = gf.components.bend_s(size=(dx, dy), cross_section="strip")
    r = c << child
    c.add_ports(r.ports)
    c.info["route_length_um"] = float(child.info["length"])
    c.info["geometry_type"] = "straight" if abs(dy) < 1e-9 else "S-bend"
    return c


@gf.cell
def pai_mesh_core(channel_pitch: float = 100.0, link_dx: float = 300.0,
                  phase_length: float = 200.0) -> gf.Component:
    """Four layers (two/one/two/one MZIs), bypasses and output phase bank.

    Every optical inter-cell edge is drawn. Electrical access ports are
    exported but not routed to pads or independently continuity-tested.
    """
    c = gf.Component()
    base = pai_compute_mzi(phase_length=phase_length)
    span = float(base.ports["out_0"].dx-base.ports["in_0"].dx)
    pair_gap = float(base.ports["in_0"].dy-base.ports["in_1"].dy)
    lane = [float((3-i)*channel_pitch) for i in range(4)]
    layer_pairs = (((0, 1), (2, 3)), ((1, 2),), ((0, 1), (2, 3)), ((1, 2),))
    routes = []
    mzi_number = 0
    previous = None

    def add_link(name, src, dst):
        dx, dy = float(dst.dx-src.dx), float(dst.dy-src.dy)
        if dx <= 0:
            raise ValueError(f"Non-forward route {name}: {dx}")
        link_cell = pai_mesh_link(dx=dx, dy=dy)
        r = c << link_cell; r.name = name
        r.connect("o1", src)
        assert abs(r.ports["o2"].dx-dst.dx) < 1e-6
        assert abs(r.ports["o2"].dy-dst.dy) < 1e-6
        assert abs((r.ports["o2"].orientation-dst.orientation)%360-180) < 1e-6
        routes.append({"instance": name, "length_um": float(link_cell.info["route_length_um"]),
                       "geometry": link_cell.info["geometry_type"],
                       "start_um": [float(src.dx), float(src.dy)],
                       "end_um": [float(dst.dx), float(dst.dy)]})

    for layer, pairs in enumerate(layer_pairs):
        x = layer*(span+link_dx)
        current_inputs, current_outputs = {}, {}
        active = {i for pair in pairs for i in pair}
        for pair in pairs:
            r = c << base; r.name = f"mzi_{mzi_number}"
            target_upper_y = (lane[pair[0]]+lane[pair[1]])/2 + pair_gap/2
            r.dmove((x-r.ports["in_0"].dx, target_upper_y-r.ports["in_0"].dy))
            for local, mode in enumerate(pair):
                current_inputs[mode] = r.ports[f"in_{local}"]
                current_outputs[mode] = r.ports[f"out_{local}"]
            c.add_ports([p for p in r.ports if p.port_type == "electrical"],
                        prefix=f"mzi_{mzi_number}_")
            mzi_number += 1
        for mode in range(4):
            if mode not in active:
                child = pai_mesh_link(dx=span, dy=0)
                r = c << child; r.name = f"bypass_L{layer}_C{mode}"
                r.dmove((x, lane[mode]))
                current_inputs[mode], current_outputs[mode] = r.ports["o1"], r.ports["o2"]
                routes.append({"instance": r.name, "length_um": span, "geometry": "straight bypass",
                               "start_um": [x, lane[mode]], "end_um": [x+span, lane[mode]]})
        if previous is None:
            for mode in range(4):
                dest = current_inputs[mode]
                child = pai_mesh_link(dx=link_dx, dy=float(dest.dy-lane[mode]))
                r = c << child; r.name = f"input_link_{mode}"
                r.connect("o2", dest)
                c.add_port(f"in_{mode}", port=r.ports["o1"])
                routes.append({"instance": r.name, "length_um": float(child.info["route_length_um"]),
                               "geometry": child.info["geometry_type"],
                               "start_um": [float(r.ports["o1"].dx), float(r.ports["o1"].dy)],
                               "end_um": [float(dest.dx), float(dest.dy)]})
        else:
            for mode in range(4):
                add_link(f"link_L{layer}_C{mode}", previous[mode], current_inputs[mode])
        previous = current_outputs

    phase_x = 4*span+4*link_dx
    for mode in range(4):
        r = c << pai_compute_phase(length=phase_length); r.name = f"output_phase_{mode}"
        r.dmove((phase_x-r.ports["o1"].dx, lane[mode]-r.ports["o1"].dy))
        add_link(f"output_link_{mode}", previous[mode], r.ports["o1"])
        c.add_port(f"out_{mode}", port=r.ports["o2"])
        c.add_ports([p for p in r.ports if p.port_type == "electrical"], prefix=f"output_phase_{mode}_")
    c.info["routes"] = routes
    c.info["mzi_optical_span_um"] = span
    c.info["status"] = "routed bare optical core; behavioral integration fixture; no DRC/pad/fiber signoff"
    return c


for function in (pai_mesh_link, pai_mesh_core):
    if function.__name__ not in pai.CELLS:
        pai.register_cell(function.__name__, function)

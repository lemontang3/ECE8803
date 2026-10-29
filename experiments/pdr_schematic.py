"""Create PDR teaching/reference diagrams and a dimensioned placement concept.

Run from repository root: .venv/bin/python experiments/pdr_schematic.py
No routing, DRC, fabrication qualification or optical extraction is performed.
Measured component envelopes came from the local course-PDK build described
in GEOMETRY below; remaining distances are explicit planning reserves.
"""
from pathlib import Path
import hashlib
import json
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/pdr_schematic"
BLUE = "#176B91"
INK = "#17324D"
ORANGE = "#AE5A21"
GRAY = "#52606D"
LIGHT = "#EAF2F6"

GEOMETRY = {
    "source": "layout/mzi_cell.py: pai_compute_mzi and pai_compute_phase; pai.pad",
    "measurement_date": "2026-10-29",
    "source_sha256": "1c20773774d553ca8d4c1eed09c3bcc77350df337cbc9295dfce2c8859565770",
    "environment": {"python": "3.12.13", "gdsfactory": "9.51.0", "gplugins": "2.1.5", "sax": "0.18.2"},
    "mzi_bbox_um": [-255.9, -14.882, 360.0, 20.868],
    "mzi_size_um": [615.9, 35.75],
    "mzi_optical_ports_um": {
        "in_0": [-240.0, 15.368], "in_1": [-240.0, -14.632],
        "out_0": [360.0, 15.368], "out_1": [360.0, -14.632]},
    "phase_bbox_um": [-15.9, -5.5, 215.9, 5.5],
    "phase_size_um": [231.8, 11.0],
    "pad_size_um": [80.0, 80.0],
    "mzi_optical_span_um": 600.0,
    "mode_pitch_um": 30.0,
}


def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "text.color": INK, "axes.labelcolor": INK,
                         "axes.titleweight": "bold", "savefig.facecolor": "white"})


def box(ax, x, y, w, h, text, fc=LIGHT, ec=BLUE, fontsize=10):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=1.4, zorder=3))
    ax.text(x+w/2, y+h/2, text, ha="center", va="center", fontsize=fontsize, zorder=4)


def arrow(ax, a, b, color=BLUE, dashed=False, style="-|>", lw=1.7):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=12,
                                color=color, linewidth=lw,
                                linestyle="--" if dashed else "-"))


def finish(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=180, bbox_inches="tight")
    svg_path = OUT / f"{name}.svg"
    fig.savefig(svg_path, bbox_inches="tight")
    svg_path.write_text("\n".join(line.rstrip() for line in svg_path.read_text().splitlines())+"\n")
    plt.close(fig)


def system_diagram():
    fig, ax = plt.subplots(figsize=(13.8, 6.2))
    ax.set(xlim=(0, 14), ylim=(0, 6.2)); ax.axis("off")
    ax.set_title("System boundary: four coherent inputs, four coherent outputs, 16 controls", pad=15)
    box(ax, .15, 3.0, 1.7, 1.1, "Shared coherent\nlaser source")
    box(ax, 2.5, 3.0, 2.0, 1.1, "External encoder\n4 complex amplitudes", fontsize=9)
    ax.add_patch(Rectangle((5.35, 2.55), 3.1, 2.0, facecolor="none", edgecolor=INK,
                           linewidth=1.7, linestyle="--"))
    ax.text(6.9, 4.72, "DESIGNED PHOTONIC DIE", ha="center", fontsize=10, weight="bold")
    box(ax, 5.7, 3.0, 2.4, 1.1, "4×4 unitary PIC\n6 MZIs + 4 output phases", fontsize=9)
    box(ax, 9.2, 3.0, 2.5, 1.1, "External coherent receiver\n4 parallel I/Q channels", fontsize=9)
    box(ax, 9.1, .55, 3.7, 1.0, "External controller\nCalibration and numerical processing\nInference readout", fontsize=9)
    box(ax, 4.1, 5.05, 3.1, .65, "Shared reference\nLocal oscillator", fc="white", fontsize=10)
    arrow(ax, (1.85, 3.55), (2.5, 3.55))
    for j in range(4):
        yy = 3.23 + .2*j
        arrow(ax, (4.5, yy), (5.7, yy), lw=1.2)
        arrow(ax, (8.1, yy), (9.2, yy), lw=1.2)
    ax.text(5.1, 2.78, "4 optical\ninputs", ha="center", fontsize=9)
    ax.text(8.65, 2.78, "4 optical\noutputs", ha="center", fontsize=9)
    ax.plot([1.0, 1.0, 4.1], [4.1, 5.375, 5.375], color=BLUE, lw=1.7)
    arrow(ax, (3.8, 5.375), (4.1, 5.375))
    ax.plot([7.2, 10.45], [5.375, 5.375], color=BLUE, lw=1.7)
    arrow(ax, (10.45, 5.375), (10.45, 4.1))
    arrow(ax, (10.45, 3.0), (10.45, 1.55), color=ORANGE)
    ax.text(10.65, 2.25, "4 complex outputs\nper applied probe", va="center", fontsize=9)
    ax.plot([9.1, 6.9], [1.05, 1.05], color=ORANGE, ls="--", lw=1.7)
    arrow(ax, (6.9, 1.05), (6.9, 3.0), color=ORANGE, dashed=True)
    ax.text(7.0, 1.82, "16 abstract phase commands\nPhysical heater mapping pending", fontsize=9, va="center")
    ax.plot([9.1, 3.5, 3.5], [.78, .78, 2.05], color=ORANGE, ls="--", lw=1.2)
    arrow(ax, (3.5, 2.05), (3.5, 3.0), color=ORANGE, dashed=True)
    ax.text(3.35, 2.18, "Known probe\nsettings", ha="right", fontsize=9)
    fig.text(.5, .025, "Behavioral external interfaces: stable shared phase reference and ideal parallel readout assumed. Receiver hardware is not implemented.", ha="center", fontsize=9)
    fig.subplots_adjust(bottom=.10, top=.90)
    finish(fig, "full_system")


def hierarchy_diagram():
    fig = plt.figure(figsize=(13.8, 7.6))
    ax = fig.add_axes([.06, .48, .90, .42]); ax.set(xlim=(0, 13.0), ylim=(-.7, 4.1)); ax.axis("off")
    fig.suptitle("Six-MZI rectangular mesh and its two-control building block", fontsize=15, weight="bold", y=.97)
    yy = [3.0, 2.1, 1.2, .3]
    xx = [2.1, 4.5, 6.9, 9.3]
    layers = [[(0, 1, 0), (2, 3, 1)], [(1, 2, 2)], [(0, 1, 3), (2, 3, 4)], [(1, 2, 5)]]
    for ch, y in enumerate(yy):
        ax.plot([.6, 12.1], [y, y], color=BLUE, lw=1.6)
        arrow(ax, (12.05, y), (12.45, y))
        ax.text(.45, y, f"x{ch}", ha="right", va="center", fontsize=11)
        ax.text(12.55, y, f"y{ch}", ha="left", va="center", fontsize=11)
    for layer, x in enumerate(xx):
        ax.text(x, 3.8, f"Layer {layer+1}", ha="center", fontsize=10, weight="bold")
        for hi, lo, index in layers[layer]:
            bot, top = yy[lo]-.16, yy[hi]+.16
            box(ax, x-.62, bot, 1.24, top-bot, f"MZI {index}\nθ{index}, φ{index}", fontsize=10)
    for ch, y in enumerate(yy):
        box(ax, 10.8, y-.2, .62, .4, f"ψ{ch}", fc="#FAEFE8", ec=ORANGE, fontsize=11)
    ax.text(6.0, -.45, "12 MZI phase controls + 4 boundary phase controls = 16 independently commanded phases", ha="center", fontsize=10)

    b = fig.add_axes([.10, .10, .82, .30]); b.set(xlim=(0, 12), ylim=(0, 2.65)); b.axis("off")
    b.text(6, 2.4, "Expanded MZI: φ on input arm before C₁; θ on internal arm between couplers", ha="center", fontsize=11, weight="bold")
    for y in [1.55, .55]:
        b.plot([.65, 11.3], [y, y], color=BLUE, lw=1.7)
        arrow(b, (11.15, y), (11.55, y))
    box(b, 1.7, 1.31, 1.0, .48, "φ", fc="#FAEFE8", ec=ORANGE, fontsize=12)
    box(b, 3.7, .32, 1.0, 1.46, "C₁", fontsize=12)
    box(b, 6.0, 1.31, 1.0, .48, "θ", fc="#FAEFE8", ec=ORANGE, fontsize=12)
    box(b, 8.8, .32, 1.0, 1.46, "C₂", fontsize=12)
    b.text(.5, 1.55, "in₀", ha="right", va="center"); b.text(.5, .55, "in₁", ha="right", va="center")
    b.text(11.65, 1.55, "out₀", va="center"); b.text(11.65, .55, "out₁", va="center")
    b.text(6, -.02, r"$M(\theta,\phi)=C_2\,\mathrm{diag}(e^{i\theta},1)\,C_1\,\mathrm{diag}(e^{i\phi},1)$"+"     |     Column vectors; rightmost factor acts first", ha="center", fontsize=10)
    fig.text(.5, .025, "Logical schematic, not routed geometry. Each MZI has four optical ports and two heater terminal pairs; boundary phases add four more pairs.", ha="center", fontsize=9)
    finish(fig, "hierarchical_schematic")


def placement_data():
    cell_w, cell_h = GEOMETRY["mzi_size_um"]
    phase_w, phase_h = GEOMETRY["phase_size_um"]
    x_first = 500.0
    layer_clearance = 150.0
    xs = [x_first+j*(cell_w+layer_clearance) for j in range(4)]
    channels = [1100.0, 1070.0, 1040.0, 1010.0]
    phase_x = xs[-1]+cell_w+layer_clearance
    width = math.ceil((phase_x+phase_w+500.0+100.0)/50.0)*50.0
    optical_core_y = [1290.0-127*j for j in range(4)]
    height = math.ceil((max(optical_core_y)+120.0+80.0+100.0)/50.0)*50.0
    cells = []
    for layer, members in enumerate([[(0, 1, 0), (2, 3, 1)], [(1, 2, 2)], [(0, 1, 3), (2, 3, 4)], [(1, 2, 5)]]):
        for hi, lo, index in members:
            # Local top optical port is 30.25 µm above bbox bottom.
            bottom = channels[hi] - (15.368 - (-14.882))
            cells.append({"name":f"M{index}","layer":layer,"channels":[hi,lo],
                          "bbox_um":[xs[layer],bottom,xs[layer]+cell_w,bottom+cell_h]})
    controls=[]
    for j in range(6):
        for offset,role in enumerate(["theta","phi"]):
            index=2*j+offset
            controls.append({"id":f"{role}_{j}","command_index":index,
                             "instance":f"M{j}.{role}","terminal_A_pad":f"N{index+1:02d}",
                             "terminal_B_pad":f"S{index+1:02d}","status":"planned; not electrically routed"})
    for j in range(4):
        index=12+j
        controls.append({"id":f"psi_{j}","command_index":index,
                         "instance":f"output_phase_{j}","terminal_A_pad":f"N{index+1:02d}",
                         "terminal_B_pad":f"S{index+1:02d}","status":"planned; not electrically routed"})
    for j,role in enumerate(["theta","phi"]):
        controls.append({"id":f"reference_{role}","command_index":None,
                         "instance":f"REF.{role}","terminal_A_pad":f"N{17+j}",
                         "terminal_B_pad":f"S{17+j}","status":"separate reference control; not electrically routed"})
    return {"status":"PLACEMENT/ROUTING CONCEPT ONLY; not routed, DRC checked, or final GDS",
            "geometry":GEOMETRY,
            "planning_assumptions_um":{"west_core_bbox_reserve":x_first,"interlayer_bbox_clearance":layer_clearance,
                "east_optical_fanout_reserve":500,"outer_edge_margin":100,"pad_pitch":150,
                "optical_landing_pitch":127,"top_landing_to_pad_reserve":120,"die_rounding_grid":50},
            "die_estimate_um":[width,height],"die_estimate_mm2":width*height/1e6,
            "die_width_derivation":"ceil50(500 + 4*615.9 + 3*150 + 150 + 231.8 + 500 + 100)",
            "die_height_derivation":"ceil50(1290 + 120 + 80 + 100)",
            "core_channel_y_um":channels,"core_cells":cells,"phase_bbox_x_um":phase_x,
            "core_optical_landing_y_um":optical_core_y,
            "reference_mzi_bbox_um":[500,619.75,500+cell_w,619.75+cell_h],
            "pad_count":36,"pad_terminals":"18 heater terminal-A pads north; 18 independent terminal-B pads south",
            "planned_control_pad_map":controls,
            "optical_interface_count":14,"interface_breakdown":{"core":8,"reference_mzi":4,"loopback":2},
            "not_verified":["Actual fiber-coupler envelope and placement", "optical/electrical routing feasibility",
                "route lengths, crossings, bend clearance, optical response", "heater crosstalk or spacing sufficiency",
                "pad probe/bond pitch suitability", "DRC or manufacturability"]}


def floorplan_diagram(data):
    width, height = data["die_estimate_um"]
    fig, ax = plt.subplots(figsize=(15, 7.6))
    ax.set_aspect("equal"); ax.set_xlim(-180, width+180); ax.set_ylim(-170, height+200)
    ax.axis("off")
    ax.set_title(f"Dimensioned preliminary placement concept — {width/1000:.2f} × {height/1000:.2f} mm ({data['die_estimate_mm2']:.2f} mm²)", pad=18)
    ax.add_patch(Rectangle((0,0),width,height,fc="white",ec=INK,lw=1.8))
    # The routing corridor is a reservation, not physical waveguide or metal.
    ax.add_patch(Rectangle((420,850),width-840,440,fc="#F7F9FB",ec="#AAB8C2",ls="--",lw=.8))
    ax.text(width/2,1245,"CORE + OPTICAL FANOUT RESERVATION",ha="center",fontsize=9,color=GRAY)
    ys = data["core_channel_y_um"]
    for y in ys: ax.plot([515.9,data["phase_bbox_x_um"]+215.9],[y,y],color=BLUE,lw=.9,ls="--",zorder=1)
    for c in data["core_cells"]:
        x,y,x2,y2 = c["bbox_um"]
        box(ax,x,y,x2-x,y2-y,c["name"],fontsize=8)
    for ch,y in enumerate(ys):
        ax.add_patch(Rectangle((data["phase_bbox_x_um"],y-5.5),231.8,11,fc="#FAEFE8",ec=ORANGE,lw=1.1))
    ax.text(data["phase_bbox_x_um"]+116,1150,"4 output\nphase shifters",ha="center",fontsize=9)
    for layer in range(4):
        x=500+layer*(615.9+150)
        ax.text(x+615.9/2,1175,f"Layer {layer+1}",ha="center",fontsize=9)
    # Four core landings on each edge, plus two reference landings per side.
    for side in ["west","east"]:
        x=80 if side=="west" else width-80
        for ch,y in enumerate(data["core_optical_landing_y_um"]):
            ax.plot(x,y,"o",color=BLUE,ms=4)
            target_x = 515.9 if side=="west" else data["phase_bbox_x_um"]+215.9
            ax.plot([x,target_x],[y,ys[ch]],color=BLUE,lw=.8,ls="--")
            ax.text(x+(35 if side=="west" else -35),y+24,
                    f"{'IN' if side=='west' else 'OUT'} {ch}",ha="left" if side=="west" else "right",fontsize=7)
        for k,y in enumerate([655,528]):
            ax.plot(x,y,"o",color=BLUE,ms=4)
            ref_x=515.9 if side=="west" else 1115.9
            ax.plot([x,ref_x],[y,650-30*k],color=BLUE,lw=.8,ls="--")
            ax.text(x+(35 if side=="west" else -35),y+22,f"REF {k}",ha="left" if side=="west" else "right",fontsize=7)
    x,y,x2,y2=data["reference_mzi_bbox_um"]
    box(ax,x,y,x2-x,y2-y,"REF",fontsize=8)
    ax.text((x+x2)/2,710,"Standalone 2-control MZI",ha="center",fontsize=9)
    # Illustrative U-shaped loopback only. Rounded/bend-constrained routing is pending.
    for k,y in enumerate([300,173]):
        ax.plot(80,y,"o",color=BLUE,ms=4)
        ax.text(115,y+20,f"LOOP {k}",fontsize=7)
    ax.plot([80,700,700,80],[300,300,173,173],color=BLUE,lw=.8,ls="--")
    ax.text(415,350,"Loopback reservation",ha="center",fontsize=9)
    pad_span=17*150+80; pad_x0=(width-pad_span)/2
    for row,y in [("north",height-180),("south",100)]:
        for i in range(18):
            px=pad_x0+150*i
            ax.add_patch(Rectangle((px,y),80,80,fc="#FAEFE8",ec=ORANGE,lw=.8))
        label="18 heater terminals — north pad row" if row=="north" else "18 independent returns — south pad row"
        ax.text(width/2,y+115 if row=="north" else y-50,label,ha="center",fontsize=9,color=ORANGE)
    ax.text(2700,755,"Electrical routing corridors reserved\nConnections and crossing strategy still to be routed",ha="center",fontsize=9,color=GRAY)
    ax.text(2700,380,"36 pads = 16 core heaters + 2 reference heaters, two terminals each\n14 optical interfaces = 8 core + 4 reference + 2 loopback",ha="center",fontsize=9)
    arrow(ax,(0,-90),(width,-90),color=GRAY,style="<->",lw=.9)
    ax.text(width/2,-125,f"{width:.0f} µm",ha="center",va="top",fontsize=10)
    arrow(ax,(-100,0),(-100,height),color=GRAY,style="<->",lw=.9)
    ax.text(-135,height/2,f"{height:.0f} µm",ha="right",va="center",rotation=90,fontsize=10)
    fig.text(.5,.065,"Measured bare MZI envelope: 615.9 × 35.75 µm; optical span 600 µm; mode pitch 30 µm. Phase cell: 231.8 × 11 µm; pads: 80 × 80 µm.",ha="center",fontsize=9)
    fig.text(.5,.035,"PLACEMENT CONCEPT ONLY — dashed lines are connection guides, circles are interface landings. Not routed, DRC checked, thermally validated, or final GDS.",ha="center",fontsize=9,weight="bold")
    fig.subplots_adjust(bottom=.15,top=.88,left=.04,right=.96)
    finish(fig,"preliminary_floorplan")


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    actual_hash=hashlib.sha256((ROOT/"layout/mzi_cell.py").read_bytes()).hexdigest()
    if actual_hash != GEOMETRY["source_sha256"]:
        raise RuntimeError("MZI source changed since geometry measurement; remeasure envelopes before regenerating.")
    style()
    data=placement_data()
    data["generator_source_sha256"]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (OUT/"placement_assumptions.json").write_text(json.dumps(data,indent=2)+"\n")
    system_diagram(); hierarchy_diagram(); floorplan_diagram(data)
    (OUT/"README.md").write_text('''# PDR schematic and preliminary floorplan

Generated October 29, 2026 by `experiments/pdr_schematic.py`. These are assistant-prepared teaching/reference figures for team review and development of the team's presentation, not a completed or signed-off chip design.

## Figures

- `full_system.png` / `.svg`: explicit on-chip boundary, shared source/reference, four encoded optical inputs, four coherent outputs, and 16 controller commands. External electronics/readout remain behavioral.
- `hierarchical_schematic.png` / `.svg`: rectangular pair sequence (01,23), (12), (01,23), (12), six two-control MZIs and four output phases. Expanded cell matches `C2 D(theta) C1 D(phi)`.
- `preliminary_floorplan.png` / `.svg`: dimensioned placement/connection concept using measured bare-cell bounding boxes and declared reserves. It is not routed geometry or final GDS.

## Geometry provenance and die estimate

The actual `pai_compute_mzi()` build in `layout/mzi_cell.py` measured **615.9 × 35.75 µm**, with a600 µm input/output optical span and30 µm mode pitch. The phase-cell envelope measured231.8 ×11 µm; `pai.pad()` measured80 ×80 µm. Builds used Python3.12.13, gdsfactory9.51.0, gplugins2.1.5 and SAX0.18.2. Source SHA-256 and exact coordinates are preserved in `placement_assumptions.json`; the script refuses to run if the measured source has changed.

The estimated **4400 ×1600 µm =7.04 mm²** die follows these explicit planning calculations:

- Width: round up to50 µm of `500 +4×615.9 +3×150 +150 +231.8 +500 +100` =4395.4 µm before rounding. Terms are west reserve, four cell columns, inter-column gaps, output-phase gap, output phase width, east fanout reserve and edge margin.
- Height: round up to50 µm of `1290 +120 +80 +100` =1590 µm before rounding. Terms are highest optical landing, reserved gap to pad region, pad height and top margin.
- Optical landing pitch127 µm and pad pitch150 µm are proposed layout choices, not verified process rules or packaging commitments.
- Two rows of18 pads allow36 independent terminals for16 core heaters and2 reference-MZI heaters. No shared-return design is assumed.
- The JSON includes a proposed control-to-pad map: N01–N16/S01–S16 for the core, N17–N18/S17–S18 for the reference MZI. These are logical assignments, not verified electrical routes.
- Four core inputs/outputs, four reference-MZI interfaces and two loopback interfaces total14 optical landings. Actual fiber-coupler envelopes and their access requirements remain to be integrated.

Dashed lines indicate desired connectivity only; they are not bend-constrained routes. The concept does not establish routing feasibility, crossing loss, electrical continuity, thermal spacing, manufacturability or DRC cleanliness. Internal geometry is represented by measured envelopes, not by a redraw of polygons. Pads and optical interface markers are placement allocations. Recompute dimensions after actual coupling structures and routes are integrated.

## Reproduce

From repository root, run `.venv/bin/python experiments/pdr_schematic.py` using the existing reference environment's Matplotlib. The script preserves all geometry/placement assumptions in JSON and exports both PNG and editable SVG figures. A changed MZI source requires a new geometry measurement and corresponding snapshot update.
'''.replace('a600','a 600').replace('and30','and 30').replace('measured231.8 ×11','measured 231.8 × 11').replace('measured80 ×80','measured 80 × 80').replace('Python3.12.13','Python 3.12.13').replace('gdsfactory9.51.0','gdsfactory 9.51.0').replace('gplugins2.1.5','gplugins 2.1.5').replace('SAX0.18.2','SAX 0.18.2').replace('×1600','× 1600').replace('=7.04','= 7.04').replace('to50','to 50').replace('pitch127','pitch 127').replace('pitch150','pitch 150').replace('of18','of 18').replace('allow36','allow 36').replace('for16','for 16').replace('and2','and 2').replace('total14','total 14'))
    print(json.dumps({"output":str(OUT),"die_estimate_um":data["die_estimate_um"],
                      "area_mm2":data["die_estimate_mm2"],"pads":36,"optical_interfaces":14},indent=2))


if __name__ == "__main__":
    main()

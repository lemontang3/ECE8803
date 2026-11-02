"""Full-die placement CONCEPT using the measured routed-core bounding box.

Only the core and reference-MZI polygons are real cell geometry. Interface
symbols, pad locations, loopback reserve and dotted lines are planning items;
no fiber coupling or electrical routes are generated or verified here.
"""
from pathlib import Path
import sys, json, math, hashlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"layout"))
from mesh_cell import pai_mesh_core
from mzi_cell import pai_compute_mzi


def main():
    out=ROOT/"results/mesh_validation";out.mkdir(parents=True,exist_ok=True)
    core=pai_mesh_core();reference=pai_compute_mzi()
    # Reserve sizes are explicit layout-planning assumptions, not rule checks.
    horizontal={"west_edge":100.,"west_optical_fanout":500.,
                "actual_core_width":float(core.dxsize),"east_optical_fanout":500.,"east_edge":100.}
    vertical={"south_edge":100.,"south_pad_band":200.,"south_wire_corridor":100.,
              "reference_and_loopback_band":200.,"core_reference_clearance":200.,
              "actual_core_height":float(core.dysize),"north_wire_corridor":300.,
              "north_pad_band":200.,"north_edge":100.}
    die_w=100*math.ceil(sum(horizontal.values())/100)
    die_h=100*math.ceil(sum(vertical.values())/100)
    core_xy=np.array([600.-float(core.dxmin),800.-float(core.dymin)])
    reference_xy=np.array([600.-float(reference.dxmin),480.-float(reference.dymin)])
    core_box=[600.,800.,float(core.dxsize),float(core.dysize)]
    reference_box=[600.,480.,float(reference.dxsize),float(reference.dysize)]
    loopback_box=[1700.,440.,800.,120.]
    control_map=json.loads((out/"control_map.json").read_text())
    pad_map=[]
    terminals=[]
    for row in control_map:
        for terminal in ["left","right"]:
            terminals.append({"block":"core","control_index":row["index"],
                              "instance":row["instance"],"control":row["setting"],"terminal":terminal})
    for control in ["theta","phi"]:
        for terminal in ["left","right"]:
            terminals.append({"block":"reference_mzi","control_index":None,
                              "instance":"reference_mzi","control":control,"terminal":terminal})
    assert len(terminals)==36
    pad_width=80.;pad_pitch=150.;per_row=18
    row_span=(per_row-1)*pad_pitch+pad_width
    first_center=(die_w-(per_row-1)*pad_pitch)/2
    for j,terminal in enumerate(terminals):
        row="north" if j<18 else "south"
        x=first_center+(j%18)*pad_pitch;y=die_h-200 if row=="north" else 200.
        pad_map.append({"pad_id":f"P{j+1:02d}","row":row,"center_um":[x,y],
                        "size_um":[pad_width,pad_width],**terminal})
    interface_map=[]
    for side in ["west","east"]:
        logical=[("core",f"{'in' if side=='west' else 'out'}_{i}") for i in range(4)]
        logical += [("reference_mzi",f"{'in' if side=='west' else 'out'}_{i}") for i in range(2)]
        logical += [("loopback_reserve","in" if side=="west" else "out")]
        for i,(block,name) in enumerate(logical):
            interface_map.append({"id":f"{'W' if side=='west' else 'E'}{i+1}","side":side,
                                  "block":block,"logical_port":name,
                                  "reserved_center_um":[100. if side=="west" else die_w-100,die_h/2+(3-i)*127.],
                                  "status":"reserved interface location; coupler/fiber geometry not built"})
    assert len(interface_map)==14
    assert core_box[0]+core_box[2] < die_w-100
    assert reference_box[1]+reference_box[3] < core_box[1]
    assert all(0<x<die_w and 0<y<die_h for x,y in [p["center_um"] for p in pad_map])
    report={"status":"PLACEMENT CONCEPT; not a full-chip routed layout or DRC result",
            "die_size_um":[die_w,die_h],"die_area_mm2":die_w*die_h/1e6,
            "horizontal_size_derivation_um":horizontal,"horizontal_sum_before_rounding_um":sum(horizontal.values()),
            "vertical_size_derivation_um":vertical,"vertical_sum_before_rounding_um":sum(vertical.values()),
            "rounding":"round each total upward to 100um; spare height extends north wiring clearance",
            "actual_core_bbox_um":core_box,"reference_mzi_placement_um":reference_box,
            "loopback_reserved_bbox_um":loopback_box,"pad_count":36,"core_pads":32,"reference_pads":4,
            "pad_row_span_um":row_span,"pad_size_um":[80,80],"pad_pitch_um":150.,
            "optical_interface_count":14,"optical_interface_pitch_um":127.,
            "assumptions":["independent two-terminal controls; no shared ground",
                           "18 pads per north/south row; positions only, no metal routes",
                           "7 optical interface reservations per west/east edge",
                           "500um initial optical fanout corridor each side, not route feasibility proof",
                           "200um core/reference clearance is provisional, not a thermal isolation result",
                           "loopback is a reserved block; geometry and path length remain unbuilt"],
            "built_geometry":["routed six-MZI/four-phase core polygons","standalone reference MZI polygons"],
            "not_built_or_verified":["fiber/edge couplers","interface fanout routes","pad metal/electrical fanout",
                                     "loopback geometry","full-chip connectivity","thermal spacing","DRC"],
            "pad_map":pad_map,"optical_interface_map":interface_map,
            "source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in [ROOT/"layout/mesh_cell.py",ROOT/"layout/mzi_cell.py",Path(__file__).resolve()]}}
    (out/"placement_concept.json").write_text(json.dumps(report,indent=2)+"\n")

    fig,ax=plt.subplots(figsize=(14.4,6.1))
    ax.add_patch(Rectangle((0,0),die_w,die_h,fill=False,edgecolor="#283543",linewidth=1.5))
    ax.add_patch(Rectangle((100,100),die_w-200,200,facecolor="#F1F3F5",edgecolor="none"))
    ax.add_patch(Rectangle((100,die_h-300),die_w-200,200,facecolor="#F1F3F5",edgecolor="none"))
    ax.add_patch(Rectangle((100,400),die_w-200,200,facecolor="#FAF5E9",edgecolor="none"))
    for cell,offset in [(core,core_xy),(reference,reference_xy)]:
        for layer,poly in sorted(cell.get_polygons_points(by="tuple").items()):
            shifted=[np.asarray(points)+offset for points in poly]
            wg=layer==(1,0)
            ax.add_collection(PolyCollection(shifted,facecolors="#176B91" if wg else "#92729A",
                                            edgecolors="#176B91" if wg else "none",linewidths=.45 if wg else 0,alpha=.95))
    ax.add_patch(Rectangle(core_box[:2],core_box[2],core_box[3],fill=False,edgecolor="#176B91",linewidth=.7))
    ax.text(600,core_box[1]+core_box[3]+45,f"Actual routed core: {core.dxsize:.1f} × {core.dysize:.1f} µm",fontsize=10,color="#135A7A")
    ax.text(600,reference_box[1]+reference_box[3]+45,"Reference MZI: actual cell geometry",fontsize=8)
    ax.add_patch(Rectangle(loopback_box[:2],loopback_box[2],loopback_box[3],fill=False,
                           edgecolor="#98722E",linestyle="--",linewidth=.9))
    ax.text(loopback_box[0]+loopback_box[2]/2,loopback_box[1]+loopback_box[3]/2,
            "Loopback reserve\ngeometry not built",ha="center",va="center",fontsize=8,color="#79591E")
    for pad in pad_map:
        x,y=pad["center_um"]
        color="#BA5D25" if pad["block"]=="reference_mzi" else "#6A7784"
        ax.add_patch(Rectangle((x-40,y-40),80,80,fill=False,edgecolor=color,linewidth=.9))
        ax.text(x,y+(75 if pad["row"]=="north" else -75),pad["pad_id"],ha="center",va="center",fontsize=6.5)
    ax.text(150,die_h-190,"18 reserved pads",fontsize=9,va="center")
    ax.text(150,190,"18 reserved pads",fontsize=9,va="center")
    ax.text(die_w/2,die_h-430,"Electrical fanout corridor — routes not built",fontsize=9,ha="center",color="#5D6570")
    for entry in interface_map:
        x,y=entry["reserved_center_um"]
        ax.plot(x,y,marker="s",markersize=5,mfc="white",mec="#BA5D25")
        ax.text(x+(-25 if entry["side"]=="west" else 25),y,entry["id"],
                ha="right" if entry["side"]=="west" else "left",va="center",fontsize=7)
        # Dotted guides show intended connection only; no route is fabricated.
        if entry["block"]=="core":
            p=core.ports[entry["logical_port"]]
            dest=np.asarray(p.dcenter)+core_xy
            ax.plot([x,dest[0]],[y,dest[1]],color="#A4ADB5",linewidth=.7,linestyle=":")
    ax.text(100,1450,"7 optical\nreservations",ha="center",fontsize=8)
    ax.text(die_w-100,1450,"7 optical\nreservations",ha="center",fontsize=8)
    ax.set_aspect("equal",adjustable="box");ax.set_xlim(-100,die_w+100);ax.set_ylim(-80,die_h+80)
    ax.set(xlabel="x (µm)",ylabel="y (µm)",
           title=f"Full-die placement concept: {die_w/1000:.1f} × {die_h/1000:.1f} mm · {die_w*die_h/1e6:.2f} mm²")
    fig.text(.5,.035,"Core/reference polygons are actual geometry; pad/interface symbols and dotted lines are reservations, not verified routes.",ha="center",fontsize=8.5)
    fig.text(.5,.01,"36 pads = 32 core + 4 reference · 14 optical interfaces = 8 core + 4 reference + 2 loopback · DRC and packaging pending",ha="center",fontsize=8.5)
    fig.tight_layout(rect=[0,.08,1,1]);fig.savefig(out/"full_die_placement_concept.png",dpi=210);plt.close(fig)
    (out/"PLACEMENT_CONCEPT.md").write_text(f"""# Revised full-die placement concept

This replaces the earlier 4 mm-wide sketch as the current **placement concept**, while preserving that older artifact as history. The actual routed core is already {core.dxsize:.1f} µm wide.

Proposed die: **{die_w/1000:.1f} × {die_h/1000:.1f} mm ({die_w*die_h/1e6:.2f} mm²)**. This is reserved space, not a completed chip, verified routing solution, or DRC result.

Width derives from {core.dxsize:.1f} µm actual core + 500 µm west fanout + 500 µm east fanout + two 100 µm edge bands = {sum(horizontal.values()):.1f} µm, rounded up to {die_w:.0f} µm.

Height derives from 100 µm south edge + 200 µm south pad band + 100 µm wiring corridor + 200 µm reference/loopback band + 200 µm core/reference separation + {core.dysize:.1f} µm actual core + 300 µm north wiring corridor + 200 µm north pad band + 100 µm north edge = {sum(vertical.values()):.1f} µm, rounded up to {die_h:.0f} µm. Spare height extends the north wiring corridor. These clearance values are planning allowances, not extracted thermal/electrical design rules.

The two 18-pad rows each occupy {row_span:.0f} µm with 80 µm pads at 150 µm pitch. The 36 terminal reservations cover 16 two-terminal core controls plus two two-terminal reference-MZI controls. The exact proposed logical pad map is in `placement_concept.json`; no electrical routes or shared grounds have been built.

Four core inputs and four outputs, four reference-MZI ports, and two loopback ports give 14 optical interface reservations, seven per side at 127 µm pitch. Coupling structures and fanout routes are not built. The loopback is a space reservation only. The core and reference MZI in the figure use actual cell polygons, with outlines emphasized for visibility; dotted guides are not optical routes.

![Placement concept](full_die_placement_concept.png)
""")
    print(json.dumps({"die_size_um":[die_w,die_h],"horizontal_sum_um":sum(horizontal.values()),
                      "vertical_sum_um":sum(vertical.values()),"pads":36,"optical_interfaces":14},indent=2))


if __name__=="__main__":main()

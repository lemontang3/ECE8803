"""Validate actual routed-core connectivity against the mathematical mesh.

Optical links use phase-neutral/lossless fixtures only for topology validation.
Physical route phase, loss, coupler extraction and thermal response are pending.
"""
from pathlib import Path
import sys, json, hashlib, platform, importlib.metadata
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"layout"), str(ROOT/"models")]
from mesh_cell import pai_mesh_core
from mzi_cell import pai_compute_mzi
from mzi_sax import build_mzi_circuit, optical_netlist, phase_fixture
from mesh import transfer, fourier4
import sax
import jax.numpy as jnp


def main():
    out = ROOT/"results/mesh_validation"; out.mkdir(parents=True, exist_ok=True)
    core = pai_mesh_core()
    raw, netlist = optical_netlist(core)
    expected_ports = {f"{side}_{i}" for side in ["in", "out"] for i in range(4)}
    assert set(netlist["ports"]) == expected_ports
    internal_ports = {f"{inst.name},{p.name}" for inst in core.insts for p in inst.ports if p.port_type=="optical"}
    observed_ports = list(netlist["ports"].values())
    for a,b in netlist["connections"].items(): observed_ports.extend([a,b])
    assert len(observed_ports)==len(set(observed_ports)), "Multiple use of internal optical port"
    assert set(observed_ports)==internal_ports, "Disconnected or missing internal optical ports"

    mzi_circuit, mzi_raw, mzi_netlist = build_mzi_circuit(pai_compute_mzi())
    def mzi_fixture(wl=1.55, phase_length=200., theta=0., phi=0.):
        return mzi_circuit(wl=wl, theta={"phase":theta}, phi={"phase":phi})
    def link_fixture(wl=1.55, dx=300., dy=0.):
        return sax.reciprocal({("o2","o1"): jnp.asarray(1+0j)})
    circuit, info = sax.circuit(netlist=netlist, models={
        "pai_compute_mzi":mzi_fixture, "pai_mesh_link":link_fixture,
        "pai_compute_phase":phase_fixture}, backend="filipsson_gunnar")

    def evaluate(p):
        settings = {f"mzi_{j}":{"theta":float(p[2*j]),"phi":float(p[2*j+1])} for j in range(6)}
        settings.update({f"output_phase_{j}":{"phase":float(p[12+j])} for j in range(4)})
        s = circuit(**settings)
        names=[f"in_{i}" for i in range(4)]+[f"out_{i}" for i in range(4)]
        full=np.array([[s.get((o,i),0j) for i in names] for o in names])
        return full[4:,:4],full

    target_path=ROOT/"results/initial_reference/arrays.npz"
    target_controls=np.load(target_path)["ideal_controls"]
    rng=np.random.default_rng(880301)
    controls=[target_controls]+[rng.uniform(0,2*np.pi,16) for _ in range(12)]
    errors=[]; reciprocity=[]; conservation=[]
    for p in controls:
        forward,full=evaluate(p)
        errors.append(float(np.max(abs(forward-transfer(p)))))
        reciprocity.append(float(np.max(abs(full-full.T))))
        conservation.append(float(np.max(abs(full.conj().T@full-np.eye(8)))))
    assert max(errors)<1e-10
    assert max(reciprocity)<1e-10 and max(conservation)<1e-10
    fourier_forward,_=evaluate(target_controls)
    assert np.linalg.norm(fourier_forward-fourier4())/2<1e-9
    angles=np.linspace(0,2*np.pi,31); sweep_error=[]; response=[]
    x=np.ones(4,dtype=complex)/2
    for angle in angles:
        p=target_controls.copy();p[0]=angle
        forward,_=evaluate(p)
        sweep_error.append(float(np.max(abs(forward-transfer(p)))))
        response.append(abs(forward@x)**2)
    assert max(sweep_error)<1e-10
    response=np.array(response)

    ports=[{"name":p.name,"type":p.port_type,"center_um":[float(v) for v in p.dcenter],
            "orientation_deg":float(p.orientation),"width_um":float(p.dwidth)} for p in core.ports]
    assert sum(p["type"]=="electrical" for p in ports)==128
    controls_map=[]
    for j in range(6):
        for local,kind in enumerate(["theta","phi"]):
            prefix=f"mzi_{j}_{kind}_"
            controls_map.append({"index":2*j+local,"instance":f"mzi_{j}","setting":kind,
                                 "terminal_groups":[prefix+"l",prefix+"r"],
                                 "access_ports":[p["name"] for p in ports if p["name"].startswith(prefix)]})
    for j in range(4):
        prefix=f"output_phase_{j}_"
        controls_map.append({"index":12+j,"instance":f"output_phase_{j}","setting":"phase",
                             "terminal_groups":[prefix+"l",prefix+"r"],
                             "access_ports":[p["name"] for p in ports if p["name"].startswith(prefix)]})
    assert all(len(row["access_ports"])==8 for row in controls_map)
    routes=core.info["routes"]
    (out/"raw_netlist.json").write_text(json.dumps(raw,indent=2)+"\n")
    (out/"optical_netlist.json").write_text(json.dumps(netlist,indent=2)+"\n")
    (out/"mzi_subcircuit_netlist.json").write_text(json.dumps(mzi_netlist,indent=2)+"\n")
    (out/"ports.json").write_text(json.dumps(ports,indent=2)+"\n")
    (out/"control_map.json").write_text(json.dumps(controls_map,indent=2)+"\n")
    (out/"routes.json").write_text(json.dumps(routes,indent=2)+"\n")
    np.savetxt(out/"phase_sweep.csv",np.c_[angles,response,sweep_error],delimiter=",",
               header="theta0_rad,power_out0,power_out1,power_out2,power_out3,max_sax_analytic_entry_error",comments="")
    np.savez(out/"validation_arrays.npz",fourier_controls=target_controls,forward=fourier_forward,
             tested_controls=np.array(controls),angles=angles,sweep_output_power=response)

    gds=core.write_gds(out/"mesh_core_preliminary.gds")
    import klayout.db as kdb
    reopened=kdb.Layout();reopened.read(str(gds))
    assert len(reopened.top_cells())==1
    box=reopened.top_cell().bbox()
    np.testing.assert_allclose([box.width()*reopened.dbu,box.height()*reopened.dbu],
                               [core.dxsize,core.dysize],atol=.002)
    metrics={"status":"routed optical core with layout-derived behavioral SAX validation",
             "scope":"bare core only; no pad/fiber packaging or physical device characterization",
             "geometry_bbox_um":{"width":float(core.dxsize),"height":float(core.dysize)},
             "mzi_count":6,"output_phase_count":4,"independent_phase_controls":16,
             "optical_ports":8,"electrical_access_ports":128,"heater_terminal_groups":32,
             "top_instances":len(netlist["instances"]),"optical_connections":len(netlist["connections"]),
             "internal_optical_port_coverage":"passed; each optical port connected once or externally exposed",
             "routed_interconnect_count_including_bypasses":len(routes),
             "interconnect_total_length_um":sum(float(r["length_um"]) for r in routes),
             "matched_control_vectors":len(controls),"phase_sweep_points":len(angles),
             "max_complex_entry_error":max(errors+sweep_error),
             "fourier_relative_matrix_error":float(np.linalg.norm(fourier_forward-fourier4())/2),
             "max_reciprocity_residual":max(reciprocity),
             "max_lossless_conservation_residual":max(conservation),
             "gds_reopen_bbox_check":"passed", "drc_status":"not run; course deck unavailable",
             "electrical_continuity":"terminal access exported; metal connectivity not independently verified",
             "physical_route_phase_and_loss":"not included; all drawn interconnect models are phase-neutral/lossless fixtures",
             "couplers_and_heaters":"assumed balanced/reflectionless phase controls; uncharacterized geometry",
             "validation_seed":880301,
             "versions":{"python":platform.python_version(),**{p:importlib.metadata.version(p) for p in ["gdsfactory","gplugins","sax","jax","klayout","numpy"]}},
             "source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/"layout/mesh_cell.py",ROOT/"layout/mzi_cell.py",ROOT/"models/mzi_sax.py",ROOT/"models/mesh.py",Path(__file__).resolve()]}}
    (out/"mesh_validation.json").write_text(json.dumps(metrics,indent=2)+"\n")

    fig,ax=plt.subplots(figsize=(14,3.6))
    polygons=core.get_polygons_points(by="tuple")
    palette=["#176B91","#BA5D25","#949CA5","#587B62","#A184A5"]
    for index,(layer,poly) in enumerate(sorted(polygons.items())):
        is_waveguide = layer == (1, 0)
        ax.add_collection(PolyCollection(poly,facecolors=palette[index%len(palette)],
                                        edgecolors="#176B91" if is_waveguide else "none",
                                        linewidths=.5 if is_waveguide else 0,alpha=.95))
    ax.autoscale_view();ax.set_aspect("equal",adjustable="datalim")
    for inst in core.insts:
        if inst.name.startswith("mzi_"):
            ax.text((inst.dxmin+inst.dxmax)/2,inst.dymax+19,inst.name.replace("_"," ").upper(),ha="center",fontsize=8)
    for p in [p for p in core.ports if p.port_type=="optical"]:
        is_input=p.name.startswith("in")
        ax.annotate(p.name,p.dcenter,xytext=(-18 if is_input else 18,0),textcoords="offset points",
                    ha="right" if is_input else "left",va="center",fontsize=8)
    ax.text(3700,340,"4 output phase controls",ha="center",fontsize=8)
    ax.set(xlabel="x (µm)",ylabel="y (µm)",title=f"Actual routed four-mode core · {core.dxsize:.1f} × {core.dysize:.1f} µm")
    fig.text(.5,.02,"Actual polygon outlines emphasized for visibility · pads/fiber interfaces, electrical verification and DRC pending",ha="center",fontsize=8)
    fig.tight_layout(rect=[0,.05,1,1]);fig.savefig(out/"mesh_core_layout.png",dpi=210);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.8,4.6))
    for j in range(4):ax.plot(angles,response[:,j],label=f"Output {j}",linestyle="--" if j==3 else "-")
    ax.set(xlabel="MZI 0 internal phase θ₀ (rad)",ylabel="Output power / total input power",
           title="Routed-netlist SAX phase sweep · coherent input [1,1,1,1]/2")
    ax.grid(alpha=.2);ax.legend()
    fig.text(.5,.01,"Other controls: Fourier setting · phase-neutral interconnect fixtures · not physical-spectrum validation",ha="center",fontsize=8)
    fig.tight_layout(rect=[0,.05,1,1]);fig.savefig(out/"mesh_phase_validation.png",dpi=180);plt.close(fig)
    (out/"README.md").write_text(f"""# Routed optical-core validation

Generated by `experiments/validate_mesh_pdk.py` in the PDK environment. This is actual drawn teaching-PDK geometry and layout-derived connectivity with behavioral SAX models, not electromagnetic characterization or manufacturing signoff.

- Six MZIs, four output phase controls, four optical inputs/four outputs, 16 logical controls.
- Bounding box: {core.dxsize:.1f} × {core.dysize:.2f} µm, excluding a package, pads, fiber couplers and reference structures.
- {len(routes)} explicit drawn links/bypasses, total {metrics['interconnect_total_length_um']:.2f} µm; see `routes.json`. This sum excludes internal MZI and output-heater lengths.
- Every internal optical port is used exactly once by a connection or external port. The MZI subcircuit is also extracted from its drawn layout; no hand-authored substitute mesh connections are used.
- Matched the mathematical mesh on Fourier settings, 12 random control vectors, and a 31-point phase sweep. Maximum complex-entry difference: {metrics['max_complex_entry_error']:.3g}. Reciprocity and ideal lossless conservation passed.
- Exported GDS was reopened and its bounding box checked. `control_map.json` records 16 controls and their access ports; the 128 electrical access directions represent 32 terminal groups, not 128 independent electrodes.

**Limits:** all route models are phase-neutral/lossless fixtures for connection and convention checks. Drawn route lengths are unequal and real propagation phase/loss is not included. Coupling ratios are assumed, not extracted. Heater phase efficiency, thermal crosstalk, electrical continuity, pads/fiber coupling, reference structures, and DRC remain pending. The geometry is a bare routed core, not a completed chip.

![Actual routed core](mesh_core_layout.png)

![Behavioral SAX phase sweep](mesh_phase_validation.png)
""")
    print(json.dumps(metrics,indent=2))


if __name__=="__main__":main()

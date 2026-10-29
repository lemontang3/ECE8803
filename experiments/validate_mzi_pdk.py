"""Check drawn-cell connectivity and behavioral SAX/analytical consistency.

Run with the separate PDK environment: .venv-pdk/bin/python experiments/validate_mzi_pdk.py
This is not FDTD, measured coupling, heater characterization, or DRC signoff.
"""
from pathlib import Path
import sys, json, platform, hashlib, importlib.metadata
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"layout"), str(ROOT/"models")]
from mzi_cell import pai_compute_mzi
from mzi_sax import build_mzi_circuit
from mesh import mzi


def main():
    out = ROOT/"results/pdk_validation"
    out.mkdir(parents=True, exist_ok=True)
    cell = pai_compute_mzi()
    circuit, raw, optical = build_mzi_circuit(cell)
    assert set(optical["ports"]) == {"in_0", "in_1", "out_0", "out_1"}
    assert len(optical["instances"]) == 6 and len(optical["connections"]) == 6
    assert {tuple(sorted((n["p1"], n["p2"]))) for n in raw["nets"]} == {
        tuple(sorted((a, b))) for a, b in optical["connections"].items()}
    assert optical["ports"] == {name: raw["ports"][name] for name in optical["ports"]}
    optical_names = ["in_0", "in_1", "out_0", "out_1"]
    port_inventory = [{"name": p.name, "type": p.port_type,
                       "center_um": [float(v) for v in p.dcenter],
                       "orientation_deg": float(p.orientation), "width_um": float(p.dwidth)}
                      for p in cell.ports]
    assert sum(p["type"] == "electrical" for p in port_inventory) == 16
    (out/"raw_netlist.json").write_text(json.dumps(raw, indent=2)+"\n")
    (out/"optical_netlist.json").write_text(json.dumps(optical, indent=2)+"\n")
    (out/"ports.json").write_text(json.dumps(port_inventory, indent=2)+"\n")

    def evaluate(theta, phi, k1=0.5, k2=0.5, loss_theta=0):
        s = circuit(theta={"phase": theta, "loss_db": loss_theta}, phi={"phase": phi},
                    splitter={"coupling": k1}, combiner={"coupling": k2})
        forward = np.array([[s[(o,i)] for i in optical_names[:2]] for o in optical_names[2:]])
        full = np.array([[s.get((o,i), 0j) for i in optical_names] for o in optical_names])
        return forward, full

    errors, reciprocity, conservation = [], [], []
    for k1, k2 in [(0.5,0.5), (0.47,0.52)]:
        for theta in [0,0.37,np.pi/2,np.pi,2*np.pi]:
            for phi in [0,0.83,np.pi/2,np.pi,2*np.pi]:
                actual, full = evaluate(theta, phi, k1, k2)
                errors.append(float(np.max(abs(actual-mzi(theta, phi, k1, k2)))))
                reciprocity.append(float(np.max(abs(full-full.T))))
                conservation.append(float(np.max(abs(full.conj().T@full-np.eye(4)))))
    assert max(errors) < 1e-10
    assert max(reciprocity) < 1e-10
    assert max(conservation) < 1e-10
    loss_case, loss_full = evaluate(0.8,0.4,loss_theta=1.0)
    assert np.linalg.svd(loss_full,compute_uv=False).max() <= 1+1e-10
    assert np.linalg.norm(loss_case)**2/2 < 1

    phase = np.linspace(0,2*np.pi,41)
    theta_power, phi_power = [], []
    superposition = np.ones(2)/np.sqrt(2)
    for value in phase:
        theta_power.append(abs(evaluate(value,0)[0][:,0])**2)
        phi_power.append(abs(evaluate(np.pi/2,value)[0]@superposition)**2)
    theta_power, phi_power = np.array(theta_power), np.array(phi_power)
    np.testing.assert_allclose(theta_power[:,0],np.sin(phase/2)**2,atol=1e-10)
    assert np.ptp(phi_power[:,0]) > 0.99
    np.savetxt(out/"phase_sweeps.csv", np.c_[phase,theta_power,phi_power],delimiter=",",
               header="phase_rad,theta_output0,theta_output1,phi_superposition_output0,phi_superposition_output1",comments="")

    gds = cell.write_gds(out/"mzi_preliminary.gds")
    import klayout.db as kdb
    reopened = kdb.Layout(); reopened.read(str(gds))
    assert len(reopened.top_cells()) == 1
    box = reopened.top_cell().bbox()
    np.testing.assert_allclose([box.width()*reopened.dbu,box.height()*reopened.dbu],
                               [cell.dxsize,cell.dysize],atol=0.002)

    versions={"python":platform.python_version(),**{p:importlib.metadata.version(p)
               for p in ["gdsfactory","gplugins","sax","jax","jaxlib","kfactory","klayout","numpy"]}}
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [ROOT/"layout/mzi_cell.py",ROOT/"models/mzi_sax.py",ROOT/"models/mesh.py",Path(__file__).resolve()]}
    report={"status":"geometry-connected behavioral integration validation, not device characterization",
            "geometry_bbox_um":{"width":float(cell.dxsize),"height":float(cell.dysize)},
            "optical_ports":4,"phase_controls":2,"electrical_access_ports":16,
            "declared_heater_terminal_groups":4,"electrical_continuity_status":"not independently verified",
            "layout_extracted_optical_connections":6,"raw_to_optical_adapter_integrity":"passed",
            "matched_analytical_cases":len(errors),"max_complex_entry_error":max(errors),
            "max_reciprocity_residual":max(reciprocity),"max_lossless_conservation_residual":max(conservation),
            "phase_control_superposition_check":"passed; output0 power span >0.99",
            "loss_case_passivity_check":"passed for assumed 1dB in theta phase section",
            "gds_reopen_and_bbox_check":"passed","drc_status":"not run; no course rule deck available",
            "assumptions":["coupler power ratio assumed; not extracted from drawn geometry",
                           "reflectionless reciprocal blocks","common propagation phase removed",
                           "phase-neutral straight fixture; no heater power/thermal model",
                           "200um optical heater segments; bare cell without pad routing",
                           "1550nm convention; no validated wavelength dispersion"],
            "versions":versions,"source_sha256":hashes}
    (out/"mzi_validation.json").write_text(json.dumps(report,indent=2)+"\n")

    fig, axes = plt.subplots(1,2,figsize=(10,4.2))
    for port,color in [(0,"#176B91"),(1,"#BA5D25")]:
        axes[0].plot(phase,theta_power[:,port],color=color,label=f"Output {port}")
        axes[1].plot(phase,phi_power[:,port],color=color,label=f"Output {port}")
    axes[0].set(title="Internal θ sweep · input [1,0]",xlabel="θ (rad)",ylabel="Output power / input power")
    axes[1].set(title="Input φ sweep · coherent [1,1]/√2",xlabel="φ (rad)",ylabel="Output power / input power")
    for ax in axes: ax.legend();ax.grid(alpha=.2)
    fig.text(.5,.01,"Layout-derived SAX connections · assumed balanced/lossless models · θ=π/2 in right panel",ha="center",fontsize=8)
    fig.tight_layout(rect=[0,.04,1,1]);fig.savefig(out/"mzi_phase_validation.png",dpi=180);plt.close(fig)

    polygons=cell.get_polygons_points(by="tuple")
    fig,ax=plt.subplots(figsize=(13,3.5))
    palette=["#176B91","#BA5D25","#949CA5","#587B62","#A184A5"]
    for index,(layer,poly) in enumerate(sorted(polygons.items())):
        ax.add_collection(PolyCollection(poly,facecolors=palette[index%len(palette)],
                                        edgecolors="none",alpha=.75,label=f"Layer {layer}"))
    ax.autoscale_view();ax.set_aspect("equal",adjustable="datalim")
    for port in [p for p in cell.ports if p.port_type=="optical"]:
        x,y=port.dcenter
        offset=(-20,18) if port.name.startswith("in") else (20,18)
        if port.name.endswith("1"): offset=(offset[0],-25)
        ax.annotate(port.name,(x,y),xytext=offset,textcoords="offset points",ha="center",fontsize=9,
                    arrowprops={"arrowstyle":"-","color":"#444444"})
    ax.text(-150,32,"φ: input-arm heater",ha="center",fontsize=9)
    ax.text(155,32,"θ: internal-arm heater",ha="center",fontsize=9)
    ax.set(xlabel="x (µm)",ylabel="y (µm)",title=f"Bare two-control MZI · bounding box {cell.dxsize:.1f} × {cell.dysize:.2f} µm")
    ax.set_xlim(-300,405);ax.set_ylim(-45,55)
    fig.text(.5,.01,"Actual teaching-PDK geometry · pads/routing and DRC pending · colors distinguish layout layers",ha="center",fontsize=8)
    fig.tight_layout(rect=[0,.04,1,1]);fig.savefig(out/"mzi_layout.png",dpi=180);plt.close(fig)
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()

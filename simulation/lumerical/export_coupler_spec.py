"""Export the actual project coupler and its verified geometry for FastX.

Run from repo root with the PDK interpreter. No licensed simulation is run.
The GDS contains planar core geometry only, not an assumed material stack.
"""
from pathlib import Path
import sys
import json
import hashlib
import importlib.metadata

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "layout"))
from mzi_cell import pai_compute_coupler

out = ROOT / "results/simulation_specs"
out.mkdir(parents=True, exist_ok=True)
cell = pai_compute_coupler()
gds = out / "pai_compute_coupler.gds"
cell.write_gds(gds)
ports = {p.name: {"x_um": float(p.dx), "y_um": float(p.dy),
                  "width_um": float(p.dwidth), "orientation_deg": float(p.orientation)}
         for p in cell.ports}
spec = {
    "status": "geometry export only; no licensed electromagnetic simulation",
    "gds_filename": gds.name, "top_cell": cell.name, "core_layer_datatype": "1:0",
    "gds_sha256": hashlib.sha256(gds.read_bytes()).hexdigest(),
    "layout_source_sha256": hashlib.sha256((ROOT / "layout/mzi_cell.py").read_bytes()).hexdigest(),
    "gdsfactory_version": importlib.metadata.version("gdsfactory"),
    "dimensions_um": {"width": 0.5, "gap": 0.236, "coupling_length": 20.0,
                      "sbend_dx_each": 40.0, "external_port_spacing": 30.0},
    "ports": ports,
    "installed_generic_stack": {"core_thickness_um": 0.22, "core_zmin_um": 0,
        "core_sidewall_angle_deg": 10.0, "box_thickness_um": 3.0, "cladding_thickness_um": 3.0},
    "first_solver_assumptions": {"vertical_walls": True, "uniform_silica_cladding": True,
        "finite_box_and_substrate_omitted": True, "wavelength_um": 1.55,
        "core_material": "Si (Silicon) - Palik", "cladding_material": "SiO2 (Glass) - Palik"},
    "course_tutorial_difference": "FDE tutorial uses rectangular 0.5 x 0.2 um core; not the installed 0.22 um generic stack",
    "reference_planes": "GDS component ports; FDTD access monitors require explicit de-embedding",
}
(out / "coupler_geometry.json").write_text(json.dumps(spec, indent=2)+"\n")
print(json.dumps({"top_cell": cell.name, "ports": ports, "gds": str(gds)}, indent=2))

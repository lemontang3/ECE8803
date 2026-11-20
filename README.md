# Coupler S-matrix: 3D FDTD

**Current file: `pai_coupler_sparams_v2.dat`.** Use it for the circuit and calibration code. A mesh-convergence check is still running; until it reports, treat the numbers as preliminary in the report and slides. `pai_coupler_sparams_prelim_v1.dat` is kept for history and agrees with v2 within 5e-7.

## What was simulated
- Exact layout cell `pai_compute_coupler(gap=0.236, length=20, dy=30, dx=40)`, imported from `results/simulation_specs/pai_compute_coupler.gds`, S-bends included.
- Ansys Lumerical FDTD 2026 R1, 3D, four FDTD ports (fundamental TE), S-parameter matrix sweep.
- 500 × 220 nm Si (Palik) in uniform SiO2 (Palik), vertical sidewalls.
- 1500–1600 nm, 101 points.
- Mesh accuracy 1, plus a 40/20/20 nm override over the 20 µm coupling section. z-symmetric boundary (TE).
- Simulation time 7 ps (auto shutoff reached).
- **v2:** auto symmetry off; o1 and o2 excited in separate simulations (o3 and o4 columns follow from reciprocity and symmetry). Access waveguides extended 12 µm past the FDTD x limits (rev 2 of `04_fdtd_coupler_sparams_setup.lsf`).
- Scripts: `simulation/lumerical/04_fdtd_coupler_sparams_setup.lsf` and `05_export_coupler_sparams.lsf`.

## Ports and reference planes
o1 lower-left, o2 upper-left, o3 upper-right, o4 lower-right (gdsfactory coupler ports). MZI channel 0 is o2 → o3. The `["o3","LEFT"]` label in the file header is only an INTERCONNECT symbol label; it does not affect the data.
The FDTD ports sit **2 µm outside** the GDS ports; load with `access_um=2.0` to de-embed.

```python
from coupler_sparams import CouplerSParams          # models/coupler_sparams.py
cs = CouplerSParams.from_lumerical_dat("results/coupler_fdtd/pai_coupler_sparams_v2.dat", access_um=2.0)
print(cs.report())
k = cs.split_ratio(1.55)       # cross power fraction, for models/mesh.py ratios
C = cs.coupler_2x2(1.55)       # complex 2x2 in models/mesh.py convention
```

## Values (1550 nm), v2
| Quantity | Value |
|---|---|
| Through o2→o3 / cross o2→o4 | 0.521 / 0.438 |
| Cross fraction k | 0.46 (± ~0.03 from reflection ripple) |
| Insertion loss | 0.19 dB |
| Cross/through relative phase | +0.496π (ideal +0.5π) |
| k across 1500–1600 nm | ≈ 0.30 → 0.64; 50:50 near 1564 nm |
| Effective coupling κ_eff (L = 20 µm) | ≈ 0.037 rad/µm (vs 0.030 straight-section supermode) |

## Checks
- **Top-bottom symmetry:** o1 and o2 were excited separately and agree to 4e-7. ✔
- **Passivity:** max singular value 0.997 (≤ 1). ✔
- **Port mode:** n_eff 2.4477 at 1548.4 nm, matching FDE (2.4457) to 0.1%, and identical on Lumerical 2025 R2 and 2026 R1. ✔
- **Auto shutoff** reached (residual < 1e-5). ✔
- **Reflection:** about −19 dB at 1550 nm (ripple −14 to −34 dB across the band), higher than expected for this coupler. Extending the access guides through the PML (v2) did not change it, so its cause is unresolved: the coarse mesh, or the port/PML placement. It puts a few % ripple on through/cross.
- **Mesh convergence:** pending (finer mesh over the coupling region and the closely spaced S-bends, o2 only).

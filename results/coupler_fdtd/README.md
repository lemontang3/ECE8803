# Coupler S-matrix: 3D FDTD (PRELIMINARY v1)

**Status: preliminary. Use it for building and testing the circuit/calibration code; do not quote these numbers in the report or slides yet.** A v2 run (boundary fix and a real symmetry check) will replace this file in the same format.

## What was simulated
- Exact layout cell `pai_compute_coupler(gap=0.236, length=20, dy=30, dx=40)`, imported from `results/simulation_specs/pai_compute_coupler.gds`, S-bends included.
- Ansys Lumerical FDTD 2026 R1 (v261), 3D, four FDTD ports (fundamental TE), S-parameter matrix sweep.
- 500 × 220 nm Si (Palik) in uniform SiO2 (Palik), vertical sidewalls.
- 1500–1600 nm, 101 points.
- Mesh accuracy 1, plus a 40/20/20 nm override over the 20 µm coupling section. z-symmetric boundary (TE).
- Simulation time 7 ps; auto shutoff (1e-5) reached in the single-port test run.
- Auto symmetry: only o1 was excited, and Lumerical filled the other columns from the coupler's mirror symmetry.
- Build/export scripts: `simulation/lumerical/04_fdtd_coupler_sparams_setup.lsf` and `05_export_coupler_sparams.lsf`. The committed `04` is rev 2 (access guides through the PML). This v1 data came from rev 1, where the access guides ended 2 µm past the FDTD x limits.

## Ports and reference planes
o1 lower-left, o2 upper-left, o3 upper-right, o4 lower-right (gdsfactory coupler ports). MZI channel 0 is o2 → o3.
The FDTD ports sit **2 µm outside** the GDS ports; load with `access_um=2.0` to de-embed.

```python
from coupler_sparams import CouplerSParams          # models/coupler_sparams.py
cs = CouplerSParams.from_lumerical_dat("results/coupler_fdtd/pai_coupler_sparams_prelim_v1.dat", access_um=2.0)
print(cs.report())
k = cs.split_ratio(1.55)       # cross power fraction, for models/mesh.py ratios
C = cs.coupler_2x2(1.55)       # complex 2x2 in models/mesh.py convention
```

## Preliminary values (1550 nm)
| Quantity | Value |
|---|---|
| Through o2→o3 | 0.521 |
| Cross o2→o4 | 0.438 |
| Cross fraction k | ≈ 0.45 ± 0.03 |
| Insertion loss | ≈ 0.19 dB |
| k across 1500–1600 nm | ≈ 0.30 → 0.64 |
| 50:50 wavelength | ≈ 1564 nm (smoothed fit) |

## Known issues
1. Reflections into the input ports are about −19 dB at 1550 nm (−14 to −36 dB across the band). That is too high for this coupler. The ripple timing points to the access waveguides ending inside the PML. v2 extends them through it.
2. Reciprocity and symmetry come out perfect only because of auto symmetry; they are not independent checks. A single-port test run (o2 input) gave through 0.500 versus 0.521 here. v2 excites o1 and o2 separately to check this.
3. Mesh convergence is not yet checked (accuracy 2 run pending).

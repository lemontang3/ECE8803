# CDR behavioral study: v2 coupler + layout-derived thermal coupling (DRAFT)

`experiments/cdr_study.py --coupler v2 --thermal layout --out results/cdr_study_layout`. Behavioral only. Assistant-assisted work: follow the course authorship/disclosure policy. Everything in `results/cdr_study/README.md` about frozen items, coupler status and exclusions still applies. The only change versus `results/cdr_study` is the thermal model.

## Thermal model (`models/thermal_layout.py`)
Inputs: `data/layout/heater_lines.csv` (16 heater lines from `mesh_core_preliminary.gds`, layer 47/0) and `data/thermal/heater_crosstalk_vs_distance.csv` (2D finite-difference table from the thermal simulation owner).
- Off-diagonal: ratio at line-to-line distance (plus axial gap). Largest off-diagonal is about 5e-11 (heaters at 100 um or farther in distinct rows/MZIs).
- Diagonal: each in-MZI heater also warms the passive arm of its own MZI 30.0 um away, reducing the differential phase by a fraction 7.5e-4 of its command.
- The index-neighbour c=0.02 model used in PDR and in `results/cdr_study` is about 27x larger than the 30 um value and has no layout basis.

## Open items (not resolved)
- Table notes (boundary conditions, heater power, oxide thickness) not yet received; the 2D lateral table is also used for axial gaps between series heaters (3D effects not modelled).
- theta/phi heater assignment within each MZI (right = theta, left = phi) and output heater order are assumed from layout order; the effect is negligible at these distances but should be confirmed.
- Sweep in this run is multiples of the layout matrix (0, 1, 10, 100), not physical parameters.

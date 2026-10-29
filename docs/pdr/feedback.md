# Instructor feedback and acceptance criteria

Status: incorporated in the design plan; implementation and experiments tracked separately.

| Instructor request | Planned response | Evidence required |
|---|---|---|
| Specify calibration algorithm and measurement budget | 24-point control sweeps followed by bounded full-mesh refinement, initially Powell; 16 controls assumed | Sweep fit, control bounds, receiver assumptions, objective definition, measured evaluation/acquisition count |
| Include thermal crosstalk and stated split/phase spreads | Fixed virtual-chip errors; explicit sigma definitions and a coupling matrix | Parameter table with provenance; same virtual device before/after; isolated and combined sensitivity cases |
| Small inference demo before/after calibration | Four-feature task with a unitary optical stage and fixed digital readout | Fixed train/test split, frozen weights/preprocessing, ideal/uncalibrated/calibrated accuracy; no test-label use in calibration |
| Replace TPU motivation | Shen, Clements, Hamerly photonic references | Cited motivation tied to the implemented core; no unsupported TPU speed/energy comparison |

The proposed full protocol has 1,536 sweep acquisitions + at most 800 refinement acquisitions = 2,336 calibration acquisitions, plus 64 held-out verification probes. This assumes parallel four-output coherent detection, four basis inputs per objective, no repetitions/reference scans, and 16 controls. Revise the count if these assumptions change. A refinement-only experiment must not be called the completed two-stage protocol.

See [working plan](working-plan.md) for numerical sensitivity assumptions and full definitions. These values are project sensitivity scenarios, not measured process statistics.

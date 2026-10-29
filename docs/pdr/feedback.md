# Instructor feedback and acceptance criteria

Status: incorporated in the design plan; implementation and experiments tracked separately.

| Instructor request | Planned response | Evidence required |
|---|---|---|
| Specify calibration algorithm and measurement budget | 24-point terminal-response coordinate scans followed by bounded full-mesh refinement, initially Powell; 16 controls assumed | Observable scan decisions, control bounds, receiver assumptions, objective definition, measured evaluation/acquisition count |
| Include thermal crosstalk and stated split/phase spreads | Fixed virtual-chip errors; explicit sigma definitions and a coupling matrix | Parameter table with provenance; same virtual device before/after; isolated and combined sensitivity cases |
| Small inference demo before/after calibration | Four-feature task with a unitary optical stage and fixed digital readout | Fixed train/test split, frozen weights/preprocessing, ideal/uncalibrated/calibrated accuracy; no test-label use in calibration |
| Replace TPU motivation | Shen, Clements, Hamerly photonic references | Cited motivation tied to the implemented core; no unsupported TPU speed/energy comparison |

The full protocol budgets baseline 4 + scans 1,536 + refinement 800 = **2340 calibration acquisitions**, plus 128 held-out probes to verify both before and after = **2468 total**. Four parallel coherent outputs are assumed. Repeats, reference scans, separate characterization and inference workloads add acquisitions. This protocol is now implemented and logged in the [phase-only experiment](../../results/pdr_phase_only/README.md); the earlier combined-error pilot is refinement-only. Thermal/splitter ensembles and the inference comparison remain pending.

Read the [calibration/inference contract](../design/calibration-and-inference-protocol.md) for the exact algorithm, metric, fixed splits, and budget. The terminal scans optimize measured end-to-end response; they do not claim isolated internal phase identification. Read the [master plan](../project-execution-plan.md) for all work packages.

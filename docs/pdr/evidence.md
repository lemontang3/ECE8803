# PDR evidence register

Updated October 29, 2026. Status distinguishes generated evidence from planned work.

| Item | Status | Evidence / limitation |
|---|---|---|
| Instructor feedback mapped into plan | Documented | [Feedback checklist](feedback.md) |
| PDK and 16 examples available | Imported and source inspected | [Package notes](../design/course-package.md); runtime not reproduced |
| Analytical MZI phase sweep | Generated and sanity-checked | [Figure/data](../../results/initial_reference/README.md); lossless balanced analytical model |
| Ideal four-mode Fourier transform | Generated and sanity-checked | Relative complex-matrix error 4.32e-13; no device validation |
| Initial imperfect-chip calibration | Partial, budget-limited | Held-out error 51.80% → 18.12%; one assumed lossless/noiseless chip; refinement only |
| Initial calibration budget | Counter corrected and checked | Duplicate baseline removed; 200 observations / 800 acquisitions; both held-out conditions add 128 equivalent acquisitions |
| Common-phase diagnostic | Generated | Phase-aligned matrix error 25.19% → 15.61%; diagnostic only, no amplitude normalization |
| Full phase-sweep + refinement protocol | Planned | Initial sweep/identification stage not implemented |
| Four-port MZI PDK/SAX validation | Pending | True project cell and active models required |
| Full schematic and dimensioned floorplan | Pending | No project die dimensions verified |
| Fabrication/thermal ensemble study | Planned | One sensitivity example does not establish process robustness |
| Inference accuracy comparison | Planned | No inference results yet |
| DRC | Pending | Rule deck absent from supplied ZIP; check current course resources |
| Final slides and rehearsal | Pending | [Presentation plan](../../presentation/README.md) |

## What the current results support

The mathematical mesh can reproduce the chosen Fourier target, and bounded refinement improves one simulated imperfect response. The experiment does not establish hardware feasibility, convergence, <5% error, median recovery across devices, or inference accuracy. Those remain separate checkpoints.

The complete future-work scope and acceptance criteria are in [the master plan](../project-execution-plan.md); the corrected full-protocol budget is in [the experimental contract](../design/calibration-and-inference-protocol.md). Current reference code/results are assistant-generated learning aids pending team reproduction and development of submitted work under course policy.

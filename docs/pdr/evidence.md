# PDR evidence register

Updated October 29, 2026. Status distinguishes generated evidence from planned work.

| Item | Status | Evidence / limitation |
|---|---|---|
| Instructor feedback mapped into plan | Documented | [Feedback checklist](feedback.md) |
| PDK and 16 examples available | Runtime self-test passed | All 23 course cells build; separate Python 3.12 environment and lockfile |
| Analytical MZI phase sweep | Generated and sanity-checked | [Figure/data](../../results/initial_reference/README.md); lossless balanced analytical model |
| Ideal four-mode Fourier transform | Generated and sanity-checked | Relative complex-matrix error 4.32e-13; no device validation |
| Initial imperfect-chip calibration | Partial, budget-limited | Held-out error 51.80% → 18.12%; one assumed lossless/noiseless chip; refinement only |
| Initial calibration budget | Counter corrected and checked | Duplicate baseline removed; 200 observations / 800 acquisitions; both held-out conditions add 128 equivalent acquisitions |
| Common-phase diagnostic | Generated | Phase-aligned matrix error 25.19% → 15.61%; diagnostic only, no amplitude normalization |
| Terminal scans + refinement protocol | Implemented for one phase-only case | [Logged experiment](../../results/pdr_phase_only/README.md): 21.74%→5.93% held-out raw error, 2340+128=2468 simulated acquisitions; budget exhausted |
| Four-port MZI geometry/SAX integration | Passed with behavioral fixtures | [50 complex-response tests](../../results/pdk_validation/README.md); two controls, actual extracted connections; physical parameters remain uncharacterized |
| Full-system and hierarchical schematic | Reference figures generated | [System boundary and six-MZI hierarchy](../../results/pdr_schematic/README.md); 16 core control commands and logical pad mapping; external blocks behavioral |
| Dimensioned preliminary floorplan | Placement concept generated | 4.40 × 1.60 mm estimate from measured cell envelopes and explicit reserves; 36 pads / 14 optical landings conditional; routing, physical coupling structures and DRC pending |
| Fabrication/thermal ensemble study | Planned | One sensitivity example does not establish process robustness |
| Inference accuracy comparison | Planned | No inference results yet |
| DRC | Pending | Rule deck absent from supplied ZIP; check current course resources |
| Final slides and rehearsal | Pending | [Presentation plan](../../presentation/README.md) |

## What the current results support

The mathematical mesh reproduces the chosen Fourier target. A true four-port MZI builds in the course environment, and its layout-derived SAX response agrees with the matched analytical model in 50 cases. The complete scan-plus-refinement protocol improves one phase-only simulated chip, while remaining above the provisional 5% benchmark at its fixed budget. The diagrams connect this evidence to an explicit system boundary and preliminary placement concept.

These results do not establish characterized coupler/heater behavior, routed full-mesh agreement, electrical continuity, hardware feasibility, optimizer convergence, median recovery across devices, inference accuracy, or DRC cleanliness. Those remain separate checkpoints.

The complete future-work scope and acceptance criteria are in [the master plan](../project-execution-plan.md); the corrected full-protocol budget is in [the experimental contract](../design/calibration-and-inference-protocol.md). Current reference code/results are assistant-generated learning aids pending team reproduction and development of submitted work under course policy.

The [PDR triage](triage-and-scope.md) prioritizes representative-cell validation, a complete schematic and a dimensioned floorplan. Broad ensembles/inference completion do not gate these essentials.

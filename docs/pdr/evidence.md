# PDR evidence register

Updated **November 1, 2026**. Generated evidence, physical validation and presentation readiness are separate states.

| Item | Status | Evidence / limitation |
|---|---|---|
| Instructor feedback | Addressed in behavioral plan/results | [Feedback checklist](feedback.md); physical-model follow-up remains |
| Course environment | Build self-test passed | All 23 supplied cells build; locked Python 3.12 PDK environment |
| Analytical MZI and Fourier programming | Numerical checks passed | [Historical reference](../../results/initial_reference/README.md); Fourier relative complex-matrix error 4.32e−13 |
| Four-port MZI geometry/SAX | 50 matched behavioral checks passed | [Cell evidence](../../results/pdk_validation/README.md); geometry is not physical characterization |
| Full routed bare core | Built, exported, reopened | [Core evidence](../../results/mesh_validation/README.md): 4.1159 × 0.311 mm, 24 drawn links/bypasses, 36 optical netlist connections; all internal optical ports accounted for |
| Full-core SAX consistency | 44 checks passed | Fourier + 12 random control settings + 31-point sweep; maximum complex-entry difference 3.24e−16; routes use phase-neutral/lossless fixtures |
| System and hierarchy | Figures available | [Shared source/encoder/IQ receiver and six-MZI hierarchy](../../results/pdr_schematic/README.md); four optical inputs/outputs and 16 core commands |
| Full-die floorplan | Revised **placement concept** available | [5.4 × 1.8 mm = 9.72 mm²](../../results/mesh_validation/PLACEMENT_CONCEPT.md); 36 pad / 14 optical reservations; fanout, metal routing and coupling structures unbuilt |
| Calibration/variation study | 20 unique cases; logs audited | [Study](../../results/pdr_study/README.md), [audit](../../results/pdr_study/audit.json); 50,444 acquisitions; 19 refinement budgets exhausted |
| Frozen inference | Executed, including adverse outcomes | Ideal 29/30; all five combined devices worsen by one example; thermal-only 29→26; one phase-only device improves by two |
| Physical simulation preparation | Runbook, LSFs and coupler GDS ready | [FastX checkpoint](../simulation/fastx-runbook.md); **not executed in licensed MODE/FDTD** |
| Optical/thermal physical parameters | Pending | No extracted neff, full-coupler S-matrix, heater phase/power or physical thermal matrix yet |
| Full electrical/fiber routing and DRC | Pending | Terminal/pad reservations are not electrical-continuity proof; supplied ZIP has no DRC deck |
| Presentation and team readiness | Review draft; final checks pending | [PowerPoint](../../presentation/output/ECE8803_PDR_Review_Draft.pptx) / [PDF](../../presentation/output/ECE8803_PDR_Review_Draft.pdf); 7 main + 7 backup slides, 7:30 content + 0:30 buffer; all-slide visual and package checks passed; team application check and rehearsal still required |

## Current behavioral results

All scenarios use a fixed Fourier target, noiseless coherent readout, continuous bounded phase commands and no optical loss. Phase offsets have assumed Gaussian σ=0.10 rad; splitter errors have assumed σ=0.03 absolute power fraction; thermal coupling is symmetric nearest-index c=0.02. None is a measured process distribution.

| Scenario | Unique devices | Raw held-out field error, before → after | Inference correct/30, before → after |
|---|---:|---:|---|
| Nominal | 1 deterministic | 0.00% → 0.00% | 29 → 29 |
| Phase-only | 5 stochastic | **16.80% → 5.15%** medians | [29,29,29,27,29] → [29,29,29,29,29] |
| Splitter-only | 5 stochastic | **5.13% → 2.40%** medians | All 29 → 29 |
| Thermal-only | 1 deterministic | **45.08% → 13.74%** | 29 → 26 |
| Combined | 5 stochastic | **45.12% → 11.75%** medians | [29,29,29,28,28] → [28,28,28,27,27] |

Three additional unique thermal-sensitivity cases hold seed-42 phase/split errors fixed and vary c; the matching c=0.02 combined case is reused. This gives **20 unique cases**, not 25 independent devices. Nominal/thermal-only seed aliases are identical devices, so neither forms an n=5 ensemble. Correct-count lists follow seeds 40–44. See [source summary](../../results/pdr_study/summary.json) for the complete results.

The provisional <5% raw-output criterion is the **lossless phase-only benchmark** defined in the [protocol](../design/calibration-and-inference-protocol.md); its 5.15% median misses that objective. Ideal zero-error programming is a separate numerical correctness check. Lower optical error does not guarantee better classification: retain the combined and thermal-only degradations, and do not select a favorable thermal-sweep point as the general inference conclusion.

Each case allows 2,340 calibration + 128 held-out verification = **2,468 acquisitions before inference**. The two 30-example inference conditions add 60, giving **2,528 maximum**. Actual total is 50,444 because the nominal run stops earlier. These are simulated acquisitions, not elapsed hardware time or noisy independent observations.

## Limits and immediate next evidence

The core checks establish drawn connectivity and agreement under matched behavioral fixtures. Real route lengths are unequal; propagation phase/loss and physically characterized couplers/heaters must replace the fixtures before physical accuracy is claimed. The full-die image is a placement reservation, not a routed full chip or DRC signoff.

Next, follow the [FastX runbook](../simulation/fastx-runbook.md): MODE setup inspection → selected mode and convergence → coupled-guide supermodes → full-coupler FDTD only after geometry/resource review. Review and rehearse the presentation as a team. CDR/final work includes physical-model integration, loss/noise studies, full routing, DRC and revised evidence.

Historical `initial_reference`, `pdr_phase_only` and `pdr_schematic` results remain intact. Their one-device results and 4.4 × 1.6 mm floorplan must not be presented as the current study or die estimate. Assistant-generated reference artifacts remain learning/review aids; team reproduction alone does not establish authorship of submitted code or writing.

# CDR slide text (DRAFT, 2026-11-20): Calibration-Aware 4x4 Photonic Linear Processor

15 min + 5 Q&A. Twelve slides, about 75 s each. Every presenter speaks. Suggested split: layout and behavioral study (you), coupler and thermal (Sharanya), the rest as the team agrees. Items in [brackets] are things only the team knows. All v2 numbers are **provisional** (simulation settings not yet confirmed); say so on the slides.

Files for the figures: `layout_optical_error_by_scenario.png`, `layout_inference_by_scenario.png`, `layout_thermal_sensitivity_seed42.png` (from `results/cdr_study_layout`); the PDR figures from `results/pdr_study`; a KLayout screenshot of the full die and of the west edge.

---

## 1. Title (30 s)
**On slide:** project title; team; "CDR, [date]"; one line: "A 4x4 photonic linear processor with measurement-based calibration".

## 2. Response to PDR feedback (75 s)
**On slide:** table "PDR feedback | What we did | Evidence".
- [PDR feedback item 1: insert the instructor's wording] | [response] | [evidence]
- [item 2] ...
- Rows you can fill now from the work: "Layout not yet drawn" -> full-die draft layout with routed heater pads and edge couplers; "Coupler was an ideal model" -> simulated v2 coupler data in the model (provisional); "Thermal coupling was assumed" -> thermal table and heater geometry replace the assumed 2% (negligible at the layout spacings, see slide 6); "Behavioral study used assumed parameters" -> re-run on the v2 coupler with loss; PDR results kept unchanged.
- Row to state honestly: "Loopback / reference structure" -> scoped out; fiber and coupler loss cannot be separated from circuit loss in a measurement.
**Say:** we kept every PDR result and added a separate, labelled CDR study; the adverse PDR outcomes are still in the results.

## 3. Architecture (75 s)
**On slide:** schematic: 4 inputs -> 6 MZIs in a rectangular mesh (channel pairs (0,1),(2,3),(1,2),(0,1),(2,3),(1,2)) -> 4 output phase shifters -> 4 outputs. "16 phase controls (theta, phi per MZI, plus 4 output phases)". Directional couplers (gap 0.236 um, length 20 um). Target: fixed 4-point Fourier transform; calibration uses terminal measurements only.
**Say:** the controller never sees the chip's internal errors; it sees four complex outputs for each applied input. One acquisition = one input vector, four complex outputs. The model structure matches the layout (checked against the heater positions).

## 4. Near-final layout (90 s)
**On slide:** KLayout full-die screenshot with callouts.
- 5.4 x 1.8 mm die; mesh core, 32 heater terminals routed to 32 pads on M3 (14 top, 14 bottom, 4 extra), 16 edge couplers (4 used + 4 spare per edge).
- Checks run (geometry, not DRC): no waveguide crosses another; heater lines 2.5 um wide, 200 um long; each in-MZI heater has a parallel arm 30.0 um away; output heaters 100 um apart; M3 sits 2.98 um above the waveguide core.
- Stated limits: DRC not run (instructor reported it is not required; written confirmation [to attach]); pad traces cross waveguides under M3 (reported acceptable); output electrodes over output waveguides is an open decision; no loopback.
**Say:** these are geometry checks and a layout we can open and inspect, not an optical or electrical measurement.

## 5. Coupler data (v2, provisional) (75 s) [Sharanya]
**On slide:** split ratio and loss versus wavelength (1500 to 1600 nm); callouts at 1550 nm.
- At 1550 nm: cross-coupled power 0.46 (not 0.50), excess loss 0.19 dB, cross/through phase 0.496 pi, reflection about -19 dB.
- Across 1500 to 1600 nm the split moves from 0.29 to 0.64 and the loss from 0.07 to 0.39 dB.
- Loss composition at 1550 nm: 4.2% of the power = 2.5% reflected + 1.6% radiated. The -19 dB reflection is unexplained; if it is a numerical artifact the loss is closer to 0.07 dB. A finer-mesh convergence run is in progress [add result if it arrives].
- Status: ripple in k is about +/-0.03 (0.460 raw, about 0.45 smoothed); the mesh model uses 1550 nm only; geometry is the exact layout cell (gap 0.236, L 20), 3D FDTD.
**Say:** the coupler is neither balanced nor flat over wavelength; that is a design shortfall, not a calibration problem.

## 6. Thermal crosstalk (75 s) [Sharanya]
**On slide:** table of temperature-ratio versus distance (0, 10, 20, 30, 50, 100 um from the table) with the layout distances marked: 30 um (in-MZI arm) and 100 um (output heaters). Plot of the thermal sensitivity.
- Table value at 30 um: 7.5e-4 of the heated arm; at 100 um: 5e-11.
- Result in the model: heaters do not couple measurably; each in-MZI heater only reduces its own control by 7.5e-4 (heating its own passive arm).
- PDR assumed 2% between neighbours; that is about 27x the 30 um value. Only a coupling about 100x the layout value brings back PDR-like thermal errors.
- Method: 2D finite-difference calculation validated against a Lumerical HEAT run at 30 um (8.4e-4 vs 8.2e-4 K/mW); Si substrate held at 300 K, 6 um BOX + cladding, 200 um heater. Heater uses Al properties (TiN not in the material database).
- Status: the earlier analytic estimate (3% at 30 um) appears superseded [get written confirmation]; P_pi about 19 mW (finite-difference) vs about 29 mW (HEAT, mesh being refined) [update when refined].
**Say:** thermal crosstalk is not what limits us; the layout spacing handles it.

## 7. Baseline and stressed simulation (90 s)
**On slide:** table, raw held-out field error median before to after, plus Iris correct of 30.

| Scenario | PDR (lossless, ideal couplers) | CDR (v2 coupler, layout thermal) |
|---|---|---|
| nominal | 0.0 to 0.0%, 29 | 16.1 to 13.1%, 27 |
| phase only (n=5) | 16.8 to 5.15%, 29 | 23.7 to 13.9%, 27 to 28 |
| splitter only (n=5) | 5.13 to 2.40%, 29 | 16.8 to 13.5%, 27 |
| thermal only (n=1) | 45.1 to 13.7%, 26 | 16.3 to 13.3%, 27 |
| combined (n=5) | 45.1 to 11.8%, 27 to 28 | 25.0 to 14.5%, 27 to 28 |

- Footer: "Behavioral model; assumed phase offset 0.10 rad, split error 0.03; five fixed seeds; one target; single wavelength; no noise. Not a measurement."
- PDR phase-only median 5.15% is above the 5% objective; say so.
- No case below 5% raw in the CDR study; all 20 hit the 2,528-acquisition budget.
**Say:** the PDR study reproduces exactly in the new code (largest difference 8e-13), so the comparison is like for like.

## 8. Loss budget (90 s)
**On slide:** table "Item | Value | Status".
- Coupler excess loss 0.19 dB each; 4 to 8 couplers per path (6 on average); mean mesh loss 1.14 dB.
- Included: coupler loss only. Not yet included: waveguide propagation, bends, edge couplers (2 facets), heater loss, reflections [fill from the course or PDK; otherwise show as labelled assumptions].
- Labelled assumptions (simulation owner, not sourced): about 2-3 dB/cm propagation, about 0.01-0.02 dB per 90 degree bend, about 1.5-3 dB per edge-coupler facet. Facet-to-facet length 5.3 mm, so routing alone adds roughly 1.1-1.6 dB and two facets 3-6 dB at these assumptions.
- What-if: if the coupler loss is 0.07 dB (reflection is an artifact) the mesh loss is 0.42 dB and raw error after calibration is 6 to 9%, still above 5% [label as exploratory].
- Calibration cannot recover loss: with only the v2 loss and an ideal split, error stays 12.5%.
- A 5% raw target needs about 0.45 dB mean loss, about 0.07 dB per coupler.
**Say:** raw error counts loss as error by design; we report loss separately.

## 9. System performance versus targets (90 s)
**On slide:** table "Target | Result | Met?".
- Matrix error below 5%: raw: no (13 to 15%); normalised by transmission: nominal 4.99%, error cases 6 to 8.4% (post hoc metric; not met for error cases).
- At least 2x median recovery (before/after): raw 1.2x to 1.7x (not met); normalised 2.0x to 3.0x (met in these runs; metric chosen after seeing results).
- Acquisition budget: 2,528 per case (met; all cases used it).
- Model-based bound from the simulation owner (coupler model known): normalised 1.5% (Fourier), median 2.0% (max 3.0%) over 10 random unitaries [her script, not shown here].
**Say:** be explicit that the normalised metric was added after seeing the first v2 results and that the raw metric is the frozen one.

## 10. Iris demo (60 s)
**On slide:** `layout_inference_by_scenario.png`; line: "Frozen hybrid classifier: fixed Fourier transform, readout trained once on the lossless model".
- Ideal test accuracy 29/30. After calibration with the v2 coupler: 27 to 28 of 30.
- Matrix error recovery does not guarantee classification recovery; the readout was trained without loss, so loss and imbalance cost one to two examples. Each example is 3.3 percentage points; 30 test examples only.
- Not a trained optical network and not a speed or energy claim.

## 11. Risks and path forward (60 s)
**On slide:** short table "Risk | Next step".
- Loss: lower coupler loss (target about 0.07 dB each), fill the loss budget, measure routing and edge-coupler loss.
- Coupler balance and wavelength dependence: re-simulate or redesign; DC versus MMI [team decision].
- Calibration: thermal-aware or model-aware calibration; larger budget [post-CDR].
- Layout: output electrodes over output waveguides [decision]; loopback out of scope; DRC not run [confirmation].
- Open data: v2 settings and convergence; thermal table notes; propagation and edge-coupler loss.

## 12. Conclusions and questions (60 s)
**On slide:** three bullets, two questions.
- Layout is drawn, routed and inspectable; the model matches it.
- Loss, not thermal crosstalk or coupler imbalance, sets the error floor: about 12% raw at 1.14 dB mean loss.
- The 5% target is met only in a loss-normalised, model-based sense, not by blind calibration under assumed errors; we state this plainly.
- **Question 1 for the panel:** should the accuracy target be defined on raw error or on loss-normalised error, given about 1 dB of mesh loss?
- **Question 2 for the panel:** is metal over an output waveguide (output electrodes, 0.88 um above the core) acceptable, or should we move it?

---

## Things not to claim
- DRC-clean or DRC-passed; physical characterisation; yield or robustness from five devices; "error reduced to 5%" for the v2 calibration; the v1 coupler numbers; the owner's 1.5 to 3% figures as our own calibration result (cite them as hers).
- That the thermal table is a HEAT run until she confirms what it is.

## Numbers to double-check before presenting
Every value above comes from `results/cdr_study_layout/summary.json`, `results/pdr_study/README.md` (PDR) and the loss-budget draft; re-read each against those files, and replace any v2 number if the simulation owner changes the file.

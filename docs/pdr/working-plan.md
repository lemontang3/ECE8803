# Calibration-aware 4×4 photonic processor: PDR working plan

Updated 2026-10-29 for Aparnaa Iyer, Sharanya Dattacharya, and Tanmay Gupta. This is a planning aid for team discussion, not a report of completed simulations. The submitted proposal has not been edited.

## Deadline and working schedule

Tanmay confirmed that the PDR is Tuesday (November 3, 2026) and the team has not yet performed simulations or layout. Prioritize a defensible preliminary design over claiming a completed processor.

| Date | Priority | Concrete checkpoint |
|---|---|---|
| Thu Oct 29: setup | Inspect received course code and agree interfaces | PDK/examples received; system boundary and MZI port/control diagram agreed |
| Thu Oct 29 | Validate one MZI and start layout in parallel | Analytical phase-sweep response; first registered four-port cell or a precisely documented implementation obstacle |
| Fri Oct 30 | Connect models to the course workflow | MZI SAX response compared with the analytical limit; initial six-MZI mathematical model checked on simple transforms |
| Sat Oct 31 | Produce circuit evidence and rough floorplan | Ideal four-mode results; one fixed error scenario; approximate chip dimensions, I/O and heater access |
| Sun Nov 1 | Attempt a small calibration demonstration and assemble slides | Before/after result if validated; otherwise clearly labeled calibration procedure/budget; draft deck with actual figures |
| Mon Nov 2 | Review evidence and rehearse | Check model assumptions, figure labels, schematic completeness, and timing; freeze main presentation content |
| Tue Nov 3 | Present | Eight-minute presentation with all members speaking; backup material and focused questions |

Suggested parallel responsibilities, for the team to agree: Tanmay owns the mathematical model/calibration; a second member owns the MZI layout and PDK integration; a third owns architecture, verification tracking, and presentation assembly. All should understand the complete signal path. These are proposed responsibilities, not assignments accepted by teammates.

Minimum credible evidence target: one validated MZI response, a checked ideal four-mode transfer model, a complete hierarchical schematic, and a dimensioned preliminary floorplan. A before/after calibration example is desirable. A completed inference study, large variation ensemble, full-chip electromagnetic simulation, and final DRC-clean layout are later work; disclose their status. The inference experiment design still belongs in the PDR response to feedback.

If course code is unavailable, mathematical modeling and schematic design can proceed independently, but label those results as analytical/behavioral. Do not present them as PDK-validated or device-extracted evidence. If MZI implementation is still blocked on Friday, seek specific instructor/TA guidance while continuing the model and floorplan. Do not spend the remaining days silently debugging an unsupported cell.

## Verified requirements

The PDR handout specifies **8 minutes maximum presentation, followed by 2 minutes of feedback/questions**. All members must present. Its suggested section timings add to 10 minutes, so use the eight-minute limit instead. Required content: recap, full system architecture and targets, complete hierarchical schematic with optical/electrical interfaces, initial component/circuit results, estimated die area and floorplan/routing/DRC plan, and risks/questions. Partial results are acceptable when clearly labeled. Review criteria are functional completeness, simulation validity, and layout readiness.

Source: `ECE_8803_PAI_PDR_Guidelines.pdf` (course handout), pages 1–2.

## What the PDK tutorial changes

- The supplied PDK is `pai_pdk.PDK`, derived from gdsfactory's Generic PDK, not an independently characterized foundry process. It defines no new layers, cross-sections, or design rules of its own (page 5).
- The project may use `pai.CELLS` and custom cells registered with `register_cell()` (page 33). Obtain and inspect the actual `pai_pdk.py` and course example notebooks before implementation or choosing dependency versions.
- The documented `mzm()` has one optical input and one output, with PN and thermal arms (page 17). It is not directly the universal two-input/two-output MZI required by our mesh. Inspect its implementation; construct/register a suitable four-port cell with approved or registered couplers and phase shifters.
- Thermal phase shifters are available (page 16). They are the proposed starting point for static weight programming; encoding speed is a separate external-system question. Heater length alone does not establish phase range, power, or crosstalk.
- The course workflow connects scripted layout to SAX using the extracted netlist (page 28). Active elements require custom bias-dependent models; passive defaults alone do not simulate tuning (page 32).
- DRC rules were still forthcoming when the tutorial was written. Check Canvas for a later rule deck. DRC runs in KLayout; no supplied LVS script is promised (page 34). Independently check that the layout-derived netlist and optical response match the intended schematic.

Source: `ECE_8803_PAI_PDK_tutorial.pdf` (course handout). Example die sizes and pitches in the tutorial are examples, not mandatory dimensions.

## Proposed architecture and model boundary

Retain the committed unitary processor, y = Ux, with six MZIs and boundary phase controls. A conventional parameterization uses two adjustable phases per MZI plus four output phases: 16 controls before any justified redundancy reduction. Show their actual placement and independent electrical connections in the schematic.

On chip: four coherent optical channels, MZI mesh, phase shifters, routing, fiber interfaces, heater contacts/pads, and separate MZI/loopback reference structures. Off chip: coherent light source, complex-amplitude input encoder, reference-assisted four-channel receiver, and control electronics. Represent each external block with explicit assumptions and interfaces.

A single lossless mesh implements a unitary matrix, not arbitrary weights. Imperfections produce a generally nonunitary transfer matrix T. Four basis inputs reconstruct T only if the receiver measures complex fields with a consistent reference; output powers alone do not establish relative phase. Preserve this distinction in every plot.

Proposed tool allocation: Python for analytical references and calibration logic; MODE/FDTD for selected component parameters and convergence studies; gdsfactory/pai_pdk for layout; SAX for the layout-derived circuit; KLayout for inspection/DRC. INTERCONNECT may provide an independent circuit comparison. Present this as a workflow refinement from the proposal and confirm course expectations.

## Turn instructor feedback into testable work

### Calibration algorithm and measurement budget

Proposed first implementation, subject to a working phase/readout model:

1. Sweep each control across its declared accessible range at 24 settings, holding other controls at recorded settings. Use four coherent basis probes at each setting and collect all four complex outputs. Fit local response curves to initialize the control mapping. An isolated test MZI can validate the response model, but does not alone identify every phase inside the mesh.
2. Apply a bounded derivative-free full-mesh refinement, initially Powell, minimizing complex-field matrix error against the target. Cap the stage at 200 complete objective evaluations, including baseline/final assessments. Count actual evaluations rather than optimizer iterations. “Full-mesh” means joint circuit calibration, not a guarantee of a global optimum.
3. Test on 64 normalized held-out input vectors. Keep these out of calibration. Record failure to reach a target as a result.

Define one acquisition as one applied input vector at one control setting, with all four output fields read in parallel against a stable reference. Under this idealized receiver assumption:

| Stage | Acquisition ceiling |
|---|---:|
| Initial sweeps: 16 controls × 24 settings × 4 probes | 1,536 |
| Full-mesh optimization: 200 evaluations × 4 probes | 800 |
| Held-out verification: 64 vectors | 64 |
| Total calibration plus verification | 2,400 |

Calibration alone is capped at 2,336 acquisitions. This is a proposed simulation budget, not measured lab time. Report repetitions, reference scans, receiver phase stepping, retries, and extra characterization separately; they increase physical acquisition cost. With R repeated acquisitions per probe, these nominal counts multiply by R. Track settling time separately. Simulation access to the true internal error parameters must not be passed to the calibration routine as hidden knowledge.

### Fabrication error and thermal coupling

Use the same virtual chip before and after calibration: draw its imperfections once, then hold them fixed. Initial sensitivity scenarios below are deliberately assumed, not foundry statistics or claims of realistic yield:

| Parameter | Definition | Proposed sensitivity levels |
|---|---|---|
| Coupler imbalance | Power fraction k = 0.5 + delta, delta normal with zero mean; truncate k to [0,1] | sigma_k = 0, 0.01, 0.03, 0.05 absolute fraction |
| Static phase offset | Independent zero-mean normal offset at each modeled controlled phase | sigma_phi = 0, 0.05, 0.10, 0.20 radians |
| Thermal coupling | Neighbor-induced phase divided by that neighbor's commanded self-phase | c = 0, 0.02, 0.05, 0.10 |

For a first static model use phi_actual = phi_offset + (I + C) theta_command, where C has zero diagonal. Initially C_ij = c for declared neighboring heaters and zero otherwise; identify neighbors from the eventual floorplan. This is a linear sensitivity model, not a heat-equation solution. Replace assumptions with sourced or extracted parameters when available. Start with isolated sweeps, then selected combined stress cases; do not imply exhaustive sampling. Separately declare wavelength, loss, phase range, resolution, receiver noise, and reference stability.

### Small inference demonstration

Choose a four-feature classification task and constrain its photonic stage to the implemented unitary architecture. A suitable hybrid baseline is a unitary optical transform followed by a declared digital classifier. Train the model in software, freeze all learned weights and preprocessing, and compare ideal, imperfect uncalibrated, and calibrated optical stages on the same held-out test set. Calibration should use physical probe responses, not test labels. Do not retrain the digital classifier independently after each hardware change and call the difference calibration recovery.

Report baseline task accuracy, accuracy loss under imperfections, and recovery after calibration alongside optical error. Include split sizes and multiple fixed device seeds. A synthetic task is acceptable for development if labeled as such; it cannot substantiate a real application advantage. Inference results need not be fabricated to fill the PDR: show the experimental design if execution is pending.

### Photonic motivation

Use these sources already present in the supplied proposal text, with no TPU performance comparison:

- Shen et al.: coherent nanophotonic neural-network computation motivates the application. https://arxiv.org/abs/1610.02365
- Clements et al.: rectangular interferometer architecture motivates the mesh. https://arxiv.org/abs/1603.08788
- Hamerly et al.: component errors limit programmability; their modified architectures do not guarantee that our standard mesh corrects every error. https://arxiv.org/abs/2109.05367

## Evidence to produce, in order

1. **One real four-port MZI cell:** schematic/port table, layout, and active model. Verify connectivity and document control units/range.
2. **MZI response:** complex transmission and both output powers versus control. Compare the ideal limit with the analytical response and check power conservation in the lossless model. Then introduce explicitly modeled loss/imbalance. Distinguish analytical plots from device-extracted simulation results.
3. **Ideal four-mode reference:** identity, a permutation, and normalized four-point Fourier transform. Check U-dagger U = I and coherent-field outputs; matrix intensity images alone are insufficient.
4. **First imperfect case:** a fixed phase-offset case, then thermal coupling. Show output error before/after calibration and actual acquisitions used. Broader Monte Carlo study can follow.
5. **Floorplan:** place mesh, reference MZI, loopback, optical I/O, heater wiring and pads. Derive estimated width/height from geometry and routing allowance. Specify crossings, bend constraints, thermal spacing, and how off-chip coherent readout connects.

Keep absolute transmission separate from normalized accuracy. If fitting a common gain/phase for an accuracy metric, state how it was estimated and whether the modeled receiver can establish it. The proposal's <5% normalized RMS output error and twofold median error reduction remain objectives, not results.

## Eight-minute presentation structure

| Slide | Time | Evidence/message |
|---|---:|---|
| 1. Recap and changes | 0:35 | Four-mode unitary core; calibration question; identified course PDK |
| 2. Architecture and targets | 1:00 | Full system boundary and explicit optical/electrical interfaces |
| 3. Hierarchical schematic | 1:10 | Six-MZI mesh; expanded true 2×2 cell; control count and parameters |
| 4. Calibration and variation | 1:00 | Two-stage procedure, acquisition budget, assumed spreads/crosstalk |
| 5. Initial results | 1:50 | Labeled component and circuit evidence, sanity checks, comparison to targets |
| 6. Layout readiness | 1:10 | Dimensioned rough floorplan, routing/pads, netlist verification and DRC status |
| 7. Risks and decisions | 0:45 | Largest open risks, fallback, specific instructor questions |
| Buffer | 0:30 | Transitions |

Total: 8:00. Allocate speaking portions across all three members after agreeing ownership. Keep extra sweeps, derivations, and bibliography in backup slides. Useful instructor questions: accept this registered MZI implementation? Is SAX the expected primary circuit proof? Which active-model parameters and current DRC deck should we use? Is the proposed hybrid inference demo appropriate?

## Repository organization and current status

The course source and 16 examples are now available under `vendor/pai_pdk/`, with hashes and provenance. Source inspection is complete; runtime self-test and a project-specific four-port cell are still pending. Existing notebook outputs are instructor-provided examples, not team results. The source uses `straight_heater_metal`; the active-device example discusses an underlying `straight_heater_metal_undercut`. Determine exact model keys from the generated netlist in the working environment.

Use the root README for navigation, GitHub Issues for ownership/status, and `docs/pdr/evidence.md` for what can actually be claimed in the talk. Ownership stays flexible; dependencies and acceptance criteria determine the next work. Keep original course code unchanged and register project cells in `layout/`.

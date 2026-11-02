# Complete project execution plan

**Calibration-Aware 4×4 Photonic Linear Processor for AI Inference**  
Updated November 1, 2026 · Aparnaa Iyer, Sharanya Dattacharya, Tanmay Gupta

For current execution, the [PDR triage decision](pdr/triage-and-scope.md) narrows this semester plan to the immediate review. This is the master plan from the present starting point through PDR, CDR, and final submission. It defines the intended result, work sequence, evidence, ownership, and unresolved inputs. A task is complete when its acceptance evidence exists, not when its description or code exists. This plan does not claim that the design or presentation is finished.

**Read first:** [Your actions and why](your-actions.md). Technical contracts: [physical design/models](design/physical-model-contract.md), [calibration/inference](design/calibration-and-inference-protocol.md). Course obligations: [requirements and sources](requirements-and-sources.md). Actual progress: [evidence register](pdr/evidence.md).

## 1. The final result we are building

Deliver one single-chip design for a programmable four-mode **unitary** optical transformation, with six two-control MZIs and four boundary phase controls. Demonstrate how imperfections change its complex optical response, how calibration improves it within a stated acquisition budget, and what that improvement means for one small hybrid inference example. Reconcile the simulation with the laid-out circuit and deliver the required reviews, report, and GDS.

The central research question is: **How much computation accuracy can this small, physically specified mesh recover through observable, budget-limited calibration, and what errors remain?** An honest, well-explained limitation is a valid research outcome. We do not promise that every target or assumed device will meet the original <5% error objective.

### Scope decisions

| Item | Decision and reason |
|---|---|
| Mathematical function | y = Ux, U unitary. One mesh does not implement every arbitrary weight matrix. |
| Physical platform | Start with silicon TE and 1550 nm as a declared design assumption; validate installed cross-section and component models. Avoid adding SiN transitions without a demonstrated need. |
| Controls | Thermal programming of 16 phase settings; external data encoding. Heater response time does not determine optical data throughput. |
| On-chip | Six MZIs, boundary phase shifters, routing, optical interfaces, heater wiring/pads, standalone MZI and loopback references. |
| Off-chip | Shared coherent source, four-channel complex input encoder, reference/LO path, four coherent receiver channels, control/processing electronics. Model their limits explicitly. |
| Calibration access | Optical inputs and coherent terminal outputs; no assumed access to hidden internal phases or simulator truth. |
| Inference | Fixed photonic transform plus a small trained digital classifier. Call it a hybrid demonstration, not a complete all-optical neural network. |
| Outside committed scope | Fabrication/packaging, custom electronic circuits, a full AI accelerator, arbitrary nonunitary matrix hardware, energy/speed superiority over electronic systems. |

This compute-core direction is allowed by the project-outline handout. The proposed external-system boundary and registered project coupler/MZI should still be shown explicitly for instructor feedback.

## 2. Where we are now

The course package, proposal/comments and source requirements are mapped. All 23 teaching-PDK cells build in a locked Python 3.12 environment. The project four-port MZI passes 50 matched behavioral checks. The **routed bare core is 4.1159 × 0.311 mm**, with **24 drawn links/bypasses and 36 optical netlist connections**. Its extracted SAX circuit matches the analytical model in **44 checks** (13 settings plus a 31-point sweep), using phase-neutral/lossless route fixtures. Geometry and connectivity are checked; actual route phase/loss and physical coupling are not.

The full system/hierarchy figures and a revised **5.4 × 1.8 mm = 9.72 mm² full-die placement concept** are available. This reserves 36 pads and 14 optical interfaces; fanout, electrical routing, coupling structures and DRC are pending. The historical 4.4 × 1.6 mm sketch remains preserved but is superseded.

The [declared study](../results/pdr_study/README.md) contains **20 unique cases** and **50,444 audited acquisitions**. Phase-only, splitter-only and combined scenarios each have five stochastic devices; nominal and thermal-only each have one deterministic device. Three additional thermal-sensitivity cases complete the total. Median raw held-out errors are phase **16.80→5.15%**, splitter **5.13→2.40%**, combined **45.12→11.75%**; thermal-only is **45.08→13.74%**. The phase-only median misses the provisional <5% objective. **Nineteen** unique cases exhaust the refinement budget.

Frozen inference is executed: ideal **29/30**; one phase-only device improves by two examples, all five combined devices worsen by one, and thermal-only falls **29→26**. Report those adverse results alongside optical improvement. This is lossless/noiseless behavioral evidence with assumed spreads and index-neighbor thermal coupling, not physical robustness or acceleration.

The [FastX runbook](simulation/fastx-runbook.md), setup LSFs and exported coupler geometry are ready, but **no licensed MODE/FDTD result is claimed**. Next: inspect the empty-project MODE build, solve/refine the selected mode, then obtain a supermode estimate; full-coupler FDTD is conditional on resource/time review. No additional learning exercise must precede this first checkpoint.

Remaining PDR work is selected physical evidence, presentation export review and team rehearsal/understanding. The review draft is being assembled with 7 main and 7 backup slides; generation is not validation or submission readiness. CDR/final work includes physical model integration, real route phase/loss, physical thermal adjacency, loss/noise studies, complete optical/electrical fanout and DRC. Generated reference material must be used under the course's own-work/disclosure requirements. See the [evidence register](pdr/evidence.md).

## 3. Deliverables and completion levels

The [source matrix](requirements-and-sources.md) distinguishes course requirements from our proposed experiments. Project weight is 50% of the course: proposal 5%, PDR 10%, CDR 15%, final report/GDS 20%. Paper critiques/participation is a separate 10% category.

### PDR — Tuesday November 3, date supplied by Tanmay

Required review: at most eight minutes plus two minutes of feedback/questions, all members speaking. Show recap, full system architecture/targets, hierarchical optical/electrical schematic, initial component and circuit results, estimated die area/floorplan, routing/DRC plan, risks and questions.

Our evidence priorities:

1. A full system diagram and a true four-port MZI schematic with controls.
2. One analytical-versus-SAX component comparison, or a precisely labeled unresolved discrepancy.
3. A checked four-mode transform and initial imperfect/calibrated comparison.
4. A dimensioned preliminary floorplan based on placed geometry and interface counts.
5. An exact calibration procedure/budget and a defined inference experiment responding to feedback.
6. A rehearsal under eight minutes, with each teammate able to explain their figures.

The frozen inference comparison is now available and supplements the required architecture/component/circuit/floorplan evidence. A full variation ensemble and final DRC-clean chip are not prerequisites in the supplied PDR handout. Their status must be visible.

### CDR — confirm calendar deadline and latest handout

The syllabus specifies 10 minutes plus 5 minutes Q&A, Week 13, subject to newer instructions. Aim to show the complete circuit, two-stage calibration, paired variation results, inference demonstration, routed layout, meaningful physical verification, and resolved major design decisions. Present remaining performance limitations quantitatively.

### Final — confirm calendar deadline and submission portal

An **8–12-page IEEE Journal-format report** and separate **DRC-clean GDS**, with the circuit descriptions and verification results required by the syllabus. The report covers introduction, related work, methodology, experiments, results, discussion, and references. The final package also preserves reproducible source/models/data, environment versions, schematic/netlist, DRC and connectivity evidence, limitations, and an artifact manifest. Exact archive/file naming and upload formats beyond those supplied remain unconfirmed.

Design freeze, peer layout review, and a pre-tapeout checklist appear in the syllabus's Week 14 plan; final deliverables are Week 15. Do not convert these week numbers into invented calendar deadlines. Project submissions have no late-submission allowance in the supplied syllabus.

## 4. Work packages, dependencies, and definition of done

Ownership is flexible. Each active task should nevertheless have one named owner and one reviewer in GitHub. An owner can be any team member; the review should come from another person. Assistant help covers explanation, drafting, debugging, reproducibility checks, and review within the course's learning/authorship policy.

| ID | Work and why | Depends on | Acceptance evidence / location |
|---|---|---|---|
| W0 | Confirm current rules, deadlines, tool access. Prevent late format/process surprises. | Course access | Source ledger updated; current DRC deck identified or explicitly pending; CDR/final date and portal recorded. |
| W1 | Freeze architecture, ports, controls, metrics. Ensure code and layout describe the same device. | Existing proposal | System diagram, exact cell convention, 16-control map, external receiver contract; `docs/design/`. |
| W2 | Reproduce environments. Prevent notebook/runtime differences from invalidating comparisons. | Supplied package | Reference run repeated; separate PDK environment; 23-cell self-test log; exact versions. [Issue 1](https://github.com/lemontang3/ECE8803/issues/1). |
| W3 | Build/validate one physical MZI and models. Resolve the largest design risk before scaling. | W1,W2 | Registered coupler/MZI, 2 inputs/2 outputs, 2 controls, exported layout/netlist, complex response comparison; `layout/`, `models/`, `results/`. Issue 1. |
| W4 | Validate the four-mode mathematical and circuit hierarchy. Establish correct programming/port order. | W1; W3 for circuit comparison | Identity, permutation, Fourier and fixed random targets; power/phase checks; layout-derived response comparison. [Issue 2](https://github.com/lemontang3/ECE8803/issues/2). |
| W5 | Implement observable two-stage calibration and acquisition logging. Address the instructor's central comment. | W4, readout contract | Terminal coordinate scans + bounded refinement; best measured setting; raw/diagnostic errors; counts from one log; held-out checks. [Issue 3](https://github.com/lemontang3/ECE8803/issues/3). |
| W6 | Test errors individually, then together. Learn which limitations calibration can correct. | W5; geometry for physical thermal model | Fixed paired devices, stated spreads/loss/noise, budget curves, median/spread/failures; `experiments/`, `results/`. Issue 3. |
| W7 | Demonstrate inference impact. Connect optical accuracy to the stated AI motivation. | W4,W5; can prepare data independently | Frozen data split/preprocessing/readout; ideal/before/after test accuracy and correct counts; no label-based calibration. [Issue 4](https://github.com/lemontang3/ECE8803/issues/4). |
| W8 | Build a complete floorplan and routes. Prove area/interface feasibility. | W1,W3; rough planning can start earlier | Pads, fiber interfaces, test structures, dimensions, route lengths/crossings, heater distances, control map; `layout/`. [Issue 5](https://github.com/lemontang3/ECE8803/issues/5). |
| W9 | Verify physical/circuit consistency and DRC. A mathematical transform alone is not a validated chip. | W8, rule deck; W4 models | Re-extracted netlist response, optical/electrical continuity, actual DRC report, GDS reopen check, peer layout review. Issue 5 plus final verification task. |
| W10 | Build and rehearse PDR. Communicate evidence and get decisions efficiently. | W1 and available W3–W8 evidence | Seven main slides + backups; cited figures; three speakers; timed run; upload confirmation. [Issue 6](https://github.com/lemontang3/ECE8803/issues/6). |
| W11 | Integrate CDR feedback and freeze design. Prevent final report/layout disagreement. | W5–W9 | Feedback decisions logged, models/routing frozen together, final simulation rerun after changes. |
| W12 | Write/check/release final package. Make every claim traceable and submission complete. | W9,W11 | Report page/format check, exact GDS + checks, provenance manifest, team review/disclosure, submission receipt. |

The critical path is **W1 → W2/W3 → W4 circuit agreement → W8/W9**. Calibration and inference development can proceed using labeled behavioral models in parallel. Slides begin as a structure immediately and receive verified figures as they become available.

## 5. Technical acceptance rules

These are proposed project checks, not instructor-wide numerical thresholds.

- **Ideal numerical checks:** double-precision analytical unitarity and reference cases near numerical precision; use a declared tolerance such as 1e-10 for these simple tests. Do not apply that tolerance to noisy or extracted devices.
- **Circuit agreement:** under matched ideal models/reference planes, target relative complex-response disagreement below 1e-6. Investigate port order, phase convention, units, and double-counted propagation before changing this tolerance. For extracted models, report convergence and interpolation uncertainty separately.
- **Accuracy objective:** the provisional <5% raw output-error benchmark applies to the Fourier phase-only case: assumed σ=0.10 rad, balanced couplers, no thermal coupling/loss/noise, continuous bounded controls and stable coherent reference. Its current n=5 median is 5.15%, so attainment is not established. Ideal zero-error programming is a separate numerical check. Report raw error, common-phase diagnostic and throughput separately; freeze any future gain-normalized metric and expose the removed scale.
- **Calibration objective:** seek at least twofold median error reduction over a predeclared nonzero-error device ensemble. One seed or a zero-error baseline cannot establish this. Report no-improvement cases and budget exhaustion.
- **Inference:** require a fair frozen-model comparison, not a fabricated minimum accuracy or guaranteed improvement. Include the number of correct examples and dataset size.
- **Layout:** all intended paths and controls connected, dimensions derived from geometry, no undocumented dropped ports, supplied-rule DRC clean at final release, and optical behavior reconciled after routing.

### Calibration and inference decisions

The [full protocol](design/calibration-and-inference-protocol.md) fixes the experimental details. The baseline algorithm is a 24-candidate scan of each of 16 controls using terminal complex response, followed by bounded full-mesh Powell refinement. These scans find useful settings; they do not claim to identify individual internal phase offsets.

Budget: baseline 4 + scans 1,536 + refinement up to 800 = **2,340 calibration acquisitions**. Before/after verification on 64 held-out inputs adds 128 = **2,468 excluding inference**. Two 30-example inference evaluations add 60 = **2,528 maximum per unique case**, before repetitions, receiver/reference overhead or separate characterization. The current 20-case study logs 50,444 actual acquisitions; 19 exhaust refinement budget. The historical refinement-only pilot used a different budget and remains separately labeled.

The current inference demo uses Iris's four features, a persisted 90/30/30 stratified split, the fixed Fourier optical transform and a trained digital classifier on real/imaginary output features. Preprocessing and classifier selection use training/validation only; all parts remain frozen for device comparisons. This demonstrates calibration effects in a hybrid pipeline and makes no acceleration claim. Details and dataset citation are in the protocol.

### Physical details that cannot remain implicit

The [physical contract](design/physical-model-contract.md) specifies the two-control MZI convention and model interfaces. Reserve geometry for wiring and external access: a conservative independently wired core plus reference MZI has 18 heaters and therefore **36 pads**; fully accessible core/reference/loopback structures have **14 optical interfaces**. These counts are architecture-dependent planning choices, not fixed PDK requirements. Shared returns or reduced test access require an explicit redesign of the control/measurement plan.

Record every parameter as **extracted, course-supplied, literature-sourced, fitted, or assumed**. The PDK supplies geometry, not automatically measured loss, coupling accuracy, heater efficiency, or thermal interaction. A generic bend-radius default is not a verified fabrication rule.

## 6. PDR schedule and recovery decisions

Dates are America/New_York. Time estimates below are planning estimates, not guarantees. The priority order matters more than an exact hour allocation.

| Date | Required progress | If blocked |
|---|---|---|
| Sun Nov 1 | Start FastX MODE setup inspection; selected mode/convergence and coupled supermodes next. Review existing 20-case results and assemble the presentation in parallel. | Bring the exact setup/error screenshot back. Keep unfinished physical work labeled; full-coupler FDTD follows resource review, not a mandatory long run. |
| Mon Nov 2 | Freeze main slides; inspect PowerPoint/PDF, citations and claims; rehearse all three speakers twice; confirm upload instructions. | Preserve the eight-minute limit and required evidence. Do not replace rehearsal with broad new sweeps. |
| Tue Nov 3 | Final open-file check, presentation/submission and record feedback. | Keep a local PDF/source backup; confirm actual class/upload time from Canvas. |

After PDR, translate every instructor comment into a decision or issue within one day. Confirm CDR/final dates, then schedule physically grounded model integration, loss/noise experiments and full-layout verification backward from those deadlines. Reserve a team integration review before CDR and a submission buffer before final upload; do not assume project work can be submitted late.

## 7. Eight-minute talk and required evidence

| Slide | Time | What the audience sees | Question it answers |
|---|---:|---|---|
| 1. Problem and scope | 0:35 | Four-mode computation/calibration question and photonic references | Why this project? |
| 2. System and targets | 1:00 | Full on/off-chip diagram, receiver/reference path, target metrics | What does the entire system do? |
| 3. Circuit | 1:10 | Six-MZI hierarchy, expanded two-control cell, optical/electrical ports | How is it implemented? |
| 4. Calibration and errors | 1:00 | Observable two-stage algorithm, budget, parameter assumptions | What will be measured and optimized? |
| 5. Initial evidence | 1:50 | MZI comparison, mesh case, before/after error with limitations | What already works, and how do we know? |
| 6. Layout readiness | 1:10 | Dimensioned floorplan, pads/I/O, routing and DRC status | Can the circuit fit and be verified? |
| 7. Risks and requests | 0:45 | Two or three unresolved decisions, fallback, next milestones | What feedback do we need now? |
| Transition buffer | 0:30 | — | Total 8:00 |

Prepare backup slides for the matrix convention, acquisition calculation, inference split, parameter/provenance table, additional errors, and references. Slide titles should state the takeaway; each plot must identify model class, units, parameters, and generating experiment. Keep completed and planned work visibly distinct. The team must be able to answer why coherent readout is needed, why a standard mesh has limited error correction, and what DRC does not prove.

## 8. Risks, triggers, and fallbacks

| Risk | Trigger | Response |
|---|---|---|
| Environment reproduction differs | Teammate cannot reproduce the recorded build/checks | Compare the locked Python 3.12 environment and source hashes; preserve the exact failure while other work continues. |
| Custom MZI or coupler not accepted | Instructor rejects proposed wrapper/implementation | Adopt an approved four-port component approach and revalidate convention; never substitute the one-port MZM silently. |
| Calibration needs inaccessible internals | Method depends on true offsets or internal taps absent from layout | Use terminal-response scanning/refinement; add hardware only if explicitly designed and within scope. |
| 200 evaluations insufficient | Repeated budget exhaustion or >5% residual | Report error versus acquisition budget; improve initialization; retain bounded-budget comparison rather than hiding slow runs. |
| Some targets unreachable | Split imbalance creates persistent residual | Quantify restricted target set; consider 2-mode fallback with instructor agreement if core deliverability is at risk. |
| Thermal model lacks provenance | Only index adjacency or guessed efficiency available | Label sensitivity model; derive physical adjacency; seek course/extracted parameters; do not claim foundry accuracy. |
| Pad/routing area exceeds estimate | Actual routes cannot fit or violate clearance | Increase justified die area, rearrange interfaces, or explicitly simplify test structures; recalculate loss/thermal behavior. |
| DRC rules unavailable | No current rule deck found | State preliminary status, request deck, perform connectivity/geometry checks; no DRC-clean claim. |
| Inference unchanged or worse | Observed: all combined cases lose one example; thermal-only loses three | Report the full frozen comparison and optical metrics; do not select examples/seeds or retrain after each condition to manufacture recovery. |
| Limited time | Physical extraction or deck review threatens Monday rehearsal | Preserve required geometric/behavioral evidence, label missing extraction and stop broad sweeps; move remaining physical verification to CDR. |
| Team cannot explain result | Rehearsal exposes an unexplained assumption/code path | Reproduce and explain a smaller defensible result; revise submitted material under course authorship rules. |

Two-mode or fixed-transform fallbacks change the proposed scope and need instructor agreement. Missing target attainment alone is not a reason to hide results or silently change the design.

## 9. Repository, evidence, and final release

Use the README as the entry point. Keep original course files in `vendor/`; project cells/models in their own folders. Use one issue per bounded task, branches and reviewed pull requests for changes, and preserve provenance for every result. Do not merge unknown notebook outputs or transient simulation dumps into `main`.

Every run record should include: source commit, environment, scenario/target/seed, parameter values and units, model provenance, phase/reference convention, control bounds, acquisition log, optimizer termination, raw result arrays, plot generation, and known limitations. Keep physical simulation files out of routine Git history unless deliberately managed as artifacts. Record where large original files live and how to reproduce them.

The final release checklist:

- [ ] All course requirements mapped to actual artifacts; current deadlines/formats confirmed.
- [ ] Source code, custom cells, model dictionaries, environment versions, and reproducible run instructions preserved.
- [ ] Final optical/electrical schematic, control map, and layout-derived netlist consistent.
- [ ] Final routed circuit rerun; no stale pre-routing results presented as final performance.
- [ ] Component convergence/model discrepancy and parameter assumptions documented.
- [ ] Calibration budget, paired variation evidence, inference comparison, and failures reported.
- [ ] Final GDS reopened; actual supplied-rule DRC report reviewed; peer layout check recorded.
- [ ] IEEE-style report is 8–12 pages and all figures/references/claims checked.
- [ ] Team-created submitted materials reviewed under course AI/authorship policy with accurate disclosure.
- [ ] Final release manifest identifies the exact report, GDS, source revision, figures, and verification evidence.
- [ ] Uploaded files reopened/downloaded where possible; submission receipt/time recorded by the team.

## 10. Unresolved external inputs — finite list

1. Latest Canvas DRC deck and any updated setup/PDR/CDR instructions.
2. Exact PDR upload time/format, CDR calendar deadline, design-freeze deadline, and final deadline/portal.
3. Instructor feedback on the registered coupler/four-port MZI and behavioral external coherent receiver.
4. Available component/heater physical parameters, or acceptance of clearly stated sensitivity assumptions.
5. MODE/FDTD access through FastX is confirmed; first setup/run acceptance and resource limits still need the actual licensed session. HEAT or sourced heater-model availability remains open.
6. Interpretation of permitted AI assistance for the team's own submitted code/writing if any ambiguity remains.

None of these should be filled with invented values. Each has a specific action in [your checklist](your-actions.md); independent mathematical and layout preparation can continue meanwhile.

**Historical pilot only:** held-out vector outputs are computed from the cached noiseless transfer matrices, not freshly acquired. The 128 figure is an equivalent acquisition cost for separate before/after measurements. Independent noisy/drifting receiver verification remains future work.

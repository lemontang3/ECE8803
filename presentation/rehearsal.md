# PDR rehearsal and questions

Use the [review deck](output/ECE8803_PDR_Review_Draft.pptx) with its [speaker notes](output/speaker-notes.md). The main talk has **450 seconds of content + 30 seconds of transition buffer = 8 minutes**. Assignments below are suggestions; preserve participation by all three members if changing them.

## Timing

| Slide | Speaker | Content time | Content-only cumulative time | Point to land |
|---|---|---:|---:|---|
| 1. Project and motivation | Aparnaa | 35 s | 0:35 | A programmable unitary core; calibration accuracy is the question |
| 2. System boundary | Aparnaa | 60 s | 1:35 | External coherent encoding/readout; accuracy and throughput are separate |
| 3. Six-MZI architecture | Aparnaa | 70 s | 2:45 | Six cells plus four boundary phases give 16 controls; explain the cell |
| 4. Calibration and budget | Tanmay | 60 s | 3:45 | Observable terminal scans, then budgeted local refinement |
| 5. Results and inference | Tanmay | 110 s | 5:35 | Optical improvement, missed target and adverse inference results |
| 6. Routed core and die concept | Sharanya | 70 s | 6:45 | Actual core geometry versus reserved interfaces and unfinished fanout |
| 7. Physical checks and questions | Sharanya | 45 s | 7:30 | Next evidence and focused instructor questions |

Reserve about 10 seconds for each speaker handoff and 10 seconds total for slide changes or a pause. The cumulative column excludes this buffer. The supplied PDR handout allows eight minutes for the presentation followed by two minutes of feedback/questions.

Suggested handoffs, in your own words:

- Aparnaa → Tanmay: “That defines the circuit and its sixteen controls. Tanmay will explain how we tune them using only terminal measurements.”
- Tanmay → Sharanya: “The behavioral results identify what calibration recovers and what remains unresolved. Sharanya will show the routed core and the physical checks next.”

Do not read every number or backup slide. Explain the diagram with a pointer, then state the main result in one sentence. If over time, shorten introductions and repeated definitions before cutting a limitation or adverse result.

## Defensible answers

**Is 45% error optical loss?** No. The primary metric is raw complex-field error, `||TX − UX||F / ||UX||F`, with a fixed phase and gain reference. It can exceed 100% because complex vectors can point in different directions. Throughput is separately `||T||F² / 4` for four unit basis inputs. Unity throughput follows from the lossless model; it is not measured physical insertion loss. Uniform attenuation would affect both throughput and raw field error.

**Can this mesh implement any neural-network weight matrix?** An ideal lossless mesh implements a unitary transformation. This demonstration programs a normalized four-point Fourier transform. A general matrix requires additional functionality, for example two unitary meshes and diagonal weights through an SVD construction; that implementation is outside the current core's scope. The frozen digital readout makes Iris a hybrid demonstration, without a measured speed or energy advantage.

**How do you observe internal phases without internal monitors?** We do not claim to identify them individually. Four known basis inputs reconstruct the end-to-end complex matrix using four parallel coherent receiver channels and a stable shared reference. Each coordinate scan varies one command and evaluates terminal error. Calibration receives observed fields and the target, not hidden phase, splitter or thermal errors. Powers alone would be insufficient for this measurement contract.

**What is the cost, and is Powell global?** Baseline 4 + `16 × 24 × 4 = 1,536` scan probes + at most `200 × 4 = 800` refinement probes gives **2,340** calibration acquisitions. Fresh before/after verification adds **128**, and inference adds **60**, for **2,528 maximum**. One acquisition assumes simultaneous observation of all four complex outputs. Powell is bounded local refinement; **19 of 20 unique runs hit the evaluation budget**. We retain the best measured setting and claim neither convergence nor a global optimum.

**Did calibration improve inference?** Not consistently. Phase-only has one improving device and four unchanged; splitter-only is unchanged. **All five combined cases lose one correct prediction**, and thermal-only falls **29/30 → 26/30**, even though optical error falls. Average field error and classification margin are different objectives. Thirty fixed test examples give 3.33 percentage points per changed prediction. Do not claim statistical significance or retune the protocol on these test outcomes. Preprocessing uses training data; validation selects the readout; its weights stay frozen and test labels never enter optical calibration.

**Did you reach the 5% goal?** Phase-only median error is **5.15%**; **2/5** devices are below 5%, so the provisional benchmark is not achieved across that study. Combined median error falls **45.12% → 11.75%**, with **0/5** below 5%. Nominal and thermal-only each represent one deterministic device; phase, splitter and combined scenarios each have five distinct devices. These are assumed sensitivities, not measured process yield.

**Why both 200 and 220 nm?** The course tutorial example uses a 200 nm core; the installed generic stack specifies 220 nm. The initial project script explicitly uses a 500 × 220 nm vertical-wall core in uniform silica as a simplification. The generic stack's sidewall and finite BOX require separate treatment. Confirm the intended stack, preserve the geometry label for each run, and do not present one thickness as evidence for the other.

**Has the chip been physically validated or passed DRC?** No. Analytical and layout-derived circuit checks establish mathematical/convention and connectivity consistency under stated assumptions. GDS export and reopen establish file readability. Phase-neutral routes and assumed couplers do not establish physical routed performance. The core is drawn; full-die interfaces, metal routing and supplied-rule DRC remain incomplete. Prepared MODE/FDTD scripts are not licensed simulation results. Coupled supermodes describe the uniform section; one full-coupler FDTD excitation provides one scattering column.

## Before the talk

| Task | What to do and retain | Why |
|---|---|---|
| Physical checkpoint | Follow the [FastX runbook](../docs/simulation/fastx-runbook.md); inspect geometry, then save native project, mode/data exports and mesh/domain comparisons | Supplies geometry-dependent evidence; a setup screenshot alone is not a result |
| Evidence review | Trace each claim through the [register](../docs/pdr/evidence.md), study and layout records; explain one result without notes | Makes the work understandable and defensible |
| Application check | Open all 14 slides in the actual presentation application and compare the PDF | Automated checks do not certify native rendering |
| Rehearsal 1 | Time an uninterrupted run; a teammate marks unclear claims and overruns | Finds explanations to shorten or repair |
| Rehearsal 2 | Ask the questions above, then repeat the whole talk under eight minutes | Checks shared understanding and reliable timing |
| Submission check | Confirm Canvas deadline/format; finalize contributions/disclosure; submit the intended file and retain the receipt | Completes the actual deliverable |

Freeze the main story on Monday, November 2. Add a later physical result only after inspecting its evidence and updating its status. Keep local PowerPoint and PDF backups. The team must develop and review submitted work under the course policy; reproducing generated artifacts alone does not establish authorship.

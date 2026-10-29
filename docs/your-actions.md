# Your actions: what to do, why, and what to bring back

The [master plan](project-execution-plan.md) holds the complete workflow. This page is the team's practical checklist. You do not need to solve every item alone, but each item needs a team owner. Time estimates are approximate; difficult setup or modeling work can take longer.

## First session: unblock and understand

### 1. Check Canvas for current project instructions — about 15–20 minutes

**Do:** collect any newer PDR/CDR handout, the DRC deck, installation updates, and exact upload deadlines/formats. The provided ZIP already contains the PDK and examples; do not spend time finding those again. Note the Canvas page or filename for each item.

**Why:** we know the PDR is Tuesday November 3 from your message, but not its upload time. CDR/final calendar dates and current DRC rules are still unknown. Old syllabus week numbers are not adequate submission instructions.

**Done when:** the team records the deadlines and supplies the files or explicitly records what is unavailable. No need to copy credentials, session exports, or unrelated course information.

### 2. Open the system/model with one teammate — about 30–45 minutes

**Do:** trace a complex input through the two couplers and phases of one MZI, then through the four-mode mesh. Use `models/README.md`, `models/mesh.py`, and the [physical contract](design/physical-model-contract.md).

**Explain aloud:** what θ and φ each control; why there are six MZIs and 16 commands; why the ideal lossless mesh is unitary and a lossy implementation generally is not; why powers alone cannot verify signed/complex outputs; which blocks are off-chip.

**Why:** these choices determine the circuit, calibration, and answers during questions. They cannot be delegated away by producing slides.

**Done when:** both people can sketch the signal path and identify the controls without reading a script. Record confusing points so we can work through them individually.

### 3. Reproduce the reference run — about 20–40 minutes after setup

**Do:** follow `experiments/README.md` and reproduce the current [two-stage phase-only experiment](../results/pdr_phase_only/README.md). Inspect `metrics.json` and the acquisition log: 4 baseline + 1,536 scan + 800 refinement acquisitions, plus 128 verification acquisitions, for 2,468 total; held-out raw error 21.74% → 5.93%, with a budget stop. Small numerical differences may occur across environments; investigate substantial differences. The earlier refinement-only combined-error pilot remains available as historical evidence.

**Why:** a figure is defensible only if the team understands how it was produced. The present results are assistant-generated learning/reference work, not automatically team-authored submission material.

**Done when:** a team member can explain the assumptions, acquisition count, raw versus phase-aligned errors, and why the 5% target is still unmet. Follow the course's authorship/disclosure rules when developing the team's submitted implementation; understanding alone does not establish authorship.

### 4. Claim three parallel workstreams — about 10 minutes

**Do:** one person claims PDK/cell/layout, one claims models/calibration, and one claims verification/inference/presentation integration. Use [GitHub Issues](https://github.com/lemontang3/ECE8803/issues); swap ownership when useful. Each artifact gets another teammate as reviewer.

**Why:** flexible roles still need clear handoffs. The floorplan owner must know the same 16 controls that the calibration owner programs.

**Done when:** every current critical-path task has an owner and a next artifact/checkpoint. There is no requirement that Tanmay personally own all modeling.

## Course/tool actions that may require you

### 5. Confirm the four design questions with the instructor/TA

Bring a diagram and ask:

1. Is our custom registered two-input/two-output MZI, built with a registered coupler and course thermal phase shifters, an acceptable use of the teaching PDK?
2. Is a clearly parameterized external coherent encoder/receiver acceptable for this unitary compute subsystem?
3. Which current DRC deck and phase-versus-power/loss parameters should we use? Where none are provided, are labeled sensitivity studies acceptable?
4. Is layout-derived SAX verification the expected circuit evidence, with Lumerical used for selected component extraction/comparison?

**Why:** these are scope/model decisions with direct consequences for your final chip. The already accepted compute proposal gives us a basis to proceed; these questions refine implementation. You send any message or ask in class unless you explicitly authorize us to send it.

**Bring back:** exact answers or course references. Do not wait for a reply to continue independent analytical tests and preliminary layout.

### 6. Run selected licensed simulations when needed

**Do:** establish access to the course MODE/FDTD environment through FastX. We will use one manageable checkpoint at a time: waveguide mode, selected splitter/coupler response, then an agreed variation/convergence check. Export numerical data and screenshots showing units/settings; preserve original simulation files outside routine Git history.

**Why:** geometry-dependent indices, coupling, dispersion, and loss require physical evidence beyond an ideal matrix model. Full-chip FDTD is unnecessary for the planned hierarchy. Heater power/crosstalk needs an appropriate thermal model or explicit assumptions, not an optical solver pretending to model heat.

**Done when:** each selected result includes geometry/materials, wavelength range, source/monitor definitions, mesh/boundary settings, convergence evidence, and the exported complex response needed by the circuit model. The exact procedure will follow the available tool and your screen, not guessed GUI instructions.

## Before presenting or submitting

### 7. Review, rehearse, and submit as a team

**Do:** by Monday November 2, each speaker reviews their figures and source assumptions, rehearses their section, and participates in two timed full runs. Keep the main talk under eight minutes. Check the slide export on another device and save a local backup. Confirm and meet the actual upload deadline.

**Why:** the review grades what the team can substantiate, not the number of plots. A polished claim that nobody can defend weakens the presentation.

**Done when:** all three speakers can answer the expected questions, every plotted result links to reproducible evidence, unfinished work is labeled, and the team has verified the submitted file/receipt.

### 8. Maintain the learning/authorship record

**Do:** keep brief notes on each person's implementation, simulations, review, and presentation contribution. Record assistance accurately and include the required disclosure. Use assistant-produced plans/reference code to learn and develop the team's work in accordance with the syllabus; do not simply submit generated material as your own.

**Why:** the syllabus permits assistance as a learning tool but retains team authorship requirements. Paper critiques are a separate task for which the syllabus prohibits AI generation.

## What assistance can cover without waiting on these actions

We can help specify interfaces and experiments, explain the matrix/device physics, prepare reproducible reference checks, debug implementations, examine exported simulation data, check layout/model consistency, review drafts, track evidence and task dependencies, and rehearse questions with you. Course access, licensed-tool sessions, instructor decisions, team-authored work, live presentation, and final submission checks remain explicit team responsibilities.

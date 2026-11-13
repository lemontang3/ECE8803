# Agent Handoff: Finish the ECE 8803 Photonics Project

> **Purpose:** Give a coding/research agent a bounded, evidence-first plan for advancing this repository toward the course's CDR and final deliverables. Read this before changing code or generating results.
>
> **Repository:** [`lemontang3/ECE8803`](https://github.com/lemontang3/ECE8803) (private), default branch `main`.
>
> **Important status caveat:** This handoff is based on the repository documentation and issue/PR information available on November 13, 2026. Project notes and issue updates often reflect a November 1–2 snapshot. First inspect the current branch, files, issues, and course instructions; reconcile newer information before treating any status or date below as current. Never invent course deadlines or claim an unrun simulation/signoff.

## Your assignment

Continue the **Calibration-Aware 4×4 Photonic Linear Processor for AI Inference** project. Make the smallest high-value, reviewable contribution that closes a real remaining acceptance criterion. Do not restart completed work or merely make the repository look finished. Establish what is still open, claim/coordinate a relevant GitHub issue with the team, implement or document the work, run the appropriate validation, and update the evidence register and issue with exact outcomes and limitations.

The project aims to demonstrate a four-mode coherent **unitary** transform, `y = Ux`, using six two-control Mach–Zehnder interferometers (MZIs) and four output phase controls. Calibration uses accessible terminal responses, not hidden internal simulator parameters. The inference result is a fixed optical transform plus a trained digital readout; describe it as a **hybrid inference demonstration**, not an all-optical neural network or accelerator performance result.

## Read these first

1. [`README.md`](README.md) — entry point, current evidence and repository map.
2. [`docs/your-actions.md`](docs/your-actions.md) — intended next steps and rationale.
3. [`docs/project-execution-plan.md`](docs/project-execution-plan.md) — deliverables, work packages, acceptance criteria and final release checklist.
4. [`docs/pdr/evidence.md`](docs/pdr/evidence.md) — achieved evidence versus pending work.
5. [`docs/pdr/triage-and-scope.md`](docs/pdr/triage-and-scope.md) and [`docs/pdr/feedback.md`](docs/pdr/feedback.md) — scope and response to instructor feedback.
6. [`docs/design/physical-model-contract.md`](docs/design/physical-model-contract.md) — architecture, phase convention, ports, physical-model and layout requirements.
7. [`docs/design/calibration-and-inference-protocol.md`](docs/design/calibration-and-inference-protocol.md) — calibration budget, metrics, study and inference methodology.
8. [`docs/design/parameter-ledger.md`](docs/design/parameter-ledger.md), [`docs/requirements-and-sources.md`](docs/requirements-and-sources.md), and [`CONTRIBUTING.md`](CONTRIBUTING.md) — provenance, course requirements, and contribution rules.
9. Current GitHub issues, especially [#2](https://github.com/lemontang3/ECE8803/issues/2), [#5](https://github.com/lemontang3/ECE8803/issues/5), [#6](https://github.com/lemontang3/ECE8803/issues/6), [#7](https://github.com/lemontang3/ECE8803/issues/7), [#8](https://github.com/lemontang3/ECE8803/issues/8), [#9](https://github.com/lemontang3/ECE8803/issues/9), and [#13](https://github.com/lemontang3/ECE8803/issues/13). Check their live state and latest comments before selecting work.

## Known baseline (verify against repository HEAD)

The project has substantial PDR-stage work completed; do not redo it without a specific defect or updated requirement:

- A course PDK environment and custom four-port MZI are documented; the supplied course source under `vendor/pai_pdk/` must remain unchanged.
- A routed **bare optical core** is documented at 4.1159 × 0.311 mm, with 24 drawn links/bypasses and layout-derived behavioral circuit checks. These checks use phase-neutral/lossless route fixtures; they are not physical route characterization.
- A **5.4 × 1.8 mm placement reservation** (9.72 mm²), with 36 pad and 14 optical-interface reservations, is documented. This is not a fully routed full-chip layout and is not DRC signoff.
- The behavioral study documents 20 unique cases and 50,444 logged acquisitions. Its assumptions include idealized/lossless behavior and assumed variation distributions. The phase-only median error is 5.15%, above the provisional <5% objective; 19/20 optimizations exhausted their refinement budget.
- The frozen Iris demo uses a 90/30/30 split and fixed Fourier optical transform. Documented adverse outcomes include all five combined cases losing one correct prediction after calibration and thermal-only falling from 29/30 to 26/30. Preserve failures and paired results.
- An editable PDR PowerPoint and rendered PDF draft were recorded. Team authorship/disclosure review, actual-app inspection, timed rehearsal/submission, and course-specific requirements must be verified, not assumed complete.
- No licensed MODE/FDTD physical result was claimed in the November 1 evidence register. Setup scripts/runbook were prepared. Physical waveguide/coupler/heater parameters, complete full-chip optical/electrical fanout and current course DRC remain important open gates.

These are a starting map, **not authority over newer committed evidence**. Confirm values and artifacts in the current checkout and their provenance before citing them.

## Recommended priority order

### 1. Reconcile requirements and unblock decisions

- Inspect live course instructions (Canvas/instructor input must be obtained by the student/team; do not access or impersonate them). Record actual CDR/final dates, formats, upload destination, current DRC deck, and AI/authorship rules in `docs/requirements-and-sources.md` with source/date.
- Resolve or explicitly track instructor decisions on the registered coupler/MZI, coherent receiver assumptions, and physical-model acceptability.
- Do not infer calendar dates from syllabus week numbers. If an input cannot be obtained, record it as pending with its owner and next action.

### 2. Obtain the first defensible physical component evidence

Follow [`docs/simulation/fastx-runbook.md`](docs/simulation/fastx-runbook.md) in order, only with authorized licensed access:

1. In a **new empty MODE project**, build and inspect the prepared 500 × 220 nm waveguide geometry, silica surroundings and FDE region. Save screenshot and exact tool/version/settings/errors.
2. Solve the TE-like mode at 1550 nm; export complex effective index and mode data. Compare mesh/domain settings and report the change rather than calling a single solve converged.
3. Solve the coupled-guide even/odd modes and report the clearly labeled uniform-section estimate and limitations.
4. Inspect the complete coupler FDTD setup and resource cost before running. If feasible and authorized, extract/converge scattering data. A single excitation is **one S-matrix column**, not a full four-port result.
5. Keep the course tutorial's 200 nm thickness distinct from the installed Generic stack's 220 nm assumption. Document core/cladding/material, geometry, polarization, reference planes, solver version, settings, raw exports, convergence, units, and provenance.

If licensed access or resources are unavailable, do not fabricate results or repeatedly run an unaffordable job. Deliver reproducible build/setup checks, precise blockers and next steps, and keep physical results labeled pending. See issue #13 and `docs/pdr/evidence.md`.

### 3. Integrate component models without double counting

- Update the parameter ledger and model contract to separate **measured/extracted**, course-supplied, literature-sourced, fitted, and assumed values.
- Define consistent port ordering, wavelength/length units, reference planes, polarization, and valid range.
- Add extracted waveguide/coupler response only after its data and conventions are reviewed. Keep thermal phase efficiency/crosstalk as explicit assumptions unless physically sourced or extracted.
- Assign each straight, bend, active section and interconnect its propagation phase and loss **exactly once**. Replace phase-neutral/lossless route fixtures only when a validated route model is available.
- Re-run MZI and mesh complex-response checks against the layout-derived netlist. Compare complex fields, reciprocity/passivity and power accounting under declared tolerances.

### 4. Close full-system layout and verification gaps

- Inspect the actual current GDS and connectivity; preserve the distinction between the routed bare core and full-die placement concept.
- Complete or explicitly scope optical fiber coupling/fanout, reference MZI/loopback access, heater metal routing, pad assignment, terminal continuity, clearances and any crossings.
- Obtain the current instructor DRC deck. Run it with documented version/configuration, review and resolve violations, reopen the final GDS, and have a teammate perform peer review.
- If the deck is unavailable, state “DRC not run / no deck supplied,” report available geometry/connectivity checks, and do not claim clean/signoff.
- After any routing/model changes, rerun layout-derived response checks and the relevant calibration/inference comparison. Do not present stale pre-routing model results as final physical performance.

### 5. Final experiments, report and release

- Preserve the frozen experiment protocol, paired device draws, acquisition accounting, source hashes and adverse results. Physical loss/noise/thermal cases must be clearly separated from behavioral assumptions.
- Extend the inference study only with the same frozen split/readout and no test-label leakage or per-condition retraining. Report correct counts and confusion matrices, including unchanged/worse conditions.
- Produce the team-authored 8–12-page IEEE Journal-format report and separate GDS plus course-required circuit/verification artifacts; confirm the latest actual course instructions first.
- Add a release manifest with source revision, exact deliverables, environments/tool versions, data, scripts, hashes and verification evidence. Team must verify uploads and submission receipt.

## Engineering and research rules

- **First inspect, then edit.** Check repository status, current branch/HEAD, existing scripts, generated outputs and recent changes before making assumptions. Avoid overwriting or regenerating historical artifacts.
- Keep changes focused and use a descriptive branch/PR tied to an existing issue, following `CONTRIBUTING.md`. Ask for a human/team owner when a task requires course access, licensed software, authorship, or instructor decisions.
- Do not edit `vendor/pai_pdk/`, submitted course source, generated licensed project files, or credentials. Keep environments, caches, secrets, and bulky/unexplained simulator dumps out of Git.
- Separate planned targets from achieved outcomes and assumptions from extracted parameters. Label figures as analytical, behavioral, PDK circuit, electromagnetic, or measured.
- Each result must identify generating script/notebook, source revision/hash, parameter values and units, random seed, dependency/tool versions, and validation performed. Retain useful raw data/provenance without committing bulky or licensed content.
- Do not claim physical characterization from a behavioral SAX match; do not claim DRC-clean from a GDS reopen; do not claim optimizer convergence when the budget was exhausted; do not claim speed/energy advantage without measurement.
- Preserve exact failures, negative outcomes and limitations. Never select only favorable seeds or silently change the target/metric to meet an objective.
- Follow course policy on assistance, authorship and disclosure. The team must understand, review and author its submitted work; an agent must not represent generated output as a student's independent work.

## Validation and documentation expected in every PR

1. State the task/issue, change, and acceptance criteria addressed.
2. List exact commands and environment/tool versions used. Include seeds, inputs, units and model assumptions where applicable.
3. Show test/check outcomes, including failures and skipped checks; link the evidence files and source data.
4. Update the relevant evidence register, parameter ledger, runbook, README, and issue with achieved vs. pending status.
5. Include a short limitations section. Confirm no vendor source, credentials, generated environment, or prohibited licensed files were added.

Use the most specific test instructions in `experiments/README.md`, individual result READMEs and the relevant contracts. Do not run every historical experiment indiscriminately; run the checks needed for the touched code and acceptance criteria.

## Definition of done

The project is not “finished” merely because all scripts run. Completion requires current course requirements to be mapped to real deliverables; physical/model assumptions to be explicit; the final routed optical/electrical design and its model to agree; required DRC and GDS verification to be evidenced (or an explicit documented exception); calibration/inference results and failures to be reproducible; the report and release package to be reviewed by the team; and the team to confirm submission. Close an issue only after its own acceptance criteria are met and evidence is linked.

## First response expected from the agent

Before changing files, report:

- current commit/branch and any differences from the baseline above;
- which relevant issues are currently open and their acceptance criteria;
- the single highest-priority task that is feasible in this environment;
- what access/input it requires and what concrete files/evidence it will produce;
- a brief validation plan and risks.

Then proceed with the selected bounded task, unless required human/course/licensed access is missing; in that case, produce a precise, useful blocker checklist rather than inventing results.

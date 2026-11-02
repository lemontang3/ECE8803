# PDR working plan — November 3, 2026

Updated **November 1**. Start the [FastX MODE build-and-inspect checkpoint](../simulation/fastx-runbook.md#first-checkpoint-build-and-inspect-one-waveguide) now. No additional learning exercise must precede that useful work; review the model and figures alongside execution.

## What is ready, and what remains

The [evidence register](evidence.md) now contains the four-port MZI, a routed bare four-mode core with 44 phase-neutral SAX checks, complete system/hierarchy figures, a revised 5.4 × 1.8 mm full-die placement concept, and a 20-case calibration/frozen-inference study. These are behavioral/geometric results. They do not close physical component extraction, real routed phase/loss, electrical/fiber fanout, DRC or team review.

The **review draft** has **7 main + 7 backup slides** for **7:30 content plus 0:30 transition buffer**: [PowerPoint](../../presentation/output/ECE8803_PDR_Review_Draft.pptx) · [PDF](../../presentation/output/ECE8803_PDR_Review_Draft.pdf). Structural/native-chart checks and visual review of all 14 slides pass. Team rehearsal and a check in the team’s presentation application remain open. A filename or successful build alone does not establish export quality, authorship compliance or readiness; inspect both files and rehearse all three speakers.

## Remaining order of work

| When | Action | Acceptance evidence / fallback |
|---|---|---|
| Sunday Nov 1: next checkpoint | Build the prepared MODE waveguide once in an empty project; inspect cross-section and materials | Screenshot and exact errors if any; correct setup before solving |
| After inspection | Select the TE-like mode, export numerical data, compare mesh/domain refinements | Mode identity, neff, numerical settings and convergence change; label simplified 220 nm vertical-wall silica model |
| Next physical checkpoint | Solve even/odd coupled-guide modes with refinement | Uniform-section splitting estimate; explicitly excludes S-bends/full-device scattering |
| Conditional on resources | Inspect full coupler FDTD geometry and memory estimate; run one scattering column if affordable | Prepared geometry can be shown without claiming a run; one column is not a full S-matrix |
| Sunday/Monday in parallel | Review all main-slide evidence and instructor comments; finalize review draft | Traceable numbers and citations; full system, optical/electrical interfaces, initial results, floorplan, risks |
| Monday Nov 2 | Freeze main slides; inspect PPTX/PDF; rehearse twice with all three speakers | Under eight minutes; negative inference outcomes and physical limitations explained; upload instructions confirmed |
| Tuesday Nov 3 | Check final exported files and submit/present by actual course deadline | Team-verified file and receipt; record instructor feedback |

If physical extraction is incomplete, show the prepared setup and exact missing evidence. Do not consume the rehearsal buffer on broad new sweeps or whole-chip FDTD. The supplied PDR permits clearly labeled partial results; CDR/final must close physical-model and full-layout verification.

## Results that the main talk must represent fairly

- Stochastic n=5 medians: phase 16.80→5.15%, splitter 5.13→2.40%, combined 45.12→11.75% raw output error. The phase-only median misses the provisional <5% benchmark.
- Thermal-only is one deterministic device: 45.08→13.74%. Nominal/thermal aliases are not five independent devices.
- Ideal inference is 29/30. All five combined devices lose one correct example after calibration; thermal-only falls 29→26. One phase-only device gains two; other principal conditions are unchanged. Optical and task metrics answer different questions.
- Per-case ceiling: 2,468 calibration/verification + 60 inference = **2,528 acquisitions**. Twenty unique cases log 50,444; 19 exhaust refinement budget.
- Bare routed core: 4.1159 × 0.311 mm. Full-die **placement reservation**: 5.4 × 1.8 mm = 9.72 mm². Pads/fiber fanout and DRC are pending.

## Main-slide timing

| Slide | Time |
|---|---:|
| Problem and scope | 0:35 |
| Full system and targets | 1:00 |
| Hierarchical circuit and controls | 1:10 |
| Calibration, budget and variations | 1:00 |
| Initial results and validation | 1:50 |
| Layout status | 1:10 |
| Risks and instructor questions | 0:45 |
| Transition buffer | 0:30 |

Total: **8:00**. All team members speak. Use backup slides for detailed equations, acquisition accounting, the complete inference/sensitivity results, model assumptions and references. [Your actions](../your-actions.md), [scope gates](triage-and-scope.md), [course requirements](../requirements-and-sources.md) and [semester plan](../project-execution-plan.md) provide the remaining context. Generated review material must be used in accordance with the course's team-authorship and AI-disclosure requirements.

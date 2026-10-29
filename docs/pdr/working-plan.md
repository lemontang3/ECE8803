# PDR working plan — November 3, 2026

**Start with the [PDR triage and execution gates](triage-and-scope.md): this takes priority over the broader semester checklist this week.**

The authoritative semester execution plan is [the complete project plan](../project-execution-plan.md). Start with [your actions and why](../your-actions.md). This page is the short PDR entry point; do not use earlier budget assumptions from historical versions.

## PDR outcome

Present a functionally complete four-mode compute design, trustworthy initial component/circuit evidence, a dimensioned preliminary floorplan, and explicit risks/questions. Maximum presentation length is eight minutes, followed by two minutes of feedback. All three team members speak.

## Priorities

1. Confirm architecture, coherent readout boundary, exact MZI convention and 16 controls.
2. Reproduce the course environment and validate a true two-input/two-output MZI against the analytical model.
3. Check the four-mode model and report initial calibration with its actual assumptions and limits.
4. Derive a preliminary floorplan from actual cells, optical interfaces, pads and routing.
5. Explain the full terminal-scan/refinement protocol and the defined inference experiment; add inference results only if verified.
6. Assemble and rehearse the seven-slide review by Monday November 2; confirm the Canvas upload time/format.

See [work packages and schedule](../project-execution-plan.md), [source requirements](../requirements-and-sources.md), [physical contract](../design/physical-model-contract.md), [experimental protocol](../design/calibration-and-inference-protocol.md), and [actual evidence](evidence.md).

## Budget correction

The proposed full protocol is baseline 4 + coordinate scans 1,536 + bounded refinement 800 = **2340 calibration acquisitions**, plus 128 before/after verification acquisitions = **2468 total**. All assume four parallel coherent outputs and no repetitions/reference overhead. The older 2,400 count omitted before-condition verification and a separate baseline. These are proposed design choices, not measured time.

The full protocol is now implemented for one [phase-only benchmark](../../results/pdr_phase_only/README.md): **2,468 logged simulated acquisitions**, with held-out raw error 21.74% → 5.93%. It exhausted its refinement budget and did not meet the provisional 5% benchmark. The older refinement-only combined-error pilot remains separately labeled with 800 calibration + 128 equivalent verification acquisitions.

## Main-slide timing

| Slide | Time |
|---|---:|
| Problem and scope | 0:35 |
| Full system and targets | 1:00 |
| Hierarchical circuit and controls | 1:10 |
| Calibration, budget and variations | 1:00 |
| Initial results and validation | 1:50 |
| Layout readiness | 1:10 |
| Risks and instructor questions | 0:45 |
| Transition buffer | 0:30 |

Total: 8:00. The detailed evidence and backup-slide requirements are in the master plan. Partial work is acceptable when labeled; no invented PDK validation, DRC result, or target attainment.

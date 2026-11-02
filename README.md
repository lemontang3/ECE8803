# Calibration-Aware 4×4 Photonic Linear Processor

ECE 8803 — Photonics for AI | Aparnaa Iyer · Sharanya Dattacharya · Tanmay Gupta

**PDR: Tuesday, November 3, 2026.** Eight-minute presentation plus two minutes for questions. Status updated November 1.

## Start here

**Next hands-on action: [FastX MODE setup and inspection](docs/simulation/fastx-runbook.md#first-checkpoint-build-and-inspect-one-waveguide).** Open a new empty MODE project, build the prepared waveguide once, and inspect the geometry before solving. The licensed scripts are prepared; no licensed result has been produced by this preparation.

**Current results: [Declared calibration and inference study](results/pdr_study/README.md)** and **[PDR evidence register](docs/pdr/evidence.md)**. Lower optical error did not consistently improve inference; those outcomes are retained.

- [Your actions: what to do next and why](docs/your-actions.md)
- [PDR priorities, timing and remaining gates](docs/pdr/working-plan.md)
- [PDR scope and defensible claims](docs/pdr/triage-and-scope.md)
- [Instructor feedback → implemented evidence and remaining work](docs/pdr/feedback.md)
- [Complete execution plan: PDR through final submission](docs/project-execution-plan.md)
- [Course requirements and grading sources](docs/requirements-and-sources.md)
- [Presentation workspace](presentation/README.md)
- [Course package and environment notes](docs/design/course-package.md)
- [Open tasks](https://github.com/lemontang3/ECE8803/issues) · [Contribution rules](CONTRIBUTING.md)

**PDR review draft:** [PowerPoint](presentation/output/ECE8803_PDR_Review_Draft.pptx) · [PDF](presentation/output/ECE8803_PDR_Review_Draft.pdf). Seven main plus seven backup slides; The 14-slide package and rendered PDF have been inspected; team review/rehearsal and physical-simulation checkpoints remain open. This is a review aid, not a submission-ready claim.

## Current evidence

| Artifact | What it establishes |
|---|---|
| [Routed bare core and SAX checks](results/mesh_validation/README.md) | Actual 4.1159 × 0.311 mm core; 24 drawn links, 36 optical netlist connections; 44 matched behavioral checks with phase-neutral, lossless routes |
| [Revised full-die placement](results/mesh_validation/PLACEMENT_CONCEPT.md) | 5.4 × 1.8 mm = 9.72 mm² reservation, 36 pads and 14 optical interfaces; full fanout/electrical routing and DRC pending |
| [Calibration and frozen inference](results/pdr_study/README.md) | 20 unique behavioral cases, 50,444 logged acquisitions; 19 exhausted the refinement budget; no physical loss/noise model |
| [Four-port MZI validation](results/pdk_validation/README.md) | Geometry and layout-derived behavioral SAX consistency in 50 cases |
| [System and hierarchical diagrams](results/pdr_schematic/README.md) | Four optical channels, six MZIs and 16 commands; its older 4.4 × 1.6 mm placement is superseded |

The provisional lossless phase-only benchmark reaches **5.15% median raw output error**, above the <5% objective. Geometry/SAX agreement does not establish physical coupling, propagation phase, heater efficiency, thermal behavior, or manufacturing readiness. Licensed component extraction, full pad/fiber routing and DRC, and team review remain open.

## Technical contracts

- [Physical circuit, controls, models, layout and verification](docs/design/physical-model-contract.md)
- [Calibration, measurements, variation and inference](docs/design/calibration-and-inference-protocol.md)
- [Parameter assumptions and open inputs](docs/design/parameter-ledger.md)

## Project boundary

A four-mode coherent unitary processor using six programmable MZIs and four output phase controls. Input encoding, reference-assisted coherent readout, and control electronics are external behavioral blocks. Arbitrary matrix multiplication is outside the committed core scope. Generated plans, reference code and draft presentation material are learning/review aids; the team must meet the course's own-work and disclosure requirements for submitted work.

## Repository map

| Folder | Contents |
|---|---|
| `docs/` | Design decisions, assumptions, review plans, evidence and FastX runbook |
| `vendor/pai_pdk/` | Unmodified course PDK/examples; instructor outputs are reference only |
| `models/` | Analytical and circuit models |
| `layout/` | Project cells and routed bare core |
| `experiments/` | Reproducible behavioral/layout experiments |
| `simulation/` | Prepared physical-simulation setups and geometry export |
| `results/` | Documented data/figures with provenance, including labeled historical runs |
| `presentation/` | PDR outline, build source and review exports |

Keep `main` readable and reproducible. Use focused branches and reviews; retain documented useful outputs. Do not commit environments, caches, credentials, or unexplained simulator dumps.

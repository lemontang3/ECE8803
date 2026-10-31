# Calibration-Aware 4×4 Photonic Linear Processor

ECE 8803 — Photonics for AI | Aparnaa Iyer · Sharanya Dattacharya · Tanmay Gupta

**PDR: Tuesday, November 3, 2026.** Eight-minute presentation plus two minutes for questions.

## Start here

**Current task: [PDR triage and execution gates](docs/pdr/triage-and-scope.md).**

**First hands-on session: [Understand and reproduce one MZI](docs/pdr/mzi-first-session.md).**

- **[Complete execution plan: PDR through final submission](docs/project-execution-plan.md)**
- **[Your actions: exactly what to do and why](docs/your-actions.md)**
- [Course requirements and grading sources](docs/requirements-and-sources.md)
- [PDR timing and priorities](docs/pdr/working-plan.md)
- [Instructor feedback → acceptance criteria](docs/pdr/feedback.md)
- [Evidence and current status](docs/pdr/evidence.md)
- [Course package and environment notes](docs/design/course-package.md)
- [Open tasks](https://github.com/lemontang3/ECE8803/issues)
- [Contribution and reproducibility rules](CONTRIBUTING.md)

## Current evidence

- [Four-port MZI layout and circuit consistency](results/pdk_validation/README.md)
- [Two-stage phase-only calibration](results/pdr_phase_only/README.md)
- [System schematic, six-MZI hierarchy and preliminary floorplan](results/pdr_schematic/README.md)

## Technical contracts

- [Physical circuit, controls, models, layout and verification](docs/design/physical-model-contract.md)
- [Calibration, measurements, variation and inference](docs/design/calibration-and-inference-protocol.md)
- [Parameter assumptions and open inputs](docs/design/parameter-ledger.md)

## Project boundary

A four-mode coherent unitary processor using six programmable MZIs and boundary phase controls. Input encoding, reference-assisted coherent readout, and control electronics are external behavioral blocks. Arbitrary matrix multiplication is outside the committed core scope.

## Repository map

| Folder | Contents |
|---|---|
| `docs/` | Design decisions, assumptions, review plans, evidence register |
| `vendor/pai_pdk/` | Unmodified course PDK and example notebooks; instructor outputs are reference only |
| `models/` | Project analytical and circuit models |
| `layout/` | Project cells and layout generation |
| `experiments/` | Reproducible experiments |
| `results/` | Selected generated data/figures with provenance |
| `presentation/` | PDR outline and presentation assets |

Keep `main` readable and reproducible. Use focused branches and pull requests for subsequent model/layout changes; retain only documented, useful outputs. Do not commit environments, caches, credentials, or unexplained simulator dumps.

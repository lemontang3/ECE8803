# Reproducible experiments

Current PDR entry points, **November 1, 2026**. Run from the repository root. Keep the analytical, study and PDK environments separate; use recorded versions/hashes in each result directory. These are generated reference experiments for learning/review under the course's authorship/disclosure policy.

## Current calibration and frozen-inference study

Create a dedicated Python 3.12 environment, install `requirements-study.txt`, then run:

```sh
python3.12 -m venv .venv-study
.venv-study/bin/python -m pip install -r requirements-study.txt
.venv-study/bin/python experiments/pdr_study.py
```

Use an available Python 3.12 executable if its local name differs. [Study results](../results/pdr_study/README.md) retain all 20 unique cases, including failures/adverse inference; [audit](../results/pdr_study/audit.json) verifies the saved logs and frozen-model replay. The study uses the existing two-stage implementation; five seed labels for deterministic nominal/thermal-only conditions are aliases, not five independent devices. Per-case ceiling is 2,468 calibration/verification + 60 inference = 2,528 acquisitions. Loss, receiver noise and physical thermal adjacency remain absent.

## Actual geometry and layout-derived circuit checks

Use the separate Python 3.12 PDK environment and [recorded setup](../results/pdk_validation/README.md). In dependency order:

```sh
.venv-pdk/bin/python experiments/validate_mzi_pdk.py
.venv-pdk/bin/python experiments/validate_mesh_pdk.py
.venv-pdk/bin/python experiments/mesh_floorplan.py
```

The first two build/export actual geometry and compare extracted connectivity using matched behavioral SAX fixtures. [Full-core results](../results/mesh_validation/README.md) contain 44 checks; route propagation phase/loss is omitted. The last step reads the core/control artifacts and creates a **5.4 × 1.8 mm placement concept**, not a completed pad/fiber-routed chip or DRC signoff.

## Physical-simulation preparation

Follow the [FastX runbook](../docs/simulation/fastx-runbook.md) for MODE setup inspection, selected mode/convergence, coupled-guide supermodes and resource-conditional full-coupler FDTD. Prepared `.lsf` files and exported geometry are not licensed-run results. Do not substitute a Python behavioral plot for a physical extraction.

## Historical experiments and reusable diagrams

The earlier analytical environment used Python 3.9.6 and `requirements-reference.txt`:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-reference.txt
.venv/bin/python experiments/initial_reference.py
.venv/bin/python experiments/pdr_phase_only.py
.venv/bin/python experiments/pdr_schematic.py
```

`initial_reference.py` is the refinement-only pilot; `pdr_phase_only.py` is the first one-device scan/refinement example. Preserve their original results and budgets. `pdr_schematic.py` produces the full-system and six-MZI hierarchy diagrams plus the older **4.4 × 1.6 mm floorplan**, which is superseded by `mesh_floorplan.py` for current placement estimates. Regenerating the old sketch does not make it the current design.

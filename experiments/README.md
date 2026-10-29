# Reproduce the first experiment

From the repository root, create a dedicated reference-model environment and install `requirements-reference.txt`, then run:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-reference.txt
.venv/bin/python experiments/initial_reference.py
```

Recorded environment: Python 3.9.6 on macOS arm64. These dependencies are for the analytical reference only, not the course layout environment. The course package documents Python 3.14 and different dependencies; keep that environment separate.

The script checks analytical power conservation and phase conventions, programs a Fourier target using ideal-model least squares, then runs bounded Powell refinement on one fixed imperfect chip. Ideal design evaluations are counted separately from simulated hardware calibration. It saves raw arrays, MZI sweep data, metrics, acquisition history, and two figures in `results/initial_reference/`.

This historical pilot omits the initial terminal-scan stage. It stops at a fixed evaluation budget and reports optimizer termination honestly. The best already-measured setting is retained. No hidden chip parameters are supplied to the optimizer; its callable observes only the complex response. Simulation remains lossless and noiseless, with provisional index-neighbor thermal coupling. The current phase-only experiment below implements both stages.

## PDR execution checkpoints

- `.venv/bin/python experiments/pdr_phase_only.py`: observable two-stage phase-only calibration with every acquisition logged.
- `.venv-pdk/bin/python experiments/validate_mzi_pdk.py`: actual cell/netlist extraction and behavioral SAX/analytical checks. See [PDK environment instructions](../results/pdk_validation/README.md).
- `.venv/bin/python experiments/pdr_schematic.py`: full-system/hierarchical diagrams and dimensioned placement concept, using recorded measured geometry and explicit reserves.

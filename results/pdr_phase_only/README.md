# PDR phase-only calibration experiment

**Assistant-generated learning/reference work.** This is a behavioral experiment, not device/PDK validation or automatically team-authored submission material.

Run from the repository root: `.venv/bin/python experiments/pdr_phase_only.py` using the reference environment in `experiments/README.md`.

## Question and method

Can the declared observable two-stage calibration reduce error for a known Fourier target when the only imperfection is a fixed phase offset at each of 16 controls?

The nominal controls are reused from `results/initial_reference/arrays.npz` and verified against the ideal model before use. Phase offsets are 16 direct Gaussian draws with sigma 0.10 rad and seed 42. These are assumed sensitivity values, not process statistics, and are a different draw sequence from the earlier combined-error pilot.

The calibration algorithm receives only a callable that returns the four complex output fields for an applied input/control vector. It cannot inspect the hidden offsets. After a four-basis baseline, each control is scanned over 24 settings in 0…2π with the other controls held fixed; the best measured incumbent is retained. Bounded Powell then uses at most 200 objective evaluations. Each matrix evaluation is four separately logged input probes. Finally, 64 held-out inputs are applied afresh in both conditions through the same service; they are not computed from cached measured matrices.

## Results

- Ideal-programming relative matrix error: 4.32e-13.
- Raw matrix error: 22.488% before → 13.073% after scans → 5.972% after refinement.
- Held-out raw output error: 21.737% before → 5.934% after.
- This run remains above the provisional 5% lossless phase-only calibration benchmark; improvement does not establish target attainment.
- Calibration acquisitions: 2340; fresh before/after verification: 128; total: 2468. Counts are derived from `acquisitions.jsonl`, including baseline and every refinement call.
- Powell termination: `Maximum number of function evaluations has been exceeded.`. A budget stop is not convergence.
- Throughput is unity to numerical precision because this model is deliberately lossless. This is not a physical insertion-loss result.

Analytical MZI and mesh checks passed. Count assertions, control bounds, lossless unitarity, monotone retained-best error, and agreement between fresh output calls and reconstructed field maps also passed. Common-phase-only diagnostic errors are recorded in `metrics.json`; no phase/gain alignment is used for the primary objective.

## Evidence and limitations

`arrays.npz` contains controls, hidden simulation parameters for reproducibility, matrices and held-out data. The hidden offsets are saved after calibration and are never an optimizer input. `objective_history.json` records candidate/best errors, and `acquisitions.jsonl` records every applied vector and observed field. `metrics.json` records versions, hashes, assumptions, counts and termination.

This is one target and one fixed noiseless phase-only device. It excludes splitter errors, thermal crosstalk, loss, quantization, drift, receiver implementation, and inference. Fresh calls in a deterministic linear simulator check the acquisition protocol and field consistency; they do not establish independence under noise or hardware generalization. Results cannot be used to claim broad robustness or a median recovery target. The experiment can be explained and reproduced before progressing to coupled or lossy cases.

![Phase-only two-stage calibration](phase_only_calibration.png)

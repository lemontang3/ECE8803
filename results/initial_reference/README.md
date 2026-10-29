# Initial analytical and behavioral results

Generated October 29, 2026 with `experiments/initial_reference.py`. See `metrics.json` for assumptions, seeds, versions, and exact values; `arrays.npz` contains controls, device parameters, matrices and held-out inputs. These are model results, not PDK/device-extracted or measured results.

- Analytical MZI power-response, lossless mesh unitarity, and Fourier sign/normalization checks passed.
- Ideal Fourier relative complex-matrix error: 4.32e-13.
- Fixed-device relative matrix error: 50.92% before → 18.39% after.
- Aggregate relative field error on 64 held-out complex inputs: 51.80% before → 18.12% after.
- Refinement: 200 objective evaluations = 800 simulated acquisitions (four basis inputs per evaluation). Verification of both conditions adds 128 acquisitions under the declared parallel-readout convention.
- Powell stopped because its evaluation budget was exhausted, **not because convergence was established**. The best measured setting was retained. No claim of meeting the proposal's <5% target or median improvement over a device ensemble is supported.

The initial experiment uses split-ratio sigma 0.03, static phase sigma 0.10 rad, and 2% coupling between adjacent control indices. These are assumed sensitivities. Adjacency is not extracted from a layout. There is no loss, receiver noise, wavelength sweep, initial phase-sweep identification, or inference task yet. The error metric does not fit away a common phase or gain.

![Analytical MZI response](mzi_response.png)

![Budget-limited refinement and held-out validation](calibration_initial.png)

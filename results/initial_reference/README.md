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

## Audit correction and diagnostic

A redundant baseline `observe()` call outside the evaluation counter was removed. The baseline now reuses the first counted observation; an assertion verifies exactly 200 observations for 200 evaluations. The numerical result is unchanged. The pilot uses 800 calibration acquisitions; both held-out conditions correspond to 128 additional acquisitions under the stated receiver convention.

Common-phase-aligned matrix error is 25.19% before and 15.61% after. This diagnostic fits a single phase against the ideal target, without amplitude normalization. It is not an implemented receiver correction and is not used to select calibration settings. Some of the raw error improvement reflects correction of common phase. The raw held-out 51.80%→18.12% result remains the primary pilot metric.

This code and output were prepared with assistant help as learning/reference material; the team must develop and review its submitted work in accordance with the course authorship/disclosure policy.

Pilot verification note: held-out vector outputs are computed from the cached noiseless transfer matrices, not freshly acquired. The 128 figure is an equivalent acquisition cost for separate before/after measurements. Independent noisy/drifting receiver verification remains future work.

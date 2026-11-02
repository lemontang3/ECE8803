# Calibration and inference protocol

Implementation contract updated **November 1, 2026**. The [current study](../../results/pdr_study/README.md) implements both stages, held-out verification and frozen inference for 20 unique behavioral cases. Numerical budgets/distributions are team choices, not course requirements or measured process data. Real optical loss, receiver noise/drift, physical thermal coupling and licensed component extraction remain open.

## 1. What is calibrated and observed

The target is a complex unitary matrix U implemented by six two-control MZIs and four boundary phase controls: 16 controls in total. The imperfect chip implements T(u). A measurement service accepts a control vector u and an input vector x and returns the observed complex output y. The calibration algorithm receives only those observations and the known target; it must not receive the virtual chip's true splitter errors, phase offsets, or thermal matrix.

The proposed external measurement system uses coherent input encoding and four parallel I/Q output channels referenced to the same phase-stable source. Four basis inputs e0…e3 reconstruct the columns of T only if the launch/reference phase is consistent between probes. Output powers alone cannot establish this complex matrix. Receiver gain, offset, noise, reference drift, and any phase-stepping procedure must be declared.

**One acquisition** means one applied input vector at one control setting with all four complex outputs observed simultaneously. A single objective evaluation requires four acquisitions. Sequential receivers, repeated samples, or reference scans increase the count. Record actual acquisitions centrally rather than infer them from optimizer iterations.

## 2. Two-stage algorithm

1. Program the nominal control vector obtained from the ideal model. Measure its four basis responses once and retain this baseline.
2. Visit the 16 controls in a fixed documented order. For each control, test 24 settings spanning its allowed range while keeping the other controls at their current accepted settings. Compute the target error from the terminal responses. Accept the best measured candidate only if it improves on the incumbent; otherwise retain the incumbent. Complete one pass.
3. Starting from the scanned setting, apply bounded Powell optimization across all 16 controls, with a maximum of 200 objective evaluations. Retain the best measured setting, not simply the optimizer's final vector. Count any repeated baseline evaluation in this stage.
4. Verify the uncalibrated and calibrated settings on the same 64 held-out normalized complex inputs. Do not use these vectors for optimization or candidate selection.

Stage 1 is **terminal-response coordinate scanning**, not identification of isolated internal phase offsets. Thermal coupling can make a control affect several internal phases, so a simple sinusoidal fit is not assumed. A future fitted surrogate must demonstrate its adequacy and validate the chosen setting by measurement. No internal taps or local optical isolation are assumed.

Powell is a local, derivative-free refinement method; “full-mesh” means all controls are considered, not that a global optimum is guaranteed. Budget exhaustion is reported separately from convergence. Keep the starting point inside the bounds. [SciPy Powell documentation](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-powell.html)

## 3. Acquisition budget

| Stage | Count |
|---|---:|
| Initial four-basis baseline | 4 |
| Coordinate scans: 16 × 24 × 4 | 1,536 |
| Refinement: at most 200 × 4 | 800 |
| Calibration subtotal | **2,340** |
| Held-out verification: 64 inputs × two conditions | 128 |
| Calibration plus verification, excluding inference | **2,468** |
| Inference: 30 test examples × two conditions | 60 |
| Maximum per unique case including inference | **2,528** |

The table is a conservative ceiling under the parallel-readout convention. It excludes dedicated receiver/reference characterization and additional noisy confirmation measurements. R repetitions multiply the relevant probe counts by R; sequential output channels and reference phase stepping require their own explicit factors. Do not translate this count into elapsed time without settling and integration times. The 60 inference acquisitions are shown separately so the earlier 2,468 figure is never described as including inference. Ideal reference calculations and offline classifier training are not hardware acquisitions.

The current 20 unique cases log **50,444 acquisitions**; 19 exhaust refinement budget, while the nominal case stops earlier. The [saved-log audit](../../results/pdr_study/audit.json) verifies counts, held-out errors and frozen inference predictions. The measurement log must identify stage, controls, input and output, plus repetition/noise/reference realization when those effects are introduced. Ideal-model programming computations are not hardware calibration acquisitions. Stored baseline observations may be reused without another acquisition, but remeasuring the same setting is counted again. The static simulator may cache a matrix at unchanged controls; it still applies/logs each fresh probe. This is not independent physical/noisy receiver evidence. For noisy measurements, independently confirm the selected best setting and count that confirmation; selecting the smallest noisy observation alone can give an optimistic result.

## 4. Metrics and acceptance

Primary matrix error is E = ||T − U||F / ||U||F. Primary held-out output error is ||TX − UX||F / ||UX||F, where columns of X are the fixed test inputs. Both use the fixed coherent reference, with no fitted gain or phase correction.

Also report a **diagnostic** common-phase-aligned error: compute gamma = arg(sum(conj(U) × T)) and evaluate ||exp(−i gamma)T − U||F / ||U||F. Mark this diagnostic undefined when the overlap is numerically zero. This separates a uniform reference-phase discrepancy from transformation distortion; it is not free physical correction. If a receiver actually estimates/corrects common phase, document the estimator and acquisition cost.

Report mean basis-input transmission eta = ||T||F² / 4 and insertion loss −10 log10(eta), plus per-port/per-input transmission where useful. Do not allow gain normalization to hide optical loss. A lossless model has eta = 1 and cannot support a realistic insertion-loss claim.

The proposal's <5% normalized output error and at least twofold median recovery remain objectives, not guaranteed outcomes. Before testing them, freeze the metric, nominal operating condition, target-matrix set, device ensemble, and calibration budget. Report median errors before/after, the ratio of those medians, interquartile ranges, worst cases, and counts meeting the threshold. Zero baseline error makes a recovery ratio uninformative; report absolute errors instead.

The [October 29 PDR triage](../pdr/triage-and-scope.md#4-freeze-the-accuracy-question-before-optimizing) fixes the first calibration benchmark: the Fourier target with phase-offset sigma 0.10 rad, balanced couplers, no thermal coupling/loss/noise, continuous bounded controls and stable coherent readout. The first run reached 5.934%; the current n=5 phase-only median is 5.15%, above the provisional <5% raw output-error objective. Do not use ideal zero-error nominal programming as evidence of calibration success. Ideal numerical model agreement is a separate 1e-10 consistency test. Broader loss/variation thresholds must be defined separately; uniform 1 dB attenuation alone produces about 10.9% raw field error against an unattenuated target.

## 5. Device and control assumptions

For the behavioral model, u is commanded self-phase in radians, not heater voltage. Use phi_actual = phi_offset + (I + C)u with C's diagonal zero. State phase bounds and control resolution. Later connect u to power or voltage through a documented phase-control relation and include phase-dependent loss if supported.

With thermal coupling, u and u + 2π on one heater can induce different phases on neighboring heaters. Do not wrap physical optimized commands modulo 2π as though each control were independently periodic. Determine thermal adjacency from the layout; adjacent array indices are only an explicitly provisional model. This static linear coupling model does not establish thermal dynamics or temperature fields.

The declared sensitivity levels are:

| Quantity | Definition | Levels |
|---|---|---|
| Coupler imbalance | Cross-coupled power k = clip(0.5 + delta, 0, 1), delta Gaussian | sigma_k = 0, 0.01, 0.03, 0.05 |
| Static phase | Independent zero-mean Gaussian phase offsets | sigma_phi = 0, 0.05, 0.10, 0.20 rad |
| Neighbor coupling | Induced phase / neighbor's commanded self-phase | c = 0, 0.02, 0.05, 0.10 |

These are assumed sensitivities, not foundry tolerances. Preserve one device's parameters before/after calibration. Add uniform attenuation and differential arm/path loss separately; phase, thermal, and ideal lossless-coupler errors alone retain unitarity. State wavelength, receiver noise, control quantization, reference stability, and power assumptions for each run. Source or extract physical parameters when available and preserve an assumption/provenance ledger.

Standard imperfect MZIs can have unreachable splitting states. Calibration failure can therefore reflect hardware limitations as well as optimizer limitations; modified architectures in the literature do not guarantee complete correction in this ordinary mesh. [Hamerly et al., 2022](https://arxiv.org/html/2109.05367v2)

## 6. Executed PDR matrix and later extensions

The declared PDR study uses paired seeds **40–44**. Each seed draws 16 Gaussian phase offsets (σ=0.10 rad), then 12 Gaussian splitter offsets (σ=0.03 absolute power fraction, clipped split to [0,1]). Draws are reused across conditions; c=0.02 is symmetric nearest-index coupling. All runs use the same Fourier target and lossless/noiseless receiver/control assumptions.

| Scenario | Independent devices | Raw held-out error before → after | Interpretation |
|---|---:|---:|---|
| Nominal | 1 deterministic | 0.00% → 0.00% | Numerical reference, not calibration recovery |
| Phase-only | 5 stochastic | 16.80% → 5.15% median | Median remains above the provisional 5% benchmark |
| Splitter-only | 5 stochastic | 5.13% → 2.40% median | Assumed splitter-distribution result |
| Thermal-only | 1 deterministic | 45.08% → 13.74% | One sensitivity device; five seed aliases do not create an ensemble |
| Combined | 5 stochastic | 45.12% → 11.75% median | Paired phase/split draws plus assumed thermal interaction |

There are **17 unique principal devices**. A seed-42 sensitivity holds phase/split errors fixed and changes c through 0/0.02/0.05/0.10; its c=0.02 case is the same combined run and reused explicitly. Three additional cases make **20 unique cases** total. All outcomes are retained, including budget stops and worse inference. Report the complete thermal trend, not a selected favorable calibration/inference point.

The [summary](../../results/pdr_study/summary.json) saves aliases, per-case errors, optimizer termination, correct counts and source/version hashes; the [audit](../../results/pdr_study/audit.json) checks recorded observations and paired draws. Sixty-four held-out probe vectors use seed 2026 and are excluded from optimization. Small n and one target do not establish yield or general physical robustness.

**CDR/final extensions:** first replace assumptions with available physical parameters and routed phase/loss. Then freeze definitions for uniform/differential loss, receiver noise/drift and physical heater adjacency before running those studies. More targets or stochastic devices may be useful, but are not PDR gates. A possible later stochastic set is seeds 40–59; deterministic nominal/thermal-only settings still have n=1 unless genuinely varying parameters are introduced. Identity/permutation/random-unitary programming must be verified before comparing algorithms on those targets. Avoid an unnecessary full Cartesian sweep; separate across-device variation from repeated-readout noise.

## 7. Small inference demonstration

Use the Iris dataset: 150 samples, four real features, three classes. Record the exact loader/package version, since dataset versions can differ. [Official dataset documentation](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_iris.html)

1. Save a stratified split with 90 training, 30 validation, and 30 test examples; split seed 8803. Save indices so every condition uses identical samples.
2. Fit feature preprocessing on training data only. Declare the common amplitude scaling and external encoding of negative values through phase/sign. Do not silently normalize away each sample's magnitude; if per-sample normalization is chosen, justify it and use that same representation in every baseline.
3. Use the already-validated Fourier matrix as a fixed photonic transform. Form digital features [Re(Ux), Im(Ux)] from the modeled coherent receiver.
4. Train a small digital logistic/softmax readout on ideal training features. Select regularization using validation data, then freeze preprocessing, optical target, and readout weights.
5. Calibrate the hardware using optical probe responses only, never test labels. Evaluate ideal, imperfect uncalibrated, and calibrated predictions on the frozen test set. Do not retrain the classifier after each hardware change.
6. Report correct predictions out of 30, accuracy, confusion matrices, and corresponding optical errors. Use the same prespecified device seeds; retain cases with unchanged or worsened accuracy.

**Current frozen result:** validation chooses C=100 from [.01,.1,1,10,100] with the smallest-C tie rule. Ideal test accuracy is **29/30**. The training-fitted common amplitude scale caps training-vector norm at one; test maxima are recorded without test-derived rescaling or clipping. All five combined devices lose one correct example after calibration, thermal-only falls **29→26**, and one phase-only device improves **27→29**; other principal before/after counts are unchanged. Complete predictions/confusion matrices and frozen coefficients are retained in the study. These adverse outcomes are part of the result, not failed runs to omit.

Call this a **hybrid inference demo with a fixed photonic transform**. It is not a trained all-optical network or evidence of speed/energy advantage. The digital classifier can absorb an ideal fixed invertible transform during training; this experiment studies sensitivity and calibration recovery of that frozen model. A 30-example test set changes by 3.33 percentage points per example, so interpret small differences cautiously. If learning the optical transform becomes a later goal, train constrained MZI phases in software and freeze that target before hardware calibration.

## 8. Review checkpoints

- **PDR:** explain the implemented algorithm/budget, receiver contract, paired results and frozen inference—including adverse outcomes. Distinguish geometric/behavioral checks from licensed physical extraction; finish export review and team rehearsal.
- **CDR:** integrate physical parameters and routed phase/loss; add defined loss/noise and layout-related thermal models; rerun the paired calibration/inference comparison and close major full-layout risks.
- **Final:** supply reproducible data and controls, acquisition logs, failure cases, exact parameter provenance, layout/netlist agreement, and actual performance against the frozen targets.

Every team member should be able to explain why coherent detection is needed, what one acquisition means, how crosstalk changes the control problem, and why matrix-error recovery does not guarantee classification-accuracy recovery.

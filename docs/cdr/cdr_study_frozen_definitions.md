# CDR study: frozen definitions (written before any CDR run)

Status: DRAFT, written 2026-11-20 before any run of the updated study; section 6 added after the runs. Behavioral evidence only. Items marked PENDING are not available yet and must not be filled in from memory or from the preliminary v1 coupler numbers.
Authorship: assistant-assisted; follow the course authorship/disclosure policy.

## 1. Unchanged from the PDR study (frozen)
- Target: normalized 4-point Fourier transform. Nominal controls: `results/initial_reference/arrays.npz` (ideal-model programming only).
- Seeds 40-44; draw order: 16 Gaussian phase draws (sigma 0.10 rad), then 12 splitter draws (sigma 0.03); same draws reused across conditions.
- Held-out probes: seed 2026, 64 vectors. Iris: stratified 90/30/30, seed 8803, train-only preprocessing, selected C=100 readout frozen, no retraining.
- Calibration: baseline 4 + 16x24x4 scan + bounded Powell max 200; best measured setting kept; ceiling 2,528 acquisitions per unique case.
- Metrics: raw coherent error primary; common-phase-aligned error diagnostic only; insertion loss reported separately.
- PDR results in `results/pdr_study/` are not modified. The CDR study writes to `results/cdr_study/`.

## 2. What changes (each is a labelled condition, not a replacement)
A. Coupler: complex 2x2 from the team's v2 simulated S-matrix at 1550 nm in place of the ideal i*sqrt(k) coupler. Source file and sha256: PENDING. Nominal programming still uses the ideal model, so "before" = ideal-programmed controls on the real coupler.
B. Loss: coupler excess loss from the v2 S-matrix (if present in the data). Waveguide/route propagation loss: PENDING a documented dB/cm value; if none exists it is excluded and stated as excluded. No loss value is assumed.
C. Thermal adjacency: coupling matrix built from heater centre distances in the GDS (layout sha256 recorded in the evidence register). Coupling versus distance: PENDING the HEAT results table. Until then, only the existing index-neighbour sweep and a labelled distance-based sensitivity sweep may be run; neither is called extracted thermal coupling.
D. Wavelength: single wavelength 1550 nm as primary. A detuned-wavelength case (no recalibration) is optional and labelled separately.

## 3. Model implementation
`mesh_v2.transfer_v2` (new file). Regression requirement: with ideal couplers, zero loss and index-neighbour thermal it must reproduce `mesh.transfer` (verified: max difference 0.0 over 200 random devices) and must reproduce every PDR case metric once `arrays.npz` is available.
Unitarity assertions are replaced by a passivity check (largest singular value <= 1) when loss is present.

## 4. Reporting rules (fixed in advance)
- Report all cases, including worse inference and budget stops. Medians only for stochastic n=5 sets; deterministic cases are n=1.
- Do not restate the <5% objective as met or unmet outside its scope (phase-only, balanced couplers, no thermal/loss/noise). New conditions are descriptive.
- Uniform loss alone raises raw error (1 dB gives about 10.9%) and cannot be recovered by calibration; report loss and error separately.
- No process-yield or physical-robustness claim from five devices and one target.

## 5. Open inputs
v2 S-matrix file; simulation settings note (convergence, reference plane); HEAT table; propagation loss; instructor confirmations; `arrays.npz` for the reproduction check.

## 6. Decisions and deviations recorded after the first runs (2026-11-20)
- Splitter draws are applied ON TOP of the v2 coupler (user decision): cross-coupled power fraction shifted at fixed excess loss and fixed element phases; one shift per physical coupler.
- Bound handling: commands within 1e-12 rad of 0 or 2*pi are clipped and logged (float rounding, 4 acquisitions in the v2 run); larger violations raise. Added because the first v2 attempt stopped on a -2.8e-17 rad overshoot.
- Replica requirement met: `--coupler ideal` reproduces all 20 PDR cases (max error difference 7.75e-13; identical counts, acquisitions and readout).
- v2 coupler access_um=0.0 is a placeholder; simulation settings, convergence and v1-vs-v2 differences are unconfirmed.
- Result summary (provisional): all 20 cases exhaust the budget; median raw error after calibration 13-17% by scenario, none below 5%; coupler-only loss about 1.14 dB makes a floor of about 12% that calibration cannot remove.

## 7. Thermal coupling from the HEAT/finite-difference table (added 2026-11-20, after seeing it)
- Inputs: `heater_crosstalk_vs_distance.csv` (sha256 61b23ddd05d15c872c35d0fbc8b7dde23c28f5ad6be423fe0a9bc7ddf3dd8945; "2D finite-difference (fine grid), see notes"; notes NOT received) and 16 heater lines from the layout (`heater_lines.csv`, sha256 94b5abd8...2d4d).
- Result of the mapping: all off-diagonal couplings <= 4.9e-11; only effect is a -7.5e-4 diagonal (heater warms the passive arm 30 um away). The PDR index-neighbour c=0.02 is about 27x larger than the 30 um value and has no layout basis.
- Run: `cdr_study.py --coupler v2 --thermal layout` -> `results/cdr_study_layout`. The index-neighbour run (`results/cdr_study`) is kept for comparison, not replaced. Note `cdr_study.py` changed between the two runs (layout mode added); the replica check was re-run after the change and still matches PDR (max diff 7.75e-13).
- Open: table notes (BCs, heater power, oxide); theta/phi heater order within each MZI and output heater order are assumed from layout order; 2D lateral table also used for axial gaps.

## 8. Loss budget decision (2026-11-20, after seeing results)
- Decision: loss reported in a separate loss budget; matrix error reported raw (frozen primary) AND normalised by sqrt(eta). The normalised metric is secondary and was added post hoc after seeing the first v2 runs.
- Analysis script: `experiments/loss_budget_analysis.py` (saved cases only; no re-run). See `loss_budget_draft.md`.
- Correction to an earlier statement: per-path loss differences are smaller than the 0.76 dB estimated from coupler counts (4 vs 8). After calibration the nominal device shows 1.04-1.24 dB per input and 0.93-1.35 dB per output.
- Model-based numbers from the simulation owner (1.5% Fourier, 2.0% median over 10 random unitaries) are model-in-loop and are not reproduced here; keep them separate from measured-calibration results.

## 9. Updates from the simulation owner and a what-if (2026-11-20)
- v2 file facts (message): o1 and o2 simulated separately; o3/o4 columns from reciprocity (reciprocity residual not independent); k = 0.460 raw at 1550 nm, about 0.45 smoothed, +/-0.03; the -19 dB reflection is unexplained; convergence run pending; geometry is the exact layout cell; `access_um = 2.0` (the study used 0.0 with the common phase removed; no effect, confirmed by a re-run).
- Thermal table: her 2D finite-difference calculation validated against Lumerical HEAT at 30 um (8.4e-4 vs 8.2e-4 K/mW); theta/phi order confirmed from `layout/mzi_cell.py`.
- Coupler loss composition: 4.2% = 2.5% reflected + 1.6% radiated; true loss may be near 0.07 dB. What-if at 0.07 dB (labelled exploratory, not saved): raw error after calibration 6.2 to 8.9%, still above 5%; see `loss_budget_draft.md`.
- Layout uses edge couplers; propagation, bend and edge-coupler losses are labelled assumptions until the course or PDK gives values.

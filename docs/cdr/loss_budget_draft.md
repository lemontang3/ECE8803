# Loss budget and gain-normalised error (DRAFT, 2026-11-20)

Behavioral model, 1550 nm, v2 coupler S-matrix (sha256 50108494...6c786cf76d6, not yet confirmed by the simulation owner). All numbers provisional.

## Decision
Loss is reported in its own budget. Matrix error is reported two ways, both always shown:
- RAW coherent error (frozen primary metric; counts loss as error).
- NORMALISED error: T / sqrt(eta), eta = ||T||_F^2 / 4 (mean basis-input power transmission). No fitted gain.
The normalised metric was added AFTER seeing the first v2 results (post hoc, by team decision) and must be described that way. It does not replace the raw metric.

## Included in the budget (from the v2 coupler data)
| Item | Value | Status |
|---|---|---|
| Coupler excess loss, 1550 nm | 0.19 dB each (band 1500-1600 nm: 0.07-0.39 dB; band average 0.14 dB). Composition at 1550 nm (simulation owner): 4.2% of the power lost = 2.5% reflected to the inputs + 1.6% radiated | v2 file; the reflection (about -19 dB) is unexplained and may be numerical; if so the true loss is about 0.07 dB. Convergence run pending |
| Couplers per path | 4 to 8 (6 on average) | layout/mesh structure |
| Mean mesh insertion loss | 1.14 dB (median over all 20 cases; calibrated nominal device 1.141 dB) | study output |
| Per-input loss, nominal device after calibration | 1.04-1.24 dB | study output |
| Per-output loss, nominal device after calibration | 0.93-1.35 dB | study output |

## Not included yet (each must be filled or declared excluded)
| Item | Needed |
|---|---|
| Waveguide propagation loss | dB/cm value (PDK or simulation) x route length from layout |
| Bends / S-bends / links | per-element loss or confirmation they are inside the coupler data |
| Edge couplers (2 facets) | PDK per-facet loss |
| Heater-induced/phase-dependent loss | PDK or simulation |
| Reflections and back-coupling (about -19 dB) | not in the mesh model |
| Wavelength dependence | single wavelength only |

## Proposed assumptions for the not-included rows (from the simulation owner; NOT sourced here)
Her simulations cannot give propagation loss. Unless the course or PDK specifies values, use labelled literature assumptions and replace them when real values exist: propagation about 2-3 dB/cm; about 0.01-0.02 dB per 90 degree bend at 10 um radius; about 1.5-3 dB per edge-coupler facet. The layout uses edge couplers (16, facets at x = -900 and 4400 um), not grating couplers. Facet-to-facet extent 5.3 mm, so straight length alone adds roughly 1.1-1.6 dB at 2-3 dB/cm and two facets add 3-6 dB (estimates from the assumed ranges, not measurements). These numbers must be shown as assumptions on any slide. They show why the accuracy target cannot be set on raw field error at the fiber ports.

## What-if: coupler loss 0.07 dB (not a result)
If the -19 dB reflection is a numerical artifact the coupler loss is nearer 0.07 dB. Scaling the v2 coupler to 0.07 dB (split and phases unchanged), layout-thermal run, same seeds and protocol, medians after calibration:
| Scenario | Raw after | Normalised after | Iris correct after |
|---|---|---|---|
| nominal | 6.21% | 4.21% | 28 |
| phase only | 7.74% | 6.36% | 28 to 29 |
| splitter only | 7.04% | 5.41% | 27 to 29 |
| thermal only | 6.67% | 4.86% | 28 |
| combined | 8.94% | 7.97% | 28 to 29 |
Mean mesh loss 0.418 dB. Raw error is still above 5%, so loss is not the only limit; the as-measured case reproduces the layout-thermal numbers above (13.13, 13.89, 13.51, 13.33, 14.51% raw). Exploratory; not part of the saved study outputs.

## Error results (median after calibration; measured calibration, 24-point scans + Powell, budget exhausted in all cases)
Layout-thermal run (`results/cdr_study_layout`), principal scenarios:
| Scenario | Raw after | Normalised after (max) |
|---|---|---|
| nominal (coupler only), n=1 | 13.2% | 4.99% |
| phase only, n=5 | 13.9% | 6.95% (8.72%) |
| splitter only, n=5 | 13.6% | 6.05% (7.64%) |
| thermal only (layout), n=1 | 13.4% | 5.56% |
| combined, n=5 | 14.6% | 8.44% (9.53%) |
Only the coupler-only case is under 5% normalised. Five stochastic devices, one target: no yield claim.

## Model-based numbers from the simulation owner (reported by message; script not reviewed here)
Source: message from the simulation owner, 2026-11-20. She ran the script; this study did not see it and did not reproduce these figures. Normalised error 1.5% for the Fourier target; median 2.0% (max 3.0%) over 10 random unitaries; imbalance + phase alone 1.4%; raw 12.5% after re-programming phases with the v2 coupler in the loop. These come from re-optimising with the coupler model known (model-in-loop), a different procedure from blind terminal calibration. The 12.5% agrees with this study's exploratory "ideal split with v2 loss only" case (12.52%); the other figures are cited as her reported results, attributed to her, and kept separate from the calibration results above.

## Reading
- A raw target of 5% needs mean loss of about 0.45 dB, about 0.07 dB per coupler at 6 couplers per path, before adding routing loss.
- Calibration cannot recover loss; the normalised error shows what remains once the common loss is divided out. The remaining gap to 5% is calibration/budget, imbalance and phase, not loss.

# Parameter ledger and open inputs

Updated October 29, 2026. **Assumed** values are deliberate experiment settings, not fabrication statistics. **Pending** means the design cannot yet make a physical claim about that quantity. Freeze a copy of this ledger with each run; changing it must not silently change historical results.

| Parameter | Current choice or state | Provenance / reason | Required follow-up |
|---|---|---|---|
| Mode/polarization | Silicon TE, proposed | Simplifies one-platform implementation | Confirm supported mode and installed cross-section |
| Design wavelength | 1550 nm, assumed | Matches the course example's 1.55 µm convention | Validate selected components at this wavelength |
| Development spectral window | 1545–1555 nm, proposed sensitivity window | Provides a finite dispersion test | Revise for component model validity; do not claim operating bandwidth without an error/loss threshold |
| Layer stack, core width/height | Pending installed-PDK inspection | Geometry must match extraction | Record exact cross-section and layer map |
| MZI topology | Two couplers, input φ, internal θ | Four-port geometry and matched SAX fixture validated in 50 cases | Characterize physical couplers/heaters; validate routed full mesh |
| Mesh controls | 12 MZI phases + 4 output phases | Existing mathematical architecture | Map each to heater terminals and pads |
| Phase command | Self-phase in radians, 0…2π | Behavioral baseline | Establish physical power/voltage mapping and reachable range |
| Phase quantization | Continuous in pilot; propose 8/10/12-bit sensitivity | Illustrative control-resolution study | State quantizer equation and full-scale; no claim of available DAC hardware |
| Phase offset spread | σ=0/0.05/0.10/0.20 rad | Assumed zero-mean Gaussian draws | Fixed seeds; distinguish offset from readout/temporal noise |
| Coupler power fraction | k=clip(0.5+δ,0,1), σδ=0/0.01/0.03/0.05 | Assumed clipped Gaussian | Report clipping; obtain geometry-dependent complex scattering |
| Thermal coupling | c=0/0.02/0.05/0.10 | Assumed induced/self-phase ratio | Replace index adjacency with physical heater adjacency; no temperature claim without thermal model |
| Heater length | Course wrapper default 200 µm | Source default only | Check geometry and tuning efficiency; length alone does not imply 2π tuning |
| Heater resistance/efficiency/power | Pending | Not characterized by supplied geometry | Source/extract R and dφ/dP; otherwise omit numerical power claim |
| Settling/update rate | Pending | Acquisition counts are not timing | Source thermal dynamics before reporting update/calibration time |
| Propagation/bend/coupling loss | Pending physical parameters; zero in pilot | Ideal baseline | Extract/source loss and allocate it once per circuit segment |
| Uniform-loss diagnostic | Propose 0/1/3 dB added to whole-chip transmission | Artificial loss sensitivity | Label as lumped attenuation; report throughput separately |
| Differential-loss diagnostic | Propose extra 0/0.1/0.3 dB in a declared arm segment of each MZI | Artificial unbalanced-loss sensitivity | Freeze affected arms; compare equal total loss where appropriate; avoid calling values process statistics |
| Receiver noise | Zero in pilot; propose complex σ=0/1e−4/1e−3/1e−2 | Field units relative to unit input norm | Draw real/imag noise with std σ/√2; state per-acquisition sampling and independent seeds |
| Common reference phase | Perfectly stable in pilot | Necessary for raw coherent comparison | Propose separate drift sensitivity; define sequence/time correlations before running it |
| Encoder range/resolution and receiver saturation | Pending external-block assumptions | Determines which vectors are observable | Freeze common scaling from training/reference design and report clipping; no per-condition renormalization |
| Coherent outputs per acquisition | Four simultaneous complex channels | Assumed external receiver | Add overhead if serial/phase-stepped readout is chosen |
| Calibration scan | 16 controls × 24 settings, one pass | Implemented in phase-only seed-42 case | Preserve fixed grid/order, bounds, incumbent and acquisition log in later cases |
| Refinement | Bounded Powell, ≤200 evaluations | Initial budget choice | Report termination and error/budget curve; no global-optimum claim |
| Held-out inputs | 64 normalized complex vectors, seed 2026 | Proposed repeatable verification | Same vectors for paired device conditions; not used in calibration |
| Device ensemble | PDR seed 42 phase-only first; seeds 40–44 optional; final principal seeds 40–59 proposed | Scope narrowed by PDR triage | Preserve failures; one case is not an ensemble or yield result |
| Inference split | Iris 90/30/30, seed 8803 | Small demonstration | Save indices; training-only preprocessing; frozen digital readout |
| Core/reference electrical access | 36 pads if 18 heaters each have two separate terminals | Conservative design choice | Change only with explicit shared-return/test-structure decision |
| Optical access | 14 interfaces if full core + MZI + loopback access | Conservative design choice | Show every connection in the floorplan |
| Pad pitch / optical landing pitch | 150 µm / 127 µm proposed in placement concept | Explicit space allowances, not verified packaging or process rules | Validate actual coupling structures, routes, bend clearance and electrical access |
| Preliminary die size | 4.40 × 1.60 mm = 7.04 mm² | Measured cell envelopes plus declared reserves; see placement JSON | Recompute after couplers and routing; not final GDS dimensions |
| DRC rule deck | Not present in supplied ZIP | Confirmed archive inventory | Obtain current Canvas/instructor version |

Maintain provenance for each compact-model parameter: source file/version or DOI, extraction run ID, units, validity range and uncertainty. The [physical contract](physical-model-contract.md) explains extraction/reference planes; the [experimental protocol](calibration-and-inference-protocol.md) defines metrics and acquisition accounting.

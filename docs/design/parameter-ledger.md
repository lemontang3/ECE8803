# Parameter ledger and open inputs

Updated November 1, 2026. **Assumed** values are deliberate experiment settings, not fabrication statistics. **Pending** means the design cannot yet make a physical claim about that quantity. Freeze a copy of this ledger with each run; changing it must not silently change historical results.

| Parameter | Current choice or state | Provenance / reason | Required follow-up |
|---|---|---|---|
| Mode/polarization | Silicon TE design choice; selected physical mode pending | Installed Generic strip geometry inspected | Identify the TE-like MODE profile; do not select by mode number alone |
| Design wavelength | 1550 nm, assumed | Matches the course example's 1.55 µm convention | Validate selected components at this wavelength |
| Development spectral window | 1545–1555 nm, proposed sensitivity window | Provides a finite dispersion test | Revise for component model validity; do not claim operating bandwidth without an error/loss threshold |
| Layer stack, core width/height | Generic strip width 500 nm; core height 220 nm; stack declares 10° sidewall, 3 µm BOX/cladding | Installed geometry/stack inspection; [FastX runbook](../simulation/fastx-runbook.md) | First prepared extraction deliberately uses vertical walls/uniform silica; do not equate it with the complete stack or 200 nm course tutorial |
| MZI topology | Two couplers, input φ, internal θ; bare bbox 615.9 × 35.75 µm | Actual geometry and matched SAX fixture validated in 50 cases | Characterize physical couplers/heaters; bare-mesh ideal checks now available |
| Mesh controls | 12 MZI phases + 4 output phases | [Built control map](../../results/mesh_validation/control_map.json); 32 terminal groups | Logical pad reservations exist; implement/verify actual metal routing |
| Phase command | Self-phase in radians, 0…2π | Behavioral baseline | Establish physical power/voltage mapping and reachable range |
| Phase quantization | Continuous in current study; 8/10/12-bit sensitivity deferred | Behavioral control assumption | State quantizer equation/full-scale before a new study; no DAC hardware claim |
| Phase offset spread | Current σ=0.10 rad; optional later 0/0.05/0.20 rad | Assumed independent zero-mean Gaussian; seeds 40–44 | Preserve paired draws; not measured process variation or temporal noise |
| Coupler power fraction | k=clip(0.5+δ,0,1), current σδ=0.03 absolute power fraction | Assumed Gaussian split errors, paired seeds 40–44 | Obtain geometry-dependent complex scattering; 50:50 is not established by geometry |
| Thermal coupling | Principal c=0.02; fixed seed-42 sensitivity c=0/0.02/0.05/0.10 | Symmetric nearest-index induced/self-phase ratio; assumed | Replace index adjacency with physical heater adjacency/model; no measured temperature or efficiency claim |
| Heater length | Course wrapper default 200 µm | Source default only | Check geometry and tuning efficiency; length alone does not imply 2π tuning |
| Heater resistance/efficiency/power | Pending | Not characterized by supplied geometry | Source/extract R and dφ/dP; otherwise omit numerical power claim |
| Settling/update rate | Pending | Acquisition counts are not timing | Source thermal dynamics before reporting update/calibration time |
| Propagation/bend/coupling loss | Zero in current behavioral study; routed SAX phase/loss omitted | Explicit ideal fixtures, despite actual unequal route lengths | Extract/source complex propagation and loss; allocate each segment exactly once |
| Uniform-loss diagnostic | Propose 0/1/3 dB added to whole-chip transmission | Artificial loss sensitivity | Label as lumped attenuation; report throughput separately |
| Differential-loss diagnostic | Propose extra 0/0.1/0.3 dB in a declared arm segment of each MZI | Artificial unbalanced-loss sensitivity | Freeze affected arms; compare equal total loss where appropriate; avoid calling values process statistics |
| Receiver noise | Zero in current study; proposed later complex σ=1e−4/1e−3/1e−2 | Field units relative to unit input norm | Define per-acquisition sampling and independent seeds before study; real/imag std σ/√2 |
| Common reference phase | Perfectly stable in current study | Necessary for raw coherent comparison | Define drift sequence/time correlations before a sensitivity run |
| Encoder range/resolution and receiver saturation | No clipping/saturation; continuous signed coherent fields | Inference uses training-fitted common amplitude scale; maxima retained in protocol JSON | Establish physical range; preserve scaling across conditions, no test-derived/per-sample normalization |
| Coherent outputs per acquisition | Four simultaneous complex channels | Assumed external receiver | Add overhead if serial/phase-stepped readout is chosen |
| Calibration scan | 16 controls × 24 settings, one pass | Implemented/logged in all 20 unique study cases | Preserve grid/order/bounds/incumbent; terminal scans do not identify isolated internal phases |
| Refinement | Bounded Powell, ≤200 evaluations | 19/20 unique study cases exhaust budget | Report termination/residuals; no convergence or global-optimum claim |
| Held-out inputs | 64 normalized complex vectors, seed 2026 | Both conditions freshly observed/logged by simulated service | Same probes across devices; not optimization inputs or physical/noisy independence evidence |
| Device ensemble | Phase/split/combined n=5 each (40–44); nominal/thermal n=1 each; 3 extra thermal-sensitivity cases = 20 unique | [Study summary](../../results/pdr_study/summary.json); deterministic aliases deduplicated | Preserve all outcomes; larger/broader CDR study requires new declared scope, not duplicated seeds |
| Inference split | Iris 90/30/30, seed 8803; frozen ideal-trained readout C=100 | [Saved protocol](../../results/pdr_study/inference_protocol.json); ideal 29/30 | Preserve unchanged/worse results; no test-label calibration or condition-specific retraining |
| Core/reference electrical access | 36 pads if 18 heaters each have two separate terminals | Conservative design choice | Change only with explicit shared-return/test-structure decision |
| Optical access | 14 interfaces if full core + MZI + loopback access | Conservative design choice | Show every connection in the floorplan |
| Pad pitch / optical landing pitch | 150 µm / 127 µm proposed in placement concept | Explicit space allowances, not verified packaging or process rules | Validate actual coupling structures, routes, bend clearance and electrical access |
| Bare-core dimensions | 4.1159 × 0.311 mm; 24 links, 36 optical connections | [Built geometry/checks](../../results/mesh_validation/mesh_validation.json) | Add actual route phase/loss; excludes pads, couplers and references |
| Current full-die placement | 5.4 × 1.8 mm = 9.72 mm² | [Placement manifest](../../results/mesh_validation/placement_concept.json): actual core plus explicit reserves | Full fanout/metal/DRC pending; historical 4.4 × 1.6 mm estimate superseded |
| Per-case acquisition ceiling | 2,340 calibration + 128 verification + 60 inference = 2,528 | 50,444 actual acquisitions across 20 unique cases | Additional repeats/reference/serial readout add cost; counts are not elapsed time |
| Licensed solver status | MODE/FDTD access confirmed; prepared LSFs not yet run | [Runbook](../simulation/fastx-runbook.md) | Empty MODE build/inspection → selected mode/convergence → supermodes → conditional full-coupler FDTD |
| DRC rule deck | Not present in supplied ZIP | Confirmed archive inventory | Obtain current Canvas/instructor version |

Maintain provenance for each compact-model parameter: source file/version or DOI, extraction run ID, units, validity range and uncertainty. The [physical contract](physical-model-contract.md) explains extraction/reference planes; the [experimental protocol](calibration-and-inference-protocol.md) defines metrics and acquisition accounting.

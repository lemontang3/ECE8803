# First four-port MZI: geometry and circuit-integration validation

This is assistant-generated learning/reference work. It is **geometry-connected behavioral integration validation**, not a measured/foundry-qualified device model. Coupler splitting, propagation, heater efficiency, loss and dispersion still require characterization or explicit assumptions.

## What has been executed

- Installed a separate Python 3.12.13 environment with course-tested gdsfactory 9.51.0 and gplugins 2.1.5. All resolved dependencies are in `requirements-pdk-lock.txt`.
- Ran the original course self-test: **all 23 components built**. The registry-collision warning is expected; the font-cache warning was nonfatal.
- Registered a project directional-coupler wrapper, thermal-phase wrapper, matched straight and two-input/two-output MZI without modifying the course source.
- Built a bare cell of **615.9×35.75µm**, with optical in/out span 600µm and channel pitch 30µm. Pads and electrical routing are not included.
- Extracted the actual six-component/six-connection netlist. Kept the four optical port mappings and every optical connection in the SAX adapter; preserved the full electrical-access inventory separately.
- Tested 50 combinations of θ, φ and balanced/unequal split ratios. Maximum complex-entry difference from the analytical MZI is 1.25e−16 or less; all tests use 1e−10 tolerance.
- Checked the full reciprocal scattering matrix, lossless conservation and passive behavior under assumed internal attenuation. The coherent `[1,1]/sqrt(2)` input test verifies φ, which a single-input power sweep alone cannot do.
- Exported/reopened the preliminary GDS and checked its bounding box. **No DRC was run.** Electrical continuity/pad routing are not independently verified.

The 16 exported electrical access ports represent directional access to four declared terminal groups (two terminals for each of two heaters). They do not mean 16 independent heaters or 16 required pads.

## Reproduce

From the repository root, create a separate Python 3.12 environment and install the lockfile:

```sh
python3.12 -m venv .venv-pdk
.venv-pdk/bin/python -m pip install -r requirements-pdk-lock.txt
.venv-pdk/bin/python vendor/pai_pdk/pai_pdk.py
.venv-pdk/bin/python experiments/validate_mzi_pdk.py
```

The numerical reference/calibration experiments use the separate `.venv` described in `experiments/README.md`. Exact Python/package versions, assertions and source hashes for this validation are recorded in `mzi_validation.json`.

## Files and interpretation

- `course_self_test.txt`: original course self-test output.
- `raw_netlist.json`: complete extracted interface/connectivity description.
- `optical_netlist.json`: optical-only SAX input derived from that description.
- `ports.json`: physical port locations, directions, types and widths.
- `mzi_preliminary.gds`: bare component layout; **not a final or DRC-clean chip**.
- `phase_sweeps.csv` and the figures: reproducible θ and phase-sensitive φ tests.
- `mzi_validation.json`: test results and model assumptions.

The fixture removes common propagation phase and uses phase-neutral straights and assumed coupler scattering. It deliberately tests port/control/network consistency, not wavelength behavior or a physical 50:50 coupler design. Next physical checks: obtain/extract coupler response, model heater command-to-phase/loss, wire terminals to pads, and run the actual course DRC deck when available.

![Bare project MZI](mzi_layout.png)

![Two independent phase-control checks](mzi_phase_validation.png)

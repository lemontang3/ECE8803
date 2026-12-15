# A Calibration-Aware 4×4 Silicon Photonic Linear Processor

**Aparnaa Iyer · Sharanya Dattatreya · Tanmay Gupta**

[Explore the layout](layout/) · [Run the experiments](experiments/README.md) · [Inspect the coupler simulations](results/coupler_fdtd/)

How accurately can a photonic processor implement a matrix when only its inputs and outputs are accessible? We designed and simulated a four-mode silicon photonic mesh at 1550 nm. Six Mach–Zehnder interferometers and sixteen thermo-optic phase shifters control how four optical fields interfere at the outputs.

![Routed four-mode interferometer mesh](results/mesh_validation/mesh_core_layout.png)

## Calibration results

We simulated five devices with phase offsets, splitter imbalance and thermal crosstalk. Increasing the number of calibration measurements reduced the median field error on held-out inputs. Optical attenuation still limited the accuracy of the raw outputs.

| Calibration acquisitions | Median error after gain normalization | Median raw error |
|---|---:|---:|
| 2,340 | 11.2% | 13.47% |
| Up to 9,540 | 2.0% | 8.31% |

With the larger budget, four of five devices fell below 5% error after gain normalization. All five exceeded 5% raw error. At a 30 dB output signal-to-noise ratio, median normalized error rose to 10.8%.

## From coupler to circuit

- **Directional coupler.** A 3D FDTD simulation of the 22 µm coupler gave 51.3% cross-port transmission as a fraction of transmitted power. A grid correction derived at 20 µm brought the estimate to 49.94%.
- **Fourier transform.** Fitting the phase settings to the coupler model yielded 1.3% gain-normalized matrix error.
- **Layout.** The estimated on-chip loss was 2.0–2.8 dB against a 1.5 dB target. These results describe simulations and layout estimates. Fabricated-device performance remains unverified.

## Reproducing the baseline

Run the behavioral calibration and inference study from the repository root with Python 3.12.

```sh
python3.12 -m venv .venv-study
.venv-study/bin/python -m pip install -r requirements-study.txt
.venv-study/bin/python experiments/pdr_study.py
```

This earlier [behavioral study](results/pdr_study/README.md) isolates phase, splitter and thermal effects. It omits physical loss and receiver noise and uses a smaller calibration budget than the extended study above.

| Component | Implementation and data |
|---|---|
| Circuit models | [Analytical models](models/) and [four-port MZI validation](results/pdk_validation/) |
| Device simulation | [Lumerical scripts](simulation/lumerical/) and [coupler results](results/coupler_fdtd/) |
| Physical design | [Mesh layout](layout/mesh_cell.py), [pad routing](build_chip_pads_v5.py) and [layout validation](results/mesh_validation/) |
| Calibration | [Experiment scripts](experiments/) and [archived results](results/) |

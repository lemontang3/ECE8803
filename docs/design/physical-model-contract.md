# Physical design and model contract

Status: design decisions and acceptance gates, based on source inspection on October 29, 2026. The course 23-cell build self-test and the first bare-MZI/SAX integration checks now pass; see [evidence](../../results/pdk_validation/README.md). Component optical/thermal characterization and full-chip routing remain pending. Numerical defaults below are starting assumptions unless explicitly identified as source facts.

This contract connects the mathematical processor to a physically drawn circuit. A result is ready for review only when its ports, controls, units, reference planes, and model provenance are defined.

## 1. Architecture to implement

The committed core implements a four-mode coherent transformation, ideally `y = Ux`, using six tunable two-input/two-output Mach-Zehnder interferometers (MZIs) and four output phase controls. Hardware is represented by a transfer matrix `T`, which becomes generally nonunitary when loss is included. The present pilot's phase, thermal and lossless-coupler errors alone preserve unitarity.

Use the same mode-pair sequence as [the mathematical model](../../models/mesh.py):

1. Layer 1: MZI 0 on channels (0,1), MZI 1 on (2,3).
2. Layer 2: MZI 2 on (1,2); channels 0 and 3 bypass this layer.
3. Layer 3: MZI 3 on (0,1), MZI 4 on (2,3).
4. Layer 4: MZI 5 on (1,2); channels 0 and 3 bypass this layer.
5. Four independently controlled output phases, one per channel.

The mathematical MZI convention is

`M(theta, phi) = C2 · diag(exp(i theta), 1) · C1 · diag(exp(i phi), 1)`.

Vectors are columns, the rightmost matrix acts first, and `exp(+i phase)` is the phase convention. Therefore `phi` lies on the first input arm **before** the first coupler, and `theta` lies on one internal arm between the couplers. The drawn cell must implement this order, or the analytical model and programming method must be changed and revalidated together. With six two-control MZIs plus four boundary phases, the current architecture has **16 controls**.

Proposed baseline: one silicon TE platform at 1550 nm, with thermal controls for static programming. Confirm the actual layer stack and cross-section in the installed course PDK. This avoids unnecessary Si/SiN transitions and separates slow weight updates from external input-data encoding. It is a design choice, not a measured process specification.

General nonunitary matrix multiplication is outside this committed core. Do not attribute arbitrary learned weights to one unitary mesh without specifying additional scaling/mixing hardware.

## 2. Course components and project cells

Source: [pai_pdk.py](../../vendor/pai_pdk/pai_pdk.py), [registration example](../../vendor/pai_pdk/examples/11_custom_cell_register.ipynb), and [package notes](course-package.md).

The supplied `mzm()` is a PN/heater modulator with documented optical ports `in_o1` and `ou_o1`; it is not directly the required four-port cell. `mux_demux_2ch()` is a four-port passive unbalanced interleaver, also not the programmable project cell.

The curated `pai.CELLS` dictionary has no standalone directional coupler or MMI. Register a uniquely named project coupler and a true 2×2 MZI rather than silently assuming inherited Generic PDK cells satisfy the course component restriction. A project wrapper built from Generic geometry is a candidate implementation; document it and ask the instructor whether this is an acceptable custom cell. Keep the supplied PDK unchanged.

`thermal_phase_shifter(length=200)` calls `gc.straight_heater_metal`. The active-device notebook discusses a missing `straight_heater_metal_undercut` model. This may reflect nesting/partials; inspect the generated leaf netlist rather than guessing the correct model name.

Inspect actual function implementations and built geometry when source comments conflict. Some comments still call active devices pad-ready, but the implementations and wiring examples require separate pads and routing. The actual SiN bend wrappers default to 20 µm; do not promote a different tutorial value or any default radius into a verified process rule.

## 3. Optical and electrical interfaces

### Core optical interface

| Logical port | Meaning | Required definition |
|---|---|---|
| `in_0` through `in_3` | Four complex optical input amplitudes | Physical port name, position, orientation, layer, mode/polarization, reference plane |
| `out_0` through `out_3` | Four output fields | Same information, with receiver channel mapping |

Treat these as logical names until the actual component ports are inspected. Document the mapping; do not rely on automatic port renaming or sorted dictionary order to define channel order.

### Control mapping

Use control indices `2j` and `2j+1` for MZI `j`'s internal `theta` and input `phi`, respectively; indices 12–15 are output phases on channels 0–3. The final mapping must contain one row per control:

| Control ID | Phase role / channel | Layout instance | Heater terminal pair | Pad IDs | Command units and bounds | Model parameter | Calibration record |
|---|---|---|---|---|---|---|---|
| `theta_0` / index 0 | MZI 0 internal arm | To be filled from actual layout | To be filled from actual ports | To be assigned | Abstract phase first; physical drive later | Exact instance-setting key | Sweep/fit provenance |
| `phi_0` / index 1 | MZI 0 input arm | To be filled from actual layout | To be filled from actual ports | To be assigned | Same convention | Exact instance-setting key | Sweep/fit provenance |
| Remaining controls | Expand the pattern through output phase 3 | Required before final layout | Required | Required | Required | Required | Required |

The `l_e1…e4` and `r_e1…e4` heater ports are access orientations for two contact groups, not eight independent electrodes. Check physical continuity and select suitable routing ports. Electrical mapping must survive even if the optical simulator omits electrical ports.

### Conditional I/O budget

If every heater has two independent external terminals, 16 core heaters require **32 pads**. A separate two-control reference MZI adds **4 pads**, for **36 pads total**. Shared returns can reduce this count, but require an explicit electrical/routing design and cannot be assumed silently.

If all test structures are externally accessible, the core requires 8 optical interfaces, the four-port reference MZI 4, and a loopback 2: **14 optical interfaces total**. Fewer reference ports are possible only with a corresponding change to the characterization procedure.

Pads and fiber access may determine die size. As an arithmetic planning example, 18 pads at 150 µm pitch with 80 µm pad width span `(18−1)×150 + 80 = 2630 µm` before margins. This is not a measured project width. Also note that `pad()` defaults to 80×80 µm while `pad_row()` defaults to a Generic `pad_small` component; explicitly select the intended pad rather than assuming equivalence.

## 4. External system boundary and observables

Show a coherent source feeding an external input encoder and a reference/local-oscillator path. Four encoded fields enter the PIC. Four external reference-assisted receiver channels recover the output fields. Controller electronics set heater commands and collect observations.

The current acquisition budget assumes one applied input vector and all four complex outputs read in parallel against a stable reference. A power-only detector does not recover these signed/complex outputs. If the receiver uses phase stepping, serial channel readout, repetitions, or reference scans, count that overhead explicitly.

State input normalization, encoder range/resolution, reference stability, receiver noise, saturation assumptions, and heater settling assumptions. Do not present ideal software access to complex fields as a physical photodetector measurement. Do not insert terminating on-chip photodetectors into the core merely because the library provides them; doing so changes the readout interface.

## 5. Component-model contract

Every model must declare:

- Optical port ordering and scattering-matrix convention.
- Wavelength, length, control, loss, and temperature units.
- Mode/polarization and reference-plane locations.
- Parameters provided by geometry, extracted simulation, literature, or explicit sensitivity assumptions.
- Valid wavelength/control range and known limitations.

The course SAX examples use `wl=1.55` for 1550 nm. Use consistent length/wavelength units and document conversions. Convert power loss in dB to **field amplitude** with `10^(−loss_dB/20)`.

A first reciprocal phase-shifter model may use

`s21 = 10^(−loss_dB/20) × exp[i(2π neff L / wavelength + phase_control)]`,

with equal reverse transmission when reference planes and port conventions are matched. This expression is a proposed behavioral model, not characterized PDK data. Do not use complex conjugation as the reciprocal reverse-propagation rule.

Separate abstract commanded phase from heater voltage/current/power. A physical thermal model must state heater resistance, drive mapping, phase efficiency, accessible range, and thermal coupling, with provenance. When these are unknown, retain an explicitly labeled sensitivity model. Wrapping an optical phase modulo 2π is not automatically equivalent to wrapping the heater command when neighboring heaters experience crosstalk.

**Count propagation phase exactly once.** Keep an inventory of which model owns the phase and loss of every straight, bend, active section, and interconnect. A lumped MZI model cannot include full arm propagation while separately modeled arm segments include it again. Conversely, bypass paths must not be omitted from phase/loss accounting.

The ideal coupler model assumes a power split ratio `k`; geometry alone does not establish `k=0.5`. Provide extracted or assumed wavelength-dependent coupler parameters, excess loss, and any reflection approximation. A source model can be passive and still be an inaccurate model of the particular drawn geometry.

## 6. Component extraction and convergence plan

Run focused extraction only after the geometry, polarization, and wavelength are fixed. Whole-chip FDTD is not required to validate the circuit hierarchy.

1. **Waveguide:** use MODE/FDE to characterize supported modes, effective index, group index/dispersion, and selected geometry sensitivities for the actual cross-section. Record material models, domain, mesh, boundaries and mode selection. Check the chosen mode stays consistently tracked across sweeps.
2. **Coupler:** use selected FDTD or appropriate mode-based simulations to obtain complex transmission through the chosen splitter geometry over the intended wavelength window. Define and de-embed access reference planes so exported phases match the circuit model. Record unused-port treatment and reflected/radiated power rather than silently normalizing it away.
3. **Heater:** start with a declared phase-control model. Use a course-provided model, sourced parameters, or a justified HEAT/optical calculation if available to map drive to phase and estimate thermal coupling. Do not claim a thermal result from layout distance alone.
4. **Routing:** use consistent propagation and bend models for actual extracted lengths and bends. Add crossing models only if crossings exist; record their loss and crosstalk assumptions.

For each extracted component, vary the numerical settings that could change the conclusion: mesh resolution, simulation domain/boundary placement, simulation duration or convergence criterion, and wavelength sampling as relevant. Choose the acceptance tolerance before comparing runs; retain at least the final two refined settings and their change in the metrics used by the project. Do not declare convergence from one run or from a smooth-looking spectrum.

Export raw data, interpolation method, units, geometry, tool/version, source/model references, and numerical settings with each compact model. Compare analytical limits and energy balance; explain discrepancies. A plotted curve is not sufficient provenance.

## 7. SAX and layout-derived verification

Build the actual cell, extract its netlist, and inventory the leaf components and exposed ports before constructing the model dictionary. Keys must match the actual netlist names. Identify whether electrical ports must be excluded from optical extraction in the installed version, while preserving their separate control mapping.

At the MZI level, require:

- Two optical inputs and two outputs with correct channel ordering.
- Independent control of internal and input phase.
- Complex-field agreement between analytical and SAX models under identical parameters/reference planes.
- Expected bar/cross behavior, passivity, and lossless power conservation in the ideal limit.
- Explicit tests of non-50:50 couplers, finite phase range, loss, and wavelength dependence as those models are introduced.

At mesh level, require identity, permutation, normalized Fourier, and random-unitary cases. Compare the hand-built mathematical model with the layout-derived circuit. For a reciprocal reflectionless multiport, the reverse block is the transpose of the forward block under consistent ordering; the forward computation matrix need not itself be symmetric.

Verify again after routing. Layout-dependent path lengths, bypasses, bend losses, and heater adjacency may invalidate a schematic-only calibration. Keep absolute transmission separate from any gain/phase-normalized numerical accuracy metric.

## 8. Layout and DRC gates

Derive the rough die width and height from placed cells, fiber access, pads, routing corridors, and clearance. The course example's 4000×2000 µm boundary is not a required or validated project size.

Start with a layout concept separating core optical inputs/outputs and electrical pad access. Preserve adequate space for the reference MZI and loopback, and show all their external connections. Document crossings, path lengths, bend constraints, metal routing layers, and thermal spacing. Replace the current index-neighbor crosstalk model with actual physical-neighbor information when geometry exists.

Before claiming layout readiness:

1. All optical connections agree in layer, width, orientation, and intended mode.
2. No unintended dangling internal ports, shorts, or channel swaps remain.
3. Every heater terminal reaches its declared pad or shared-return network.
4. The layout-derived optical response matches the intended model within a declared tolerance.
5. A dimensioned floorplan and routing assumptions are available.

The supplied ZIP contains no DRC deck. Obtain the current instructor deck and record its version, run configuration, violations, and resolution. Until then, call the layout preliminary. DRC checks geometry rules; it does not by itself prove optical functionality or electrical connectivity. Retain those as separate verification gates.

## 9. Reproducible environment and unresolved decisions

The package requirements report testing with gdsfactory 9.51.0 and gplugins 2.1.5, while the package README recommends Python 3.14 and the module describes Python 3.12–3.14. These are supplied-package statements, not independent compatibility verification. The existing Python 3.9.6 reference environment has only been used for the analytical experiment and should not be treated as the layout environment.

Create a separate layout/SAX environment, reproduce the course self-test, and record exact resolved versions before pinning it for teammates. Retain failures and explain any version change. Notebook 16 deliberately omits active models and is expected to fail; that is distinct from an environment failure.

The remaining explicit decisions are: instructor acceptance of the registered project coupler/MZI, active-model parameters, current DRC deck, external coherent-receiver assumptions, final pad strategy, and supported tool access for component extraction. Resolve these with concrete diagrams and model tables. Missing values remain labeled assumptions or open decisions; they must not be filled with invented process data.

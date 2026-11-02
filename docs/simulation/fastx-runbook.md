# FastX physical-simulation runbook

Prepared November 1, 2026 for Ansys Lumerical 2025 R2. Tanmay has confirmed that MODE and FDTD are available through FastX. **No licensed solver has been run or validated by these preparation steps.** The scripts build candidate models; first inspect them in the installed application. Keep the native `.lms`/`.fsp` files with the exported data outside routine Git history.

## First checkpoint: build and inspect one waveguide

1. Open a **new, empty MODE project** so existing work is not overwritten.
2. Copy the contents of [01_mode_waveguide_setup.lsf](../../simulation/lumerical/01_mode_waveguide_setup.lsf) into the Script Prompt and execute it **once**. The script does not calculate modes, save a file, or delete existing objects.
3. Inspect the YZ cross-section and object properties. It must show one **0.500 µm-wide × 0.220 µm-high** silicon rectangle, surrounded by silica, with an X-normal FDE region. The core spans z = 0…0.220 µm. Check the exact material names: `Si (Silicon) - Palik` and `SiO2 (Glass) - Palik`.
4. Send a screenshot of the cross-section/object list and any Script Prompt error. If a property is rejected, stop and share the exact error; do not repeatedly rerun the whole block and create duplicate objects. Open object properties manually; `edit;` is not supported in this installation.

**Why this checkpoint matters:** the course FDE tutorial uses a 0.500 × **0.200** µm rectangle, while the installed Generic PDK layer stack specifies a **0.220** µm core. It also specifies a 10° sidewall angle, 3 µm BOX, and 3 µm cladding. This first model deliberately uses **vertical walls and uniform silica**, omitting the finite BOX/substrate. Confirm that simplified starting model before interpreting results as project parameters. A 200 nm tutorial reproduction is a separate comparison, not the 220 nm project extraction.

The setup uses `wg_height`, because `h` is a predefined Lumerical constant. Its initial 3 × 3 µm FDE region has 150 × 150 cells and transverse PML boundaries. These are starting numerical settings, not proof of convergence. Material overlap priority makes the silicon core take precedence over the silica rectangle.

## Run order for Tuesday's PDR

| Priority | Work | Evidence to bring back | Scope limitation |
|---|---|---|---|
| 1 | Inspect waveguide setup, then solve at 1550 nm | Cross-section, TE-like mode profile, complex effective index | Simplified stack explicitly labeled |
| 2 | Refine waveguide mesh/domain | Parameter table and change in effective index | Smooth fields alone do not establish convergence |
| 3 | Solve coupled-guide even/odd modes | Two profiles, indices, uniform-section coupling estimate | Does not include S-bends or full-device scattering |
| 4 | Inspect actual full-coupler FDTD setup and memory estimate | Geometry, source/monitor locations, planned extraction | Do not start an unaffordable run merely to have FDTD activity |
| 5 | If resources permit, run one full-coupler scattering column and refine it | Complex transmission/reflection, energy accounting, convergence comparison | One column is not a full four-port matrix |

Finish the first three checkpoints before a broad sweep. If the full 3D coupler is too expensive before PDR, show its prepared setup and the completed MODE evidence with the exact missing validation stated. Whole-chip FDTD is not part of this queue.

## MODE: first solve and export

After the geometry checkpoint, select the FDE analysis context. Set wavelength to **1.55e-6 m** and request several trial modes (start with eight). This short Script Prompt block performs the first solve:

```text
setanalysis("wavelength",1.55e-6);
setanalysis("number of trial modes",8);
number_found = findmodes;
?number_found;
```

If an analysis-property name is rejected, use `?setanalysis;` to list the installed analysis properties and share the output. Do not invent a replacement checkbox. Inspect the resulting profiles: for X propagation, the TE-like mode should have dominant in-plane transverse electric field Ey. Select it by profile/polarization, not blindly by mode number. Confirm that its effective index is physically consistent with the actual material indices at this wavelength.

After identifying the correct mode, use its actual D-CARD name in place of `mode1` below. Query available fields before exporting:

```text
?getdata("mode1");
```

For a confirmed TE-like `mode1` with the listed data available:

```text
lambda0 = 1.55e-6;
neff = getdata("mode1","neff");
Ey = getdata("mode1","Ey");
y = getdata("mode1","y");
z = getdata("mode1","z");
matlabsave("mode_TE_1550_h220_mesh20nm",lambda0,neff,Ey,y,z);
```

Choose a new filename for each run so earlier convergence evidence is preserved. Export Ex/Ez and polarization data as well when available. Save a screenshot identifying the selected mode and the native MODE project. The `.mat` file is a numerical export; MATLAB is not required to read it later in Python.

### Waveguide convergence and optional group index

Keep geometry/materials/wavelength fixed and compare at least:

- Initial mesh: 3 × 3 µm, 150 × 150 cells (nominal 20 nm steps).
- Refined mesh: 3 × 3 µm, 300 × 300 cells (nominal 10 nm steps).
- Boundary check: 4.5 × 4.5 µm with 450 × 450 cells, retaining the nominal 10 nm step; enlarge the silica rectangle if needed. Save the previous run before changing layout settings.

Record actual mesh settings, Re/Im(neff), mode profile/polarization, and the differences. Translate index uncertainty into phase uncertainty for an intended path length L: `delta_phase ≈ 2π L delta_neff / wavelength`. This connects numerical precision to the circuit's accuracy budget. Two levels are evidence of a convergence check, not automatic proof that the result is converged. If changes exceed the declared numerical-error allocation, refine again or label the unresolved uncertainty.

Group index is optional at the first checkpoint. Do not report it merely because neff is available. Either export a documented, actually computed group-index result or track the same mode at 1549/1550/1551 nm and estimate `ng = Re(neff) − wavelength × d Re(neff)/d wavelength`. Repeat with half that wavelength step to assess derivative sensitivity. Keep the material-dispersion treatment consistent and label this as a numerical estimate. The source-mode Advanced dialog is not where to look for a nonexistent group-index checkbox.

## MODE: uniform coupled section

In another new empty MODE project, run [02_mode_coupled_section_setup.lsf](../../simulation/lumerical/02_mode_coupled_section_setup.lsf) once. This creates two 500 × 220 nm cores with **236 nm edge gap** (736 nm center separation), in the same simplified silica stack. Inspect before solving.

At 1550 nm, identify the TE-like even and odd supermodes by the relative Ey signs across the two guides. Save both full profiles and complex indices. Do not infer parity from numerical ordering. For identical, low-loss guides, the straight-section approximation is

`delta_beta = 2π × (Re(neff_even) − Re(neff_odd)) / wavelength`

`P_cross / P_in ≈ sin²(delta_beta × L / 2)`

with **L = 20 µm** for the project's uniform coupling section. Report both indices, delta_beta, and the estimated split. Recheck the coupled-guide result with transverse mesh refinement (200/150 cells → 400/300 for its 4 × 3 µm domain) and a larger domain at the same mesh step. A small index-difference error can materially change the predicted split.

This estimate excludes approach/departure S-bends, excess loss, reflections, and port transition effects. A single fundamental-mode FDTD source placed inside the parallel-guide section excites a supermode, not automatically an isolated-channel input; such a setup must not be used naively to claim the full coupler's splitting ratio. The MODE estimate is the inexpensive first check. A uniform-section FDTD cross-check would require a carefully phased even/odd superposition or separately specified transitions and is not the default PDR task.

## FDTD: actual full coupler, build before running

The project cell is `pai_compute_coupler(gap=0.236, length=20, dy=30, dx=40)` in [mzi_cell.py](../../layout/mzi_cell.py). It contains **both S-bend pairs plus the 20 µm parallel section**, spanning 100 µm in X. Its GDS layer is WG `(1,0)`. The supplied export preserves its actual polygons:

- [pai_compute_coupler.gds](../../results/simulation_specs/pai_compute_coupler.gds)
- [geometry and assumption manifest](../../results/simulation_specs/coupler_geometry.json)
- [regeneration script](../../simulation/lumerical/export_coupler_spec.py), run using the PDK Python environment

Copy the GDS into the remote FDTD working directory, then paste/run [03_fdtd_full_coupler_setup.lsf](../../simulation/lumerical/03_fdtd_full_coupler_setup.lsf) once in a new empty FDTD project. The script imports the full cell, adds 10 µm straight extensions, a 3D region, one source, four DFT monitors, and four matching mode-expansion monitors. **It does not run the solver.** A GDS import extrudes vertical polygons; it does not implement the Generic stack's sidewall angle or a complete fabrication stack.

| Port | Role | GDS reference plane (x,y), µm | Monitor plane x, µm |
|---|---|---|---:|
| p1 / o1 | Lower left | (−40, −14.632) | −43.5 |
| p2 / o2 | Upper left; first source | (−40, 15.368) | −43.5 |
| p3 / o3 | Upper right; through for p2 | (60, 15.368) | 63.5 |
| p4 / o4 | Lower right; cross for p2 | (60, −14.632) | 63.5 |

The first source, `src_p2`, is at x = −45 µm, propagates **+X**, and selects the fundamental TE mode over 1545–1555 nm. Inspect its calculated profile. Monitors `field_p1`…`field_p4` and `mode_p1`…`mode_p4` share their respective cross-sections. The script uses `adddftmonitor`, not deprecated `addpower`.

Before any long run, inspect top and transverse views, confirm silicon wins material overlaps, verify continuous access guides into the PML, verify source/monitor mode profiles and material fitting, and obtain the application's mesh/memory/resource estimate. The 100 × 30.5 µm planar footprint can make full 3D FDTD expensive. Its initial mesh accuracy 2, coupling-region 40/20/20 nm override, 5 ps duration, 1e−5 shutoff, and 41 frequency samples are **starting candidates**, not proven adequate settings. Share the estimate and geometry first; use the actual visible interface to decide the next run.

### Full-coupler extraction and convergence

For the first p2 excitation, retain both complex coefficients and powers. Positive-axis expansion coefficients `a` represent +X propagation; `b` represent −X. Thus p2 incident amplitude is `a2`, left outgoing amplitudes are `b1,b2`, and right outgoing amplitudes are `a3,a4`. Export the mode normalization N and frequency/wavelength arrays; raw coefficient magnitudes alone are not automatically normalized S-parameters. Check modal phase conventions and use a straight-reference simulation to validate propagation/normalization.

Inspect available result names after a successful run with `?getresult("mode_p2");`. The setup associates expansion label `p2` with `field_p2`; use the returned dataset name rather than guessing. Export each full expansion dataset with `matlabsave`, including `a`, `b`, `N`, forward/backward power and frequency. For final multiport extraction, native FDTD ports and its S-parameter sweep are the vendor-recommended alternative to separate sources/expansion monitors.

One p2 run supplies **one scattering column**. The other left input and, for a complete reciprocal four-port check, both right inputs need separate excitations. Right-input sources propagate −X. Keep a port-order table with every export. For p2, track through/cross, reflection into both left channels, and guided-output sum; characterize absorption/radiation or unresolved power separately. Do not normalize through plus cross to one and thereby erase loss.

The monitor planes include **3.5 µm of added guide on each side**. Either de-embed using verified propagation/reference conventions or retain those access lengths in the circuit model; never count them twice. Likewise, matching S-bend/coupler models must include their actual propagation phase exactly once. Preserve the raw monitor-plane export before any correction.

Refine one factor at a time: mesh accuracy and coupling-region steps; PML distance/domain; duration/shutoff. Suggested second candidates are accuracy 3 with 20/10/10 nm coupling override, larger transverse clearance at fixed physical device/reference planes, and 10 ps/1e−6 termination. Check resource cost before refinement. Compare complex S-elements, power split, reflection and unresolved power against the project's predeclared numerical-error allocation. A successful run or a smooth spectrum alone is not convergence. If only the initial run is affordable, report it as unconverged preliminary evidence.

## Export contract and handoff

For every result deliver: native project filename, tool/version, source commit/GDS hash, geometry and stack assumptions, material database names/fits, wavelength(s), solver/domain/mesh/boundaries, mode identity, reference planes, control settings, convergence history, and raw numerical data. Include screenshots only as supporting context.

- MODE CSV/MAT fields: wavelength in meters; complex neff; selected mode ID and polarization/profile; geometry/mesh run ID. Include ng only when actually computed with its method.
- Coupled MODE: both mode indices/profiles, gap/width/height, assumed straight length, delta_beta in rad/m and estimated cross power. Label `uniform_section_estimate`.
- FDTD: complex S or raw normalized-expansion ingredients versus frequency/wavelength; input/output port map; reference-plane convention; loss/reflection/residual accounting; numerical settings. A CSV S table should include `wavelength_m, output_port, input_port, S_real, S_imag, model_scope, run_id`.

The first user handoff is only the MODE setup screenshot/error. The next handoff is the selected TE-like mode and numerical export. We will review each checkpoint before increasing runtime or adding sweeps.

## Sources and validation status

Geometry was inspected from the installed gdsfactory **9.51.0** Generic strip cross-section/layer stack and the current project coupler; the GDS export was generated locally. Source code and metadata do not establish electromagnetic performance. The supplied course `ECE8803_PAI_Lumerical_FDE_Tutorial.pdf`, pages 3–4, specifies the separate 500 × 200 nm Palik-material tutorial example. The LSF files have been reviewed against documented commands but have **not** been executed in Lumerical 2025 R2; installation-specific property differences must be resolved from the actual error/UI.

Primary command references: [addfde](https://optics.ansys.com/hc/en-us/articles/360034404294-addfde-Script-command), [FDE solver settings](https://optics.ansys.com/hc/en-us/articles/360034916973-FDE-solver-Simulation-object), [setanalysis](https://optics.ansys.com/hc/en-us/articles/360034925113-setanalysis-Script-command), [findmodes](https://optics.ansys.com/hc/en-us/articles/360034405214-findmodes-Script-command), [gdsimport](https://optics.ansys.com/hc/en-us/articles/360034406974-gdsimport-Script-command), [FDTD addmode](https://optics.ansys.com/hc/en-us/articles/360034924353-addmode-Script-command), [mode expansion setup](https://optics.ansys.com/hc/en-us/articles/360034924573-addmodeexpansion-Script-command), [modal normalization and S-parameter extraction](https://optics.ansys.com/hc/en-us/articles/360034902433-Using-and-understanding-Mode-Expansion-Monitors), [matlabsave](https://optics.ansys.com/hc/en-us/articles/360034928113-matlabsave-Script-command).

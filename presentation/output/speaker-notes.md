# PDR review draft: speaker notes

## 1. Calibration-Aware 4×4 Photonic
Linear Processor

35 s, Aparnaa. Our project designs a programmable four-mode unitary optical core and asks how much error a measurement-limited calibration can recover. The deliverables are simulations and a chip layout. Neural-network linear operations motivate the core, but we are not claiming an electronic-accelerator speed or energy advantage. Since the proposal, we have made the measurement budget explicit and added thermal sensitivity and a frozen inference comparison.
Sources: https://arxiv.org/abs/1610.02365 ; https://arxiv.org/abs/1603.08788 ; https://arxiv.org/abs/2109.05367

Evidence/source: Shen et al. (2017), Clements et al. (2016), Hamerly et al. (2022)

## 2. System boundary and targets

60 s, Aparnaa. Four input numbers are encoded in coherent optical fields, including their relative phases. The designed die contains the unitary mesh, thermal controls, interfaces and test structures. The laser, encoder, shared reference, coherent receiver and controller remain external behavioral blocks. A direct power detector cannot recover signed or complex outputs. One acquisition observes all four complex outputs for one known input. Our primary accuracy metric is raw coherent output error at a fixed reference, and optical throughput is separate. The provisional 5% goal applies to the declared lossless phase-only Fourier benchmark. Physical loss, noise, tuning power, speed and bandwidth are not demonstrated.

Evidence/source: docs/design/physical-model-contract.md; docs/design/calibration-and-inference-protocol.md

## 3. Six MZIs and sixteen phase controls

70 s, Aparnaa. The mesh has four layers of nearest-neighbor mixing: pairs 01 and 23, then 12, then 01 and 23, then 12. Every MZI has an input phase phi and internal phase theta. Four boundary phases complete 16 controls. The expanded cell uses C2 D(theta) C1 D(phi), acting on column fields. With upper input only, theta sweeps output power between ports; a coherent two-input check exposes phi. A single-cell layout-derived circuit matches the analytical convention in 50 cases. The routed full-core circuit also agrees for the Fourier settings, 12 random control settings and 31 sweep points. These fixtures test connectivity and conventions, with assumed splitting and phase-neutral routes.

Evidence/source: results/pdk_validation/mzi_validation.json; results/mesh_validation/mesh_validation.json

## 4. Calibration algorithm and measurement budget

60 s, Tanmay. Start with the ideal programmed settings and measure four basis responses. Scan 24 candidate values of each of 16 controls using the end-to-end response. Retain a candidate only when it improves the measured objective. Then run bounded Powell refinement, at most 200 four-basis evaluations, retaining the best measured setting. Powell is local optimization, so there is no global-optimum claim. Verify with 64 separate complex inputs before and after. The inference test requires another 30 inputs per condition. The controller sees measurements and the target, never hidden device errors. Phase spread, splitting spread and thermal coupling are declared sensitivities, not measured fabrication distributions.

Evidence/source: experiments/pdr_study.py; results/pdr_study/summary.json

## 5. Optical error falls, but inference can worsen

110 s, Tanmay. These are behavioral simulations at one fixed Fourier target. Phase, splitter and combined scenarios each have five prespecified virtual devices. Thermal-only has one deterministic device, not five independent samples. Median field error falls from 16.80 to 5.15 percent for phase offsets, 5.13 to 2.40 percent for splitter errors and 45.12 to 11.75 percent for combined errors. Two of the five phase cases meet the provisional 5 percent benchmark. Nineteen of twenty unique studies including the thermal sensitivity hit the refinement budget. The frozen Iris classifier reaches 29 of 30 in the ideal case. One phase case improves, splitter cases are unchanged, all five combined cases lose one correct prediction, and thermal-only falls from 29 to 26. The calibration objective is optical field error, not classification margin. Lower average field error does not guarantee better decisions on this small test set. We keep these negative results.

Evidence/source: results/pdr_study/summary.json; fixed Iris split, 90 train / 30 validation / 30 test

## 6. Routed core and preliminary die placement

70 s, Sharanya. The bare optical core now contains actual routed geometry, six MZIs and four output heaters. Its bounding box is 4.116 by 0.311 millimeters. Twenty-four links and bypasses contribute 8.502 millimeters of length, excluding internal cells. Every internal optical port is connected or exposed as an external port. The revised 5.4 by 1.8 millimeter die concept reserves 36 heater pads and 14 optical interfaces, including a reference MZI and loopback. Those interface markers and metal fanout are still reservations. The old 4.4 millimeter die estimate is superseded because the routed core is larger. GDS export and reopen pass; no course-rule DRC has run. Physical routing phase and loss are not yet in the circuit fixtures.

Evidence/source: results/mesh_validation/mesh_validation.json; placement_concept.json

## 7. Remaining physical checks and review questions

45 s, Sharanya. The next measurements are waveguide MODE extraction and the selected coupler scattering response in FDTD. We have found a 200 versus 220 nanometer core-height difference between the tutorial and installed generic stack, so the initial scripts explicitly label their geometry assumptions. Heater efficiency, real thermal adjacency and route loss remain to be sourced or modeled. We request confirmation of the permitted custom cell and coherent external boundary, the intended stack and heater parameters, and the current DRC deck. We keep the complete four-mode architecture; a two-mode fallback is reserved for a genuine implementation blocker. Before Tuesday, the team must reproduce and review the evidence and rehearse the talk.

Evidence/source: docs/simulation/fastx-runbook.md; docs/pdr/feedback.md

## 8. MZI phase sweeps

Backup. Balanced couplers use C=[[1,i],[i,1]]/sqrt(2). For x=[1,0], powers are sin²(theta/2) and cos²(theta/2), independent of phi. Phi changes the common complex phase for that input, so single-input powers cannot test it. For x=[1,1]/sqrt(2), theta=pi/2, output powers are (1+cos(phi))/2 and (1-cos(phi))/2. These curves match the convention tested against the drawn-cell SAX response.

Evidence/source: models/mesh.py; results/pdk_validation/phase_sweeps.csv

## 9. Error definitions and optical throughput

Backup. Raw error is relative complex-field Frobenius error with a fixed phase and gain reference. It can exceed 100 percent when vectors point in different complex directions; it is not power loss or classification error. The optional common-phase alignment is diagnostic only. Uniform attenuation changes raw error even when the unitary transformation shape is exact, so physical loss requires its own throughput metric and explicitly stated accuracy condition.

Evidence/source: docs/design/calibration-and-inference-protocol.md; analytical attenuation calculation

## 10. Thermal sensitivity of one fixed virtual device

Backup. Phase and splitter draws from seed 42 stay fixed while the provisional nearest-index coupling coefficient changes. The 0.02 case is the same actual run as combined42 and is counted once. Stronger c cases show classification recovery but are not substituted for the combined study, where accuracy worsens. Raw field error above 100 percent reflects complex-vector distance. No temperature or physical heater-distance claim follows from this coupling matrix.

Evidence/source: results/pdr_study/summary.json, thermal_sensitivity

## 11. Frozen inference protocol and complete outcomes

Backup. The dataset has 150 examples, four real features and three classes. A stratified 90/30/30 split uses seed 8803. Standardization and a common amplitude scale use training data only. The classifier is logistic regression on the real and imaginary outputs of the fixed Fourier transform. Validation selects C=100 from a declared candidate list. The scaler, optical target and readout weights remain frozen. No test labels enter calibration. Test input norm reaches 1.0031, so an ideal unsaturated encoder is assumed. Each list preserves seeds 40 through 44; deterministic nominal/thermal rows appear once. The fixed invertible transform does not establish a learned optical network or computational acceleration.

Evidence/source: results/pdr_study/inference_protocol.json; scikit-learn Iris dataset

## 12. FastX simulation queue

Backup. User has access to MODE and FDTD. Run the waveguide setup in a new empty MODE project and inspect the cross-section before solving. Start with an explicitly simplified 500 × 220 nm vertical-wall Si core in uniform silica, then compare against the tutorial 200 nm thickness and account for the generic stack 10-degree sidewall/finite BOX as needed. Identify the TE-like mode using fields and polarization, not an assumed mode index. Refine mesh and domain. Coupled supermode splitting estimates only the uniform 20 µm section. Full-coupler FDTD imports actual 100 µm planar geometry with S-bends; one excitation gives one S column, not a full 4×4 S matrix. Check memory before launch. Route phase and thermal models must be updated separately.

Evidence/source: docs/simulation/fastx-runbook.md; simulation/lumerical/

## 13. Optical and electrical interface accounting

Backup. Six MZIs use two heater controls each and four output phases add four, totaling 16 core heaters. Each heater has two electrical terminal groups. The course geometry exposes each terminal in four directional access ports: 128 access directions represent 32 core terminals, not 128 heaters. Add a standalone two-control reference MZI for four more terminals. Thus 36 pads assume independent two-terminal wiring. Four inputs/four outputs plus four reference-MZI ports and two loopback ports total 14 optical interfaces. Optical core connectivity is checked; metal continuity, packaging, coupling structures and DRC are not.

Evidence/source: results/mesh_validation/control_map.json; placement_concept.json

## 14. References and assistance disclosure

Backup. Literature motivates the architecture and error question, not a claim that this implementation reproduces published performance. This review draft includes AI-assisted reference code, numerical analysis, figures and slide drafting. The team must develop and review its submitted material and record contributions/disclosure under course policy. Licensed physical results are currently pending.
https://arxiv.org/abs/1610.02365
https://arxiv.org/abs/1603.08788
https://arxiv.org/abs/2109.05367
https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_iris.html

Evidence/source: Primary papers, course handouts and saved experiment records

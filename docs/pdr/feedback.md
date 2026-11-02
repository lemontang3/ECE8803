# Instructor feedback and acceptance criteria

Updated **November 1, 2026**. All four comments have an explicit response; physical extraction and team presentation review remain open.

| Instructor request | Implemented response | Evidence and remaining limitation |
|---|---|---|
| Specify calibration algorithm and measurement budget | One pass of 24-point terminal-response scans over 16 controls, followed by bounded Powell refinement (≤200 evaluations), retaining the best measured setting | [Study and logs](../../results/pdr_study/README.md); 19/20 unique cases exhaust refinement budget, so convergence is not claimed |
| Include thermal crosstalk and split/phase spreads | Paired seeds 40–44; Gaussian phase σ=0.10 rad and split σ=0.03 absolute power fraction; nearest-index thermal c=0.02 and fixed-device c sensitivity | Five stochastic devices each for phase/split/combined; one deterministic nominal and thermal-only device each. These are assumed sensitivities, not physical thermal adjacency or foundry spreads |
| Small inference demo before/after calibration | Frozen Iris 90/30/30 split, training-only preprocessing, fixed Fourier transform and validation-selected digital readout; calibration sees no labels | Ideal 29/30; phase-only one device improves by 2; combined all five worsen by 1; thermal-only 29→26. Report adverse results rather than promise recovery |
| Replace TPU motivation with photonic references | Motivation centers on coherent photonic linear transformations and calibration, with Shen, Clements and Hamerly references | Preserve source citations in the [presentation workspace](../../presentation/README.md); no measured speed/energy advantage is claimed |

Budget per unique case: baseline 4 + scans 1,536 + refinement up to 800 = **2,340 calibration acquisitions**; before/after held-out verification adds 128 = **2,468 excluding inference**. Two 30-example inference evaluations add 60 = **2,528 maximum**. The audited 20-case study logs **50,444** acquisitions. Four simultaneous coherent outputs per probe are assumed; repeated/serial/reference measurements would add cost.

The scans optimize observable end-to-end complex response, not isolated internal phase identification. Powell is full-mesh local refinement, not a guaranteed global optimum. Optical-error reduction does not guarantee inference recovery; this is a substantive result to explain in the PDR.

See the [experimental contract](../design/calibration-and-inference-protocol.md) for metrics, frozen inference and acquisition accounting; the [evidence register](evidence.md) for achieved claims; and the [FastX runbook](../simulation/fastx-runbook.md) for the next physical-model checkpoint. No licensed simulation result has been claimed.

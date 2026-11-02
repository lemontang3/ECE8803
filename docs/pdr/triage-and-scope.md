# PDR triage and scope decision

**Decision date: October 29, 2026; execution status updated November 1. PDR: Tuesday, November 3, per Tanmay.**

**GO with a narrower PDR execution scope.** The four-mode unitary-computing architecture is defensible as a course design, provided the physical cell, observable interfaces, and model assumptions are explicit. The semester plan remains useful, but it is not the list of everything that must be finished before Tuesday.

This document sets PDR priorities. The [master plan](../project-execution-plan.md) retains the CDR/final scope; the [requirements matrix](../requirements-and-sources.md) and [evidence register](evidence.md) distinguish requirements from achieved results.

## 1. GO, revise, and defer

| Decision | PDR treatment | Why |
|---|---|---|
| **GO** | Six two-control MZIs plus four boundary phases; coherent four-mode unitary core | Matches the committed proposal and mathematical model. |
| **GO** | External shared source, encoder, coherent receivers, and controller as declared behavioral blocks | Makes complex-field computation and calibration observable without expanding into receiver/electronic circuit design. |
| **GO; geometric/behavioral gate passed** | Registered true two-input/two-output MZI; full bare mesh now routed and checked | Physical coupler extraction remains separate from matched analytical/SAX agreement. |
| **REVISE** | Distinguish analytical/SAX agreement from device characterization | Two models sharing assumed splitter/phase parameters can agree without proving that the drawn geometry has those parameters. |
| **REVISE** | Keep numerical model agreement separate from a provisional <5% calibrated lossless phase-only benchmark | Raw field error against an unattenuated unitary target penalizes even uniform attenuation. |
| **REVISE** | Start with phase-only imperfection, then separate thermal sensitivity | These cases reveal what calibration is correcting; a combined arbitrary-error case cannot isolate the mechanism. |
| **REVISE** | Treat 36 pads and 14 optical interfaces as conditional planning counts | They assume independently wired heaters and full reference-structure access, not a mandated die design. |
| **DEFER** | Broader target/physical loss/noise studies and final DRC signoff | The initial 20-case behavioral study is now available; do not expand it at the expense of physical checkpoints and rehearsal. |
| **OPTIONAL extension completed** | Frozen inference comparison | Retain its negative outcomes: all five combined devices lose one correct example; thermal-only falls 29→26. It supplements the required schematic, initial evidence and floorplan. |

The course permits custom registered cells. Proceed with a documented candidate implementation and bring its suitability to the review; do not wait for a new permission merely to construct it. Instructor questions should resolve model adequacy and implementation choices. A missing rule deck prevents a DRC-clean claim, not preliminary layout work.

## 2. Full system boundary

```mermaid
flowchart LR
    S[Shared coherent source] --> E[External four-channel complex encoder]
    S --> L[External reference / LO path]
    E -->|Four complex input fields| P
    subgraph CHIP[Designed photonic die]
        P[4x4 PIC: six MZIs and four boundary phases]
    end
    P -->|Four output fields| R[Four external coherent receiver channels]
    L --> R
    R -->|Four complex I/Q outputs per probe| C[External measurement and calibration controller]
    C -->|16 phase-control commands| P
    C -->|Known probe settings| E
```

Reference MZI, loopback, optical coupling, and heater pads belong in the expanded schematic and floorplan. This high-level diagram does not substitute for those interfaces.

For the first behavioral results, assume coherent encoding, a consistent reference between probes, four parallel complex receiver outputs, and continuous abstract phase commands. Label these assumptions explicitly. The model does not demonstrate a built encoder, stable physical reference, heater drive mapping, receiver bandwidth, or acquisition time.

## 3. Reasonable assumptions and unsupported claims

| Reasonable starting assumption | Limit on the resulting claim |
|---|---|
| Silicon TE at a declared design wavelength of 1550 nm | Confirm installed cross-section and component validity; this is a design choice, not measured device performance. |
| Lossless balanced couplers and ideal phase controls for the reference | Valid for mathematical/convention checks, not a realistic insertion-loss prediction. |
| Thermal controls used for static programming | Do not infer data-processing rate from heater response or assert tuning power without a physical model. |
| Explicit phase-offset and thermal sensitivity values | They are assumed stress cases, not foundry variation statistics or measured crosstalk. |
| Four parallel complex outputs per applied probe | Acquisition budget is conditional on this receiver; serial readout, repetitions, and phase stepping add overhead. |
| Geometry from the teaching PDK | Establishes a layout candidate; it does not by itself establish foundry qualification, loss, 50:50 splitting, or thermal efficiency. |
| Analytical and SAX response agree under identical parameters | Supports connectivity/model consistency; physical accuracy still needs component provenance. |

Unsupported at present: hardware-validated calibration, physical held-out measurements, general inference recovery, <5% performance under arbitrary loss/variation, process yield, energy/speed advantage, final die dimensions, and DRC-clean status. The current study demonstrates mixed inference outcomes, not universal improvement. Historical pilots remain unchanged and are separate from the November 1 study.

## 4. Freeze the accuracy question before optimizing

Let U be the intended unitary matrix, T the modeled device response, and X the declared set of input vectors.

- **Raw coherent error:** `||TX − UX||F / ||UX||F`, with fixed amplitude and phase reference. This is the primary current output-error metric. Do not fit away phase or gain in this number.
- **Common-phase diagnostic:** fit one shared phase and recompute matrix error, without amplitude normalization. This exposes how much discrepancy is a common phase offset; it is not a demonstrated receiver correction.
- **Transformation-shape diagnostic, if loss is introduced:** a separately labeled comparison may remove one common complex scale. Define the normalization and fitting rule before using it, and report the removed scale. Such a diagnostic cannot substitute for raw error or optical throughput.
- **Absolute throughput/loss:** report `eta = ||T||F² / 4` for unit basis inputs, insertion loss `−10 log10(eta)`, and relevant per-path variation. A lossless model has eta = 1 by construction.

For this PDR, separate two criteria. **Ideal programming/model consistency** uses a numerical tolerance (1e-10 for the matched double-precision MZI tests), not a loose 5% performance test. **Calibration** retains a provisional <5% raw output-error objective for the declared lossless phase-only benchmark: fixed Fourier target, phase-offset sigma 0.10 rad, balanced couplers, no thermal coupling/loss/noise, continuous 0…2π controls, and stable coherent readout. This is an assumed sensitivity case, not a foundry nominal condition. The first completed run reached 5.934%; the November 1 five-device phase-only median is 5.15%. Neither establishes attainment of the provisional <5% benchmark across the declared phase-only sample. Broader variation targets need separately frozen conditions; do not claim an ideal zero-error matrix has demonstrated calibration success.

For example, uniform 1 dB attenuation gives field scaling `10^(−1/20)` and approximately **10.9% raw field error** against the unattenuated target even when transformation shape is perfect. Therefore a universal <5% raw error threshold would be inconsistent with that loss scenario. Retain the loss and raw error; do not choose a normalization after seeing results to manufacture a pass.

Stress-case calibration is judged by its before/after errors, acquisition budget and residual limitations. The November 1 paired n=5 phase/split/combined study reports median raw errors of 16.80→5.15%, 5.13→2.40% and 45.12→11.75%. These small behavioral samples support the stated reductions for this target and assumed distributions, not process yield or broader physical robustness. Thermal-only is one deterministic device (45.08→13.74%), not an n=5 ensemble.

## 5. Ordered execution gates A–F

| Gate | Work to execute | Acceptance evidence | If blocked |
|---|---|---|---|
| **A. Freeze the PDR contract** | Confirm the cell convention, 16-control mapping, coherent external boundary, raw metric and phase-only benchmark | One-page full-system diagram; expanded MZI/control sketch; assumption table; fixed benchmark | Record unresolved physical values as assumptions; do not invent them or stop independent work. |
| **B. Establish the relevant environment** | Create a separate course-layout environment, record versions, run the supplied self-test | Relevant waveguide/coupler/heater/cell dependencies build; self-test log distinguishes relevant blockers from unrelated failures | An unrelated ring/photodetector example failure should not indefinitely block a validated MZI path. Preserve the failure and its scope. |
| **C. Validate one true MZI** | Register/build the four-port cell; extract its actual netlist; provide active models; sweep θ and φ | Two inputs, two outputs, two controls; layout/netlist; complex analytical-versus-SAX agreement with matched units/reference planes; power/phase checks | Inspect port order, propagation-phase accounting and model names before expanding to six cells. |
| **D. Assemble the required evidence** | Draw the complete hierarchy; verify the Fourier benchmark; place cells, pads, optical access and references | Full optical/electrical schematic; phase-sensitive circuit result; dimensioned preliminary floorplan and routing/DRC plan | Keep the full architecture visible. Label any remaining circuit-model discrepancy instead of claiming verified hardware. |
| **E. Add a defensible calibration result** | Run a fixed phase-only case first, then a separate thermal sensitivity; implement terminal scans/refinement as feasible | Raw before/after errors and diagnostic; one acquisition log; optimizer termination; stated assumptions and fresh-versus-cached verification status | Preserve a validated smaller result. A precise planned algorithm plus honest partial evidence is preferable to an unverified broad study. |
| **F. Freeze and rehearse the presentation** | Populate seven main slides and backups from the evidence; all three speakers rehearse | All PDR content present, figures labeled, claims traceable, talk below eight minutes, upload/export checked | Remove optional inference/extra sweeps before cutting schematic, component/circuit evidence, or floorplan coverage. |

**November 1 gate status:** A–C have geometric/behavioral evidence. D has the full system/hierarchy, a 4.1159 × 0.311 mm routed bare core (24 links, 36 connections; 44 matched phase-neutral SAX checks) and the revised **5.4 × 1.8 mm full-die placement reservation**. The older 4.4 × 1.6 mm sketch is superseded, not deleted. D does not establish full pad/fiber routing, physical propagation/coupling or DRC. E has 20 unique cases and 50,444 audited simulated acquisitions; 19 refinement runs exhaust their budget. Each case permits 2,468 calibration/verification + 60 inference = 2,528 acquisitions. F remains open pending export review, team-owned submission development and rehearsal.

**Next execution:** follow the [FastX runbook](../simulation/fastx-runbook.md): empty MODE project → setup inspection → selected mode/convergence → supermode estimate → resource-conditional full-coupler FDTD. The scripts are prepared, not licensed-run results. No extra learning prerequisite blocks the first checkpoint; review concepts alongside useful work.

Gates B and the diagram/floorplan preparation in A/D can proceed in parallel. Calibration development may use labeled behavioral models while C progresses, but must not be presented as physical validation. Begin slide structure early; do not wait for all results before assembling the review.

## 6. Minimum evidence and stop rules

The **minimum defensible PDR package** is a complete system/hierarchical schematic, one validated representative MZI response, one checked four-mode benchmark, an honestly labeled calibration/error example or its precise execution plan with existing partial evidence, and a dimensioned preliminary floorplan with explicit verification risks. The inference comparison is now available; all instructor comments remain visible in the [feedback map](feedback.md). Physical extraction and full-layout verification are still open.

First stress sequence:

1. **Phase-only:** fixed phase offsets, balanced couplers, no thermal coupling, no loss/noise. Isolate calibration of static phase errors.
2. **Thermal sensitivity:** separately introduce a declared coupling matrix. If physical heater adjacency is unavailable, label it provisional and avoid a geometry-based claim.
3. **Combined case:** compare the same phase/split draws with added thermal coupling; retain all seeds. The old pilot remains historical; use the complete November 1 study for current conclusions.

The initial five-seed stochastic study and frozen inference are complete. Do not add more targets/seeds or demand final electromagnetic/DRC closure before assembling the main deck. Prioritize selected physical checkpoints and a defensible explanation of the existing results. By Monday November 2, freeze the main presentation and prioritize team understanding, accurate labeling, and rehearsal.

The team should be able to explain the model and evidence it presents and develop submitted work under the course's authorship/disclosure rules. A short result that the team can reproduce and defend is a stronger PDR than a larger collection of unexplained generated outputs.

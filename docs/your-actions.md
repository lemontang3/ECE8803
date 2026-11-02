# Your actions: what to do, why, and what to bring back

Updated **November 1, 2026**. The immediate task is the November 3 PDR. The modeling, routed-core checks and behavioral study are available; the next useful contribution is physical simulation and team review. **You can start now—there is no extra learning prerequisite before the first checkpoint.**

## 1. Start one MODE setup in FastX

**Do:** open a **new empty MODE project** and follow only the [first build-and-inspect checkpoint](simulation/fastx-runbook.md#first-checkpoint-build-and-inspect-one-waveguide). Run the prepared setup once. Inspect the silicon rectangle, materials and solver orientation before calculating modes. If an error occurs, retain its exact text instead of rerunning the whole block and creating duplicates.

**Bring back:** one cross-section/object-list screenshot and any exact error. The expected starting core is 500 × 220 nm in a deliberately simplified vertical-wall silica model. The course tutorial's 200 nm example is a separate case.

**Why:** the layout and behavioral models do not establish the physical waveguide/coupler response. Correct geometry is the first dependency for useful extraction. The LSFs are prepared but have **not** been validated in licensed Lumerical; the actual application decides whether their properties are accepted.

## 2. Solve, then check numerical sensitivity

**Do after setup inspection:** follow the [MODE solve and export instructions](simulation/fastx-runbook.md#mode-first-solve-and-export). Identify the TE-like mode by its profile, save complex neff and the fields, and compare the specified mesh/domain refinements. Preserve the native project and numerical exports outside routine Git history.

**Bring back:** selected mode profile, wavelength/material/geometry settings, neff and the change under refinement. A smooth picture is not convergence; group index is optional and must be computed explicitly.

**Why:** this supplies the first geometry-dependent parameter and its uncertainty. Route phase depends on neff; the current SAX route fixtures deliberately omit it.

## 3. Check coupling, with a bounded FDTD decision

**Do next:** build the separate coupled-guide MODE setup, identify even/odd TE-like supermodes and refine them. Use their index difference for the declared **20 µm uniform-section estimate**. Then inspect the prepared full-coupler FDTD geometry and resource estimate. Run one scattering column only if the resource/time cost leaves room for review and rehearsal.

**Bring back:** both supermode profiles/indices and settings; for FDTD, geometry/resource screenshots first, then raw complex coefficients, power accounting and convergence evidence if a run completes.

**Why:** the uniform section omits S-bends and reflections, so it cannot certify the full coupler. A single FDTD excitation also does not establish an entire four-port S-matrix. Showing a prepared, unrun setup is more accurate than calling it a result. Whole-chip FDTD is unnecessary.

## 4. Review the actual evidence as a team, in parallel

**Do:** use the [evidence register](pdr/evidence.md) and [study](../results/pdr_study/README.md). Trace one MZI, the six-cell hierarchy and the shared-source coherent receiver. Reproduce or inspect the relevant logs/figures with a teammate; use the [first-session explanation](pdr/mzi-first-session.md) when a concept needs clarification, not as a gate before simulation.

Each presenter should explain:

- Why six MZIs plus four output phases give 16 controls, and why powers alone cannot verify complex outputs.
- What the 44 layout-derived SAX checks prove, and why phase-neutral routes do not establish physical routed performance.
- Why the phase-only median 5.15% misses the provisional <5% objective, and why 19 budget stops are not convergence.
- Why all five combined inference cases worsen by one example despite lower optical error; retain the thermal-only 29→26 result too.
- Why the 5.4 × 1.8 mm figure is a placement reservation, with full pad/fiber routing and DRC pending.

**Why:** these are the defensible conclusions and likely questions. Record actual team contributions and required assistance disclosure. Reviewing or rerunning generated code alone does not make it team-authored submitted work; develop your submission in accordance with the course policy.

## 5. Confirm course details without blocking independent work

**Do in parallel:** check current Canvas announcements for the PDR upload time/format, latest handouts, DRC deck, CDR/final dates and portal. The supplied ZIP already contains the PDK/examples. Do not wait for missing rules before carrying out the prepared MODE checkpoint.

**Bring to instructor/TA:** the concrete system/cell/floorplan diagram and these focused questions: acceptability of the registered four-port MZI/coupler and external coherent receiver; available physical heater/coupler parameters; current DRC deck and expected physical verification. Tanmay has confirmed MODE/FDTD are available through FastX; no need to re-establish that access as a separate prerequisite.

**Why:** these answers refine the CDR/final implementation and prevent submission surprises. You send any messages or ask in class unless explicitly authorizing us to send them.

## 6. Freeze and rehearse Monday; present Tuesday

**Do:** review the [PowerPoint draft](../presentation/output/ECE8803_PDR_Review_Draft.pptx) and [PDF draft](../presentation/output/ECE8803_PDR_Review_Draft.pdf). Package: 7 main + 7 backup slides, 7:30 content + 0:30 buffer. Inspect both PowerPoint and PDF, then run two full timed rehearsals with Aparnaa, Sharanya and Tanmay all speaking. Confirm the actual upload deadline, save a local backup and check the submitted file/receipt.

**Done when:** every main-slide claim has evidence, partial physical/layout work is labeled, all speakers can answer questions, the talk is under eight minutes, and team authorship/disclosure obligations are satisfied. A generated draft is not automatically submission-ready.

After PDR, convert feedback into tasks for physical-model integration, loss/noise studies, complete optical/electrical fanout and DRC, then CDR/final reporting. See the [master plan](project-execution-plan.md). Ownership can be flexible; give each active task one owner and one teammate reviewer in [GitHub](https://github.com/lemontang3/ECE8803/issues).

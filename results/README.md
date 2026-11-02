# Results

Current evidence as of **November 1, 2026**. These are simulated/geometric results, not licensed physical-solver measurements or manufacturing signoff.

| Evidence | Scope |
|---|---|
| [Routed bare core](mesh_validation/README.md) | 4.1159 × 0.311 mm; 24 links, 36 netlist connections; 44 matched phase-neutral/lossless SAX checks |
| [Revised full-die placement](mesh_validation/PLACEMENT_CONCEPT.md) | Current 5.4 × 1.8 mm = 9.72 mm² reservation; 36 pads / 14 optical interfaces; full fanout and DRC pending |
| [Declared calibration and inference study](pdr_study/README.md) | 20 unique cases; stochastic n=5 for phase/split/combined; deterministic nominal/thermal n=1; 50,444 logged acquisitions; adverse inference results retained |
| [Study audit](pdr_study/audit.json) | Saved-log counts, optical-error replay, frozen inference predictions and paired-draw checks passed |
| [MZI geometry/circuit consistency](pdk_validation/README.md) | Course self-test, four-port cell, 50 matched behavioral checks; no component characterization |
| [System/hierarchical diagrams](pdr_schematic/README.md) | Current system boundary and six-cell hierarchy; its 4.4 × 1.6 mm placement is **historical and superseded** |
| [Earlier phase-only case](pdr_phase_only/README.md) | Historical one-device two-stage result, 21.74→5.93%, 2,468 acquisitions excluding inference |
| [Earlier reference experiment](initial_reference/README.md) | Historical ideal programming and refinement-only combined-error pilot |
| [Physical-simulation specifications](simulation_specs/coupler_geometry.json) | Exported candidate geometry/assumptions, **not** MODE/FDTD output; see [FastX runbook](../docs/simulation/fastx-runbook.md) |

Only documented useful outputs belong here. Preserve historical results with their original assumptions; do not overwrite them to imply newer evidence. Use `scratch/` for untracked transient files. Course notebook outputs under `vendor/` are supplied examples, not project results. Follow the course's own-work and assistance-disclosure requirements when using generated reference material.

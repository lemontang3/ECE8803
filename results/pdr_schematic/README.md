# PDR schematic and preliminary floorplan

Generated October 29, 2026 by `experiments/pdr_schematic.py`. These are assistant-prepared teaching/reference figures for team review and development of the team's presentation, not a completed or signed-off chip design.

## Figures

- `full_system.png` / `.svg`: explicit on-chip boundary, shared source/reference, four encoded optical inputs, four coherent outputs, and 16 controller commands. External electronics/readout remain behavioral.
- `hierarchical_schematic.png` / `.svg`: rectangular pair sequence (01,23), (12), (01,23), (12), six two-control MZIs and four output phases. Expanded cell matches `C2 D(theta) C1 D(phi)`.
- `preliminary_floorplan.png` / `.svg`: dimensioned placement/connection concept using measured bare-cell bounding boxes and declared reserves. It is not routed geometry or final GDS.

## Geometry provenance and die estimate

The actual `pai_compute_mzi()` build in `layout/mzi_cell.py` measured **615.9 × 35.75 µm**, with a 600 µm input/output optical span and 30 µm mode pitch. The phase-cell envelope measured 231.8 × 11 µm; `pai.pad()` measured 80 × 80 µm. Builds used Python 3.12.13, gdsfactory 9.51.0, gplugins 2.1.5 and SAX 0.18.2. Source SHA-256 and exact coordinates are preserved in `placement_assumptions.json`; the script refuses to run if the measured source has changed.

The estimated **4400 × 1600 µm = 7.04 mm²** die follows these explicit planning calculations:

- Width: round up to 50 µm of `500 +4×615.9 +3×150 +150 +231.8 +500 +100` =4395.4 µm before rounding. Terms are west reserve, four cell columns, inter-column gaps, output-phase gap, output phase width, east fanout reserve and edge margin.
- Height: round up to 50 µm of `1290 +120 +80 +100` =1590 µm before rounding. Terms are highest optical landing, reserved gap to pad region, pad height and top margin.
- Optical landing pitch 127 µm and pad pitch 150 µm are proposed layout choices, not verified process rules or packaging commitments.
- Two rows of 18 pads allow 36 independent terminals for 16 core heaters and 2 reference-MZI heaters. No shared-return design is assumed.
- The JSON includes a proposed control-to-pad map: N01–N16/S01–S16 for the core, N17–N18/S17–S18 for the reference MZI. These are logical assignments, not verified electrical routes.
- Four core inputs/outputs, four reference-MZI interfaces and two loopback interfaces total 14 optical landings. Actual fiber-coupler envelopes and their access requirements remain to be integrated.

Dashed lines indicate desired connectivity only; they are not bend-constrained routes. The concept does not establish routing feasibility, crossing loss, electrical continuity, thermal spacing, manufacturability or DRC cleanliness. Internal geometry is represented by measured envelopes, not by a redraw of polygons. Pads and optical interface markers are placement allocations. Recompute dimensions after actual coupling structures and routes are integrated.

## Reproduce

From repository root, run `.venv/bin/python experiments/pdr_schematic.py` using the existing reference environment's Matplotlib. The script preserves all geometry/placement assumptions in JSON and exports both PNG and editable SVG figures. A changed MZI source requires a new geometry measurement and corresponding snapshot update.

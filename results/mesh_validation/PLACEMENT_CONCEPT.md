# Revised full-die placement concept

This replaces the earlier 4 mm-wide sketch as the current **placement concept**, while preserving that older artifact as history. The actual routed core is already 4115.9 µm wide.

Proposed die: **5.4 × 1.8 mm (9.72 mm²)**. This is reserved space, not a completed chip, verified routing solution, or DRC result.

Width derives from 4115.9 µm actual core + 500 µm west fanout + 500 µm east fanout + two 100 µm edge bands = 5315.9 µm, rounded up to 5400 µm.

Height derives from 100 µm south edge + 200 µm south pad band + 100 µm wiring corridor + 200 µm reference/loopback band + 200 µm core/reference separation + 311.0 µm actual core + 300 µm north wiring corridor + 200 µm north pad band + 100 µm north edge = 1711.0 µm, rounded up to 1800 µm. Spare height extends the north wiring corridor. These clearance values are planning allowances, not extracted thermal/electrical design rules.

The two 18-pad rows each occupy 2630 µm with 80 µm pads at 150 µm pitch. The 36 terminal reservations cover 16 two-terminal core controls plus two two-terminal reference-MZI controls. The exact proposed logical pad map is in `placement_concept.json`; no electrical routes or shared grounds have been built.

Four core inputs and four outputs, four reference-MZI ports, and two loopback ports give 14 optical interface reservations, seven per side at 127 µm pitch. Coupling structures and fanout routes are not built. The loopback is a space reservation only. The core and reference MZI in the figure use actual cell polygons, with outlines emphasized for visibility; dotted guides are not optical routes.

![Placement concept](full_die_placement_concept.png)

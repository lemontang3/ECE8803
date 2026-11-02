# Project layout

Status **November 1, 2026**: actual bare-core optical geometry and matched behavioral circuit checks are available; complete chip routing and physical signoff remain open. The supplied PDK is unchanged.

- `mzi_cell.py` registers the project directional coupler and a true two-input/two-output MZI with course thermal-phase geometry. Its convention is `C2 D(theta) C1 D(phi)`. The measured bare cell is 615.9 × 35.75 µm. [MZI evidence](../results/pdk_validation/README.md) includes extracted connectivity and 50 matched analytical/SAX checks.
- `mesh_cell.py` assembles six MZIs and four output phases into the **4.1159 × 0.311 mm routed bare core**. It has 24 drawn interconnects/bypasses, 36 optical netlist connections, four inputs/four outputs and 16 logical phase controls. [Core evidence](../results/mesh_validation/README.md) records 44 phase-neutral/lossless SAX checks, GDS reopen checks and the control/port maps.
- The [full-die placement concept](../results/mesh_validation/PLACEMENT_CONCEPT.md) reserves **5.4 × 1.8 mm = 9.72 mm²**, 36 pads and 14 optical interfaces, including reference-MZI and loopback access. It supersedes the historical 4.4 × 1.6 mm sketch. Pad/interface symbols and dotted guides are reservations, not completed routes.

The 128 core electrical access directions represent **32 terminal groups** for 16 heaters, not 128 electrodes. The reference MZI adds four terminals; independent wiring therefore gives 36 pad reservations. Physical electrical continuity has not been verified.

All current SAX route models are phase-neutral/lossless fixtures; actual drawn routes have unequal lengths. Coupling ratios, heater phase efficiency and thermal coupling remain uncharacterized. Next integrate [selected physical extractions](../docs/simulation/fastx-runbook.md), real route phase/loss, full fiber/electrical fanout, reference/loopback routes and the current course DRC deck. Geometry/connectivity checks alone do not establish optical accuracy or DRC cleanliness.

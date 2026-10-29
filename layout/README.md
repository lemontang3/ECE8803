# Project layout

`mzi_cell.py` registers a true two-input/two-output MZI using course thermal-phase geometry and a project directional-coupler wrapper. It preserves the mathematical convention C2 D(theta) C1 D(phi). The source PDK is unchanged.

The first bare-cell build, layout-derived netlist, ideal SAX comparison, GDS reopen check and figures are in [the validation evidence](../results/pdk_validation/README.md). This is integration validation, not physical component characterization, heater-power calibration, electrical routing verification or DRC signoff. Full mesh/routing remain subsequent work.

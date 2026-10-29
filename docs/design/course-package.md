# Course package inspection

Received `Project_export.zip` on October 29, 2026. See `vendor/pai_pdk/IMPORT_MANIFEST.json` for archive and imported-file SHA-256 hashes. Imported sources and examples are byte-for-byte unchanged. Bytecode, generated sample GDS, and exercise/solution material were excluded from the shared project reference tree.

The package includes `pai_pdk.py`, setup requirements, and 16 notebooks. Its README describes Python 3.14; requirements report testing with gdsfactory 9.51.0 and gplugins 2.1.5, but use lower bounds rather than exact pins. We have now reproduced the 23-cell build self-test with Python 3.12.13, gdsfactory 9.51.0 and gplugins 2.1.5; see `requirements-pdk-lock.txt` and [validation evidence](../../results/pdk_validation/README.md). This is a verified Python 3.12 combination, not a claim to have tested Python 3.14.

## Read these first

1. `01_quickstart.ipynb`: initialization and basic layout.
2. `07_phase_shifters.ipynb`: optical/electrical phase-shifter interfaces.
3. `09_wire_mzm_to_pads.ipynb`: pad/routing pattern; not the computing MZI itself.
4. `11_custom_cell_register.ipynb`: extending the PDK without changing its source.
5. `13_sax_single_model.ipynb` and `14_sax_build_circuit.ipynb`: circuit-model workflow.
6. `16_sax_active_device_gotcha.ipynb`: deliberately incomplete model dictionary; expected failure, not a working active model.
7. `10_chip_floorplan.ipynb`: floorplan pattern, not a mandatory die size.

## Source findings

- `thermal_phase_shifter(length=200)` returns `gc.straight_heater_metal`.
- `mzm` defaults to 3000 µm arm length and calls the Generic `mzi` with PN top arm and heater bottom arm. Its documented optical ports are `in_o1` and `ou_o1`. Build a separate true 2×2 cell for the mesh.
- `register_cell()` registers in both the curated cell dictionary and the active PDK.
- Model names in the teaching error example may differ from wrapper names. Inspect the actual extracted netlist before registering custom SAX models.
- No DRC rule deck was included in this ZIP. Canvas may have newer rules or setup guidance; Canvas has not yet been accessed successfully in this session.

Embedded notebook outputs are supplied course examples. They are not evidence that this team has run, validated, or built the project.

# Behavioral reference model

`mesh.py` defines the field convention, lossless coupler, two-control MZI, six-MZI rectangular mesh, output phases, Fourier target, and analytical sanity checks. This is independent of gdsfactory/SAX and does not establish PDK accuracy.

The sequence of mode pairs is (0,1), (2,3), (1,2), (0,1), (2,3), (1,2). MZIs on disjoint pairs in one layer commute. Each MZI has an internal phase and an input phase. The four final phase controls must also exist in the eventual layout.

Inputs and outputs are complex field amplitudes. Photodiode power alone cannot recover this transfer matrix. The analytical mesh does not yet include optical loss, readout noise, wavelength dependence, or physical heater geometry.

`mzi_sax.py` supplies a separate behavioral fixture for the actual project MZI netlist. It checks connectivity and phase conventions with assumed coupler ratios and phase commands, including a simple attenuation check. It is not a characterized physical compact model. See [the validation results](../results/pdk_validation/README.md).

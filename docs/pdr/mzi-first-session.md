# First working session: understand one MZI

October 31, 2026. Learning checkpoint before expanding the processor or presentation. This is an assistant-prepared walkthrough of the existing reference model, not a new physical result.

## The outcome

Explain and reproduce what the two controls do in our particular MZI convention. Keep inputs, phase reference and couplers fixed while changing one control. The existing [representative-cell checks](../../results/pdk_validation/README.md) already connect this convention to a layout-derived behavioral circuit; this session is for team understanding and reproduction.

## Trace the circuit

For column input fields, our transfer matrix is

`M = C2 · diag(exp(iθ), 1) · C1 · diag(exp(iφ), 1)`.

Read it from right to left: input phase φ on the upper input, first coupler, internal phase θ on the upper arm, second coupler. Both couplers are assumed balanced and lossless here. Their complex matrix is `C = [[1, i], [i, 1]] / sqrt(2)`.

The input phase φ changes the relative phase of the two incoming fields when both are present. The internal phase θ changes interference between the two arms. These controls act together on complex amplitudes: do not describe either as an independent arbitrary neural-network weight.

## Three checks

1. **Internal phase:** set the input field vector to `[1, 0]`, φ to zero, and move θ from 0 to π/2 to π. The upper/lower output powers should be `(0, 1)`, `(0.5, 0.5)`, and `(1, 0)` respectively. In this convention they are `sin²(θ/2)` and `cos²(θ/2)`. Their sum is one because this model is lossless.
2. **Why powers are insufficient:** keep `[1, 0]` and θ = π/2, then change φ. The output powers stay fixed, but the complex output fields acquire a common phase factor. That phase can matter when these fields are mixed with other coherent channels or compared with a fixed receiver reference. Constant powers do not mean that the control is absent or broken.
3. **Make φ observable in power:** use `[1, 1]/sqrt(2)` and θ = π/2. Changing φ from 0 to π/2 to π changes upper/lower powers from `(1, 0)` to `(0.5, 0.5)` to `(0, 1)`. Both inputs have a declared shared reference, and total input power remains one.

These exact results depend on the stated port order and coupler phase convention; do not transfer the bar/cross labels from a different MZI convention without checking it.

## Reproduce with the existing model

From the repository root, use the reference environment already described in `experiments/README.md`:

```sh
.venv/bin/python - <<'PY'
import numpy as np
from models.mesh import mzi

cases = [
    ('upper input', np.array([1, 0], dtype=complex), a, 0)
    for a in [0, np.pi/2, np.pi]
] + [
    ('equal inputs', np.ones(2)/np.sqrt(2), np.pi/2, a)
    for a in [0, np.pi/2, np.pi]
]
for name, x, theta, phi in cases:
    y = mzi(theta, phi) @ x
    print(name, 'theta/pi=', theta/np.pi, 'phi/pi=', phi/np.pi)
    print('fields:', np.round(y, 4), 'powers:', np.round(abs(y)**2, 4))
PY
```

## Record your understanding

Use your own notes to answer: where is each phase control placed; why does a single-input power test miss φ; what changes when the second coherent input is added; which ideal assumptions make total power exactly one? Sketch the cell without looking at the diagram and compare the sketch with `layout/mzi_cell.py`.

This checkpoint is complete when a teammate can explain the three observations and reproduce them. It does not establish physical splitter ratios, heater tuning efficiency, real insertion loss or DRC compliance.

## Next checkpoint

After this single-cell convention is understood, use the six-MZI diagram to trace the four-mode processor. In parallel, characterize the actual selected coupler: the current drawing does not prove a 50:50 split. Confirm the layer stack/materials and available MODE/FDTD session before writing physical-solver setup instructions. Continue with one inspectable setup checkpoint at a time.

"""Generalised behavioral mesh for the CDR study (new file; models/mesh.py is untouched).

Adds, relative to mesh.transfer:
  * a full complex 2x2 per coupler (6 MZIs x 2 couplers), e.g. from a measured/simulated S-matrix
  * optional amplitude transmission on the MZI input arms and internal arms (loss)
  * optional uniform output amplitude (uniform loss)
Phase offsets, controls and the thermal matrix keep the exact meaning used in mesh.transfer.
With ideal couplers and no loss, transfer_v2 must equal mesh.transfer (see test_mesh_v2.py).
Behavioral model only: no PDK/device characterisation is implied.
"""
import numpy as np
from mesh import PAIRS, coupler


def ideal_couplers(ratios=None):
    ratios = np.full((6, 2), 0.5) if ratios is None else np.asarray(ratios)
    return np.array([[coupler(k) for k in row] for row in ratios])


def uniform_couplers(c2x2):
    """Same complex 2x2 for all 12 couplers (e.g. CouplerSParams.coupler_2x2(1.55))."""
    return np.broadcast_to(np.asarray(c2x2, complex), (6, 2, 2, 2)).copy()


def db_to_amp(db):
    return 10 ** (-np.asarray(db, float) / 20)


def transfer_v2(controls, couplers=None, offsets=None, thermal=None,
                input_amp=None, internal_amp=None, output_amp=1.0):
    controls = np.asarray(controls, dtype=float)
    if controls.shape != (16,):
        raise ValueError("Expected 16 phase controls")
    couplers = ideal_couplers() if couplers is None else np.asarray(couplers, complex)
    offsets = np.zeros(16) if offsets is None else np.asarray(offsets)
    thermal = np.zeros((16, 16)) if thermal is None else np.asarray(thermal)
    input_amp = np.ones((6, 2)) if input_amp is None else np.asarray(input_amp, float)
    internal_amp = np.ones((6, 2)) if internal_amp is None else np.asarray(internal_amp, float)
    actual = offsets + controls + thermal @ controls
    result = np.eye(4, dtype=complex)
    for i, pair in enumerate(PAIRS):
        theta, phi = actual[2*i], actual[2*i+1]
        block = (couplers[i, 1] @ np.diag(internal_amp[i] * [np.exp(1j*theta), 1]) @
                 couplers[i, 0] @ np.diag(input_amp[i] * [np.exp(1j*phi), 1]))
        full = np.eye(4, dtype=complex)
        full[np.ix_(pair, pair)] = block
        result = full @ result
    return output_amp * (np.diag(np.exp(1j*actual[12:])) @ result)


def max_singular_value(matrix):
    return float(np.linalg.svd(matrix, compute_uv=False)[0])

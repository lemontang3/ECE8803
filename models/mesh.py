"""Behavioral four-mode reference. No PDK/device characterization is implied.

Field convention: column vectors, exp(+i*phase), and forward propagation
left to right in the circuit. k denotes cross-coupled POWER fraction.
"""
import numpy as np

PAIRS = ((0, 1), (2, 3), (1, 2), (0, 1), (2, 3), (1, 2))


def coupler(k=0.5):
    if not 0 <= k <= 1:
        raise ValueError("Power coupling fraction must lie in [0, 1]")
    return np.array([[np.sqrt(1-k), 1j*np.sqrt(k)],
                     [1j*np.sqrt(k), np.sqrt(1-k)]], dtype=complex)


def mzi(theta, phi, k1=0.5, k2=0.5):
    """Two couplers, one internal phase and one input phase.

    M = C2 diag(exp(i theta),1) C1 diag(exp(i phi),1).
    At balanced coupling, input [1,0] has output powers sin²(theta/2)
    and cos²(theta/2). Boundary phases preserve the full complex response.
    """
    return (coupler(k2) @ np.diag([np.exp(1j*theta), 1]) @
            coupler(k1) @ np.diag([np.exp(1j*phi), 1]))


def transfer(controls, ratios=None, offsets=None, thermal=None):
    """Six rectangular-mesh MZIs plus four output phases (16 controls).

    Thermal matrix is a dimensionless mapping from commanded phase to
    induced phase, with zero diagonal. This model has no loss or noise.
    """
    controls = np.asarray(controls, dtype=float)
    if controls.shape != (16,):
        raise ValueError("Expected 16 phase controls")
    ratios = np.full((6, 2), 0.5) if ratios is None else np.asarray(ratios)
    offsets = np.zeros(16) if offsets is None else np.asarray(offsets)
    thermal = np.zeros((16, 16)) if thermal is None else np.asarray(thermal)
    actual = offsets + controls + thermal @ controls
    result = np.eye(4, dtype=complex)
    for index, pair in enumerate(PAIRS):
        block = np.eye(4, dtype=complex)
        block[np.ix_(pair, pair)] = mzi(*actual[2*index:2*index+2], *ratios[index])
        result = block @ result
    return np.diag(np.exp(1j*actual[12:])) @ result


def fourier4():
    n = np.arange(4)
    return np.exp(-2j*np.pi*np.outer(n, n)/4)/2


def relative_error(actual, target):
    """Complex-field Frobenius error; no gain or phase alignment fitted."""
    return float(np.linalg.norm(actual-target)/np.linalg.norm(target))


def sanity_checks():
    angles = np.linspace(0, 2*np.pi, 65)
    for theta in angles:
        block = mzi(theta, 0)
        np.testing.assert_allclose(abs(block[:, 0])**2,
                                   [np.sin(theta/2)**2, np.cos(theta/2)**2], atol=1e-12)
        np.testing.assert_allclose(block.conj().T @ block, np.eye(2), atol=1e-12)
    rng = np.random.default_rng(9)
    for _ in range(10):
        matrix = transfer(rng.uniform(0, 2*np.pi, 16), rng.uniform(0.35, 0.65, (6, 2)))
        np.testing.assert_allclose(matrix.conj().T @ matrix, np.eye(4), atol=1e-12)
    f = fourier4()
    np.testing.assert_allclose(f.conj().T @ f, np.eye(4), atol=1e-12)
    np.testing.assert_allclose(f @ np.ones(4)/2, [1, 0, 0, 0], atol=1e-12)
    np.testing.assert_allclose(f @ np.array([1, 1j, -1, -1j])/2,
                               [0, 1, 0, 0], atol=1e-12)
    return "Passed: MZI analytic powers, lossless conservation, mesh unitarity, Fourier convention"

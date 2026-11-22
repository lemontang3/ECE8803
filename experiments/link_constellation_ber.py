"""Link-level view of the 4x4 mesh with the FDTD coupler: constellations, EVM, BER and eye diagrams.

Run from the repo root:  .venv-pdk/bin/python experiments/link_constellation_ber.py
Writes figures and a summary to results/link/.

Model
-----
* Mesh structure and conventions from models/mesh.py (6 MZIs + 4 output phases).
* Every coupler is the FDTD 2x2 from results/coupler_fdtd/pai_coupler_sparams_conv.dat
  (refined-mesh run; falls back to v2), or COUPLER_DAT if set
  (lossy, real split and phase), via models/coupler_sparams.py.
* Target: a permutation (output k carries input perm[k]), so each output should
  reproduce one input; residual programming error shows up as crosstalk.
* Cases: ideal 50:50 couplers; FDTD couplers recalibrated at 1550 nm (k = 0.46, so an
  MZI's best cross state leaks (1-2k)^2 = 0.6%: 22 dB extinction); FDTD couplers
  recalibrated at 1564 nm where k = 0.50 (a stand-in for a balanced coupler such as a
  well-sized MMI); and the 1550 nm calibration with the laser drifted to 1545 nm.
  A permutation needs full cross states, so it is the worst case for split error.
* Coherent QPSK: single-tap equalisation per output (a coherent receiver does this),
  AWGN at the receiver. Loss is kept (not normalised), so it costs SNR.
  BER is exact: enumerate all interferer symbols, Gaussian noise per quadrature.
* IM/DD OOK eye: NRZ with finite rise time, all inputs from one laser (coherent
  crosstalk), intensity detection plus receiver noise; Q factor -> BER.
"""
from __future__ import annotations

import itertools
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.special import erfc

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "models"))
from mesh import PAIRS  # noqa: E402
from coupler_sparams import CouplerSParams  # noqa: E402

OUT = ROOT / "results" / "link"
OUT.mkdir(parents=True, exist_ok=True)

DAT = next(p for p in [Path(os.environ["COUPLER_DAT"]) if os.environ.get("COUPLER_DAT") else ROOT / "none",
                       ROOT / "results/coupler_fdtd/pai_coupler_sparams_conv.dat",
                       ROOT / "results/coupler_fdtd/pai_coupler_sparams_v2.dat",
                       ROOT / "results/coupler_fdtd/pai_coupler_sparams_prelim_v1.dat"] if p.exists())
cs = CouplerSParams.from_lumerical_dat(DAT, access_um=2.0)
C_IDEAL = np.array([[1, 1j], [1j, 1]]) / np.sqrt(2)

PERM = [2, 3, 0, 1]                       # output k carries input PERM[k]
T = np.zeros((4, 4), complex)
for k, j in enumerate(PERM):
    T[k, j] = 1.0

ES_N0_DB = 16.0                           # receiver Es/N0 for a lossless, perfect link (QPSK BER ~1e-10)
RNG = np.random.default_rng(7)


def mzi(th, ph, C):
    return C @ np.diag([np.exp(1j * th), 1]) @ C @ np.diag([np.exp(1j * ph), 1])


def mesh(c, C):
    r = np.eye(4, dtype=complex)
    for i, p in enumerate(PAIRS):
        b = np.eye(4, dtype=complex)
        b[np.ix_(p, p)] = mzi(c[2 * i], c[2 * i + 1], C)
        r = b @ r
    return np.diag(np.exp(1j * c[12:])) @ r


def calibrate(C, target, seeds=12):
    """Phases minimising the gain-normalised error to target (loss is not a programming error)."""
    best = None
    for _ in range(seeds):
        def res(c):
            M = mesh(c, C)
            d = (M / (np.linalg.norm(M) / np.linalg.norm(target)) - target).ravel()
            return np.r_[d.real, d.imag]
        r = least_squares(res, RNG.uniform(0, 2 * np.pi, 16))
        if best is None or r.cost < best.cost:
            best = r
    return best.x


ph_ideal = calibrate(C_IDEAL, T)
ph_real = calibrate(cs.coupler_2x2(1.55), T)
_k = np.array([cs.split_ratio(w) for w in cs.wl_um])
# k carries a ~1% Fabry-Perot ripple, so take the 50:50 point from a smooth quadratic fit
_p = np.polyfit(cs.wl_um - 1.55, _k, 2) - np.array([0, 0, 0.5])
_r = np.roots(_p).real
WL_BAL = float(1.55 + _r[np.argmin(abs(_r))])
K_1550 = cs.split_ratio(1.55)
ph_bal = calibrate(cs.coupler_2x2(WL_BAL), T)
CASES = {
    "Ideal 50:50 couplers": mesh(ph_ideal, C_IDEAL),
    f"FDTD coupler, 1550 nm (k = {K_1550:.2f})": mesh(ph_real, cs.coupler_2x2(1.55)),
    f"FDTD coupler, {WL_BAL*1e3:.0f} nm (k = 0.50)": mesh(ph_bal, cs.coupler_2x2(WL_BAL)),
    "1550 nm calibration, laser at 1545 nm": mesh(ph_real, cs.coupler_2x2(1.545)),
}

QPSK = np.array([1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j]) / np.sqrt(2)
sigma = np.sqrt(1 / (2 * 10 ** (ES_N0_DB / 10)))      # noise std per quadrature, Es = 1


def qpsk_metrics(M):
    """Per-output exact BER and EVM after single-tap equalisation."""
    out = []
    for k, j in enumerate(PERM):
        h = M[k, j]
        others = [i for i in range(4) if i != j]
        errs, ber = [], []
        for s in QPSK:
            for combo in itertools.product(QPSK, repeat=3):
                y = (h * s + sum(M[k, o] * x for o, x in zip(others, combo))) / h
                errs.append(y - s)
                q_i = np.sign(s.real) * y.real / (sigma / abs(h))
                q_q = np.sign(s.imag) * y.imag / (sigma / abs(h))
                ber.append(0.25 * (erfc(q_i / np.sqrt(2)) + erfc(q_q / np.sqrt(2))))
        evm_xt = np.sqrt(np.mean(np.abs(errs) ** 2))            # crosstalk only (rms over |s| = 1)
        evm_tot = np.sqrt(evm_xt ** 2 + 2 * (sigma / abs(h)) ** 2)
        out.append(dict(output=k, gain_db=20 * np.log10(abs(h)), evm_xt=evm_xt, evm=evm_tot, ber=float(np.mean(ber))))
    return out


summary = {"coupler_file": DAT.name, "es_n0_db": ES_N0_DB, "perm": PERM, "cases": {}}
for name, M in CASES.items():
    summary["cases"][name] = qpsk_metrics(M)

# ---------------- figures ----------------
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE, TXT, TXT2, GRID, SURF = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "axes.edgecolor": TXT2, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.facecolor": SURF, "figure.facecolor": SURF, "savefig.dpi": 200,
                     "axes.spines.top": False, "axes.spines.right": False})

# constellations at output 0
fig, axs = plt.subplots(1, 4, figsize=(17, 4.6))
N = 1500
for ax, (name, M) in zip(axs, CASES.items()):
    k, j = 0, PERM[0]
    X = QPSK[RNG.integers(0, 4, (4, N))]
    y = (M[k] @ X) / M[k, j]
    y += (RNG.normal(0, sigma, N) + 1j * RNG.normal(0, sigma, N)) / abs(M[k, j])
    ax.scatter(y.real, y.imag, s=3, color=BLUE, alpha=0.5, lw=0)
    ax.scatter(QPSK.real, QPSK.imag, s=40, color=ORANGE, marker="+", lw=2)
    m = summary["cases"][name][0]
    ax.set_title(f"{name}\nEVM {100*m['evm']:.1f}%  ·  BER {m['ber']:.1e}", fontsize=11, color=TXT)
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.6); ax.set_aspect("equal")
    ax.axhline(0, color=GRID, lw=0.8); ax.axvline(0, color=GRID, lw=0.8)
    ax.set_xlabel("I"); ax.set_ylabel("Q")
fig.suptitle(f"QPSK at output 1 (carries input {PERM[0]+1}); Es/N0 = {ES_N0_DB:.0f} dB for a perfect lossless link", color=TXT2, fontsize=11)
fig.tight_layout(); fig.savefig(OUT / "constellations_qpsk.png"); plt.close(fig)

# eye diagrams, IM/DD OOK, 25 Gbaud
SPB, NB = 32, 400
t = np.arange(SPB * NB)


def nrz(bits, tr=0.3):
    s = np.repeat(bits, SPB).astype(float)
    k = int(tr * SPB)
    w = np.hanning(2 * k + 1); w /= w.sum()
    return np.convolve(s, w, mode="same")


def eye(M, k, noise=0.035):
    j = PERM[k]
    bits = RNG.integers(0, 2, (4, NB))
    fields = np.array([np.sqrt(nrz(b)) for b in bits])            # amplitude modulation, same laser phase
    I = np.abs(M[k] @ fields) ** 2
    I = I / abs(M[k, j]) ** 2 + RNG.normal(0, noise, I.size)       # normalise to the desired channel
    centre = I[SPB // 2::SPB]
    b = bits[j]
    q = (centre[b == 1].mean() - centre[b == 0].mean()) / (centre[b == 1].std() + centre[b == 0].std())
    return I, q


_names = list(CASES)
eye_cases = {k: CASES[k] for k in [_names[2], _names[1], _names[3]]}
fig, axs = plt.subplots(1, 3, figsize=(15, 4.4))
summary["eye"] = {}
for ax, (name, M) in zip(axs, eye_cases.items()):
    I, q = eye(M, 0)
    ber = 0.5 * erfc(q / np.sqrt(2))
    summary["eye"][name] = {"Q": float(q), "ber": float(ber)}
    for n in range(2, NB - 2):
        seg = I[n * SPB - SPB // 2: n * SPB + SPB + SPB // 2]
        ax.plot(np.arange(seg.size) / SPB - 0.5, seg, color=BLUE, alpha=0.06, lw=0.8)
    ax.set_title(f"{name}\nQ = {q:.1f}  ·  BER ≈ {ber:.1e}", fontsize=11, color=TXT)
    ax.set_xlabel("Time (bit periods, 25 Gbaud)"); ax.set_ylabel("Normalised intensity")
    ax.set_ylim(-0.3, 1.6)
fig.suptitle("OOK eye at output 1, intensity detection, coherent crosstalk from the other 3 inputs", color=TXT2, fontsize=11)
fig.tight_layout(); fig.savefig(OUT / "eye_ook.png"); plt.close(fig)

(OUT / "link_summary.json").write_text(json.dumps(summary, indent=2, default=float))
for name, rows in summary["cases"].items():
    worst = max(rows, key=lambda r: r["ber"])
    print(f"{name:32s} EVM(xt) {100*np.mean([r['evm_xt'] for r in rows]):5.2f}%  "
          f"EVM(tot) {100*np.mean([r['evm'] for r in rows]):5.2f}%  worst BER {worst['ber']:.2e}  "
          f"gain {np.mean([r['gain_db'] for r in rows]):.2f} dB")
for name, v in summary["eye"].items():
    print(f"eye {name:28s} Q {v['Q']:.2f}  BER {v['ber']:.1e}")
print("wrote", OUT)

"""Coupler vs MMI decision: one script, run once the MMI S-matrix is exported.

    python experiments/splitter_decision.py results/mmi_fdtd/pai_mmi_sparams.dat

Compares three 2x2 splitters, each as the S-matrix in every MZI of the mesh:
  * coupler, L = 20 um (refined-mesh FDTD, results/coupler_fdtd/pai_coupler_sparams_conv.dat)
  * coupler, L ~ 22 um: ESTIMATE, the 20 um coupler's coupling angle scaled so
    k = 0.50 at 1550 nm (asin(sqrt k) grows linearly with length); not simulated
  * MMI, L = 23.09 um (the file given on the command line)

Prints split, loss, the wavelength window where 0.48 <= k <= 0.52, and the mesh
matrix error (Fourier, 20 random unitaries, permutation) at 1550 nm, then applies
the go/no-go rule fixed before the MMI result:
    MMI if k stays in 0.48-0.52 over a wider window than the lengthened coupler
    AND its loss is < 0.5 dB; otherwise the ~22 um coupler.
Writes results/splitter_decision/{split_compare.png, summary.json}.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.stats import unitary_group

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "models"))
from coupler_sparams import CouplerSParams  # noqa: E402
from mesh import PAIRS, fourier4, relative_error  # noqa: E402

OUT = ROOT / "results" / "splitter_decision"
ACCESS_UM = 2.0
MAX_LOSS_DB = 0.5
K_LO, K_HI = 0.48, 0.52


def mzi(th, ph, C):
    return C @ np.diag([np.exp(1j * th), 1]) @ C @ np.diag([np.exp(1j * ph), 1])


def U(c, C):
    r = np.eye(4, dtype=complex)
    for i, p in enumerate(PAIRS):
        b = np.eye(4, dtype=complex)
        b[np.ix_(p, p)] = mzi(c[2 * i], c[2 * i + 1], C)
        r = b @ r
    return np.diag(np.exp(1j * c[12:])) @ r


def gn(M, T):
    return relative_error(M / (np.linalg.norm(M) / np.linalg.norm(T)), T)


def fit(C, T, seeds=12, seed=0):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(seeds):
        def f(c):
            M = U(c, C)
            d = (M / (np.linalg.norm(M) / np.linalg.norm(T)) - T).ravel()
            return np.r_[d.real, d.imag]
        r = least_squares(f, rng.uniform(0, 2 * np.pi, 16))
        if best is None or r.cost < best.cost:
            best = r
    return best.x


class Splitter:
    """Wavelength -> 2x2 transfer matrix, from FDTD or the scaled-coupler estimate."""

    def __init__(self, name, cs, scale=None):
        self.name, self.cs, self.scale = name, cs, scale
        self.wl = cs.wl_um

    def C(self, wl):
        C = self.cs.coupler_2x2(wl)
        if self.scale is None:
            return C
        # keep the magnitudes' total and phases, rescale the coupling angle
        p = np.sum(np.abs(C) ** 2, axis=0).mean()
        th = np.arcsin(np.sqrt(np.clip(self.cs.split_ratio(wl), 0, 1))) * self.scale
        s, c = np.sin(th), np.cos(th)
        return np.sqrt(p) * np.array([[c, 1j * s], [1j * s, c]])

    def k(self, wl):
        C = self.C(wl)
        col = np.abs(C[:, 0]) ** 2
        return float(col[1] / col.sum())

    def loss_db(self, wl):
        C = self.C(wl)
        return float(-10 * np.log10(np.sum(np.abs(C) ** 2, axis=0).mean()))


def window_nm(sp):
    """Width of the contiguous band around 1550 nm with K_LO <= k <= K_HI (smoothed)."""
    wl = sp.wl
    k = np.array([sp.k(w) for w in wl])
    ks = np.polyval(np.polyfit(wl - 1.55, k, 3), wl - 1.55)
    ok = (ks >= K_LO) & (ks <= K_HI)
    i0 = int(np.argmin(abs(wl - 1.55)))
    if not ok[i0]:
        return 0.0, None, k, ks
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(wl) - 1 and ok[hi + 1]:
        hi += 1
    return float((wl[hi] - wl[lo]) * 1e3), (float(wl[lo] * 1e3), float(wl[hi] * 1e3)), k, ks


def mesh_errors(sp, wl=1.55, n_random=20):
    C = sp.C(wl)
    P = np.zeros((4, 4))
    for a, b in enumerate([2, 3, 0, 1]):
        P[a, b] = 1
    T = fourier4()
    fourier = gn(U(fit(C, T, 20), C), T)
    rnd = [gn(U(fit(C, R), C), R) for R in (unitary_group.rvs(4, random_state=s) for s in range(n_random))]
    perm = gn(U(fit(C, P, 20), C), P)
    return {"fourier": fourier, "random_median": float(np.median(rnd)), "random_max": float(max(rnd)),
            "random_over_5pct": int(sum(e > 0.05 for e in rnd)), "permutation": perm}


def main(mmi_path):
    cpl = CouplerSParams.from_lumerical_dat(ROOT / "results/coupler_fdtd/pai_coupler_sparams_conv.dat",
                                            access_um=ACCESS_UM)
    th0 = np.arcsin(np.sqrt(cpl.split_ratio(1.55)))
    splitters = [
        Splitter("Coupler, L = 20 um (FDTD)", cpl),
        Splitter("Coupler, L ~ 22 um (estimate)", cpl, scale=(np.pi / 4) / th0),
    ]
    if mmi_path:
        mmi = CouplerSParams.from_lumerical_dat(mmi_path, access_um=ACCESS_UM)
        splitters.append(Splitter("MMI, L = 23.09 um (FDTD)", mmi))
        print("MMI file notes:", mmi.notes)
        print(mmi.report())

    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    curves = {}
    for sp in splitters:
        w, band, k, ks = window_nm(sp)
        errs = mesh_errors(sp)
        loss = sp.loss_db(1.55)
        band_loss = float(np.mean([sp.loss_db(x) for x in sp.wl]))
        summary[sp.name] = {"k_1550": sp.k(1.55), "loss_db_1550": loss, "loss_db_band_avg": band_loss,
                            "window_nm": w, "window": band, **errs}
        curves[sp.name] = (sp.wl * 1e3, k, ks)
        print(f"\n{sp.name}\n  k(1550) {sp.k(1.55):.3f}   loss {loss:.2f} dB (band avg {band_loss:.2f})"
              f"\n  0.48-0.52 window: {w:.0f} nm {band or ''}"
              f"\n  mesh error @1550 (gain-normalised): Fourier {100*errs['fourier']:.1f}%, random median "
              f"{100*errs['random_median']:.1f}% / max {100*errs['random_max']:.1f}% "
              f"({errs['random_over_5pct']}/20 over 5%), permutation {100*errs['permutation']:.1f}%")

    if mmi_path:
        m, c22 = summary["MMI, L = 23.09 um (FDTD)"], summary["Coupler, L ~ 22 um (estimate)"]
        go = m["window_nm"] > c22["window_nm"] and m["loss_db_1550"] < MAX_LOSS_DB
        verdict = "MMI" if go else "Coupler at ~22 um (confirm with one FDTD run)"
        why = (f"MMI window {m['window_nm']:.0f} nm vs coupler {c22['window_nm']:.0f} nm; "
               f"MMI loss {m['loss_db_1550']:.2f} dB vs limit {MAX_LOSS_DB} dB")
        summary["verdict"] = {"choice": verdict, "reason": why}
        print(f"\nVERDICT: {verdict}\n  {why}")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=float))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = ["#2a78d6", "#7aa9e6", "#eb6834"]
    styles = ["-", "--", "-"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.grid": True, "grid.color": "#e4e3df",
                         "axes.facecolor": "#fcfcfb", "figure.facecolor": "#fcfcfb", "savefig.dpi": 200,
                         "legend.frameon": False})
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.axhspan(K_LO, K_HI, color="#e4e3df", alpha=0.8, lw=0)
    ax.text(1501, K_HI + 0.006, "0.48–0.52: split close enough to 50:50", color="#52514e", fontsize=11)
    for (name, (wl, k, ks)), col, ls in zip(curves.items(), colors, styles):
        ax.plot(wl, k, color=col, lw=0.8, alpha=0.35)
        ax.plot(wl, ks, color=col, ls=ls, lw=2.4, label=name.replace(" um", " µm"))
    ax.axvline(1550, color="#52514e", lw=1, ls=":")
    ax.set_xlabel("Wavelength (nm)"); ax.set_ylabel("Cross fraction k"); ax.set_xlim(1500, 1600)
    ax.set_ylim(0.25, 0.70)
    ax.legend(loc="upper left", fontsize=11)
    fig.tight_layout(); fig.savefig(OUT / "split_compare.png"); plt.close(fig)
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)

"""Coupler S-matrix: load Lumerical FDTD export, check it, and hand it to the mesh model.

Typical use (Sharanya):

    from coupler_sparams import CouplerSParams
    cs = CouplerSParams.from_lumerical_dat("pai_coupler_sparams.dat",
                                           access_um=2.0)   # same value as 04_*.lsf
    print(cs.report())                       # split, loss, reciprocity, passivity
    C = cs.coupler_2x2(1.55)                 # 2x2 in models/mesh.py convention
    k = cs.split_ratio(1.55)                 # cross power fraction for mesh.transfer(ratios=...)

Until the FDTD run exists, an interim analytic model built from the PDR supermode
result (straight section only, no S-bends) is available:

    cs = CouplerSParams.interim_supermode()

Conventions
-----------
Ports follow the gdsfactory coupler: o1 lower-left, o2 upper-left, o3 upper-right,
o4 lower-right. MZI channel 0 is the upper guide (o2 -> o3), channel 1 the lower
(o1 -> o4), as in layout/mzi_cell.py. The 2x2 returned is

    [[S(o3,o2), S(o3,o1)],
     [S(o4,o2), S(o4,o1)]]

which equals models.mesh.coupler(k) = [[sqrt(1-k), i sqrt(k)], [i sqrt(k), sqrt(1-k)]]
for an ideal lossless coupler. models/mesh.py uses exp(+i phase): propagation phase
grows with frequency. If the export has the opposite sign the loader conjugates it
and records that in `notes`.

Status: a loader/converter. The interim model is NOT an FDTD result.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

C0 = 299_792_458.0
PORTS = ("o1", "o2", "o3", "o4")

# PDR FDE results for the 500 x 220 nm strip guide at 1550 nm (used for de-embedding).
NEFF_1550 = 2.443844
NG_1550 = 4.237758


def neff_linear(wl_um):
    """First-order n_eff(lambda) from the PDR FDE n_eff and n_g at 1550 nm."""
    wl_um = np.asarray(wl_um, dtype=float)
    return NEFF_1550 - (NG_1550 - NEFF_1550) * (wl_um - 1.55) / 1.55


@dataclass
class CouplerSParams:
    wl_um: np.ndarray            # (F,) increasing
    S: np.ndarray                # (F, 4, 4) complex, S[f, out, in], ports o1..o4
    source: str = ""
    notes: list = field(default_factory=list)

    # ------------------------------------------------------------------ loading
    @classmethod
    def from_lumerical_dat(cls, path, access_um=0.0, neff=neff_linear, mirror_fill=True):
        """Parse an INTERCONNECT-format .dat written by exportsweep.

        access_um: distance each FDTD port sits outside the GDS port plane
        (04_*.lsf uses 2 um). That extra guide is removed so the model starts
        and ends at the drawn component ports.
        mirror_fill: if only some ports were excited (e.g. o1 and o2), fill the
        missing input columns from the coupler's left-right mirror symmetry.
        The report then compares o1 vs o2 (top-bottom mirror) as a check.
        """
        text = Path(path).read_text()
        header = re.compile(r'\(\s*"([^"]+)"\s*,\s*"[^"]*"\s*,\s*\d+\s*,\s*"([^"]+)"\s*,'
                            r'\s*\d+\s*,\s*"transmission"[^)]*\)')
        lines = text.splitlines()
        blocks, i = {}, 0
        while i < len(lines):
            m = header.search(lines[i])
            if not m:
                i += 1
                continue
            out_p, in_p = m.group(1), m.group(2)
            shape = re.match(r"\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)", lines[i + 1])
            if not shape:
                raise ValueError(f"Expected (rows,cols) after line {i+1}: {lines[i+1]!r}")
            n = int(shape.group(1))
            data = np.loadtxt(lines[i + 2:i + 2 + n], ndmin=2)
            blocks[(out_p, in_p)] = data
            i += 2 + n
        # exportsweep writes all-zero blocks for ports that were not active in
        # the sweep; treat those inputs as not excited.
        for p in sorted({k[1] for k in blocks}):
            if all(not np.any(v[:, 1]) for (o, q), v in blocks.items() if q == p):
                for k in [k for k in blocks if k[1] == p]:
                    del blocks[k]
        if not blocks:
            raise ValueError("No S-parameter blocks found; is this an exportsweep .dat?")
        found = sorted({k[0] for k in blocks} | {k[1] for k in blocks})
        if not set(found) <= set(PORTS):
            raise ValueError(f"Port names must be o1..o4; found {found}")
        excited = sorted({p for (_, p) in blocks})
        missing_inputs = [p for p in PORTS if p not in excited]
        if missing_inputs and not mirror_fill:
            raise ValueError(f"No excitation of {missing_inputs}; pass mirror_fill=True "
                             f"to fill them from left-right mirror symmetry")
        freq = blocks[(PORTS[0], excited[0])][:, 0]
        order = np.argsort(C0 / freq)
        wl = (C0 / freq)[order] * 1e6
        S = np.zeros((len(wl), 4, 4), complex)
        for a, o in enumerate(PORTS):
            for b, p in enumerate(PORTS):
                if (o, p) not in blocks:
                    continue
                d = blocks[(o, p)]
                if not np.allclose(d[:, 0], freq):
                    raise ValueError(f"Frequency grid differs for S({o},{p})")
                S[:, a, b] = (d[:, 1] * np.exp(1j * d[:, 2]))[order]
        notes = []
        if missing_inputs:
            # Left-right mirror of the coupler maps o1<->o4 and o2<->o3, so
            # S(x, mirror(p)) = S(mirror(x), p) for each excited port p.
            # If only one port was excited, the top-bottom mirror (o1<->o2,
            # o3<->o4) is also needed; that assumes identical arms, which the
            # two-port v2 run confirmed.
            lr = {0: 3, 1: 2, 2: 1, 3: 0}
            tb = {0: 1, 1: 0, 2: 3, 3: 2}
            have = {PORTS.index(p) for p in excited}
            used_tb = False
            todo = [PORTS.index(p) for p in missing_inputs]
            while todo:
                progress = False
                for b in list(todo):
                    for mir, is_tb in ((lr, False), (tb, True)):
                        if mir[b] in have:
                            for a in range(4):
                                S[:, a, b] = S[:, mir[a], mir[b]]
                            have.add(b); todo.remove(b); progress = True
                            used_tb |= is_tb
                            break
                if not progress:
                    raise ValueError(f"Cannot mirror-fill {[PORTS[b] for b in todo]}")
            notes.append(f"inputs {missing_inputs} filled from left-right"
                         f"{' and top-bottom' if used_tb else ''} mirror symmetry "
                         f"(excited: {excited})")
        cs = cls(wl, S, source=str(path), notes=notes)
        cs._align_phase_convention()
        if access_um:
            cs._deembed(access_um, neff)
        return cs

    @classmethod
    def interim_supermode(cls, wl_um=None):
        """Interim lossless model from the PDR supermode result (NOT FDTD).

        Cross power 21 % / 32 % / 48 % at 1500 / 1550 / 1600 nm, straight 20 um
        section only. S-bends add coupling, so the real split is higher.
        Phase-neutral: common propagation phase is removed, like mzi_sax fixtures.
        """
        wl = np.linspace(1.50, 1.60, 101) if wl_um is None else np.asarray(wl_um, float)
        kl_pts = np.arcsin(np.sqrt([0.21, 0.32, 0.48]))
        kl = np.polyval(np.polyfit([1.50, 1.55, 1.60], kl_pts, 2), wl)
        t, c = np.cos(kl), 1j * np.sin(kl)
        S = np.zeros((len(wl), 4, 4), complex)
        for (a, b), v in {(2, 1): t, (3, 0): t, (3, 1): c, (2, 0): c}.items():
            S[:, a, b] = S[:, b, a] = v
        return cls(wl, S, source="interim analytic (PDR supermode, straight section only)",
                   notes=["INTERIM: not an FDTD extraction; no bends, loss or reflection"])

    # -------------------------------------------------------------- conventions
    def _align_phase_convention(self):
        through = np.unwrap(np.angle(self.S[:, 2, 1]))
        freq = C0 / (self.wl_um * 1e-6)
        slope = np.polyfit(freq, through, 1)[0]
        if abs(slope * np.ptp(freq)) < 0.5:     # phase-neutral data: nothing to infer
            self.notes.append("through phase nearly flat over band; phase convention not checked")
            return
        if slope < 0:
            self.S = self.S.conj()
            self.notes.append("conjugated export to match exp(+i phase) convention of models/mesh.py")

    def _deembed(self, access_um, neff):
        beta = 2 * np.pi * neff(self.wl_um) / self.wl_um          # rad/um
        self.S = self.S * np.exp(-1j * beta * 2 * access_um)[:, None, None]
        self.notes.append(f"de-embedded {access_um} um access guide at every port")

    # ------------------------------------------------------------------- access
    def at(self, wl_um):
        """4x4 S at one wavelength (magnitude and unwrapped phase interpolated)."""
        mag = np.abs(self.S)
        ph = np.unwrap(np.angle(self.S), axis=0)
        out = np.empty((4, 4), complex)
        for a in range(4):
            for b in range(4):
                out[a, b] = (np.interp(wl_um, self.wl_um, mag[:, a, b]) *
                             np.exp(1j * np.interp(wl_um, self.wl_um, ph[:, a, b])))
        return out

    def coupler_2x2(self, wl_um=1.55, remove_common_phase=True):
        """Forward 2x2 block in models/mesh.py convention (channel 0 = upper guide)."""
        s = self.at(wl_um)
        C = np.array([[s[2, 1], s[2, 0]],
                      [s[3, 1], s[3, 0]]])
        if remove_common_phase:
            C = C * np.exp(-1j * np.angle(C[0, 0]))
        return C

    def split_ratio(self, wl_um=1.55, channel=0):
        """Cross power fraction k = P_cross / (P_through + P_cross) for one input."""
        C = self.coupler_2x2(wl_um)
        col = np.abs(C[:, channel]) ** 2
        return float(col[1 - channel] / col.sum())

    # ------------------------------------------------------------------- checks
    def report(self, wl_um=1.55):
        s = self.at(wl_um)
        C = self.coupler_2x2(wl_um)
        p_out = (np.abs(C) ** 2).sum(axis=0)
        refl = max(abs(s[i, j]) ** 2 for i in (0, 1) for j in (0, 1))
        sv = np.linalg.svd(self.S, compute_uv=False).max()
        recip = np.abs(self.S - np.swapaxes(self.S, 1, 2)).max()
        rel_phase = np.angle(C[1, 0] / C[0, 0])
        # Top-bottom mirror maps o1<->o2, o3<->o4: S(o3,o2) should equal S(o4,o1), etc.
        tb = np.abs(np.abs(self.S[:, 2, 1]) - np.abs(self.S[:, 3, 0])).max()
        lines = [
            f"source: {self.source}",
            f"band: {self.wl_um[0]*1e3:.0f}-{self.wl_um[-1]*1e3:.0f} nm, {len(self.wl_um)} points",
            f"at {wl_um*1e3:.0f} nm: cross power k = {self.split_ratio(wl_um, 0):.3f} (ch0), "
            f"{self.split_ratio(wl_um, 1):.3f} (ch1)",
            f"  insertion loss: {-10*np.log10(p_out[0]):.3f} dB (ch0), {-10*np.log10(p_out[1]):.3f} dB (ch1)",
            f"  worst reflection into input side: {10*np.log10(max(refl, 1e-30)):.1f} dB",
            f"  cross/through relative phase: {rel_phase/np.pi:+.3f} pi (ideal +0.5 pi)",
            f"max |S - S^T| over band (reciprocity): {recip:.2e}",
            f"top-bottom symmetry, max ||S(o3,o2)|-|S(o4,o1)|| over band: {tb:.2e}",
            f"max singular value over band (passivity, must be <= 1): {sv:.6f}",
        ] + [f"note: {n}" for n in self.notes]
        return "\n".join(lines)

    # ------------------------------------------------------------------ export
    def to_csv(self, path, run_id="", model_scope="full coupler incl. S-bends"):
        """Runbook format: wavelength_m, output_port, input_port, S_real, S_imag, model_scope, run_id."""
        rows = ["wavelength_m,output_port,input_port,S_real,S_imag,model_scope,run_id"]
        for f, wl in enumerate(self.wl_um):
            for a, o in enumerate(PORTS):
                for b, p in enumerate(PORTS):
                    v = self.S[f, a, b]
                    rows.append(f"{wl*1e-6:.9e},{o},{p},{v.real:.9e},{v.imag:.9e},{model_scope},{run_id}")
        Path(path).write_text("\n".join(rows) + "\n")

    def to_lumerical_dat(self, path):
        """Write INTERCONNECT-format .dat (for the interim model, or after de-embedding)."""
        out = ['["o1","LEFT"]', '["o2","LEFT"]', '["o3","RIGHT"]', '["o4","RIGHT"]']
        freq = C0 / (self.wl_um * 1e-6)
        ph = np.unwrap(np.angle(self.S), axis=0)
        for a, o in enumerate(PORTS):
            for b, p in enumerate(PORTS):
                out.append(f'("{o}","TE",1,"{p}",1,"transmission")')
                out.append(f"({len(freq)},3)")
                out += [f"{fr:.9e} {abs(self.S[i, a, b]):.9e} {ph[i, a, b]:.9e}"
                        for i, fr in enumerate(freq)]
        Path(path).write_text("\n".join(out) + "\n")

    def sax_model(self):
        """SAX model with the same name/ports as mzi_sax.coupler_fixture (needs jax + sax)."""
        import jax.numpy as jnp

        def model(wl=1.55, **_ignored):
            s = self.at(float(wl))
            return {(o, p): jnp.asarray(s[a, b]) for a, o in enumerate(PORTS)
                    for b, p in enumerate(PORTS)}
        return model


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        cs = CouplerSParams.from_lumerical_dat(sys.argv[1],
                                               access_um=float(sys.argv[2]) if len(sys.argv) > 2 else 0.0)
    else:
        cs = CouplerSParams.interim_supermode()
    print(cs.report())

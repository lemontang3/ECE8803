"""Generate preliminary analytical/behavioral evidence, not PDK validation.

Run from repo root: python experiments/initial_reference.py
The calibration experiment is refinement-only, not the proposed full protocol.
"""
from pathlib import Path
import sys
import json
import platform
import importlib.metadata
import numpy as np
from scipy.optimize import least_squares, minimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "models"))
from mesh import transfer, mzi, fourier4, relative_error, sanity_checks


def main():
    out = ROOT / "results/initial_reference"
    out.mkdir(parents=True, exist_ok=True)
    checks = sanity_checks()
    target = fourier4()
    design_calls = 0

    def design_residual(p):
        nonlocal design_calls
        design_calls += 1
        delta = transfer(p) - target
        return np.r_[delta.real.ravel(), delta.imag.ravel()]

    design_rng = np.random.default_rng(8803)
    best = None
    for _ in range(5):
        fit = least_squares(design_residual, design_rng.uniform(0, 2*np.pi, 16),
                            max_nfev=1000, ftol=1e-12, xtol=1e-12, gtol=1e-12)
        candidate = fit.x % (2*np.pi)
        error = relative_error(transfer(candidate), target)
        if best is None or error < best[0]:
            best = (error, candidate)
        if error < 1e-9:
            break
    ideal_error, programmed = best
    if ideal_error > 1e-7:
        raise RuntimeError(f"Fourier programming did not converge: {ideal_error}")

    device_rng = np.random.default_rng(42)
    ratios = np.clip(0.5 + device_rng.normal(0, 0.03, (6, 2)), 0, 1)
    offsets = device_rng.normal(0, 0.10, 16)
    # Provisional index-neighbor coupling; NOT inferred from physical layout.
    thermal = np.zeros((16, 16))
    for j in range(15):
        thermal[j, j+1] = thermal[j+1, j] = 0.02

    observation_calls = 0

    def observe(p):
        nonlocal observation_calls
        observation_calls += 1
        # Four basis probes with ideal simultaneous complex readout.
        return transfer(p, ratios, offsets, thermal)

    history = []
    best_error = float("inf")
    best_controls = programmed.copy()
    best_response = None

    def objective(p):
        nonlocal best_error, best_controls, best_response
        measured = observe(p)
        error = relative_error(measured, target)
        if error < best_error:
            best_error, best_controls, best_response = error, p.copy(), measured.copy()
        history.append({"evaluation": len(history)+1, "error": error,
                        "best_error": best_error})
        return error**2

    objective(programmed)  # Count the baseline in the acquisition budget.
    uncalibrated = best_response.copy()  # Reuse this counted baseline observation.
    result = minimize(objective, programmed, method="Powell", bounds=[(0, 2*np.pi)]*16,
                      options={"maxfev": 199, "xtol": 1e-5, "ftol": 1e-8})
    assert len(history) <= 200
    assert observation_calls == len(history), "Uncounted calibration observation"
    # The best-response matrix was already acquired; no extra calibration scan.
    calibrated = best_response
    test_rng = np.random.default_rng(2026)
    inputs = test_rng.normal(size=(4, 64)) + 1j*test_rng.normal(size=(4, 64))
    inputs /= np.linalg.norm(inputs, axis=0)
    outputs = target @ inputs
    before = relative_error(uncalibrated @ inputs, outputs)
    after = relative_error(calibrated @ inputs, outputs)

    def phase_aligned_matrix_error(matrix):
        # Diagnostic only: ideal target is used to fit one common phase.
        # No amplitude normalization; this is not a receiver correction.
        phase = np.angle(np.vdot(target, matrix))
        return relative_error(matrix*np.exp(-1j*phase), target)
    metadata = {
        "status": "PRELIMINARY: analytical/behavioral, no PDK or device validation",
        "target": "normalized four-point DFT", "sanity_checks": checks,
        "ideal_matrix_error": ideal_error,
        "uncalibrated_matrix_error": relative_error(uncalibrated, target),
        "calibrated_matrix_error": relative_error(calibrated, target),
        "uncalibrated_phase_aligned_matrix_error_diagnostic": phase_aligned_matrix_error(uncalibrated),
        "calibrated_phase_aligned_matrix_error_diagnostic": phase_aligned_matrix_error(calibrated),
        "held_out_error_before": before, "held_out_error_after": after,
        "design_residual_calls_not_calibration": design_calls,
        "calibration_objective_evaluations": len(history),
        "calibration_observation_calls": observation_calls,
        "calibration_acquisitions": 4*len(history),
        "held_out_equivalent_acquisitions_per_condition": 64,
        "held_out_equivalent_acquisitions_both_conditions": 128,
        "held_out_evaluation_mode": "computed from reconstructed noiseless matrices; no independent observations",
        "calibration_protocol": "bounded Powell refinement only; phase-sweep stage not implemented",
        "optimizer_success": bool(result.success), "optimizer_message": str(result.message),
        "device_seed": 42, "design_seed": 8803, "held_out_seed": 2026,
        "split_ratio_sigma_absolute": 0.03, "phase_offset_sigma_rad": 0.10,
        "thermal_neighbor_fraction": 0.02,
        "thermal_adjacency": "adjacent control indices; provisional, not physical heater placement",
        "control_bounds_rad": [0, float(2*np.pi)],
        "assumptions": ["lossless components", "no receiver noise", "stable absolute phase reference",
                        "four parallel complex outputs", "no gain/phase normalization",
                        "one fixed virtual chip; no Monte Carlo conclusion", "no inference demo yet"],
        "versions": {"python": platform.python_version(), **{
            p: importlib.metadata.version(p) for p in ["numpy", "scipy", "matplotlib"]}}
    }
    (out / "metrics.json").write_text(json.dumps(metadata, indent=2)+"\n")
    (out / "calibration_history.json").write_text(json.dumps(history, indent=2)+"\n")
    np.savez(out / "arrays.npz", target=target, ideal_controls=programmed,
             calibrated_controls=best_controls, ratios=ratios, offsets=offsets,
             thermal=thermal, uncalibrated=uncalibrated, calibrated=calibrated, test_inputs=inputs)

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    theta = np.linspace(0, 2*np.pi, 201)
    power = np.array([abs(mzi(t, 0)[:, 0])**2 for t in theta])
    np.savetxt(out / "mzi_sweep.csv", np.c_[theta, power], delimiter=",",
               header="internal_phase_rad,output_0_power_fraction,output_1_power_fraction", comments="")
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(theta, power[:, 0], label="Output 0: sin²(θ/2)", color="#176B91")
    ax.plot(theta, power[:, 1], label="Output 1: cos²(θ/2)", color="#BA5D25")
    ax.set(xlabel="Internal phase θ (rad)", ylabel="Output power / input power",
           title="Balanced 2×2 MZI — analytical model")
    ax.legend(); ax.grid(alpha=0.2)
    fig.text(0.5, 0.01, "Unit input at port 0 · lossless 50:50 couplers · not PDK-extracted", ha="center", fontsize=8)
    fig.tight_layout(rect=[0, 0.04, 1, 1]); fig.savefig(out / "mzi_response.png", dpi=180); plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    axes[0].plot([h["evaluation"]*4 for h in history], [100*h["best_error"] for h in history], color="#176B91")
    axes[0].set(xlabel="Calibration acquisitions (4 per evaluation)", ylabel="Best complex matrix error (%)",
                title="Refinement-only calibration")
    axes[0].grid(alpha=0.2)
    axes[1].bar(["Before", "After"], [100*before, 100*after], color=["#BA5D25", "#176B91"])
    axes[1].set(ylabel="Aggregate relative field error (%)", title="64 held-out complex inputs")
    for i, v in enumerate([100*before, 100*after]):
        axes[1].text(i, v, f"{v:.2f}%", ha="center", va="bottom")
    axes[1].set_ylim(0, max(100*before, 100*after)*1.18)
    fig.text(0.5, 0.01, "One fixed virtual chip · assumed errors · lossless/noiseless · no PDK validation", ha="center", fontsize=8)
    fig.tight_layout(rect=[0, 0.04, 1, 1]); fig.savefig(out / "calibration_initial.png", dpi=180); plt.close(fig)
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()

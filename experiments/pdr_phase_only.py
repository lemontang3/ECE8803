"""PDR phase-only terminal calibration: assistant-generated learning reference.

Run from repository root with .venv/bin/python experiments/pdr_phase_only.py.
All synthetic acquisitions, including fresh held-out verification, pass through
one service and are logged. No physical/PDK validation is implied.
"""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import platform
import subprocess
import sys

import numpy as np
from scipy.optimize import minimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "models"))
from mesh import fourier4, relative_error, sanity_checks, transfer


def make_acquisition_service(offsets, log):
    """The control algorithm receives this callable, never the chip offsets.

    One call models one input-vector application and four parallel coherent
    output channels with a stable reference. This first service is noiseless.
    """
    hidden_offsets = np.array(offsets, copy=True)

    def acquire(controls, vector, stage, probe_id, evaluation_id=None):
        commands = np.asarray(controls, dtype=float)
        x = np.asarray(vector, dtype=complex)
        if commands.shape != (16,) or x.shape != (4,):
            raise ValueError("Expected 16 controls and a four-element input")
        if np.any(commands < 0) or np.any(commands > 2*np.pi):
            raise ValueError("Control command outside declared bounds")
        y = transfer(commands, offsets=hidden_offsets) @ x
        log.append({
            "acquisition_id": len(log)+1, "stage": stage,
            "probe_id": probe_id, "evaluation_id": evaluation_id,
            "controls_rad": commands.tolist(),
            "input_real": x.real.tolist(), "input_imag": x.imag.tolist(),
            "output_real": y.real.tolist(), "output_imag": y.imag.tolist(),
            "repetition": 1, "receiver_noise": "none", "reference_phase_rad": 0.0,
        })
        return y.copy()

    return acquire


def calibrate(acquire, target, initial):
    """Only terminal observations/known target are visible to this algorithm."""
    history = []
    best_controls = np.array(initial, copy=True)
    best_matrix = None
    best_error = float("inf")

    def measure_matrix(controls, stage, control_index=None, grid_index=None):
        nonlocal best_controls, best_matrix, best_error
        evaluation_id = len(history)+1
        basis = np.eye(4, dtype=complex)
        measured = np.column_stack([
            acquire(controls, basis[:, j], stage, j, evaluation_id)
            for j in range(4)
        ])
        error = relative_error(measured, target)
        if error < best_error:
            best_error = error
            best_controls = np.array(controls, copy=True)
            best_matrix = measured.copy()
        history.append({
            "evaluation_id": evaluation_id, "stage": stage,
            "control_index": control_index, "grid_index": grid_index,
            "error": error, "best_error": best_error,
            "calibration_acquisitions": 4*evaluation_id,
        })
        return measured, error

    baseline, baseline_error = measure_matrix(initial, "baseline")
    # Both endpoints are explicit; no modulo wrapping is used during calibration.
    grid = np.linspace(0, 2*np.pi, 24)
    for control_index in range(16):
        # Other controls are held fixed for this entire coordinate scan.
        scan_start = best_controls.copy()
        for grid_index, candidate_value in enumerate(grid):
            candidate = scan_start.copy()
            candidate[control_index] = candidate_value
            measure_matrix(candidate, "coordinate_scan", control_index, grid_index)
    after_scan_matrix = best_matrix.copy()
    after_scan_controls = best_controls.copy()
    after_scan_error = best_error

    def objective(commands):
        _, error = measure_matrix(commands, "powell_refinement")
        return error**2

    optimizer = minimize(
        objective, after_scan_controls, method="Powell", bounds=[(0, 2*np.pi)]*16,
        options={"maxfev": 200, "xtol": 1e-5, "ftol": 1e-8},
    )
    return {
        "baseline_matrix": baseline, "baseline_error": baseline_error,
        "after_scan_matrix": after_scan_matrix, "after_scan_controls": after_scan_controls,
        "after_scan_error": after_scan_error, "best_controls": best_controls,
        "best_matrix": best_matrix, "history": history, "optimizer": optimizer,
    }


def matrix_diagnostics(matrix, target):
    overlap = np.vdot(target, matrix)
    aligned = None if abs(overlap) < 1e-14 else relative_error(
        matrix*np.exp(-1j*np.angle(overlap)), target)
    transmission = float(np.linalg.norm(matrix, "fro")**2 / 4)
    return {
        "raw_relative_field_matrix_error": relative_error(matrix, target),
        "common_phase_aligned_matrix_error_diagnostic": aligned,
        "mean_basis_power_transmission": transmission,
        "mean_insertion_loss_db": float(-10*np.log10(transmission)),
        "unitarity_residual_fro": float(np.linalg.norm(matrix.conj().T @ matrix-np.eye(4))),
    }


def main():
    output = ROOT / "results/pdr_phase_only"
    output.mkdir(parents=True, exist_ok=True)
    checks = sanity_checks()
    target = fourier4()
    reference_path = ROOT / "results/initial_reference/arrays.npz"
    with np.load(reference_path) as reference:
        nominal_controls = reference["ideal_controls"].copy()
        np.testing.assert_allclose(reference["target"], target, atol=1e-12)
    # The reused controls were obtained using only the ideal mathematical model.
    ideal_error = relative_error(transfer(nominal_controls), target)
    assert ideal_error < 1e-9
    offsets = np.random.default_rng(42).normal(0, 0.10, 16)
    acquisitions = []
    acquire = make_acquisition_service(offsets, acquisitions)
    result = calibrate(acquire, target, nominal_controls)
    calibration_acquisitions = len(acquisitions)

    # Fresh service calls, not matrix multiplication using cached observations.
    rng = np.random.default_rng(2026)
    vectors = rng.normal(size=(4, 64)) + 1j*rng.normal(size=(4, 64))
    vectors /= np.linalg.norm(vectors, axis=0)
    before = np.column_stack([
        acquire(nominal_controls, vectors[:, j], "verification_before", j)
        for j in range(64)
    ])
    after = np.column_stack([
        acquire(result["best_controls"], vectors[:, j], "verification_after", j)
        for j in range(64)
    ])
    expected = target @ vectors  # Ideal software reference: no acquisition.
    before_error = relative_error(before, expected)
    after_error = relative_error(after, expected)

    # This deterministic linear model should agree with reconstructed field maps.
    before_agreement = float(np.max(abs(before-result["baseline_matrix"] @ vectors)))
    after_agreement = float(np.max(abs(after-result["best_matrix"] @ vectors)))
    assert before_agreement < 1e-12 and after_agreement < 1e-12
    counts = dict(Counter(row["stage"] for row in acquisitions))
    evaluation_counts = dict(Counter(row["stage"] for row in result["history"]))
    assert counts["baseline"] == 4
    assert counts["coordinate_scan"] == 16*24*4
    assert counts["powell_refinement"] == 4*evaluation_counts["powell_refinement"] <= 800
    assert evaluation_counts["powell_refinement"] == int(result["optimizer"].nfev)
    assert calibration_acquisitions == 4*len(result["history"]) <= 2340
    assert counts["verification_before"] == counts["verification_after"] == 64
    assert len(acquisitions) == calibration_acquisitions+128 <= 2468
    assert all(a["acquisition_id"] == j+1 for j, a in enumerate(acquisitions))
    best_errors = np.array([h["best_error"] for h in result["history"]])
    assert np.all(np.diff(best_errors) <= 1e-14)
    for matrix in [result["baseline_matrix"], result["after_scan_matrix"], result["best_matrix"]]:
        np.testing.assert_allclose(matrix.conj().T @ matrix, np.eye(4), atol=1e-12)

    def sha256(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    metadata = {
        "status": "PRELIMINARY behavioral phase-only sensitivity experiment; not PDK or hardware validation",
        "authorship": "Assistant-generated learning/reference implementation; team submission requires course-policy compliance",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source_revision_at_run": revision,
        "experiment_sha256": sha256(Path(__file__)),
        "model_sha256": sha256(ROOT / "models/mesh.py"),
        "ideal_controls_source": "results/initial_reference/arrays.npz",
        "ideal_controls_source_sha256": sha256(reference_path),
        "run_command": ".venv/bin/python experiments/pdr_phase_only.py",
        "ideal_programming_error": ideal_error,
        "target": "normalized four-point Fourier transform",
        "phase_offset_sigma_rad": 0.10, "device_seed": 42,
        "phase_offset_draws": "16 direct Gaussian draws; no preceding splitter draws",
        "held_out_input_seed": 2026, "held_out_vectors": 64,
        "control_bounds_rad": [0.0, float(2*np.pi)],
        "scan_grid": "24 equally spaced points including both bounds; controls visited 0 through 15",
        "before": matrix_diagnostics(result["baseline_matrix"], target),
        "after_scan": matrix_diagnostics(result["after_scan_matrix"], target),
        "after_refinement": matrix_diagnostics(result["best_matrix"], target),
        "held_out_raw_error_before": before_error,
        "held_out_raw_error_after": after_error,
        "held_out_evaluation_mode": "fresh acquisition-service calls for both conditions; fixed noiseless simulated chip",
        "stage_acquisition_counts": counts,
        "stage_objective_evaluations": evaluation_counts,
        "calibration_acquisitions": calibration_acquisitions,
        "verification_acquisitions": 128,
        "total_acquisitions": len(acquisitions),
        "optimizer_success": bool(result["optimizer"].success),
        "optimizer_message": str(result["optimizer"].message),
        "optimizer_objective_evaluations": int(result["optimizer"].nfev),
        "fresh_output_vs_reconstructed_matrix_max_abs": {"before": before_agreement, "after": after_agreement},
        "sanity_checks": checks,
        "additional_checks": "all acquisition counts match service log; bounded controls; monotone best observed error; fresh-output matrix agreement; lossless unitarity",
        "assumptions": ["phase offsets only", "balanced lossless couplers", "no thermal coupling", "no optical loss",
                        "no receiver noise or reference drift", "four parallel coherent output channels",
                        "continuous commanded phase", "one fixed virtual chip", "no inference demo"],
        "versions": {"python": platform.python_version(), **{
            name: importlib.metadata.version(name) for name in ["numpy", "scipy", "matplotlib"]}},
    }
    (output / "metrics.json").write_text(json.dumps(metadata, indent=2)+"\n")
    (output / "objective_history.json").write_text(json.dumps(result["history"], indent=2)+"\n")
    with (output / "acquisitions.jsonl").open("w") as stream:
        for entry in acquisitions:
            stream.write(json.dumps(entry, separators=(",", ":"))+"\n")
    np.savez(output / "arrays.npz", target=target, phase_offsets=offsets,
             nominal_controls=nominal_controls, after_scan_controls=result["after_scan_controls"],
             calibrated_controls=result["best_controls"], baseline_matrix=result["baseline_matrix"],
             after_scan_matrix=result["after_scan_matrix"], calibrated_matrix=result["best_matrix"],
             held_out_inputs=vectors, held_out_before=before, held_out_after=after, held_out_ideal=expected)

    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.5))
    boundary = 4+16*24*4
    for stage, color, label in [("coordinate_scan", "#176B91", "Coordinate scans"),
                                ("powell_refinement", "#BA5D25", "Bounded Powell")]:
        rows = [h for h in result["history"] if h["stage"] == stage]
        previous = [h for h in result["history"] if h["evaluation_id"] == rows[0]["evaluation_id"]-1]
        rows = previous+rows
        axes[0].plot([h["calibration_acquisitions"] for h in rows],
                     [100*h["best_error"] for h in rows], color=color, label=label)
    axes[0].axvline(boundary, color="0.5", linestyle="--", linewidth=1)
    axes[0].set(xlabel="Cumulative calibration acquisitions", ylabel="Best raw matrix field error (%)",
                title="Full two-stage terminal calibration")
    axes[0].legend(); axes[0].grid(alpha=0.2)
    values = [100*before_error, 100*after_error]
    axes[1].bar(["Before", "After"], values, color=["#BA5D25", "#176B91"])
    for index, value in enumerate(values):
        axes[1].text(index, value, f"{value:.2f}%", ha="center", va="bottom")
    axes[1].set(ylabel="Aggregate raw output field error (%)", title="64 fresh simulated input probes")
    axes[1].set_ylim(0, max(values)*1.22)
    fig.text(0.5, 0.015, "Phase-only σ = 0.10 rad · seed 42 · lossless/noiseless · behavioral reference, not PDK validation",
             ha="center", fontsize=8)
    fig.tight_layout(rect=[0, 0.055, 1, 1]); fig.savefig(output / "phase_only_calibration.png", dpi=180)
    plt.close(fig)

    (output / "README.md").write_text(f'''# PDR phase-only calibration experiment

**Assistant-generated learning/reference work.** This is a behavioral experiment, not device/PDK validation or automatically team-authored submission material.

Run from the repository root: `.venv/bin/python experiments/pdr_phase_only.py` using the reference environment in `experiments/README.md`.

## Question and method

Can the declared observable two-stage calibration reduce error for a known Fourier target when the only imperfection is a fixed phase offset at each of 16 controls?

The nominal controls are reused from `results/initial_reference/arrays.npz` and verified against the ideal model before use. Phase offsets are 16 direct Gaussian draws with sigma0.10rad and seed42. These are assumed sensitivity values, not process statistics, and are a different draw sequence from the earlier combined-error pilot.

The calibration algorithm receives only a callable that returns the four complex output fields for an applied input/control vector. It cannot inspect the hidden offsets. After a four-basis baseline, each control is scanned over24 settings in0…2π with the other controls held fixed; the best measured incumbent is retained. Bounded Powell then uses at most200 objective evaluations. Each matrix evaluation is four separately logged input probes. Finally,64 held-out inputs are applied afresh in both conditions through the same service; they are not computed from cached measured matrices.

## Results

- Ideal-programming relative matrix error: {ideal_error:.3g}.
- Raw matrix error: {100*metadata['before']['raw_relative_field_matrix_error']:.3f}% before → {100*metadata['after_scan']['raw_relative_field_matrix_error']:.3f}% after scans → {100*metadata['after_refinement']['raw_relative_field_matrix_error']:.3f}% after refinement.
- Held-out raw output error: {100*before_error:.3f}% before → {100*after_error:.3f}% after.
- This run remains above the provisional 5% lossless phase-only calibration benchmark; improvement does not establish target attainment.
- Calibration acquisitions: {calibration_acquisitions}; fresh before/after verification:128; total:{len(acquisitions)}. Counts are derived from `acquisitions.jsonl`, including baseline and every refinement call.
- Powell termination: `{result['optimizer'].message}`. A budget stop is not convergence.
- Throughput is unity to numerical precision because this model is deliberately lossless. This is not a physical insertion-loss result.

Analytical MZI and mesh checks passed. Count assertions, control bounds, lossless unitarity, monotone retained-best error, and agreement between fresh output calls and reconstructed field maps also passed. Common-phase-only diagnostic errors are recorded in `metrics.json`; no phase/gain alignment is used for the primary objective.

## Evidence and limitations

`arrays.npz` contains controls, hidden simulation parameters for reproducibility, matrices and held-out data. The hidden offsets are saved after calibration and are never an optimizer input. `objective_history.json` records candidate/best errors, and `acquisitions.jsonl` records every applied vector and observed field. `metrics.json` records versions, hashes, assumptions, counts and termination.

This is one target and one fixed noiseless phase-only device. It excludes splitter errors, thermal crosstalk, loss, quantization, drift, receiver implementation, and inference. Fresh calls in a deterministic linear simulator check the acquisition protocol and field consistency; they do not establish independence under noise or hardware generalization. Results cannot be used to claim broad robustness or a median recovery target. The experiment can be explained and reproduced before progressing to coupled or lossy cases.

![Phase-only two-stage calibration](phase_only_calibration.png)
'''.replace('sigma0.10rad', 'sigma 0.10 rad').replace('seed42', 'seed 42').replace('over24', 'over 24').replace('in0…2π', 'in 0…2π').replace('most200', 'most 200').replace('Finally,64', 'Finally, 64').replace('verification:128', 'verification: 128').replace('total:', 'total: ').replace('proposed5%', 'proposed 5%'))
    print(json.dumps({
        "before_matrix_error": metadata["before"]["raw_relative_field_matrix_error"],
        "after_scan_matrix_error": metadata["after_scan"]["raw_relative_field_matrix_error"],
        "after_matrix_error": metadata["after_refinement"]["raw_relative_field_matrix_error"],
        "before_output_error": before_error, "after_output_error": after_error,
        "counts": counts, "total_acquisitions": len(acquisitions),
        "optimizer_message": metadata["optimizer_message"],
    }, indent=2))


if __name__ == "__main__":
    main()

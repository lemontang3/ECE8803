"""CDR study: PDR paired calibration + frozen Iris inference on the updated model.

Same frozen protocol as experiments/pdr_study.py (seeds 40-44, draw order, probes seed 2026,
Iris split 8803, calibrate() from pdr_phase_only.py). New: complex coupler base (--coupler v2),
passivity checks instead of unitarity when loss is present. PDR files are never written.
Behavioral evidence only. Assistant-assisted; follow course authorship/disclosure policy.

  python experiments/cdr_study.py --coupler ideal --out results/cdr_replica   # must equal PDR
  python experiments/cdr_study.py --coupler v2 --out results/cdr_study
"""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import argparse, csv, gzip, hashlib, importlib.metadata, json, platform, subprocess, sys, warnings

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.exceptions import ConvergenceWarning

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/"models"), str(ROOT/"experiments")]
from mesh import coupler, fourier4, relative_error, sanity_checks
from mesh_v2 import transfer_v2, max_singular_value
from pdr_phase_only import calibrate, matrix_diagnostics

SEEDS = [40, 41, 42, 43, 44]
SCENARIOS = ["nominal", "phase_only", "splitter_only", "thermal_only", "combined"]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def features(fields):
    return np.c_[fields.real.T, fields.imag.T]


def shift_split(C, delta):
    """Shift cross-coupled power fraction by delta at fixed excess loss and fixed phases.

    For an ideal coupler(0.5) this equals coupler(clip(0.5+delta)). For a complex 2x2
    (columns = inputs) each column keeps its total power and the phases of its through/cross
    elements; only the power split moves. delta is one value per physical coupler.
    """
    C = np.asarray(C, complex)
    if delta == 0:
        return C.copy()
    out = C.copy()
    for j in range(2):
        t, kappa = C[j, j], C[1-j, j]
        power = abs(t)**2 + abs(kappa)**2
        k = float(np.clip(abs(kappa)**2/power + delta, 0, 1))
        out[j, j] = np.sqrt(power*(1-k)) * (t/abs(t) if abs(t) > 0 else 1)
        out[1-j, j] = np.sqrt(power*k) * (kappa/abs(kappa) if abs(kappa) > 0 else 1j)
    return out


def build_couplers(base, deltas):
    return np.array([[shift_split(base, deltas[i, m]) for m in range(2)] for i in range(6)])


def train_frozen_readout(target, out):
    data = load_iris()
    indices = np.arange(len(data.target))
    train, remaining = train_test_split(indices, train_size=90, random_state=8803, stratify=data.target)
    val, test = train_test_split(remaining, test_size=30, random_state=8803, stratify=data.target[remaining])
    assert len(train) == 90 and len(val) == len(test) == 30
    scaler = StandardScaler().fit(data.data[train])
    scale = 1/float(np.max(np.linalg.norm(scaler.transform(data.data[train]), axis=1)))
    encoded = (scaler.transform(data.data)*scale).T.astype(complex)
    ideal_features = features(target @ encoded)
    best_model, best_validation, candidates = None, -1, []
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        for value in [0.01, 0.1, 1.0, 10.0, 100.0]:
            model = LogisticRegression(C=value, solver="lbfgs", max_iter=5000, tol=1e-9, random_state=8803)
            model.fit(ideal_features[train], data.target[train])
            correct = int(np.sum(model.predict(ideal_features[val]) == data.target[val]))
            candidates.append({"C": value, "validation_correct_of_30": correct})
            if correct > best_validation:
                best_validation, best_model = correct, model
    prediction = best_model.predict(ideal_features[test])
    meta = {"split_seed": 8803, "selected_C": float(best_model.C), "C_candidates": candidates,
            "ideal_test_correct": int(np.sum(prediction == data.target[test])),
            "common_amplitude_scale": scale, "test_indices": test.tolist()}
    np.savez(out/"frozen_inference_model.npz", coefficient=best_model.coef_, intercept=best_model.intercept_)
    return best_model, encoded[:, test], data.target[test].copy(), meta


THERMAL_LAYOUT = None   # set by --thermal layout; otherwise provisional index-neighbour model


def device_parameters(seed, scenario, thermal_override=None):
    rng = np.random.default_rng(seed)
    phase_draw = rng.normal(0, 0.10, 16)
    split_draw = rng.normal(0, 0.03, (6, 2))
    offsets = phase_draw if scenario in ("phase_only", "combined") else np.zeros(16)
    deltas = split_draw if scenario in ("splitter_only", "combined") else np.zeros((6, 2))
    if THERMAL_LAYOUT is not None:
        scale = 1.0 if scenario in ("thermal_only", "combined") else 0.0
        if thermal_override is not None:
            scale = thermal_override
        return deltas, offsets, scale*THERMAL_LAYOUT
    c = 0.02 if scenario in ("thermal_only", "combined") else 0.0
    if thermal_override is not None:
        c = thermal_override
    return deltas, offsets, c*(np.eye(16, k=1)+np.eye(16, k=-1))


BOUND_TOL = 1e-12  # rad; floating-point rounding at 0 or 2*pi only. Larger violations still raise.


def acquisition_service(base, deltas, offsets, thermal, log, clips):
    hidden = [np.array(x, copy=True) for x in (deltas, offsets, thermal)]
    couplers = build_couplers(base, hidden[0])
    state = {"controls": None, "matrix": None}

    def acquire(controls, vector, stage, probe_id, evaluation_id=None):
        commands = np.asarray(controls, float)
        x = np.asarray(vector, complex)
        if commands.shape != (16,) or x.shape != (4,):
            raise ValueError("Incorrect control/input shape")
        if np.any(commands < -BOUND_TOL) or np.any(commands > 2*np.pi+BOUND_TOL):
            raise ValueError("Out-of-bounds physical command; no modulo wrapping permitted")
        if np.any(commands < 0) or np.any(commands > 2*np.pi):
            clips.append({"acquisition_id": len(log)+1, "stage": stage,
                          "max_violation_rad": float(max(np.max(-commands), np.max(commands-2*np.pi)))})
            commands = np.clip(commands, 0, 2*np.pi)
        if state["controls"] is None or not np.array_equal(commands, state["controls"]):
            state["controls"] = commands.copy()
            state["matrix"] = transfer_v2(commands, couplers=couplers, offsets=hidden[1], thermal=hidden[2])
        y = state["matrix"] @ x
        log.append({"acquisition_id": len(log)+1, "stage": stage, "probe_id": probe_id,
                    "evaluation_id": evaluation_id, "controls_rad": commands.tolist(),
                    "input_real": x.real.tolist(), "input_imag": x.imag.tolist(),
                    "output_real": y.real.tolist(), "output_imag": y.imag.tolist(),
                    "noise": "none", "reference_phase_rad": 0.0, "repetition": 1})
        return y.copy()
    return acquire


def run_case(out, case_id, base, lossless, parameters, target, nominal, probes, model, inference_x, labels):
    path = out/"cases"/case_id
    path.mkdir(parents=True, exist_ok=True)
    log, clips = [], []
    acquire = acquisition_service(base, *parameters, log, clips)
    fit = calibrate(acquire, target, nominal)
    calibration_count = len(log)
    outputs = {}
    coef0, icpt0 = model.coef_.copy(), model.intercept_.copy()
    for name, controls in [("before", nominal), ("after", fit["best_controls"])]:
        outputs[name] = np.column_stack([acquire(controls, probes[:, j], "verification_"+name, j) for j in range(64)])
        outputs["inference_"+name] = np.column_stack([acquire(controls, inference_x[:, j], "inference_"+name, j) for j in range(30)])
    np.testing.assert_array_equal(coef0, model.coef_)
    np.testing.assert_array_equal(icpt0, model.intercept_)
    ideal_outputs = target @ probes
    predictions = {n: model.predict(features(outputs["inference_"+n])) for n in ["before", "after"]}
    counts = dict(Counter(r["stage"] for r in log))
    evaluations = dict(Counter(r["stage"] for r in fit["history"]))
    assert counts["baseline"] == 4 and counts["coordinate_scan"] == 1536
    assert counts["powell_refinement"] == 4*evaluations["powell_refinement"] <= 800
    assert evaluations["powell_refinement"] == int(fit["optimizer"].nfev)
    assert calibration_count == 4*len(fit["history"]) <= 2340
    assert counts["verification_before"] == counts["verification_after"] == 64
    assert counts["inference_before"] == counts["inference_after"] == 30
    assert len(log) == calibration_count+128+60 <= 2528
    assert all(r["acquisition_id"] == i+1 for i, r in enumerate(log))
    assert np.all(np.diff([r["best_error"] for r in fit["history"]]) <= 1e-14)
    for name, matrix in [("before", fit["baseline_matrix"]), ("after", fit["best_matrix"])]:
        np.testing.assert_allclose(outputs[name], matrix @ probes, atol=1e-12)
        assert max_singular_value(matrix) <= 1+1e-9, "passivity violated"
        if lossless:
            np.testing.assert_allclose(matrix.conj().T @ matrix, np.eye(4), atol=1e-12)
    result = {
        "measurement_case_id": case_id,
        "before": matrix_diagnostics(fit["baseline_matrix"], target),
        "after_scan": matrix_diagnostics(fit["after_scan_matrix"], target),
        "after": matrix_diagnostics(fit["best_matrix"], target),
        "held_out_error_before": relative_error(outputs["before"], ideal_outputs),
        "held_out_error_after": relative_error(outputs["after"], ideal_outputs),
        "inference_before_correct": int(np.sum(predictions["before"] == labels)),
        "inference_after_correct": int(np.sum(predictions["after"] == labels)),
        "inference_before_confusion": confusion_matrix(labels, predictions["before"], labels=[0, 1, 2]).tolist(),
        "inference_after_confusion": confusion_matrix(labels, predictions["after"], labels=[0, 1, 2]).tolist(),
        "stage_acquisition_counts": counts, "objective_evaluation_counts": evaluations,
        "calibration_acquisitions": calibration_count, "total_acquisitions": len(log),
        "bound_rounding_clips": clips,
        "optimizer_success": bool(fit["optimizer"].success),
        "optimizer_message": str(fit["optimizer"].message),
        "checks": "bounds, exact counts, unchanged classifier, fresh field agreement, passivity (+unitarity if lossless), monotone best error",
    }
    (path/"metrics.json").write_text(json.dumps(result, indent=2)+"\n")
    with gzip.open(path/"acquisitions.jsonl.gz", "wt") as stream:
        for r in log:
            stream.write(json.dumps(r, separators=(",", ":"))+"\n")
    (path/"objective_history.json").write_text(json.dumps(fit["history"], indent=2)+"\n")
    np.savez(path/"arrays.npz", split_deltas=parameters[0], offsets=parameters[1], thermal=parameters[2],
             base_coupler=base, nominal_controls=nominal, scanned_controls=fit["after_scan_controls"],
             calibrated_controls=fit["best_controls"], target=target, baseline_matrix=fit["baseline_matrix"],
             calibrated_matrix=fit["best_matrix"], probe_outputs_before=outputs["before"],
             probe_outputs_after=outputs["after"], predictions_before=predictions["before"],
             predictions_after=predictions["after"], test_labels=labels)
    print(f"{case_id}: field {100*result['held_out_error_before']:.2f}% -> {100*result['held_out_error_after']:.2f}%; "
          f"Iris {result['inference_before_correct']}/30 -> {result['inference_after_correct']}/30; "
          f"IL {result['before']['mean_insertion_loss_db']:.3f} dB; acq {len(log)}", flush=True)
    return result


def plots(out, tag, principal, sensitivity, ideal_correct):
    names = ["phase_only", "splitter_only", "thermal_only", "combined"]
    labels = ["Phase\nn=5", "Splitter\nn=5", "Thermal\nn=1", "Combined\nn=5"]
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    for fname, key, ylab, title, ylim in [
        ("optical_error_by_scenario.png", "held_out_error", "Raw held-out field error (%)", f"Paired calibration study ({tag})", None),
        ("inference_by_scenario.png", "inference", "Correct predictions out of 30", f"Frozen hybrid Iris classifier ({tag})", (0, 31))]:
        fig, ax = plt.subplots(figsize=(9, 4.7))
        if key == "inference":
            ax.axhline(ideal_correct, color="0.3", linestyle="--", label=f"Ideal: {ideal_correct}/30")
        for pos, name in enumerate(names):
            rows = list({r["measurement_case_id"]: r for r in principal if r["scenario"] == name}.values())
            for i, r in enumerate(rows):
                j = 0.035*(i-(len(rows)-1)/2)
                b, a = (100*r["held_out_error_before"], 100*r["held_out_error_after"]) if key == "held_out_error" else (r["inference_before_correct"], r["inference_after_correct"])
                ax.plot([pos-.13+j, pos+.13+j], [b, a], color="0.75", lw=.8, zorder=1)
                ax.scatter(pos-.13+j, b, color="#BA5D25", s=27, zorder=2)
                ax.scatter(pos+.13+j, a, color="#176B91", s=27, zorder=2)
        ax.scatter([], [], color="#BA5D25", label="Before"); ax.scatter([], [], color="#176B91", label="After")
        ax.set(xticks=np.arange(4), xticklabels=labels, ylabel=ylab, title=title)
        if ylim: ax.set_ylim(*ylim)
        ax.legend(); ax.grid(axis="y", alpha=.2)
        fig.text(.5, .01, "Behavioral model; assumed sigma_phi=0.10 rad, sigma_k=0.03, thermal per README; see README for scope",
                 ha="center", fontsize=8)
        fig.tight_layout(rect=[0, .045, 1, 1]); fig.savefig(out/fname, dpi=180); plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    layout = THERMAL_LAYOUT is not None
    c = [r["thermal_coefficient"] if layout else 100*r["thermal_coefficient"] for r in sensitivity]
    for name, color in [("before", "#BA5D25"), ("after", "#176B91")]:
        axes[0].plot(c, [100*r["held_out_error_"+name] for r in sensitivity], "o-", label=name.title(), color=color)
        axes[1].plot(c, [r["inference_"+name+"_correct"] for r in sensitivity], "o-", label=name.title(), color=color)
    axes[0].set(ylabel="Raw held-out field error (%)", title="Optical sensitivity")
    axes[1].axhline(ideal_correct, color="0.4", linestyle="--", label="Ideal")
    axes[1].set(ylabel="Correct out of 30", ylim=(0, 31), title="Inference sensitivity")
    for ax in axes:
        ax.set_xlabel("Multiple of layout thermal matrix" if layout else "Assumed neighbour coupling c (%)")
        ax.legend(); ax.grid(alpha=.2)
        if layout: ax.set_xscale("symlog", linthresh=1)
    fig.text(.5, .01, ("Seed 42 draws fixed; only the multiple of the layout thermal matrix varies" if layout else "Seed 42 draws fixed; only c varies; index-neighbour model, not extracted thermal coupling"), ha="center", fontsize=8)
    fig.tight_layout(rect=[0, .045, 1, 1]); fig.savefig(out/"thermal_sensitivity_seed42.png", dpi=180); plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coupler", choices=["ideal", "v2"], required=True)
    ap.add_argument("--dat", default="data/coupler/pai_coupler_sparams_v2.dat")
    ap.add_argument("--access-um", type=float, default=0.0, help="PLACEHOLDER until simulation settings are confirmed")
    ap.add_argument("--wl-um", type=float, default=1.55)
    ap.add_argument("--thermal", choices=["index", "layout"], default="index")
    ap.add_argument("--heaters", default="data/layout/heater_lines.csv")
    ap.add_argument("--heat-table", default="data/thermal/heater_crosstalk_vs_distance.csv")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = ROOT/args.out
    assert out.resolve() != (ROOT/"results/pdr_study").resolve(), "refusing to write into PDR results"
    out.mkdir(parents=True, exist_ok=True)

    global THERMAL_LAYOUT
    thermal_info = {"model": "index-neighbour c=0.02 (provisional, not layout-extracted)"}
    sweep = [0.0, 0.02, 0.05, 0.10]
    if args.thermal == "layout":
        import thermal_layout
        THERMAL_LAYOUT = thermal_layout.build(ROOT/args.heaters, ROOT/args.heat_table)
        off = THERMAL_LAYOUT-np.diag(np.diag(THERMAL_LAYOUT))
        thermal_info = {"model": "layout heater geometry + 2D finite-difference table (see models/thermal_layout.py)",
                        "heaters_csv": args.heaters, "heaters_sha256": sha(ROOT/args.heaters),
                        "table_csv": args.heat_table, "table_sha256": sha(ROOT/args.heat_table),
                        "max_offdiagonal": float(off.max()), "in_mzi_diagonal": float(THERMAL_LAYOUT[0, 0]),
                        "table_notes_received": False, "sweep": "multiples of the layout matrix"}
        sweep = [0.0, 1.0, 10.0, 100.0]
    coupler_info = {"source": "ideal i*sqrt(k), k=0.5"}
    if args.coupler == "ideal":
        base = coupler(0.5)
    else:
        from coupler_sparams import CouplerSParams
        datfile = ROOT/args.dat
        cs = CouplerSParams.from_lumerical_dat(str(datfile), access_um=args.access_um)
        base = cs.coupler_2x2(args.wl_um)
        coupler_info = {"source": args.dat, "sha256": sha(datfile), "wavelength_um": args.wl_um,
                        "access_um_placeholder": args.access_um, "split_ratio": cs.split_ratio(args.wl_um),
                        "base_coupler_real": base.real.tolist(), "base_coupler_imag": base.imag.tolist(),
                        "common_phase_removed": True, "report": cs.report(args.wl_um)}
    lossless = bool(np.allclose(base.conj().T @ base, np.eye(2), atol=1e-12))

    checks = sanity_checks(); target = fourier4()
    reference = ROOT/"results/initial_reference/arrays.npz"
    with np.load(reference) as d:
        nominal = d["ideal_controls"].copy()
    assert relative_error(transfer_v2(nominal), target) < 1e-9
    rng = np.random.default_rng(2026)
    probes = rng.normal(size=(4, 64))+1j*rng.normal(size=(4, 64))
    probes /= np.linalg.norm(probes, axis=0)
    model, inference_x, labels, meta = train_frozen_readout(target, out)
    pdr_model = ROOT/"results/pdr_study/frozen_inference_model.npz"
    if pdr_model.exists():
        with np.load(pdr_model) as d:
            np.testing.assert_array_equal(d["coefficient"], model.coef_)
            np.testing.assert_array_equal(d["intercept"], model.intercept_)
        meta["readout_identical_to_pdr_frozen_model"] = True
    cache, unique, principal, sensitivity = {}, [], [], []
    tag = args.coupler + ("_layout" if args.thermal == "layout" else "")

    def obtain(parameters, case_id):
        key = hashlib.sha256(b"".join(np.ascontiguousarray(p).tobytes() for p in parameters)).hexdigest()
        if key in cache:
            return cache[key], True
        r = run_case(out, case_id, base, lossless, parameters, target, nominal, probes, model, inference_x, labels)
        cache[key] = r; unique.append(r); return r, False

    for scenario in SCENARIOS:
        for seed in SEEDS:
            r, reused = obtain(device_parameters(seed, scenario), f"{tag}_{scenario}_seed{seed}")
            principal.append({"scenario": scenario, "declared_seed": seed, "reused_identical_device": reused, **r})
    for c in sweep:
        r, reused = obtain(device_parameters(42, "combined", c), f"{tag}_thermal_sensitivity_seed42_c{c:.2f}")
        sensitivity.append({"thermal_coefficient": c, "declared_seed": 42, "reused_identical_device": reused, **r})

    aggregate = {}
    for scenario in SCENARIOS:
        rows = [r for r in principal if r["scenario"] == scenario]
        ind = list({r["measurement_case_id"]: r for r in rows}.values())
        before = np.array([r["held_out_error_before"] for r in ind]); after = np.array([r["held_out_error_after"] for r in ind])
        stoch = scenario in ["phase_only", "splitter_only", "combined"]
        aggregate[scenario] = {
            "unique_devices": len(ind), "stochastic_ensemble": stoch,
            "before_raw_output_error": float(np.median(before)), "after_raw_output_error": float(np.median(after)),
            "before_min_max": [float(before.min()), float(before.max())], "after_min_max": [float(after.min()), float(after.max())],
            "after_iqr": np.quantile(after, [.25, .75]).tolist() if stoch else None,
            "unique_devices_below_5_percent": int(np.sum(after < .05)),
            "mean_insertion_loss_db_before": float(np.median([r["before"]["mean_insertion_loss_db"] for r in ind])),
            "inference_before_correct_counts": [r["inference_before_correct"] for r in ind],
            "inference_after_correct_counts": [r["inference_after_correct"] for r in ind],
        }
    summary = {
        "status": f"CDR behavioral study, coupler={args.coupler}; not device/PDK validation",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source_revision_at_run": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "source_sha256": {str(p.relative_to(ROOT)): sha(p) for p in [Path(__file__).resolve(), ROOT/"experiments/pdr_phase_only.py",
                          ROOT/"models/mesh.py", ROOT/"models/mesh_v2.py", reference]},
        "versions": {"python": platform.python_version(), **{n: importlib.metadata.version(n) for n in ["numpy", "scipy", "matplotlib", "scikit-learn"]}},
        "coupler": coupler_info, "thermal": thermal_info, "coupler_lossless": lossless, "sanity_checks": checks,
        "unique_principal_devices": len({r["measurement_case_id"] for r in principal}),
        "unique_devices_including_sensitivity": len(unique),
        "acquisitions_all_unique_cases": sum(r["total_acquisitions"] for r in unique),
        "bound_rounding_clip_acquisitions_total": sum(len(r["bound_rounding_clips"]) for r in unique),
        "bound_rounding_policy": "commands within 1e-12 rad of 0 or 2*pi (float rounding) are clipped and logged; larger violations raise",
        "optimizer_budget_exhaustion_count_unique": sum(not r["optimizer_success"] for r in unique),
        "inference": meta, "aggregate": aggregate, "principal_cases": principal, "thermal_sensitivity": sensitivity,
        "splitter_on_top_definition": "split draw shifts cross-coupled power fraction at fixed excess loss and fixed element phases (shift_split)",
        "assumptions_and_exclusions": [
            "single wavelength; no wavelength sweep", "no receiver noise/drift; stable coherent readout",
            ("thermal = layout geometry + 2D finite-difference table; table notes (BCs, power, oxide) not yet received; 2D lateral table also used for axial gaps"
             if args.thermal == "layout" else "thermal adjacency = provisional index-neighbour model, NOT layout-extracted"),
            "route/waveguide propagation loss and route phase NOT included",
            "coupler reflections (about -19 dB) and back-coupling NOT modelled",
            "common coupler phase removed (delay assumed absorbed in controls)" if args.coupler == "v2" else "ideal couplers",
            "one Fourier target; five fixed seeds; no yield claim"],
    }
    (out/"summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    with (out/"slide_summary.csv").open("w", newline="") as s:
        w = csv.writer(s)
        w.writerow(["scenario", "unique_devices", "before_field_error_percent", "after_field_error_percent",
                    "median_insertion_loss_db", "before_correct_of30", "after_correct_of30", "below5pct_count"])
        for n, a in aggregate.items():
            w.writerow([n, a["unique_devices"], 100*a["before_raw_output_error"], 100*a["after_raw_output_error"],
                        a["mean_insertion_loss_db_before"], a["inference_before_correct_counts"],
                        a["inference_after_correct_counts"], a["unique_devices_below_5_percent"]])
    pdr_summary = ROOT/"results/pdr_study/summary.json"
    if pdr_summary.exists():
        pdr = json.loads(pdr_summary.read_text())["aggregate"]
        with (out/"comparison_to_pdr.csv").open("w", newline="") as s:
            w = csv.writer(s)
            w.writerow(["scenario", "pdr_before_%", "pdr_after_%", "this_before_%", "this_after_%",
                        "pdr_after_correct", "this_after_correct"])
            for n in SCENARIOS:
                w.writerow([n, 100*pdr[n]["before_raw_output_error"], 100*pdr[n]["after_raw_output_error"],
                            100*aggregate[n]["before_raw_output_error"], 100*aggregate[n]["after_raw_output_error"],
                            pdr[n]["inference_after_correct_counts"], aggregate[n]["inference_after_correct_counts"]])
    plots(out, tag, principal, sensitivity, meta["ideal_test_correct"])
    print(json.dumps({"aggregate": aggregate, "unique_cases": len(unique), "total_acquisitions": summary["acquisitions_all_unique_cases"]}, indent=2))


if __name__ == "__main__":
    main()

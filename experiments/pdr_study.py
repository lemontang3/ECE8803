"""Declared PDR sensitivity + frozen Iris inference study.

Assistant-generated learning/reference work. No foundry, device-extracted,
noise, optical-loss, or physical thermal claims. Run from repo root:
  .venv-study/bin/python experiments/pdr_study.py
"""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import csv
import gzip
import hashlib
import importlib.metadata
import json
import platform
import subprocess
import sys
import warnings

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
from mesh import transfer, fourier4, relative_error, sanity_checks
from pdr_phase_only import calibrate, matrix_diagnostics

SEEDS = [40, 41, 42, 43, 44]
SCENARIOS = ["nominal", "phase_only", "splitter_only", "thermal_only", "combined"]
OUT = ROOT/"results/pdr_study"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def features(fields):
    return np.c_[fields.real.T, fields.imag.T]


def train_frozen_readout(target):
    data = load_iris()
    indices = np.arange(len(data.target))
    train, remaining = train_test_split(indices, train_size=90, random_state=8803,
                                        stratify=data.target)
    val, test = train_test_split(remaining, test_size=30, random_state=8803,
                               stratify=data.target[remaining])
    assert len(set(train) & set(val)) == len(set(train) & set(test)) == len(set(val) & set(test)) == 0
    assert len(train) == 90 and len(val) == len(test) == 30
    scaler = StandardScaler().fit(data.data[train])
    # One training-derived scale, never per-sample or per-device normalization.
    scale = 1/float(np.max(np.linalg.norm(scaler.transform(data.data[train]), axis=1)))
    encoded = (scaler.transform(data.data)*scale).T.astype(complex)
    ideal_features = features(target @ encoded)
    candidates, best_model, best_validation = [], None, -1
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        for value in [0.01, 0.1, 1.0, 10.0, 100.0]:
            model = LogisticRegression(C=value, solver="lbfgs", max_iter=5000,
                                       tol=1e-9, random_state=8803)
            model.fit(ideal_features[train], data.target[train])
            correct = int(np.sum(model.predict(ideal_features[val]) == data.target[val]))
            candidates.append({"C": value, "validation_correct_of_30": correct})
            if correct > best_validation:  # Fixed tie rule: first/smallest C.
                best_validation, best_model = correct, model
    prediction = best_model.predict(ideal_features[test])
    meta = {
        "dataset": "sklearn.datasets.load_iris", "samples": 150,
        "source": "https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_iris.html",
        "train_count": 90, "validation_count": 30, "test_count": 30,
        "split_seed": 8803, "train_indices": train.tolist(),
        "validation_indices": val.tolist(), "test_indices": test.tolist(),
        "train_only_preprocessing_mean": scaler.mean_.tolist(),
        "train_only_preprocessing_scale": scaler.scale_.tolist(),
        "common_amplitude_scale": scale,
        "max_encoded_norm": {name: float(np.max(np.linalg.norm(encoded[:, idx], axis=0)))
                             for name, idx in [("train", train), ("validation", val), ("test", test)]},
        "encoder_assumption": "complex fields encode signed real standardized features; no clipping/saturation",
        "C_candidates": candidates, "selected_C": float(best_model.C),
        "selection_rule": "highest validation correct count; smallest C wins tie; no test-label selection",
        "feature_map": "[Re(Fourier4 x), Im(Fourier4 x)]",
        "ideal_test_correct": int(np.sum(prediction == data.target[test])),
        "ideal_test_accuracy": float(np.mean(prediction == data.target[test])),
        "ideal_confusion_matrix": confusion_matrix(data.target[test], prediction, labels=[0,1,2]).tolist(),
        "class_names": data.target_names.tolist(),
        "limitations": "fixed invertible photonic transform and digital classifier; no acceleration or learned-optical-weight claim",
    }
    np.savez(OUT/"frozen_inference_model.npz", coefficient=best_model.coef_,
             intercept=best_model.intercept_, classes=best_model.classes_,
             preprocessing_mean=scaler.mean_, preprocessing_scale=scaler.scale_,
             common_amplitude_scale=scale, train_indices=train, val_indices=val,
             test_indices=test, encoded_inputs=encoded, labels=data.target,
             ideal_test_prediction=prediction)
    return best_model, encoded[:, test], data.target[test].copy(), meta


def device_parameters(seed, scenario, thermal_override=None):
    # Draw once in the same order, regardless of the selected scenario.
    rng = np.random.default_rng(seed)
    phase_draw = rng.normal(0, 0.10, 16)
    split_draw = rng.normal(0, 0.03, (6, 2))
    offsets = phase_draw if scenario in ("phase_only", "combined") else np.zeros(16)
    ratios = np.clip(0.5+split_draw, 0, 1) if scenario in ("splitter_only", "combined") else np.full((6,2), 0.5)
    c = 0.02 if scenario in ("thermal_only", "combined") else 0.0
    if thermal_override is not None:
        c = thermal_override
    thermal = c*(np.eye(16, k=1)+np.eye(16, k=-1))
    return ratios, offsets, thermal


def acquisition_service(ratios, offsets, thermal, log):
    # Hidden truth stays in this simulation closure, not in calibrate().
    hidden = [np.array(item, copy=True) for item in (ratios, offsets, thermal)]
    cached_controls, cached_matrix = None, None

    def acquire(controls, vector, stage, probe_id, evaluation_id=None):
        nonlocal cached_controls, cached_matrix
        commands = np.asarray(controls, float)
        x = np.asarray(vector, complex)
        if commands.shape != (16,) or x.shape != (4,):
            raise ValueError("Incorrect control/input shape")
        if np.any(commands < 0) or np.any(commands > 2*np.pi):
            raise ValueError("Out-of-bounds physical command; no modulo wrapping permitted")
        # Cache the static simulator response at a command, not prior observations.
        # Every input application still produces and logs its own output.
        if cached_controls is None or not np.array_equal(commands, cached_controls):
            cached_controls = commands.copy()
            cached_matrix = transfer(commands, ratios=hidden[0], offsets=hidden[1], thermal=hidden[2])
        y = cached_matrix @ x
        log.append({"acquisition_id": len(log)+1, "stage": stage,
                    "probe_id": probe_id, "evaluation_id": evaluation_id,
                    "controls_rad": commands.tolist(),
                    "input_real": x.real.tolist(), "input_imag": x.imag.tolist(),
                    "output_real": y.real.tolist(), "output_imag": y.imag.tolist(),
                    "noise": "none", "reference_phase_rad": 0.0, "repetition": 1})
        return y.copy()
    return acquire


def run_case(case_id, parameters, target, nominal, probes, model, inference_x, labels):
    path = OUT/"cases"/case_id
    path.mkdir(parents=True, exist_ok=True)
    log = []
    acquire = acquisition_service(*parameters, log)
    fit = calibrate(acquire, target, nominal)
    calibration_count = len(log)
    outputs = {}
    coefficients_before = model.coef_.copy()
    intercept_before = model.intercept_.copy()
    for name, controls in [("before", nominal), ("after", fit["best_controls"])]:
        outputs[name] = np.column_stack([acquire(controls, probes[:,j], "verification_"+name, j)
                                        for j in range(64)])
        outputs["inference_"+name] = np.column_stack([
            acquire(controls, inference_x[:,j], "inference_"+name, j) for j in range(30)])
    np.testing.assert_array_equal(coefficients_before, model.coef_)
    np.testing.assert_array_equal(intercept_before, model.intercept_)
    ideal_outputs = target @ probes
    predictions = {name: model.predict(features(outputs["inference_"+name])) for name in ["before", "after"]}
    counts = dict(Counter(row["stage"] for row in log))
    evaluations = dict(Counter(row["stage"] for row in fit["history"]))
    assert counts["baseline"] == 4 and counts["coordinate_scan"] == 1536
    assert counts["powell_refinement"] == 4*evaluations["powell_refinement"] <= 800
    assert evaluations["powell_refinement"] == int(fit["optimizer"].nfev)
    assert calibration_count == 4*len(fit["history"]) <= 2340
    assert counts["verification_before"] == counts["verification_after"] == 64
    assert counts["inference_before"] == counts["inference_after"] == 30
    assert len(log) == calibration_count+128+60 <= 2528
    assert all(row["acquisition_id"] == index+1 for index,row in enumerate(log))
    assert np.all(np.diff([row["best_error"] for row in fit["history"]]) <= 1e-14)
    for name, matrix in [("before", fit["baseline_matrix"]), ("after", fit["best_matrix"])]:
        np.testing.assert_allclose(outputs[name], matrix @ probes, atol=1e-12)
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
        "inference_before_confusion": confusion_matrix(labels,predictions["before"],labels=[0,1,2]).tolist(),
        "inference_after_confusion": confusion_matrix(labels,predictions["after"],labels=[0,1,2]).tolist(),
        "stage_acquisition_counts": counts, "objective_evaluation_counts": evaluations,
        "calibration_acquisitions": calibration_count, "verification_acquisitions": 128,
        "inference_acquisitions": 60, "total_acquisitions": len(log),
        "optimizer_success": bool(fit["optimizer"].success),
        "optimizer_message": str(fit["optimizer"].message),
        "checks": "bounds, exact acquisition counts, unchanged classifier, fresh field agreement, unitary matrices, monotone best observed error passed",
    }
    (path/"metrics.json").write_text(json.dumps(result,indent=2)+"\n")
    with gzip.open(path/"acquisitions.jsonl.gz","wt") as stream:
        for row in log:
            stream.write(json.dumps(row,separators=(",",":"))+"\n")
    (path/"objective_history.json").write_text(json.dumps(fit["history"],indent=2)+"\n")
    np.savez(path/"arrays.npz", ratios=parameters[0], offsets=parameters[1], thermal=parameters[2],
             nominal_controls=nominal, scanned_controls=fit["after_scan_controls"],
             calibrated_controls=fit["best_controls"], target=target,
             baseline_matrix=fit["baseline_matrix"], calibrated_matrix=fit["best_matrix"],
             probe_inputs=probes, probe_outputs_before=outputs["before"], probe_outputs_after=outputs["after"],
             inference_inputs=inference_x, inference_outputs_before=outputs["inference_before"],
             inference_outputs_after=outputs["inference_after"], test_labels=labels,
             predictions_before=predictions["before"], predictions_after=predictions["after"])
    print(f"{case_id}: field {100*result['held_out_error_before']:.2f}% -> {100*result['held_out_error_after']:.2f}%; Iris {result['inference_before_correct']}/30 -> {result['inference_after_correct']}/30; acquisitions {len(log)}",flush=True)
    return result


def plots(principal, sensitivity, aggregate, ideal_correct):
    names = ["phase_only","splitter_only","thermal_only","combined"]
    labels = ["Phase\nn=5", "Splitter\nn=5", "Thermal\n1 unique device", "Combined\nn=5"]
    plt.rcParams.update({"font.size": 10,"axes.spines.top":False,"axes.spines.right":False})
    fig,ax=plt.subplots(figsize=(9,4.7))
    for position,(name,label) in enumerate(zip(names,labels)):
        rows=list({r["measurement_case_id"]:r for r in principal if r["scenario"]==name}.values())
        for index,row in enumerate(rows):
            jitter=0.035*(index-(len(rows)-1)/2)
            ax.plot([position-.13+jitter,position+.13+jitter],
                    [100*row["held_out_error_before"],100*row["held_out_error_after"]],color="0.75",linewidth=.8,zorder=1)
            ax.scatter(position-.13+jitter,100*row["held_out_error_before"],color="#BA5D25",s=27,zorder=2)
            ax.scatter(position+.13+jitter,100*row["held_out_error_after"],color="#176B91",s=27,zorder=2)
    ax.scatter([],[],color="#BA5D25",label="Before");ax.scatter([],[],color="#176B91",label="After")
    ax.set(xticks=np.arange(4),xticklabels=labels,ylabel="Raw held-out field error (%)",
           title="Paired calibration study: fixed Fourier target")
    ax.legend();ax.grid(axis="y",alpha=.2)
    fig.text(.5,.01,"Assumed σφ=0.10 rad, σk=0.03, c=0.02 · lossless/noiseless behavioral model",ha="center",fontsize=8)
    fig.tight_layout(rect=[0,.045,1,1]);fig.savefig(OUT/"optical_error_by_scenario.png",dpi=180);plt.close(fig)

    fig,ax=plt.subplots(figsize=(9,4.7))
    ax.axhline(ideal_correct,color="0.3",linestyle="--",label=f"Ideal: {ideal_correct}/30")
    for position,name in enumerate(names):
        rows=list({r["measurement_case_id"]:r for r in principal if r["scenario"]==name}.values())
        for index,row in enumerate(rows):
            jitter=.035*(index-(len(rows)-1)/2)
            ax.plot([position-.13+jitter,position+.13+jitter],
                    [row["inference_before_correct"],row["inference_after_correct"]],color="0.75",linewidth=.8,zorder=1)
            ax.scatter(position-.13+jitter,row["inference_before_correct"],color="#BA5D25",s=30,zorder=2)
            ax.scatter(position+.13+jitter,row["inference_after_correct"],color="#176B91",s=30,zorder=2)
    ax.scatter([],[],color="#BA5D25",label="Before");ax.scatter([],[],color="#176B91",label="After")
    ax.set(xticks=np.arange(4),xticklabels=labels,ylim=(0,31),ylabel="Correct predictions out of 30 test samples",
           title="Frozen hybrid Iris classifier: paired device comparison")
    ax.legend(loc="lower left");ax.grid(axis="y",alpha=.2)
    fig.text(.5,.01,"90/30/30 fixed split · train-only preprocessing/readout · no retraining after calibration",ha="center",fontsize=8)
    fig.tight_layout(rect=[0,.045,1,1]);fig.savefig(OUT/"inference_by_scenario.png",dpi=180);plt.close(fig)

    fig,axes=plt.subplots(1,2,figsize=(10,4.6))
    c=[100*r["thermal_coefficient"] for r in sensitivity]
    for name,color in [("before","#BA5D25"),("after","#176B91")]:
        axes[0].plot(c,[100*r["held_out_error_"+name] for r in sensitivity],"o-",label=name.title(),color=color)
        axes[1].plot(c,[r["inference_"+name+"_correct"] for r in sensitivity],"o-",label=name.title(),color=color)
    axes[0].set(ylabel="Raw held-out field error (%)",title="Optical sensitivity")
    axes[1].axhline(ideal_correct,color="0.4",linestyle="--",label="Ideal")
    axes[1].set(ylabel="Correct test predictions out of 30",ylim=(0,31),title="Inference sensitivity")
    for ax in axes:ax.set_xlabel("Assumed neighbor coupling c (%)");ax.legend();ax.grid(alpha=.2)
    fig.text(.5,.01,"Seed42 phase/split errors fixed; only c varies · index-neighbor model, not physical thermal extraction",ha="center",fontsize=8)
    fig.tight_layout(rect=[0,.045,1,1]);fig.savefig(OUT/"thermal_sensitivity_seed42.png",dpi=180);plt.close(fig)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    checks=sanity_checks();target=fourier4()
    reference=ROOT/"results/initial_reference/arrays.npz"
    with np.load(reference) as data:nominal=data["ideal_controls"].copy()
    assert relative_error(transfer(nominal),target)<1e-9
    rng=np.random.default_rng(2026)
    probes=rng.normal(size=(4,64))+1j*rng.normal(size=(4,64))
    probes/=np.linalg.norm(probes,axis=0)
    model,inference_x,labels,inference_meta=train_frozen_readout(target)
    (OUT/"inference_protocol.json").write_text(json.dumps(inference_meta,indent=2)+"\n")
    original_coefficient=model.coef_.copy();original_intercept=model.intercept_.copy()
    cache={};unique=[];principal=[];sensitivity=[]

    def obtain(parameters,case_id):
        key=hashlib.sha256(b"".join(np.ascontiguousarray(p).tobytes() for p in parameters)).hexdigest()
        if key in cache:return cache[key],True
        result=run_case(case_id,parameters,target,nominal,probes,model,inference_x,labels)
        cache[key]=result;unique.append(result);return result,False

    for scenario in SCENARIOS:
        for seed in SEEDS:
            parameters=device_parameters(seed,scenario)
            result,reused=obtain(parameters,f"{scenario}_seed{seed}")
            principal.append({"scenario":scenario,"declared_seed":seed,"reused_identical_device":reused,**result})
    for c in [0.0,0.02,0.05,0.10]:
        result,reused=obtain(device_parameters(42,"combined",c),f"thermal_sensitivity_seed42_c{c:.2f}")
        sensitivity.append({"thermal_coefficient":c,"declared_seed":42,"reused_identical_device":reused,**result})
    np.testing.assert_array_equal(original_coefficient,model.coef_)
    np.testing.assert_array_equal(original_intercept,model.intercept_)
    aggregate={}
    for scenario in SCENARIOS:
        rows=[r for r in principal if r["scenario"]==scenario]
        independent=list({r["measurement_case_id"]:r for r in rows}.values())
        before=np.array([r["held_out_error_before"] for r in independent])
        after=np.array([r["held_out_error_after"] for r in independent])
        stochastic=scenario in ["phase_only","splitter_only","combined"]
        aggregate[scenario]={
            "declared_seed_rows":len(rows),"unique_devices":len(independent),"stochastic_ensemble":stochastic,
            "reported_statistic":"median of five fixed device seeds" if stochastic else "single deterministic device",
            "before_raw_output_error":float(np.median(before)),"after_raw_output_error":float(np.median(after)),
            "before_min_max": [float(before.min()),float(before.max())],
            "after_min_max": [float(after.min()),float(after.max())],
            "after_iqr":np.quantile(after,[.25,.75]).tolist() if stochastic else None,
            "ratio_of_median_errors":float(np.median(before)/np.median(after)) if stochastic and np.median(after)>1e-12 else None,
            "unique_devices_below_5_percent":int(np.sum(after<.05)),
            "inference_before_correct_counts":[r["inference_before_correct"] for r in independent],
            "inference_after_correct_counts":[r["inference_after_correct"] for r in independent],
            "inference_improved_count":sum(r["inference_after_correct"]>r["inference_before_correct"] for r in independent),
            "inference_unchanged_count":sum(r["inference_after_correct"]==r["inference_before_correct"] for r in independent),
            "inference_worsened_count":sum(r["inference_after_correct"]<r["inference_before_correct"] for r in independent),
        }
    summary={
        "status":"declared preliminary behavioral PDR study; not device/PDK validation",
        "generated_utc":datetime.now(timezone.utc).isoformat(),
        "source_revision_at_run":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
        "source_sha256":{str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__).resolve(),ROOT/"experiments/pdr_phase_only.py",ROOT/"models/mesh.py",reference]},
        "versions":{"python":platform.python_version(),**{n:importlib.metadata.version(n) for n in ["numpy","scipy","matplotlib","scikit-learn"]}},
        "seeds":SEEDS,"principal_scenarios":SCENARIOS,"principal_seed_rows":len(principal),
        "unique_principal_devices":len({r["measurement_case_id"] for r in principal}),
        "unique_devices_including_sensitivity":len(unique),
        "reuse_policy":"byte-identical ratios/offsets/thermal matrices with the same target, controls and frozen classifier reuse one actual run; aliases do not add independent evidence or acquisitions",
        "target":"fixed normalized four-point Fourier transform", "ideal_programming_error":relative_error(transfer(nominal),target),
        "scenario_parameters":{"sigma_phase_rad":.10,"sigma_split_power_fraction":.03,"thermal_c":.02,
                               "draw_order":"16 Gaussian phase draws then12 Gaussian splitter draws per seed; same draws used across scenarios",
                               "thermal_adjacency":"symmetric neighboring control indices; provisional, not extracted geometry"},
        "calibration_protocol":"16 controls ×24 coordinate candidates, then bounded Powell max200 evaluations; best measured setting retained",
        "single_case_budget":{"baseline":4,"coordinate_scan":1536,"refinement_max":800,"verification":128,"inference_test":60,"max_total":2528},
        "acquisitions_all_unique_cases":sum(r["total_acquisitions"] for r in unique),
        "sanity_checks":checks,"case_checks":"all unique cases passed exact counters, bounded commands, field-map agreement, unitary response, frozen classifier and monotone retained-error assertions",
        "assumptions":["lossless/noiseless stable coherent model","continuous self-phase commands0..2pi",
                       "four parallel coherent receiver channels","no receiver saturation or encoder clipping",
                       "assumed fabrication/thermal sensitivities; no process statistics","one Fourier target only"],
        "inference":inference_meta,"aggregate":aggregate,"principal_cases":principal,
        "thermal_sensitivity":sensitivity,
        "thermal_sensitivity_interpretation":"seed42 phase/split draws held fixed; only c changes; c=.02 reuses exact combined42 case",
        "optimizer_budget_exhaustion_count_unique":sum(not r["optimizer_success"] for r in unique),
        "authorship":"assistant-generated learning/reference work; team must follow course authorship/disclosure rules",
    }
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    with (OUT/"slide_summary.csv").open("w",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["scenario","unique_devices","statistic","before_field_error_percent","after_field_error_percent","before_correct_of30","after_correct_of30","below5pct_count"])
        for name,a in aggregate.items():
            writer.writerow([name,a["unique_devices"],a["reported_statistic"],100*a["before_raw_output_error"],100*a["after_raw_output_error"],
                             str(a["inference_before_correct_counts"]),str(a["inference_after_correct_counts"]),a["unique_devices_below_5_percent"]])
    plots(principal,sensitivity,aggregate,inference_meta["ideal_test_correct"])
    rows="\n".join(f"| {name} | {a['unique_devices']} | {100*a['before_raw_output_error']:.2f}% | {100*a['after_raw_output_error']:.2f}% | {a['inference_before_correct_counts']} | {a['inference_after_correct_counts']} |" for name,a in aggregate.items())
    readme=f'''# Declared PDR sensitivity and frozen-inference study

Generated by `experiments/pdr_study.py`. **Behavioral evidence only**, with assumed error distributions, no optical loss, no receiver noise/drift, and no physically extracted thermal model. Assistant-generated learning/reference material; follow course authorship/disclosure requirements for submitted work.

## Reproduce

Create a separate Python3.12 environment, install `requirements-study.txt`, and run `.venv-study/bin/python experiments/pdr_study.py` from the repository root. This uses the existing analytical model and the already declared two-stage procedure in `experiments/pdr_phase_only.py`; it preserves previous experiment files. Exact versions, source/input hashes and any later documentation corrections are recorded in `summary.json`.

## Declared experiment, not selected successful runs

Five seed rows40–44 were prespecified for nominal, phase-only, splitter-only, thermal-only and combined conditions. Each seed draws16 phase offsets (Gaussian σ0.10rad), then12 splitter offsets (Gaussian σ0.03 absolute power fraction, clipped to[0,1]); the same draws are reused across conditions. Thermal coupling is symmetric nearest-index c0.02. These are sensitivity assumptions, not foundry spreads.

Nominal and thermal-only devices have no active random parameter, so their five seed rows are exact duplicates: each contributes **one unique deterministic device**, not an n=5 ensemble. Identical devices reuse an actual run, with explicit `measurement_case_id` aliases. There are {summary['unique_principal_devices']} unique principal devices and {len(unique)} unique devices including the thermal sensitivity cases. No failed or unchanged inference result is removed.

For thermal sensitivity, phase/split errors from seed 42 stay fixed while c takes0,0.02,0.05,0.10. Only the exactly matching c0.02 combined case is reused. This isolates changes in the assumed coupling coefficient for that fixed imperfect device, not temperature or real heater spacing.

## Measurement and calibration

The optimizer sees terminal observations through one service, never true device parameters. Each acquisition applies one input vector and reads four complex outputs. Baseline4 +16×24×4 coordinate-scan probes + at most200×4 Powell probes gives at most2340 calibration acquisitions. Both64-input held-out conditions are freshly observed (128 more), and both30-example inference conditions add60. Maximum total per unique case is2528. All actual counts are asserted against the per-case log.

The static simulator may cache its deterministic matrix at an unchanged control setting; it still applies and logs every fresh input. This is not receiver hardware or an independence claim under noise. Ideal reference calculations and offline classifier training are not hardware acquisitions. All commands remain bounded0…2π with no modulo wrap during calibration. The best measured setting is retained, and optimizer termination is reported without assuming convergence.

## Frozen Iris inference protocol

The official sklearn Iris data has150 samples/four features/three classes. A persisted stratified90/30/30 train/validation/test split uses seed8803. Standardization and one common amplitude scale are fitted using training data only. Negative real features are encoded as signed coherent fields; no saturation is modeled. The scale caps training-vector norm at1, but no test-derived rescaling or per-sample normalization occurs; maximum norms are recorded.

The fixed Fourier transform produces8 real digital features: real and imaginary outputs. A logistic readout is trained once per candidate C in[.01,.1,1,10,100]; validation accuracy selects C with a fixed smallest-C tie rule. Preprocessing, Fourier target, and chosen weights then remain frozen for every device. Optical calibration never sees class labels. This is a hybrid fixed-transform calibration demonstration, not a trained optical neural network or a speed/energy advantage. Dataset: https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_iris.html

Selected C={inference_meta['selected_C']}; ideal test result **{inference_meta['ideal_test_correct']}/30**. A single example changes accuracy by3.33 percentage points. Per-case confusion matrices, predictions and raw optical data are retained.

## Results

Field errors below are medians only for the three stochastic n=5 scenarios; nominal and thermal rows are single-device results. Correct-count lists preserve seed order and count unique devices only.

| Scenario | Unique devices | Before raw field error | After raw field error | Before correct/30 | After correct/30 |
|---|---:|---:|---:|---|---|
{rows}

Raw coherent error is primary. Common-phase-aligned diagnostics and unity throughput are reported separately; unity transmission follows from the assumed lossless model and is not a physical insertion-loss result. The provisional <5% raw output-error criterion is scoped to the frozen phase-only benchmark: one Fourier target, Gaussian phase-offset σ=0.10 rad, balanced couplers, no thermal coupling/loss/noise, continuous bounded controls and stable coherent readout. Its five-device median is {100*aggregate['phase_only']['after_raw_output_error']:.2f}%, so the median does not meet that objective. Below-5% counts for splitter, thermal and combined conditions are descriptive only; no broader pass criterion has been established. With five stochastic devices and one target, no process yield or broad robustness conclusion is supported.

All {len(unique)} unique cases passed count/bounds/field-agreement/unitarity/frozen-model checks. Optimizer budget/termination limitations apply: {summary['optimizer_budget_exhaustion_count_unique']} unique runs did not report optimizer success. Inference may remain unchanged or worsen despite lower optical error; those cases are retained in `summary.json`.

## Files

- `summary.json`: stable full summary for the presentation, with case aliases, assumptions and exact metrics.
- `slide_summary.csv`: compact main-slide table.
- `inference_protocol.json` and `frozen_inference_model.npz`: split, preprocessing, selected weights and predictions.
- `cases/<id>/metrics.json`, `arrays.npz`, `objective_history.json`, `acquisitions.jsonl.gz`: complete per-run evidence. Hidden truth is saved for reproducibility, never passed into calibration.

![Paired optical results](optical_error_by_scenario.png)
![Frozen inference results](inference_by_scenario.png)
![Fixed-device thermal sensitivity](thermal_sensitivity_seed42.png)
'''
    replacements={"Python3.12":"Python 3.12","rows40":"rows 40","draws16":"draws 16","σ0.10rad":"σ 0.10 rad","then12":"then 12","σ0.03":"σ 0.03","to[0,1]":"to [0,1]","c0.02":"c=0.02","takes0":"takes 0","Baseline4":"Baseline 4","+16×24×4":"+ 16×24×4","most200×4":"most 200×4","most2340":"most 2,340","Both64":"Both 64","both30":"both 30","add60":"add 60","is2528":"is 2,528","bounded0":"bounded 0","has150":"has 150","stratified90":"stratified 90","seed8803":"seed 8803","at1":"at 1","produces8":"produces 8","in[.01":"in [.01","by3.33":"by 3.33"}
    for old,new in replacements.items():readme=readme.replace(old,new)
    (OUT/"README.md").write_text(readme)
    print(json.dumps({"aggregate":aggregate,"ideal_inference_correct":inference_meta["ideal_test_correct"],
                      "unique_cases":len(unique),"total_acquisitions":summary["acquisitions_all_unique_cases"]},indent=2),flush=True)


if __name__=="__main__":
    main()

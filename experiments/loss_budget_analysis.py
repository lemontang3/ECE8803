"""Post-hoc analysis of saved CDR cases: transmission-normalised error and per-path loss.

Declared AFTER seeing the first v2 results (decision: report loss separately in a loss budget).
Raw coherent error stays the frozen primary metric; the normalised error is a secondary metric.
Normalisation: T / sqrt(eta), eta = ||T||_F^2 / 4 (mean basis-input power transmission, the same
eta the study already reports). No fitted gain. Uses saved matrices/outputs only; no re-run.
  python experiments/loss_budget_analysis.py results/cdr_study results/cdr_study_layout
"""
import sys, glob, json, csv
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"models"))
from mesh import fourier4, relative_error

target = fourier4()


def analyse(folder):
    rows = []
    for f in sorted(glob.glob(str(ROOT/folder/"cases/*/arrays.npz"))):
        d = np.load(f)
        cid = Path(f).parent.name
        probes_ideal = target @ np.load(ROOT/"results/initial_reference/arrays.npz")["test_inputs"] if False else None
        out = {"case": cid}
        for tag, matrix, probes in [("before", d["baseline_matrix"], d["probe_outputs_before"]),
                                    ("after", d["calibrated_matrix"], d["probe_outputs_after"])]:
            eta = float(np.linalg.norm(matrix, "fro")**2/4)
            out[f"eta_{tag}"] = eta
            out[f"il_db_{tag}"] = float(-10*np.log10(eta))
            out[f"matrix_raw_{tag}"] = relative_error(matrix, target)
            out[f"matrix_norm_{tag}"] = relative_error(matrix/np.sqrt(eta), target)
            col = np.sum(abs(matrix)**2, axis=0); row = np.sum(abs(matrix)**2, axis=1)
            out[f"input_il_db_{tag}"] = (-10*np.log10(col)).tolist()
            out[f"output_il_db_{tag}"] = (-10*np.log10(row)).tolist()
        rows.append(out)
    return rows


if __name__ == "__main__":
    for folder in sys.argv[1:]:
        rows = analyse(folder)
        with open(ROOT/folder/"loss_budget.csv", "w", newline="") as s:
            w = csv.writer(s)
            w.writerow(["case", "mean_il_db_after", "matrix_raw_before", "matrix_raw_after", "matrix_norm_before",
                        "matrix_norm_after", "min_input_il_db_after", "max_input_il_db_after"])
            for r in rows:
                w.writerow([r["case"], r["il_db_after"], r["matrix_raw_before"], r["matrix_raw_after"],
                            r["matrix_norm_before"], r["matrix_norm_after"],
                            min(r["input_il_db_after"]), max(r["input_il_db_after"])])
        a = np.array([[r["matrix_raw_after"], r["matrix_norm_after"], r["il_db_after"]] for r in rows])
        print(f"{folder}: {len(rows)} cases | median raw-after {100*np.median(a[:,0]):.2f}% | "
              f"median normalised-after {100*np.median(a[:,1]):.2f}% (max {100*a[:,1].max():.2f}%) | median mean IL {np.median(a[:,2]):.3f} dB")

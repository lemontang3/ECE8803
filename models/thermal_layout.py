"""Thermal coupling matrix from heater geometry (layout) and the 2D finite-difference table.

C[i, j] = induced phase on element i per radian commanded on heater j (mesh.py convention:
actual = offsets + u + C u). Off-diagonal terms: ratio(d) at the distance between heater lines
(dy, plus axial gap if x-ranges do not overlap). Diagonal: heater j also heats the passive arm of
its own MZI 30.0 um away, which reduces the differential phase: C[j, j] = -ratio(30 um) for the 12
in-MZI heaters (output phase heaters have no passive arm in this model: diagonal 0).
Assumptions (open): the table is a 2D lateral cross-section used for all pairs; the axial gap
between series heaters uses the same table (3D effects not modelled); table notes not yet received.
"""
import csv
from pathlib import Path
import numpy as np

PASSIVE_ARM_UM = 30.0


def load_table(path):
    d, r = [], []
    with open(path) as f:
        for row in csv.DictReader(f):
            d.append(float(row["lateral_distance_um"])); r.append(float(row["ratio_to_heated_wg"]))
    return np.array(d), np.array(r)


def ratio_at(dist, table):
    d, r = table
    if dist > d[-1]:
        return 0.0
    return float(np.exp(np.interp(dist, d, np.log(r))))   # log-linear interpolation


def build(heaters_csv, table_csv):
    table = load_table(table_csv)
    H = []
    with open(heaters_csv) as f:
        for row in csv.DictReader(f):
            H.append((int(row["control_index"]), row["element"], float(row["x0_um"]), float(row["x1_um"]), float(row["y_um"])))
    H.sort()
    C = np.zeros((16, 16))
    for i, ei, xi0, xi1, yi in H:
        for j, ej, xj0, xj1, yj in H:
            if i == j:
                continue
            gap = max(0.0, xj0-xi1, xi0-xj1)
            C[i, j] = ratio_at(float(np.hypot(abs(yi-yj), gap)), table)
    for i, e, *_ in H:
        if e.startswith("mzi_"):
            C[i, i] = -ratio_at(PASSIVE_ARM_UM, table)
    return C

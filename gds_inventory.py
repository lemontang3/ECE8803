#!/usr/bin/env python3
"""
gds_inventory.py -- dependency-free GDSII inventory (pure Python, no installs needed).

Usage:   python gds_inventory.py  path/to/layout.gds  [--texts]

Prints: file hash, units, every cell (own polygons, sub-cell references),
top cell(s), top-cell bounding box and size in um, polygon count and summed
polygon area per layer/datatype for the whole flattened design, and (with
--texts) text labels such as port names.

This is an INVENTORY, not a DRC. Areas are sums of polygon areas (overlaps are
not merged). It reads the file only; it never modifies it.
"""
import struct, sys, hashlib, math
from collections import defaultdict


def real8(b):
    sign = -1.0 if b[0] & 0x80 else 1.0
    exp = (b[0] & 0x7F) - 64
    mant = int.from_bytes(b[1:8], "big") / float(1 << 56)
    return sign * mant * (16.0 ** exp)


def records(data):
    i, n = 0, len(data)
    while i + 4 <= n:
        length, rtype, _dt = struct.unpack(">HBB", data[i:i + 4])
        if length < 4:
            break
        yield rtype, data[i + 4:i + length]
        i += length


def s(p):
    return p.rstrip(b"\0").decode("ascii", "replace")


def parse(path):
    data = open(path, "rb").read()
    lib = {"name": "", "user": 1e-3, "m": 1e-9, "cells": {}}
    cell = el = None
    for rt, p in records(data):
        if rt == 2:
            lib["name"] = s(p)
        elif rt == 3:
            lib["user"], lib["m"] = real8(p[:8]), real8(p[8:16])
        elif rt == 5:
            cell = {"name": None, "polys": [], "paths": [], "refs": [], "texts": []}
        elif rt == 6 and cell is not None:
            cell["name"] = s(p)
            lib["cells"][cell["name"]] = cell
        elif rt in (8, 9, 10, 11, 12, 45):
            el = {"t": rt, "layer": 0, "dt": 0, "xy": [], "sname": None, "strans": 0,
                  "mag": 1.0, "angle": 0.0, "colrow": (1, 1), "string": "", "width": 0}
        elif rt == 17 and el is not None and cell is not None:
            t = el["t"]
            pts = list(zip(el["xy"][0::2], el["xy"][1::2]))
            if t in (8, 45):
                cell["polys"].append((el["layer"], el["dt"], pts))
            elif t == 9:
                cell["paths"].append((el["layer"], el["dt"], pts, abs(el["width"])))
            elif t in (10, 11):
                cell["refs"].append(dict(el, pts=pts))
            elif t == 12:
                cell["texts"].append((el["layer"], el["string"], pts[0] if pts else (0, 0)))
            el = None
        elif el is not None:
            if rt == 13:
                el["layer"] = struct.unpack(">h", p)[0]
            elif rt in (14, 22, 46):
                el["dt"] = struct.unpack(">h", p)[0]
            elif rt == 15:
                el["width"] = struct.unpack(">i", p)[0]
            elif rt == 16:
                el["xy"] = list(struct.unpack(">%di" % (len(p) // 4), p))
            elif rt == 18:
                el["sname"] = s(p)
            elif rt == 19:
                el["colrow"] = struct.unpack(">hh", p)
            elif rt == 25:
                el["string"] = s(p)
            elif rt == 26:
                el["strans"] = struct.unpack(">H", p[:2])[0]
            elif rt == 27:
                el["mag"] = real8(p)
            elif rt == 28:
                el["angle"] = real8(p)
    return lib


def area(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2.0


def tf(pt, ref, off):
    x, y = pt
    if ref["strans"] & 0x8000:
        y = -y
    x, y = x * ref["mag"], y * ref["mag"]
    a = math.radians(ref["angle"])
    xr = x * math.cos(a) - y * math.sin(a)
    yr = x * math.sin(a) + y * math.cos(a)
    return xr + off[0], yr + off[1]


def placements(ref):
    """Offsets of each instance (one for SREF, cols*rows for AREF)."""
    pts = ref["pts"]
    if ref["t"] == 10 or len(pts) < 3:
        return [pts[0]]
    cols, rows = ref["colrow"]
    (x0, y0), (x1, y1), (x2, y2) = pts[0], pts[1], pts[2]
    cv = ((x1 - x0) / cols, (y1 - y0) / cols)
    rv = ((x2 - x0) / rows, (y2 - y0) / rows)
    return [(x0 + c * cv[0] + r * rv[0], y0 + c * cv[1] + r * rv[1])
            for c in range(cols) for r in range(rows)]


def bbox(lib, name, memo, stack=()):
    if name in memo:
        return memo[name]
    if name in stack or name not in lib["cells"]:
        return None
    c = lib["cells"][name]
    xs, ys = [], []
    for _l, _d, pts in c["polys"]:
        xs += [p[0] for p in pts]; ys += [p[1] for p in pts]
    for _l, _d, pts, w in c["paths"]:
        xs += [p[0] - w / 2 for p in pts] + [p[0] + w / 2 for p in pts]
        ys += [p[1] - w / 2 for p in pts] + [p[1] + w / 2 for p in pts]
    for r in c["refs"]:
        bb = bbox(lib, r["sname"], memo, stack + (name,))
        if bb is None:
            continue
        corners = [(bb[0], bb[1]), (bb[0], bb[3]), (bb[2], bb[1]), (bb[2], bb[3])]
        for off in placements(r):
            for cp in corners:
                q = tf(cp, r, off)
                xs.append(q[0]); ys.append(q[1])
    res = (min(xs), min(ys), max(xs), max(ys)) if xs else None
    memo[name] = res
    return res


def instance_counts(lib, top):
    counts = defaultdict(int)

    def walk(name, mult, stack):
        counts[name] += mult
        if name in stack or name not in lib["cells"]:
            return
        for r in lib["cells"][name]["refs"]:
            walk(r["sname"], mult * len(placements(r)), stack + (name,))
    walk(top, 1, ())
    return counts


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__); return
    path = args[0]
    lib = parse(path)
    um = lib["m"] * 1e6          # micrometres per database unit
    raw = open(path, "rb").read()
    print("file          :", path)
    print("sha256        :", hashlib.sha256(raw).hexdigest())
    print("size (bytes)  :", len(raw))
    print("library       :", lib["name"], "| 1 db unit = %.6g um" % um)
    cells = lib["cells"]
    print("number of cells:", len(cells))
    referenced = {r["sname"] for n0, c in cells.items() if not n0.startswith("$$$") for r in c["refs"]}
    # cells named $$$...$$$ are tool bookkeeping (e.g. $$$CONTEXT_INFO$$$), not part of the design
    tops = [n for n in cells if n not in referenced and not n.startswith("$$$")]
    print("top cell(s)   :", tops)
    memo = {}
    print("\n--- cells (own polygons / paths / sub-cell references / text labels) ---")
    for n, c in cells.items():
        bb = bbox(lib, n, memo)
        size = "empty" if bb is None else "%.3f x %.3f um" % ((bb[2] - bb[0]) * um, (bb[3] - bb[1]) * um)
        print("  %-60s %5d poly %4d path %4d ref %4d text   %s" % (
            n[:60], len(c["polys"]), len(c["paths"]), len(c["refs"]), len(c["texts"]), size))
    mags = {r["mag"] for c in cells.values() for r in c["refs"]}
    if mags - {1.0}:
        print("\nWARNING: some references use magnification != 1 (areas below ignore it):", mags)
    for t in tops:
        bb = bbox(lib, t, memo)
        print("\n=== top cell:", t, "===")
        if bb is None:
            print("  (empty)"); continue
        w, h = (bb[2] - bb[0]) * um, (bb[3] - bb[1]) * um
        print("  bounding box (um): x %.3f .. %.3f   y %.3f .. %.3f" % (bb[0] * um, bb[2] * um, bb[1] * um, bb[3] * um))
        print("  size: %.3f um x %.3f um = %.6f mm x %.6f mm   (bbox area %.6f mm^2)" % (w, h, w / 1e3, h / 1e3, w * h / 1e6))
        counts = instance_counts(lib, t)
        per_layer = defaultdict(lambda: [0, 0.0])
        for n, k in counts.items():
            if n not in cells:
                continue
            for l, d, pts in cells[n]["polys"]:
                per_layer[(l, d)][0] += k
                per_layer[(l, d)][1] += k * area(pts) * um * um
        print("  flattened polygons per layer/datatype (area = sum of polygons, overlaps not merged):")
        for (l, d), (cnt, ar) in sorted(per_layer.items()):
            print("    layer %4d / %-3d : %7d polygons   %14.3f um^2" % (l, d, cnt, ar))
        missing = [n for n in counts if n not in cells]
        if missing:
            print("  WARNING: referenced but not defined in this file:", missing)
    if "--texts" in sys.argv:
        print("\n--- text labels (cell, layer, string, x_um, y_um) ---")
        for n, c in cells.items():
            for l, st, (x, y) in c["texts"]:
                print("  %-40s L%-4d %-30s %10.3f %10.3f" % (n[:40], l, st[:30], x * um, y * um))


if __name__ == "__main__":
    main()

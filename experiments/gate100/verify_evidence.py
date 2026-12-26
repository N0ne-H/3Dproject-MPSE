#!/usr/bin/env python3
"""Read-only verification of the frozen gate100 evidence CSV snapshots.

Reads the six CSV files in ``experiments/gate100/evidence/`` (UTF-8 with optional BOM)
and the tables in ``experiments/gate100/README.md``. It recomputes every summary from the
raw rows and compares it with the reported numbers. Writes no files; standard library only;
needs no imagery, predictions or COLMAP tracks.

    python experiments/gate100/verify_evidence.py                 # all evidence checks
    python experiments/gate100/verify_evidence.py --self-test     # also inject faults in memory
    python experiments/gate100/verify_evidence.py --runs-dir DIR  # also recompute graph topology

``--runs-dir`` needs the raw run JSON files, included in experiments/gate100/records.
Exit code: 0 all checks pass, 1 a check fails, 2 a file cannot be read.

Sign convention: paired delta = soft gating - ungated BA with the same backbone, pairing and
seed. ATE, px, nn and reverse are lower-is-better; AUC is higher-is-better. A "win" only means
a favourable sign. All 12 comparisons share one scene and are not independent samples.
"""

from __future__ import annotations

import argparse
import copy
import csv
import json
import math
import sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
EVIDENCE_DIR = HERE / "evidence"
README = HERE / "README.md"
TOL = 1e-9
BASES = ("vggt", "vggt_omega")
SEEDS = (0, 1, 2)
PAIRINGS = (("legacy", ""), ("multi_", "multi_"))
SOFT_UNGATED = [p + m for _, p in PAIRINGS for m in ("soft_p3d", "uncond_p3d_cauchy")]
HARD = ["gated_p3d", "multi_gated_p3d"]
BA_METHODS = HARD + SOFT_UNGATED
SOURCES = ("A_native", "B_orig_depth", "C_historical_ba_depth")
POSE = ["ate", "auc30", "px50", "px90"]
CLOUD = ["nn50", "nn90", "reverse50", "reverse90"]
BA_ONLY = ["components", "edges", "isolated", "valid_start", "valid_end", "cost0", "cost", "n_eval", "seconds"]
MEDIAN_COLS = POSE + CLOUD + ["edges", "components", "seconds", "drop_pct"]
PAIR60 = POSE + ["nn50", "reverse50"]

# Expected rounded values from experiments/gate100/README.md (budget 60 medians).
README_MEDIANS = {
    ("vggt", "none"): (0.152462, 0.892396, 39.873, 101.786),
    ("vggt", "gated_p3d"): (0.152288, 0.891932, 39.870, 101.866),
    ("vggt", "multi_gated_p3d"): (0.152316, 0.892429, 39.863, 101.779),
    ("vggt", "soft_p3d"): (0.152091, 0.889718, 39.933, 101.463),
    ("vggt", "uncond_p3d_cauchy"): (0.152388, 0.891140, 39.910, 101.508),
    ("vggt", "multi_soft_p3d"): (0.152231, 0.891534, 39.806, 101.544),
    ("vggt", "multi_uncond_p3d_cauchy"): (0.152329, 0.892071, 39.856, 101.526),
    ("vggt_omega", "none"): (0.042513, 0.939187, 4.049, 10.789),
    ("vggt_omega", "gated_p3d"): (0.043144, 0.938285, 4.076, 10.661),
    ("vggt_omega", "multi_gated_p3d"): (0.043084, 0.938071, 4.110, 10.632),
    ("vggt_omega", "soft_p3d"): (0.043018, 0.937582, 4.172, 10.665),
    ("vggt_omega", "uncond_p3d_cauchy"): (0.042881, 0.937934, 4.071, 10.569),
    ("vggt_omega", "multi_soft_p3d"): (0.043244, 0.936911, 4.129, 10.679),
    ("vggt_omega", "multi_uncond_p3d_cauchy"): (0.043060, 0.936942, 4.119, 10.588),
}
README_HISTORICAL = {
    ("vggt", "A_native"): (14, 0.254919),
    ("vggt", "B_orig_depth"): (14, 0.110698),
    ("vggt", "C_historical_ba_depth"): (14, 0.110239),
    ("vggt_omega", "A_native"): (12, 0.021199),
    ("vggt_omega", "B_orig_depth"): (12, 0.021186),
    ("vggt_omega", "C_historical_ba_depth"): (12, 0.021273),
}
EXPECTED_WINS = {
    60: {"ate": 4, "px50": 4, "both": 1, "auc30": 1, "px90": 5, "nn50": 6, "reverse50": 4},
    120: {"ate": 5, "px50": 4, "both": 2, "auc30": 1, "px90": 5},
}
# (edges, components, isolated), identical for the three seeds.
EXPECTED_GRAPH = {
    ("vggt", "gated_p3d"): (17, 84, 80),
    ("vggt", "multi_gated_p3d"): (15, 85, 76),
    ("vggt_omega", "gated_p3d"): (30, 71, 58),
    ("vggt_omega", "multi_gated_p3d"): (28, 72, 56),
    **{(b, m): (120, 1, 0) for b in BASES for m in SOFT_UNGATED},
}
CLOUD_CHANGE_PCT = {"vggt": -0.42, "vggt_omega": 0.41}      # C relative to B, two decimals
README_ORDER = ["none", "gated_p3d", "multi_gated_p3d", "soft_p3d", "uncond_p3d_cauchy",
                "multi_soft_p3d", "multi_uncond_p3d_cauchy"]


def _pair_keys(budget):
    return {(str(budget), b, p, str(s)) for b in BASES for p, _ in PAIRINGS for s in SEEDS}


# file -> (key columns, expected keys, columns that must be finite numbers)
SPEC = {
    "metrics.csv": (("base", "method", "seed"),
                    {(b, "none", "-1") for b in BASES}
                    | {(b, m, str(s)) for b in BASES for m in BA_METHODS for s in SEEDS}, POSE + CLOUD),
    "medians.csv": (("base", "method"), {(b, m) for b in BASES for m in ["none"] + BA_METHODS}, POSE + CLOUD),
    "paired60.csv": (("budget", "base", "pairs", "seed"), _pair_keys(60), PAIR60),
    "paired120.csv": (("budget", "base", "pairs", "seed"), _pair_keys(120), POSE),
    "budget120.csv": (("base", "method", "seed"),
                      {(b, m, str(s)) for b in BASES for m in SOFT_UNGATED for s in SEEDS}, POSE + ["n_eval"]),
    "historical_abc.csv": (("model", "source"), {(b, s) for b in BASES for s in SOURCES},
                           ["views", "count", "median", "p90"]),
}


def load():
    data = {}
    for name in SPEC:
        with (EVIDENCE_DIR / name).open(newline="", encoding="utf-8-sig") as fh:
            data[name] = list(csv.DictReader(fh))
    data["README"] = README.read_text(encoding="utf-8-sig")
    return data


def num(value):
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def index(rows):
    return {(r["base"], r["method"], int(r["seed"])): r for r in rows}


def deltas(rows, cols):
    """Soft minus ungated, keyed by (base, pairing, seed)."""
    ix = index(rows)
    return {(b, p, s): {c: float(ix[b, pre + "soft_p3d", s][c]) - float(ix[b, pre + "uncond_p3d_cauchy", s][c])
                        for c in cols}
            for b in BASES for p, pre in PAIRINGS for s in SEEDS}


def win_counts(d):
    cols = next(iter(d.values()))
    out = {c: sum((x[c] > 0) if c == "auc30" else (x[c] < 0) for x in d.values()) for c in cols}
    out["both"] = sum(x["ate"] < 0 and x["px50"] < 0 for x in d.values())
    return out


def group_median(rows, base, method, col):
    values = []
    for r in rows:
        if (r["base"], r["method"]) == (base, method):
            if col == "drop_pct":
                c0, c1 = num(r["cost0"]), num(r["cost"])
                values.append(None if c0 is None or c1 is None else 100 * (1 - c1 / c0))
            else:
                values.append(num(r[col]))
    values = [v for v in values if v is not None]
    return median(values) if values else None


def unconverged(rows, methods):
    return sum(r["converged"] == "False" for r in rows if r["method"] in methods)


def check_shape(data):
    """Row counts, missing, duplicate and unexpected keys, blank or non-finite values."""
    errors = []
    for name, (keys, expected, cols) in SPEC.items():
        rows, seen = data[name], {}
        if len(rows) != len(expected):
            errors.append(f"{name}: expected {len(expected)} rows, got {len(rows)}")
        for r in rows:
            k = tuple(r.get(c) for c in keys)
            seen[k] = seen.get(k, 0) + 1
        errors += [f"{name}: missing row {k}" for k in sorted(expected - set(seen))]
        errors += [f"{name}: unexpected row {k}" for k in sorted(set(seen) - expected, key=str)]
        errors += [f"{name}: duplicate row {k} x{n}" for k, n in seen.items() if n > 1]
        for r in rows:
            is_run = name == "budget120.csv" or (name == "metrics.csv" and r.get("method") != "none")
            need = cols + (BA_ONLY if name == "metrics.csv" and is_run else [])
            bad = [c for c in need if num(r.get(c)) is None]
            if is_run and r.get("converged") not in ("True", "False"):
                bad.append("converged")
            if bad:
                errors.append(f"{name}: blank or non-finite {tuple(r.get(c) for c in keys)} {bad}")
    return errors


def check_recomputed(data):
    """medians.csv and paired*.csv against the per-run rows; pairing completeness."""
    errors = []
    m, b120 = data["metrics.csv"], data["budget120.csv"]
    for r in data["medians.csv"]:
        for c in MEDIAN_COLS:
            got, want = group_median(m, r["base"], r["method"], c), num(r[c])
            if (got is None) != (want is None) or (got is not None and abs(got - want) > TOL):
                errors.append(f"medians.csv: {r['base']}/{r['method']} {c} recomputed {got}, stored {want}")
    for name, rows, cols in (("paired60.csv", m, PAIR60), ("paired120.csv", b120, POSE)):
        d = deltas(rows, cols)
        for r in data[name]:
            for c in cols:
                got = d[r["base"], r["pairs"], int(r["seed"])][c]
                if abs(got - float(r[c])) > TOL:
                    errors.append(f"{name}: {r['base']}/{r['pairs']}/{r['seed']} {c} recomputed {got}, stored {r[c]}")
    ix = index(m)
    for b in BASES:
        for _, pre in PAIRINGS:
            for s in SEEDS:
                if num(ix[b, pre + "soft_p3d", s]["valid_start"]) != num(ix[b, pre + "uncond_p3d_cauchy", s]["valid_start"]):
                    errors.append(f"metrics.csv: {b}/{pre or 'legacy'}/{s} soft and ungated start with different valid slots")
    return errors


def readme_tables(text):
    """Numeric cells of the README median table (14 rows) and win table (5 rows)."""
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in text.splitlines() if ln.startswith("|")]
    med = [tuple(float(x) for x in r[1:]) for r in rows if len(r) == 5 and all(num(x) is not None for x in r[1:])]
    wins = [tuple(int(x.split("/")[0]) for x in r[1:]) for r in rows
            if len(r) == 3 and all(x.endswith("/12") for x in r[1:])]
    return med, wins


def check_reported(data):
    """Reported conclusions: README numbers, wins, graph, convergence, clouds, Omega ATE."""
    errors = []

    def expect(label, got, want):
        if got != want:
            errors.append(f"{label}: got {got}, expected {want}")

    m, b120 = data["metrics.csv"], data["budget120.csv"]
    ix = index(m)
    for r in data["medians.csv"]:
        key = r["base"], r["method"]
        got = tuple(round(float(r[c]), n) for c, n in (("ate", 6), ("auc30", 6), ("px50", 3), ("px90", 3)))
        expect(f"medians.csv {key} rounded", got, README_MEDIANS[key])
    med, wins = readme_tables(data["README"])
    expect("README median table", med, [README_MEDIANS[b, x] for b in BASES for x in README_ORDER])
    expect("README win table", wins, [(EXPECTED_WINS[60][k], EXPECTED_WINS[120][k])
                                      for k in ("ate", "px50", "both", "auc30", "px90")])

    d60, d120 = deltas(m, PAIR60), deltas(b120, POSE)
    expect("budget 60 wins", win_counts(d60), EXPECTED_WINS[60])
    expect("budget 120 wins", win_counts(d120), EXPECTED_WINS[120])
    legacy = [d60["vggt", "legacy", s] for s in SEEDS]
    expect("VGGT legacy ATE lower on all seeds", all(x["ate"] < 0 for x in legacy), True)
    expect("VGGT legacy px50 higher on all seeds", all(x["px50"] > 0 for x in legacy), True)
    expect("VGGT-Omega soft ATE never below ungated (6 pairs)",
           all(x["ate"] >= 0 for k, x in d60.items() if k[0] == "vggt_omega"), True)

    expect("unconverged, 36 main runs", unconverged(m, BA_METHODS), 16)
    expect("unconverged, 24 soft/ungated runs", unconverged(m, SOFT_UNGATED), 12)
    expect("unconverged, 24 runs at budget 120", unconverged(b120, SOFT_UNGATED), 2)

    for (b, meth), want in EXPECTED_GRAPH.items():
        for s in SEEDS:
            got = tuple(int(float(ix[b, meth, s][c])) for c in ("edges", "components", "isolated"))
            expect(f"graph {b}/{meth}/{s}", got, want)

    raw = float(ix["vggt_omega", "none", -1]["ate"])
    worse = sum(float(ix["vggt_omega", x, s]["ate"]) > raw for x in BA_METHODS for s in SEEDS)
    expect("VGGT-Omega BA runs with higher ATE than raw", worse, 18)
    for b in BASES:
        base = float(ix[b, "none", -1]["ate"])
        collapsed = sum(float(ix[b, x, s]["ate"]) > 5 * base for x in BA_METHODS for s in SEEDS)
        expect(f"{b} collapsed runs (ATE > 5x raw)", collapsed, 0)

    h = {(r["model"], r["source"]): r for r in data["historical_abc.csv"]}
    for key, (views, value) in README_HISTORICAL.items():
        expect(f"historical {key}", (int(float(h[key]["views"])), round(float(h[key]["median"]), 6)), (views, value))
        expect(f"README quotes historical {key}", f"{value:.6f}" in data["README"], True)
    for b, want in CLOUD_CHANGE_PCT.items():
        c, o = (float(h[b, s]["median"]) for s in ("C_historical_ba_depth", "B_orig_depth"))
        expect(f"{b} cloud change C/B-1 (%)", round(100 * (c / o - 1), 2), want)
        expect(f"{b} B and C use the same sample", h[b, "B_orig_depth"]["count"], h[b, "C_historical_ba_depth"]["count"])
    return errors


def topology(n, edges):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j in edges:
        parent[find(i)] = find(j)
    return len({find(k) for k in range(n)}), n - len({k for e in edges for k in e})


def check_runs(data, runs_dir):
    """Recompute the graph of every raw run and compare with info.graph and metrics.csv."""
    errors, ix = [], index(data["metrics.csv"])
    for b in BASES:
        for meth in BA_METHODS:
            for s in SEEDS:
                info = json.loads((runs_dir / f"{b}__{meth}__{s}.json").read_text(encoding="utf-8"))["info"]
                edges = [(p[0], p[1]) for p in info["pair_weights"] if p[4] > 0]
                comps, isolated = topology(100, edges)
                got = {"edges": len(edges), "components": comps, "isolated": isolated}
                row = {k: int(float(ix[b, meth, s][k])) for k in got}
                if not got == info["graph"] == row:
                    errors.append(f"{b}/{meth}/{s}: recomputed {got}, info.graph {info['graph']}, metrics.csv {row}")
    return errors


def check_all(data):
    # Recomputation needs complete rows, so stop at the first failing stage.
    return check_shape(data) or check_recomputed(data) + check_reported(data)


def report(data):
    m, b120 = data["metrics.csv"], data["budget120.csv"]
    for budget, rows, cols in ((60, m, PAIR60), (120, b120, POSE)):
        d = deltas(rows, cols)
        w = win_counts(d)
        print(f"budget {budget}: soft beats ungated in " + ", ".join(f"{k} {v}/{len(d)}" for k, v in w.items()))
        for c in ("ate", "px50", "auc30"):
            v = [x[c] for x in d.values()]
            print(f"    delta {c:5s} median {median(v):+.6f}, range [{min(v):+.6f}, {max(v):+.6f}]")
    ix = index(m)
    for b in BASES:
        base = float(ix[b, "none", -1]["ate"])
        v = [100 * (float(ix[b, x, s]["ate"]) / base - 1) for x in BA_METHODS for s in SEEDS]
        print(f"{b}: ATE change vs raw over {len(v)} runs {min(v):+.2f}% to {max(v):+.2f}%, worse in {sum(x > 0 for x in v)}")


def self_test(data):
    """Each fault, injected into an in-memory copy, must be detected by the named stage."""
    def edit(name, row, col, value):
        return lambda d: d[name][row].__setitem__(col, value)

    def each(name, cond, col, value):
        def go(d):
            for r in d[name]:
                if cond(r):
                    r[col] = value
        return go

    def shift_omega(d):                      # one Omega run becomes better than raw
        next(r for r in d["metrics.csv"] if r["base"] == "vggt_omega" and r["method"] == "gated_p3d")["ate"] = "0.04"

    hard = lambda r: (r["base"], r["method"], r["seed"]) == ("vggt", "gated_p3d", "0")
    hist = lambda r: (r["model"], r["source"]) == ("vggt", "C_historical_ba_depth")
    cases = [
        ("drop a metrics row", lambda d: d["metrics.csv"].pop(5), check_shape),
        ("duplicate a metrics row", lambda d: d["metrics.csv"].append(dict(d["metrics.csv"][5])), check_shape),
        ("duplicate a budget120 row", lambda d: d["budget120.csv"].append(dict(d["budget120.csv"][0])), check_shape),
        ("drop a historical row", lambda d: d["historical_abc.csv"].pop(), check_shape),
        ("blank value", edit("metrics.csv", 3, "ate", ""), check_shape),
        ("NaN value", edit("paired60.csv", 0, "px50", "nan"), check_shape),
        ("infinite value", edit("budget120.csv", 1, "ate", "inf"), check_shape),
        ("seed out of range", edit("budget120.csv", 0, "seed", "7"), check_shape),
        ("tampered paired delta", edit("paired120.csv", 0, "ate", "0.5"), check_recomputed),
        ("tampered median", edit("medians.csv", 0, "ate", "0.5"), check_recomputed),
        ("tampered isolated count", each("metrics.csv", hard, "isolated", "0"), check_reported),
        ("tampered convergence flag", each("metrics.csv", lambda r: r["converged"] == "False", "converged", "True"), check_reported),
        ("tampered historical cloud", each("historical_abc.csv", hist, "median", "0.0479"), check_reported),
        ("Omega run better than raw", shift_omega, check_reported),
        ("README number changed", lambda d: d.__setitem__("README", d["README"].replace("0.152091", "0.142091")), check_reported),
    ]
    ok = True
    for label, mutate, check in cases:
        broken = copy.deepcopy(data)
        mutate(broken)
        found = check(broken)
        ok &= bool(found)
        print(f"  {'caught' if found else 'MISSED'}  {label}" + (f": {found[0]}" if found else ""))
    print(f"[{'PASS' if ok else 'FAIL'}] self-test: {len(cases)} injected faults")
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--self-test", action="store_true", help="inject faults in memory and require detection")
    ap.add_argument("--runs-dir", type=Path, help="raw run JSON folder (not in Git); recompute graph topology")
    args = ap.parse_args()
    try:
        data = load()
        errors = check_shape(data)
        print(f"[{'FAIL' if errors else 'PASS'}] rows, keys, seeds, finite values: "
              + ", ".join(f"{n} {len(data[n])}" for n in SPEC))
        if not errors:
            for label, check in (("medians and paired deltas match per-run rows (1e-9)", check_recomputed),
                                 ("README tables, wins, graph, convergence, clouds, Omega 18/18", check_reported)):
                found = check(data)
                print(f"[{'FAIL' if found else 'PASS'}] {label}")
                errors += found
            if args.runs_dir:
                found = check_runs(data, args.runs_dir)
                print(f"[{'FAIL' if found else 'PASS'}] 36 raw graphs match info.graph and metrics.csv")
                errors += found
    except (OSError, UnicodeDecodeError, csv.Error, json.JSONDecodeError) as exc:
        print(f"cannot read evidence: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("\n".join(f"  - {e}" for e in errors))
        return 1
    report(data)
    return 0 if not args.self_test or self_test(data) else 1


if __name__ == "__main__":
    raise SystemExit(main())

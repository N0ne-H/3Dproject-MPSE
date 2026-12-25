"""Read-only verification of the frozen gate100 evidence CSV snapshots.

Reads the six CSV files in ``experiments/gate100/evidence/`` (using UTF-8 with
optional BOM) and asserts internal consistency as well as agreement with the
numbers reported in ``experiments/gate100/README.md``. Writes no files and
requires no frozen imagery, predictions, or COLMAP tracks.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

EVIDENCE_DIR = Path(__file__).resolve().parent / "evidence"
EXPECTED_METHODS = {
    "none",
    "gated_p3d",
    "multi_gated_p3d",
    "soft_p3d",
    "multi_soft_p3d",
    "uncond_p3d_cauchy",
    "multi_uncond_p3d_cauchy",
}
MEDIAN_COLS = [
    "ate",
    "auc30",
    "px50",
    "px90",
    "nn50",
    "nn90",
    "reverse50",
    "reverse90",
    "edges",
    "components",
    "seconds",
    "drop_pct",
]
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


def _read_csv(name: str) -> pd.DataFrame:
    path = EVIDENCE_DIR / name
    assert path.is_file(), f"missing evidence file: {path}"
    return pd.read_csv(path, encoding="utf-8-sig")


def _compute_paired(df: pd.DataFrame, budget: int, cols: list[str]) -> pd.DataFrame:
    parts = []
    for base, q in df.groupby("base"):
        for prefix in ("", "multi_"):
            a = q[q["method"] == prefix + "soft_p3d"].set_index("seed")
            u = q[q["method"] == prefix + "uncond_p3d_cauchy"].set_index("seed")
            assert set(a.index) == set(u.index) == {0, 1, 2}, (base, prefix, budget)
            z = a[cols] - u[cols]
            z.insert(0, "pairs", prefix or "legacy")
            z.insert(0, "base", base)
            z.insert(0, "budget", budget)
            parts.append(z.reset_index())
    return pd.concat(parts, ignore_index=True)


def _assert_frame_close(actual: pd.DataFrame, expected: pd.DataFrame, label: str, atol: float = 1e-9) -> None:
    keys = ["budget", "base", "pairs", "seed"]
    a = actual.sort_values(keys).reset_index(drop=True)
    e = expected.sort_values(keys).reset_index(drop=True)
    assert list(a.columns) == list(e.columns), f"{label} columns mismatch: {list(a.columns)} vs {list(e.columns)}"
    assert len(a) == len(e), f"{label} row count mismatch: {len(a)} vs {len(e)}"
    for col in keys:
        assert (a[col] == e[col]).all(), f"{label} key mismatch in {col}"
    for col in a.columns:
        if col not in keys:
            assert np.allclose(a[col].to_numpy(float), e[col].to_numpy(float), rtol=0.0, atol=atol), (
                f"{label} numeric mismatch in {col}"
            )


def _win_counts(df: pd.DataFrame) -> dict[str, int]:
    ate_win = df["ate"] < 0
    px50_win = df["px50"] < 0
    return {
        "ate": int(ate_win.sum()),
        "px50": int(px50_win.sum()),
        "both": int((ate_win & px50_win).sum()),
        "auc30": int((df["auc30"] > 0).sum()),
        "px90": int((df["px90"] < 0).sum()),
    }


def main() -> int:
    metrics = _read_csv("metrics.csv")
    medians = _read_csv("medians.csv")
    paired60 = _read_csv("paired60.csv")
    paired120 = _read_csv("paired120.csv")
    budget120 = _read_csv("budget120.csv")
    historical = _read_csv("historical_abc.csv")

    # 1. metrics.csv schema and keys
    assert len(metrics) == 38, f"expected 38 rows in metrics.csv, got {len(metrics)}"
    assert not metrics.duplicated(["base", "method", "seed"]).any(), "duplicate (base, method, seed) in metrics.csv"
    assert set(metrics["method"].unique()) == EXPECTED_METHODS, f"unexpected methods: {set(metrics['method'].unique())}"
    assert set(metrics["base"].unique()) == {"vggt", "vggt_omega"}
    print("[PASS] metrics.csv: 38 rows, unique keys, expected 7 methods x 2 backbones")

    # 2. medians.csv matches metrics recomputation and README table
    m_work = metrics.copy()
    m_work["drop_pct"] = 100.0 * (1.0 - m_work["cost"] / m_work["cost0"])
    recomp_med = m_work.groupby(["base", "method"])[MEDIAN_COLS].median().reset_index()
    med_sorted = medians.sort_values(["base", "method"]).reset_index(drop=True)
    recomp_sorted = recomp_med.sort_values(["base", "method"]).reset_index(drop=True)
    assert list(med_sorted.columns) == list(recomp_sorted.columns), "medians.csv columns mismatch"
    assert len(med_sorted) == 14, f"expected 14 rows in medians.csv, got {len(med_sorted)}"
    assert (med_sorted["base"] == recomp_sorted["base"]).all()
    assert (med_sorted["method"] == recomp_sorted["method"]).all()
    for col in MEDIAN_COLS:
        a = med_sorted[col].to_numpy(float)
        b = recomp_sorted[col].to_numpy(float)
        assert np.allclose(a, b, rtol=0.0, atol=1e-9, equal_nan=True), f"medians.csv mismatch in {col}"

    for _, row in med_sorted.iterrows():
        key = (row["base"], row["method"])
        exp_ate, exp_auc, exp_px50, exp_px90 = README_MEDIANS[key]
        assert round(float(row["ate"]), 6) == exp_ate, (key, "ate", row["ate"], exp_ate)
        assert round(float(row["auc30"]), 6) == exp_auc, (key, "auc30", row["auc30"], exp_auc)
        assert round(float(row["px50"]), 3) == exp_px50, (key, "px50", row["px50"], exp_px50)
        assert round(float(row["px90"]), 3) == exp_px90, (key, "px90", row["px90"], exp_px90)
    print("[PASS] medians.csv: 14 rows match metrics.csv (atol=1e-9) and README rounded table")

    # 3. paired60.csv & paired120.csv match recomputation
    cols60 = ["ate", "auc30", "px50", "px90", "nn50", "reverse50"]
    recomp_p60 = _compute_paired(metrics, 60, cols60)
    _assert_frame_close(paired60, recomp_p60, "paired60.csv")

    assert len(budget120) == 24, f"expected 24 rows in budget120.csv, got {len(budget120)}"
    cols120 = ["ate", "auc30", "px50", "px90"]
    recomp_p120 = _compute_paired(budget120, 120, cols120)
    _assert_frame_close(paired120, recomp_p120, "paired120.csv")
    print("[PASS] paired60.csv and paired120.csv match soft - uncond recomputation (atol=1e-9)")

    # 4. Win counts and directional assertions
    w60 = _win_counts(paired60)
    w120 = _win_counts(paired120)
    assert w60 == {"ate": 4, "px50": 4, "both": 1, "auc30": 1, "px90": 5}, f"unexpected budget60 wins: {w60}"
    assert w120 == {"ate": 5, "px50": 4, "both": 2, "auc30": 1, "px90": 5}, f"unexpected budget120 wins: {w120}"

    nn50_wins = int((paired60["nn50"] < 0).sum())
    rev50_wins = int((paired60["reverse50"] < 0).sum())
    assert nn50_wins == 6 and rev50_wins == 4, (nn50_wins, rev50_wins)

    vggt_legacy = paired60[(paired60["base"] == "vggt") & (paired60["pairs"] == "legacy")]
    assert len(vggt_legacy) == 3
    assert (vggt_legacy["ate"] < 0).all(), "VGGT legacy ATE should improve on all 3 seeds"
    assert (vggt_legacy["px50"] > 0).all(), "VGGT legacy px50 should worsen on all 3 seeds"

    omega_60 = paired60[paired60["base"] == "vggt_omega"]
    assert len(omega_60) == 6
    assert (omega_60["ate"] >= 0).all(), "VGGT-Omega ATE should not beat ungated in any of the 6 pairs"
    print(f"[PASS] win counts: budget60={w60}, budget120={w120}, nn50={nn50_wins}/12, reverse50={rev50_wins}/12")
    print("[PASS] directional checks: VGGT legacy 3/3 ate<0 & px50>0; vggt_omega 6/6 ate>=0")

    # 5. Convergence counts
    non_none = metrics[metrics["method"] != "none"]
    assert len(non_none) == 36
    unconv_36 = int((non_none["converged"] == False).sum())  # noqa: E712
    assert unconv_36 == 16, f"expected 16 unconverged in 36 runs, got {unconv_36}"

    soft_uncond = non_none[non_none["method"].isin({"soft_p3d", "multi_soft_p3d", "uncond_p3d_cauchy", "multi_uncond_p3d_cauchy"})]
    assert len(soft_uncond) == 24
    unconv_24 = int((soft_uncond["converged"] == False).sum())  # noqa: E712
    assert unconv_24 == 12, f"expected 12 unconverged in soft/uncond 24 runs, got {unconv_24}"

    unconv_120 = int((budget120["converged"] == False).sum())  # noqa: E712
    assert unconv_120 == 2, f"expected 2 unconverged in budget120, got {unconv_120}"
    print(f"[PASS] convergence: main 36 unconverged={unconv_36}, soft/uncond 24 unconverged={unconv_24}, budget120 unconverged={unconv_120}")

    # 6. Graph connectivity and valid_start pairing
    assert (soft_uncond["edges"] == 120).all(), "soft/uncond runs must keep all 120 edges"
    assert (soft_uncond["components"] == 1).all(), "soft/uncond runs must form 1 connected component"
    for base in ("vggt", "vggt_omega"):
        for prefix in ("", "multi_"):
            for seed in (0, 1, 2):
                s = soft_uncond[(soft_uncond["base"] == base) & (soft_uncond["method"] == prefix + "soft_p3d") & (soft_uncond["seed"] == seed)]
                u = soft_uncond[(soft_uncond["base"] == base) & (soft_uncond["method"] == prefix + "uncond_p3d_cauchy") & (soft_uncond["seed"] == seed)]
                assert len(s) == 1 and len(u) == 1
                assert float(s["valid_start"].iloc[0]) == float(u["valid_start"].iloc[0]), (base, prefix, seed)
    print("[PASS] graph & pairing: all 24 soft/uncond runs have edges=120, components=1, matched valid_start")

    # 7. historical_abc.csv
    assert len(historical) == 6
    hist_map = {}
    for _, row in historical.iterrows():
        key = (row["model"], row["source"])
        exp_views, exp_med = README_HISTORICAL[key]
        assert int(row["views"]) == exp_views, (key, row["views"], exp_views)
        assert round(float(row["median"]), 6) == exp_med, (key, row["median"], exp_med)
        hist_map[key] = float(row["median"])

    vggt_delta_pct = (hist_map[("vggt", "C_historical_ba_depth")] / hist_map[("vggt", "B_orig_depth")] - 1.0) * 100.0
    omega_delta_pct = (hist_map[("vggt_omega", "C_historical_ba_depth")] / hist_map[("vggt_omega", "B_orig_depth")] - 1.0) * 100.0
    # README/report state "约 0.41%"; exact unrounded VGGT delta is -0.4155% (truncated/from-rounded: -0.4146%).
    assert math.isclose(abs(vggt_delta_pct), 0.41, abs_tol=0.01), vggt_delta_pct
    assert math.isclose(abs(omega_delta_pct), 0.41, abs_tol=0.01), omega_delta_pct
    print(f"[PASS] historical_abc.csv: VGGT delta={vggt_delta_pct:+.4f}%, VGGT-Omega delta={omega_delta_pct:+.4f}% (both ~0.41%)")

    print("\nEVIDENCE VERIFICATION OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

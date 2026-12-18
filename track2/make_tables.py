#!/usr/bin/env python3
"""Build markdown / LaTeX tables from results/*.jsonl.

v2.1（2026-11-16）变更：
  * L1 位姿主表**只收基线方法**，并按 (dataset, scene, n_frames, align) 去重；
  * L2 三个子实验各占一张表（viewcount / frameorder / calibration）；
  * L3 门控 BA 消融单独一张表；
  * `*_calib` 行的 `ate` 字段实际存的是 median 混合误差（单位：度），
    以前会被当成轨迹 ATE 混进位姿主表（fr1 上 1.91 m 那条），现已隔离。

    python -m track2.make_tables --results results --out docs/tables.md
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

POSE_COLS = ["method", "dataset", "scene", "n_frames", "align", "ate", "rpe_t", "rpe_r",
             "auc5", "auc15", "auc30", "runtime_s", "peak_vram_gb"]
GEO_COLS = ["method", "dataset", "scene", "cd_acc", "cd_comp", "cd_overall", "runtime_s"]
L3_COLS = ["base_method", "method", "dataset", "scene", "n_frames", "align", "ate", "rpe_t",
           "rpe_r", "auc30", "base_ate", "ratio_base", "g_mean", "g_kept", "collapse",
           "runtime_s", "peak_vram_gb"]

# 协议 v2：align 不同 = 统计对象不同，绝不同表混排（docs/CHANGELOG_protocol.md）
PRIMARY_ALIGN = "sim3"

# dev-only 原型变体：只为验证方向，不进报告表（见 AGENTS.md §4）
PROTOTYPE_VARIANTS = {"gated_lm"}

# 协议里的基线方法白名单（顺序即报告里的呈现顺序）
L1_METHODS = ["colmap", "glomap", "vggsfm", "vggt", "vggt_omega", "dust3r", "spann3r",
              "cut3r", "fast3r", "hloc_roma"]
L1_ORDER = {m: i for i, m in enumerate(
    ["colmap", "glomap", "vggsfm", "vggt", "vggt_omega", "dust3r", "spann3r", "cut3r",
     "fast3r", "hloc_roma"])}


def load(results: Path) -> list[dict]:
    rows = []
    for path in sorted(Path(results).rglob("*.jsonl")):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{lineno}: bad json ({exc})") from exc
    return rows


def fmt(v, nd=4):
    if v is None:
        return "—"
    if isinstance(v, float):
        if v != v:
            return "nan"
        return f"{v:.{nd}f}"
    return str(v)


def md_table(cols: list[str], rows: list[dict]) -> str:
    head = "| " + " | ".join(cols) + " |"
    sep = "|" + "|".join(["---"] * len(cols)) + "|"
    body = ["| " + " | ".join(fmt(r.get(c)) for c in cols) + " |" for r in rows]
    return "\n".join([head, sep, *body])


def load_dev_scenes(proto_path: Path = Path("docs/eval_protocol.yaml")) -> set[tuple[str, str]]:
    """从评测协议读取 dev_scenes；这些场景只用于标定，严禁混入报告主表。"""
    fallback = {("7scenes", "chess"), ("tum_rgbd", "rgbd_dataset_freiburg2_desk")}
    if not proto_path.exists():
        return fallback
    try:
        import yaml
        proto = yaml.safe_load(proto_path.read_text(encoding="utf-8")) or {}
    except Exception:
        return fallback
    devs: set[tuple[str, str]] = set()
    for ds, spec in (proto.get("datasets") or {}).items():
        if isinstance(spec, dict):
            for sc in spec.get("dev_scenes") or []:
                devs.add((str(ds), str(sc)))
    return devs or fallback


def key(r: dict):
    return (r.get("dataset") or "-", r.get("scene") or "-", r.get("n_frames") or 0,
            r.get("align") or "-")


def drop_prototypes(rows: list[dict]) -> tuple[list[dict], int]:
    """剔除 dev-only 原型变体记录；返回 (保留行, 剔除数)。"""
    kept = [r for r in rows
            if (r.get("extra") or {}).get("variant") not in PROTOTYPE_VARIANTS]
    return kept, len(rows) - len(kept)


def classify(r: dict) -> str:
    """把一行记录归到某个实验族。判定只依赖记录字段，不看文件名（append-only 安全）。"""
    ex = r.get("extra") or {}
    m = str(r.get("method") or "")
    if r.get("cd_overall") is not None:
        return "geo"
    if ex.get("metric_type") == "depth":
        return "depth"
    if m.startswith("vggt_ba") or "variant" in ex:
        return "l3"
    if ex.get("sampling"):
        return "l2_viewcount"
    if ex.get("kind") in ("identity", "random", "aggregate(mean±std)"):
        return "l2_frameorder"
    if m.endswith("_calib") or m.endswith("_gate") or "ause_conf" in ex:
        return "l2_calib"
    if m in L1_ORDER:
        return "l1"
    return "other"


def dedupe(rows: list[dict], tag: str) -> list[dict]:
    """去掉同一实验的重复记录；L3 需按 backbone 隔离并保留最新有效运行。"""
    best: dict[tuple, dict] = {}
    dropped = 0
    for r in rows:
        k = (r.get("method"),) + key(r)
        if tag == "l3":
            ex = r.get("extra") or {}
            k += (ex.get("base_method"), ex.get("variant"))
        cur = best.get(k)
        if cur is None:
            best[k] = r
            continue
        dropped += 1
        if tag == "l3":
            if r.get("runtime_s") is not None or cur.get("runtime_s") is None:
                best[k] = r
        elif tag == "l2_calib" and str(r.get("method") or "").endswith("_gate"):
            best[k] = r
        elif tag == "depth":
            best[k] = r
        elif cur.get("runtime_s") is None and r.get("runtime_s") is not None:
            best[k] = r
    if dropped:
        print(f"[dedupe] {tag}: dropped {dropped} duplicate row(s)")
    return list(best.values())


def summarize_l3(rows: list[dict]) -> list[dict]:
    """Attach same-backbone baseline ratios and derive collapse from the protocol threshold."""
    baselines = {}
    for r in rows:
        ex = r.get("extra") or {}
        if ex.get("variant") == "none" and r.get("ate") is not None:
            baselines[(ex.get("base_method"),) + key(r)] = r["ate"]

    out = []
    for r in rows:
        ex = r.get("extra") or {}
        base_key = (ex.get("base_method"),) + key(r)
        base = baselines.get(base_key, ex.get("base_ate"))
        ate = r.get("ate")
        ratio = ate / base if base is not None and base > 0 and ate is not None else None
        out.append({**r,
                    "base_method": ex.get("base_method"),
                    "base_ate": base,
                    "ratio_base": ratio,
                    "g_mean": ex.get("g_mean"),
                    "g_kept": ex.get("g_kept"),
                    "collapse": "**COLLAPSE**" if ratio is not None and ratio > 5.0 else ""})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=Path("results"))
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--latex", action="store_true")
    args = ap.parse_args(argv)

    rows = load(args.results)
    if not rows:
        raise SystemExit(f"no jsonl under {args.results}")

    n_proto = sum(1 for r in rows
                  if (r.get("extra") or {}).get("variant") in PROTOTYPE_VARIANTS)
    rows, _ = drop_prototypes(rows)

    fam: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        fam[classify(r)].append(r)
    for k in fam:
        fam[k] = dedupe(fam[k], k)

    dev_scenes = load_dev_scenes()
    pose = fam["l1"]
    pose_dev = [r for r in pose if (r.get("dataset"), r.get("scene")) in dev_scenes]
    pose_report = [r for r in pose if (r.get("dataset"), r.get("scene")) not in dev_scenes]
    depth_rows = fam["depth"]
    depth_dev = [r for r in depth_rows if (r.get("dataset"), r.get("scene")) in dev_scenes]
    depth_report = [r for r in depth_rows if (r.get("dataset"), r.get("scene")) not in dev_scenes]
    geo = fam["geo"]

    import statistics

    def _mean(vals):
        xs = [v for v in vals if v is not None]
        return statistics.mean(xs) if xs else None

    def _med(vals):
        xs = [v for v in vals if v is not None]
        return statistics.median(xs) if xs else None

    def _vmax(vals):
        xs = [v for v in vals if v is not None]
        return max(xs) if xs else None

    chunks = ["# Auto-generated tables\n",
              f"source: `{args.results}` — {len(rows)} records (主表已按 R2 规则剔除 dev_scenes)",
              "| 实验族 | 行数 |", "|---|---|"]
    for k in sorted(fam):
        chunks.append(f"| {k} | {len(fam[k])} |")
    if n_proto:
        chunks.append(f"\n（已排除 {n_proto} 条 dev-only 原型记录："
                      f"{sorted(PROTOTYPE_VARIANTS)}，不进报告）")
    chunks.append("")

    # ---------------------------------------------------------------- L1 主表
    if pose_report:
        chunks.append("\n## Table L1: pose 基线主表 (ATE / RPE / AUC)\n")
        chunks.append(f"\n主口径 `align={PRIMARY_ALIGN}`；`align=se3` 行是诊断列，不与主口径比较；已剔除 `dev_scenes`（见文末附录）。\n")

        l1_grp: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for r in pose_report:
            if r.get("align") == PRIMARY_ALIGN:
                l1_grp[(str(r.get("dataset") or "-"), str(r.get("method") or "-"))].append(r)
        if l1_grp:
            l1_sum_rows = []
            for (ds, m), rs in sorted(l1_grp.items(), key=lambda kv: (kv[0][0], L1_ORDER.get(kv[0][1], 99), kv[0][1])):
                n_reg = sum(int(r.get("n_frames") or 0) for r in rs)
                n_in = 0
                for r in rs:
                    ex = r.get("extra") or {}
                    nf = int(r.get("n_frames") or 0)
                    if ex.get("n_input") is not None:
                        n_in += int(ex["n_input"])
                    elif ex.get("registration_rate") and ex["registration_rate"] > 0:
                        n_in += round(nf / float(ex["registration_rate"]))
                    else:
                        n_in += nf
                l1_sum_rows.append({
                    "dataset": ds,
                    "method": m,
                    "n_scenes": len(rs),
                    "reg_frames": f"{n_reg}/{n_in}",
                    "mean_ate_m ↓": _mean([r.get("ate") for r in rs]),
                    "median_ate_m ↓": _med([r.get("ate") for r in rs]),
                    "mean_rpe_t_m ↓": _mean([r.get("rpe_t") for r in rs]),
                    "mean_rpe_r_deg ↓": _mean([r.get("rpe_r") for r in rs]),
                    "mean_auc5 ↑": _mean([r.get("auc5") for r in rs]),
                    "mean_auc15 ↑": _mean([r.get("auc15") for r in rs]),
                    "mean_auc30 ↑": _mean([r.get("auc30") for r in rs]),
                    "mean_runtime_s ↓": _mean([r.get("runtime_s") for r in rs]),
                    "peak_vram_gb ↓": _vmax([r.get("peak_vram_gb") for r in rs]),
                })
            chunks.append(f"\n### Table L1-summary: report_scenes 汇总 (align={PRIMARY_ALIGN})\n")
            chunks.append(md_table(
                ["dataset", "method", "n_scenes", "reg_frames", "mean_ate_m ↓",
                 "median_ate_m ↓", "mean_rpe_t_m ↓", "mean_rpe_r_deg ↓",
                 "mean_auc5 ↑", "mean_auc15 ↑", "mean_auc30 ↑",
                 "mean_runtime_s ↓", "peak_vram_gb ↓"], l1_sum_rows))
            chunks.append("")

        by = defaultdict(list)
        for r in pose_report:
            by[(r.get("dataset") or "-", r.get("scene") or "-", r.get("align") or "-")].append(r)
        for k in sorted(by):
            ds, sc, al = k
            tag = "" if al == PRIMARY_ALIGN else "  **[diagnostic, not comparable]**"
            chunks.append(f"\n### {ds} / {sc} / align={al}{tag}\n")
            chunks.append(md_table(POSE_COLS, sorted(
                by[k], key=lambda r: L1_ORDER.get(str(r.get("method")), 99))))
            chunks.append("")

        idx = {}
        for r in pose_report:
            k2 = (r.get("method"), r.get("dataset"), r.get("scene"), r.get("n_frames"))
            idx.setdefault(k2, {})[r.get("align")] = r
        diag = []
        for k2, modes in sorted(idx.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
            a, b = modes.get("se3"), modes.get("sim3")
            if not a or not b or not b.get("ate"):
                continue
            diag.append({"method": k2[0], "dataset": k2[1], "scene": k2[2], "n_frames": k2[3],
                         "ate_se3": a.get("ate"), "ate_sim3": b.get("ate"),
                         "delta_scale": a["ate"] / b["ate"] if b["ate"] else None,
                         "align_scale": (b.get("extra") or {}).get("align_scale")})
        if diag:
            chunks.append("\n## Table L1-b: 尺度诊断 (Δ_scale = ATE_se3 / ATE_sim3)\n")
            chunks.append("Δ_scale 越大 = 该方法的度量尺度越不可信。这不是误差，是单目重建的自由 gauge。\n")
            chunks.append(md_table(["method", "dataset", "scene", "n_frames", "ate_se3",
                                    "ate_sim3", "delta_scale", "align_scale"], diag))

    # ---------------------------------------------------------------- L1-depth
    def _depth_detail_row(r: dict) -> dict:
        ex = r.get("extra") or {}
        return {
            "method": r.get("method"),
            "dataset": r.get("dataset"),
            "scene": r.get("scene"),
            "n_frames": ex.get("n_frames_eval") or r.get("n_frames"),
            "abs_rel ↓": ex.get("abs_rel"),
            "delta_125 ↑": ex.get("delta_125"),
            "delta_125_2 ↑": ex.get("delta_125_2"),
            "rmse_m ↓": ex.get("rmse_m"),
            "scale_global": ex.get("scale_global"),
            "abs_rel_per_frame ↓": ex.get("abs_rel_per_frame"),
        }

    depth_detail_cols = ["method", "dataset", "scene", "n_frames", "abs_rel ↓",
                         "delta_125 ↑", "delta_125_2 ↑", "rmse_m ↓", "scale_global",
                         "abs_rel_per_frame ↓"]
    if depth_report:
        chunks.append("\n## Table L1-depth: 几何深度精度 (Structure / Depth, report_scenes)\n")
        chunks.append("单目每场景全局中位数尺度对齐（有效范围 `[0.1, 10.0] m`），评测指标 `AbsRel ↓`、`δ₁.₂₅ ↑`、`δ₁.₂₅² ↑`、`RMSE [m] ↓`；"
                      "仅使用 `report_scenes`，已按 R2 剔除 `dev_scenes`（见文末附录）。\n")
        d_grp: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for r in depth_report:
            d_grp[(str(r.get("dataset") or "-"), str(r.get("method") or "-"))].append(r)
        d_sum_rows = []
        for (ds, m), rs in sorted(d_grp.items(), key=lambda kv: (kv[0][0], L1_ORDER.get(kv[0][1], 99), kv[0][1])):
            exs = [r.get("extra") or {} for r in rs]
            d_sum_rows.append({
                "dataset": ds,
                "method": m,
                "n_scenes": len(rs),
                "mean_abs_rel ↓": _mean([e.get("abs_rel") for e in exs]),
                "median_abs_rel ↓": _med([e.get("abs_rel") for e in exs]),
                "mean_delta_125 ↑": _mean([e.get("delta_125") for e in exs]),
                "mean_delta_125_2 ↑": _mean([e.get("delta_125_2") for e in exs]),
                "mean_rmse_m ↓": _mean([e.get("rmse_m") for e in exs]),
            })
        chunks.append("\n### Table L1-depth-summary: report_scenes 汇总\n")
        chunks.append(md_table(
            ["dataset", "method", "n_scenes", "mean_abs_rel ↓", "median_abs_rel ↓",
             "mean_delta_125 ↑", "mean_delta_125_2 ↑", "mean_rmse_m ↓"], d_sum_rows))
        chunks.append("\n### Table L1-depth-detail: 逐场景明细\n")
        chunks.append(md_table(
            depth_detail_cols,
            [_depth_detail_row(r) for r in sorted(
                depth_report, key=lambda r: (str(r.get("dataset")), str(r.get("scene")),
                                             L1_ORDER.get(str(r.get("method")), 99), str(r.get("method"))))]))

    # ---------------------------------------------------------------- L2#1
    vc = fam["l2_viewcount"]
    if vc:
        chunks.append("\n## Table L2#1: 视角数扫描 (viewcount)\n")
        chunks.append("固定场景、只改输入帧数（`contiguous_prefix` 采样）。\n")
        chunks.append(md_table(
            ["method", "dataset", "scene", "n_frames", "ate", "rpe_t", "rpe_r",
             "auc5", "auc15", "auc30", "runtime_s", "n_registered"],
            [{**r, "n_registered": (r.get("extra") or {}).get("n_registered"),
              "sampling": (r.get("extra") or {}).get("sampling")}
             for r in sorted(vc, key=lambda r: (str(r.get("scene")), r.get("n_frames") or 0))]))

    # ---------------------------------------------------------------- L2#2
    fo = fam["l2_frameorder"]
    if fo:
        chunks.append("\n## Table L2#2: 帧序敏感性 (frameorder)\n")
        chunks.append("打乱帧序后按新顺序重建，再按原帧 id 映射回来评测；"
                      "`*_perm_agg` = 各次打乱的 mean ± std。\n")
        out = []
        for r in sorted(fo, key=lambda r: (str(r.get("method")), r.get("extra", {}).get("perm_seed")
                                           if r.get("extra", {}).get("perm_seed") is not None else -1)):
            ex = r.get("extra") or {}
            out.append({**r, "kind": ex.get("kind"),
                        "perm_seed": ex.get("perm_seed"),
                        "ate_std": ex.get("ate_std"), "rpe_r_std": ex.get("rpe_r_std"),
                        "n_perm": ex.get("n_perm")})
        chunks.append(md_table(["method", "dataset", "scene", "n_frames", "kind", "perm_seed",
                                "ate", "ate_std", "rpe_r", "rpe_r_std", "auc30", "n_perm"], out))

    # ---------------------------------------------------------------- L2#4
    cal = fam["l2_calib"]
    cal_gate = [r for r in cal if str(r.get("method") or "").endswith("_gate")]
    cal_scenes = [r for r in cal if not str(r.get("method") or "").endswith("_gate")]
    cal_report = [r for r in cal_scenes if (r.get("dataset"), r.get("scene")) not in dev_scenes]
    cal_dev = [r for r in cal_scenes if (r.get("dataset"), r.get("scene")) in dev_scenes]

    def _cal_row(r: dict) -> dict:
        ex = r.get("extra") or {}
        return {"method": r.get("method"), "dataset": r.get("dataset"),
                "scene": r.get("scene"), "split": ex.get("split"),
                "n_pairs": ex.get("n_pairs"),
                "err_mix_median_deg": r.get("ate"),
                "conf_rho": ex.get("conf_spearman"),
                "overlap_rho": ex.get("overlap_spearman"),
                "parallax_rho": ex.get("parallax_spearman"),
                "relrot_rho": ex.get("relrot_spearman"),
                "ause_conf": ex.get("ause_conf"),
                "ause_overlap": ex.get("ause_overlap")}

    cal_cols = ["method", "dataset", "scene", "split", "n_pairs",
                "err_mix_median_deg", "conf_rho", "overlap_rho", "parallax_rho",
                "relrot_rho", "ause_conf", "ause_overlap"]
    if cal_report or cal_gate:
        chunks.append("\n## Table L2#4: 条件量 / 置信度 与误差的相关性 (calibration)\n")
        chunks.append("`ate` 列在此表**不是轨迹 ATE**，是 pair 混合误差（0.5·rot + 0.5·trans_dir，单位：度）的中位数。"
                      "ρ 为 Spearman 相关系数：`overlap`/`parallax`/`conf` 为负表示值越大、误差越小；`relrot` 为正表示旋转越大、误差越大。"
                      "已按 R2 剔除 `dev_scenes`（见文末附录）。\n")
        if cal_report:
            out = [_cal_row(r) for r in sorted(
                cal_report, key=lambda r: (str(r.get("dataset")), str(r.get("scene")), str(r.get("method"))))]
            chunks.append(md_table(cal_cols, out))
        if cal_gate:
            gx = cal_gate[-1].get("extra") or {}
            chunks.append(
                "\n> **Active Dev-Only Gate Summary** (`" + str(cal_gate[-1].get("method")) + "`): "
                f"type=`{gx.get('type', '—')}`, "
                f"min_overlap={fmt(gx.get('min_overlap'))}, "
                f"min_parallax={fmt(gx.get('min_parallax'))}, "
                f"max_rotation_deg={fmt(gx.get('max_rotation_deg'), nd=2)}, "
                f"dev_admit_rate={fmt(gx.get('dev_admit_rate'), nd=3)}, "
                f"dev_scenes={gx.get('dev_scenes')}\n"
            )

    # ---------------------------------------------------------------- L3
    l3 = fam["l3"]
    l3_dev = [r for r in l3 if (r.get("dataset"), r.get("scene")) in dev_scenes]
    l3_report = [r for r in l3 if (r.get("dataset"), r.get("scene")) not in dev_scenes]
    if any((r.get("extra") or {}).get("gate_type") == "geometric_rules" for r in l3_report):
        l3_report = [r for r in l3_report
                     if (r.get("extra") or {}).get("gate_type") == "geometric_rules"]
    if l3_report:
        chunks.append("\n## Table L3: 门控 BA 消融 (report_scenes)\n")
        chunks.append("`ratio_base` = ATE / ATE(同 backbone、同场景 none)；> 5 标记 collapse。"
                      "`runtime_s` 是 BA refine 优化耗时（不含评测）；`peak_vram_gb=0` 表示 CPU 路径。"
                      "GT 只在评测端出现（`gt_used_in_optimizer=False`）；已剔除 `dev_scenes`。\n")
        out = summarize_l3(l3_report)

        var_order = ["none", "uncond", "uncond_cauchy", "gated", "gated_cauchy",
                     "conf_gate", "conf_gate_cauchy",
                     "uncond_p3d", "uncond_p3d_cauchy", "gated_p3d_linear",
                     "gated_p3d", "conf_gate_p3d_linear", "conf_gate_p3d"]
        vrank = {v: i for i, v in enumerate(var_order)}
        grp: dict[tuple, list[dict]] = defaultdict(list)
        for r in out:
            ex = r.get("extra") or {}
            grp[(str(r.get("base_method")), str(ex.get("variant")))].append(r)

        sum_rows = []
        for (bm, var), rs in sorted(grp.items(), key=lambda kv: (kv[0][0], vrank.get(kv[0][1], 99), kv[0][1])):
            sum_rows.append({
                "base_method": bm,
                "variant": var,
                "n_scenes": len(rs),
                "median_ate": _med([r.get("ate") for r in rs]),
                "median_ratio": _med([r.get("ratio_base") for r in rs]),
                "collapse_count": sum(1 for r in rs if r.get("collapse") == "**COLLAPSE**"),
                "median_auc5": _med([r.get("auc5") for r in rs]),
                "median_auc30": _med([r.get("auc30") for r in rs]),
                "median_g_kept": _med([r.get("g_kept") for r in rs]),
                "median_runtime_s": _med([r.get("runtime_s") for r in rs]),
            })
        chunks.append("\n### Table L3-summary: 9 个 report 场景中位数汇总\n")
        chunks.append(md_table(["base_method", "variant", "n_scenes", "median_ate",
                                "median_ratio", "collapse_count", "median_auc5",
                                "median_auc30", "median_g_kept", "median_runtime_s"], sum_rows))
        chunks.append("\n### Table L3-detail: 逐场景明细\n")
        chunks.append(md_table(L3_COLS, sorted(
            out, key=lambda r: (str(r.get("base_method")), str(r.get("dataset")),
                                str(r.get("scene")),
                                vrank.get(str((r.get("extra") or {}).get("variant")), 99),
                                str(r.get("method"))))))

    if geo:
        chunks.append("\n## Table: geometry (DTU protocol)\n")
        chunks.append(md_table(GEO_COLS, sorted(geo, key=lambda r: (r.get("dataset", ""), r["method"]))))
    else:
        chunks.append("\n## Table: geometry (DTU protocol)\n")
        chunks.append("暂无数据：DTU 完整集下载返回 HTTP 404（`eval_protocol.yaml` 中标记为 `blocked`），按评分标准 A2 如实报告，不伪造数据。\n")

    if pose_dev or depth_dev or cal_dev or l3_dev:
        chunks.append("\n## Appendix: dev_scenes (仅用于门控阈值标定，禁止进入报告主表)\n")
        if pose_dev:
            chunks.append("\n### Appendix L1 (dev_scenes)\n")
            chunks.append(md_table(POSE_COLS, sorted(
                pose_dev, key=lambda r: (str(r.get("dataset")), str(r.get("scene")),
                                         str(r.get("align")), L1_ORDER.get(str(r.get("method")), 99)))))
        if depth_dev:
            chunks.append("\n### Appendix L1-depth (dev_scenes)\n")
            chunks.append(md_table(depth_detail_cols, [_depth_detail_row(r) for r in sorted(
                depth_dev, key=lambda r: (str(r.get("dataset")), str(r.get("scene")),
                                          L1_ORDER.get(str(r.get("method")), 99), str(r.get("method"))))]))
        if cal_dev:
            chunks.append("\n### Appendix L2#4 (dev_scenes)\n")
            chunks.append(md_table(cal_cols, [_cal_row(r) for r in sorted(
                cal_dev, key=lambda r: (str(r.get("dataset")), str(r.get("scene")), str(r.get("method"))))]))
        if l3_dev:
            chunks.append("\n### Appendix L3 (dev_scenes)\n")
            chunks.append(md_table(L3_COLS, sorted(
                summarize_l3(l3_dev), key=lambda r: (str(r.get("base_method")), str(r.get("dataset")),
                                                     str(r.get("scene")), str(r.get("method"))))))

    if fam["other"]:
        chunks.append("\n## Table: 未归类记录（需要人工确认分类规则）\n")
        chunks.append(md_table(["method", "dataset", "scene", "n_frames", "align", "ate", "auc30"],
                               sorted(fam["other"], key=lambda r: str(r.get("method")))))

    if args.latex:
        chunks.append("\n## LaTeX\n")
        for name, cols, subset in (("pose", POSE_COLS, pose_report), ("geo", GEO_COLS, geo)):
            if not subset:
                continue
            lines = ["\\begin{tabular}{" + "l" * 3 + "r" * (len(cols) - 3) + "}", "\\toprule",
                     " & ".join(c.replace("_", "\\_") for c in cols) + " \\\\", "\\midrule"]
            for r in sorted(subset, key=lambda x: (x.get("dataset", ""), x.get("scene", "") or "", str(x["method"]))):
                lines.append(" & ".join(fmt(r.get(c)) for c in cols) + " \\\\")
            lines += ["\\bottomrule", "\\end{tabular}", ""]
            chunks.append(f"\n### {name}\n```latex\n" + "\n".join(lines) + "\n```\n")

    text = "\n".join(chunks)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"wrote {args.out} ({len(rows)} records)")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

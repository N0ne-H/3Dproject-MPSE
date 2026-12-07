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
PROTOTYPE_VARIANTS = {"gated_p3d", "gated_lm"}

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

    pose = fam["l1"]
    geo = fam["geo"]

    chunks = ["# Auto-generated tables\n",
              f"source: `{args.results}` — {len(rows)} records",
              "| 实验族 | 行数 |", "|---|---|"]
    for k in sorted(fam):
        chunks.append(f"| {k} | {len(fam[k])} |")
    if n_proto:
        chunks.append(f"\n（已排除 {n_proto} 条 dev-only 原型记录："
                      f"{sorted(PROTOTYPE_VARIANTS)}，不进报告）")
    chunks.append("")

    # ---------------------------------------------------------------- L1 主表
    if pose:
        by = defaultdict(list)
        for r in pose:
            by[key(r)].append(r)
        chunks.append("\n## Table L1: pose 基线主表 (ATE / RPE / AUC)\n")
        chunks.append(f"\n主口径 `align={PRIMARY_ALIGN}`；`align=se3` 行是诊断列，不与主口径比较。\n")
        for k in sorted(by):
            ds, sc, nf, al = k
            tag = "" if al == PRIMARY_ALIGN else "  **[diagnostic, not comparable]**"
            chunks.append(f"\n### {ds} / {sc} / n_frames={nf} / align={al}{tag}\n")
            chunks.append(md_table(POSE_COLS, sorted(
                by[k], key=lambda r: L1_ORDER.get(str(r.get("method")), 99))))
            chunks.append("")

        idx = {}
        for r in pose:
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
    if cal:
        chunks.append("\n## Table L2#4: 条件量 / 置信度 与误差的相关性 (calibration)\n")
        chunks.append("`ate` 列在此表**不是轨迹 ATE**，是 pair 混合误差（0.5·rot + 0.5·trans_dir，单位：度）的中位数。"
                      "ρ 为 Spearman（负数 = 该量越“像坏对”越大，越接近 +1 越好）。\n")
        out = []
        for r in cal:
            ex = r.get("extra") or {}
            out.append({"method": r.get("method"), "dataset": r.get("dataset"),
                        "scene": r.get("scene"), "split": ex.get("split"),
                        "n_pairs": ex.get("n_pairs"),
                        "err_mix_median_deg": r.get("ate"),
                        "conf_rho": ex.get("conf_spearman"),
                        "overlap_rho": ex.get("overlap_spearman"),
                        "parallax_rho": ex.get("parallax_spearman"),
                        "relrot_rho": ex.get("relrot_spearman"),
                        "ause_conf": ex.get("ause_conf"),
                        "ause_overlap": ex.get("ause_overlap")})
        chunks.append(md_table(["method", "dataset", "scene", "split", "n_pairs",
                                "err_mix_median_deg", "conf_rho", "overlap_rho", "parallax_rho",
                                "relrot_rho", "ause_conf", "ause_overlap"], out))

    # ---------------------------------------------------------------- L3
    l3 = fam["l3"]
    if l3:
        chunks.append("\n## Table L3: 门控 BA 消融\n")
        chunks.append("`ratio_base` = ATE / ATE(同 backbone、同场景 none)；> 5 标记 collapse。"
                      "`runtime_s` 是 BA refine 优化耗时（不含评测）；`peak_vram_gb=0` 表示 CPU 路径。"
                      "GT 只在评测端出现（`gt_used_in_optimizer=False`）。"
                      "注意 `g_kept=0` 表示门控（`tau_g` 硬筛）把该场景的 pair 全部剔除，"
                      "此时 gated 变体只余先验项、退化为 no-op，`ratio_base=1.0` 是「没动过」，"
                      "不能读成「BA 无害」；这类行需与同场景 `uncond` 一并看。\n")
        out = summarize_l3(l3)
        chunks.append(md_table(L3_COLS, sorted(
            out, key=lambda r: (str(r.get("base_method")), str(r.get("dataset")),
                                str(r.get("scene")), str(r.get("method"))))))

    if geo:
        chunks.append("\n## Table: geometry (DTU protocol)\n")
        chunks.append(md_table(GEO_COLS, sorted(geo, key=lambda r: (r.get("dataset", ""), r["method"]))))

    if fam["other"]:
        chunks.append("\n## Table: 未归类记录（需要人工确认分类规则）\n")
        chunks.append(md_table(["method", "dataset", "scene", "n_frames", "align", "ate", "auc30"],
                               sorted(fam["other"], key=lambda r: str(r.get("method")))))

    if args.latex:
        chunks.append("\n## LaTeX\n")
        for name, cols, subset in (("pose", POSE_COLS, pose), ("geo", GEO_COLS, geo)):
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

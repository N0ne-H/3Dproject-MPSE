#!/usr/bin/env python3
"""Build figures (PNG) from results/*.jsonl with matplotlib.

只用已经落盘的 results/*.jsonl，不触发任何重跑（零 GPU）。
复用 track2.make_tables 的 load/classify/dedupe，保证图与表同源、口径一致。

覆盖方案 §6.1 的 8 图里当前数据**已支持**的 4 张：
  * fig1  L3 门控 BA 消融（各变体 ATE 相对基线比值；uncond 的 collapse 是必报负结果）
  * fig2  视角数扫描曲线（固定场景，只改输入帧数）
  * fig3  尺度诊断 Δ_scale = ATE_se3 / ATE_sim3（主口径 sim3 的合法性证据）
  * fig4  帧序敏感性（打乱帧序后按原帧 id 映射回来；identity vs N 次随机）

    python -m track2.make_figures --results results --outdir docs/figs
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 无显示环境（远端 ssh）必须
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from track2.make_tables import (  # noqa: E402
    L1_ORDER, PRIMARY_ALIGN, classify, dedupe, key, load, load_dev_scenes, summarize_l3,
)

# 图里含中文标题，必须挑一个装了 CJK 字形的字体，否则出豆腐块。
# 本机（macOS）与远端（Linux Noto CJK）都要能命中。
CJK_FONTS = ("Noto Sans CJK SC", "Noto Serif CJK SC", "Noto Sans CJK JP",
             "Source Han Sans SC", "WenQuanYi Zen Hei", "WenQuanYi Micro Hei",
             "PingFang SC", "Heiti SC", "STHeiti", "Songti SC", "Arial Unicode MS")


def setup_font() -> str | None:
    from matplotlib import font_manager

    have = {f.name for f in font_manager.fontManager.ttflist}
    for name in CJK_FONTS:
        if name in have:
            matplotlib.rcParams["font.sans-serif"] = [name, "DejaVu Sans"]
            matplotlib.rcParams["axes.unicode_minus"] = False
            return name
    print("[font] no CJK font found; Chinese labels may render as boxes")
    return None

# L3 变体的呈现顺序（none 是基线，放最左）
L3_ORDER = ["none", "uncond", "uncond_cauchy", "conf_gate", "conf_gate_cauchy", "gated",
            "gated_conf", "gated_cauchy", "gated_scale", "gated_init_b",
            "uncond_p3d", "uncond_p3d_cauchy", "gated_p3d_linear",
            "conf_gate_p3d_linear", "conf_gate_p3d", "gated_p3d"]
L3_LABEL = {"none": "none\n(基线)", "uncond": "uncond", "uncond_cauchy": "uncond\ncauchy",
            "conf_gate": "conf\ngate", "conf_gate_cauchy": "conf\ncauchy",
            "gated": "gated", "gated_conf": "gated\n+conf",
            "gated_cauchy": "gated\n+cauchy", "gated_scale": "gated\n+scale",
            "gated_init_b": "gated\ninit-B",
            "uncond_p3d": "uncond\np3d", "uncond_p3d_cauchy": "uncond\np3d(cau)",
            "gated_p3d_linear": "gated\np3d(lin)",
            "conf_gate_p3d_linear": "conf\np3d(lin)",
            "conf_gate_p3d": "conf\np3d", "gated_p3d": "gated\np3d"}


def short(scene) -> str:
    s = str(scene)
    return s.replace("rgbd_dataset_freiburg", "fr")


def _families(rows: list[dict]) -> dict[str, list[dict]]:
    fam: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        fam[classify(r)].append(r)
    for k in fam:
        fam[k] = dedupe(fam[k], k)
    return fam


# --------------------------------------------------------------------- fig1: L3
def fig_l3_ablation(rows: list[dict], outdir: Path, dpi: int) -> Path | None:
    dev_scenes = load_dev_scenes()
    l3 = dedupe([r for r in rows if classify(r) == "l3"
                 and (r.get("dataset"), r.get("scene")) not in dev_scenes], "l3")
    if any((r.get("extra") or {}).get("gate_type") == "geometric_rules" for r in l3):
        l3 = [r for r in l3 if (r.get("extra") or {}).get("gate_type") == "geometric_rules"]
    if not l3:
        print("[fig1] no L3 rows, skipped")
        return None

    backbones = sorted({(r.get("extra") or {}).get("base_method") for r in l3
                        if (r.get("extra") or {}).get("base_method")})
    if not backbones:
        print("[fig1] L3 rows have no base_method, skipped")
        return None

    fig, axes = plt.subplots(1, len(backbones), figsize=(9.5 * len(backbones), 4.6),
                             sharey=True, squeeze=False)
    plotted = False
    for ax, backbone in zip(axes[0], backbones):
        subset = [r for r in l3 if (r.get("extra") or {}).get("base_method") == backbone]
        base: dict[tuple, float] = {}
        for r in subset:
            ex = r.get("extra") or {}
            k = (r.get("dataset"), r.get("scene"))
            if ex.get("variant") == "none" and r.get("ate") is not None:
                base[k] = r["ate"]
        for r in subset:
            ex = r.get("extra") or {}
            k = (r.get("dataset"), r.get("scene"))
            if k not in base and ex.get("base_ate") is not None:
                base[k] = ex["base_ate"]

        ratios: dict[str, list[float]] = defaultdict(list)
        for r in subset:
            ex = r.get("extra") or {}
            variant = ex.get("variant")
            k = (r.get("dataset"), r.get("scene"))
            if variant is None or r.get("ate") is None or not base.get(k):
                continue
            ratios[variant].append(r["ate"] / base[k])

        order = [v for v in L3_ORDER if v in ratios]
        if not order:
            ax.set_visible(False)
            continue
        plotted = True
        xs = np.arange(len(order))
        med = [float(np.median(ratios[v])) for v in order]
        cols = ["#4c72b0" if v == "none"
                else ("#c44e52" if v in ("uncond", "uncond_p3d")
                      else ("#dd8452" if v in ("gated", "conf_gate", "gated_p3d_linear", "conf_gate_p3d_linear")
                            else "#55a868"))
                for v in order]
        ax.bar(xs, med, color=cols, alpha=0.85, width=0.6, zorder=2)
        for i, variant in enumerate(order):
            values = ratios[variant]
            ax.scatter(np.full(len(values), xs[i]) + np.linspace(-0.12, 0.12, len(values)),
                       values, s=14, color="k", alpha=0.55, zorder=3)
        ax.axhline(1.0, color="gray", ls="--", lw=1, zorder=1)
        ax.axhline(5.0, color="#c44e52", ls=":", lw=1, zorder=1)
        ax.text(len(order) - 0.5, 1.05, "基线 = 1.0", ha="right", va="bottom",
                fontsize=8, color="gray")
        ax.text(len(order) - 0.5, 5.2, "collapse 阈值 = 5.0", ha="right", va="bottom",
                fontsize=8, color="#c44e52")
        ax.set_yscale("log")
        ax.set_xticks(xs)
        ax.set_xticklabels([L3_LABEL.get(v, v) for v in order], fontsize=7.5, rotation=20, ha="right")
        ax.set_ylabel("ATE / ATE(同 backbone 基线)   [log]")
        ax.set_title(f"{backbone}: L3 BA 消融\n(点=单个场景；柱=中位数)", fontsize=10)
        n_pose = len({(r.get("dataset"), r.get("scene")) for r in subset})
        ax.text(0.01, 0.98, f"{n_pose} 个 report 场景（不含 dev）；门控阈值仅来自 dev",
                transform=ax.transAxes, fontsize=8, va="top", color="#555")
        ax.grid(axis="y", alpha=0.3, zorder=0)

    if not plotted:
        print("[fig1] no computable ratios, skipped")
        plt.close(fig)
        return None
    fig.tight_layout()
    out = outdir / "fig1_l3_ablation.png"
    fig.savefig(out, dpi=dpi)
    plt.close(fig)
    print(f"[fig1] wrote {out}")
    return out


# --------------------------------------------------------------- fig2: viewcount
def fig_viewcount(rows: list[dict], outdir: Path, dpi: int) -> Path | None:
    vc = [r for r in rows if classify(r) == "l2_viewcount" and r.get("ate")]
    if not vc:
        print("[fig2] no viewcount rows, skipped")
        return None

    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in vc:
        groups[(r.get("method"), r.get("dataset"), r.get("scene"))].append(r)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))
    cmap = plt.get_cmap("tab10")
    for i, (k, rs) in enumerate(sorted(groups.items(), key=lambda kv: tuple(str(x) for x in kv[0]))):
        rs = sorted(rs, key=lambda r: r.get("n_frames") or 0)
        n = [r["n_frames"] for r in rs]
        ate = [r.get("ate") for r in rs]
        auc = [r.get("auc30") for r in rs]
        lbl = f"{k[0]} / {short(k[2])}"
        c = cmap(i % 10)
        ax1.plot(n, auc, "o-", color=c, label=lbl, lw=1.5, ms=4)
        ax2.plot(n, ate, "o-", color=c, label=lbl, lw=1.5, ms=4)

    for ax, ylab, title in ((ax1, "AUC@30", "视角数 vs AUC@30（↑好）"),
                            (ax2, "ATE [m]", "视角数 vs ATE（↓好）")):
        ax.set_xscale("log")
        ax.set_xlabel("输入帧数 n_frames [log]")
        ax.set_ylabel(ylab)
        ax.set_title(title, fontsize=10)
        ax.grid(alpha=0.3)
    if len(groups) > 1:
        ax1.legend(fontsize=7, loc="lower right")
    ax2.text(0.02, 0.02, "n<10 时 AUC 只由极少数 pair 决定",
             transform=ax2.transAxes, fontsize=7, color="#c44e52")
    fig.tight_layout()
    out = outdir / "fig2_viewcount.png"
    fig.savefig(out, dpi=dpi)
    plt.close(fig)
    print(f"[fig2] wrote {out}")
    return out


# ------------------------------------------------------- fig3: 尺度诊断 Δ_scale
def fig_scale(rows: list[dict], outdir: Path, dpi: int) -> Path | None:
    import statistics

    dev_scenes = load_dev_scenes()
    l1 = [r for r in dedupe([r for r in rows if classify(r) == "l1"], "l1")
          if (r.get("dataset"), r.get("scene")) not in dev_scenes]
    if not l1:
        print("[fig3] no L1 rows, skipped")
        return None

    pair: dict[tuple, dict] = defaultdict(dict)
    for r in l1:
        k = (r.get("method"), r.get("dataset"), r.get("scene"), r.get("n_frames"))
        pair[k][r.get("align")] = r

    items = []
    for k, modes in sorted(
        pair.items(),
        key=lambda kv: (L1_ORDER.get(str(kv[0][0]), 99), str(kv[0][1]), str(kv[0][2])),
    ):
        a, b = modes.get("se3"), modes.get("sim3")
        if not a or not b or not a.get("ate") or not b.get("ate"):
            continue
        items.append((k, a["ate"], b["ate"]))
    if not items:
        print("[fig3] no se3/sim3 pairs, skipped")
        return None

    def _short_sc(sc: str) -> str:
        s = short(sc)
        return s.replace("fr3_long_office_household", "fr3_office")

    labels = [_short_sc(k[2]) for k, _, _ in items]
    ate_se3 = [x[1] for x in items]
    ate_sim3 = [x[2] for x in items]

    fig, (ax, axr) = plt.subplots(1, 2, figsize=(14.2, 4.9),
                                  gridspec_kw={"width_ratios": [2.5, 1.15]})
    xs = np.arange(len(items))
    w = 0.38
    ax.bar(xs - w / 2, ate_se3, w, label="ATE(se3) [diagnostic]", color="#c44e52", alpha=0.88)
    ax.bar(xs + w / 2, ate_sim3, w, label="ATE(sim3) [primary]", color="#4c72b0", alpha=0.88)
    for i, (k, s3, sm) in enumerate(items):
        ax.text(xs[i], max(s3, sm) * 1.28, f"×{s3 / sm:.0f}", ha="center", va="bottom",
                fontsize=6.8, color="#222")

    # Group separators and headers by method (COLMAP / VGGT / VGGT-Ω)
    method_disp = {"colmap": "COLMAP", "vggt": "VGGT-1B", "vggt_omega": "VGGT-Ω"}
    spans: dict[str, list[int]] = defaultdict(list)
    for i, (k, _, _) in enumerate(items):
        spans[str(k[0])].append(i)
    y_top = max(ate_se3) * 5.2
    y_bot = min(ate_sim3) * 0.55
    ax.set_yscale("log")
    ax.set_ylim(y_bot, y_top)
    ordered_methods = list(spans.keys())
    for idx_m, m in enumerate(ordered_methods):
        idxs = spans[m]
        mid = 0.5 * (idxs[0] + idxs[-1])
        ax.text(mid, y_top * 0.62, method_disp.get(m, m), ha="center", va="center",
                fontsize=9, fontweight="bold", color="#1b365d",
                bbox=dict(boxstyle="round,pad=0.22", fc="#f1f5f9", ec="#cbd5e1", lw=0.8))
        if idx_m > 0:
            ax.axvline(idxs[0] - 0.5, color="#64748b", ls="--", lw=1.0, alpha=0.7)

    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7.5, rotation=38, ha="right", rotation_mode="anchor")
    ax.set_ylabel("ATE [m, log]")
    ax.set_title("尺度口径诊断：同一重建，换对齐方式差多少 (9 report 场景)", fontsize=10)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.56, 0.87), ncol=2, framealpha=0.95)
    ax.grid(axis="y", alpha=0.3)

    # Right panel: median Δ_scale grouped by method × dataset
    ds_list = ["7scenes", "tum_rgbd"]
    ds_labels = {"7scenes": "7-Scenes (6 场景中位数)", "tum_rgbd": "TUM-RGBD (3 场景中位数)"}
    ds_colors = {"7scenes": "#4c72b0", "tum_rgbd": "#dd8452"}
    m_list = [m for m in ("colmap", "vggt", "vggt_omega") if m in spans]
    xr = np.arange(len(m_list))
    wr = 0.34
    max_med = 1.0
    for j, ds in enumerate(ds_list):
        meds = []
        for m in m_list:
            vals = [s3 / sm for k, s3, sm in items if k[0] == m and k[1] == ds]
            meds.append(statistics.median(vals) if vals else 0.0)
        max_med = max(max_med, max(meds, default=1.0))
        bars = axr.bar(xr + (j - 0.5) * wr, meds, wr, label=ds_labels[ds],
                       color=ds_colors[ds], alpha=0.88)
        for bx, val in zip(bars, meds):
            if val > 0:
                axr.text(bx.get_x() + bx.get_width() / 2, val * 1.18, f"{val:.1f}×",
                         ha="center", va="bottom", fontsize=8, fontweight="bold", color="#222")
    axr.set_yscale("log")
    axr.set_ylim(1.0, max_med * 3.8)
    axr.set_xticks(xr)
    axr.set_xticklabels([method_disp.get(m, m) for m in m_list], fontsize=9)
    axr.set_ylabel("中位 Δ_scale = ATE_se3 / ATE_sim3  [log]")
    axr.set_title("尺度不可信度汇总（AUC 两口径同值）", fontsize=10)
    axr.legend(fontsize=7.5, loc="upper right", framealpha=0.92)
    axr.grid(axis="y", alpha=0.3)

    fig.tight_layout()
    out = outdir / "fig3_scale_diagnosis.png"
    fig.savefig(out, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    print(f"[fig3] wrote {out}")
    return out


# -------------------------------------------------------- fig4: 帧序敏感性
def fig_frameorder(rows: list[dict], outdir: Path, dpi: int) -> Path | None:
    fo = [r for r in rows if classify(r) == "l2_frameorder"]
    if not fo:
        print("[fig4] no frameorder rows, skipped")
        return None

    groups: dict[tuple, dict] = defaultdict(dict)
    for r in fo:
        ex = r.get("extra") or {}
        # 注意：随机行 method 是 vggt_permK、聚合行是 vggt_perm_agg，
        # 同一场景的 identity / perm 不能按 method 分组，只能按 (dataset, scene)。
        k = (r.get("dataset"), r.get("scene"))
        kind = ex.get("kind")
        if kind == "identity":
            groups[k]["identity"] = r
        elif kind == "random":
            groups[k].setdefault("perms", []).append(r)
        elif kind == "aggregate(mean±std)":
            groups[k]["agg"] = r
    groups = {k: v for k, v in groups.items() if "identity" in v and v.get("perms")}
    if not groups:
        print("[fig4] no identity/perm groups, skipped")
        return None

    fig, ax = plt.subplots(figsize=(max(6.0, 1.6 * len(groups)), 4.2))
    for i, (k, g) in enumerate(sorted(groups.items(), key=lambda kv: tuple(str(x) for x in kv[0]))):
        ident = g["identity"]["ate"]
        perms = [r["ate"] for r in g["perms"]]
        xs = i + np.linspace(-0.18, 0.18, len(perms))
        ax.scatter(xs, perms, s=18, color="#55a868", alpha=0.8, zorder=3,
                   label="随机帧序 ×N" if i == 0 else None)
        ax.hlines(ident, i - 0.25, i + 0.25, color="#c44e52", lw=2.5, zorder=4,
                  label="identity（原帧序）" if i == 0 else None)
        ax.errorbar(i, float(np.mean(perms)), yerr=float(np.std(perms)),
                    fmt="none", ecolor="#333", capsize=4, lw=1.2, zorder=5)
        ax.text(i + 0.28, ident, f"std={np.std(perms):.1e}", fontsize=7, va="center",
                color="#555")
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([f"{k[0]}\n{short(k[1])}" for k in sorted(
        groups, key=lambda kk: tuple(str(x) for x in kk))], fontsize=8)
    ax.set_ylabel("ATE [m]")
    ax.set_title("帧序敏感性：打乱后按原帧 id 映射回来\n(红线=原序；点=各次随机；黑须=mean±std)",
                 fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    out = outdir / "fig4_frameorder.png"
    fig.savefig(out, dpi=dpi)
    plt.close(fig)
    print(f"[fig4] wrote {out}")
    return out


# --------------------------------------------------------- fig5: Pareto 成本图
def fig_pareto_cost(rows: list[dict], outdir: Path, dpi: int) -> Path | None:
    import statistics

    dev_scenes = load_dev_scenes()
    l1 = [r for r in dedupe([r for r in rows if classify(r) == "l1"], "l1")
          if (r.get("dataset"), r.get("scene")) not in dev_scenes
          and r.get("align") == PRIMARY_ALIGN
          and r.get("runtime_s") is not None and r.get("auc30") is not None]
    l3_raw = dedupe([r for r in rows if classify(r) == "l3"
                     and (r.get("dataset"), r.get("scene")) not in dev_scenes], "l3")
    if any((r.get("extra") or {}).get("gate_type") == "geometric_rules" for r in l3_raw):
        l3_raw = [r for r in l3_raw if (r.get("extra") or {}).get("gate_type") == "geometric_rules"]
    l3 = summarize_l3(l3_raw) if l3_raw else []
    if not l1 and not l3:
        print("[fig5] no L1/L3 cost rows, skipped")
        return None

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8))

    # Left: L1 Accuracy vs Runtime & VRAM across 9 report scenes
    style = {
        "colmap": ("#4c72b0", "o", "COLMAP (CPU)"),
        "vggt": ("#dd8452", "s", "VGGT-1B"),
        "vggt_omega": ("#55a868", "^", "VGGT-Ω"),
    }
    for m in ("colmap", "vggt", "vggt_omega"):
        rs = [r for r in l1 if r.get("method") == m]
        if not rs:
            continue
        col, mk, name = style[m]
        rts = [float(r["runtime_s"]) for r in rs]
        aucs = [float(r["auc30"]) for r in rs]
        ax1.scatter(rts, aucs, color=col, marker=mk, s=28, alpha=0.45, zorder=2)
        m_rt = statistics.mean(rts)
        m_auc = statistics.mean(aucs)
        med_ate = statistics.median([float(r["ate"]) for r in rs if r.get("ate") is not None])
        vram = max([float(r.get("peak_vram_gb") or 0.0) for r in rs])
        ax1.scatter([m_rt], [m_auc], color=col, marker="*", s=210, edgecolor="k",
                    linewidth=0.8, zorder=4, label=f"{name}: {m_rt:.1f}s, {vram:.1f}GB")
        if m == "vggt_omega":
            dx, dy, ha = 8, 14, "left"
        elif m == "vggt":
            dx, dy, ha = 10, 22, "left"
        else:
            dx, dy, ha = -6, -40, "center"
        ax1.annotate(f"{name}\n{m_rt:.1f}s | AUC30={m_auc:.3f}\nATE_med={med_ate:.3f}m | {vram:.1f}GB",
                     (m_rt, m_auc), xytext=(dx, dy), textcoords="offset points",
                     fontsize=7.5, ha=ha,
                     bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=col, alpha=0.9))
    ax1.set_xscale("log")
    ax1.set_ylim(0.68, 0.99)
    ax1.set_xlabel("单场景推理耗时 runtime_s [s, log]  (← 越快)")
    ax1.set_ylabel("相对位姿 AUC@30  (↑ 越高)")
    ax1.set_title("L1 精度–耗时–显存 Pareto 分布 (9 report 场景)", fontsize=10)
    ax1.grid(alpha=0.3)
    ax1.legend(fontsize=7.5, loc="lower left")

    # Right: L3 Cauchy BA Runtime vs Median Ratio
    cauchy_vars = ["uncond_cauchy", "conf_gate_cauchy", "gated_cauchy",
                   "uncond_p3d_cauchy", "conf_gate_p3d", "gated_p3d"]
    bm_style = {"vggt": ("#dd8452", "o", "VGGT backbone"),
                "vggt_omega": ("#55a868", "^", "VGGT-Ω backbone")}
    for bm, (col, mk, bname) in bm_style.items():
        pts = {}
        for v in cauchy_vars:
            rs = [r for r in l3 if r.get("base_method") == bm
                  and (r.get("extra") or {}).get("variant") == v
                  and r.get("runtime_s") is not None and r.get("ratio_base") is not None]
            if not rs:
                continue
            rt_m = statistics.median([float(r["runtime_s"]) for r in rs])
            rat_m = statistics.median([float(r["ratio_base"]) for r in rs])
            pts[v] = (rt_m, rat_m)
            is_best = (v == "gated_p3d")
            ax2.scatter([rt_m], [rat_m], color=col, marker="*" if is_best else mk,
                        s=180 if is_best else 55, edgecolor="k" if is_best else col,
                        zorder=4 if is_best else 3, label=bname if v == cauchy_vars[0] else None)
            lbl = v.replace("_cauchy", "(c)").replace("_p3d", "+p3d")
            ax2.annotate(lbl, (rt_m, rat_m), xytext=(4, 4 if bm == "vggt" else -10),
                         textcoords="offset points", fontsize=7, color="#333")
        if "uncond_p3d_cauchy" in pts and "gated_p3d" in pts:
            x0, y0 = pts["uncond_p3d_cauchy"]
            x1, y1 = pts["gated_p3d"]
            sp = x0 / max(x1, 1e-6)
            ax2.annotate("", xy=(x1, y1), xytext=(x0, y0),
                         arrowprops=dict(arrowstyle="->", color=col, lw=1.6, ls="--", alpha=0.85))
            ax2.text(0.5 * (x0 + x1), 0.5 * (y0 + y1) + (0.0003 if bm == "vggt" else -0.0005),
                     f"{sp:.2f}× 加速", fontsize=8, color=col, fontweight="bold", ha="center")
    ax2.axhline(1.0, color="gray", ls="--", lw=1.0, label="无精化基线 = 1.0")
    ylo, yhi = ax2.get_ylim()
    ax2.set_ylim(ylo - 0.0001, yhi + 0.0007)
    ax2.set_xlabel("BA 中位耗时 runtime_s [s]  (← 越快)")
    ax2.set_ylabel("中位 ATE / ATE(none)  (↓ 越好)")
    ax2.set_title("L3 鲁棒 BA：几何门控带来 2.0×–2.7× 加速 (0/9 collapse)", fontsize=10)
    ax2.grid(alpha=0.3)
    ax2.legend(fontsize=7.5, loc="upper left", ncol=3)

    fig.tight_layout()
    out = outdir / "fig5_pareto_cost.png"
    fig.savefig(out, dpi=dpi)
    plt.close(fig)
    print(f"[fig5] wrote {out}")
    return out


# --------------------------------------------------------- fig6: L2 校准图
def fig_l2_calibration(rows: list[dict], outdir: Path, dpi: int) -> Path | None:
    import statistics

    dev_scenes = load_dev_scenes()
    cal = [r for r in dedupe([r for r in rows if classify(r) == "l2_calib"], "l2_calib")
           if not str(r.get("method") or "").endswith("_gate")
           and (r.get("dataset"), r.get("scene")) not in dev_scenes]
    if not cal:
        print("[fig6] no L2 calibration report rows, skipped")
        return None
    cal = sorted(cal, key=lambda r: (str(r.get("dataset")), str(r.get("scene"))))
    labels = [f"{r['dataset'][:3]}/{short(r['scene']).replace('long_office_household', 'fr3_office')}"
              for r in cal] + ["Median"]

    rho_specs = [
        ("conf_spearman", "conf ρ", "#8172b3"),
        ("overlap_spearman", "overlap ρ", "#4c72b0"),
        ("parallax_spearman", "parallax ρ (强负相关)", "#55a868"),
        ("relrot_spearman", "relrot ρ", "#dd8452"),
    ]
    ause_specs = [
        ("ause_conf", "AUSE(conf)", "#8172b3"),
        ("ause_overlap", "AUSE(overlap)", "#4c72b0"),
        ("ause_neg_parallax", "AUSE(-parallax)", "#55a868"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.6))
    xs = np.arange(len(labels))
    w1 = 0.2
    for idx, (k, name, col) in enumerate(rho_specs):
        vals = [float((r.get("extra") or {}).get(k) or 0.0) for r in cal]
        vals.append(statistics.median(vals))
        ax1.bar(xs + (idx - 1.5) * w1, vals, w1, label=name, color=col, alpha=0.88)
    ax1.axhline(0.0, color="k", lw=0.9)
    ax1.axvline(len(cal) - 0.5, color="gray", ls="--", lw=0.8)
    ax1.set_xticks(xs)
    ax1.set_xticklabels(labels, fontsize=7.5, rotation=22, ha="right")
    ax1.set_ylabel("Spearman ρ (与 pair 误差)")
    ax1.set_title("L2#4 特征与 pair 误差相关性 (9 report 场景)", fontsize=10)
    ax1.grid(axis="y", alpha=0.3)
    ax1.legend(fontsize=7.5, loc="lower left")

    w2 = 0.25
    for idx, (k, name, col) in enumerate(ause_specs):
        vals = [float((r.get("extra") or {}).get(k) or 0.0) for r in cal]
        vals.append(statistics.median(vals))
        ax2.bar(xs + (idx - 1.0) * w2, vals, w2, label=name, color=col, alpha=0.88)
    ax2.axvline(len(cal) - 0.5, color="gray", ls="--", lw=0.8)
    ax2.set_xticks(xs)
    ax2.set_xticklabels(labels, fontsize=7.5, rotation=22, ha="right")
    ax2.set_ylabel("AUSE  (↓ 排序越准)")
    ax2.set_title("L2#4 稀疏化误差 AUSE (单靠置信度仍偏高)", fontsize=10)
    ax2.grid(axis="y", alpha=0.3)
    ax2.legend(fontsize=7.5, loc="upper left")

    fig.tight_layout()
    out = outdir / "fig6_l2_calibration.png"
    fig.savefig(out, dpi=dpi)
    plt.close(fig)
    print(f"[fig6] wrote {out}")
    return out


# --------------------------------------------------------- fig7: Failure Cases
def fig_failure_cases(rows: list[dict], outdir: Path, dpi: int) -> Path | None:
    import statistics
    from track2.export_view import umeyama

    dev_scenes = load_dev_scenes()
    vc = [r for r in dedupe([r for r in rows if classify(r) == "l2_viewcount"], "l2_viewcount")
          if r.get("scene") == "rgbd_dataset_freiburg3_long_office_household"]
    l1 = [r for r in dedupe([r for r in rows if classify(r) == "l1"], "l1")
          if r.get("dataset") == "7scenes" and r.get("scene") == "office"
          and r.get("align") == PRIMARY_ALIGN]
    l3_raw = dedupe([r for r in rows if classify(r) == "l3"
                     and (r.get("dataset"), r.get("scene")) not in dev_scenes], "l3")
    if any((r.get("extra") or {}).get("gate_type") == "geometric_rules" for r in l3_raw):
        l3_raw = [r for r in l3_raw if (r.get("extra") or {}).get("gate_type") == "geometric_rules"]
    l3_vggt = [r for r in summarize_l3(l3_raw) if r.get("base_method") == "vggt"]

    if not vc and not l3_vggt:
        print("[fig7] insufficient rows for failure cases, skipped")
        return None

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15.0, 4.5))

    # Panel A: COLMAP few-view failure
    for m, col, mk, lbl in (("colmap", "#c44e52", "o", "COLMAP (SfM)"),
                            ("vggt", "#4c72b0", "s", "VGGT (前馈)")):
        rs = sorted([r for r in vc if r.get("method") == m], key=lambda r: r.get("n_frames") or 0)
        if not rs:
            continue
        ns = [int(r["n_frames"]) for r in rs]
        rates = [float((r.get("extra") or {}).get("registration_rate") or 0.0) * 100.0 for r in rs]
        ax1.plot(ns, rates, marker=mk, color=col, lw=1.8, label=lbl)
        for n_i, rate_i in zip(ns, rates):
            if rate_i == 0.0:
                ax1.scatter([n_i], [0.0], marker="x", s=110, color="#c44e52", lw=2.5, zorder=5)
                ax1.annotate("0% FAIL", (n_i, 0.0), xytext=(0, 8), textcoords="offset points",
                             ha="center", fontsize=7.5, color="#c44e52", fontweight="bold")
    ax1.text(0.97, 0.12, "另见 7scenes/office:\nCOLMAP 仅注册 98/100 帧",
             transform=ax1.transAxes, ha="right", va="bottom", fontsize=7.5,
             bbox=dict(boxstyle="round,pad=0.3", fc="#fff8dc", ec="#c44e52", alpha=0.9))
    ax1.set_xscale("log")
    ax1.set_ylim(-8, 112)
    ax1.set_xlabel("输入视角数 n_frames [log]")
    ax1.set_ylabel("注册成功率 [%]  (↑ 越高)")
    ax1.set_title("Failure Case 1: COLMAP 少视角初始化失败\n(tum_rgbd / fr3_long_office)", fontsize=9.5)
    ax1.grid(alpha=0.3)
    ax1.legend(fontsize=7.5, loc="center right")

    # Panel B: 7scenes/office drift trajectory (X-Z top-down)
    gt_p = Path("data/7scenes/office/gt_poses.npy")
    l1_by_m = {r.get("method"): r for r in l1}
    if gt_p.exists():
        gt = np.load(gt_p)[:, :3, 3]
        ax2.plot(gt[:, 0], gt[:, 2], "k-", lw=2.0, label="GT (office)", zorder=4)
        for m, col, lbl in (("colmap", "#4c72b0", "COLMAP"),
                            ("vggt", "#dd8452", "VGGT"),
                            ("vggt_omega", "#55a868", "VGGT-Ω")):
            pr_p = Path(f"predictions/{m}/7scenes/office.npy")
            if not pr_p.exists():
                continue
            pr = np.load(pr_p)[:, :3, 3]
            ids_p = Path(f"predictions/{m}/7scenes/office.ids.npy")
            gt_sub = gt[np.load(ids_p).astype(int)] if ids_p.exists() else gt[:len(pr)]
            R, t, s = umeyama(pr, gt_sub, with_scale=True)
            pa = (s * (R @ pr.T)).T + t
            row = l1_by_m.get(m, {})
            ate_s = f"{row['ate']:.3f}m" if row.get("ate") is not None else f"{np.linalg.norm(pa - gt_sub, axis=1).mean():.3f}m"
            auc5_s = f"{row['auc5']:.3f}" if row.get("auc5") is not None else "—"
            n_reg = row.get("n_frames") or len(pr)
            ax2.plot(pa[:, 0], pa[:, 2], "-", lw=1.3, color=col, alpha=0.88,
                     label=f"{lbl} ({n_reg}/100): ATE={ate_s}, AUC5={auc5_s}")
        ax2.set_aspect("equal", adjustable="datalim")
        ax2.set_xlabel("X [m] (Sim3 对齐后)")
        ax2.set_ylabel("Z [m]")
        ax2.legend(fontsize=6.8, loc="best")
    else:
        ax2.text(0.5, 0.5, "未找到 7scenes/office 轨迹文件", ha="center", va="center",
                 transform=ax2.transAxes, fontsize=9)
    ax2.set_title("Failure Case 2: 难场景长程漂移与低 AUC@5\n(7scenes / office 俯视轨迹)", fontsize=9.5)
    ax2.grid(alpha=0.3)

    # Panel C: Unconditional linear BA collapse vs Cauchy + p3d + Gate
    sel_vars = ["none", "uncond", "gated", "uncond_p3d", "uncond_p3d_cauchy", "gated_p3d"]
    sel_lbls = ["none\n(基线)", "uncond\n(depth)", "gated\n(depth)", "uncond\n(p3d)",
                "uncond\np3d(cau)", "gated\np3d(cau)"]
    xs3 = np.arange(len(sel_vars))
    meds, col_counts, cols3 = [], [], []
    for i, v in enumerate(sel_vars):
        rs = [r for r in l3_vggt if (r.get("extra") or {}).get("variant") == v and r.get("ratio_base")]
        vals = [float(r["ratio_base"]) for r in rs]
        med = statistics.median(vals) if vals else 1.0
        nc = sum(1 for x in vals if x > 5.0)
        meds.append(med)
        col_counts.append(nc)
        cols3.append("#4c72b0" if v == "none" else ("#c44e52" if nc >= 5 else ("#dd8452" if med > 1.5 else "#55a868")))
        if vals:
            ax3.scatter(np.full(len(vals), xs3[i]) + np.linspace(-0.14, 0.14, len(vals)),
                        vals, s=16, color="k", alpha=0.55, zorder=3)
    ax3.bar(xs3, meds, color=cols3, alpha=0.85, width=0.56, zorder=2)
    y_lbl_top = max([max(float(r["ratio_base"]) for r in l3_vggt if r.get("ratio_base")), 10.0]) * 1.35
    for i, (med, nc) in enumerate(zip(meds, col_counts)):
        if i > 0:
            ax3.text(xs3[i], y_lbl_top, f"{med:.2f}×\n({nc}/9崩)",
                     ha="center", va="bottom", fontsize=7, color="#222",
                     bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#ccc", alpha=0.9))
    ax3.axhline(1.0, color="gray", ls="--", lw=1.0)
    ax3.axhline(5.0, color="#c44e52", ls=":", lw=1.0)
    ax3.set_yscale("log")
    ax3.set_ylim(0.5, y_lbl_top * 2.8)
    ax3.set_xticks(xs3)
    ax3.set_xticklabels(sel_lbls, fontsize=7.5)
    ax3.set_ylabel("ATE / ATE(none)  [log]  (↓ 越好)")
    ax3.set_title("Failure Case 3: 无条件线性 BA 崩塌 (6.4×)\n与 Cauchy+p3d+门控 修复 (vggt 9 场景)", fontsize=9.5)
    ax3.grid(axis="y", alpha=0.3)

    fig.tight_layout()
    out = outdir / "fig7_failure_cases.png"
    fig.savefig(out, dpi=dpi)
    plt.close(fig)
    print(f"[fig7] wrote {out}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=Path("results"))
    ap.add_argument("--outdir", type=Path, default=Path("docs/figs"))
    ap.add_argument("--dpi", type=int, default=150)
    args = ap.parse_args(argv)

    rows = load(args.results)
    if not rows:
        raise SystemExit(f"no jsonl under {args.results}")
    args.outdir.mkdir(parents=True, exist_ok=True)

    font = setup_font()
    print(f"loaded {len(rows)} records from {args.results}"
          f" (primary align={PRIMARY_ALIGN}; font={font})")
    made = [fig_l3_ablation(rows, args.outdir, args.dpi),
            fig_viewcount(rows, args.outdir, args.dpi),
            fig_scale(rows, args.outdir, args.dpi),
            fig_frameorder(rows, args.outdir, args.dpi),
            fig_pareto_cost(rows, args.outdir, args.dpi),
            fig_l2_calibration(rows, args.outdir, args.dpi),
            fig_failure_cases(rows, args.outdir, args.dpi)]
    n = sum(1 for m in made if m)
    print(f"done: {n} figure(s) -> {args.outdir}")
    return 0 if n else 1


if __name__ == "__main__":
    sys.exit(main())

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

from track2.make_tables import L1_ORDER, PRIMARY_ALIGN, classify, dedupe, key, load  # noqa: E402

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
L3_ORDER = ["none", "uncond", "gated", "gated_conf", "gated_cauchy", "gated_scale",
            "gated_init_b"]
L3_LABEL = {"none": "none\n(基线)", "uncond": "uncond", "gated": "gated",
            "gated_conf": "gated\n+conf", "gated_cauchy": "gated\n+cauchy",
            "gated_scale": "gated\n+scale", "gated_init_b": "gated\ninit-B"}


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
    l3 = dedupe([r for r in rows if classify(r) == "l3"], "l3")
    if not l3:
        print("[fig1] no L3 rows, skipped")
        return None

    backbones = sorted({(r.get("extra") or {}).get("base_method") for r in l3
                        if (r.get("extra") or {}).get("base_method")})
    if not backbones:
        print("[fig1] L3 rows have no base_method, skipped")
        return None

    fig, axes = plt.subplots(1, len(backbones), figsize=(7.2 * len(backbones), 4.2),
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
        cols = ["#4c72b0" if v == "none" else ("#c44e52" if v == "uncond" else "#55a868")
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
        ax.set_xticklabels([L3_LABEL.get(v, v) for v in order], fontsize=8)
        ax.set_ylabel("ATE / ATE(同 backbone 基线)   [log]")
        ax.set_title(f"{backbone}: L3 BA 消融\n(点=单个场景；柱=中位数)", fontsize=10)
        n_pose = len({(r.get("dataset"), r.get("scene")) for r in subset})
        ax.text(0.01, 0.98, f"{n_pose} 个场景；门控权重仅来自 dev 场景",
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
    l1 = [r for r in rows if classify(r) == "l1"]
    if not l1:
        print("[fig3] no L1 rows, skipped")
        return None

    pair: dict[tuple, dict] = defaultdict(dict)
    for r in l1:
        k = (r.get("method"), r.get("dataset"), r.get("scene"), r.get("n_frames"))
        pair[k][r.get("align")] = r

    items = []
    for k, modes in sorted(pair.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
        a, b = modes.get("se3"), modes.get("sim3")
        if not a or not b or not a.get("ate") or not b.get("ate"):
            continue
        items.append((k, a["ate"], b["ate"]))
    if not items:
        print("[fig3] no se3/sim3 pairs, skipped")
        return None

    labels = [f"{k[0]}\n{short(k[2])}" for k, _, _ in items]
    ate_se3 = [x[1] for x in items]
    ate_sim3 = [x[2] for x in items]

    fig, (ax, axr) = plt.subplots(1, 2, figsize=(11.0, 4.2),
                                  gridspec_kw={"width_ratios": [2.4, 1.0]})
    xs = np.arange(len(items))
    w = 0.38
    ax.bar(xs - w / 2, ate_se3, w, label="ATE(se3) [diagnostic]", color="#c44e52", alpha=0.85)
    ax.bar(xs + w / 2, ate_sim3, w, label="ATE(sim3) [primary]", color="#4c72b0", alpha=0.85)
    for i, (k, s3, sm) in enumerate(items):
        ax.text(xs[i], max(s3, sm) * 1.35, f"×{s3 / sm:.0f}", ha="center", fontsize=8)
    ax.set_yscale("log")
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=7)
    ax.set_ylabel("ATE [log]")
    ax.set_title("尺度口径诊断：同一重建，换对齐方式差多少", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)

    axr.bar(xs, [s3 / sm for _, s3, sm in items], color="#8172b3", alpha=0.85)
    axr.set_yscale("log")
    axr.set_xticks(xs)
    axr.set_xticklabels([("" if i % 2 else k[0][:2]) for i, (k, _, _) in enumerate(items)],
                        fontsize=6)
    axr.set_ylabel("Δ_scale = ATE_se3 / ATE_sim3  [log]")
    axr.set_title("尺度不可信度", fontsize=10)
    axr.grid(axis="y", alpha=0.3)
    axr.text(0.97, 0.97, "AUC 尺度不变\n(两口径同值)", transform=axr.transAxes,
             fontsize=7, ha="right", va="top", color="#555")
    fig.tight_layout()
    out = outdir / "fig3_scale_diagnosis.png"
    fig.savefig(out, dpi=dpi)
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
            fig_frameorder(rows, args.outdir, args.dpi)]
    n = sum(1 for m in made if m)
    print(f"done: {n} figure(s) -> {args.outdir}")
    return 0 if n else 1


if __name__ == "__main__":
    sys.exit(main())

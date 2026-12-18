#!/usr/bin/env python3
"""Read-only Structure / Depth evaluation against ground-truth RGB-D depth maps.

Computes standard monocular median-scaled depth metrics (`abs_rel`, `delta_125`,
`delta_125_2`, `rmse_m`) from existing `predictions/<method>/<dataset>/<scene>.raw.npz`
without re-running inference or touching any L1 pose / L2 / L3 BA results.

    python -m track2.eval_depth --methods vggt vggt_omega --datasets 7scenes tum_rgbd \
        --out results/depth_eval.jsonl
"""
from __future__ import annotations

import argparse
import filecmp
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from track2.prepare import associate, read_7scenes_split, read_tum_txt


def _resolve_raw_root(raw_root_str: str, data_root: Path) -> Path:
    p = Path(raw_root_str)
    if p.exists():
        return p
    cand = data_root.parent / raw_root_str
    if cand.exists():
        return cand
    raise FileNotFoundError(f"raw_root not found: {raw_root_str}")


def resolve_depth_paths(dataset: str, scene: str, data_root: Path,
                        n_frames: int) -> list[Path | None]:
    """Replay prepare.py frame selection to map prepared image indices 0..N-1 to GT depth PNGs."""
    sc_dir = data_root / dataset / scene
    meta = json.loads((sc_dir / "meta.json").read_text(encoding="utf-8"))
    raw_root = _resolve_raw_root(meta["raw_root"], data_root)
    stride = int(meta["stride"])

    if dataset == "7scenes":
        allowed = read_7scenes_split(raw_root, meta.get("split", "test"))
        items = []
        for pose in sorted(raw_root.rglob("*.pose.txt")):
            seq = pose.parent.name
            if allowed is not None and seq not in allowed:
                continue
            img = pose.with_name(pose.name.replace(".pose.txt", ".color.png"))
            if not img.exists():
                img = pose.with_name(pose.name.replace(".pose.txt", ".color.jpg"))
            if not img.exists():
                continue
            dep = pose.with_name(pose.name.replace(".pose.txt", ".depth.png"))
            items.append((seq, pose.name, img, dep if dep.exists() else None))
        items.sort(key=lambda x: (x[0], x[1]))
        sel = items[::stride][:n_frames]
        if not sel:
            raise RuntimeError(f"7scenes/{scene}: no frames selected from {raw_root}")

        img0_raw = sel[0][2]
        img0_prep = sc_dir / "images" / f"000000{img0_raw.suffix.lower()}"
        if not img0_prep.exists() or (
            img0_raw.stat().st_ino != img0_prep.stat().st_ino
            and not filecmp.cmp(img0_raw, img0_prep, shallow=False)
        ):
            raise AssertionError(f"7scenes/{scene}: frame 0 mismatch ({img0_raw} vs {img0_prep})")
        return [d for _, _, _, d in sel]

    if dataset == "tum_rgbd":
        rgb_rows = read_tum_txt(raw_root / "rgb.txt")
        gt_rows = read_tum_txt(raw_root / "groundtruth.txt")
        dep_rows = read_tum_txt(raw_root / "depth.txt")
        assoc_gt = associate(rgb_rows, gt_rows, max_diff=float(meta.get("assoc_max_diff_s", 0.02)))
        sel_rgb = [r_rgb for r_rgb, _ in assoc_gt if (raw_root / r_rgb[1]).exists()][::stride][:n_frames]
        if not sel_rgb:
            raise RuntimeError(f"tum_rgbd/{scene}: no frames selected from {raw_root}")

        img0_raw = raw_root / sel_rgb[0][1]
        img0_prep = sc_dir / "images" / f"000000{img0_raw.suffix.lower()}"
        if not img0_prep.exists() or not filecmp.cmp(img0_raw, img0_prep, shallow=False):
            raise AssertionError(f"tum_rgbd/{scene}: frame 0 byte mismatch ({img0_raw} vs {img0_prep})")

        assoc_dep = associate(sel_rgb, dep_rows, max_diff=0.05)
        dep_map = {(r_rgb[0], r_rgb[1]): raw_root / r_dep[1] for r_rgb, r_dep in assoc_dep}
        out: list[Path | None] = []
        for r_rgb in sel_rgb:
            dp = dep_map.get((r_rgb[0], r_rgb[1]))
            out.append(dp if (dp is not None and dp.exists()) else None)
        return out

    raise ValueError(f"unsupported dataset for GT depth eval: {dataset!r}")


def load_gt_depth_m(path: Path, dataset: str, min_depth: float = 0.1,
                    max_depth: float = 10.0) -> tuple[np.ndarray, np.ndarray]:
    """Load 16-bit GT depth PNG into metric meters and boolean validity mask."""
    raw = np.asarray(Image.open(path))
    if dataset == "7scenes":
        valid = (raw > 0) & (raw < 65535)
        depth_m = raw.astype(np.float64) / 1000.0
    elif dataset == "tum_rgbd":
        valid = raw > 0
        depth_m = raw.astype(np.float64) / 5000.0
    else:
        raise ValueError(f"unsupported dataset: {dataset!r}")
    valid &= (depth_m > min_depth) & (depth_m < max_depth)
    return depth_m, valid


def depth_metrics(pred_list: list[np.ndarray], gt_list: list[np.ndarray],
                  mask_list: list[np.ndarray]) -> dict:
    """Compute per-scene global median-scaled and per-frame diagnostic depth metrics."""
    if not (len(pred_list) == len(gt_list) == len(mask_list)):
        raise ValueError("pred_list, gt_list, mask_list must have equal length")

    all_pred: list[np.ndarray] = []
    all_gt: list[np.ndarray] = []
    pf_abs_rel: list[float] = []
    pf_delta_125: list[float] = []

    for pred, gt, mask in zip(pred_list, gt_list, mask_list):
        p2 = np.squeeze(np.asarray(pred, dtype=np.float32))
        if p2.ndim != 2:
            raise ValueError(f"expected 2D predicted depth after squeeze, got shape {p2.shape}")
        if p2.shape != gt.shape:
            # Resize predicted depth to GT grid; never interpolate GT depth.
            p2 = np.asarray(
                Image.fromarray(p2).resize((gt.shape[1], gt.shape[0]), Image.BILINEAR),
                dtype=np.float64,
            )
        else:
            p2 = p2.astype(np.float64)

        m = np.asarray(mask, dtype=bool) & np.isfinite(p2) & (p2 > 1e-4) & (gt > 0)
        if not m.any():
            continue
        pv = p2[m]
        gv = gt[m]
        s_i = float(np.median(gv / pv))
        pi = pv * s_i
        pf_abs_rel.append(float(np.mean(np.abs(pi - gv) / gv)))
        pf_delta_125.append(float(np.mean(np.maximum(pi / gv, gv / pi) < 1.25)))
        all_pred.append(pv)
        all_gt.append(gv)

    if not all_pred:
        raise RuntimeError("no valid pixels found across frames for depth evaluation")

    pred_all = np.concatenate(all_pred)
    gt_all = np.concatenate(all_gt)
    scale_global = float(np.median(gt_all / pred_all))
    p = pred_all * scale_global
    abs_rel = float(np.mean(np.abs(p - gt_all) / gt_all))
    rmse_m = float(np.sqrt(np.mean((p - gt_all) ** 2)))
    ratio = np.maximum(p / gt_all, gt_all / p)
    delta_125 = float(np.mean(ratio < 1.25))
    delta_125_2 = float(np.mean(ratio < (1.25 ** 2)))

    return {
        "abs_rel": abs_rel,
        "rmse_m": rmse_m,
        "delta_125": delta_125,
        "delta_125_2": delta_125_2,
        "scale_global": scale_global,
        "abs_rel_per_frame": float(np.mean(pf_abs_rel)),
        "delta_125_per_frame": float(np.mean(pf_delta_125)),
        "valid_pixels": int(pred_all.size),
        "n_frames_eval": int(len(pf_abs_rel)),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--methods", nargs="*", default=["vggt", "vggt_omega"])
    ap.add_argument("--datasets", nargs="*", default=["7scenes", "tum_rgbd"])
    ap.add_argument("--scenes", nargs="*", default=None)
    ap.add_argument("--pred-root", type=Path, default=Path("predictions"))
    ap.add_argument("--data-root", type=Path, default=Path("data"))
    ap.add_argument("--out", type=Path, default=Path("results/depth_eval.jsonl"))
    args = ap.parse_args(argv)

    records: list[dict] = []
    for ds in args.datasets:
        for m in args.methods:
            mdir = args.pred_root / m / ds
            if not mdir.is_dir():
                continue
            npz_files = sorted(mdir.glob("*.raw.npz"))
            for npz_path in npz_files:
                sc = npz_path.name[: -len(".raw.npz")]
                if args.scenes and sc not in args.scenes:
                    continue
                z = np.load(npz_path)
                if "depth" not in z:
                    continue
                depth_pred = np.squeeze(z["depth"])
                n_frames = int(depth_pred.shape[0])
                dep_paths = resolve_depth_paths(ds, sc, args.data_root, n_frames)

                preds, gts, masks = [], [], []
                for idx, dp in enumerate(dep_paths):
                    if dp is None:
                        continue
                    gt_m, valid = load_gt_depth_m(dp, ds)
                    preds.append(depth_pred[idx])
                    gts.append(gt_m)
                    masks.append(valid)

                metrics = depth_metrics(preds, gts, masks)
                meta_path = mdir / f"{sc}.meta.json"
                runtime_s = None
                peak_vram_gb = None
                if meta_path.exists():
                    meta = json.loads(meta_path.read_text(encoding="utf-8"))
                    runtime_s = meta.get("runtime_s")
                    peak_vram_gb = meta.get("peak_vram_gb")

                rec = {
                    "method": m,
                    "dataset": ds,
                    "scene": sc,
                    "n_frames": n_frames,
                    "seed": 0,
                    "align": "median_scale",
                    "ate": None,
                    "rpe_t": None,
                    "rpe_r": None,
                    "auc5": None,
                    "auc15": None,
                    "auc30": None,
                    "cd_acc": None,
                    "cd_comp": None,
                    "cd_overall": None,
                    "runtime_s": runtime_s,
                    "peak_vram_gb": peak_vram_gb,
                    "extra": {
                        "metric_type": "depth",
                        **metrics,
                        "depth_range_m": [0.1, 10.0],
                        "scale_mode": "per_scene_median",
                    },
                }
                records.append(rec)
                print(
                    f"[depth] {m:10s} {ds}/{sc:40s} n={metrics['n_frames_eval']} "
                    f"AbsRel={metrics['abs_rel']:.4f} d1.25={metrics['delta_125']*100:.2f}% "
                    f"RMSE={metrics['rmse_m']:.4f}m",
                    flush=True,
                )

    if not records:
        raise SystemExit("no depth evaluations produced")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "a", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"appended {len(records)} depth record(s) -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

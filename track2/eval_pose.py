#!/usr/bin/env python3
"""Track2 pose evaluation: ATE / RPE / relative-pose AUC with SE(3) or Sim(3) alignment.

Conventions
-----------
* Poses are camera-to-world (c2w), 4x4, OpenCV camera axes (x right, y down, z forward).
* `--align se3`  : metric datasets (7-Scenes, TUM-RGBD, DTU, NRGBD, ETH3D, Oxford Spires)
* `--align sim3` : monocular datasets (KITTI odom, Sintel, raw video) -- scale is estimated
* ATE/RPE are computed *after* alignment. AUC is computed on **relative** pose error over all
  frame pairs (VGGT-style), never mixed with ATE in the same column of a table.

Usage
-----
    python -m track2.eval_pose --pred pred.npy --gt gt.npy --align se3 \
        --method vggt --dataset 7scenes --scene chess --out results/main_pose.jsonl
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

EPS = 1e-12
RESULT_FIELDS = [
    "method", "dataset", "scene", "n_frames", "seed", "align",
    "ate", "rpe_t", "rpe_r", "auc5", "auc15", "auc30",
    "cd_acc", "cd_comp", "cd_overall", "runtime_s", "peak_vram_gb", "extra",
]


# ---------------------------------------------------------------- geometry core
def rotation_angle_deg(R: np.ndarray) -> float:
    """Rotation angle in degrees, numerically stable near 0 and 180 deg.

    Uses atan2(||skew(R)||, (tr(R)-1)/2) instead of acos: acos loses ~1e-2 deg of precision
    when the angle is ~0, which is exactly the case that decides whether AUC can reach 1.0.
    """
    v = 0.5 * np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    return math.degrees(math.atan2(float(np.linalg.norm(v)), (float(np.trace(R)) - 1.0) / 2.0))


def umeyama(src: np.ndarray, dst: np.ndarray, with_scale: bool):
    """Least-squares similarity mapping src -> dst: dst ~= s * R @ src + t."""
    src = np.asarray(src, dtype=np.float64)
    dst = np.asarray(dst, dtype=np.float64)
    n = src.shape[0]
    if n < 3:
        raise ValueError(f"need >=3 correspondences for alignment, got {n}")
    mu_s, mu_d = src.mean(0), dst.mean(0)
    S, D = src - mu_s, dst - mu_d
    cov = D.T @ S / n
    U, sv, Vt = np.linalg.svd(cov)
    fix = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        fix[2, 2] = -1.0
    R = U @ fix @ Vt
    var_s = float((S ** 2).sum() / n)
    if var_s < EPS:
        raise ValueError("degenerate trajectory (zero variance of camera centers)")
    s = float(np.trace(np.diag(sv) @ fix) / var_s) if with_scale else 1.0
    if s <= EPS:
        raise ValueError(f"degenerate scale estimate s={s}")
    t = mu_d - s * (R @ mu_s)
    return R, t, s


def centers(poses: np.ndarray) -> np.ndarray:
    return poses[:, :3, 3]


def transform_poses(poses: np.ndarray, R: np.ndarray, t: np.ndarray, s: float) -> np.ndarray:
    out = poses.copy()
    out[:, :3, :3] = R @ poses[:, :3, :3]
    out[:, :3, 3] = s * (poses[:, :3, 3] @ R.T) + t
    return out


def align_paths(pred: np.ndarray, gt: np.ndarray, mode: str):
    if mode not in ("se3", "sim3", "none"):
        raise ValueError(f"unknown align mode {mode!r}")
    if mode == "none":
        return pred, {"s": 1.0, "R": np.eye(3), "t": np.zeros(3)}
    R, t, s = umeyama(centers(pred), centers(gt), with_scale=(mode == "sim3"))
    return transform_poses(pred, R, t, s), {"s": s, "R": R, "t": t}


# ---------------------------------------------------------------- metrics
def ate(pred: np.ndarray, gt: np.ndarray) -> dict:
    err = np.linalg.norm(centers(pred) - centers(gt), axis=1)
    return {
        "ate": float(np.sqrt((err ** 2).mean())),
        "ate_mean": float(err.mean()),
        "ate_median": float(np.median(err)),
        "ate_max": float(err.max()),
        "per_frame_err": err,
    }


def rpe(pred: np.ndarray, gt: np.ndarray) -> dict:
    t_err, r_err = [], []
    for i in range(len(pred) - 1):
        rp = np.linalg.inv(pred[i]) @ pred[i + 1]
        rg = np.linalg.inv(gt[i]) @ gt[i + 1]
        t_err.append(abs(np.linalg.norm(rp[:3, 3]) - np.linalg.norm(rg[:3, 3])))
        r_err.append(rotation_angle_deg(rp[:3, :3].T @ rg[:3, :3]))
    t_err = np.asarray(t_err, dtype=np.float64)
    r_err = np.asarray(r_err, dtype=np.float64)
    return {
        "rpe_t": float(np.sqrt((t_err ** 2).mean())),
        "rpe_r": float(np.sqrt((r_err ** 2).mean())),
        "rpe_t_mean": float(t_err.mean()) if t_err.size else float("nan"),
        "rpe_r_mean": float(r_err.mean()) if r_err.size else float("nan"),
    }


def pair_errors(pred: np.ndarray, gt: np.ndarray, max_pairs: int = 20000,
                min_gt_baseline: float = 1e-6, seed: int = 0) -> np.ndarray:
    """VGGT-style relative pose error per frame pair: max(rot_deg, trans_dir_deg)."""
    n = len(pred)
    pairs = list(combinations(range(n), 2))
    if max_pairs and len(pairs) > max_pairs:
        rng = np.random.default_rng(seed)
        idx = np.sort(rng.choice(len(pairs), size=max_pairs, replace=False))
        pairs = [pairs[i] for i in idx]
    errs = []
    for i, j in pairs:
        rp = np.linalg.inv(pred[i]) @ pred[j]
        rg = np.linalg.inv(gt[i]) @ gt[j]
        bg = rg[:3, 3]
        nb = float(np.linalg.norm(bg))
        if nb < min_gt_baseline:
            continue
        rot = rotation_angle_deg(rp[:3, :3].T @ rg[:3, :3])
        bp = rp[:3, 3]
        # 方向误差用 atan2(||cross||, dot)，避免 acos 在 0 度附近丢精度
        trans = math.degrees(math.atan2(
            float(np.linalg.norm(np.cross(bp, bg))), float(bp @ bg)))
        errs.append(max(rot, trans))
    return np.asarray(errs, dtype=np.float64)


def auc(errs: np.ndarray, deg: float, steps: int = 1000, tol: float = 1e-9) -> float:
    """Area under the accuracy curve, normalised to [0,1] (perfect == 1.0).

    `tol` absorbs float noise: an exactly-recovered trajectory must score 1.0, not 1 - 1/steps.
    """
    if errs.size == 0:
        return float("nan")
    grid = np.linspace(0.0, deg, steps + 1)
    acc = (errs[None, :] <= grid[:, None] + tol).mean(axis=1)
    integ = getattr(np, "trapezoid", None) or np.trapz
    return float(integ(acc, grid) / deg)


# ---------------------------------------------------------------- io
def load_poses(path: Path) -> np.ndarray:
    path = Path(path)
    if path.suffix == ".npy":
        arr = np.load(path)
    elif path.suffix == ".npz":
        with np.load(path) as z:
            arr = z[z.files[0]]
    else:
        rows = [ln.split() for ln in path.read_text().splitlines() if ln.strip()]
        vals = np.asarray(rows, dtype=np.float64)
        if vals.shape[1] == 16:
            arr = vals.reshape(-1, 4, 4)
        elif vals.shape[1] == 12:
            arr = np.tile(np.eye(4), (len(vals), 1, 1))
            arr[:, :3, :4] = vals.reshape(-1, 3, 4)
        else:
            raise ValueError(f"{path}: unsupported pose layout {vals.shape}")
    arr = np.asarray(arr, dtype=np.float64)
    if arr.ndim != 3 or arr.shape[1:] != (4, 4):
        raise ValueError(f"{path}: expected (N,4,4), got {arr.shape}")
    if not np.isfinite(arr).all():
        raise ValueError(f"{path}: non-finite values in poses")
    return arr


def evaluate(pred: np.ndarray, gt: np.ndarray, align: str = "se3",
             max_pairs: int = 20000, seed: int = 0) -> dict:
    if len(pred) != len(gt):
        raise ValueError(f"frame count mismatch: pred={len(pred)} gt={len(gt)}")
    if len(pred) < 3:
        raise ValueError(f"need >=3 frames, got {len(pred)}")
    aligned, sim = align_paths(pred, gt, align)
    out = {"n_frames": int(len(pred)), "align": align}
    out.update({k: v for k, v in ate(aligned, gt).items() if k != "per_frame_err"})
    out.update(rpe(aligned, gt))
    errs = pair_errors(aligned, gt, max_pairs=max_pairs, seed=seed)
    out["n_pairs"] = int(errs.size)
    for d in (5, 15, 30):
        out[f"auc{d}"] = auc(errs, d)
    out["extra"] = {
        "align_scale": sim["s"],
        "align_rot_deg": rotation_angle_deg(sim["R"]),
        "align_t": [float(x) for x in np.asarray(sim["t"]).ravel()],
    }
    return out


# ---------------------------------------------------------------- cli
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pred", required=True, type=Path)
    ap.add_argument("--gt", required=True, type=Path)
    ap.add_argument("--pred-ids", type=Path, default=None,
                    help="optional int64 .npy: indices into GT for methods that drop frames "
                         "(e.g. COLMAP unregistered images). Same length as --pred.")
    ap.add_argument("--align", default="se3", choices=["se3", "sim3", "none"])
    ap.add_argument("--method", required=True)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--scene", default="-")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-pairs", type=int, default=20000)
    ap.add_argument("--runtime-s", type=float, default=None)
    ap.add_argument("--peak-vram-gb", type=float, default=None)
    ap.add_argument("--out", type=Path, default=None, help="append one json line per run")
    ap.add_argument("--json", action="store_true", help="print the record as json")
    args = ap.parse_args(argv)

    pred = load_poses(args.pred)
    gt = load_poses(args.gt)
    n_gt_full = len(gt)
    if args.pred_ids is not None:
        ids = np.load(args.pred_ids).astype(np.int64).ravel()
        if ids.size != len(pred):
            raise SystemExit(f"--pred-ids has {ids.size} entries but --pred has {len(pred)}")
        if ids.min() < 0 or ids.max() >= n_gt_full:
            raise SystemExit(f"--pred-ids out of range [0,{n_gt_full})")
        gt = gt[ids]
    runtime_s = args.runtime_s
    peak_vram_gb = args.peak_vram_gb
    meta_extra = {}
    meta_path = args.pred.with_suffix(".meta.json")
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception:
            meta = {}
        if runtime_s is None and meta.get("runtime_s") is not None:
            runtime_s = float(meta["runtime_s"])
        if peak_vram_gb is None and meta.get("peak_vram_gb") is not None:
            peak_vram_gb = float(meta["peak_vram_gb"])
        for k in ("input_res", "registration_rate"):
            if meta.get(k) is not None:
                meta_extra[k] = meta[k]

    metrics = evaluate(pred, gt, align=args.align, max_pairs=args.max_pairs, seed=args.seed)
    record = {
        "method": args.method, "dataset": args.dataset, "scene": args.scene,
        "n_frames": metrics["n_frames"], "seed": args.seed, "align": args.align,
        "ate": metrics["ate"], "rpe_t": metrics["rpe_t"], "rpe_r": metrics["rpe_r"],
        "auc5": metrics["auc5"], "auc15": metrics["auc15"], "auc30": metrics["auc30"],
        "cd_acc": None, "cd_comp": None, "cd_overall": None,
        "runtime_s": runtime_s, "peak_vram_gb": peak_vram_gb,
        "extra": metrics["extra"] | meta_extra | {"n_pairs": metrics["n_pairs"],
                                                  "n_gt_total": int(n_gt_full),
                                                  "ate_median": metrics["ate_median"],
                                                  "ate_max": metrics["ate_max"],
                                                  "rpe_t_mean": metrics["rpe_t_mean"],
                                                  "rpe_r_mean": metrics["rpe_r_mean"]},
    }
    if args.json or not args.out:
        print(json.dumps(record, ensure_ascii=False, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
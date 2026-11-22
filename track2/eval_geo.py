#!/usr/bin/env python3
"""Track2 geometry evaluation: DTU-style accuracy / completeness / overall.

Protocol notes
--------------
* Compare the *predicted* dense point cloud against the *official* DTU GT (stl/ply),
  both downsampled to the same voxel size (DTU official: 0.2 mm for the fused eval).
* accuracy    = mean distance pred -> gt      (how far predictions sit off the surface)
* completeness= mean distance gt -> pred      (how much of the surface was covered)
* overall     = (accuracy + completeness) / 2
* Thresholds are reported as precision/recall at `--tau` (DTU uses 20 mm and 2 mm).

Needs: numpy, scipy. open3d only when the input is .ply/.pcd/.stl.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

EPS = 1e-12
_MESH_EXT = {".ply", ".pcd", ".stl", ".obj", ".xyz"}
_PTS_EXT = {".npy", ".npz"}


def load_points(path: Path, voxel: float = 0.0) -> np.ndarray:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in _PTS_EXT:
        arr = np.load(path)
        if isinstance(arr, np.lib.npyio.NpzFile):
            arr = arr[arr.files[0]]
        pts = np.asarray(arr, dtype=np.float64)[:, :3]
    elif suffix in _MESH_EXT:
        try:
            import open3d as o3d
        except ImportError as exc:  # pragma: no cover
            raise SystemExit(
                f"{path}: reading {suffix} needs open3d (pip install open3d). "
                "Alternatively export the cloud to .npy with `np.save(path, xyz)`."
            ) from exc
        mesh_or_pcd = o3d.io.read_triangle_mesh(str(path)) if suffix in {".stl", ".obj"} \
            else o3d.io.read_point_cloud(str(path))
        if suffix in {".stl", ".obj"} and len(mesh_or_pcd.triangles) > 0:
            pcd = mesh_or_pcd.sample_points_uniformly(number_of_points=2_000_000)
        else:
            pcd = mesh_or_pcd if hasattr(mesh_or_pcd, "points") else o3d.geometry.PointCloud()
        pts = np.asarray(pcd.points, dtype=np.float64)
    else:
        raise ValueError(f"{path}: unsupported extension {suffix}")

    pts = pts[np.isfinite(pts).all(axis=1)]
    if voxel and voxel > 0:
        key = np.floor(pts / voxel).astype(np.int64)
        _, keep = np.unique(key, axis=0, return_index=True)
        pts = pts[np.sort(keep)]
    if len(pts) < 100:
        raise ValueError(f"{path}: only {len(pts)} points left after filtering")
    return pts


def nn_dist(a: np.ndarray, b: np.ndarray, block: int = 200_000) -> np.ndarray:
    from scipy.spatial import cKDTree

    tree = cKDTree(b)
    out = np.empty(len(a), dtype=np.float64)
    for s in range(0, len(a), block):
        d, _ = tree.query(a[s:s + block], k=1, workers=-1)
        out[s:s + block] = d
    return out


def geometry_metrics(pred: np.ndarray, gt: np.ndarray, taus=(0.02, 0.002)) -> dict:
    d_pg = nn_dist(pred, gt)
    d_gp = nn_dist(gt, pred)
    rec = {
        "cd_acc": float(d_pg.mean()),
        "cd_comp": float(d_gp.mean()),
        "cd_overall": float((d_pg.mean() + d_gp.mean()) / 2.0),
        "n_pred": int(len(pred)),
        "n_gt": int(len(gt)),
        "acc_median": float(np.median(d_pg)),
        "comp_median": float(np.median(d_gp)),
    }
    for tau in taus:
        key = f"{tau:g}"
        rec[f"precision@{key}"] = float((d_pg < tau).mean())
        rec[f"recall@{key}"] = float((d_gp < tau).mean())
        rec[f"fscore@{key}"] = float(
            2 * (d_pg < tau).mean() * (d_gp < tau).mean()
            / max((d_pg < tau).mean() + (d_gp < tau).mean(), EPS)
        )
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pred", required=True, type=Path)
    ap.add_argument("--gt", required=True, type=Path)
    ap.add_argument("--voxel", type=float, default=0.002, help="shared voxel size in metres")
    ap.add_argument("--tau", type=float, nargs="*", default=[0.02, 0.002])
    ap.add_argument("--method", required=True)
    ap.add_argument("--dataset", default="dtu")
    ap.add_argument("--scene", default="-")
    ap.add_argument("--runtime-s", type=float, default=None)
    ap.add_argument("--peak-vram-gb", type=float, default=None)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    pred = load_points(args.pred, args.voxel)
    gt = load_points(args.gt, args.voxel)
    m = geometry_metrics(pred, gt, tuple(args.tau))
    record = {
        "method": args.method, "dataset": args.dataset, "scene": args.scene,
        "n_frames": None, "seed": None, "align": "se3",
        "ate": None, "rpe_t": None, "rpe_r": None,
        "auc5": None, "auc15": None, "auc30": None,
        "cd_acc": m["cd_acc"], "cd_comp": m["cd_comp"], "cd_overall": m["cd_overall"],
        "runtime_s": args.runtime_s, "peak_vram_gb": args.peak_vram_gb,
        "extra": {k: v for k, v in m.items() if k not in {"cd_acc", "cd_comp", "cd_overall"}}
                 | {"voxel": args.voxel},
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
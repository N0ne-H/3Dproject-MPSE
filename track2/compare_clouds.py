"""Put COLMAP and VGGT point clouds into ONE frame and render a side-by-side figure.

Both clouds are moved into the GT camera frame with the same similarity transform
that aligns that method's camera centres to GT, so the two clouds become comparable
(COLMAP's metric is arbitrary; VGGT's is model-inferred).

    python -m track2.compare_clouds --dataset tum_rgbd --scenes rgbd_dataset_freiburg1_xyz
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from track2.export_view import align, write_ply, umeyama

PLY_DTYPE = np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"),
                      ("red", "u1"), ("green", "u1"), ("blue", "u1")])


def read_ply(path: Path):
    raw = path.read_bytes()
    end = raw.index(b"end_header\n") + len(b"end_header\n")
    head = raw[:end].decode("ascii")
    n = int([l for l in head.splitlines() if l.startswith("element vertex")][0].split()[-1])
    rec = np.frombuffer(raw[end:end + n * PLY_DTYPE.itemsize], dtype=PLY_DTYPE)
    xyz = np.stack([rec["x"], rec["y"], rec["z"]], 1).astype(np.float64)
    rgb = np.stack([rec["red"], rec["green"], rec["blue"]], 1)
    return xyz, rgb


def fit_to_gt(pred_poses: np.ndarray, gt_poses: np.ndarray, mode: str):
    """Return (R, t, s) mapping pred camera centres onto GT camera centres."""
    n = min(len(pred_poses), len(gt_poses))
    p, g = pred_poses[:n, :3, 3], gt_poses[:n, :3, 3]
    return umeyama(p, g, with_scale=(mode == "sim3"))


def apply_sim(xyz: np.ndarray, R, t, s):
    return (s * (R @ xyz.T)).T + t


def render(path: Path, clouds: dict, title: str, max_pts: int = 60000):
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))
    names = list(clouds)
    for ax, (a, b, name) in zip(axes, [(0, 1, "XY (top)"), (0, 2, "XZ (front)"), (1, 2, "YZ (side)")]):
        for i, nm in enumerate(names):
            xyz = clouds[nm]
            if len(xyz) > max_pts:
                xyz = xyz[np.random.default_rng(0).choice(len(xyz), max_pts, replace=False)]
            if nm == "overlay":
                continue
            ax.scatter(xyz[:, a], xyz[:, b], s=0.25, linewidths=0, alpha=0.7, label=nm)
        if "overlay" in clouds:
            ov = clouds["overlay"]
            if len(ov) > max_pts:
                ov = ov[np.random.default_rng(0).choice(len(ov), max_pts, replace=False)]
            ax.scatter(ov[:, a], ov[:, b], s=0.25, linewidths=0, alpha=0.55, c=ov[:, 2] * 0 + 0.0,
                       label="overlay")
        ax.set_title(name, fontsize=10)
        ax.set_aspect("equal", adjustable="datalim")
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.15, lw=0.4)
    axes[0].legend(fontsize=7, markerscale=8)
    fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--dataset", default="tum_rgbd")
    ap.add_argument("--scenes", nargs="*", required=True)
    ap.add_argument("--views", type=Path, default=Path("views/export"))
    ap.add_argument("--data-root", type=Path, default=Path("data"))
    ap.add_argument("--pred-root", type=Path, default=Path("predictions"))
    ap.add_argument("--align", default="sim3", choices=["sim3", "se3"])
    args = ap.parse_args(argv)

    views = args.root / args.views
    out = {"align": args.align, "scenes": {}}

    for scene in args.scenes:
        gt_path = args.root / args.data_root / args.dataset / scene / "gt_poses.npy"
        gt = np.load(gt_path)

        clouds, info = {}, {}
        for m in ("colmap", "vggt"):
            ply = views / f"{scene}_{m}_points.ply"
            pose_f = args.root / args.pred_root / m / args.dataset / f"{scene}.npy"
            if not ply.exists() or not pose_f.exists():
                continue
            xyz, rgb = read_ply(ply)
            R, t, s = fit_to_gt(np.load(pose_f), gt, args.align)
            xa = apply_sim(xyz, R, t, s)
            clouds[m] = xa
            write_ply(views / f"{scene}_{m}_points_in_gt_frame.ply",
                      xa.astype(np.float32), rgb)
            info[m] = {"n": int(len(xa)), "scale_to_gt": float(s),
                       "det_R": float(np.linalg.det(R))}

        if len(clouds) == 2:
            merged_xyz = np.concatenate([clouds["colmap"], clouds["vggt"]])
            merged_rgb = np.concatenate([
                np.tile(np.array([[60, 120, 255]], dtype=np.uint8), (len(clouds["colmap"]), 1)),
                np.tile(np.array([[255, 150, 60]], dtype=np.uint8), (len(clouds["vggt"]), 1)),
            ])
            write_ply(views / f"{scene}_both_in_gt_frame.ply",
                      merged_xyz.astype(np.float32), merged_rgb)
            # distance between the two clouds, as a coarse agreement measure
            from scipy.spatial import cKDTree
            tree = cKDTree(clouds["vggt"])
            d, _ = tree.query(clouds["colmap"], k=1)
            info["cloud_agreement_m"] = {
                "median": float(np.median(d)), "p90": float(np.percentile(d, 90)),
                "note": "nearest-neighbour distance COLMAP->VGGT after sim3 to GT",
            }
            render(views / f"{scene}_compare.png",
                   {"colmap": clouds["colmap"], "vggt": clouds["vggt"]},
                   f"{scene} · COLMAP (blue) vs VGGT (orange) · {args.align} aligned to GT")

        out["scenes"][scene] = info

    (views / "compare_index.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
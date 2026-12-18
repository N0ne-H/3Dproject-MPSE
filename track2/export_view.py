"""Visual export of already-computed results.

Reads   predictions/<method>/<dataset>/<scene>.{npy,meta.json,raw.npz}
Writes  views/export/<scene>_traj.png          trajectory: GT vs each method (sim3/se3 aligned)
        views/export/<scene>_<method>_points.ply   colored point cloud (only when raw.npz exists)
        views/export/<scene>_<method>_points.png   2D-projections of that point cloud

No GUI needed: everything is headless (matplotlib Agg).

    python -m track2.export_view --dataset tum_rgbd --out views/export
"""
from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image


# ---------------------------------------------------------------- alignment
def umeyama(src: np.ndarray, dst: np.ndarray, with_scale: bool = True):
    """Return (R, t, s) such that s*R@src + t ~= dst."""
    mu_s, mu_d = src.mean(0), dst.mean(0)
    S, D = src - mu_s, dst - mu_d
    cov = D.T @ S / len(src)
    U, sv, Vt = np.linalg.svd(cov)
    E = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        E[2, 2] = -1.0
    R = U @ E @ Vt
    s = (sv * np.diag(E)).sum() / (S ** 2).sum() * len(src) if with_scale else 1.0
    t = mu_d - s * R @ mu_s
    return R, t, s


def align(pred_t: np.ndarray, gt_t: np.ndarray, mode: str = "sim3"):
    n = min(len(pred_t), len(gt_t))
    if mode == "none":
        return pred_t[:n]
    R, t, s = umeyama(pred_t[:n], gt_t[:n], with_scale=(mode == "sim3"))
    return (s * (R @ pred_t[:n].T)).T + t


# ---------------------------------------------------------------- ply writer
def write_ply(path: Path, xyz: np.ndarray, rgb: np.ndarray) -> None:
    n = len(xyz)
    header = (
        "ply\nformat binary_little_endian 1.0\n"
        f"element vertex {n}\n"
        "property float x\nproperty float y\nproperty float z\n"
        "property uchar red\nproperty uchar green\nproperty uchar blue\n"
        "end_header\n"
    )
    rec = np.empty(n, dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"),
                             ("red", "u1"), ("green", "u1"), ("blue", "u1")])
    rec["x"], rec["y"], rec["z"] = xyz[:, 0], xyz[:, 1], xyz[:, 2]
    rec["red"], rec["green"], rec["blue"] = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    with open(path, "wb") as f:
        f.write(header.encode("ascii"))
        f.write(rec.tobytes())


def load_points(raw_npz: Path, images_dir: Path, frame_ids: list[int],
                max_points: int):
    z = np.load(raw_npz)
    wp, conf = z["world_points"], z["world_points_conf"]
    n, H, W, _ = wp.shape
    frames = sorted(images_dir.glob("*.png")) or sorted(images_dir.glob("*.jpg"))
    if not frames:
        return None, None
    # subsample frames + pixels so that total <= max_points
    nf = max(1, int(np.sqrt(max_points / max(1, n * H * W)) * n))
    frame_sel = np.linspace(0, n - 1, min(nf, n)).astype(int)
    per_frame = max_points // len(frame_sel)
    pix = max(1, int(np.sqrt(H * W / per_frame)))

    pts, cols = [], []
    for i in frame_sel:
        p = wp[i][::pix, ::pix].reshape(-1, 3).astype(np.float32)
        c = conf[i][::pix, ::pix].reshape(-1)
        fid = frame_ids[i] if i < len(frame_ids) else i
        img_path = frames[min(fid, len(frames) - 1)]
        im = Image.open(img_path).convert("RGB").resize((W, H), Image.BILINEAR)
        arr = np.asarray(im).astype(np.uint8)[::pix, ::pix].reshape(-1, 3)
        valid = np.isfinite(p).all(1) & np.isfinite(c)
        if not valid.any():
            continue
        thr = float(np.percentile(c[valid], 25))
        keep = valid & (c >= thr)
        pts.append(p[keep])
        cols.append(arr[keep])
    if not pts:
        return None, None
    return np.concatenate(pts), np.concatenate(cols)


# ---------------------------------------------------------------- colmap
def colmap_reconstruct(scene_dir: Path, work: Path, max_frames: int = 100):
    """Re-run pycolmap SfM but KEEP the model so its sparse cloud can be exported.

    run_l1.ColmapRunner deletes its temp dir, so nothing of the COLMAP cloud
    survives a normal evaluation run. This mirrors its settings exactly.
    """
    import pycolmap
    from track2.run_l1 import scene_frames

    frames = scene_frames(scene_dir)[: max_frames or None]
    db = work / "database.db"
    sel = work / "selected_images"
    sparse = work / "sparse"
    for d in (sel, sparse):
        d.mkdir(parents=True, exist_ok=True)
    if not db.exists():
        for f in frames:
            link = sel / f.name
            if not link.exists():
                link.symlink_to(f.resolve())
        cam_mode = getattr(pycolmap, "CameraMode", None)
        kwargs = {"camera_mode": cam_mode.AUTO} if cam_mode is not None else {}
        print(f"  [colmap] extract/match on {len(frames)} images ...", flush=True)
        pycolmap.extract_features(db, sel, **kwargs)
        pycolmap.match_exhaustive(db)
    recs = pycolmap.incremental_mapping(db, sel, sparse)
    if not recs:
        raise RuntimeError("colmap: no reconstruction")
    rec = max(recs.values(), key=lambda r: r.num_reg_images())
    print(f"  [colmap] {rec.num_reg_images()} imgs / {rec.num_points3D()} pts", flush=True)
    return rec


def colmap_points(rec):
    pts = list(rec.points3D.values())
    if not pts:
        return None, None
    xyz = np.array([p.xyz for p in pts], dtype=np.float32)
    rgb = np.array([getattr(p, "color", (255, 255, 255)) for p in pts], dtype=np.uint8)
    return xyz, rgb


def render_points(path: Path, xyz: np.ndarray, rgb: np.ndarray, title: str):
    m = np.random.default_rng(0).choice(len(xyz), size=min(70000, len(xyz)), replace=False)
    p, c = xyz[m], rgb[m] / 255.0
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))
    for ax, (a, b, name) in zip(axes, [(0, 1, "XY (top)"), (0, 2, "XZ (front)"), (1, 2, "YZ (side)")]):
        ax.scatter(p[:, a], p[:, b], c=c, s=0.35, linewidths=0, alpha=0.85)
        ax.set_title(name, fontsize=10)
        ax.set_aspect("equal", adjustable="datalim")
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.15, lw=0.4)
    fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def render_traj(path: Path, gt_t: np.ndarray | None, per_method: dict, scene: str):
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), subplot_kw={"projection": "3d"})
    for ax, view in zip(axes, [(20, -60), (0, -90), (90, -90)]):
        if gt_t is not None:
            ax.plot(*gt_t.T, "-", color="black", lw=2.0, label="GT")
        for name, t in per_method.items():
            ax.plot(*t.T, "-", lw=1.3, label=name)
        ax.view_init(elev=view[0], azim=view[1])
        ax.set_title(f"elev={view[0]} azim={view[1]}", fontsize=9)
        ax.tick_params(labelsize=6)
    axes[0].legend(fontsize=7, loc="upper left")
    fig.suptitle(f"{scene} · camera trajectory (pred aligned to GT)", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--dataset", default="tum_rgbd")
    ap.add_argument("--scenes", nargs="*", default=None)
    ap.add_argument("--methods", nargs="*", default=["colmap", "vggt", "vggt_omega"])
    ap.add_argument("--pred-root", type=Path, default=Path("predictions"))
    ap.add_argument("--data-root", type=Path, default=Path("data"))
    ap.add_argument("--out", type=Path, default=Path("views/export"))
    ap.add_argument("--align", default="sim3", choices=["sim3", "se3", "none"])
    ap.add_argument("--max-points", type=int, default=250000)
    ap.add_argument("--no-ply", action="store_true")
    ap.add_argument("--colmap-model", action="store_true",
                    help="重新跑一次 pycolmap 并保留模型，把稀疏点云导成 ply")
    ap.add_argument("--colmap-work", type=Path, default=Path("views/export/_colmap_models"))
    ap.add_argument("--max-frames", type=int, default=100)
    args = ap.parse_args(argv)

    out = args.root / args.out
    out.mkdir(parents=True, exist_ok=True)

    scenes = args.scenes
    if scenes is None:
        found = set()
        for m in args.methods:
            found |= {p.stem.replace(".ids", "") for p in (args.root / args.pred_root / m / args.dataset).glob("*.npy")
                      if not p.name.endswith(".ids.npy")}
        scenes = sorted(found)
    print("scenes:", scenes)

    for scene in scenes:
        scene_dir = args.root / args.data_root / args.dataset / scene
        gt_path = scene_dir / "gt_poses.npy"
        gt = np.load(gt_path) if gt_path.exists() else None
        gt_t = gt[:, :3, 3] if gt is not None else None

        per_method, report = {}, {}
        for m in args.methods:
            base = args.root / args.pred_root / m / args.dataset / scene
            npy = base.with_suffix(".npy") if not str(base).endswith(".npy") else base
            npy = Path(str(base) + ".npy")
            if not npy.exists():
                continue
            poses = np.load(npy)
            t = poses[:, :3, 3]
            ids_path = Path(str(base) + ".ids.npy")
            if gt_t is not None and ids_path.exists():
                ids = np.load(ids_path).astype(int)
                gt_sub = gt_t[ids]
            elif gt_t is not None:
                gt_sub = gt_t[:len(t)]
            else:
                gt_sub = None
            ta = align(t, gt_sub, args.align) if gt_sub is not None else t
            per_method[m] = ta
            err = np.linalg.norm(ta - gt_sub[:len(ta)], axis=1) if gt_sub is not None else None
            report[m] = {"n": int(len(t)), "ate": float(err.mean()) if err is not None else None}

            raw = Path(str(base) + ".raw.npz")
            if raw.exists() and not args.no_ply:
                meta = json.load(open(Path(str(base) + ".meta.json")))
                xyz, rgb = load_points(raw, scene_dir / "images", meta.get("frame_ids", []),
                                       args.max_points)
                if xyz is not None:
                    write_ply(out / f"{scene}_{m}_points.ply", xyz, rgb)
                    render_points(out / f"{scene}_{m}_points.png", xyz, rgb,
                                  f"{scene} · {m} · {len(xyz)} pts ({m} world_points)")
                    report[m]["points"] = int(len(xyz))
                    print(f"  {m}: {len(xyz)} pts -> ply/png")

            # COLMAP: no raw.npz is written by run_l1 -> rebuild the model and export it
            if m == "colmap" and args.colmap_model and not args.no_ply:
                try:
                    rec = colmap_reconstruct(scene_dir, args.root / args.colmap_work / scene,
                                             max_frames=args.max_frames)
                    xyz, rgb = colmap_points(rec)
                    if xyz is not None:
                        write_ply(out / f"{scene}_{m}_points.ply", xyz, rgb)
                        render_points(out / f"{scene}_{m}_points.png", xyz, rgb,
                                      f"{scene} · {m} · {len(xyz)} pts (pycolmap sparse)")
                        report[m]["points"] = int(len(xyz))
                        report[m]["registered"] = int(rec.num_reg_images())
                        print(f"  {m}: {len(xyz)} pts -> ply/png")
                except Exception as e:  # noqa: BLE001
                    report[m]["colmap_export_error"] = f"{type(e).__name__}: {e}"
                    print(f"  [colmap] export failed: {e}")

        if per_method:
            render_traj(out / f"{scene}_traj.png", gt_t, per_method, scene)
        print(f"  {scene}: {report}")

    (out / "index.json").write_text(json.dumps(
        {"dataset": args.dataset, "scenes": scenes, "align": args.align}, indent=2))
    print("written to", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
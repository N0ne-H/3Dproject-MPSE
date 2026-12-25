#!/usr/bin/env python3
"""End-to-end OOD application runner on Nantou Ancient City gate (nantou/gate100).

Runs COLMAP (CPU), VGGT-1B (GPU, portrait un-cropped 518x294), VGGT-Omega (GPU),
and L3 `gated_p3d` BA refinement on both feed-forward backbones, computes pseudo-GT
agreement metrics (when COLMAP succeeds) + cloud consistency + runtime/VRAM, and
exports colored 3D PLYs & publication-ready comparison figures into
`views/export/nantou/`.

Benchmark `results/*.jsonl` and `docs/tables.md` are NEVER modified.

    CUDA_VISIBLE_DEVICES=1 python scripts/run_nantou.py
    python scripts/run_nantou.py --render-only
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("HF_HOME", "/data/AI206/ai206group3/weights/hf")

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageOps  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from track2 import eval_pose, run_l1, run_l3  # noqa: E402
from track2.compare_clouds import apply_sim, fit_to_gt, read_ply  # noqa: E402
from track2.export_view import colmap_points, write_ply  # noqa: E402
from track2.make_figures import setup_font  # noqa: E402

DATASET = "nantou"
SCENE = "gate100"


def _save_pred(pred_root: Path, method: str, poses: np.ndarray, info: dict,
               raw: dict | None = None) -> Path:
    out_npy = pred_root / method / DATASET / f"{SCENE}.npy"
    out_npy.parent.mkdir(parents=True, exist_ok=True)
    np.save(out_npy, np.asarray(poses, dtype=np.float64))
    clean_info = {k: v for k, v in info.items() if not k.startswith("_")}
    out_npy.with_suffix(".meta.json").write_text(
        json.dumps(clean_info, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if "frame_ids" in info:
        np.save(out_npy.with_suffix(".ids.npy"), np.asarray(info["frame_ids"], dtype=np.int64))
    if raw is not None:
        np.savez_compressed(out_npy.with_suffix(".raw.npz"), **raw)
    return out_npy


def run_colmap_nantou(scene_dir: Path, pred_root: Path, work_dir: Path,
                      out_dir: Path, max_frames: int = 100, force: bool = False) -> dict:
    import pycolmap

    out_npy = pred_root / "colmap" / DATASET / f"{SCENE}.npy"
    ply_path = out_dir / f"{SCENE}_colmap_points.ply"
    if out_npy.exists() and ply_path.exists() and not force:
        meta = json.loads(out_npy.with_suffix(".meta.json").read_text(encoding="utf-8"))
        print(f"[colmap] cached: {meta.get('n_registered')}/{meta.get('n_input')} imgs, {meta.get('runtime_s', 0):.1f}s")
        return meta

    frames = run_l1.scene_frames(scene_dir)[:max_frames]
    if work_dir.exists():
        shutil.rmtree(work_dir)
    sel_dir = work_dir / "selected_images"
    sparse_dir = work_dir / "sparse"
    sel_dir.mkdir(parents=True, exist_ok=True)
    sparse_dir.mkdir(parents=True, exist_ok=True)
    for f in frames:
        (sel_dir / f.name).symlink_to(f.resolve())

    db = work_dir / "database.db"
    cam_mode = getattr(pycolmap, "CameraMode", None)
    kwargs = {"camera_mode": cam_mode.AUTO} if cam_mode is not None else {}

    t0 = time.time()
    print(f"[colmap] extracting features on {len(frames)} portrait images ...", flush=True)
    pycolmap.extract_features(db, sel_dir, **kwargs)
    print("[colmap] matching exhaustive ...", flush=True)
    pycolmap.match_exhaustive(db)
    print("[colmap] incremental_mapping ...", flush=True)
    recs = pycolmap.incremental_mapping(db, sel_dir, sparse_dir)
    runtime = time.time() - t0

    if not recs:
        info = {"method": "colmap", "dataset": DATASET, "scene": SCENE, "status": "fail",
                "n_registered": 0, "n_input": len(frames), "registration_rate": 0.0,
                "runtime_s": runtime, "peak_vram_gb": 0.0, "n_points": 0}
        print(f"[colmap] FAILED in {runtime:.1f}s: no reconstruction")
        return info

    rec = max(recs.values(), key=lambda r: r.num_reg_images())
    poses, ids = [], []
    for i, p in enumerate(frames):
        img = rec.find_image_with_name(p.name) if hasattr(rec, "find_image_with_name") else None
        if img is None:
            img = next((im for im in rec.images.values() if im.name == p.name), None)
        if img is None:
            continue
        T_w2c = run_l1._pycolmap_cam_from_world(img, rec)
        poses.append(run_l1.invert(T_w2c))
        ids.append(i)

    xyz, rgb = colmap_points(rec)
    n_pts = 0
    if xyz is not None and len(xyz) > 0:
        write_ply(ply_path, xyz, rgb)
        n_pts = int(len(xyz))

    info = {
        "method": "colmap", "dataset": DATASET, "scene": SCENE, "status": "ok",
        "runtime_s": runtime, "peak_vram_gb": 0.0, "frame_ids": ids,
        "n_registered": len(ids), "n_input": len(frames),
        "registration_rate": len(ids) / max(len(frames), 1),
        "n_points": n_pts, "input_res": [960, 540],
        "n_reconstructions": len(recs),
    }
    _save_pred(pred_root, "colmap", np.stack(poses), info)
    print(f"[colmap] OK: {len(ids)}/{len(frames)} imgs, {n_pts} pts, {runtime:.1f}s", flush=True)
    return info


def run_vggt_portrait(scene_dir: Path, pred_root: Path, cfg: dict, force: bool = False) -> dict:
    out_npy = pred_root / "vggt" / DATASET / f"{SCENE}.npy"
    if out_npy.exists() and out_npy.with_suffix(".raw.npz").exists() and not force:
        meta = json.loads(out_npy.with_suffix(".meta.json").read_text(encoding="utf-8"))
        print(f"[vggt] cached: {meta.get('n_registered')}/{meta.get('n_input')} imgs, {meta.get('runtime_s', 0):.1f}s")
        return meta

    import torch
    from torchvision import transforms as TF

    repo = Path(cfg["repos"]["vggt"]).expanduser()
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))
    from vggt.models.vggt import VGGT
    from vggt.utils.pose_enc import pose_encoding_to_extri_intri

    frames = run_l1.scene_frames(scene_dir)[: cfg["max_frames"]]
    # Full 9:16 portrait resize to (W=294, H=518), both divisible by 14 (no crop, no pad)
    target_h, target_w = 518, 294
    to_tensor = TF.ToTensor()
    imgs = []
    for p in frames:
        im = ImageOps.exif_transpose(Image.open(p).convert("RGB"))
        im = im.resize((target_w, target_h), Image.Resampling.BICUBIC)
        imgs.append(to_tensor(im))
    images = torch.stack(imgs).to(cfg["device"])

    hf_id = cfg.get("vggt_ckpt") or "facebook/VGGT-1B"
    model = VGGT.from_pretrained(hf_id).to(cfg["device"]).eval()
    dtype = getattr(torch, cfg["dtype"])
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    with torch.no_grad(), torch.autocast("cuda", dtype=dtype):
        preds = model(images)
    torch.cuda.synchronize()
    runtime = time.time() - t0
    peak_vram = run_l1.gpu_peak_gb()

    ext, intr = pose_encoding_to_extri_intri(preds["pose_enc"], (target_h, target_w))
    poses = run_l1.w2c_34_to_c2w(ext.squeeze(0).float().cpu().numpy())
    raw = {
        k: preds[k].squeeze(0).to(torch.float16).cpu().numpy()
        for k in ("pose_enc", "depth", "world_points", "world_points_conf")
        if k in preds
    }
    info = {
        "method": "vggt", "dataset": DATASET, "scene": SCENE, "status": "ok",
        "runtime_s": runtime, "peak_vram_gb": peak_vram,
        "frame_ids": list(range(len(frames))),
        "n_registered": len(frames), "n_input": len(frames), "registration_rate": 1.0,
        "input_res": [target_h, target_w], "dtype": cfg["dtype"],
        "preprocess_note": "portrait full-frame resize 518x294 (mult of 14, no crop/pad)",
        "intrinsics": np.asarray(intr.squeeze(0).float().cpu().numpy()).tolist(),
    }
    _save_pred(pred_root, "vggt", poses, info, raw=raw)
    print(f"[vggt] OK: {len(frames)}/{len(frames)} imgs, {runtime:.1f}s, {peak_vram:.2f} GB, res={target_h}x{target_w}", flush=True)

    del model, preds, images, imgs
    torch.cuda.empty_cache()
    return info


def run_vggt_omega_nantou(pred_root: Path, cfg: dict, force: bool = False) -> dict:
    out_npy = pred_root / "vggt_omega" / DATASET / f"{SCENE}.npy"
    if out_npy.exists() and out_npy.with_suffix(".raw.npz").exists() and not force:
        meta = json.loads(out_npy.with_suffix(".meta.json").read_text(encoding="utf-8"))
        print(f"[vggt_omega] cached: {meta.get('n_registered')}/{meta.get('n_input')} imgs, {meta.get('runtime_s', 0):.1f}s")
        return meta

    import torch

    cfg_o = dict(cfg)
    cfg_o["save_raw"] = True
    info = run_l1.run_one("vggt_omega", DATASET, SCENE, cfg_o, pred_root, force=force)
    torch.cuda.empty_cache()
    return info


def run_l3_gated_p3d_nantou(base: str, pred_root: Path, force: bool = False,
                            variant: str = "gated_p3d") -> dict:
    ba_method = f"{base}_{variant}"
    out_npy = pred_root / ba_method / DATASET / f"{SCENE}.npy"
    base_npy = pred_root / base / DATASET / f"{SCENE}.npy"
    raw = np.load(base_npy.with_suffix(".raw.npz"))
    meta_base = json.loads(base_npy.with_suffix(".meta.json").read_text(encoding="utf-8"))
    K = np.asarray(meta_base["intrinsics"], dtype=np.float64)
    depth = raw["depth"][..., 0].astype(np.float32) if raw["depth"].ndim == 4 else raw["depth"].astype(np.float32)

    if out_npy.exists() and not force:
        meta = json.loads(out_npy.with_suffix(".meta.json").read_text(encoding="utf-8"))
        P_ref = np.load(out_npy)
        if meta.get("objective_version") != 2:
            for field in ("cost0", "cost", "cost_drop_pct"):
                meta.pop(field, None)
        print(f"[{ba_method}] cached pose only, no new optimization")
        return {"meta": meta, "poses": P_ref}

    poses0 = np.load(base_npy)
    pts = raw["world_points"].astype(np.float32)
    conf = raw["world_points_conf"].astype(np.float32)
    n = len(poses0)
    if n != 100 or any(len(a) != n for a in (depth, pts, conf, K)):
        raise ValueError("gate100 requires 100 aligned poses, depths, points, confidences and intrinsics")

    gate = run_l3.load_gate(ROOT / "configs" / "gate_thresholds.yaml")
    l3_cfg = {
        "pixels_per_pair": 400, "feature_stride": 8, "stride_cap": 10,
        "max_pairs": 120, "prior_weight": 0.1, "max_nfev": 60,
        "align": "sim3", "seed": 0, "trace": False,
    }
    t0 = time.time()
    P_ref, info = run_l3.refine_p3d(poses0, K, pts, depth, conf, gate, variant, l3_cfg, seed=0)
    rt = time.time() - t0
    drop_pct = (1.0 - info["cost"] / info["cost0"]) * 100.0 if info["cost0"] > 0 else 0.0
    ba_meta = {
        **info,
        "method": ba_method, "base_method": base, "dataset": DATASET, "scene": SCENE,
        "n_frames": int(n), "runtime_s": round(rt, 3), "peak_vram_gb": 0.0,
        "cost_drop_pct": round(drop_pct, 2),
        "gate_type": "soft_coverage" if "soft" in variant else gate.get("type"), "variant": variant,
        "frame_ids": meta_base.get("frame_ids", list(range(n))),
    }
    _save_pred(pred_root, ba_method, P_ref, ba_meta)
    print(f"[{ba_method}] OK: cost {info['cost0']:.2f}->{info['cost']:.2f} (-{drop_pct:.1f}%), g_kept={info['g_kept']:.3f}, {rt:.1f}s", flush=True)
    return {"meta": ba_meta, "poses": P_ref}


def _extract_dense_cloud(wp: np.ndarray, conf: np.ndarray, scene_dir: Path,
                         max_points: int = 300000) -> tuple[np.ndarray, np.ndarray]:
    n, H, W, _ = wp.shape
    frames = run_l1.scene_frames(scene_dir)
    nf = max(1, int(np.sqrt(max_points / max(1, n * H * W)) * n))
    frame_sel = np.linspace(0, n - 1, min(nf, n)).astype(int)
    per_frame = max_points // len(frame_sel)
    pix = max(1, int(np.sqrt(H * W / per_frame)))

    pts, cols = [], []
    for i in frame_sel:
        p = wp[i][::pix, ::pix].reshape(-1, 3).astype(np.float32)
        c = conf[i][::pix, ::pix].reshape(-1).astype(np.float32)
        im = ImageOps.exif_transpose(Image.open(frames[min(i, len(frames) - 1)]).convert("RGB"))
        im = im.resize((W, H), Image.Resampling.BILINEAR)
        arr = np.asarray(im, dtype=np.uint8)[::pix, ::pix].reshape(-1, 3)
        valid = np.isfinite(p).all(1) & np.isfinite(c)
        if not valid.any():
            continue
        thr = float(np.percentile(c[valid], 25))
        keep = valid & (c >= thr)
        pts.append(p[keep])
        cols.append(arr[keep])
    return np.concatenate(pts), np.concatenate(cols)


def _robust_limits(clouds: list[np.ndarray], cols_axes=(0, 1, 2)) -> dict[int, tuple[float, float]]:
    merged = np.concatenate([c[np.random.default_rng(0).choice(len(c), min(30000, len(c)), replace=False)]
                             for c in clouds if len(c) > 0])
    lims = {}
    for ax in cols_axes:
        lo, hi = np.percentile(merged[:, ax], [2.0, 98.0])
        pad = 0.08 * max(hi - lo, 1e-3)
        lims[ax] = (float(lo - pad), float(hi + pad))
    return lims


def render_outputs(scene_dir: Path, pred_root: Path, out_dir: Path,
                   variant: str = "gated_p3d") -> dict:
    setup_font()
    out_dir.mkdir(parents=True, exist_ok=True)
    refined = {f"{base}_{variant}": base for base in ("vggt", "vggt_omega")}

    # 1) Sample frames contact sheet (8 frames)
    frames = run_l1.scene_frames(scene_dir)
    idxs = np.linspace(0, len(frames) - 1, 8).astype(int)
    fig, axes = plt.subplots(2, 4, figsize=(11.5, 9.0))
    for ax, idx in zip(axes.ravel(), idxs):
        im = ImageOps.exif_transpose(Image.open(frames[idx]).convert("RGB"))
        ax.imshow(im)
        ax.set_title(f"Frame #{idx:02d}", fontsize=9)
        ax.axis("off")
    fig.suptitle("南头古城城门 (nantou/gate100) · 100 帧抽样展示 (540×960 竖屏)", fontsize=12)
    fig.tight_layout()
    fig.savefig(out_dir / f"{SCENE}_sample_frames.png", dpi=140)
    plt.close(fig)

    # Load all available predictions & dense clouds
    metas, poses, clouds, native_clouds = {}, {}, {}, {}
    for m in ("colmap", "vggt", "vggt_omega", *refined):
        npy = pred_root / m / DATASET / f"{SCENE}.npy"
        if not npy.exists():
            continue
        poses[m] = np.load(npy)
        metas[m] = json.loads(npy.with_suffix(".meta.json").read_text(encoding="utf-8"))
        if m in refined and metas[m].get("objective_version") != 2:
            for field in ("cost0", "cost", "cost_drop_pct"):
                metas[m].pop(field, None)
            metas[m]["legacy_cost_omitted"] = True
        if m == "colmap":
            ply = out_dir.parent / f"{SCENE}_colmap_points.ply"
            if ply.exists():
                clouds[m] = read_ply(ply)
        else:
            # Never mix a native point head with a depth lift, even on render-only.
            # A is diagnostic only. B and C use exactly the same depths, K,
            # sampling, confidence and valid-pixel policy, differing only in P.
            base = refined.get(m, m)
            if metas[m].get("frame_ids") != metas[base].get("frame_ids"):
                raise ValueError(f"unpaired camera IDs for {m}")
            source = pred_root / base / DATASET / f"{SCENE}.raw.npz"
            with np.load(source, allow_pickle=False) as raw:
                conf = raw["world_points_conf"].astype(np.float32)
                depth = raw["depth"].astype(np.float32)
                if depth.ndim == 4:
                    depth = depth[..., 0]
                K = np.asarray(metas[base]["intrinsics"], dtype=np.float64)
                if m == base:
                    native = raw["world_points"].astype(np.float32)
                    xyz, rgb = _extract_dense_cloud(native, conf, scene_dir)
                    native_clouds[base] = xyz.astype(np.float64)
                    write_ply(out_dir / f"{SCENE}_{m}_native.ply", xyz, rgb)
                    del native
                wp = run_l1.pose_only_cloud(depth, K, poses[m])
                xyz, rgb = _extract_dense_cloud(wp, conf, scene_dir)
                del wp
            write_ply(out_dir / f"{SCENE}_{m}_depth_lift.ply", xyz, rgb)
            clouds[m] = (xyz.astype(np.float64), rgb)

    # Choose common upright display frame = vggt_omega Frame 0 camera frame!
    # In Frame 0 camera frame: +X right, -Y up, +Z forward (toward the city gate).
    disp_ref = "vggt_omega" if "vggt_omega" in poses else "vggt"
    T0_inv = run_l1.invert(poses[disp_ref][0])

    def to_upright(pts_xyz: np.ndarray) -> np.ndarray:
        return (pts_xyz @ T0_inv[:3, :3].T) + T0_inv[:3, 3]

    # Compute COLMAP pseudo-GT metrics (if >= 20 registered frames) + align everything to disp_ref
    colmap_ok = "colmap" in poses and len(poses["colmap"]) >= 20
    colmap_ids = np.load(pred_root / "colmap" / DATASET / f"{SCENE}.ids.npy").astype(int) if colmap_ok else None

    aligned_poses_disp = {}
    aligned_clouds_disp = {}
    pseudo_metrics = {}
    for m, P in poses.items():
        if m == disp_ref:
            R, t, s = np.eye(3), np.zeros(3), 1.0
        elif m == "colmap" and colmap_ids is not None:
            R, t, s = fit_to_gt(P, poses[disp_ref][colmap_ids], "sim3")
        else:
            n_min = min(len(P), len(poses[disp_ref]))
            R, t, s = fit_to_gt(P[:n_min], poses[disp_ref][:n_min], "sim3")

        P_centers = apply_sim(P[:, :3, 3], R, t, s)
        aligned_poses_disp[m] = to_upright(P_centers)
        if m in clouds:
            xyz, rgb = clouds[m]
            xa = to_upright(apply_sim(xyz, R, t, s))
            aligned_clouds_disp[m] = (xa, rgb)

        if colmap_ok and m != "colmap":
            ev = eval_pose.evaluate(P[colmap_ids], poses["colmap"], align="sim3")
            pseudo_metrics[m] = {
                "ate_vs_colmap": round(float(ev["ate"]), 4),
                "rpe_t_vs_colmap": round(float(ev["rpe_t"]), 4),
                "rpe_r_vs_colmap_deg": round(float(ev["rpe_r"]), 4),
                "auc5_vs_colmap": round(float(ev["auc5"]), 4),
                "auc15_vs_colmap": round(float(ev["auc15"]), 4),
                "auc30_vs_colmap": round(float(ev["auc30"]), 4),
            }

    cloud_agreement, native_agreement = {}, {}
    if colmap_ok and "colmap" in clouds:
        c_xyz, _ = clouds["colmap"]
        # Compare COLMAP sparse cloud against each method in COLMAP pose frame (metric-free Sim3)
        for m in ("vggt", "vggt_omega", *refined):
            if m not in clouds or m not in poses:
                continue
            Rm, tm, sm = fit_to_gt(poses[m][colmap_ids], poses["colmap"], "sim3")
            m_xyz_col = apply_sim(clouds[m][0], Rm, tm, sm)
            d, _ = cKDTree(m_xyz_col).query(c_xyz, k=1)
            reverse, _ = cKDTree(c_xyz).query(m_xyz_col, k=1)
            if m in native_clouds:
                native_col = apply_sim(native_clouds[m], Rm, tm, sm)
                native_d, _ = cKDTree(native_col).query(c_xyz, k=1)
                native_agreement[m] = float(np.median(native_d))
            cloud_agreement[m] = {
                "n_points": len(m_xyz_col),
                "reverse_nn_median_vs_colmap_units": float(np.median(reverse)),
                "nn_median_vs_colmap_units": round(float(np.median(d)), 4),
                "nn_p90_vs_colmap_units": round(float(np.percentile(d, 90)), 4),
            }

    # 2) Trajectory comparison figure (3 views in upright coordinates)
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8), subplot_kw={"projection": "3d"})
    traj_styles = [
        ("colmap", "#1f77b4", "-", 2.0, f"COLMAP ({metas.get('colmap', {}).get('n_registered', 0)}/100, {metas.get('colmap', {}).get('runtime_s', 0):.1f}s)"),
        ("vggt", "#dd8452", "-", 1.6, f"VGGT-1B (100/100, {metas.get('vggt', {}).get('runtime_s', 0):.1f}s)"),
        ("vggt_omega", "#2ca02c", "-", 1.8, f"VGGT-Ω (100/100, {metas.get('vggt_omega', {}).get('runtime_s', 0):.1f}s)"),
        (f"vggt_omega_{variant}", "#9467bd", "--", 1.5, f"VGGT-Ω + {variant} BA"),
    ]
    for ax, view in zip(axes, [(15, -75), (75, -90), (10, 0)]):
        for m, col, ls, lw, lbl in traj_styles:
            if m not in aligned_poses_disp:
                continue
            pts_t = aligned_poses_disp[m]
            # Plot (X, Z, -Y) so vertical world axis in matplotlib 3D is upright!
            ax.plot(pts_t[:, 0], pts_t[:, 2], -pts_t[:, 1], ls=ls, color=col, lw=lw, label=lbl)
        ax.view_init(elev=view[0], azim=view[1])
        ax.set_xlabel("X", fontsize=8)
        ax.set_ylabel("Z (前向)", fontsize=8)
        ax.set_zlabel("-Y (高度)", fontsize=8)
        ax.set_title(f"elev={view[0]}° azim={view[1]}°", fontsize=9)
        ax.tick_params(labelsize=6.5)
    axes[0].legend(fontsize=7.5, loc="upper left")
    fig.suptitle("南头古城城门 (gate100) · 相机轨迹 Sim(3) 对齐对比", fontsize=11)
    fig.tight_layout()
    fig.savefig(out_dir / f"{SCENE}_traj_compare.png", dpi=160)
    plt.close(fig)

    # 3) 4-row x 3-view colored point cloud comparison (Front X vs -Y, Top X vs Z, Side Z vs -Y)
    rows_spec = [
        ("colmap", f"COLMAP 稀疏点云 ({metas.get('colmap', {}).get('n_registered', 0)}/100 帧, {metas.get('colmap', {}).get('n_points', 0):,} pts, {metas.get('colmap', {}).get('runtime_s', 0):.1f}s)"),
        ("vggt", f"VGGT-1B 稠密点云 (100/100 帧, 518×294, {metas.get('vggt', {}).get('runtime_s', 0):.1f}s, {metas.get('vggt', {}).get('peak_vram_gb', 0):.1f}GB)"),
        ("vggt_omega", f"VGGT-Ω 稠密点云 (100/100 帧, {metas.get('vggt_omega', {}).get('runtime_s', 0):.1f}s, {metas.get('vggt_omega', {}).get('peak_vram_gb', 0):.1f}GB)"),
        (f"vggt_{variant}", f"VGGT-1B + L3 {variant} BA"),
        (f"vggt_omega_{variant}", f"VGGT-Ω + L3 {variant} BA"),
    ]
    rows_spec = [(m, title) for m, title in rows_spec if m in aligned_clouds_disp]
    # Compute shared robust axis limits from dense feed-forward clouds so stray outliers don't zoom out
    ref_clouds = [aligned_clouds_disp[m][0] for m in ("vggt", "vggt_omega") if m in aligned_clouds_disp]
    if not ref_clouds:
        ref_clouds = [v[0] for v in aligned_clouds_disp.values()]
    lims = _robust_limits(ref_clouds)

    fig, axes = plt.subplots(len(rows_spec), 3, figsize=(15.5, 4.1 * len(rows_spec)))
    if len(rows_spec) == 1:
        axes = np.expand_dims(axes, 0)
    rng = np.random.default_rng(0)
    views_2d = [
        (0, 1, 1.0, -1.0, "正视图 Front (X vs 高度)"),
        (0, 2, 1.0, 1.0, "俯视图 Top (X vs 纵深)"),
        (2, 1, 1.0, -1.0, "侧视图 Side (纵深 vs 高度)"),
    ]
    for r_idx, (m, r_title) in enumerate(rows_spec):
        xyz, rgb = aligned_clouds_disp[m]
        keep = (
            (xyz[:, 0] >= lims[0][0]) & (xyz[:, 0] <= lims[0][1])
            & (xyz[:, 1] >= lims[1][0]) & (xyz[:, 1] <= lims[1][1])
            & (xyz[:, 2] >= lims[2][0]) & (xyz[:, 2] <= lims[2][1])
        )
        p_in, c_in = xyz[keep], rgb[keep] / 255.0
        if len(p_in) > 90000:
            sel = rng.choice(len(p_in), size=90000, replace=False)
            p_in, c_in = p_in[sel], c_in[sel]
        for c_idx, (a, b, sa, sb, v_name) in enumerate(views_2d):
            ax = axes[r_idx, c_idx]
            sz = 2.0 if m == "colmap" else 0.45
            ax.scatter(sa * p_in[:, a], sb * p_in[:, b], c=c_in, s=sz, linewidths=0, alpha=0.88)
            xlo, xhi = (lims[a][0], lims[a][1]) if sa > 0 else (-lims[a][1], -lims[a][0])
            ylo, yhi = (lims[b][0], lims[b][1]) if sb > 0 else (-lims[b][1], -lims[b][0])
            ax.set_xlim(xlo, xhi)
            ax.set_ylim(ylo, yhi)
            ax.set_aspect("equal", adjustable="box")
            ax.tick_params(labelsize=7)
            ax.grid(alpha=0.15, lw=0.4)
            if r_idx == 0:
                ax.set_title(v_name, fontsize=10, fontweight="bold", pad=22 if c_idx == 1 else 6)
            if c_idx == 0:
                ax.set_ylabel(r_title.split("(")[0].strip() + "\n-Y (高度)", fontsize=8.5, fontweight="bold")
            if c_idx == 1:
                ax.text(0.5, 1.01, r_title, transform=ax.transAxes, ha="center", va="bottom", fontsize=8.5, color="#222")
    fig.suptitle("南头古城城门 (gate100) · 3D 彩色点云多方法重建对比 (同一 Sim3 坐标系)", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig(out_dir / f"{SCENE}_clouds_compare.png", dpi=160)
    plt.close(fig)

    # 4) Close-up PPT figure: COLMAP vs VGGT-1B vs VGGT-Omega Front Elevation
    panels = [
        ("colmap", f"COLMAP 稀疏重建\n{metas.get('colmap', {}).get('n_registered', 0)}/100 帧 | {metas.get('colmap', {}).get('n_points', 0):,} pts | {metas.get('colmap', {}).get('runtime_s', 0):.1f}s"),
        ("vggt", f"VGGT-1B (CVPR'25)\n100/100 帧 | {metas.get('vggt', {}).get('runtime_s', 0):.1f}s | {metas.get('vggt', {}).get('peak_vram_gb', 0):.1f} GB"),
        ("vggt_omega", f"VGGT-Ω (CVPR'26)\n100/100 帧 | {metas.get('vggt_omega', {}).get('runtime_s', 0):.1f}s | {metas.get('vggt_omega', {}).get('peak_vram_gb', 0):.1f} GB"),
    ]
    panels = [(m, t) for m, t in panels if m in aligned_clouds_disp]
    fig, axes = plt.subplots(1, len(panels), figsize=(5.4 * len(panels), 5.6))
    if len(panels) == 1:
        axes = [axes]
    for ax, (m, title) in zip(axes, panels):
        xyz, rgb = aligned_clouds_disp[m]
        keep = (
            (xyz[:, 0] >= lims[0][0]) & (xyz[:, 0] <= lims[0][1])
            & (xyz[:, 1] >= lims[1][0]) & (xyz[:, 1] <= lims[1][1])
            & (xyz[:, 2] >= lims[2][0]) & (xyz[:, 2] <= lims[2][1])
        )
        p_in, c_in = xyz[keep], rgb[keep] / 255.0
        if len(p_in) > 120000:
            sel = rng.choice(len(p_in), size=120000, replace=False)
            p_in, c_in = p_in[sel], c_in[sel]
        ax.scatter(p_in[:, 0], -p_in[:, 1], c=c_in, s=2.2 if m == "colmap" else 0.55, linewidths=0, alpha=0.9)
        ax.set_xlim(lims[0][0], lims[0][1])
        ax.set_ylim(-lims[1][1], -lims[1][0])
        ax.set_aspect("equal", adjustable="box")
        ax.set_title(title, fontsize=9.5)
        ax.set_xlabel("X", fontsize=8)
        ax.set_ylabel("-Y (高度)", fontsize=8)
        ax.grid(alpha=0.15)
    fig.suptitle("南头古城城门 (OOD 实拍 100 帧) · 正面 3D 点云重建对比", fontsize=12)
    fig.tight_layout()
    fig.savefig(out_dir / f"{SCENE}_vggt_vs_omega_closeup.png", dpi=160)
    plt.close(fig)

    summary = {
        "dataset": DATASET, "scene": SCENE, "n_input": 100, "colmap_ok": colmap_ok,
        "methods": {m: {k: v for k, v in metas[m].items() if k not in ("intrinsics", "frame_ids")}
                    for m in metas},
        "pseudo_gt_vs_colmap": pseudo_metrics,
        "cloud_source": "depth_lift_for_both_before_and_after",
        "native_head_diagnostic_median_only": native_agreement,
        "cloud_agreement_vs_colmap": cloud_agreement,
        "exports": [str(p.relative_to(ROOT)) for p in sorted(out_dir.glob(f"{SCENE}_*"))],
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--variant", choices=run_l3.P3D_VARIANTS, default="gated_p3d")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--render-only", action="store_true")
    args = ap.parse_args(argv)

    scene_dir = ROOT / "data" / DATASET / SCENE
    pred_root = ROOT / "predictions"
    out_dir = ROOT / "views" / "export" / DATASET

    if not args.render_only:
        cfg = run_l1.load_config(ROOT / "configs" / "l1_main.yaml")
        cfg["repos"] = {"vggt": str(ROOT / "third_party" / "vggt"),
                        "vggt_omega": str(ROOT / "third_party" / "vggt-omega")}
        cfg["device"] = "cuda:0"
        cfg["max_frames"] = 100
        cfg["save_raw"] = True

        run_colmap_nantou(scene_dir, pred_root, out_dir / "_colmap_model", out_dir,
                          max_frames=100, force=args.force)
        run_vggt_portrait(scene_dir, pred_root, cfg, force=args.force)
        run_vggt_omega_nantou(pred_root, cfg, force=args.force)
        for base in ("vggt", "vggt_omega"):
            run_l3_gated_p3d_nantou(base, pred_root, force=args.force, variant=args.variant)

    render_outputs(scene_dir, pred_root, out_dir / args.variant, variant=args.variant)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""L1 method registry + unified runner.

Every method is reduced to the same contract (`data/README.md`):

    predictions/{method}/{dataset}/{scene}.npy        (N,4,4) float64, camera-to-world, OpenCV
    predictions/{method}/{dataset}/{scene}.meta.json   runtime_s / peak_vram_gb / n_frames / frame_ids ...
    predictions/{method}/{dataset}/{scene}.raw.npz     (optional) pose_enc / depth / points / conf, 供 L3 门控用

Converters live *here*, never in `eval_pose.py`: a method that emits world-to-camera, or a
Colmap/Blender axis convention, inverts it in its own runner (AGENTS.md §2).

    python -m track2.run_l1 --method vggt --dataset tum_rgbd --scene rgbd_dataset_freiburg1_xyz
    python -m track2.run_l1 --method all --dataset 7scenes --scene fire --max-frames 40
    python -m track2.run_l1 --list
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import time
import traceback
from pathlib import Path

import numpy as np

# --------------------------------------------------------------------------- helpers
def invert(T: np.ndarray) -> np.ndarray:
    R, t = T[:3, :3], T[:3, 3]
    out = np.eye(4, dtype=np.float64)
    out[:3, :3] = R.T
    out[:3, 3] = -R.T @ t
    return out


def pose_only_cloud(depth, K, poses):
    """Shared B/C cloud constructor. Fail instead of comparing unequal views."""
    n = len(depth)
    if depth.ndim != 3 or K.shape != (n,3,3) or poses.shape != (n,4,4):
        raise ValueError("depth, intrinsics and poses must share identical view order/count")
    if not np.isfinite(poses).all() or not np.isfinite(K).all() or np.any(K[:,(0,1),(0,1)] <= 0):
        raise ValueError("invalid camera")
    return VGGTOmegaRunner._backproject_depth(depth, K, poses)


def w2c_34_to_c2w(ext: np.ndarray) -> np.ndarray:
    """(N,3,4) world-to-camera -> (N,4,4) camera-to-world."""
    ext = np.asarray(ext, dtype=np.float64)
    out = np.tile(np.eye(4), (len(ext), 1, 1))
    out[:, :3, :4] = ext
    return np.stack([invert(T) for T in out])


def scene_frames(scene_dir: Path) -> list[Path]:
    img_dir = scene_dir / "images"
    exts = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}
    return sorted(p for p in img_dir.iterdir() if p.suffix.lower() in exts)


def read_meta(scene_dir: Path) -> dict:
    p = scene_dir / "meta.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def gpu_peak_gb(device: int | None = None) -> float:
    try:
        import torch
        if not torch.cuda.is_available():
            return float("nan")
        return float(torch.cuda.max_memory_allocated(device) / 1e9)
    except Exception:
        return float("nan")


# --------------------------------------------------------------------------- runners
class Runner:
    name = "base"
    needs_gpu = False

    def run(self, scene_dir: Path, cfg: dict) -> tuple[np.ndarray, dict]:
        """Return (poses_c2w (N,4,4), info dict). Raise on unsupported input."""
        raise NotImplementedError


def _db_keypoint_count(db_path) -> int:
    """统计 database.db 里的关键点总数：判断慢在特征爆炸还是匹配爆炸。"""
    try:
        import sqlite3
        con = sqlite3.connect(str(db_path))
        try:
            rows = con.execute("SELECT rows FROM keypoints").fetchall()
        finally:
            con.close()
        return int(sum(r[0] for r in rows))
    except Exception:
        return -1


class ColmapRunner(Runner):
    """pycolmap (no GUI binary needed): extract -> exhaustive match -> incremental mapping."""

    name = "colmap"

    def run(self, scene_dir: Path, cfg: dict) -> tuple[np.ndarray, dict]:
        import pycolmap

        frames = scene_frames(scene_dir)[: cfg["max_frames"] or None]
        tmp = Path(tempfile.mkdtemp(prefix="colmap_"))
        db = tmp / "database.db"
        out_dir = tmp / "sparse"
        out_dir.mkdir()
        # 关键：只喂选中的那 N 帧。直接给 scene_dir/"images" 会让 COLMAP 处理整个目录
        # （fr2 有 367 帧，max_frames=100 却把 367 帧全注册进去了，主表的 n_frames 直接失真）。
        sel_dir = tmp / "selected_images"
        sel_dir.mkdir()
        for f in frames:
            (sel_dir / f.name).symlink_to(f.resolve())
        t0 = time.time()
        cam_mode = getattr(pycolmap, "CameraMode", None)
        kwargs = {}
        if cam_mode is not None:
            kwargs["camera_mode"] = cam_mode.AUTO
        # 分步计时 + 分步打印：不加这层的话，慢在 extract / match / mapper 哪一步完全看不出来
        # （fr2 曾经跑了 30 分钟没有任何输出，就是因为 run_all.sh 里那层 grep 把日志吃掉了）
        print(f"[colmap] {scene_dir.name}: {len(frames)} images -> extract_features", flush=True)
        pycolmap.extract_features(db, sel_dir, **kwargs)
        t1 = time.time()
        n_kp = _db_keypoint_count(db)
        print(f"[colmap] extract_features {t1 - t0:.1f}s  keypoints={n_kp}", flush=True)

        print("[colmap] match_exhaustive", flush=True)
        pycolmap.match_exhaustive(db)
        t2 = time.time()
        n_pairs = (len(frames) * (len(frames) - 1)) // 2
        print(f"[colmap] match_exhaustive {t2 - t1:.1f}s  images={len(frames)} "
              f"pairs={n_pairs}", flush=True)

        print("[colmap] incremental_mapping (单线程为主，GPU 帮不上)", flush=True)
        recs = pycolmap.incremental_mapping(db, sel_dir, out_dir)
        t3 = time.time()
        print(f"[colmap] mapper {t3 - t2:.1f}s  -> {len(recs)} reconstruction(s)", flush=True)
        for k, r in recs.items():
            print(f"[colmap]   rec{k}: images={r.num_reg_images()} points={r.num_points3D()}", flush=True)
        runtime = time.time() - t0
        if not recs:
            raise RuntimeError("colmap: incremental_mapping produced no reconstruction")
        rec = max(recs.values(), key=lambda r: r.num_reg_images())

        poses, ids = [], []
        for i, p in enumerate(frames):
            img = rec.find_image_with_name(p.name) if hasattr(rec, "find_image_with_name") else None
            if img is None:
                img = next((im for im in rec.images.values() if im.name == p.name), None)
            if img is None:
                continue
            T_w2c = _pycolmap_cam_from_world(img, rec)
            poses.append(invert(T_w2c))
            ids.append(i)
        shutil.rmtree(tmp, ignore_errors=True)
        if len(poses) < 3:
            raise RuntimeError(f"colmap: only {len(poses)} images registered")
        info = {"runtime_s": runtime, "peak_vram_gb": 0.0, "frame_ids": ids,
                "n_registered": len(ids), "n_input": len(frames),
                "registration_rate": len(ids) / max(len(frames), 1),
                "n_points": int(rec.num_points3D()),
                "note": "pycolmap incremental SfM; unregistered frames dropped"}
        return np.stack(poses), info


def _pycolmap_cam_from_world(img, rec) -> np.ndarray:
    """pycolmap API drift: Rigid3d / matrix shape / attribute-vs-method."""
    rig = getattr(img, "cam_from_world", None)
    if callable(rig):
        rig = rig()
    if rig is None and hasattr(rec, "cam_from_world"):
        rig = rec.cam_from_world
    if rig is None:
        raise RuntimeError("pycolmap: cannot read cam_from_world")
    m = None
    if hasattr(rig, "matrix"):
        mm = rig.matrix
        m = mm() if callable(mm) else mm
    m = np.asarray(m, dtype=np.float64) if m is not None else None
    if m is not None and m.shape == (4, 4):
        return m
    if m is not None and m.shape == (3, 4):
        T = np.eye(4)
        T[:3, :4] = m
        return T
    R = np.asarray(rig.rotation.matrix(), dtype=np.float64)
    t = np.asarray(rig.translation, dtype=np.float64).reshape(3)
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t
    return T


class VGGTRunner(Runner):
    name = "vggt"
    needs_gpu = True
    hf_id = "facebook/VGGT-1B"
    out_keys = ("pose_enc", "depth", "world_points", "world_points_conf")

    def _load_model(self, cfg):
        import torch
        repo = Path(cfg["repos"]["vggt"]).expanduser()
        if str(repo) not in sys.path:
            sys.path.insert(0, str(repo))
        from vggt.models.vggt import VGGT
        hf_id = cfg.get("vggt_ckpt") or self.hf_id
        model = VGGT.from_pretrained(hf_id).to(cfg["device"]).eval()
        return model, torch

    def _preprocess(self, cfg, frames):
        repo = Path(cfg["repos"]["vggt"]).expanduser()
        if str(repo) not in sys.path:
            sys.path.insert(0, str(repo))
        from vggt.utils.load_fn import load_and_preprocess_images
        return load_and_preprocess_images([str(p) for p in frames])

    def run(self, scene_dir: Path, cfg: dict) -> tuple[np.ndarray, dict]:
        repo = Path(cfg["repos"]["vggt"]).expanduser()
        if str(repo) not in sys.path:
            sys.path.insert(0, str(repo))
        import torch
        from vggt.utils.pose_enc import pose_encoding_to_extri_intri

        frames = scene_frames(scene_dir)[: cfg["max_frames"] or None]
        model, torch = self._load_model(cfg)
        images = self._preprocess(cfg, frames)
        if cfg["max_frames"]:
            images = images[: cfg["max_frames"]]
        images = images.to(cfg["device"])
        dtype = getattr(torch, cfg["dtype"])
        torch.cuda.reset_peak_memory_stats() if torch.cuda.is_available() else None
        t0 = time.time()
        with torch.no_grad(), torch.autocast("cuda", dtype=dtype, enabled=torch.cuda.is_available()):
            preds = model(images)
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        runtime = time.time() - t0

        H, W = images.shape[-2:]
        ext, intr = pose_encoding_to_extri_intri(preds["pose_enc"], (H, W))
        ext = ext.squeeze(0).float().cpu().numpy()          # (N,3,4) w2c
        poses = w2c_34_to_c2w(ext)
        info = {"runtime_s": runtime, "peak_vram_gb": gpu_peak_gb(),
                "frame_ids": list(range(len(frames))), "n_registered": len(frames),
                "n_input": len(frames), "registration_rate": 1.0,
                "input_res": [int(H), int(W)], "dtype": cfg["dtype"],
                "intrinsics": np.asarray(intr.squeeze(0).float().cpu().numpy()).tolist()}
        raw = {}
        for k in self.out_keys:
            if k in preds:
                v = preds[k]
                raw[k] = v.squeeze(0).to(torch.float16).cpu().numpy() if torch.is_tensor(v) else v
        info["_raw"] = raw
        return poses, info


class VGGTOmegaRunner(VGGTRunner):
    """VGGT-Ω (CVPR'26). API 与 VGGT 不同，按仓库实际入口接；权重用复现 checkpoint。"""

    name = "vggt_omega"
    hf_id = "facebook/VGGT-Omega"
    out_keys = ("pose_enc", "depth", "world_points", "world_points_conf")

    @staticmethod
    def _backproject_depth(depth, K, poses_c2w):
        """depth:(N,H,W) K:(N,3,3) poses_c2w:(N,4,4) -> world_points:(N,H,W,3)"""
        N, H, W = depth.shape
        ys, xs = np.meshgrid(np.arange(H, dtype=np.float32),
                             np.arange(W, dtype=np.float32), indexing="ij")
        world = np.zeros((N, H, W, 3), dtype=np.float32)
        for i in range(N):
            fx, fy = float(K[i, 0, 0]), float(K[i, 1, 1])
            cx, cy = float(K[i, 0, 2]), float(K[i, 1, 2])
            d = depth[i].astype(np.float32)
            valid = np.isfinite(d) & (d > 1e-6)
            x_cam = (xs - cx) * d / fx
            y_cam = (ys - cy) * d / fy
            z_cam = d
            P_cam = np.stack([x_cam, y_cam, z_cam], axis=-1)  # (H,W,3)
            R = poses_c2w[i, :3, :3].astype(np.float32)
            t = poses_c2w[i, :3, 3].astype(np.float32)
            P_world = P_cam @ R.T + t
            P_world[~valid] = np.nan
            world[i] = P_world
        return world

    def _load_model(self, cfg):
        import torch
        repo = Path(cfg["repos"]["vggt_omega"]).expanduser()
        if str(repo) not in sys.path:
            sys.path.insert(0, str(repo))
        mod, cls = _import_first([
            (repo, "vggt_omega.models.vggt_omega", "VGGTOmega"),
            (repo, "vggt_omega.models.vggt", "VGGT"),
            (repo, "vggt.models.vggt", "VGGT"),
        ])
        ckpt = cfg.get("omega_ckpt")
        if ckpt and Path(ckpt).exists():
            model = cls()
            state = torch.load(ckpt, map_location="cpu")
            state = state.get("model", state.get("state_dict", state))
            model.load_state_dict(state, strict=False)
            model = model.to(cfg["device"]).eval()
        else:
            hf_id = cfg.get("vggt_omega_ckpt") or cfg.get("omega_ckpt_id") or self.hf_id
            model = cls.from_pretrained(hf_id).to(cfg["device"]).eval()
        return model, torch

    def _preprocess(self, cfg, frames):
        repo = Path(cfg["repos"]["vggt_omega"]).expanduser()
        if str(repo) not in sys.path:
            sys.path.insert(0, str(repo))
        from importlib import import_module
        paths = [str(p) for p in frames]
        for mod_name in ("vggt_omega.utils.load_fn", "vggt_omega.utils.load_fn_vggt",
                         "vggt.utils.load_fn"):
            try:
                mod = import_module(mod_name)
                fn = getattr(mod, "load_and_preprocess_images", None)
                if fn is None:
                    continue
                try:
                    return fn(paths, image_resolution=cfg.get("omega_res", 416))
                except TypeError:
                    return fn(paths)
            except Exception:
                continue
        raise RuntimeError("vggt_omega: load_and_preprocess_images not found in repo")

    def run(self, scene_dir: Path, cfg: dict) -> tuple[np.ndarray, dict]:
        """VGGT-Ω 不输出 world_points / world_points_conf，
        这里用 depth + pose_enc + intrinsics 反投影补齐，供 run_l3 BA 使用。"""
        repo = Path(cfg["repos"]["vggt_omega"]).expanduser()
        if str(repo) not in sys.path:
            sys.path.insert(0, str(repo))
        import torch
        from importlib import import_module
        # VGGT-Ω 用 encoding_to_camera；VGGT 用 pose_encoding_to_extri_intri；返回值一致
        try:
            pose_mod = import_module("vggt_omega.utils.pose_enc")
            pose_decode = pose_mod.encoding_to_camera
        except (ImportError, AttributeError):
            pose_mod = import_module("vggt.utils.pose_enc")
            pose_decode = pose_mod.pose_encoding_to_extri_intri

        frames = scene_frames(scene_dir)[: cfg["max_frames"] or None]
        model, torch = self._load_model(cfg)
        images = self._preprocess(cfg, frames)
        if cfg["max_frames"]:
            images = images[: cfg["max_frames"]]
        images = images.to(cfg["device"])
        dtype = getattr(torch, cfg["dtype"])
        torch.cuda.reset_peak_memory_stats() if torch.cuda.is_available() else None
        t0 = time.time()
        with torch.no_grad(), torch.autocast("cuda", dtype=dtype, enabled=torch.cuda.is_available()):
            preds = model(images)
        torch.cuda.synchronize() if torch.cuda.is_available() else None
        runtime = time.time() - t0

        H, W = images.shape[-2:]
        ext, intr = pose_decode(preds["pose_enc"], (H, W))
        ext = ext.squeeze(0).float().cpu().numpy()          # (N,3,4) w2c
        poses = w2c_34_to_c2w(ext)
        intr_np = intr.squeeze(0).float().cpu().numpy()     # (N,3,3) or (N,4)
        if intr_np.ndim == 2 and intr_np.shape[1] == 4:
            # (fx, fy, cx, cy) -> (N,3,3)
            K = np.zeros((len(intr_np), 3, 3), dtype=np.float64)
            K[:, 0, 0] = intr_np[:, 0]
            K[:, 1, 1] = intr_np[:, 1]
            K[:, 0, 2] = intr_np[:, 2]
            K[:, 1, 2] = intr_np[:, 3]
            K[:, 2, 2] = 1.0
        else:
            K = intr_np

        # depth: (N,H,W) or (N,H,W,1)
        depth_t = preds.get("depth")
        if depth_t is None:
            raise RuntimeError("vggt_omega: model output missing 'depth'")
        depth = depth_t.squeeze(0).float().cpu().numpy()
        if depth.ndim == 4:
            depth = depth[..., 0]
        depth = depth.astype(np.float32)

        world_points = self._backproject_depth(depth, K, poses)  # (N,H,W,3)

        # world_points_conf: 用 depth_conf 代理；若没有则用 depth>0 的二值
        conf_t = preds.get("depth_conf")
        if conf_t is not None:
            conf = conf_t.squeeze(0).float().cpu().numpy()
            if conf.ndim == 4:
                conf = conf[..., 0]
            conf = conf.astype(np.float32)
        else:
            conf = (depth > 1e-6).astype(np.float32)

        info = {"runtime_s": runtime, "peak_vram_gb": gpu_peak_gb(),
                "frame_ids": list(range(len(frames))), "n_registered": len(frames),
                "n_input": len(frames), "registration_rate": 1.0,
                "input_res": [int(H), int(W)], "dtype": cfg["dtype"],
                "intrinsics": K.tolist(),
                "omega_note": "world_points backprojected from depth+pose; world_points_conf=depth_conf"}
        raw = {"pose_enc": preds["pose_enc"].squeeze(0).to(torch.float16).cpu().numpy(),
               "depth": depth.astype(np.float16),
               "world_points": world_points.astype(np.float16),
               "world_points_conf": conf.astype(np.float16)}
        info["_raw"] = raw
        return poses, info


def _resolve(repo: Path, module: str, attr: str):
    from importlib import import_module
    return getattr(import_module(module), attr)


def _import_first(candidates):
    from importlib import import_module
    errs = []
    for _repo, module, cls in candidates:
        try:
            return None, getattr(import_module(module), cls)
        except Exception as exc:
            errs.append(f"{module}.{cls}: {type(exc).__name__}: {exc}")
    raise RuntimeError("cannot import model class; tried:\n  " + "\n  ".join(errs))


class PendingRunner(Runner):
    """接口已定、实现待接（保持 --list 与 --method all 的可见性）。"""

    def __init__(self, name, reason):
        self.name = name
        self.reason = reason

    def run(self, scene_dir: Path, cfg: dict):
        raise NotImplementedError(f"{self.name}: adapter pending -- {self.reason}")


REGISTRY: dict[str, Runner] = {
    "colmap": ColmapRunner(),
    "glomap": PendingRunner("glomap", "需 conda install -c conda-forge glomap 后接 CLI（global SfM，堵『挑靶子』质疑）"),
    "vggt": VGGTRunner(),
    "vggt_omega": VGGTOmegaRunner(),
    "dust3r": PendingRunner("dust3r", "naver/dust3r + 全局对齐（范式锚点，N 帧误差累积）"),
    "spann3r": PendingRunner("spann3r", "HengyiWang/Spann3R 空间记忆增量式"),
    "cut3r": PendingRunner("cut3r", "CUT3R/CUT3R state 式流式，帧序实验对照组"),
    "fast3r": PendingRunner("fast3r", "facebookresearch/fast3r，精度-成本 Pareto 端点"),
    "hloc_roma": PendingRunner("hloc_roma", "hloc + RoMa 学习前端（选做）"),
}


# --------------------------------------------------------------------------- driver
def load_config(path: Path | None) -> dict:
    cfg = {"device": "cuda:0", "dtype": "bfloat16", "max_frames": 100,
           "repos": {"vggt": "~/third_party/vggt", "vggt_omega": "~/third_party/vggt-omega"},
           "omega_ckpt": None, "save_raw": False, "seed": 0,
           "data_root": "data", "pred_root": "predictions", "protocol_version": 2}
    # 协议里的 max_frames_default 是唯一权威（docs/eval_protocol.yaml）
    if Path("docs/eval_protocol.yaml").exists():
        try:
            import yaml
            proto = yaml.safe_load(Path("docs/eval_protocol.yaml").read_text(encoding="utf-8")) or {}
            g = proto.get("global") or {}
            cfg["max_frames"] = int(g.get("max_frames_default", cfg["max_frames"]))
            cfg["protocol_version"] = int(proto.get("version", cfg["protocol_version"]))
        except Exception:
            pass
    if path and Path(path).exists():
        import yaml
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        d = raw.pop("defaults", {}) or {}
        raw.pop("runtime", None)
        for k in ("save_pointcloud", "save_conf", "save_depth"):
            d.pop(k, None)
        cfg.update({k: v for k, v in d.items() if k in {"max_frames", "image_short_side",
                                                        "device", "dtype", "seed", "save_raw"}})
        methods = raw.pop("methods", {}) or {}
        # 方法名 -> ckpt / 备注（保持 l1_main.yaml 的写法，不再重复一份）
        for name, spec in methods.items():
            if isinstance(spec, dict) and spec.get("ckpt"):
                cfg[f"{name}_ckpt"] = spec["ckpt"]
                if name == "vggt_omega":
                    cfg["omega_ckpt_id"] = spec["ckpt"]
                    if spec.get("local_ckpt"):
                        cfg["omega_ckpt"] = spec["local_ckpt"]
        cfg["l1_datasets"] = raw.get("datasets") or {}
        cfg["method_specs"] = methods
        cfg.update({k: v for k, v in raw.items() if k not in {"datasets", "methods"}})
    return cfg


def run_one(method: str, dataset: str, scene: str, cfg: dict, pred_root: Path,
            force: bool = False) -> dict:
    scene_dir = Path(cfg["data_root"]) / dataset / scene
    if not scene_dir.is_dir():
        raise FileNotFoundError(f"{scene_dir} missing (run track2.prepare first)")
    out_npy = pred_root / method / dataset / f"{scene}.npy"
    if out_npy.exists() and not force:
        print(f"[skip] {out_npy} exists (use --force)")
        return {"method": method, "dataset": dataset, "scene": scene, "skipped": True}

    runner = REGISTRY[method]
    t0 = time.time()
    poses, info = runner.run(scene_dir, cfg)
    poses = np.asarray(poses, dtype=np.float64)
    if poses.ndim != 3 or poses.shape[1:] != (4, 4):
        raise ValueError(f"{method}: runner returned {poses.shape}, expected (N,4,4)")
    dets = np.linalg.det(poses[:, :3, :3])
    if not np.allclose(dets, 1.0, atol=1e-3):
        raise ValueError(f"{method}: det(R) away from 1 ({dets.min():.4f}..{dets.max():.4f}) "
                         "-> wrong convention or transposed input")
    raw = info.pop("_raw", None)
    info.setdefault("runtime_s", time.time() - t0)
    info.update({"method": method, "dataset": dataset, "scene": scene,
                 "pose_convention": "camera_to_world_opencv",
                 "protocol_version": cfg.get("protocol_version", 1),
                 "stride": read_meta(scene_dir).get("stride"),
                 "align": read_meta(scene_dir).get("align")})
    out_npy.parent.mkdir(parents=True, exist_ok=True)
    np.save(out_npy, poses)
    (out_npy.with_suffix(".meta.json")).write_text(
        json.dumps({k: v for k, v in info.items() if not k.startswith("_")},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    np.save(out_npy.with_suffix(".ids.npy"), np.asarray(info["frame_ids"], dtype=np.int64))
    if raw is not None and cfg.get("save_raw"):
        np.savez_compressed(out_npy.with_suffix(".raw.npz"), **raw)
    print(f"[ok] {method}/{dataset}/{scene}: {len(poses)} poses, "
          f"{info['runtime_s']:.1f}s, peak {info.get('peak_vram_gb', float('nan')):.1f} GB")
    return info


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--method", default="all")
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--scene", default=None)
    ap.add_argument("--config", type=Path, default=Path("configs/l1_main.yaml"))
    ap.add_argument("--data-root", default=None)
    ap.add_argument("--pred-root", type=Path, default=Path("predictions"))
    ap.add_argument("--device", default=None)
    ap.add_argument("--dtype", default=None, choices=["bfloat16", "float16", "float32"])
    ap.add_argument("--max-frames", type=int, default=None)
    ap.add_argument("--save-raw", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args(argv)

    if args.list:
        for name, r in REGISTRY.items():
            state = "pending" if isinstance(r, PendingRunner) else "ready"
            extra = f" -- {r.reason}" if isinstance(r, PendingRunner) else ""
            print(f"{name:12s} {state}{extra}")
        return 0

    cfg = load_config(args.config)
    for k in ("device", "dtype"):
        if getattr(args, k):
            cfg[k] = getattr(args, k)
    if args.max_frames is not None:
        cfg["max_frames"] = args.max_frames
    if args.save_raw:
        cfg["save_raw"] = True
    cfg.setdefault("data_root", args.data_root or "data")
    if args.data_root:
        cfg["data_root"] = args.data_root

    methods = list(REGISTRY) if args.method == "all" else [args.method]
    for m in methods:
        if m not in REGISTRY:
            raise SystemExit(f"unknown method {m!r}; see --list")

    # 场景列表：优先命令行；否则按 dataset 扫 data/<ds>/*
    data_root = Path(cfg["data_root"])
    jobs = []
    datasets = [args.dataset] if args.dataset else sorted(
        d.name for d in data_root.iterdir() if d.is_dir() and d.name != "_raw") if data_root.exists() else []
    for ds in datasets:
        scenes = [args.scene] if args.scene else sorted(
            d.name for d in (data_root / ds).iterdir() if (d / "gt_poses.npy").exists())
        for sc in scenes:
            jobs.append((ds, sc))

    failures = []
    for ds, sc in jobs:
        for m in methods:
            try:
                run_one(m, ds, sc, cfg, Path(args.pred_root), force=args.force)
            except NotImplementedError as exc:
                print(f"[pending] {exc}")
            except Exception as exc:
                print(f"[fail] {m}/{ds}/{sc}: {type(exc).__name__}: {exc}")
                if os.environ.get("TRACK2_TRACE"):
                    traceback.print_exc()
                failures.append((m, ds, sc, repr(exc)))
    if failures:
        print(f"\n{len(failures)} failure(s):")
        for f in failures:
            print("  -", f)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
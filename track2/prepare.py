#!/usr/bin/env python3
"""Dataset -> L0 layout converter.

Output contract (must match `data/README.md` and `track2/check_data.py`):

    data/<dataset>/<scene>/
    ├── images/{idx:06d}{ext}     # stride-sampled frames, name == order
    ├── gt_poses.npy              # (N,4,4) float64, camera-to-world, OpenCV axes
    └── meta.json                 # n_frames / stride / align / intrinsics / source

Everything downstream (runners, eval_pose, eval_geo) only ever reads this layout, so any
dataset quirk (w2c vs c2w, mm vs m, timestamp association) is absorbed *here* and nowhere
else.  `--dry-run` prints what would be written without touching the disk.

    python -m track2.prepare --dataset tum_rgbd --scene rgbd_dataset_freiburg1_xyz \
        --raw ~/track2/data/_raw/tum_rgbd --stride 10 --dry-run

    python -m track2.prepare --dataset 7scenes --scene chess --raw ~/track2/data/_raw/7scenes

Supported: 7scenes, tum_rgbd, kitti_odom, dtu (points only for geometry metrics).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import sys
from pathlib import Path

import numpy as np

IMG_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}

# 官方内参（这些数据集不随帧变化，硬编码比"从某处猜"更可靠）
INTRINSICS = {
    # 7-Scenes: 640x480, focal 585 (Kinect v1)
    "7scenes": dict(fx=585.0, fy=585.0, cx=320.0, cy=240.0, w=640, h=480),
    # TUM-RGBD 三个常用序列（官方 calib）
    "rgbd_dataset_freiburg1_xyz": dict(fx=517.306504, fy=516.469215, cx=318.643040, cy=255.313989, w=640, h=480),
    "rgbd_dataset_freiburg2_xyz": dict(fx=520.908620, fy=521.007327, cx=325.141442, cy=249.701764, w=640, h=480),
    "rgbd_dataset_freiburg3_long_office_household": dict(
        fx=535.433067, fy=539.250608, cx=320.079219, cy=247.184670, w=640, h=480),
    # KITTI odometry (grayscale, cam0)
    "kitti_odom": dict(fx=718.856, fy=718.856, cx=607.1928, cy=185.2157, w=1241, h=376),
}

ALIGN_BY_DATASET = {
    "7scenes": "se3",
    "tum_rgbd": "se3",
    "dtu": "se3",
    "nrgbd": "se3",
    "eth3d": "se3",
    "oxford_spires": "se3",
    "kitti_odom": "sim3",
    "sintel": "sim3",
}


# --------------------------------------------------------------------------- utils
def log(msg: str) -> None:
    print(msg, flush=True)


def list_images(d: Path) -> list[Path]:
    if not d.is_dir():
        return []
    return sorted(p for p in d.iterdir() if p.suffix.lower() in IMG_EXT)


def quat_to_R(qx: float, qy: float, qz: float, qw: float) -> np.ndarray:
    n = math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw)
    if n < 1e-12:
        return np.eye(3)
    x, y, z, w = qx / n, qy / n, qz / n, qw / n
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ], dtype=np.float64)


def rt_to_T(R: np.ndarray, t: np.ndarray) -> np.ndarray:
    T = np.eye(4, dtype=np.float64)
    T[:3, :3] = R
    T[:3, 3] = np.asarray(t, dtype=np.float64).reshape(3)
    return T


def invert(T: np.ndarray) -> np.ndarray:
    R, t = T[:3, :3], T[:3, 3]
    out = np.eye(4, dtype=np.float64)
    out[:3, :3] = R.T
    out[:3, 3] = -R.T @ t
    return out


def read_matrix_txt(path: Path, rows: int, cols: int) -> np.ndarray:
    vals = np.asarray(path.read_text().split(), dtype=np.float64)
    if vals.size != rows * cols:
        raise ValueError(f"{path}: expected {rows*cols} values, got {vals.size}")
    return vals.reshape(rows, cols)


def read_pose_txt_4x4(path: Path) -> np.ndarray:
    return read_matrix_txt(path, 4, 4)


def read_kitti_pose_txt(path: Path) -> np.ndarray:
    """KITTI poses/XX.txt: one 3x4 per line, cam0 -> world (already c2w)."""
    rows = [ln.split() for ln in path.read_text().splitlines() if ln.strip()]
    vals = np.asarray(rows, dtype=np.float64)
    if vals.shape[1] != 12:
        raise ValueError(f"{path}: expected 12 columns, got {vals.shape[1]}")
    out = np.tile(np.eye(4), (len(vals), 1, 1))
    out[:, :3, :4] = vals.reshape(-1, 3, 4)
    return out


def read_tum_txt(path: Path) -> list[list[str]]:
    rows = []
    for ln in path.read_text().splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        rows.append(ln.split())
    return rows


# --------------------------------------------------------------------------- writers
def link_or_copy(src: Path, dst: Path, mode: str) -> None:
    if dst.exists():
        dst.unlink()
    if mode == "hardlink":
        try:
            os.link(src, dst)
            return
        except OSError:
            pass
    if mode == "symlink":
        os.symlink(src.resolve(), dst)
        return
    shutil.copy2(src, dst)


def write_scene(out_dir: Path, frames: list[tuple[Path, np.ndarray]], *,
                dataset: str, scene: str, stride: int, align: str,
                intrinsics: dict, copy_mode: str = "hardlink",
                extra: dict | None = None, dry_run: bool = False) -> dict:
    poses = np.stack([p for _, p in frames]) if frames else np.zeros((0, 4, 4))
    if len(frames) < 3:
        raise ValueError(f"{scene}: only {len(frames)} frames after stride {stride}, need >=3")

    meta = {
        "dataset": dataset, "scene": scene, "n_frames": int(len(frames)),
        "stride": int(stride), "align": align,
        "intrinsics": {k: (float(v) if isinstance(v, (int, float)) else v)
                       for k, v in (intrinsics or {}).items()},
        "pose_convention": "camera_to_world_opencv",
        **(extra or {}),
    }

    log(f"[{dataset}/{scene}] n_frames={len(frames)} stride={stride} align={align}")
    log(f"  first frame: {frames[0][0].name}")
    log(f"  last  frame: {frames[-1][0].name}")
    log(f"  first centre: {np.round(frames[0][1][:3, 3], 4).tolist()}")
    log(f"  last  centre: {np.round(frames[-1][1][:3, 3], 4).tolist()}")
    if dry_run:
        log("  (dry run: nothing written)")
        return meta

    img_dir = out_dir / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    for i, (src, _) in enumerate(frames):
        link_or_copy(src, img_dir / f"{i:06d}{src.suffix.lower()}", copy_mode)
    np.save(out_dir / "gt_poses.npy", poses)
    (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


# --------------------------------------------------------------------------- 7scenes
def _project_SO3(M: np.ndarray) -> np.ndarray:
    """把近似旋转投影到最近的 SO(3)。

    7-Scenes 的 pose.txt 只有 7 位有效数字，R 的正交误差可达 ~3e-4，
    会被 check_data 的 1e-4 容差判成"转置/非法旋转"。投影后 det(R)=1、R^T R=I。
    """
    U, _, Vt = np.linalg.svd(M)
    d = np.sign(np.linalg.det(U @ Vt))
    return U @ np.diag([1.0, 1.0, d]) @ Vt


SEVEN_SCENES_MAX_FRAMES = 100   # 协议 global.max_frames_default；stride=null 时每场景自适应到 ~100 帧


def read_7scenes_split(root: Path, split: str) -> set[str] | None:
    """读 7-Scenes 官方 split 文件，返回允许的 sequence 目录名集合（如 {'seq-03','seq-05'}）。

    官方 TestSplit.txt / TrainSplit.txt 每行列一个**序列名**（`sequence3`），不是帧号，
    映射到磁盘目录 `seq-03`。文件不存在时返回 None，由调用方回退到全部序列。
    """
    fname = {"test": "TestSplit.txt", "train": "TrainSplit.txt"}.get(split)
    if fname is None:
        raise ValueError(f"7scenes: unknown split {split!r} (expect 'test' or 'train')")
    path = root / fname
    if not path.exists():
        return None
    names = set()
    for ln in path.read_text().splitlines():
        digits = "".join(ch for ch in ln if ch.isdigit())
        if digits:
            names.add(f"seq-{int(digits):02d}")
    return names


def prepare_7scenes(raw: Path, scene: str, out: Path, stride: int | None, *, split: str = "test",
                    max_frames: int = SEVEN_SCENES_MAX_FRAMES,
                    dry_run=False, copy_mode="hardlink") -> dict:
    root = raw / scene
    if not root.is_dir():
        cands = [p for p in raw.rglob(scene) if p.is_dir()]
        if not cands:
            raise FileNotFoundError(f"{scene} not found under {raw}")
        root = cands[0]
    allowed = read_7scenes_split(root, split)
    if allowed is None:
        log(f"[warn] {scene}: {split} split file missing -> using ALL sequences")
    items = []
    for pose in sorted(root.rglob("*.pose.txt")):
        seq = pose.parent.name
        if allowed is not None and seq not in allowed:
            continue
        img = pose.with_name(pose.name.replace(".pose.txt", ".color.png"))
        if not img.exists():
            img = pose.with_name(pose.name.replace(".pose.txt", ".color.jpg"))
        if not img.exists():
            continue
        # 7-Scenes pose.txt 已经是 c2w（世界<-相机），单位米
        T = read_pose_txt_4x4(pose)
        T[:3, :3] = _project_SO3(T[:3, :3])
        items.append((seq, pose.name, img, T))
    if not items:
        raise FileNotFoundError(f"no *.pose.txt under {root} for split={split}")
    # 按 (序列, 帧号) 排序 -> 同一序列内轨迹连续；序列之间是同世界系下的真实跳转
    items.sort(key=lambda x: (x[0], x[1]))
    if stride is None:                       # 自适应：每场景 ~max_frames 帧（协议 stride: null）
        stride = max(1, round(len(items) / max_frames))
    frames = [(img, T) for _, _, img, T in items[::stride]]
    seqs = sorted({s for s, _, _, _ in items})
    return write_scene(out, frames, dataset="7scenes", scene=scene, stride=stride, align="se3",
                       intrinsics=INTRINSICS["7scenes"], copy_mode=copy_mode, dry_run=dry_run,
                       extra={"raw_root": str(root), "split": split, "sequences": seqs,
                              "n_frames_total": len(items)})


# --------------------------------------------------------------------------- TUM-RGBD
def associate(first: list[list[str]], second: list[list[str]], max_diff: float = 0.02):
    """TUM 官方 associate.py 的等价实现：按时间戳贪心最近邻配对。"""
    snd = sorted((float(r[0]), r) for r in second)
    ts = np.asarray([t for t, _ in snd], dtype=np.float64)
    out = []
    for r in first:
        t = float(r[0])
        if ts.size == 0:
            break
        i = int(np.searchsorted(ts, t))
        best = None
        for j in (i - 1, i, i + 1):
            if 0 <= j < len(ts):
                d = abs(ts[j] - t)
                if d <= max_diff and (best is None or d < best[0]):
                    best = (d, snd[j][1])
        if best is not None:
            out.append((r, best[1]))
    return out


def prepare_tum(raw: Path, scene: str, out: Path, stride: int, *, dry_run=False,
                copy_mode="hardlink") -> dict:
    root = raw / scene
    if not root.is_dir():
        cands = [p for p in raw.rglob(scene) if p.is_dir()]
        if not cands:
            raise FileNotFoundError(f"{scene} not found under {raw}")
        root = cands[0]
    rgb = read_tum_txt(root / "rgb.txt")
    gt = read_tum_txt(root / "groundtruth.txt")
    assoc = associate(rgb, gt, max_diff=0.02)
    if not assoc:
        raise RuntimeError(f"{scene}: rgb/groundtruth association produced 0 pairs")
    frames = []
    for r_rgb, r_gt in assoc:
        img = root / r_rgb[1]
        if not img.exists():
            continue
        ts, tx, ty, tz, qx, qy, qz, qw = (float(v) for v in r_gt[:8])
        frames.append((img, rt_to_T(quat_to_R(qx, qy, qz, qw), [tx, ty, tz])))
    frames = frames[::stride]
    intr = INTRINSICS.get(scene, dict(fx=525.0, fy=525.0, cx=319.5, cy=239.5, w=640, h=480))
    return write_scene(out, frames, dataset="tum_rgbd", scene=scene, stride=stride, align="se3",
                       intrinsics=intr, copy_mode=copy_mode, dry_run=dry_run,
                       extra={"raw_root": str(root), "assoc_max_diff_s": 0.02,
                              "n_assoc_total": len(assoc)})


# --------------------------------------------------------------------------- KITTI odom
def prepare_kitti(raw: Path, seq: str, out: Path, stride: int, *, dry_run=False,
                  copy_mode="hardlink") -> dict:
    root = raw / seq
    if not root.is_dir():
        cands = [p for p in raw.rglob(seq) if p.is_dir() and (p / "image_0").is_dir()]
        if not cands:
            raise FileNotFoundError(f"sequence {seq} with image_0/ not found under {raw}")
        root = cands[0]
    pose_file = None
    for cand in (raw / "poses" / f"{seq}.txt", root.parent.parent / "poses" / f"{seq}.txt",
                 root / f"{seq}.txt"):
        if cand.exists():
            pose_file = cand
            break
    if pose_file is None:
        hits = list(raw.rglob(f"{seq}.txt"))
        if not hits:
            raise FileNotFoundError(f"poses/{seq}.txt not found")
        pose_file = hits[0]
    poses = read_kitti_pose_txt(pose_file)
    imgs = list_images(root / "image_0")
    n = min(len(imgs), len(poses))
    if n < 3:
        raise ValueError(f"{seq}: {len(imgs)} images vs {len(poses)} poses")
    frames = [(imgs[i], poses[i]) for i in range(0, n, stride)]
    return write_scene(out, frames, dataset="kitti_odom", scene=seq, stride=stride, align="sim3",
                       intrinsics=INTRINSICS["kitti_odom"], copy_mode=copy_mode, dry_run=dry_run,
                       extra={"raw_root": str(root), "pose_file": str(pose_file)})


# --------------------------------------------------------------------------- DTU
def _dtu_cam_to_T(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """DTU `cams/*_cam.txt`: 3x4 extrinsic (world->cam) on lines 1-3, 3x3 K on lines 4-6."""
    vals = np.asarray(path.read_text().split(), dtype=np.float64)
    if vals.size < 21:
        raise ValueError(f"{path}: expected >=21 values, got {vals.size}")
    ext = vals[:12].reshape(3, 4)
    K = vals[12:21].reshape(3, 3)
    T_w2c = np.eye(4, dtype=np.float64)
    T_w2c[:3, :4] = ext
    return invert(T_w2c), K


def prepare_dtu(raw: Path, scene: str, out: Path, stride: int, *, dry_run=False,
                copy_mode="hardlink") -> dict:
    root = raw / scene
    if not root.is_dir():
        cands = [p for p in raw.rglob(scene) if p.is_dir()]
        if not cands:
            raise FileNotFoundError(f"{scene} not found under {raw}")
        root = cands[0]
    cam_dir = next((d for d in (root / "cams", root / "cal18") if d.is_dir()), None)
    img_dir = next((d for d in (root / "images", root / ("rect_" + scene)) if d.is_dir()), None)
    if cam_dir is None or img_dir is None:
        raise FileNotFoundError(f"{root}: expected cams/ and images/ (got {list(root.iterdir())[:5]})")
    cams = sorted(cam_dir.glob("*.txt"))
    imgs = list_images(img_dir)
    n = min(len(cams), len(imgs))
    frames, K0 = [], None
    for i in range(0, n, stride):
        T_c2w, K = _dtu_cam_to_T(cams[i])
        K0 = K if K0 is None else K0
        frames.append((imgs[i], T_c2w))
    intr = dict(fx=float(K0[0, 0]), fy=float(K0[1, 1]), cx=float(K0[0, 2]), cy=float(K0[1, 2]))
    meta = write_scene(out, frames, dataset="dtu", scene=scene, stride=stride, align="se3",
                       intrinsics=intr, copy_mode=copy_mode, dry_run=dry_run,
                       extra={"raw_root": str(root), "note": "位姿仅作 sanity，DTU 主指标是几何"})

    # GT 点云（几何指标用）
    gt_pts = None
    for pat in ("Points/stl/*.stl", "Points/*.ply", "points/*.ply", "stl/*.stl"):
        hits = sorted(raw.rglob(pat))
        if hits:
            gt_pts = hits[0]
            break
    if gt_pts is not None and not dry_run:
        try:
            from track2.eval_geo import load_points
            pts = load_points(gt_pts, voxel=0.002)
            np.save(out / "gt_points.npy", pts)
            log(f"  gt_points.npy <- {gt_pts.name} ({len(pts)} pts)")
        except Exception as exc:  # open3d 缺失 / stl 采样失败都不该阻塞位姿流程
            log(f"  [warn] gt points skipped: {type(exc).__name__}: {exc}")
    return meta


# --------------------------------------------------------------------------- cli
CONVERTERS = {
    "7scenes": prepare_7scenes,
    "tum_rgbd": prepare_tum,
    "kitti_odom": prepare_kitti,
    "dtu": prepare_dtu,
}


def discover(raw: Path, dataset: str) -> list[str]:
    if dataset == "7scenes":
        # pose 位于 <raw>/<scene>/<seq-xx>/frame-*.pose.txt，场景名是 seq 的父目录
        return sorted({p.parent.parent.name for p in raw.rglob("*.pose.txt")})
    if dataset == "tum_rgbd":
        return sorted({p.parent.name for p in raw.rglob("groundtruth.txt")})
    if dataset == "kitti_odom":
        return sorted({p.parent.name for p in raw.rglob("poses") if p.is_dir()})
    if dataset == "dtu":
        return sorted({p.parent.name for p in raw.rglob("cams") if p.is_dir()})
    return []


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", required=True, choices=sorted(CONVERTERS) + ["all"])
    ap.add_argument("--scene", default=None, help="单场景；省略则处理 discover() 找到的全部")
    ap.add_argument("--raw", required=True, type=Path)
    ap.add_argument("--stride", type=int, default=None, help="默认读协议 docs/eval_protocol.yaml")
    ap.add_argument("--out-root", type=Path, default=Path("data"))
    ap.add_argument("--copy-mode", default="hardlink", choices=["hardlink", "symlink", "copy"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--protocol", type=Path, default=Path("docs/eval_protocol.yaml"))
    args = ap.parse_args(argv)

    protocol = {}
    if args.protocol.exists():
        try:
            import yaml
            protocol = yaml.safe_load(args.protocol.read_text(encoding="utf-8")) or {}
        except ImportError:
            log("[warn] PyYAML missing -> stride must be given explicitly")

    datasets = sorted(CONVERTERS) if args.dataset == "all" else [args.dataset]
    for ds in datasets:
        scenes = [args.scene] if args.scene else discover(args.raw, ds)
        if args.list:
            log(f"{ds}: {scenes}")
            continue
        if not scenes:
            log(f"[warn] {ds}: no scene detected under {args.raw}")
            continue
        ds_cfg = protocol.get("datasets", {}).get(ds, {}) or {}
        stride = args.stride
        if stride is None:
            # 协议 stride 可能为 null（自适应，如 7scenes）；None 交由转换器内部解析
            proto_stride = ds_cfg.get("stride")
            stride = int(proto_stride) if proto_stride is not None else None
        extra_kw = {"split": ds_cfg.get("split", "test")} if ds == "7scenes" else {}
        for sc in scenes:
            out = args.out_root / ds / sc
            if out.exists() and not args.force and not args.dry_run:
                log(f"[skip] {out} exists (use --force)")
                continue
            try:
                CONVERTERS[ds](args.raw, sc, out, stride,
                               dry_run=args.dry_run, copy_mode=args.copy_mode, **extra_kw)
            except Exception as exc:
                log(f"[error] {ds}/{sc}: {type(exc).__name__}: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
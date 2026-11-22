#!/usr/bin/env python3
"""Validate the L0 data layout before any experiment runs.

Checks, per `data/<dataset>/<scene>/`:
  * images/ count == gt_poses.npy count
  * poses are (N,4,4), finite, det(R) ~ +1 (i.e. a real rotation, not a transposed/reflected matrix)
  * trajectory is not degenerate (median consecutive baseline > 0)
  * meta.json exists with n_frames / stride / align, and stride matches docs/eval_protocol.yaml

    python -m track2.check_data --root data
    python -m track2.check_data --root data --protocol docs/eval_protocol.yaml --strict
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

IMG_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff"}



def _find_scenes(root):
    """返回所有含 gt_poses.npy 的目录。

    必须用 os.walk(followlinks=True)：pathlib 的 rglob 不会跟进符号链接目录，
    而迁移后 data/_raw 与 data/<dataset> 都是 symlink，rglob 会扫不到任何场景。
    """
    out = set()
    for dirpath, _dirnames, filenames in os.walk(root, followlinks=True):
        if "gt_poses.npy" in filenames:
            out.add(Path(dirpath))
    return out


def check_scene(scene_dir: Path, protocol: dict | None) -> tuple[list[str], dict]:
    errs, info = [], {"scene": str(scene_dir)}
    poses_path = scene_dir / "gt_poses.npy"
    if not poses_path.exists():
        return [f"{scene_dir}: missing gt_poses.npy"], info
    poses = np.load(poses_path)
    info["poses_shape"] = list(poses.shape)
    if poses.ndim != 3 or poses.shape[1:] != (4, 4):
        return [f"{scene_dir}: gt_poses shape {poses.shape} != (N,4,4)"], info
    n = len(poses)
    info["n_frames"] = n
    if n < 3:
        errs.append(f"{scene_dir}: only {n} frames, <3 cannot be evaluated")
    if not np.isfinite(poses).all():
        errs.append(f"{scene_dir}: non-finite values in gt_poses")

    R = poses[:, :3, :3]
    dets = np.linalg.det(R)
    info["det_range"] = [float(dets.min()), float(dets.max())]
    if not np.allclose(dets, 1.0, atol=1e-4):
        errs.append(f"{scene_dir}: det(R) deviates from 1 ({dets.min():.4f}..{dets.max():.4f}) "
                    "-> transposed/invalid rotation")
    ortho = np.einsum("nij,nkj->nik", R, R) - np.eye(3)
    info["ortho_max_err"] = float(np.abs(ortho).max())
    if info["ortho_max_err"] > 1e-4:
        errs.append(f"{scene_dir}: R is not orthonormal (max err {info['ortho_max_err']:.2e})")

    if n >= 2:
        base = np.linalg.norm(np.diff(poses[:, :3, 3], axis=0), axis=1)
        info["baseline_median"] = float(np.median(base))
        if info["baseline_median"] <= 1e-9:
            errs.append(f"{scene_dir}: degenerate trajectory (median baseline ~0) -> pure rotation or duplicated frames")

    img_dir = scene_dir / "images"
    if img_dir.exists():
        imgs = sorted(p for p in img_dir.iterdir() if p.suffix.lower() in IMG_EXT)
        info["n_images"] = len(imgs)
        if len(imgs) != n:
            errs.append(f"{scene_dir}: {len(imgs)} images vs {n} poses -> frame/pose mismatch")
    else:
        errs.append(f"{scene_dir}: missing images/")

    meta_path = scene_dir / "meta.json"
    if not meta_path.exists():
        errs.append(f"{scene_dir}: missing meta.json")
    else:
        meta = json.loads(meta_path.read_text())
        info["meta"] = meta
        for key in ("n_frames", "stride", "align"):
            if key not in meta:
                errs.append(f"{scene_dir}: meta.json missing '{key}'")
        if meta.get("n_frames") not in (None, n):
            errs.append(f"{scene_dir}: meta.n_frames={meta.get('n_frames')} != {n}")
        ds = scene_dir.parent.name
        want = (protocol or {}).get("datasets", {}).get(ds, {})
        if want and meta.get("align") and want.get("align") and meta["align"] != want["align"]:
            errs.append(f"{scene_dir}: align={meta['align']} but protocol says {want['align']} "
                        "-> every number from this scene would be invalid")
        if want.get("stride") and meta.get("stride") and int(meta["stride"]) != int(want["stride"]):
            errs.append(f"{scene_dir}: stride={meta['stride']} but protocol says {want['stride']}")
    return errs, info


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path("data"))
    ap.add_argument("--protocol", type=Path, default=Path("docs/eval_protocol.yaml"))
    ap.add_argument("--strict", action="store_true", help="exit 1 on any problem")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    protocol = None
    if args.protocol.exists():
        try:
            import yaml
            protocol = yaml.safe_load(args.protocol.read_text(encoding="utf-8"))
        except ImportError:
            print("[warn] PyYAML missing -> protocol cross-check skipped")

    scenes = sorted(_find_scenes(args.root))
    if not scenes:
        print(f"[warn] no gt_poses.npy under {args.root} — data stage not started yet")
        return 0 if not args.strict else 1

    all_errs, infos = [], []
    for sd in scenes:
        errs, info = check_scene(sd, protocol)
        all_errs += errs
        infos.append(info)
    if args.json:
        print(json.dumps({"scenes": infos, "errors": all_errs}, ensure_ascii=False, indent=2))
    else:
        for info in infos:
            print(f"[ok] {info['scene']}: n={info.get('n_frames')} "
                  f"baseline_median={info.get('baseline_median', float('nan')):.4f}")
        if all_errs:
            print("\nproblems:")
            for e in all_errs:
                print("  -", e)
        print(f"\n{len(scenes)} scenes, {len(all_errs)} problems")
    return 1 if (all_errs and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
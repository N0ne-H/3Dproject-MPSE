#!/usr/bin/env python3
"""L2 diagnostics: view count / frame order / uncertainty calibration.

这三个实验回答三个不同的问题，产物都是 results/*.jsonl + 一张图，**不是**主表：

  viewcount  n 帧时精度/时间/显存怎么变、从哪里开始崩（找拐点与崩溃点）
  frameorder 打乱帧序会不会改结论（方法对输入顺序的敏感性 = 分块/流式的依据）
  calibration 原生 confidence 能不能解释失败（GeoCond 结论的本地复核）+ 门控权重

实现要点
--------
* 所有子实验都通过**建视图**完成：`views/<tag>/` 里放符号链接 + meta.json，
  顺序即 predictions 的帧序。这样 L1 的 runner 一个都不用改，坐标约定也不会走形。
* 打乱帧序后必须**映射回原帧 id** 再评测（configs/l2_frameorder.yaml 的要求），
  否则 ATE 比较的是不同帧集合。
* 门控权重只能来自 dev 场景（configs/l2_calibration.yaml 的 data.dev），
  report 场景只出现在报告里。这条在 docs/eval_protocol.yaml 的 leakage_rule 里写死了。

    python -m track2.run_l2 --exp viewcount --config configs/l2_viewcount.yaml
    python -m track2.run_l2 --exp frameorder --config configs/l2_frameorder.yaml
    python -m track2.run_l2 --exp calibration --config configs/l2_calibration.yaml
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import sys
import time
from pathlib import Path

import numpy as np

_trapz = getattr(np, "trapezoid", None) or np.trapz  # numpy 2.x 改名

from track2 import eval_pose
from track2.run_l1 import REGISTRY, load_config, scene_frames

# --------------------------------------------------------------------------- views
def build_view(scene_dir: Path, ids: list[int], out_dir: Path, tag: str) -> Path:
    """把 scene_dir/images 按 ids 顺序符号链接到 out_dir/images，并写 meta.json。"""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "images").mkdir(parents=True)
    frames = scene_frames(scene_dir)
    for k, i in enumerate(ids):
        src = frames[i].resolve()
        os.symlink(src, out_dir / "images" / f"{k:06d}{src.suffix.lower()}")
    meta = json.loads((scene_dir / "meta.json").read_text(encoding="utf-8"))
    meta.update({"view_tag": tag, "n_frames": len(ids), "view_ids": [int(i) for i in ids],
                 "parent_scene": scene_dir.name})
    (out_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_dir


def run_view(method: str, view_dir: Path, cfg: dict):
    runner = REGISTRY[method]
    poses, info = runner.run(view_dir, cfg)
    return np.asarray(poses, dtype=np.float64), info


def record(rows: Path, **kw) -> None:
    base = {"method": None, "dataset": None, "scene": None, "n_frames": None, "seed": 0,
            "align": "sim3", "ate": None, "rpe_t": None, "rpe_r": None,
            "auc5": None, "auc15": None, "auc30": None,
            "cd_acc": None, "cd_comp": None, "cd_overall": None,
            "runtime_s": None, "peak_vram_gb": None}
    base.update(kw)
    rows.parent.mkdir(parents=True, exist_ok=True)
    with rows.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(base, ensure_ascii=False) + "\n")


# --------------------------------------------------------------------------- L2#1
def exp_viewcount(cfg: dict, l2: dict, data_root: Path, root: Path) -> int:
    rows = root / "results" / "l2_viewcount.jsonl"
    align = (cfg.get("scale_policy") or {}).get("primary", "sim3")
    for item in l2["scene_pool"]:
        ds, sc = item["dataset"], item["scene"]
        scene_dir = data_root / ds / sc
        if not (scene_dir / "gt_poses.npy").exists():
            print(f"[skip] {ds}/{sc}: no data")
            continue
        gt = np.load(scene_dir / "gt_poses.npy")
        n_total = len(gt)
        for n in l2["frame_counts"]:
            if n > n_total:
                print(f"[skip] {ds}/{sc} n={n}: only {n_total} frames")
                continue
            # 采样方式决定曲线形状，必须显式记录：
            #   contiguous_prefix 前 n 帧连拍（有重叠，COLMAP/VGGT 都能跑，经典精度-n 曲线）
            #   uniform_stride    整条序列等间隔（长序列会直接无重叠 -> 全方法崩，只看崩溃点）
            sampling = l2.get("sampling", "contiguous_prefix")
            if sampling == "uniform_stride":
                ids = sorted(set(np.linspace(0, n_total - 1, n).round().astype(int).tolist()))
            else:
                ids = list(range(min(n, n_total)))
            if len(ids) < n:
                print(f"[warn] {ds}/{sc} n={n}: reduced to {len(ids)} unique frames")
            view = build_view(scene_dir, ids, root / "views" / f"vc_{ds}_{sc}_n{n}", f"vc_n{n}")
            for m in l2["methods"]:
                try:
                    poses, info = run_view(m, view, cfg)
                except NotImplementedError as exc:
                    print(f"[pending] {exc}")
                    continue
                except Exception as exc:
                    print(f"[fail] {m} {ds}/{sc} n={n}: {type(exc).__name__}: {exc}")
                    record(rows, method=m, dataset=ds, scene=sc, n_frames=int(n),
                           align=align, extra={"status": "fail", "error": repr(exc),
                                               "sampling": sampling})
                    continue
                sub = np.asarray(info.get("frame_ids", range(len(poses))))
                # runner 可能丢帧（COLMAP），要再映射一次
                gt_sub = gt[np.asarray(ids)[sub]]
                mtr = eval_pose.evaluate(poses, gt_sub, align=align, seed=cfg.get("seed", 0))
                n_pairs = mtr["n_pairs"]
                record(rows, method=m, dataset=ds, scene=sc, n_frames=int(n),
                       align=align, ate=mtr["ate"], rpe_t=mtr["rpe_t"], rpe_r=mtr["rpe_r"],
                       auc5=mtr["auc5"], auc15=mtr["auc15"], auc30=mtr["auc30"],
                       runtime_s=info.get("runtime_s"), peak_vram_gb=info.get("peak_vram_gb"),
                       extra={"n_pairs": n_pairs, "n_requested": n, "n_registered": int(len(poses)),
                              "sampling": sampling,
                              "registration_rate": info.get("registration_rate"),
                              "pair_note": "n<10 时 AUC 只由极少数 pair 决定，曲线须标注 pair 数"})
                print(f"[ok] {m} {ds}/{sc} n={len(poses)} ate={mtr['ate']:.4f} "
                      f"t={info.get('runtime_s', 0):.1f}s pairs={n_pairs}")
    return 0


# --------------------------------------------------------------------------- L2#2
def exp_frameorder(cfg: dict, l2: dict, data_root: Path, root: Path) -> int:
    rows = root / "results" / "l2_frameorder.jsonl"
    align = (cfg.get("scale_policy") or {}).get("primary", "sim3")
    spec = l2["scene"]
    ds, sc = spec["dataset"], spec["scene"]
    scene_dir = data_root / ds / sc
    gt = np.load(scene_dir / "gt_poses.npy")
    n = int(spec.get("n_frames") or len(gt))
    base_ids = sorted(np.linspace(0, len(gt) - 1, n).round().astype(int).tolist())

    summary = {}
    trials = [(None, base_ids)] + [
        (s, np.random.default_rng(s).permutation(base_ids).tolist())
        for s in l2["permutations"]["seeds"]]
    for seed, ids in trials:
        tag = "identity" if seed is None else f"perm{seed}"
        view = build_view(scene_dir, ids, root / "views" / f"fo_{ds}_{sc}_{tag}", tag)
        for m in l2["methods"]:
            try:
                poses, info = run_view(m, view, cfg)
            except NotImplementedError as exc:
                print(f"[pending] {exc}")
                break
            except Exception as exc:
                print(f"[fail] {m} {tag}: {type(exc).__name__}: {exc}")
                continue
            # 映射回原帧 id：pred 的第 k 行属于原帧 ids[k]
            sub = np.asarray(info.get("frame_ids", range(len(poses))), dtype=int)
            orig = np.asarray(ids, dtype=int)[sub]
            order = np.argsort(orig)
            poses = poses[order]
            orig = orig[order]
            mtr = eval_pose.evaluate(poses, gt[orig], align=align, seed=cfg.get("seed", 0))
            label = m if seed is None else f"{m}_perm{seed}"
            record(rows, method=label, dataset=ds, scene=sc, n_frames=int(len(poses)),
                   align=align, ate=mtr["ate"], rpe_t=mtr["rpe_t"], rpe_r=mtr["rpe_r"],
                   auc5=mtr["auc5"], auc15=mtr["auc15"], auc30=mtr["auc30"],
                   runtime_s=info.get("runtime_s"), peak_vram_gb=info.get("peak_vram_gb"),
                   extra={"perm_seed": seed, "kind": "identity" if seed is None else "random",
                          "mapped_back": True, "n_pairs": mtr["n_pairs"]})
            summary.setdefault(m, []).append((seed, mtr))
            print(f"[ok] {m} {tag} ate={mtr['ate']:.4f} rpe_r={mtr['rpe_r']:.3f}")

    for m, vals in summary.items():
        perm = [v for s, v in vals if s is not None]
        if not perm:
            continue
        ates = np.array([v["ate"] for v in perm], dtype=float)
        rpes = np.array([v["rpe_r"] for v in perm], dtype=float)
        ident = next((v for s, v in vals if s is None), None)
        record(rows, method=f"{m}_perm_agg", dataset=ds, scene=sc,
               n_frames=int(len(base_ids)),
               align=align, ate=float(ates.mean()), rpe_t=float(np.mean([v["rpe_t"] for v in perm])),
               rpe_r=float(rpes.mean()),
               auc5=float(np.mean([v["auc5"] for v in perm])),
               auc15=float(np.mean([v["auc15"] for v in perm])),
               auc30=float(np.mean([v["auc30"] for v in perm])),
               extra={"ate_std": float(ates.std(ddof=1)) if len(ates) > 1 else 0.0,
                      "rpe_r_std": float(rpes.std(ddof=1)) if len(rpes) > 1 else 0.0,
                      "n_perm": len(perm),
                      "ate_identity": ident["ate"] if ident else None,
                      "kind": "aggregate(mean±std)"})
        print(f"[agg] {m}: ATE {ates.mean():.4f} ± {ates.std(ddof=1) if len(ates)>1 else 0:.4f}")
    return 0


# --------------------------------------------------------------------------- L2#4
def _angle_deg(R: np.ndarray) -> float:
    c = (np.trace(R) - 1.0) / 2.0
    return float(np.degrees(np.arccos(np.clip(c, -1.0, 1.0))))


def _bilinear(img: np.ndarray, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    h, w = img.shape
    u = np.clip(u, 0, w - 1.001)
    v = np.clip(v, 0, h - 1.001)
    u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int)
    du, dv = u - u0, v - v0
    return (img[v0, u0] * (1 - du) * (1 - dv) + img[v0, u0 + 1] * du * (1 - dv)
            + img[v0 + 1, u0] * (1 - du) * dv + img[v0 + 1, u0 + 1] * du * dv)


def pair_geometry(i: int, j: int, poses: np.ndarray, K: np.ndarray,
                  pts: np.ndarray, depth: np.ndarray, stride: int = 8) -> dict:
    """点图投影 + 深度一致性 -> overlap / parallax；相对旋转角度直接由位姿给。"""
    T_i, T_j, K_i, K_j = poses[i], poses[j], K[i], K[j]
    P = pts[i][::stride, ::stride].reshape(-1, 3)              # (S,3) 世界坐标（预测的）
    D_i = depth[i][::stride, ::stride].reshape(-1)
    ok = np.isfinite(P).all(axis=1) & np.isfinite(D_i) & (D_i > 1e-6)
    if ok.sum() < 50:
        return {"overlap": float("nan"), "parallax": float("nan"),
                "rel_rot_deg": _angle_deg(T_i[:3, :3].T @ T_j[:3, :3])}
    P = P[ok]
    Pj = (P - T_j[:3, 3]) @ T_j[:3, :3]                        # 世界 -> j 的相机系
    z = Pj[:, 2]
    front = z > 1e-6
    uv = (K_j @ Pj.T).T
    uv = uv[:, :2] / np.maximum(uv[:, 2:3], 1e-9)
    H, W = depth[j].shape
    inb = front & (uv[:, 0] >= 0) & (uv[:, 0] < W - 1) & (uv[:, 1] >= 0) & (uv[:, 1] < H - 1)
    overlap = 0.0
    if inb.sum() > 0:
        d_j = _bilinear(depth[j], uv[inb, 0], uv[inb, 1])
        rel = np.abs(z[inb] - d_j) / np.maximum(np.abs(d_j), 1e-6)
        overlap = float((rel < 0.05).mean())
        overlap *= float(inb.mean())                           # 视野外也算不重叠
    med_depth = float(np.median(D_i[ok]))
    baseline = float(np.linalg.norm(T_j[:3, 3] - T_i[:3, 3]))
    return {"overlap": overlap, "parallax": baseline / max(med_depth, 1e-6),
            "rel_rot_deg": _angle_deg(T_i[:3, :3].T @ T_j[:3, :3])}


def _align_to_gt(poses: np.ndarray, gt: np.ndarray, mode: str):
    R, t, s = eval_pose.umeyama(poses[:, :3, 3], gt[:, :3, 3],
                              with_scale=(mode == "sim3"))
    return eval_pose.transform_poses(poses, R, t, s)


def pair_errors_aligned(pred_a: np.ndarray, gt: np.ndarray, i: int, j: int) -> dict:
    """相对位姿误差：旋转角（度）+ 平移方向角（度）+ 平移模长差（米）。"""
    Tpi, Tpj = pred_a[i], pred_a[j]
    Tgi, Tgj = gt[i], gt[j]
    rel_p = np.linalg.inv(Tpi) @ Tpj
    rel_g = np.linalg.inv(Tgi) @ Tgj
    rot = _angle_deg(rel_p[:3, :3].T @ rel_g[:3, :3])
    tp, tg = rel_p[:3, 3], rel_g[:3, 3]
    np_, ng_ = np.linalg.norm(tp), np.linalg.norm(tg)
    if np_ < 1e-9 or ng_ < 1e-9:
        dir_err = float("nan")
    else:
        dir_err = float(np.degrees(np.arccos(np.clip(tp @ tg / (np_ * ng_), -1.0, 1.0))))
    return {"rot_deg": rot, "trans_dir_deg": dir_err, "trans_mag_m": abs(np_ - ng_)}


def ause(conf: np.ndarray, err: np.ndarray, steps: int = 50) -> float:
    """Poggi 式 sparsification 的 AUSE：按 confidence **降序**逐步剔除（最可信的先去掉）。

    好的置信度 => 剔掉可信的之后剩余误差上升快 => 曲线贴近 oracle（按真实误差剔除）。
    AUSE = 曲线间面积 / oracle 面积，越小越好；返回 nan 表示样本不足。
    """
    n = len(err)
    if n < 10:
        return float("nan")
    order_model = np.argsort(-conf)          # 去掉最可信的开始
    order_oracle = np.argsort(err)           # 去掉最准的开始
    fr = np.linspace(0, 0.9, steps)
    em, eo = [], []
    for f in fr:
        k = int(round(f * n))
        em.append(err[order_model[k:]].mean())
        eo.append(err[order_oracle[k:]].mean())
    em, eo = np.asarray(em), np.asarray(eo)
    denom = _trapz(eo, fr)
    if denom <= 1e-12:
        return float("nan")
    return float(_trapz(np.abs(em - eo), fr) / denom)


def fit_gate(feats: np.ndarray, labels: np.ndarray, names: list[str]) -> dict:
    """逻辑回归（IRLS），标准化后返回权重。不引入 sklearn，保持依赖干净。"""
    mu = feats.mean(0)
    sd = feats.std(0) + 1e-9
    X = np.hstack([(feats - mu) / sd, np.ones((len(feats), 1))])
    w = np.zeros(X.shape[1])
    for _ in range(100):
        p = 1.0 / (1.0 + np.exp(-X @ w))
        W = np.maximum(p * (1 - p), 1e-6)
        H = X.T @ (X * W[:, None]) + 1e-6 * np.eye(X.shape[1])
        g = X.T @ (p - labels)
        step = np.linalg.solve(H, g)
        w -= step
        if np.linalg.norm(step) < 1e-8:
            break
    out = {f"w_{nm}": float(w[k]) for k, nm in enumerate(names)}
    out.update({f"mu_{nm}": float(mu[k]) for k, nm in enumerate(names)})
    out.update({f"sd_{nm}": float(sd[k]) for k, nm in enumerate(names)})
    out["bias"] = float(w[-1])
    return out


def fit_geometric_gate(feats: np.ndarray, target_admit_rate: float = 0.50,
                       dev_scenes: list[str] | None = None) -> dict:
    """在 dev 特征上按分位数二分搜索三条件联合门控阈值，使准入率贴近 target_admit_rate。"""
    feats = np.asarray(feats, dtype=np.float64)
    lo, hi = 0.0, 0.5
    best = None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        mo = float(np.quantile(feats[:, 0], mid))
        mp = float(np.quantile(feats[:, 1], mid))
        mr = float(np.quantile(feats[:, 2], 1.0 - mid))
        admit = (feats[:, 0] >= mo) & (feats[:, 1] >= mp) & (feats[:, 2] <= mr)
        rate = float(admit.mean())
        diff = abs(rate - target_admit_rate)
        if best is None or diff < best[0]:
            best = (diff, mo, mp, mr, rate)
        if rate > target_admit_rate:
            lo = mid
        else:
            hi = mid
    _, mo, mp, mr, rate = best
    return {
        "type": "geometric_rules",
        "min_overlap": mo,
        "min_parallax": mp,
        "max_rotation_deg": mr,
        "target_admit_rate": float(target_admit_rate),
        "dev_admit_rate": rate,
        "calibration_split": "dev_only",
        "dev_scenes": dev_scenes or [],
        "formula": "(overlap >= min_overlap) & (parallax >= min_parallax) & (rel_rot_deg <= max_rotation_deg)",
    }


def exp_calibration(cfg: dict, l2: dict, data_root: Path, root: Path) -> int:
    rows = root / "results" / "l2_calibration.jsonl"
    align = (cfg.get("scale_policy") or {}).get("primary", "sim3")
    base = l2.get("base_method") or "vggt"
    if base not in REGISTRY:
        base = "vggt"
    dev_feats, dev_labels, dev_scene_names = [], [], []
    for split in ("dev", "report"):
        for item in l2["data"][split]:
            ds, sc = item["dataset"], item["scene"]
            scene_dir = data_root / ds / sc
            raw_path = root / "predictions" / base / ds / f"{sc}.raw.npz"
            pred_path = root / "predictions" / base / ds / f"{sc}.npy"
            if not raw_path.exists() or not pred_path.exists():
                print(f"[skip] {ds}/{sc}: need {pred_path.name} + .raw.npz "
                      f"(run run_l1 --method {base} --save-raw)")
                continue
            raw = np.load(raw_path)
            pred = np.load(pred_path)
            gt_full = np.load(scene_dir / "gt_poses.npy")
            ids_path = pred_path.with_suffix(".ids.npy")
            ids = np.load(ids_path).astype(int) if ids_path.exists() else np.arange(len(pred))
            gt = gt_full[ids]
            pred_a = _align_to_gt(pred, gt, align)

            K = np.asarray(cfg.get("_intrinsics"), dtype=float) if cfg.get("_intrinsics") else None
            meta_path = pred_path.with_suffix(".meta.json")
            meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
            if "intrinsics" in meta:
                K = np.asarray(meta["intrinsics"], dtype=np.float64)
            if K is None:
                print(f"[skip] {ds}/{sc}: no intrinsics in meta")
                continue
            pts = raw["world_points"].astype(np.float32)
            depth = raw["depth"][..., 0].astype(np.float32) if raw["depth"].ndim == 4 else raw["depth"]
            conf_map = raw["world_points_conf"].astype(np.float32)
            n = min(len(pred), len(pts))

            pairs = [(i, i + 1) for i in range(n - 1)]
            for k in (2, 5, 10):
                pairs += [(i, i + k) for i in range(0, n - k, max(1, k))]
            pairs = sorted(set(pairs))[:400]
            feats, confs, errs_rot, errs_dir = [], [], [], []
            for i, j in pairs:
                g = pair_geometry(i, j, pred, K, pts, depth,
                                  stride=max(1, int(round(math.sqrt(pts.shape[1] * pts.shape[2] / 2000)))))
                e = pair_errors_aligned(pred_a, gt, i, j)
                if not np.isfinite([g["overlap"], g["parallax"], e["rot_deg"]]).all():
                    continue
                feats.append([g["overlap"], g["parallax"], g["rel_rot_deg"]])
                confs.append(float(np.mean(conf_map[i][::8, ::8])))
                errs_rot.append(e["rot_deg"])
                errs_dir.append(e["trans_dir_deg"] if np.isfinite(e["trans_dir_deg"]) else 180.0)
            if len(feats) < 10:
                print(f"[skip] {ds}/{sc}: only {len(feats)} usable pairs")
                continue
            F = np.asarray(feats, dtype=float)
            conf = np.asarray(confs)
            err_rot = np.asarray(errs_rot)
            err_dir = np.asarray(errs_dir)
            err_mix = 0.5 * err_rot + 0.5 * err_dir       # 单一标量误差，量纲统一到"度"

            # 条件量 vs 误差的相关性（Spearman，样本内）
            def spearman(a, b):
                ra = np.argsort(np.argsort(a)).astype(float)
                rb = np.argsort(np.argsort(b)).astype(float)
                return float(np.corrcoef(ra, rb)[0, 1])

            rec = {
                "overlap_spearman": spearman(F[:, 0], err_mix),
                "parallax_spearman": spearman(F[:, 1], err_mix),
                "relrot_spearman": spearman(F[:, 2], err_mix),
                "conf_spearman": spearman(conf, err_mix),
                "ause_conf": ause(conf, err_mix),
                "ause_overlap": ause(F[:, 0], err_mix),
                "ause_neg_parallax": ause(-F[:, 1], err_mix),
                "err_mix_mean_deg": float(err_mix.mean()),
            }
            tau = float(np.quantile(err_mix, 0.8))       # 定义"坏 pair"：误差最高的 20%
            # label 取"好 pair"=1（误差 <= 80 分位）。门控输出必须正比于"可信"，
            # 才能直接当 L3 里残差的权重；若取"坏 pair"=1，gate 方向会反，
            # 且 bias 为负导致 (sigmoid>=0.5) 恒 False、全部 pair 被拒 -> gated 退化为基线。
            labels = (err_mix <= tau).astype(float)
            if split == "dev":
                dev_feats.append(F)
                dev_labels.append(labels)
                dev_scene_names.append(f"{ds}/{sc}")
            record(rows, method=f"{base}_calib", dataset=ds, scene=sc, n_frames=int(len(pred)),
                   align=align, ate=float(np.median(err_mix)), extra=rec | {
                       "split": split, "n_pairs": len(F), "tau_deg": tau,
                       "note": "ate 字段此处存 median 混合误差，非轨迹 ATE；见 extra"})
            print(f"[calib] {ds}/{sc} ({split}) pairs={len(F)} "
                  f"ause_conf={rec['ause_conf']:.3f} conf_rho={rec['conf_spearman']:+.3f} "
                  f"overlap_rho={rec['overlap_spearman']:+.3f}")

    if dev_feats:
        F = np.vstack(dev_feats)
        gate = fit_geometric_gate(F, target_admit_rate=0.50, dev_scenes=dev_scene_names)
        out = root / "configs" / "gate_thresholds.yaml"
        try:
            import yaml
            out.write_text(yaml.safe_dump(gate, sort_keys=False, allow_unicode=True),
                           encoding="utf-8")
        except ImportError:
            out.write_text(json.dumps(gate, indent=2), encoding="utf-8")
        print(f"[gate] wrote {out} (dev_admit_rate={gate['dev_admit_rate']:.3f})")
        record(rows, method=f"{base}_gate", dataset="-", scene="-", extra=gate)
    else:
        print("[gate] no dev pairs -> configs/gate_thresholds.yaml not written")
    return 0


# --------------------------------------------------------------------------- cli
EXPS = {"viewcount": exp_viewcount, "frameorder": exp_frameorder, "calibration": exp_calibration}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--exp", required=True, choices=sorted(EXPS))
    ap.add_argument("--config", type=Path, default=None)
    ap.add_argument("--l1-config", type=Path, default=Path("configs/l1_main.yaml"))
    ap.add_argument("--data-root", type=Path, default=Path("data"))
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--device", default=None)
    ap.add_argument("--dtype", default=None)
    ap.add_argument("--max-frames", type=int, default=None)
    ap.add_argument("--methods", nargs="*", default=None, help="覆盖 config 里的 methods（先只跑已有实现的方法）")
    args = ap.parse_args(argv)

    import yaml
    cfg = load_config(args.l1_config)
    if Path("docs/eval_protocol.yaml").exists():
        cfg["scale_policy"] = (yaml.safe_load(
            Path("docs/eval_protocol.yaml").read_text(encoding="utf-8")) or {}).get("scale_policy")
    for k in ("device", "dtype"):
        if getattr(args, k):
            cfg[k] = getattr(args, k)
    if args.max_frames is not None:
        cfg["max_frames"] = args.max_frames
    if not args.config or not args.config.exists():
        raise SystemExit(f"missing --config for exp {args.exp}")
    l2 = yaml.safe_load(args.config.read_text(encoding="utf-8")) or {}
    if args.methods:
        if "methods" in l2:
            l2["methods"] = args.methods
        if "scene" in l2 and isinstance(l2["scene"], dict) and "methods" in l2:
            l2["scene"]["methods"] = args.methods
    return EXPS[args.exp](cfg, l2, args.data_root, args.root)


if __name__ == "__main__":
    sys.exit(main())
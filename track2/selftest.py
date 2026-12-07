#!/usr/bin/env python3
"""Self-test for track2.eval_pose / track2.eval_geo.

Run before trusting any number:  python -m track2.selftest
Exit code 0 == the metric code behaves as the protocol claims.
"""
from __future__ import annotations

import sys

import numpy as np

from track2 import eval_geo, eval_pose, make_tables, run_l3


def rot(axis, deg):
    a = np.deg2rad(deg)
    c, s = np.cos(a), np.sin(a)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def make_traj(n=40, radius=1.0, seed=0):
    """A forward-moving, gently turning trajectory: c2w poses."""
    rng = np.random.default_rng(seed)
    poses = []
    for i in range(n):
        theta = 0.35 * i / n * np.pi
        R = rot("y", np.rad2deg(theta)) @ rot("x", 5.0)
        t = np.array([radius * np.sin(theta), 0.02 * i, radius * (1 - np.cos(theta))])
        T = np.eye(4)
        T[:3, :3] = R
        T[:3, 3] = t + 0.001 * rng.standard_normal(3)
        poses.append(T)
    return np.stack(poses)


def similarity(poses, s, R, t):
    out = poses.copy()
    out[:, :3, :3] = R @ poses[:, :3, :3]
    out[:, :3, 3] = s * (poses[:, :3, 3] @ R.T) + t
    return out


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}{(' -- ' + detail) if detail else ''}")
    return ok


def main() -> int:
    ok = True
    gt = make_traj()

    # 1) identical trajectories -> zero error, AUC == 1
    m = eval_pose.evaluate(gt, gt, align="se3")
    ok &= check("identical/se3 ATE==0", m["ate"] < 1e-9, f"ate={m['ate']:.3e}")
    ok &= check("identical/se3 AUC30==1", abs(m["auc30"] - 1.0) < 1e-6, f"auc30={m['auc30']:.6f}")
    ok &= check("identical RPE==0", m["rpe_t"] < 1e-9 and m["rpe_r"] < 1e-6)

    # 2) sim3: a scaled + rotated + shifted copy must be recovered exactly
    s_true, R_true, t_true = 2.5, rot("z", 37.0), np.array([3.0, -2.0, 5.0])
    pred = similarity(gt, s_true, R_true, t_true)
    m = eval_pose.evaluate(pred, gt, align="sim3")
    # 注意：对齐是把 *pred* 映射回 gt 的尺度，所以估计到的 s 应为 1/s_true
    ok &= check("sim3 recovers scale", abs(m["extra"]["align_scale"] - 1.0 / s_true) < 1e-6,
                f"s={m['extra']['align_scale']:.6f} expected={1.0 / s_true:.6f}")
    ok &= check("sim3 ATE==0", m["ate"] < 1e-8, f"ate={m['ate']:.3e}")
    # ... and se3 on the same pair must fail loudly (scale mismatch, not silently "fine")
    m_se3 = eval_pose.evaluate(pred, gt, align="se3")
    ok &= check("se3 on monocular pair shows scale error", m_se3["ate"] > 0.1,
                f"ate_se3={m_se3['ate']:.3f} vs ate_sim3={m['ate']:.2e}")

    # 3) noise level is reproduced: N(0, 0.01) on centres -> ATE ~ 0.01*sqrt(3)
    rng = np.random.default_rng(7)
    noisy = gt.copy()
    noisy[:, :3, 3] += 0.01 * rng.standard_normal((len(gt), 3))
    m = eval_pose.evaluate(noisy, gt, align="none")
    expected = 0.01 * np.sqrt(3)
    ok &= check("noise -> ATE matches expectation", 0.5 * expected < m["ate"] < 1.6 * expected,
                f"ate={m['ate']:.4f} expected~{expected:.4f}")

    # 4) relative-pose error grows monotonically with perturbation
    prev = -1.0
    mono = True
    for deg in (0.1, 1.0, 5.0, 15.0):
        pert = gt.copy()
        pert[:, :3, :3] = rot("x", deg) @ gt[:, :3, :3]
        e = eval_pose.pair_errors(pert, gt)
        mono &= e.mean() > prev
        prev = e.mean()
    ok &= check("pair error monotone in rotation noise", bool(mono), f"last mean={prev:.2f} deg")

    # 4b) --pred-ids 子集：注册帧少于 GT 帧时（COLMAP 会丢帧）必须只比对应帧
    ids = np.arange(5, 35, 3)
    m_sub = eval_pose.evaluate(gt[ids], gt[ids], align="se3")
    ok &= check("pred-ids subset evaluates to 0", m_sub["ate"] < 1e-12, f"ate={m_sub['ate']:.2e}")
    # 反例：ids 错位一位必须被看出来（否则"丢帧后仍对齐"是假象）
    m_off = eval_pose.evaluate(gt[ids + 1], gt[ids], align="se3")
    ok &= check("off-by-one ids are detected", m_off["ate"] > 1e-3, f"ate={m_off['ate']:.4f}")

    # 5) evo cross-check when available (optional)
    try:
        from evo.core import metrics as evo_metrics
        from evo.core.trajectory import PosePath3D

        gt_path = PosePath3D(poses_se3=[p for p in gt])
        pr_path = PosePath3D(poses_se3=[p for p in pred])
        ped = PosePath3D(poses_se3=[p for p in pred])
        ped.align(gt_path, correct_scale=True, correct_only_scale=False)
        ate_evo = evo_metrics.APE(evo_metrics.PoseRelation.translation_part)
        ate_evo.process_data((gt_path, ped))
        ours = eval_pose.evaluate(pred, gt, align="sim3")["ate"]
        ok &= check("evo ATE agrees with ours", abs(ate_evo.get_statistic(evo_metrics.StatisticsType.rmse) - ours) < 1e-6,
                    f"evo={ate_evo.get_statistic(evo_metrics.StatisticsType.rmse):.6f} ours={ours:.6f}")
    except ImportError:
        print("[SKIP] evo cross-check (evo not installed)")

    # 6) geometry metrics on a synthetic shell: pred is gt shifted by 5 mm
    rng = np.random.default_rng(3)
    gt_pts = rng.uniform(-1, 1, (60000, 3))
    pred_pts = gt_pts + np.array([0.005, 0.0, 0.0])
    g = eval_geo.geometry_metrics(pred_pts, gt_pts, taus=(0.02, 0.002))
    ok &= check("shifted cloud accuracy ~5mm", abs(g["cd_acc"] - 0.005) < 1e-3,
                f"acc={g['cd_acc']:.5f}")
    ok &= check("fscore@2cm == 1.0", abs(g["fscore@0.02"] - 1.0) < 1e-9, f"{g['fscore@0.02']:.6f}")
    # 均匀点云里偶发近邻 (<2mm) 会带来千分级的假阳性，所以只要求接近 0
    ok &= check("fscore@2mm ~= 0", g["fscore@0.002"] < 1e-2, f"fscore={g['fscore@0.002']:.6f}")

    # 7) L3 aggregation must isolate backbones and derive collapse from each baseline.
    l3_fixture = [
        {"method": "vggt_ba_none", "dataset": "toy", "scene": "same",
         "n_frames": 10, "align": "sim3", "ate": 0.1, "runtime_s": 0.0,
         "extra": {"base_method": "vggt", "variant": "none"}},
        {"method": "vggt_ba_none", "dataset": "toy", "scene": "same",
         "n_frames": 10, "align": "sim3", "ate": 0.2, "runtime_s": 0.0,
         "extra": {"base_method": "vggt_omega", "variant": "none"}},
        {"method": "vggt_ba_uncond", "dataset": "toy", "scene": "same",
         "n_frames": 10, "align": "sim3", "ate": 0.7, "runtime_s": 1.0,
         "extra": {"base_method": "vggt", "variant": "uncond",
                   "base_ate": None, "collapse": False}},
        {"method": "vggt_ba_uncond", "dataset": "toy", "scene": "same",
         "n_frames": 10, "align": "sim3", "ate": 0.8, "runtime_s": 2.0,
         "extra": {"base_method": "vggt", "variant": "uncond",
                   "base_ate": None, "collapse": False}},
        {"method": "vggt_ba_uncond", "dataset": "toy", "scene": "same",
         "n_frames": 10, "align": "sim3", "ate": 1.2, "runtime_s": 1.0,
         "extra": {"base_method": "vggt_omega", "variant": "uncond",
                   "base_ate": None, "collapse": False}},
    ]
    l3_unique = make_tables.dedupe(l3_fixture, "l3")
    l3_summary = make_tables.summarize_l3(l3_unique)
    l3_summary_by_base = {
        (r["extra"]["base_method"], r["extra"]["variant"]): r for r in l3_summary
    }
    ok &= check("L3 dedupe isolates backbones and picks latest timed row",
                len(l3_unique) == 4
                and l3_summary_by_base[("vggt", "uncond")]["ate"] == 0.8)
    ok &= check("L3 collapse uses matching backbone baseline",
                abs(l3_summary_by_base[("vggt", "uncond")]["ratio_base"] - 8.0) < 1e-12
                and abs(l3_summary_by_base[("vggt_omega", "uncond")]["ratio_base"] - 6.0) < 1e-12
                and l3_summary_by_base[("vggt", "uncond")]["collapse"] == "**COLLAPSE**"
                and l3_summary_by_base[("vggt_omega", "uncond")]["collapse"] == "**COLLAPSE**")
    proto_fixture = l3_fixture + [
        {"method": "vggt_ba_gated_p3d", "dataset": "toy", "scene": "same",
         "n_frames": 10, "align": "sim3", "ate": 0.05, "runtime_s": 1.0,
         "extra": {"base_method": "vggt", "variant": "gated_p3d"}},
        {"method": "vggt_ba_gated_lm", "dataset": "toy", "scene": "same",
         "n_frames": 10, "align": "sim3", "ate": 0.05, "runtime_s": 2.0,
         "extra": {"base_method": "vggt", "variant": "gated_lm"}},
    ]
    kept, n_proto = make_tables.drop_prototypes(proto_fixture)
    ok &= check("make_tables excludes dev-only prototype variants",
                n_proto == 2 and all(
                    r["extra"].get("variant") not in make_tables.PROTOTYPE_VARIANTS
                    for r in kept),
                f"kept={len(kept)} dropped={n_proto}")

    # ---- 原型变体 gated_p3d：3D 点图重投影残差的方向性验证
    def _pose(R, t):
        T = np.eye(4)
        T[:3, :3] = R
        T[:3, 3] = t
        return T

    def _plane_frame(P, K, h, w, plane_z=2.0):
        """解析渲染：平面 z=plane_z 在相机 P 下的 depth + 世界点图。"""
        vs, us = np.meshgrid(np.arange(h), np.arange(w), indexing="ij")
        uv = np.stack([us.ravel(), vs.ravel()], 1).astype(np.float64)
        rays = np.stack([(uv[:, 0] - K[0, 2]) / K[0, 0],
                         (uv[:, 1] - K[1, 2]) / K[1, 1],
                         np.ones(len(uv))], 1)
        dw = rays @ P[:3, :3].T
        O = P[:3, 3]
        tau = (plane_z - O[2]) / dw[:, 2]
        X = O[None, :] + tau[:, None] * dw
        return tau.reshape(h, w).astype(np.float64), X.reshape(h, w, 3).astype(np.float64)

    hh = ww = 48
    K = np.array([[60.0, 0, (ww - 1) / 2], [0, 60.0, (hh - 1) / 2], [0, 0, 1.0]])
    P_gt = np.stack([_pose(np.eye(3), np.zeros(3)),
                     _pose(rot("y", 6.0), np.array([0.25, 0.03, 0.0])),
                     _pose(rot("y", 12.0), np.array([0.50, -0.02, 0.05]))])
    depth_gt, pts_gt = [], []
    for P in P_gt:
        d, p = _plane_frame(P, K, hh, ww)
        depth_gt.append(d)
        pts_gt.append(p)
    depth_gt = np.stack(depth_gt)
    pts_gt = np.stack(pts_gt)
    conf = np.ones_like(depth_gt)
    Kf = np.stack([K, K, K])          # refine_p3d 按帧取 K：(N,3,3)

    P_init = P_gt.copy()
    rng2 = np.random.default_rng(11)
    for f in (1, 2):
        dpert = np.concatenate([0.04 * rng2.standard_normal(3), 0.03 * rng2.standard_normal(3)])
        P_init[f] = run_l3.exp_se3(dpert[:3], dpert[3:]) @ P_gt[f]
    cfg_p3d = {"stride_cap": 10, "max_pairs": 120, "pixels_per_pair": 400,
               "feature_stride": 8, "prior_weight": 0.0, "max_nfev": 80,
               "align": "se3", "seed": 0}
    e_before = eval_pose.evaluate(P_init, P_gt, align="se3")["ate"]
    P_out, _ = run_l3.refine_p3d(P_init, Kf, pts_gt, depth_gt, conf,
                                 {"enabled": False}, cfg_p3d, seed=0)
    e_after = eval_pose.evaluate(P_out, P_gt, align="se3")["ate"]
    ok &= check("gated_p3d recovers perturbed pose on consistent 3D pointmaps",
                e_after < 0.5 * e_before,
                f"ate_sim3 {e_before:.4f} -> {e_after:.4f}")

    P_bad, _ = run_l3.refine_p3d(P_init, Kf, np.zeros_like(pts_gt), depth_gt, conf,
                                 {"enabled": False}, cfg_p3d, seed=0)
    e_bad = eval_pose.evaluate(P_bad, P_gt, align="se3")["ate"]
    ok &= check("gated_p3d does not 'improve' garbage pointmaps (negative)",
                e_bad >= e_after,
                f"good {e_after:.4f} vs garbage {e_bad:.4f}")

    # ---- 原型变体 gated_lm：共享 landmark BA 的方向性验证
    cfg_lm = dict(cfg_p3d)
    # feature_stride 必须够小，48×48 合成图才能在邻域帧产出跨帧观测（否则 pair_features 返回 None）
    cfg_lm.update({"lm_per_frame": 30, "lm_window": 2, "lm_prior": 0.05, "feature_stride": 4})
    P_lm, info_lm = run_l3.refine_lm(P_init, Kf, pts_gt, depth_gt, conf,
                                     {"enabled": False}, cfg_lm, seed=0)
    e_lm = eval_pose.evaluate(P_lm, P_gt, align="se3")["ate"]
    ok &= check("gated_lm recovers perturbed pose on consistent 3D pointmaps",
                e_lm < 0.5 * e_before and info_lm["n_observations"] >= info_lm["n_landmarks"],
                f"ate {e_before:.4f} -> {e_lm:.4f} (lm={info_lm['n_landmarks']}"
                f" obs={info_lm['n_observations']})")
    P_lm_bad, _ = run_l3.refine_lm(P_init, Kf, np.zeros_like(pts_gt), depth_gt, conf,
                                   {"enabled": False}, cfg_lm, seed=0)
    e_lm_bad = eval_pose.evaluate(P_lm_bad, P_gt, align="se3")["ate"]
    ok &= check("gated_lm does not 'improve' garbage pointmaps (negative)",
                e_lm_bad >= e_lm,
                f"good {e_lm:.4f} vs garbage {e_lm_bad:.4f}")

    print("\nSELFTEST", "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

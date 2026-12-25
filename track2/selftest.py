#!/usr/bin/env python3
"""Self-test for track2.eval_pose / track2.eval_geo.

Run before trusting any number:  python -m track2.selftest
Exit code 0 == the metric code behaves as the protocol claims.
"""
from __future__ import annotations

import sys

import numpy as np

from track2 import eval_depth, eval_geo, eval_pose, make_tables, run_l3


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

    proto_fixture = [
        {"method": "vggt_ba_gated_p3d", "dataset": "toy", "scene": "same",
         "n_frames": 10, "align": "sim3", "ate": 0.05, "runtime_s": 1.0,
         "extra": {"base_method": "vggt", "variant": "gated_p3d"}},
        {"method": "vggt_ba_gated_lm", "dataset": "toy", "scene": "same",
         "n_frames": 10, "align": "sim3", "ate": 0.05, "runtime_s": 2.0,
         "extra": {"base_method": "vggt", "variant": "gated_lm"}},
    ]
    kept, n_proto = make_tables.drop_prototypes(proto_fixture)
    ok &= check("make_tables excludes gated_lm prototype while keeping gated_p3d",
                n_proto == 1 and len(kept) == 1
                and kept[0]["extra"].get("variant") == "gated_p3d",
                f"n_proto={n_proto} kept={[r.get('method') for r in kept]}")

    # 8) R2 dev_scenes isolation
    devs = make_tables.load_dev_scenes()
    ok &= check("dev_scenes isolates chess & fr2_desk",
                ("7scenes", "chess") in devs
                and ("tum_rgbd", "rgbd_dataset_freiburg2_desk") in devs
                and ("7scenes", "fire") not in devs
                and ("tum_rgbd", "rgbd_dataset_freiburg1_xyz") not in devs)

    # 9) geometric_rules gate admits valid pairs and rejects low-overlap/low-parallax/high-rot
    gr = {"enabled": True, "type": "geometric_rules",
          "min_overlap": 0.4, "min_parallax": 0.05, "max_rotation_deg": 20.0}
    feats_t = np.array([
        [0.6, 0.10, 10.0],   # valid
        [0.2, 0.10, 10.0],   # low overlap
        [0.6, 0.01, 10.0],   # low parallax
        [0.6, 0.10, 30.0],   # high rotation
    ])
    gv = run_l3.gate_values(gr, feats_t)
    ok &= check("geometric_rules gate filters all 3 conditions",
                np.allclose(gv, [1.0, 0.0, 0.0, 0.0]), f"gv={gv.tolist()}")

    # 10) L3 init_from_pairs exact recovery + gated_scale Jacobian gradient propagation
    W_s, H_s, N_s = 120, 90, 5
    K_s = np.array([[100.0, 0.0, W_s / 2], [0.0, 100.0, H_s / 2], [0.0, 0.0, 1.0]])
    Ks_s = np.tile(K_s, (N_s, 1, 1))
    vs_s, us_s = np.meshgrid(np.arange(H_s), np.arange(W_s), indexing="ij")
    rays_s = np.stack([(us_s - K_s[0, 2]) / K_s[0, 0],
                       (vs_s - K_s[1, 2]) / K_s[1, 1], np.ones_like(us_s, dtype=float)], -1)
    rays_s /= np.linalg.norm(rays_s, axis=-1, keepdims=True)
    lo_s, hi_s = np.array([-3.0, -2.0, -3.0]), np.array([3.0, 2.0, 3.0])
    poses_s, depth_s, pts_s = [], [], []
    for ii in range(N_s):
        th = 0.25 * ii
        c = np.array([0.8 * np.cos(th), 0.1 * ii, 0.8 * np.sin(th)])
        z_ax = np.array([2.0, 0.0, 2.0]) - c
        z_ax /= np.linalg.norm(z_ax)
        x_ax = np.cross(np.array([0.0, 1.0, 0.0]), z_ax)
        x_ax /= np.linalg.norm(x_ax)
        y_ax = np.cross(z_ax, x_ax)
        T_s = np.eye(4)
        T_s[:3, :3] = np.stack([x_ax, y_ax, z_ax], 1)
        T_s[:3, 3] = c
        poses_s.append(T_s)
        rd = rays_s @ T_s[:3, :3].T
        lam = np.full(rd.shape[:2], np.inf)
        with np.errstate(divide="ignore", invalid="ignore"):
            for ax_i in range(3):
                for bnd in (lo_s[ax_i], hi_s[ax_i]):
                    ss = np.where(np.abs(rd[..., ax_i]) < 1e-12, np.inf,
                                  (bnd - T_s[ax_i, 3]) / rd[..., ax_i])
                    lam = np.where((ss > 1e-6) & (ss < lam), ss, lam)
        Pw_s = T_s[:3, 3] + lam[..., None] * rd
        Pc_s = (Pw_s - T_s[:3, 3]) @ T_s[:3, :3]
        depth_s.append(Pc_s[..., 2].astype(np.float32))
        pts_s.append(Pw_s.astype(np.float32))
    poses_s = np.stack(poses_s)
    depth_s = np.stack(depth_s)
    pts_s = np.stack(pts_s)
    pairs_s = [(i, i + 1) for i in range(N_s - 1)]
    init_b = run_l3.init_from_pairs(N_s, pairs_s, poses_s, Ks_s, pts_s, depth_s,
                                    np.ones(len(pairs_s)), stride=2)
    init_err = float(np.abs(init_b - poses_s).max())
    # 图像空间双线性插值斜墙上的透视 3D 点会有 ~7e-5 量级插值误差，远小于旧 bug 的 >0.2 m 崩塌
    ok &= check("L3 init_from_pairs exact on consistent scene",
                init_err < 1e-3, f"max_err={init_err:.3e}")

    depth_scaled = depth_s.copy()
    depth_scaled[2] *= 1.2
    cfg_s = {"pixels_per_pair": 150, "feature_stride": 2, "stride_cap": 2,
             "max_pairs": 10, "prior_weight": 0.1, "max_nfev": 30, "seed": 0}
    _, info_sc = run_l3.refine(poses_s, Ks_s, pts_s, depth_scaled,
                               np.ones_like(depth_s), {"enabled": False}, "gated_scale", cfg_s)
    sr = info_sc.get("scale_range")
    ok &= check("L3 gated_scale optimizes per-frame scale",
                sr is not None and (sr[1] / max(sr[0], 1e-9)) > 1.05, f"scale_range={sr}")

    # 10b) L3 refine_p3d NaN-safety + noise reduction
    rng_p = np.random.default_rng(11)
    pred_p = poses_s.copy()
    for ii in range(1, N_s):
        w_p = np.radians(1.5) * rng_p.standard_normal(3) / np.sqrt(3)
        pred_p[ii] = run_l3.exp_se3(w_p, 0.03 * rng_p.standard_normal(3)) @ poses_s[ii]
    pts_nan = pts_s.copy()
    pts_nan[1, :15, :15] = np.nan
    cfg_p = {"pixels_per_pair": 150, "feature_stride": 2, "stride_cap": 2,
             "max_pairs": 10, "prior_weight": 0.1, "max_nfev": 40, "seed": 0}
    before_p = eval_pose.evaluate(pred_p, poses_s, align="se3")["ate"]
    after_p, info_p = run_l3.refine_p3d(pred_p, Ks_s, pts_nan, depth_s,
                                        np.ones_like(depth_s), {"enabled": False},
                                        "gated_p3d", cfg_p)
    got_p = eval_pose.evaluate(after_p, poses_s, align="se3")["ate"]
    ok &= check("L3 refine_p3d handles NaNs and reduces ATE",
                bool(np.isfinite(after_p).all())
                and info_p["cost"] < 0.5 * info_p["cost0"]
                and got_p < before_p,
                f"ate {before_p:.4f}->{got_p:.4f} cost {info_p['cost0']:.2f}->{info_p['cost']:.2f}")

    # 10c) make_tables.dedupe(..., "l2_calib") keeps latest *_gate row
    cal_fix = [
        {"method": "vggt_gate", "dataset": "-", "scene": "-", "n_frames": None,
         "align": "sim3", "ate": None, "extra": {"type": "legacy_logistic", "tau_g": 0.99}},
        {"method": "vggt_gate", "dataset": "-", "scene": "-", "n_frames": None,
         "align": "sim3", "ate": None, "extra": {"type": "geometric_rules", "min_overlap": 0.48}},
    ]
    cal_unique = make_tables.dedupe(cal_fix, "l2_calib")
    ok &= check("l2_calib dedupe keeps latest *_gate row",
                len(cal_unique) == 1 and cal_unique[0]["extra"].get("type") == "geometric_rules",
                f"got={cal_unique}")

    # 11) eval_depth positive/negative tests + make_tables isolation
    gt_d = np.linspace(1.0, 4.0, 48 * 64, dtype=np.float64).reshape(48, 64)
    mask_d = np.ones_like(gt_d, dtype=bool)
    mask_d[:8, :] = False  # masked invalid band
    pred_d_pos = gt_d / 2.5
    pred_d_pos[:8, :] = np.nan  # ignored outside mask
    dm_pos = eval_depth.depth_metrics([pred_d_pos], [gt_d], [mask_d])
    ok &= check("depth_metrics recovers exact scale on valid pixels",
                abs(dm_pos["scale_global"] - 2.5) < 1e-6
                and dm_pos["abs_rel"] < 1e-6
                and abs(dm_pos["delta_125"] - 1.0) < 1e-12,
                f"scale={dm_pos['scale_global']:.6f} abs_rel={dm_pos['abs_rel']:.2e}")

    pred_d_neg = gt_d.copy()
    pred_d_neg[24:, :] *= 1.6  # corrupt half the valid depth pixels
    dm_neg = eval_depth.depth_metrics([pred_d_neg], [gt_d], [mask_d])
    ok &= check("depth_metrics detects corrupted depth",
                dm_neg["abs_rel"] > 0.1 and dm_neg["delta_125"] < 0.7,
                f"abs_rel={dm_neg['abs_rel']:.4f} d1.25={dm_neg['delta_125']:.4f}")

    ok &= check("depth record isolated from L1/L3 classify",
                make_tables.classify({"method": "vggt", "extra": {"metric_type": "depth"}}) == "depth")

    from scipy.optimize import least_squares
    from track2.run_l1 import pose_only_cloud
    for loss in ("linear", "cauchy"):
        fixed = least_squares(lambda x: np.array([1.0, -2.0]), [0.0], loss=loss, f_scale=.1)
        initial = run_l3.objective(fixed.fun, loss)
        ok &= check("constant residual has no fake drop " + loss,
                    abs(fixed.cost-initial) < 1e-12 and initial != 5.0)
    mp = run_l3.select_pairs(100,10,120,True)
    ok &= check("120 unique multi edges", len(set(mp))==120 and
                {j-i for i,j in mp}=={1,2,4,8,10} and
                run_l3.graph_stats(100,mp)["components"]==1)
    ok &= check("legacy capacity terminates", len(run_l3.select_pairs(5,2,120))==6)
    ok &= check("disconnected graph", run_l3.graph_stats(4,[(0,1)])["isolated"]==2)
    broad = np.array([[x,y] for y in range(5,100,20) for x in range(5,100,20)])
    ok &= check("two sided support", run_l3.coverage_weight((broad,broad),(100,100))==1.
                and run_l3.coverage_weight((broad,broad[:2]),(100,100))==.1)
    thresholds = dict(min_overlap=.5, min_parallax=.04, max_rotation_deg=20.)
    ok &= check("weak pairs positive, unsupported pairs zero",
                run_l3.soft_weight([.01,.03,5],1.,thresholds)==.1 and
                run_l3.soft_weight([0.,.03,5],1.,thresholds)==0.)
    dep = np.ones((2,8,8))
    ks = np.tile(np.eye(3),(2,1,1))
    ps = np.tile(np.eye(4),(2,1,1))
    before = pose_only_cloud(dep,ks,ps)
    ps[1,0,3] = 2
    after = pose_only_cloud(dep,ks,ps)
    ok &= check("identical depth lift, known pose delta",
                np.allclose(after[0],before[0]) and np.allclose(after[1]-before[1],[2,0,0]))
    try:
        pose_only_cloud(dep,ks,ps[:1])
    except ValueError:
        ok &= check("reject partial B/C views",True)
    else:
        ok &= check("reject partial B/C views",False)

    from collections import Counter
    leg_gaps = Counter(j - i for i, j in run_l3.select_pairs(100, 10, 120))
    mul_gaps = Counter(j - i for i, j in run_l3.select_pairs(100, 10, 120, True))
    ok &= check("legacy 100-view gap counts", dict(leg_gaps) == {1: 99, 2: 21})
    ok &= check("multi 100-view gap counts", dict(mul_gaps) == {1: 99, 2: 6, 4: 5, 8: 5, 10: 5})
    try:
        run_l3.select_pairs(100, 10, 50, True)
    except ValueError:
        ok &= check("multi rejects max_pairs < n-1", True)
    else:
        ok &= check("multi rejects max_pairs < n-1", False)

    print("\nSELFTEST", "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

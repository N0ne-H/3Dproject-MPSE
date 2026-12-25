#!/usr/bin/env python3
"""L3: 门控 BA（gated bundle adjustment）与 6 行消融。

实验结构（configs/l3_ablation.yaml）：

  variant 0  vggt_ba_none        直接用网络位姿（基线）
  variant 1  vggt_ba_uncond      无条件 BA —— 复现 GeoCond 的 collapse，**必做负结果**
  variant 2  vggt_ba_gated       + 门控（只在几何条件通过的对上加约束）
  variant 3  vggt_ba_gated_conf  + confidence 加权
  variant 4  vggt_ba_gated_cauchy+ 鲁棒核
  variant 5  vggt_ba_gated_scale + 每帧尺度 s_i
  variant 6  vggt_ba_gated_init_b  初值 B（成对 Umeyama 沿生成树串联）

三条不能破的规矩
----------------
1. **优化器看不到 GT。** 残差只用预测的点图/深度/位姿 + 门控权重；GT 只在最后的
   `eval_pose.evaluate` 里出现。任何"用 GT 初始化"的写法都会让消融失去意义。
2. **门控权重来自 configs/gate_thresholds.yaml**，那份文件只能由 L2#4 在 dev 场景上产出
   （见 track2/run_l2.py 的 fit_gate）。不要在代码里塞手调常数。
3. **变体 1 必须如实报。** 若 ATE(test) > 5x ATE(variant 0)，判定 collapse，写进 results。

    python -m track2.run_l3 --base vggt --dataset tum_rgbd --scene rgbd_dataset_freiburg1_xyz
    python -m track2.run_l3 --base vggt --variant all --all-scenes
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

from track2 import eval_pose

# --------------------------------------------------------------------------- helpers
def _skew(w: np.ndarray) -> np.ndarray:
    return np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]], dtype=np.float64)


def exp_se3(w: np.ndarray, t: np.ndarray) -> np.ndarray:
    """指数映射（Rodrigues），w 为旋转向量。"""
    th = float(np.linalg.norm(w))
    if th < 1e-12:
        R = np.eye(3) + _skew(w)
    else:
        K = _skew(w / th)
        R = np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * (K @ K)
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t
    return T


def _bilinear(img: np.ndarray, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    h, w = img.shape
    u = np.clip(u, 0, w - 1.001)
    v = np.clip(v, 0, h - 1.001)
    u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int)
    du, dv = u - u0, v - v0
    return (img[v0, u0] * (1 - du) * (1 - dv) + img[v0, u0 + 1] * du * (1 - dv)
            + img[v0 + 1, u0] * (1 - du) * dv + img[v0 + 1, u0 + 1] * du * dv)


def pixel_grid(H: int, W: int, k: int, rng: np.random.Generator) -> np.ndarray:
    """随机取 k 个像素坐标（带抖动，避免落在网格上导致插值退化）。"""
    if k >= H * W:
        vs, us = np.meshgrid(np.arange(H), np.arange(W), indexing="ij")
        uv = np.stack([us.ravel(), vs.ravel()], 1).astype(np.float64)
    else:
        uv = np.stack([rng.uniform(0, W - 1, k), rng.uniform(0, H - 1, k)], 1)
    return uv


def objective(r, loss, scale=0.1):
    """Match scipy least_squares.cost, including the 1/2 and f_scale."""
    squared = np.square(np.asarray(r, dtype=np.float64))
    if loss == "linear":
        return float(0.5 * squared.sum())
    if loss == "cauchy":
        return float(0.5 * scale**2 * np.log1p(squared / scale**2).sum())
    raise ValueError(loss)


def select_pairs(n, stride_cap=10, max_pairs=120, multi=False):
    if n < 2 or stride_cap < 1 or max_pairs < 1:
        return []
    cap = min(n - 1, stride_cap)
    gaps = [1]
    while gaps[-1] < cap:
        gaps.append(min(cap, gaps[-1] * 2))
    if not multi:
        # Legacy order, without repeating the last stride on small inputs.
        return [(i, i + k) for k in gaps for i in range(0, n-k, k)][:max_pairs]
    if max_pairs < n-1:
        raise ValueError("multi needs at least n-1 pairs for a temporal chain")
    counts = {k: 0 for k in gaps[1:]}
    left = max_pairs - (n-1)
    while left and any(counts[k] < n-k for k in counts):
        for k in counts:
            if left and counts[k] < n-k:
                counts[k] += 1
                left -= 1
    pairs = [(i, i+1) for i in range(n-1)]
    for k, count in counts.items():
        for t in range(count):
            i = int((t+0.5)*(n-k)/count)
            pairs.append((i, i+k))
    return pairs


def coverage_weight(sides, shape):
    """Two-view 8x6 support and normalized convex hull, fourth power floor."""
    from scipy.spatial import ConvexHull, QhullError
    q = 1.0
    for xy in sides:
        uv = np.asarray(xy, dtype=float) / np.array(shape[::-1])
        cells = np.unique(np.floor(uv * [8, 6]), axis=0)
        try:
            area = ConvexHull(uv).volume if len(uv) >= 3 else 0.0
        except QhullError:
            area = 0.0
        q = min(q, len(cells)/8, area/0.05)
    return max(0.1, q**4)


def soft_weight(features, coverage, gate):
    # Continuous relaxation of the frozen geometric thresholds. Unsupported
    # pairs have no observations and cannot act as graph bridges.
    overlap, parallax, rotation = features
    if overlap <= 0 or not np.isfinite(features).all():
        return 0.0
    margin = min(1.0, overlap/max(gate["min_overlap"], 1e-9),
                 parallax/max(gate["min_parallax"], 1e-9),
                 gate["max_rotation_deg"]/max(rotation, 1e-9))
    return max(0.1, coverage * margin**2)


def graph_stats(n, edges):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    u, v = zip(*edges) if edges else ([], [])
    adj = coo_matrix((np.ones(len(edges)), (u, v)), shape=(n,n))
    return {"components": int(connected_components(adj, directed=False)[0]),
            "isolated": n-len(set(u) | set(v)), "edges": len(edges)}


# --------------------------------------------------------------------------- gate
def load_gate(path: Path) -> dict:
    if not path.exists():
        return {"enabled": False}
    try:
        import yaml
        g = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        g = json.loads(path.read_text(encoding="utf-8"))
    if g.get("type") == "geometric_rules":
        g["enabled"] = all(k in g for k in ("min_overlap", "min_parallax", "max_rotation_deg"))
    else:
        g["enabled"] = all(f"w_{k}" in g for k in ("overlap", "parallax", "rotation"))
    return g


def gate_values(g: dict, feats: np.ndarray) -> np.ndarray:
    """feats = [overlap, parallax, rel_rot_deg] -> g in [0,1]"""
    if not g.get("enabled"):
        return np.ones(len(feats))
    if g.get("type") == "geometric_rules":
        ok = ((feats[:, 0] >= float(g["min_overlap"]))
              & (feats[:, 1] >= float(g["min_parallax"]))
              & (feats[:, 2] <= float(g["max_rotation_deg"])))
        return ok.astype(np.float64)
    z = (feats - np.array([g["mu_overlap"], g["mu_parallax"], g["mu_rotation"]])) / \
        np.array([g["sd_overlap"], g["sd_parallax"], g["sd_rotation"]])
    # 门控想要"重叠高 / 视差够 / 旋转小"。parallax 与 rotation 在拟合里方向已由数据定，
    # 这里直接用学到的系数，不再手工改符号（否则等于手调）。
    lin = (g["w_overlap"] * z[:, 0] + g["w_parallax"] * z[:, 1]
           + g["w_rotation"] * z[:, 2] + g.get("bias", 0.0))
    out = 1.0 / (1.0 + np.exp(-lin))
    tau = float(g.get("tau_g", 0.5))
    return (out >= tau).astype(np.float64) * out


# --------------------------------------------------------------------------- geometry
def pair_features(i, j, poses, K, pts, depth, conf, stride=8, with_coverage=False):
    T_i, T_j = poses[i], poses[j]
    P = pts[i][::stride, ::stride].reshape(-1, 3)
    D_i = depth[i][::stride, ::stride].reshape(-1)
    C_i = conf[i][::stride, ::stride].reshape(-1)
    ok = np.isfinite(P).all(1) & np.isfinite(D_i) & (D_i > 1e-6)
    if ok.sum() < 50:
        return None
    P, D_i, C_i = P[ok], D_i[ok], C_i[ok]
    Pj = (P - T_j[:3, 3]) @ T_j[:3, :3]
    z = Pj[:, 2]
    uv = (K[j] @ Pj.T).T
    uv = uv[:, :2] / np.maximum(uv[:, 2:3], 1e-9)
    H, W = depth[j].shape
    inb = (z > 1e-6) & (uv[:, 0] >= 0) & (uv[:, 0] < W - 1) & (uv[:, 1] >= 0) & (uv[:, 1] < H - 1)
    if inb.sum() < 50:
        return None
    d_j = _bilinear(depth[j], uv[inb, 0], uv[inb, 1])
    rel = np.abs(z[inb] - d_j) / np.maximum(np.abs(d_j), 1e-6)
    overlap = float((rel < 0.05).mean()) * float(inb.mean())
    parallax = float(np.linalg.norm(T_j[:3, 3] - T_i[:3, 3]) / max(np.median(D_i), 1e-6))
    rot = float(np.degrees(np.arccos(np.clip(
        (np.trace(T_i[:3, :3].T @ T_j[:3, :3]) - 1) / 2, -1, 1))))
    result = np.array([overlap, parallax, rot]), float(np.mean(C_i))
    if with_coverage:
        good = np.isfinite(rel) & (rel < 0.05) & (d_j > 1e-6)
        xy = np.mgrid[0:H:stride, 0:W:stride][::-1].reshape(2, -1).T
        support = (xy[ok][inb][good], uv[inb][good])
        return (*result, coverage_weight(support, (H, W)))
    return result


def pairwise_umeyama(i, j, poses, K, pts, depth, stride=8):
    """通过投影共视像素找到帧 i 与帧 j 的 3D-3D 对应点，做刚体 Umeyama 对齐。"""
    Pi = pts[i][::stride, ::stride].reshape(-1, 3).astype(np.float64)
    Di = depth[i][::stride, ::stride].reshape(-1).astype(np.float64)
    ok = np.isfinite(Pi).all(1) & np.isfinite(Di) & (Di > 1e-6)
    if ok.sum() < 50:
        return None
    Pi = Pi[ok]
    Pj_cam = (Pi - poses[j][:3, 3]) @ poses[j][:3, :3]
    z = Pj_cam[:, 2]
    uv = (K[j] @ Pj_cam.T).T
    uv = uv[:, :2] / np.maximum(uv[:, 2:3], 1e-9)
    H, W = depth[j].shape
    inb = ((z > 1e-6) & (uv[:, 0] >= 0) & (uv[:, 0] < W - 1)
           & (uv[:, 1] >= 0) & (uv[:, 1] < H - 1))
    if inb.sum() < 50:
        return None
    u_inb, v_inb = uv[inb, 0], uv[inb, 1]
    d_j = _bilinear(depth[j].astype(np.float64), u_inb, v_inb)
    vis = np.isfinite(d_j) & (d_j > 1e-6) & (
        np.abs(z[inb] - d_j) / np.maximum(np.abs(d_j), 1e-6) < 0.05)
    if vis.sum() < 50:
        return None
    Pi_vis = Pi[inb][vis]
    u_v, v_v = u_inb[vis], v_inb[vis]
    pts_j = pts[j].astype(np.float64)
    Pj_vis = np.stack([_bilinear(pts_j[..., c], u_v, v_v) for c in range(3)], axis=1)
    fin = np.isfinite(Pi_vis).all(1) & np.isfinite(Pj_vis).all(1)
    if fin.sum() < 50:
        return None
    a, b = Pi_vis[fin], Pj_vis[fin]
    d = np.linalg.norm(a - b, axis=1)
    keep = d <= np.quantile(d, 0.8)
    if keep.sum() < 10:
        keep = np.ones(len(d), dtype=bool)
    R, t, _ = eval_pose.umeyama(a[keep], b[keep], with_scale=False)
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t
    return T                                            # 把帧 i 世界点映射到帧 j 世界点：P_j ≈ T P_i


def init_from_pairs(n, pairs, poses, K, pts, depth, gvals, stride=8):
    """初值 B：成对相对位姿沿最大门控生成树串联（Anchor3R 式 current-centric 组合的简化）。"""
    adj: dict[int, list[tuple[int, np.ndarray, float]]] = {}
    for (i, j), gv in zip(pairs, gvals):
        if gv < 0.5:
            continue
        T = pairwise_umeyama(i, j, poses, K, pts, depth, stride)
        if T is not None:
            T_rel = np.linalg.inv(T @ poses[i]) @ poses[j]
            adj.setdefault(i, []).append((j, T_rel, float(gv)))
            adj.setdefault(j, []).append((i, np.linalg.inv(T_rel), float(gv)))
    if not adj:
        return poses.copy()
    out = poses.copy()
    seen = {0}
    queue = [0]
    while queue:
        i = queue.pop(0)
        for j, T_rel, _ in sorted(adj.get(i, []), key=lambda e: -e[2]):
            if j in seen:
                continue
            out[j] = out[i] @ T_rel
            seen.add(j)
            queue.append(j)
    return out


# --------------------------------------------------------------------------- solver
def refine(poses0, K, pts, depth, conf, gate, variant, cfg, seed=0):
    from scipy import sparse
    from scipy.optimize import least_squares

    n = len(poses0)
    H, W = depth.shape[1:]
    rng = np.random.default_rng(seed)
    pairs = select_pairs(n, cfg["stride_cap"], cfg["max_pairs"])
    feats, gvals, pconfs = [], [], []
    for i, j in pairs:
        f = pair_features(i, j, poses0, K, pts, depth, conf, cfg["feature_stride"])
        if f is None:
            feats.append(np.array([0.0, 0.0, 180.0]))
            pconfs.append(0.0)
        else:
            feats.append(f[0])
            pconfs.append(f[1])
    feats = np.asarray(feats)
    pconfs = np.asarray(pconfs)

    if variant == "none":
        return poses0.copy(), {"n_pairs": len(pairs), "g_mean": 0.0}

    geom_gvals = gate_values(gate, feats) if gate.get("enabled") else np.ones(len(pairs))
    if variant in ("uncond", "uncond_cauchy"):
        gvals = np.ones(len(pairs))
        w_pair = gvals
    elif variant in ("conf_gate", "conf_gate_cauchy"):
        k_keep = int(np.sum(geom_gvals > 0.5))
        gvals = np.zeros(len(pairs))
        if k_keep > 0:
            top_idx = np.argsort(-pconfs, kind="mergesort")[:k_keep]
            gvals[top_idx] = 1.0
        w_pair = gvals
    elif variant == "gated_conf":
        gvals = geom_gvals
        pos = pconfs[pconfs > 0]
        c_med = float(np.median(pos)) if pos.size else 1.0
        c_norm = np.clip(pconfs / max(c_med, 1e-6), 0.1, 3.0)
        w_pair = gvals * c_norm
    else:
        gvals = geom_gvals
        w_pair = gvals
    w_pair = np.nan_to_num(w_pair, nan=0.0)

    init = poses0
    if variant == "gated_init_b":
        init = init_from_pairs(n, pairs, poses0, K, pts, depth, gvals, cfg["feature_stride"])

    # 每帧采样像素（固定，保证残差函数确定性）
    k = max(100, cfg["pixels_per_pair"])
    uv_s = [pixel_grid(H, W, k, rng) for _ in range(n)]
    free = list(range(1, n))                            # gauge: 固定第 0 帧
    idx = {f: i for i, f in enumerate(free)}
    n_scale = n if variant == "gated_scale" else 0
    npv = 6 * len(free) + n_scale
    prior_w = cfg["prior_weight"]

    def unpack(x):
        P = init.copy()
        for f in free:
            b = 6 * idx[f]
            P[f] = exp_se3(x[b:b + 3], x[b + 3:b + 6]) @ init[f]
        s = np.exp(x[6 * len(free):]) if n_scale else np.ones(n)
        return P, s

    active = [kk for kk in range(len(pairs)) if w_pair[kk] > 1e-6]
    n_prior = len(free) * 6 if prior_w > 0 else 0
    n_rows = len(active) * k + n_prior + n_scale

    def residuals(x):
        """残差行数必须恒定（= n_rows），否则 jac_sparsity 与实际长度不一致，
        scipy 会在 SparseDifference 里越界。无效像素补 0，不缩短行数。"""
        P, s = unpack(x)
        out = np.zeros(n_rows)
        row = 0
        for kk in active:
            i, j = pairs[kk]
            r = np.zeros(k)
            uv = uv_s[i]
            z = _bilinear(depth[i] * s[i], uv[:, 0], uv[:, 1])
            idx_good = np.flatnonzero(np.isfinite(z) & (z > 1e-6))
            if idx_good.size >= 20:
                uu, vv, zz = uv[idx_good, 0], uv[idx_good, 1], z[idx_good]
                rays = np.stack([(uu - K[i][0, 2]) / K[i][0, 0],
                                 (vv - K[i][1, 2]) / K[i][1, 1], np.ones_like(uu)], 1)
                Pw = (rays * zz[:, None]) @ P[i][:3, :3].T + P[i][:3, 3]
                Pj = (Pw - P[j][:3, 3]) @ P[j][:3, :3]
                # 必须显式剔除"投影到 j 的画面之外"的像素。_bilinear 会 clip，
                # 不剔除的话画面外的点会拿边缘深度当观测，残差凭空多出几十个百分点，
                # 优化器就会朝一个错误构型跑（这条 bug 曾经把 ATE 从 0.03 推到 1.7）。
                uvj_all = (K[j] @ Pj.T).T
                uvj_all = uvj_all[:, :2] / np.maximum(uvj_all[:, 2:3], 1e-9)
                inb = ((uvj_all[:, 0] >= 0) & (uvj_all[:, 0] < W - 1)
                       & (uvj_all[:, 1] >= 0) & (uvj_all[:, 1] < H - 1))
                sel_local = np.flatnonzero(inb & (Pj[:, 2] > 1e-6))
                if sel_local.size >= 20:
                    dj = _bilinear(depth[j] * s[j], uvj_all[sel_local, 0], uvj_all[sel_local, 1])
                    goodj_local = np.flatnonzero(np.isfinite(dj) & (dj > 1e-6))
                    if goodj_local.size >= 20:
                        slot_idx = idx_good[sel_local[goodj_local]]
                        zj = Pj[sel_local[goodj_local], 2]
                        dj_v = dj[goodj_local]
                        rr = (zj - dj_v) / np.maximum(dj_v, 1e-6)
                        r[slot_idx] = rr * w_pair[kk]
            out[row:row + k] = r
            row += k
        if n_prior:
            pw = float(prior_w)
            for f in free:
                b = 6 * idx[f]
                out[row:row + 6] = pw * x[b:b + 6]
                row += 6
        if n_scale:
            out[row:row + n_scale] = 0.1 * x[6 * len(free):6 * len(free) + n_scale]
            row += n_scale
        return out

    # 稀疏结构：第 kk 段的 k 行只依赖帧 i、j 的 6 个参数
    sp = sparse.lil_matrix((n_rows, npv))
    row = 0
    for kk in active:
        i, j = pairs[kk]
        for f in (i, j):
            if f in idx:
                for c in range(6):
                    sp[row:row + k, 6 * idx[f] + c] = 1
        if n_scale:
            sp[row:row + k, 6 * len(free) + i] = 1
            sp[row:row + k, 6 * len(free) + j] = 1
        row += k
    if n_prior:
        for f in free:
            for c in range(6):
                sp[row, 6 * idx[f] + c] = 1
                row += 1
    if n_scale:
        for t in range(n_scale):
            sp[row, 6 * len(free) + t] = 1
            row += 1

    x0 = np.zeros(npv)
    loss = "cauchy" if variant in ("uncond_cauchy", "gated_cauchy", "conf_gate_cauchy") else "linear"
    cost0 = objective(residuals(x0), loss)
    sol = least_squares(residuals, x0, loss=loss, f_scale=0.1,
                        jac_sparsity=sp.tocsr(), method="trf",
                        max_nfev=cfg["max_nfev"], verbose=0)
    P, s = unpack(sol.x)
    return P, {"n_pairs": len(pairs), "g_mean": float(np.mean(gvals)),
               "g_kept": float(np.mean(gvals > 0.5)),
               "cost": float(sol.cost), "cost0": cost0, "objective_version": 2,
               "solver_status": int(sol.status), "converged": bool(sol.success),
               "optimality": float(sol.optimality), "n_eval": int(sol.nfev),
               "residuals": int(sol.fun.size),
               "prior_weight": prior_w,
               "scale_range": [float(s.min()), float(s.max())] if n_scale else None,
               "residual_mode": "depth", "loss": loss}


# ------------------------------------------------------ pointmap 3D BA
def refine_p3d(poses0, K, pts, depth, conf, gate, variant, cfg, seed=0):
    """3D 点图重投影一致性 BA（pointmap3d 残差），支持门控、置信度门控与鲁棒核。"""
    from scipy import sparse
    from scipy.optimize import least_squares

    n = len(poses0)
    H, W = depth.shape[1:]
    rng = np.random.default_rng(seed)
    soft = variant in ("soft_p3d", "multi_soft_p3d")
    if soft and (not gate.get("enabled") or gate.get("type") != "geometric_rules"):
        raise ValueError("soft gating requires calibrated geometric thresholds")
    pairs = select_pairs(n, cfg["stride_cap"], cfg["max_pairs"], variant.startswith("multi_"))
    if not pairs:
        raise ValueError("no pairs")
    coverage = []
    feats, pconfs = [], []
    for i, j in pairs:
        f = pair_features(i, j, poses0, K, pts, depth, conf, cfg["feature_stride"], with_coverage=soft)
        coverage.append(f[2] if soft and f is not None else 0.)
        if f is None:
            feats.append(np.array([0.0, 0.0, 180.0]))
            pconfs.append(0.0)
        else:
            feats.append(f[0])
            pconfs.append(f[1])
    feats = np.asarray(feats)
    pconfs = np.asarray(pconfs)

    geom_gvals = gate_values(gate, feats) if gate.get("enabled") else np.ones(len(pairs))
    if variant in ("uncond_p3d", "uncond_p3d_cauchy", "multi_uncond_p3d_cauchy"):
        gvals = np.ones(len(pairs))
        loss = "cauchy" if variant.endswith("uncond_p3d_cauchy") else "linear"
    elif variant in ("conf_gate_p3d", "conf_gate_p3d_linear"):
        k_keep = int(np.sum(geom_gvals > 0.5))
        gvals = np.zeros(len(pairs))
        if k_keep > 0:
            top_idx = np.argsort(-pconfs, kind="mergesort")[:k_keep]
            gvals[top_idx] = 1.0
        loss = "linear" if variant == "conf_gate_p3d_linear" else "cauchy"
    elif variant == "gated_p3d_linear":
        gvals = geom_gvals
        loss = "linear"
    else:  # gated_p3d
        gvals = geom_gvals
        loss = "cauchy"
    if soft:
        gvals = np.array([soft_weight(f, c, gate) for f, c in zip(feats, coverage)])
    w_pair = np.sqrt(np.nan_to_num(gvals, nan=0.0)) if soft else gvals

    init = poses0
    k = max(100, cfg["pixels_per_pair"])
    uv_s = [pixel_grid(H, W, k, rng) for _ in range(n)]
    free = list(range(1, n))                            # gauge: 固定第 0 帧
    idx = {f: i for i, f in enumerate(free)}
    npv = 6 * len(free)
    prior_w = cfg["prior_weight"]

    def unpack(x):
        P = init.copy()
        for f in free:
            b = 6 * idx[f]
            P[f] = exp_se3(x[b:b + 3], x[b + 3:b + 6]) @ init[f]
        return P

    active = [kk for kk in range(len(pairs)) if w_pair[kk] > 1e-6]
    n_prior = len(free) * 6 if prior_w > 0 else 0
    rows_pp = 3 * k                                     # 每对 3 维残差 × k 固定像素槽位
    n_rows = len(active) * rows_pp + n_prior

    def residuals(x, counts=None):
        P = unpack(x)
        out = np.zeros(n_rows)
        row = 0
        for kk in active:
            i, j = pairs[kk]
            r_mat = np.zeros((k, 3))
            uv = uv_s[i]
            di = _bilinear(depth[i], uv[:, 0], uv[:, 1])
            idx_good = np.flatnonzero(np.isfinite(di) & (di > 1e-6))
            if idx_good.size >= 20:
                uu, vv, zz = uv[idx_good, 0], uv[idx_good, 1], di[idx_good]
                rays = np.stack([(uu - K[i][0, 2]) / K[i][0, 0],
                                 (vv - K[i][1, 2]) / K[i][1, 1],
                                 np.ones_like(uu)], 1)
                Xw = (rays * zz[:, None]) @ P[i][:3, :3].T + P[i][:3, 3]
                Xj = (Xw - P[j][:3, 3]) @ P[j][:3, :3]
                uvj = (K[j] @ Xj.T).T
                uvj = uvj[:, :2] / np.maximum(uvj[:, 2:3], 1e-9)
                inb = ((Xj[:, 2] > 1e-6) & (uvj[:, 0] >= 0) & (uvj[:, 0] < W - 1)
                       & (uvj[:, 1] >= 0) & (uvj[:, 1] < H - 1))
                sel_local = np.flatnonzero(inb)
                if sel_local.size >= 20:
                    obs = np.stack([_bilinear(pts[j][:, :, c], uvj[sel_local, 0], uvj[sel_local, 1])
                                    for c in range(3)], 1)
                    fin_local = np.flatnonzero(np.isfinite(obs).all(1))
                    if fin_local.size >= 20:
                        if counts is not None:
                            counts[kk] = int(fin_local.size)
                        slot_idx = idx_good[sel_local[fin_local]]
                        s_ref = float(np.median(zz))
                        rr = (Xw[sel_local[fin_local]] - obs[fin_local]) / max(s_ref, 1e-6)
                        r_mat[slot_idx] = rr * w_pair[kk]
            out[row:row + rows_pp] = r_mat.ravel()
            row += rows_pp
        if n_prior:
            pw = float(prior_w)
            for f in free:
                b = 6 * idx[f]
                out[row:row + 6] = pw * x[b:b + 6]
                row += 6
        return out

    sp = sparse.lil_matrix((n_rows, npv))
    row = 0
    for kk in active:
        i, j = pairs[kk]
        for f in (i, j):
            if f in idx:
                for c in range(6):
                    sp[row:row + rows_pp, 6 * idx[f] + c] = 1
        row += rows_pp
    if n_prior:
        for f in free:
            for c in range(6):
                sp[row, 6 * idx[f] + c] = 1
                row += 1

    x0 = np.zeros(npv)
    first, last = {}, {}
    cost0 = objective(residuals(x0, first), loss)
    sol = least_squares(residuals, x0, loss=loss, f_scale=0.1,
                        jac_sparsity=sp.tocsr(), method="trf",
                        max_nfev=cfg["max_nfev"], verbose=0)
    P = unpack(sol.x)
    residuals(sol.x, last)
    return P, {"graph": graph_stats(n, [pairs[k] for k in last]),
               "valid_start": sum(first.values()), "valid_end": sum(last.values()),
               "pair_weights": [[i, j, float(gvals[k]), first.get(k,0), last.get(k,0)]
                                for k, (i,j) in enumerate(pairs)],
               "n_pairs": len(pairs), "g_mean": float(np.mean(gvals)),
               "g_kept": float(np.mean(w_pair > 1e-6)),
               "cost": float(sol.cost), "cost0": cost0, "objective_version": 2,
               "solver_status": int(sol.status), "converged": bool(sol.success),
               "optimality": float(sol.optimality), "n_eval": int(sol.nfev),
               "residuals": int(sol.fun.size),
               "prior_weight": prior_w, "scale_range": None,
               "residual_mode": "pointmap3d", "loss": loss}


# ------------------------------------------------------ prototype: landmark BA
def refine_lm(poses0, K, pts, depth, conf, gate, cfg, seed=0):
    """原型变体 `gated_lm`：共享 3D landmark 的 BA（pose 与点云联合优化）。

    与 pairwise（refine_p3d）的结构差别：这里存在**跨帧共享的 3D landmark** {X_k}。
      - 每个 anchor 帧采样若干像素生成 landmark，初值取该帧点图的世界坐标；
      - landmark 通过投影在邻域帧产生**多视角观测**（对应关系在初值处一次性确定）；
      - 残差 r = (pts[j](π(P_j^-1 X_k)) - X_k) / s_ref，其中 **X_k 与 P_j 都是变量**。
    同一 landmark 被多帧共同约束，pose 与点云互相牵制——这才是标准 BA 的结构。
    鲁棒核（Cauchy）与位姿先验沿用其它变体；landmark 另有弱先验以稳定条件数。
    """
    from scipy import sparse
    from scipy.optimize import least_squares

    n = len(poses0)
    H, W = depth.shape[1:]
    rng = np.random.default_rng(seed)

    gate_cache = {}

    def pair_gate(a, b):
        key = (a, b) if a <= b else (b, a)
        if key not in gate_cache:
            f = pair_features(key[0], key[1], poses0, K, pts, depth, conf,
                              cfg["feature_stride"])
            if f is None:
                gate_cache[key] = (0.0, 0.0)
            elif not gate.get("enabled"):
                gate_cache[key] = (1.0, float(f[1]))
            else:
                g = float(np.nan_to_num(gate_values(gate, np.asarray([f[0]]))[0]))
                gate_cache[key] = (g, float(f[1]))
        return gate_cache[key]

    lm_per = max(8, int(cfg.get("lm_per_frame", 30)))
    window = max(1, int(cfg.get("lm_window", 6)))
    lm_xyz, obs_lm, obs_frame, obs_w, obs_sref = [], [], [], [], []
    for a in range(n):
        uv = pixel_grid(H, W, lm_per, rng)
        iu = np.clip(np.round(uv[:, 0]).astype(int), 0, W - 1)
        iv = np.clip(np.round(uv[:, 1]).astype(int), 0, H - 1)
        da = depth[a][iv, iu]
        for p in range(len(uv)):
            if not np.isfinite(da[p]) or da[p] <= 1e-6:
                continue
            X = pts[a][iv[p], iu[p]].astype(np.float64)
            if not np.all(np.isfinite(X)):
                continue
            k = len(lm_xyz)
            lm_xyz.append(X)
            for j in range(max(0, a - window), min(n, a + window + 1)):
                if j == a:
                    obs_lm.append(k); obs_frame.append(j)
                    obs_w.append(1.0); obs_sref.append(float(da[p]))
                    continue
                w, pc = pair_gate(a, j)
                if w < 0.05:
                    continue
                obs_lm.append(k); obs_frame.append(j)
                obs_w.append(w * np.sqrt(max(pc, 1e-3)))
                obs_sref.append(float(da[p]))
    lm_xyz = np.asarray(lm_xyz, dtype=np.float64)
    obs_lm = np.asarray(obs_lm, dtype=int)
    obs_frame = np.asarray(obs_frame, dtype=int)
    obs_w = np.asarray(obs_w, dtype=np.float64)
    obs_sref = np.asarray(obs_sref, dtype=np.float64)
    n_lm = len(lm_xyz)
    n_obs = len(obs_lm)
    lm_xyz0 = lm_xyz.copy()

    free = list(range(1, n))                            # gauge: 固定第 0 帧
    idx = {f: i for i, f in enumerate(free)}
    n_pose = 6 * len(free)
    npv = n_pose + 3 * n_lm
    prior_w = cfg["prior_weight"]
    lam_w = float(cfg.get("lm_prior", 0.1))
    out_size = 3 * n_obs + 6 * len(free) + 3 * n_lm

    def poses_Rt(x):
        R = np.empty((n, 3, 3))
        t = np.empty((n, 3))
        R[0], t[0] = poses0[0][:3, :3], poses0[0][:3, 3]
        for f in free:
            b = 6 * idx[f]
            T = exp_se3(x[b:b + 3], x[b + 3:b + 6]) @ poses0[f]
            R[f], t[f] = T[:3, :3], T[:3, 3]
        return R, t

    def poses_full(x):
        R, t = poses_Rt(x)
        P = np.tile(np.eye(4), (n, 1, 1))
        P[:, :3, :3] = R
        P[:, :3, 3] = t
        return P

    def residuals(x):
        R, t = poses_Rt(x)
        Lm = x[n_pose:].reshape(n_lm, 3)
        out = np.zeros(out_size)
        rr = out[:3 * n_obs].reshape(n_obs, 3)
        for j in range(n):
            sel = np.where(obs_frame == j)[0]
            if sel.size == 0:
                continue
            Xk = Lm[obs_lm[sel]]
            Xc = (Xk - t[j]) @ R[j]
            z = Xc[:, 2]
            uvp = np.empty((sel.size, 2))
            uvp[:, 0] = K[j][0, 0] * Xc[:, 0] / z + K[j][0, 2]
            uvp[:, 1] = K[j][1, 1] * Xc[:, 1] / z + K[j][1, 2]
            ok = ((z > 1e-6) & (uvp[:, 0] >= 0) & (uvp[:, 0] < W - 1)
                  & (uvp[:, 1] >= 0) & (uvp[:, 1] < H - 1))
            if not ok.any():
                continue
            s2 = sel[ok]
            obs = np.stack([_bilinear(pts[j][:, :, c], uvp[ok, 0], uvp[ok, 1])
                            for c in range(3)], 1)
            rr[s2] = ((obs - Xk[ok]) / np.maximum(obs_sref[s2][:, None], 1e-6)
                      * obs_w[s2][:, None])
        pw = prior_w * (1.0 - min(float(np.mean(obs_w)) + 1e-6, 1.0))
        rp = out[3 * n_obs:3 * n_obs + 6 * len(free)].reshape(len(free), 6)
        for f in free:
            b = 6 * idx[f]
            rp[idx[f]] = pw * x[b:b + 6]
        rl = out[3 * n_obs + 6 * len(free):].reshape(n_lm, 3)
        rl[:] = lam_w * (Lm - lm_xyz0)
        return out

    sp = sparse.lil_matrix((out_size, npv))
    for o in range(n_obs):
        j, k = int(obs_frame[o]), int(obs_lm[o])
        if j in idx:
            for c in range(6):
                sp[3 * o:3 * o + 3, 6 * idx[j] + c] = 1
        for c in range(3):
            sp[3 * o:3 * o + 3, n_pose + 3 * k + c] = 1
    base = 3 * n_obs
    for f in free:
        for c in range(6):
            sp[base + 6 * idx[f] + c, 6 * idx[f] + c] = 1
    base2 = 3 * n_obs + 6 * len(free)
    for k in range(n_lm):
        for c in range(3):
            sp[base2 + 3 * k + c, n_pose + 3 * k + c] = 1

    x0 = np.zeros(npv)
    x0[n_pose:] = lm_xyz.ravel()
    cost0 = objective(residuals(x0), "cauchy")
    sol = least_squares(residuals, x0, loss="cauchy", f_scale=0.1,
                        jac_sparsity=sp.tocsr(), method="trf",
                        max_nfev=cfg["max_nfev"], verbose=0)
    P = poses_full(sol.x)
    return P, {"n_pairs": 0, "n_landmarks": n_lm, "n_observations": n_obs,
               "g_mean": 0.0, "g_kept": 0.0,
               "cost": float(sol.cost), "cost0": cost0, "objective_version": 2,
               "solver_status": int(sol.status), "converged": bool(sol.success),
               "optimality": float(sol.optimality), "n_eval": int(sol.nfev),
               "residuals": int(sol.fun.size), "prior_weight": prior_w,
               "scale_range": None, "residual_mode": "landmark"}


# --------------------------------------------------------------------------- driver
LOCAL_P3D = ("multi_uncond_p3d_cauchy", "soft_p3d", "multi_gated_p3d", "multi_soft_p3d")
P3D_VARIANTS = LOCAL_P3D + (
    "uncond_p3d", "uncond_p3d_cauchy",
    "gated_p3d_linear", "gated_p3d",
    "conf_gate_p3d_linear", "conf_gate_p3d",
)

VARIANTS = {
    **{v: "vggt_ba_" + v for v in LOCAL_P3D},
    "none": "vggt_ba_none",
    "uncond": "vggt_ba_uncond",
    "uncond_cauchy": "vggt_ba_uncond_cauchy",
    "gated": "vggt_ba_gated",
    "gated_conf": "vggt_ba_gated_conf",
    "gated_cauchy": "vggt_ba_gated_cauchy",
    "conf_gate": "vggt_ba_conf_gate",
    "conf_gate_cauchy": "vggt_ba_conf_gate_cauchy",
    "gated_scale": "vggt_ba_gated_scale",
    "gated_init_b": "vggt_ba_gated_init_b",
    "uncond_p3d": "vggt_ba_uncond_p3d",
    "uncond_p3d_cauchy": "vggt_ba_uncond_p3d_cauchy",
    "gated_p3d_linear": "vggt_ba_gated_p3d_linear",
    "gated_p3d": "vggt_ba_gated_p3d",
    "conf_gate_p3d_linear": "vggt_ba_conf_gate_p3d_linear",
    "conf_gate_p3d": "vggt_ba_conf_gate_p3d",
    "gated_lm": "vggt_ba_gated_lm",        # 原型：共享 landmark BA（dev-only）
}


def run_scene(base: str, ds: str, sc: str, variants: list[str], cfg: dict, root: Path,
              out_path: Path | None = None) -> int:
    pred_path = root / "predictions" / base / ds / f"{sc}.npy"
    raw_path = pred_path.with_suffix(".raw.npz")
    meta_path = pred_path.with_suffix(".meta.json")
    if not pred_path.exists() or not raw_path.exists():
        print(f"[skip] {ds}/{sc}: need {pred_path.name} + .raw.npz (run run_l1 --save-raw)")
        return 0
    poses0 = np.load(pred_path)
    raw = np.load(raw_path)
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    K = np.asarray(meta.get("intrinsics"), dtype=np.float64)
    if K.ndim != 3:
        print(f"[skip] {ds}/{sc}: intrinsics must be (N,3,3) in meta, got {K.shape}")
        return 0
    depth = raw["depth"][..., 0].astype(np.float32) if raw["depth"].ndim == 4 else raw["depth"].astype(np.float32)
    pts = raw["world_points"].astype(np.float32)
    conf = raw["world_points_conf"].astype(np.float32)
    n = min(len(poses0), len(depth), len(pts), len(K))
    poses0, depth, pts, conf, K = poses0[:n], depth[:n], pts[:n], conf[:n], K[:n]
    ids_path = pred_path.with_suffix(".ids.npy")
    ids = np.load(ids_path).astype(int) if ids_path.exists() else np.arange(n)
    gt_full = np.load(root / "data" / ds / sc / "gt_poses.npy")
    gt = gt_full[ids[:n]]

    gate = load_gate(root / "configs" / "gate_thresholds.yaml")
    if not gate.get("enabled") and any(v.startswith("gated") for v in variants):
        print(f"[warn] {ds}/{sc}: configs/gate_thresholds.yaml missing -> gated 变体退化为 uncond")

    baseline_metrics = eval_pose.evaluate(poses0, gt, align=cfg["align"], seed=cfg["seed"])
    base_ate = baseline_metrics["ate"]
    out = out_path if out_path is not None else (root / "results" / "l3_ablation.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    for v in variants:
        try:
            if v == "none":
                t0 = time.time()
                P, info = poses0.copy(), {"n_pairs": 0, "g_mean": 0.0}
                rt = 0.0
                mtr = baseline_metrics
            else:
                t0 = time.time()
                if v == "gated_lm":
                    P, info = refine_lm(poses0, K, pts, depth, conf, gate, cfg, seed=cfg["seed"])
                elif v in P3D_VARIANTS:
                    P, info = refine_p3d(poses0, K, pts, depth, conf, gate, v, cfg, seed=cfg["seed"])
                else:
                    P, info = refine(poses0, K, pts, depth, conf, gate, v, cfg, seed=cfg["seed"])
                rt = time.time() - t0
                mtr = eval_pose.evaluate(P, gt, align=cfg["align"], seed=cfg["seed"])
        except Exception as exc:
            print(f"[fail] {v} {ds}/{sc}: {type(exc).__name__}: {exc}")
            if cfg.get("trace"):
                import traceback
                traceback.print_exc()
            continue
        collapse = bool(v != "none" and mtr["ate"] > 5.0 * base_ate)
        rec = {"method": VARIANTS[v], "dataset": ds, "scene": sc, "n_frames": int(n),
               "seed": cfg["seed"], "align": cfg["align"],
               "ate": mtr["ate"], "rpe_t": mtr["rpe_t"], "rpe_r": mtr["rpe_r"],
               "auc5": mtr["auc5"], "auc15": mtr["auc15"], "auc30": mtr["auc30"],
               "cd_acc": None, "cd_comp": None, "cd_overall": None,
               "runtime_s": round(rt, 3), "peak_vram_gb": 0.0,
               "extra": info | {"base_method": base, "variant": v,
                                "base_ate": base_ate, "collapse": collapse,
                                "gate_source": str(root / "configs" / "gate_thresholds.yaml"),
                                "gate_type": "soft_coverage" if v in ("soft_p3d", "multi_soft_p3d") else gate.get("type", "logistic"),
                                "gt_used_in_optimizer": False}}
        with out.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        base_str = f"{base_ate:.4f}" if base_ate is not None else "n/a"
        print(f"[{v}] {ds}/{sc} ate={mtr['ate']:.4f} (base {base_str}) "
              f"auc30={mtr['auc30']:.3f} g_mean={info.get('g_mean', 0):.2f}"
              + ("  <<< COLLAPSE" if collapse else ""))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="vggt")
    ap.add_argument("--variant", default="all")
    ap.add_argument("--dataset", default=None)
    ap.add_argument("--scene", default=None)
    ap.add_argument("--all-scenes", action="store_true")
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--align", default="sim3")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--pixels-per-pair", type=int, default=400)
    ap.add_argument("--feature-stride", type=int, default=8)
    ap.add_argument("--stride-cap", type=int, default=10)
    ap.add_argument("--max-pairs", type=int, default=120)
    ap.add_argument("--prior-weight", type=float, default=0.1)
    ap.add_argument("--max-nfev", type=int, default=60)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--trace", action="store_true")
    args = ap.parse_args(argv)

    cfg = {"pixels_per_pair": args.pixels_per_pair, "feature_stride": args.feature_stride,
           "stride_cap": args.stride_cap, "max_pairs": args.max_pairs,
           "prior_weight": args.prior_weight, "max_nfev": args.max_nfev,
           "align": args.align, "seed": args.seed, "trace": args.trace}
    variants = [k for k in VARIANTS if k != "gated_lm" and k not in LOCAL_P3D] if args.variant == "all" else args.variant.split(",")
    if set(variants).intersection(LOCAL_P3D) and args.out is None:
        raise SystemExit("use --out outside the frozen result tables")
    for v in variants:
        if v not in VARIANTS:
            raise SystemExit(f"unknown variant {v!r}; choose from {sorted(VARIANTS)}")

    root = args.root
    jobs = []
    if args.all_scenes or not args.scene:
        for ds_dir in sorted((root / "predictions" / args.base).glob("*")):
            if not ds_dir.is_dir():
                continue
            for f in sorted(ds_dir.glob("*.npy")):
                if f.name.endswith(".ids.npy"):
                    continue
                jobs.append((ds_dir.name, f.stem))
    else:
        jobs = [(args.dataset, args.scene)]
    if args.dataset:
        jobs = [j for j in jobs if j[0] == args.dataset]

    for ds, sc in jobs:
        run_scene(args.base, ds, sc, variants, cfg, root, out_path=args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

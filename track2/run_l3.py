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
    du = np.array([0.5, 0.0, 1.0, 0.0, 0.5]) - 0.5   # 四点双线性偏移，避免中心退化
    return uv


def select_pairs(n: int, stride_cap: int = 10, max_pairs: int = 120) -> list[tuple[int, int]]:
    pairs = [(i, i + 1) for i in range(n - 1)]
    k = 2
    while k <= min(stride_cap, n - 1) and len(pairs) < max_pairs:
        pairs += [(i, i + k) for i in range(0, n - k, k)]
        k = min(k * 2, stride_cap)
    return pairs[:max_pairs]


# --------------------------------------------------------------------------- gate
def load_gate(path: Path) -> dict:
    if not path.exists():
        return {"enabled": False}
    try:
        import yaml
        g = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        g = json.loads(path.read_text(encoding="utf-8"))
    g["enabled"] = all(f"w_{k}" in g for k in ("overlap", "parallax", "rotation"))
    return g


def gate_values(g: dict, feats: np.ndarray) -> np.ndarray:
    """feats = [overlap, parallax, rel_rot_deg] -> g in [0,1]"""
    if not g.get("enabled"):
        return np.ones(len(feats))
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
def pair_features(i, j, poses, K, pts, depth, conf, stride=8):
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
    return np.array([overlap, parallax, rot]), float(np.mean(C_i))


def pairwise_umeyama(i, j, poses, pts, stride=8):
    """帧 i 的点图与帧 j 的点图在同一批像素上的 3D-3D 对齐 -> 相对位姿。"""
    Pi = pts[i][::stride, ::stride].reshape(-1, 3)
    Pj = pts[j][::stride, ::stride].reshape(-1, 3)
    ok = np.isfinite(Pi).all(1) & np.isfinite(Pj).all(1)
    if ok.sum() < 100:
        return None
    a, b = Pi[ok], Pj[ok]
    d = np.linalg.norm(a - b, axis=1)
    keep = d < np.quantile(d, 0.8)                      # 只用残差小的 80% 做初值
    R, t, s = eval_pose.umeyama(a[keep], b[keep], with_scale=False)
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t
    return T                                            # 把 i 的点映射到 j 的点：p_j ≈ T p_i


def init_from_pairs(n, pairs, poses, pts, gvals, stride=8):
    """初值 B：成对相对位姿沿最大门控生成树串联（Anchor3R 式 current-centric 组合的简化）。"""
    edges = {}
    for (i, j), gv in zip(pairs, gvals):
        if gv < 0.5:
            continue
        T = pairwise_umeyama(i, j, poses, pts, stride)
        if T is not None:
            edges[(i, j)] = (T, gv)
    if not edges:
        return poses.copy()
    adj: dict[int, list[tuple[int, np.ndarray]]] = {}
    for (i, j), (T, _) in edges.items():
        adj.setdefault(i, []).append((j, T))            # p_j = T p_i
        adj.setdefault(j, []).append((i, np.linalg.inv(T)))
    out = poses.copy()
    seen = {0}
    queue = [0]
    while queue:
        i = queue.pop(0)
        for j, T in sorted(adj.get(i, []), key=lambda e: -edges.get((i, e[0]), edges.get((e[0], i), (None, 0)))[1]):
            if j in seen:
                continue
            out[j] = T @ poses[i]                       # 链式传播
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

    if variant in ("uncond",):
        gvals = np.ones(len(pairs))
    elif variant in ("none",):
        return poses0.copy(), {"n_pairs": len(pairs), "g_mean": 0.0}
    else:
        gvals = gate_values(gate, feats) if gate.get("enabled") else np.ones(len(pairs))

    if variant == "gated_conf":
        w_pair = gvals * pconfs
    else:
        w_pair = gvals
    w_pair = np.nan_to_num(w_pair, nan=0.0)

    init = poses0
    if variant == "gated_init_b":
        init = init_from_pairs(n, pairs, poses0, pts, gvals, cfg["feature_stride"])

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
            good = np.isfinite(z) & (z > 1e-6)
            if good.sum() >= 20:
                uu, vv, zz = uv[good, 0], uv[good, 1], z[good]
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
                sel = inb & (Pj[:, 2] > 1e-6)
                if sel.sum() >= 20:
                    dj = _bilinear(depth[j] * s[j], uvj_all[sel, 0], uvj_all[sel, 1])
                    goodj = np.isfinite(dj) & (dj > 1e-6)
                    if goodj.sum() >= 20:
                        rr = (Pj[sel, 2][goodj] - dj[goodj]) / np.maximum(dj[goodj], 1e-6)
                        m = min(k, rr.size)
                        r[:m] = rr[:m] * (w_pair[kk] * np.sqrt(max(pconfs[kk], 1e-3)))
            out[row:row + k] = r
            row += k
        if n_prior:
            pw = prior_w * (1.0 - min(float(np.mean(w_pair)) + 1e-6, 1.0))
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
    cost0 = float(np.sum(residuals(x0) ** 2))   # 初值代价：诊断目标函数本身对不对
    loss = "cauchy" if variant == "gated_cauchy" else "linear"
    sol = least_squares(residuals, x0, loss=loss, f_scale=0.1,
                        jac_sparsity=sp.tocsr(), method="trf",
                        max_nfev=cfg["max_nfev"], verbose=0)
    P, s = unpack(sol.x)
    return P, {"n_pairs": len(pairs), "g_mean": float(np.mean(gvals)),
               "g_kept": float(np.mean(gvals > 0.5)),
               "cost": float(sol.cost), "cost0": cost0,
               "optimality": float(sol.optimality), "n_eval": int(sol.nfev),
               "residuals": int(sol.fun.size),
               "prior_weight": prior_w,
               "scale_range": [float(s.min()), float(s.max())] if n_scale else None}


# ------------------------------------------------------ prototype: pointmap BA
def refine_p3d(poses0, K, pts, depth, conf, gate, cfg, seed=0):
    """原型变体 `gated_p3d`：3D 点图重投影一致性，替换标量深度残差。

    与 refine() 的门控/Cauchy/先验设置**完全一致**，唯一差别是数据项：
      对 pair (i,j)、i 帧采样像素 uv：
        x_i    = K_i^-1 [u,v,1] * depth_i[uv]        # i 相机系观测点
        X_i    = P_i @ x_i                            # 变到世界系（依赖 P_i）
        X_j    = P_j^-1 X_i                           # 变到 j 相机系（依赖 P_j）
        uv_j   = project(K_j, X_j)
        X_j_obs= bilinear(pts[j], uv_j)               # j 帧点图在该像素的世界坐标
        r      = (X_i - X_j_obs) / s_ref              # 世界系 3 维残差
    相比标量深度：多了横向 (u,v) 约束，且同时约束 P_i 与 P_j（P_i 通过 X_i 进入）。
    """
    from scipy import sparse
    from scipy.optimize import least_squares

    n = len(poses0)
    H, W = depth.shape[1:]
    rng = np.random.default_rng(seed)
    pairs = select_pairs(n, cfg["stride_cap"], cfg["max_pairs"])
    feats, pconfs = [], []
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
    gvals = gate_values(gate, feats) if gate.get("enabled") else np.ones(len(pairs))
    w_pair = np.nan_to_num(gvals, nan=0.0)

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
    rows_pp = 3 * k                                     # 每对 3 维残差 × k 像素
    n_rows = len(active) * rows_pp + n_prior

    def residuals(x):
        P = unpack(x)
        out = np.zeros(n_rows)
        row = 0
        for kk in active:
            i, j = pairs[kk]
            r = np.zeros(rows_pp)
            uv = uv_s[i]
            di = _bilinear(depth[i], uv[:, 0], uv[:, 1])
            good = np.isfinite(di) & (di > 1e-6)
            if good.sum() >= 20:
                uu, vv, zz = uv[good, 0], uv[good, 1], di[good]
                rays = np.stack([(uu - K[i][0, 2]) / K[i][0, 0],
                                 (vv - K[i][1, 2]) / K[i][1, 1],
                                 np.ones_like(uu)], 1)
                Xw = (rays * zz[:, None]) @ P[i][:3, :3].T + P[i][:3, 3]
                Xj = (Xw - P[j][:3, 3]) @ P[j][:3, :3]
                uvj = (K[j] @ Xj.T).T
                uvj = uvj[:, :2] / np.maximum(uvj[:, 2:3], 1e-9)
                inb = ((Xj[:, 2] > 1e-6) & (uvj[:, 0] >= 0) & (uvj[:, 0] < W - 1)
                       & (uvj[:, 1] >= 0) & (uvj[:, 1] < H - 1))
                if inb.sum() >= 20:
                    sel = np.where(inb)[0]
                    obs = np.stack([_bilinear(pts[j][:, :, c], uvj[sel, 0], uvj[sel, 1])
                                    for c in range(3)], 1)
                    s_ref = float(np.median(zz))
                    rr = (Xw[sel] - obs) / max(s_ref, 1e-6)
                    m = min(sel.size, rr.shape[0])
                    rr = rr[:m] * (w_pair[kk] * np.sqrt(max(pconfs[kk], 1e-3)))
                    r[:3 * m] = rr.reshape(-1)
            out[row:row + rows_pp] = r
            row += rows_pp
        if n_prior:
            pw = prior_w * (1.0 - min(float(np.mean(w_pair)) + 1e-6, 1.0))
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
    cost0 = float(np.sum(residuals(x0) ** 2))
    sol = least_squares(residuals, x0, loss="cauchy", f_scale=0.1,
                        jac_sparsity=sp.tocsr(), method="trf",
                        max_nfev=cfg["max_nfev"], verbose=0)
    P = unpack(sol.x)
    return P, {"n_pairs": len(pairs), "g_mean": float(np.mean(gvals)),
               "g_kept": float(np.mean(gvals > 0.5)),
               "cost": float(sol.cost), "cost0": cost0,
               "optimality": float(sol.optimality), "n_eval": int(sol.nfev),
               "residuals": int(sol.fun.size),
               "prior_weight": prior_w, "scale_range": None,
               "residual_mode": "pointmap3d"}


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
    cost0 = float(np.sum(residuals(x0) ** 2))
    sol = least_squares(residuals, x0, loss="cauchy", f_scale=0.1,
                        jac_sparsity=sp.tocsr(), method="trf",
                        max_nfev=cfg["max_nfev"], verbose=0)
    P = poses_full(sol.x)
    return P, {"n_pairs": 0, "n_landmarks": n_lm, "n_observations": n_obs,
               "g_mean": 0.0, "g_kept": 0.0,
               "cost": float(sol.cost), "cost0": cost0,
               "optimality": float(sol.optimality), "n_eval": int(sol.nfev),
               "residuals": int(sol.fun.size), "prior_weight": prior_w,
               "scale_range": None, "residual_mode": "landmark"}


# --------------------------------------------------------------------------- driver
VARIANTS = {
    "none": "vggt_ba_none",
    "uncond": "vggt_ba_uncond",
    "gated": "vggt_ba_gated",
    "gated_conf": "vggt_ba_gated_conf",
    "gated_cauchy": "vggt_ba_gated_cauchy",
    "gated_scale": "vggt_ba_gated_scale",
    "gated_init_b": "vggt_ba_gated_init_b",
    "gated_p3d": "vggt_ba_gated_p3d",      # 原型：3D 点图重投影残差（dev-only）
    "gated_lm": "vggt_ba_gated_lm",        # 原型：共享 landmark BA（dev-only）
}


def run_scene(base: str, ds: str, sc: str, variants: list[str], cfg: dict, root: Path) -> int:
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
    out = root / "results" / "l3_ablation.jsonl"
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
                if v == "gated_p3d":
                    P, info = refine_p3d(poses0, K, pts, depth, conf, gate,
                                         cfg, seed=cfg["seed"])
                elif v == "gated_lm":
                    P, info = refine_lm(poses0, K, pts, depth, conf, gate,
                                        cfg, seed=cfg["seed"])
                else:
                    P, info = refine(poses0, K, pts, depth, conf, gate, v,
                                     cfg, seed=cfg["seed"])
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
    ap.add_argument("--prior-weight", type=float, default=1.0)
    ap.add_argument("--max-nfev", type=int, default=60)
    ap.add_argument("--lm-per-frame", type=int, default=30)
    ap.add_argument("--lm-window", type=int, default=6)
    ap.add_argument("--lm-prior", type=float, default=0.1)
    ap.add_argument("--trace", action="store_true")
    args = ap.parse_args(argv)

    cfg = {"pixels_per_pair": args.pixels_per_pair, "feature_stride": args.feature_stride,
           "stride_cap": args.stride_cap, "max_pairs": args.max_pairs,
           "prior_weight": args.prior_weight, "max_nfev": args.max_nfev,
           "lm_per_frame": args.lm_per_frame, "lm_window": args.lm_window,
           "lm_prior": args.lm_prior,
           "align": args.align, "seed": args.seed, "trace": args.trace}
    variants = list(VARIANTS) if args.variant == "all" else args.variant.split(",")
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
        run_scene(args.base, ds, sc, variants, cfg, root)
    return 0


if __name__ == "__main__":
    sys.exit(main())

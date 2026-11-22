#!/usr/bin/env python3
"""定位 L3 残差链路的哪一步不闭合：round-trip / 投影一致性 / 深度一致性。"""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.synth_check_l3 import build_scene, K, W, H, N  # noqa
from track2 import run_l3

tmp = Path("/tmp/_synth_dbg")
gt, depth, pts = build_scene(tmp)
T = gt

# --- 1) round-trip: 用 depth 反投影再投影回自身像素 ---
i = 0
u = np.array([10.0, 100.0, 200.0, 310.0])
v = np.array([10.0, 80.0, 150.0, 230.0])
d = run_l3._bilinear(depth[i], u, v)
rays = np.stack([(u - K[0, 2]) / K[0, 0], (v - K[1, 2]) / K[1, 1], np.ones_like(u)], 1)
Pw = (rays * d[:, None]) @ T[i][:3, :3].T + T[i][:3, 3]
Pc = (Pw - T[i][:3, 3]) @ T[i][:3, :3]
uv = (K @ Pc.T).T
uv = uv[:, :2] / uv[:, 2:3]
print("round-trip pixel err:", np.abs(uv - np.stack([u, v], 1)).max())
print("round-trip depth err:", np.abs(Pc[:, 2] - d).max())

# --- 2) 与存储的 world_points 是否一致 ---
Pw_ref = pts[i][v.astype(int), u.astype(int)]
print("Pw vs stored pts max err:", np.abs(Pw - Pw_ref).max())

# --- 3) 跨帧深度一致性（真值位姿下应为 ~0）---
for (a, b) in [(0, 1), (0, 2), (0, 5)]:
    uv_s = run_l3.pixel_grid(H, W, 3000, np.random.default_rng(0))
    z = run_l3._bilinear(depth[a], uv_s[:, 0], uv_s[:, 1])
    r = np.stack([(uv_s[:, 0] - K[0, 2]) / K[0, 0], (uv_s[:, 1] - K[1, 2]) / K[1, 1],
                  np.ones(len(uv_s))], 1)
    P = (r * z[:, None]) @ T[a][:3, :3].T + T[a][:3, 3]
    Pj = (P - T[b][:3, 3]) @ T[b][:3, :3]
    uj = (K @ Pj.T).T
    uj = uj[:, :2] / np.maximum(uj[:, 2:3], 1e-9)
    inb = (Pj[:, 2] > 1e-6) & (uj[:, 0] >= 0) & (uj[:, 0] < W - 1) & (uj[:, 1] >= 0) & (uj[:, 1] < H - 1)
    dj = run_l3._bilinear(depth[b], uj[inb, 0], uj[inb, 1])
    rel = np.abs(Pj[inb, 2] - dj) / dj
    print(f"pair {a}-{b}: in-frame {inb.mean():.2f}  rel depth err "
          f"median {np.median(rel):.4f}  p90 {np.quantile(rel,0.9):.4f}  max {rel.max():.4f}")

# --- 4) 直接检查：同一条世界射线在不同帧上是否给出同一个 3D 点 ---
print("cameras:", np.round(T[:, :3, 3], 2).tolist())
print("depth stats frame0: min %.3f max %.3f" % (depth[0].min(), depth[0].max()))
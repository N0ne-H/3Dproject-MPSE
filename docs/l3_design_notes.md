# L3 门控 BA：设计说明与踩过的坑

写这份东西的原因：L3 是这份作业的"创新点"，但它最容易在**看不出错**的情况下给出错数字
（ATE 变差 50 倍也照样输出一行 jsonl）。下面三条是实测踩出来的，顺序按严重程度。

---

## 1. 残差行数必须恒定，否则 scipy 静默越界

`scipy.optimize.least_squares(..., jac_sparsity=S)` 要求 `len(residuals(x)) == S.shape[0]`。
最初写法是"无效像素 `continue`"，导致实际残差比声明的稀疏矩阵少行：

```
IndexError: index 654 is out of bounds for axis 0 with size 654
```

**规则**：每个 pair 固定输出 `k` 个残差位（`k = pixels_per_pair`），无效像素补 0。
行数由结构决定，不由数据决定。

## 2. 投影到画面之外的像素必须剔除，不能交给 clip

`_bilinear` 会把越界坐标 clip 到边界，于是"投影到帧 j 之外"的点会拿到边缘深度当观测，
凭空产生几十个百分点的残差。后果：**优化器朝一个错误构型跑**，ATE 从 0.03 变成 1.7（58 倍）。

正确做法（`run_l3.residuals` 里）：

```python
inb = (uvj[:,0] >= 0) & (uvj[:,0] < W-1) & (uvj[:,1] >= 0) & (uvj[:,1] < H-1)
sel = inb & (Pj[:,2] > 1e-6)          # 视野内 且 在相机前方
```

`pair_features`（算 overlap / parallax）里本来就有这一步，残差里漏了。

## 3. 纯 depth-consistency 的 BA 在长平面上有"平缓谷"

合成房间（6×4×6 m，解析求交，位姿/depth/points/K 严格自洽）上的实测：

| 注入噪声 | BA 前 ATE | BA 后 ATE | 代价 |
|---|---|---|---|
| 0.5° / 0.01 m | 0.0173 | 0.0174 | 3.6e-2 → 2.9e-10 |
| 3.0° / 0.06 m | 0.1044 | 0.0583 | 1.35 → 2.3e-10 |
| 从真值出发 | 0.0 | 0.0352 | 3.8e-7 → 2.3e-10 |

**残差压到 1e-10 而位姿还能漂 3.5 cm**：房间的墙面是大平面，沿墙面滑动几乎不改变深度一致性。
小噪声情形几乎不改善（1.002），大噪声情形改善 44%。

这不是实现缺陷，而是方法本身的性质，并且直接支撑两件事：

1. **不能只做 depth-consistency 的 BA** —— 报告里的 L3 必须叠加 reprojection（拿 VGGT 的
   `world_points` 做 2D 对应，而不是只比深度）与先验项；`configs/l3_ablation.yaml` 里的
   `residual: [reprojection, depth_consistency]` 就是为此写的。
2. **"无条件 BA 会崩"有两条独立的成因**：一是 GeoCond 说的低重叠/低视差/大旋转让几何条件不成立，
   二是目标函数本身在平面上欠约束。报告里要把这两条分开讲，否则会被问"你复现的 collapse
   到底是数据的问题还是你目标函数的问题"。

## 4. GT 永远不进优化器

`run_l3` 的残差只用 `predicted poses / depth / world_points_conf` + gate 权重；
GT 只在 `eval_pose.evaluate` 里出现，并且 results 里显式写 `"gt_used_in_optimizer": false`。
任何"用 GT 对齐后再优化"的写法都会让 L3 的消融失去意义。

---

## 复现命令

```bash
# 合成自检（无需权重/数据，先把求解器本身钉死）
python scripts/synth_check_l3.py          # 期望 SYNTH CHECK OK

# 真数据：先要有 .raw.npz（run_l1 --save-raw）
python -m track2.run_l3 --base vggt --variant all --all-scenes
```
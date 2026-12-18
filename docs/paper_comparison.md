# 与原论文 / 官方仓库公开基准对比（Rubric A3 & R3）

本文件将本组实测主表结果（源自 `results/7scenes_pose.jsonl`、`results/tum_rgbd_pose.jsonl` 与 `results/depth_eval.jsonl`，已按 R2 规则剔除 `dev_scenes`）与 **VGGT (CVPR 2025)**、**VGGT-$\Omega$ (CVPR 2026)** 官方仓库公布的数字进行对齐比较，明确标明来源、协议差异及训练集重合情况（Rubric A1 / A3 / R3）。

---

## 1. 7-Scenes 相对位姿准确率对比（AUC ↑）

| 来源 / 协议 | 方法 | 分辨率 | 视角数 / 采样 | AUC@3° / AUC@5° ↑ | AUC@30° ↑ | 说明 |
|---|---|---|---|---|---|---|
| 官方公开表（`vggt-omega/reproduction.md`）[1] | VGGT (CVPR 2025) | 518 px | 官方 7-Scenes 评测协议（含 `chess` 等全序列稀疏采样） | `10.9%` (AUC@3°) | `74.4%` | 公开原版 VGGT checkpoint 基准 |
| 官方公开表（`vggt-omega/reproduction.md`）[1] | Public VGGT-$\Omega$ | 512 px | 同上 | **`29.6%`** (AUC@3°) | **`83.1%`** | 原始论文版权重 |
| 官方公开表（`vggt-omega/reproduction.md`）[1] | Retrained VGGT-$\Omega$ (`vggt_omega_1b_416_reproduce.pt`) | 416 budget | 同上（已做训练集去重排查） | `27.4%` (AUC@3°) | `82.4%` | 官方推荐用于基准对比权重 |
| **本组实测**（6 report scenes 均值 / 中位数） | COLMAP (pycolmap CPU) | `[480, 640]` | 每场景 100 帧自适应（`office` 注册 `98/100`） | `30.25%` / `29.97%` (AUC@5°) | `82.68%` / `83.83%` | `sim3`，均耗时 `28.47 s` |
| **本组实测**（6 report scenes 均值 / 中位数） | VGGT-1B (`facebook/VGGT-1B`) | `[392, 518]` | 每场景 100 帧自适应（`600/600` 全注册） | `30.41%` / `29.36%` (AUC@5°) | `82.08%` / `83.62%` | `sim3`，均耗时 `12.65 s`，峰值显存 `13.99 GB` |
| **本组实测**（6 report scenes 均值 / 中位数） | VGGT-$\Omega$ (`vggt_omega_1b_416_reproduce.pt`) | `[368, 480]` | 每场景 100 帧自适应（`600/600` 全注册） | **`31.93%` / `29.37%`** (AUC@5°) | **`82.99%` / `83.84%`** | `sim3`，均耗时 **`4.09 s`**，峰值显存 **`11.86 GB`** |

**差异解释（必须注明）：**
1. **权重与分辨率一致**：本组使用的 VGGT-$\Omega$ 权重即为官方复现推荐的 `vggt_omega_1b_416_reproduce.pt`，本组实测 6 场景均值 `AUC@30° = 82.99%` 与官方公布的 `82.4%` 处于同一水平（差 `0.59 pp`）。
2. **VGGT-1B 高于官方表 `74.4%` 的原因**：按 `eval_protocol.yaml` v2.2+，本组对每场景测试集进行自适应均匀抽取 `100` 帧（连续时序覆盖），相邻帧重叠更高、长基线极端 pair 占比低于官方稀疏多视角评测子集；且本组严格剔除了 `7scenes/chess` 作为 `dev_scenes`。
3. **本组额外指标**：在 6 个 report 场景上，VGGT-$\Omega$ 均值 `ATE(sim3) = 0.0704 m`（中位 `0.0685 m`），略优于 VGGT-1B（均值 `0.0738 m` / 中位 `0.0647 m`）与 COLMAP（均值 `0.0735 m` / 中位 `0.0702 m`），同时推理速度是 VGGT-1B 的 **3.1×**、COLMAP 的 **7.0×**。

---

### 1.2 7-Scenes 与 TUM-RGBD 几何深度精度对比（Structure / Depth：`AbsRel ↓`, `δ₁.₂₅ ↑`）

| 来源 / 数据集 | 方法 | 尺度对齐与有效范围 | AbsRel ↓ (mean / median) | $\delta_{1.25}$ ↑ (mean / median) | $\delta_{1.25}^2$ ↑ | RMSE [m] ↓ |
|---|---|---|---|---|---|---|
| 官方公开表（`7 Scenes`, `reproduction.md`）[1] | VGGT (CVPR 2025) | 官方 7-Scenes 协议 | `0.073` | `91.9%` | — | — |
| 官方公开表（`7 Scenes`, `reproduction.md`）[1] | Public VGGT-$\Omega$ | 同上 | **`0.058`** | **`94.6%`** | — | — |
| 官方公开表（`7 Scenes`, `reproduction.md`）[1] | Retrained VGGT-$\Omega$ | 同上（重训权重） | `0.060` | `93.7%` | — | — |
| **本组实测 · 7-Scenes**（6 report scenes） | VGGT-1B | 每场景全局中位数尺度，`[0.1, 10.0] m` | **`0.0672` / `0.0629`** | `93.29%` / `93.88%` | **`97.38%`** | **`0.2425`** |
| **本组实测 · 7-Scenes**（6 report scenes） | VGGT-$\Omega$（reproduce） | 同上 | `0.0681` / `0.0681` | **`93.59%` / `94.09%`** | `97.34%` | `0.2775` |
| **本组实测 · TUM-RGBD**（3 report scenes，未见静态） | VGGT-1B | 每场景全局中位数尺度，`[0.1, 10.0] m` | `0.0386` / `0.0443` | `96.18%` / `95.87%` | `98.48%` | `0.2363` |
| **本组实测 · TUM-RGBD**（3 report scenes，未见静态） | VGGT-$\Omega$（reproduce） | 同上 | **`0.0288` / `0.0240`** | **`97.45%` / `98.30%`** | **`98.90%`** | **`0.1950`** |

**差异与几何分析：**
- 在 7-Scenes 上，本组实测 VGGT-$\Omega$ 的 $\delta_{1.25} = 93.59\%$（中位 `94.09%`）与官方 Retrained VGGT-$\Omega$ 公开基准 `93.7%` 基本一致（仅差 `0.11 pp`）；`stairs` 等高重复纹理场景仍是主要误差来源（`AbsRel ≈ 0.093`、`δ₁.₂₅ ≈ 90%`）。
- 在干净未见的 TUM-RGBD 静态序列上，VGGT-$\Omega$ 的 `AbsRel` 从 VGGT-1B 的 `0.0386` 降至 **`0.0288`**（相对降幅 `25.4%`），`RMSE` 从 `0.2363 m` 降至 **`0.1950 m`**，印证其几何结构重建显著更稳健。
- 同时该定量深度评测揭示：**前馈深度仍存在 `3%–9%` 的平均相对误差与约 `2%–10%` 的粗外点像素**（见 `δ₁.₂₅` 缺口），这从输入几何层面直接解释了 L3 实验中无条件线性 BA 为何发生 `6.4×` 崩塌、必须依赖 Cauchy 鲁棒核与 3D 点图一致性的机制原因。

---

## 2. TUM 序列对照（静态子集 vs 官方 TUM-Dynamic）

| 来源 / 协议 | 方法 | 数据子集与特点 | AUC@30° ↑ | 本组 ATE(sim3) ↓ (mean / median) |
|---|---|---|---|---|
| 官方公开表（`vggt-omega/reproduction.md`）[1] | VGGT (CVPR 2025) | TUM-Dynamic（含显著动态前景） | `61.2%` | — |
| 官方公开表（`vggt-omega/reproduction.md`）[1] | Retrained VGGT-$\Omega$ | TUM-Dynamic（同上） | **`82.8%`** | — |
| **本组实测**（3 report scenes：`fr1_xyz`, `fr2_xyz`, `fr3_long_office`） | COLMAP (pycolmap CPU) | TUM-RGBD 静态序列（stride=10，上限 100 帧） | `89.13%` / `93.08%` | `0.0166 m` / `0.0191 m` |
| **本组实测**（同上 3 个 report 场景） | VGGT-1B | 同上 | `92.64%` / `94.65%` | `0.0136 m` / `0.0103 m` |
| **本组实测**（同上 3 个 report 场景） | VGGT-$\Omega$ | 同上 | **`93.56%` / `96.05%`** | **`0.0088 m` / `0.0101 m`** |

**差异解释：**
- 官方 `reproduction.md` 中的 `TUM-Dynamic` 专门评测动态物体干扰下的相对位姿鲁棒性（因此 VGGT 仅 `61.2%`），而本组选用的是 TUM-RGBD 静态室内轨迹（`fr1_xyz` 80 帧、`fr2_xyz` 100 帧、`fr3_long_office` 100 帧，且 `fr2_desk` 隔离作 dev），不存在大量动态遮挡，因此三者均达到 `89%–94%` 区间；但相对强弱关系完全一致——**VGGT-$\Omega$ 无论在 AUC 还是 ATE 上均全面领先 VGGT 与 COLMAP**（`mean ATE = 0.0088 m` vs `0.0136 m` / `0.0166 m`）。

---

## 3. 显存与时间成本对比（100 帧预算）

| 来源 | 方法 / 配置 | 输入分辨率 | 帧数 | Peak VRAM [GB] ↓ | 单场景耗时 [s] ↓ |
|---|---|---|---|---|---|
| 官方文档（`vggt-omega/README.md`）[2] | `VGGT-Omega-1B-512` (A100) | `624 × 416` | `100` | `13.37` | — |
| **本组实测**（RTX PRO 5000 72 GB） | `VGGT-Omega-1B-416-Reproduction` | `[368, 480]` | `80–100` | **`11.86`** | **`3.71–4.09`** |
| **本组实测**（RTX PRO 5000 72 GB） | `VGGT-1B` (`bfloat16`) | `[392, 518]` | `80–100` | `13.99` | `11.38–12.65` |
| **本组实测**（CPU, pycolmap） | `COLMAP` (exhaustive match) | `[480, 640]` | `80–100` | `0.00` (CPU) | `28.47–74.88` |

> 与官方 `README.md` 公布的 `512` 分辨率 `100` 帧峰值显存 `13.37 GB` 相比，本组使用的 `416` 复现版权重在 `[368, 480]` 分辨率下实测峰值显存为 `11.86 GB`（像素量约为 512 版的 68%），显存量级完全自洽。

---

## 4. 训练集污染与尺度自由度披露（Rubric A1）

1. **训练集重合声明（Seen vs. Unseen）**：
   - `facebook/VGGT-1B` 原版权重训练数据覆盖范围可能包含 7-Scenes 的部分序列（`eval_protocol.yaml` 已明示），因此 7-Scenes 主要用于与公开论文基准对照，不单独作为未见场景泛化证据；
   - `facebook/VGGT-Omega` 官方于 2026-09-08 发布的 `vggt_omega_1b_416_reproduce.pt` 已在官方排查训练集重合风险后重新训练（见 `third_party/vggt-omega/reproduction.md`）；
   - **TUM-RGBD 静态序列（`fr1_xyz`、`fr2_xyz`、`fr3_long_office`）** 未参与 VGGT/VGGT-$\Omega$ 的标准训练集构建，在本项目中作为干净的未见室内评测基准；`fr2_desk` 与 `7scenes/chess` 仅作 dev 门控阈值标定，不进任何主表。
2. **尺度诊断 $\Delta_{\text{scale}} = \text{ATE}_{\text{se3}} / \text{ATE}_{\text{sim3}}$**：
   - **7-Scenes** 中位 $\Delta_{\text{scale}}$：COLMAP `37.57×`（`22.87×–155.03×`），VGGT `6.89×`（`3.16×–12.80×`），VGGT-$\Omega$ `7.45×`（`1.33×–12.40×`）；
   - **TUM-RGBD** 中位 $\Delta_{\text{scale}}$：COLMAP `186.71×`（`68.07×–907.52×`），VGGT `41.97×`（`4.58×–43.54×`），VGGT-$\Omega$ `36.98×`（`5.74×–85.29×`）。
   - 前馈模型的隐式尺度先验使全局尺度漂移明显小于无先验单目 SfM，但仍存在显著尺度模糊性，因此主表以 `sim3` 为对齐主口径，以 `se3` 作为尺度诊断。

---

## 参考文献与引用出处

- **[1]** `third_party/vggt-omega/reproduction.md`（Wang et al., *VGGT-Ω*, arXiv:2605.15195 / CVPR 2026 官方仓库文档）：Primary benchmarks 与 MapAnything ETH3D / TUM-Dynamic 评测表。
- **[2]** `third_party/vggt-omega/README.md`：Runtime and GPU Memory 基准表（1–500 帧显存曲线）与 `VGGT-Omega-1B-416-Reproduction` 权重说明。
- **[3]** Wang et al., *VGGT: Visual Geometry Grounded Transformer*, CVPR 2025 Best Paper (`third_party/vggt/`).

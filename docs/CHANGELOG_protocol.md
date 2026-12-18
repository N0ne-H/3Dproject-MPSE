# 评测协议变更记录（CHANGELOG_protocol）

协议文件：`docs/eval_protocol.yaml`。本文件只追加，不改历史条目。
规则（与 `AGENTS.md` 一致）：**协议是唯一权威。任何 stride / align / scene 列表的改动，必须先改协议，再全量重跑，最后在这里补一条带证据的记录。缺这一步的数字不合法。**

---

## v2.3 — 2026-12-18（如实记录各模型原生推理分辨率；同步 L3 几何规则门控与 12 格对称消融）

### 改了什么

| 项 | v2.2 | v2.3 |
|---|---|---|
| `global.input_resolution_policy` | 统一写 `image_short_side: 518` | **按实测记录原生分辨率**：`vggt=[392, 518]`、`vggt_omega=[368, 480]`、`colmap=[480, 640]` |
| `L3 gate` | 早期有方向 bug 的 logistic 门控（dev_scenes 仅 TUM） | **dev-only `geometric_rules`**（在 `7scenes/chess` + `tum_rgbd/fr2_desk` 上二分标定，主表完全隔离 dev） |
| `L3 variants` | 7 个非对称变体 | **12 格全对称控制变量矩阵**（`{depth, p3d} × {uncond, gated, conf_gate} × {linear, cauchy}`）+ `none` 基线 |

### 影响

- 本次仅修正协议文本与工程实际的一致性，不改变数据集划分、对齐主口径（`sim3`）与采样步长，**不作废任何 L1/L2/L3 历史有效数字**。
- L3 门控 BA 的所有主表与图表按 `extra.gate_type == "geometric_rules"` 过滤，保证消融比较严格基于无泄漏的新门控与已修复的 Jacobian/init bug 代码。

---

## v2.2 — 2026-11-29（7scenes 解封；stride 改为自适应）

### 改了什么

| 项 | v2.1 | v2.2 |
|---|---|---|
| `7scenes.status` | `blocked`（官方镜像 HTTP 400） | **`available`** |
| `7scenes.stride` | `5`（每场景 500–1400 帧） | **`null` → 自适应 `round(N/100)`，每场景 100 帧** |
| 已 prepare 场景 | 无 | `chess`(dev) / `fire` / `office` / `stairs`(report) |
| 数据来源 | — | hf-mirror `kronecker0122/7-scenes`（OpenDataLab 打包版），21 G，总字节 20688421300 已校验 |

### 为什么改

1. 官方 `download.microsoft.com` 返回 `400 File does not exists in Dms`，镜像已死；hf-mirror 上有完整镜像且可下。
2. `stride: 5` 会让单场景达 500–1400 帧，与协议 `global.max_frames_default: 100` 冲突；改为按场景自适应，保证每场景恰 100 帧、六臂输入一致。
3. release 后 `run_l2/run_l1` 可直接以 `7scenes` 为 dataset 运行，A3 的"与论文对比"列才有数据。

### 影响

- 此前**没有任何** 7scenes 数字，故本次变更不作废任何历史结果。
- 7-Scenes 的 `TrainSplit.txt` / `TestSplit.txt` 是**按 sequence 划分**（`sequence1..N`），我们的 dev/report 是**按 scene** 划分，两者不冲突但报告中需注明。

---

## v2.1 — 2026-11-16（dev 场景替换：7scenes/chess + dtu/scan24 → tum_rgbd/freiburg2_desk）

### 改了什么

| 项 | v2 | v2.1 |
|---|---|---|
| dev 场景 | `7scenes/chess`、`dtu/scan24` | **`tum_rgbd/rgbd_dataset_freiburg2_desk`** |
| 7scenes | 主表数据集之一 | `status: blocked`（镜像死，数据未到手） |
| dtu | 主表数据集之一（几何） | `status: blocked`（完整集 404，SampleSet 无 GT 点云） |
| report 场景 | 三条 TUM 序列 | **不变**（fr1_xyz / fr2_xyz / fr3_long_office） |

### 为什么改（三条实测证据，都是 HTTP 层的事实）

```
7scenes   download.microsoft.com 官方链接         → HTTP 400  File does not exists in Dms
dtu       roboimagedata2.../MVS/Rectified/scan24.zip → HTTP 404
dtu       roboimagedata2.../MVS/SampleSet.zip        → 200（6.9 GB，但只含 Rectified/{scan1,scan6}）
dtu       Rectified/scan24 / Points/stl/stl024_total.ply → 404 / 404，Points 下只有示例物体 camp/furu/stl/tola
tum       cvg.cit.tum.de/.../freiburg2_desk.tgz      → 302 → 200，content-length 1,893,351,095
```

DTU 的 `SampleSet.zip` 名字容易误导：它**不是** 12 个 scan 的采样版，而是两个演示扫描（scan1、scan6）
加若干示例物体点云，且没有 `cams/*.txt`（`prepare_dtu` 期望的 3×4 外参 + 3×3 K 布局不存在，
位姿只在 `calib_data.mat` 的 94 机位棋盘标定里）。要凑出协议里的 scan24/scan37/…，得逐个抓
`Rectified/scanXX.zip`，而该路径 404 → DTU 在期末前不值得再投入。

### 为什么用 fr2_desk 而不是别的

1. 它是 TUM RGB-D 官方序列里唯一一个**已确认可下载、带完整 groundtruth、且不在 report 列表**的中等长度序列；
2. 与三条 report 序列不同场景、不同轨迹 → dev/report 分离的**实质**（参数选择与报告数据不共享样本）成立；
3. 下完即可用现有 `prepare_tum` 转换，零新代码。

### 影响面

1. `configs/l2_calibration.yaml` 的 `data.dev` 改为 fr2_desk，`report` 保持三条 TUM 序列；
2. `configs/l2_viewcount.yaml`、`configs/l2_frameorder.yaml` 与被测场景无关，不受影响（frameorder 已切到 mr1_xyz，见下）；
3. 报告里 dev 那一段必须写成「dev = TUM fr2_desk（100 帧，stride 10）」，不能再写 7scenes/chess；
4. `docs/tables.md` 主表**不得**出现 fr2_desk 的数字（dev 数据只进门槛拟合，不进主表）。

### 附带调整（同日）

- `configs/l2_frameorder.yaml`：场景由 `7scenes/fire` 改为 `tum_rgbd/freiburg1_xyz`（80 帧，stride 10），
  `methods` 收敛为 `[vggt]`（vggt_omega 权重 gated 403、cut3r 未接）。度量定义（打乱 → 按新序重建 → 映射回原 id → 比 ATE）不变。

---

## v2 — 2026-11-16（尺度口径修正）

### 改了什么

| 项 | v1 | v2 |
|---|---|---|
| 位姿主口径 | 数据集级 `align: se3`（「度量数据集用 SE(3)」） | 全局 `scale_policy.primary: sim3` |
| `se3` 的地位 | 主指标 | 降级为诊断列，标注 `[diagnostic, not comparable]`，**绝不与 sim3 同表混排** |
| 新增强制量 | — | `Δ_scale = ATE_se3 / ATE_sim3`（报告正文必写，不许进脚注） |
| 数据集字段 | `align` | `align`（GT 度量属性）+ `pose_align`（评测口径）分开 |
| 表格生成 | 按 (ds, scene, n_frames, align) 分组 | 同一分组内基线方法白名单 + 去重；L2 三个子实验与 L3 各自成表 |

### 为什么改（实测证据，同一份 `.npy`，只换对齐）

`predictions/colmap/tum_rgbd/rgbd_dataset_freiburg1_xyz.npy`，80 帧全注册、几何正确：

| align | ATE | RPE_t | RPE_r | AUC5 | AUC15 | AUC30 |
|---|---|---|---|---|---|---|
| se3 | **3.5648 m** | 2.0977 | 0.8009 | 0.2538 | 0.6247 | 0.7921 |
| sim3 | **0.0191 m** | 0.0106 | 0.8009 | 0.2538 | 0.6247 | 0.7921 |

- `align_scale = 0.0492` → 估计/真值尺度比 ≈ 1/20.3，纯粹是单目 SfM 的**自由全局尺度 gauge**。
- 同一个 `.npy`、同一条轨迹，ATE 差 **186.7 倍**；RPE_r 与 AUC 三档**完全不变**。
- 结论 1：v1 的「度量数据集用 se3」会惩罚**正确**的重建，且惩罚幅度随场景尺度漂移 → 跨方法不可比。
- 结论 2：AUC 是尺度不变的干净指标，两种对齐下数值一致（上表逐列相同）→ 报告里 AUC 可以跨对齐引用，ATE 不可以。
- 三序列 Δ_scale：colmap 186.7 / 907.5 / 68.1；vggt 4.58 / 43.5 / 42.0。
  `Δ_scale` 越大 = 该方法的度量尺度越不可信。这条本身就成了一节结论：
  **前馈模型的尺度自由度显著小于 SfM**（fr1 上 4.58 vs 186.7）。

### 影响面

1. 所有已出的 ATE / RPE_t 数字按 sim3 重新解读；`align=se3` 的行**保留不删**（append-only，作为诊断证据）。
2. `docs/tables.md` 分节规则变化：`align` 分组标题带 `[diagnostic, not comparable]` 标签。
3. 报告口径：**主表 = sim3；se3 只出现在「尺度诊断」表**。
4. L3 门控 BA 的 `--align` 默认值改为 `sim3`。

### 顺带修掉的两个表格污染（v2.1，同日）

- `*_calib` 记录的 `ate` 字段实际存的是 **pair 混合误差中位数（单位：度）**，v2 之前会被当成轨迹 ATE 混进位姿主表
  （fr1 上出现 `vggt_calib ate=1.9096`，与 `vggt ate=0.0103` 并列 → 严重误读）。现隔离到 L2#4 表。
- 同一 `(method, dataset, scene, n_frames, align)` 的多条记录（L1 跑一次 + L2#1 跑一次）曾经重复出现在主表。
  现按 `dedupe_key` 去重，`runtime_s` 非空者优先；L2#1 的行靠 `extra.sampling` 归入自己的表。

---

## v1 — 2026-11-15（初始冻结）

- 数据集级 `align: se3`，`max_frames_default: 100`，`image_short_side: 518`。
- dev/report 划分：7scenes/chess、dtu/scan24 为 dev，其余为 report。
- 结果字段见 `result_schema`。
- 已知缺陷：尺度口径错（见 v2）。
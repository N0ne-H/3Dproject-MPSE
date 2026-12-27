# Track 2 · Multi-view Pose and Structure Estimation

> **AI206 (Fall 2026) Course Project · Group 3 (SUSTech School of AI)**
> 本仓库包含评测协议、多范式推理（COLMAP SfM vs. VGGT-1B vs. VGGT-$\Omega$）、几何门控鲁棒 Bundle Adjustment（L3 12 格对称消融）以及论文级图表生成脚本，严格满足可复现性（R1/B1）、dev/test 零泄漏分离（R2）与开源归属规范（R3/B2）。

---

## 报告与证据核验

[中文报告](deliverables/Report_ZH.pdf) · [答辩 PPT（含逐页讲稿）](deliverables/Presentation_CN.pptx) · [放映 PDF](deliverables/Presentation_CN.pdf) · [报告源码](report/main.tex)

本次报告和答辩采用[工作站复跑结果](experiments/gate100/workstation/)。对南头同一序列的 12 组对照，软门控相对无门控在 60、120 次函数求值上限下均有 0 组同时降低 ATE 和留出重投影误差。两方向点距更低的分别有 8 组和 5 组。[复跑对照](experiments/gate100/workstation/复跑对照.md)和[数值诊断](experiments/gate100/workstation/数值诊断.md)记录了与本机结果的差异。

原始本机实验保留在 experiments/gate100/evidence 和 records，联合改善为 1/12 和 2/12。以下命令只复核本机快照，无需 GPU、原始照片或模型权重。

~~~sh
python experiments/gate100/verify_evidence.py --self-test --runs-dir experiments/gate100/records
~~~

该命令复核已保存的统计和运行记录。完整重跑所需的数据和预测文件见 experiments/gate100/README.md。公开基准的环境准备和复核方法见下文，南头三张图的重绘命令见文末。

## 1. 仓库结构

```text
track2/
├── docs/
│   ├── eval_protocol.yaml       # 唯一权威评测协议 (v2.3)：split / 对齐口径 / 原生分辨率 / schema
│   ├── CHANGELOG_protocol.md    # 协议变更日志（仅追加）
│   ├── weights.md               # 模型权重来源、sha256 校验与 FAIR Noncommercial 许可说明
│   ├── paper_comparison.md      # 与 VGGT / VGGT-Ω 原论文及官方仓库基准对比 (A3/R3)
│   ├── tables.md                # 由 make_tables.py 自动生成的全部结果汇总表
│   └── figs/                    # 由 make_figures.py 自动生成的 7 张分析图 (fig1..fig7)
├── configs/
│   ├── l1_main.yaml             # L1 基线主表配置 (colmap / vggt / vggt_omega)
│   ├── l2_calibration.yaml      # L2#4 校准与 dev-only 门控阈值标定配置
│   ├── l2_viewcount.yaml        # L2#1 视角数扫描配置
│   ├── l2_frameorder.yaml       # L2#2 帧序排列敏感性配置
│   ├── l3_ablation.yaml         # L3 门控鲁棒 BA 12 格全对称消融配置
│   └── gate_thresholds.yaml     # dev_scenes 二分搜索标定出的几何门控阈值（L3 唯一门控参数源）
├── track2/                      # 团队编写的核心推理、精化、评测与制图包
│   ├── prepare.py               # 数据集预处理（统一 GT c2w OpenCV 坐标系）
│   ├── check_data.py            # 数据集完整性校验
│   ├── eval_pose.py             # 位姿评测（ATE / RPE / AUC@5,15,30，SE3 & Sim3，自动汇总 cost）
│   ├── eval_depth.py            # 只读深度几何评测（对照 GT depth 算 AbsRel / δ₁.₂₅ / δ₁.₂₅² / RMSE）
│   ├── eval_geo.py              # 点云几何指标（Accuracy / Completeness / F-score）
│   ├── run_l1.py                # L1 推理适配器（ColmapRunner / VGGTRunner / VGGTOmegaRunner）
│   ├── run_l2.py                # L2 诊断与 dev-only 几何规则门控标定（fit_geometric_gate）
│   ├── run_l3.py                # L3 门控鲁棒 BA（深度一致性 + 3D 点图一致性，12 格消融）
│   ├── make_tables.py           # results/*.jsonl -> docs/tables.md & LaTeX
│   ├── make_figures.py          # results/*.jsonl -> docs/figs/fig1..7.png
│   ├── export_view.py           # 轨迹对比图 & 彩色 3D 点云 PLY/PNG 导出
│   ├── compare_clouds.py        # COLMAP vs 前馈点云 Sim(3) 对齐叠加与最近邻一致性统计
│   └── selftest.py              # 指标、对齐、R2 隔离、L3 BA 合成真值单元测试
├── scripts/
│   ├── synth_check_l3.py        # L3 BA 在可控合成带噪场景上的正确性验证
│   ├── me.sh                    # 提交前绑定组员 Git 身份（个人贡献度记录）
│   └── hooks/pre-commit         # 提交前自动拦截 selftest 失败
├── results/                     # append-only 实验结果唯一源（*.jsonl，禁止手工修改）
├── views/export/                # TUM-RGBD 与 7-Scenes 导出的轨迹图与 3D 点云可视化
├── predictions/                 # 推理缓存（git 忽略，含 .npy / .ids.npy / .meta.json / .raw.npz）
└── third_party/                 # 引用的第三方模型官方实现（vggt / vggt-omega）
```

---

## 2. 环境配置（Environment Setup）

集群节点配备 NVIDIA RTX PRO 5000 Blackwell (`sm_120`, 72 GB VRAM)，**必须使用 CUDA 13.0 (`cu130`) 对应的 PyTorch**（见 [RUNBOOK.md](docs/RUNBOOK.md) 与 [AGENTS.md](AGENTS.md)）：

```bash
cd /data/AI206/ai206group3/track2   # 或 ~/track2
conda activate track2              # Python 3.11

# 若从零新建环境（参考）：
# conda create -n track2 python=3.11 -y && conda activate track2
# pip install torch torchvision --index-url https://download.pytorch.org/whl/cu130
# pip install numpy scipy pyyaml matplotlib pillow pycolmap evo huggingface_hub
# export HF_ENDPOINT=https://hf-mirror.com
```

---

## 3. 数据准备与模型权重（Data & Checkpoints）

### 3.1 数据集准备（11 场景：2 `dev_scenes` + 9 `report_scenes`）

| 数据集 | 划分与角色 | 采样策略 | 来源与状态 |
|---|---|---|---|
| **7-Scenes** (`chess` 仅作 dev；`fire, heads, office, pumpkin, redkitchen, stairs` 为 6 个 report 场景) | 度量基准 / 基准对比 | `stride=null`（自适应 `round(N/100)`，每场景固定 `100` 帧） | 经 `hf-mirror` `kronecker0122/7-scenes` 获取，`track2.prepare` 转换完成 |
| **TUM-RGBD** (`rgbd_dataset_freiburg2_desk` 仅作 dev；`fr1_xyz, fr2_xyz, fr3_long_office_household` 为 3 个 report 场景) | 干净未见室内基准 | 官方 `assoc.txt` 时间戳对齐，`stride=10`，上限 `100` 帧（`fr1_xyz` 共 `80` 帧） | TUM 官方镜像下载，`track2.prepare` 转换完成 |
| **DTU (MVS)** | 几何精度基准 | — | **blocked**（完整 `Rectified/scan24.zip` 返回 HTTP 404，`SampleSet.zip` 无 GT 点云；按 A2 如实报告，不伪造数据） |

预处理命令示例：

```bash
python -m track2.prepare --dataset 7scenes --raw datasets/raw/7scenes --out-root data
python -m track2.prepare --dataset tum_rgbd --raw datasets/raw/tum_rgbd --out-root data
python -m track2.check_data
```

### 3.2 预训练权重（Checkpoints）

| 模型 | 权重位置 / HuggingFace ID | 原生推理分辨率 (`H × W`) | 校验与许可（详情见 [weights.md](docs/weights.md)） |
|---|---|---|---|
| **COLMAP** (`pycolmap`) | CPU 增量式 SfM（无权重） | `[480, 640]` | 开源 BSD 许可；`exhaustive` 特征匹配 + 增量式 BA |
| **VGGT-1B** | `facebook/VGGT-1B` (`HF_ENDPOINT=https://hf-mirror.com`) | `[392, 518]` (`bfloat16`) | 官方 HF 权重（5.03 GB） |
| **VGGT-$\Omega$** | `/data/AI206/ai206group3/weights/VGGT-Omega/vggt_omega_1b_416_reproduce.pt` | `[368, 480]` (`bfloat16`) | 官方 2026-09-08 重训无泄漏复现权重（4.577 GB，sha256 `e900833330eb0e57…`），FAIR Noncommercial Research License |

---

## 4. 公开基准的运行与制表命令（Rubric B1 / R1）

### 4.1 代码与合成真值自检

```bash
python -m track2.selftest            # 指标、Sim3/SE3、R2 隔离、geometric_rules 门控、L3 refine/refine_p3d 单元测试（需输出 SELFTEST OK）
python scripts/synth_check_l3.py     # 可控带噪合成场景验证 L3 BA 能稳定降低 ATE（需输出 SYNTH CHECK OK）
```

### 4.2 L1 基线推理与评测（`Table L1`, `Table L1-summary`, `Table L1-b`）

```bash
# 运行三方法推理（产出 predictions/{method}/{dataset}/{scene}.npy / .meta.json / .raw.npz）
python -m track2.run_l1 --config configs/l1_main.yaml --save-raw

# 单场景 Sim(3) 主口径与 SE(3) 尺度诊断评测（自动从 sibling .meta.json 读取 runtime_s 与 peak_vram_gb）
python -m track2.eval_pose --pred predictions/vggt_omega/7scenes/fire.npy \
    --gt data/7scenes/fire/gt_poses.npy --align sim3 \
    --method vggt_omega --dataset 7scenes --scene fire --out results/7scenes_pose.jsonl

# 对会丢帧的方法（如 colmap 在 7scenes/office 注册 98/100 帧），需传 --pred-ids 严格对齐帧序：
python -m track2.eval_pose --pred predictions/colmap/7scenes/office.npy \
    --pred-ids predictions/colmap/7scenes/office.ids.npy \
    --gt data/7scenes/office/gt_poses.npy --align sim3 \
    --method colmap --dataset 7scenes --scene office --out results/7scenes_pose.jsonl

# Structure / Depth 定量评测（Table L1-depth，零 GPU 只读既有 raw.npz 预测深度与 GT 深度图）：
python -m track2.eval_depth --methods vggt vggt_omega --datasets 7scenes tum_rgbd --out results/depth_eval.jsonl
```

### 4.3 L2 诊断与 dev-only 门控阈值标定（`Table L2#1`, `Table L2#2`, `Table L2#4`）

```bash
# L2#4 校准相关性评估 + 仅在 dev_scenes (chess, fr2_desk) 上二分搜索拟合几何门控阈值 -> configs/gate_thresholds.yaml
python -m track2.run_l2 --exp calibration --config configs/l2_calibration.yaml

# L2#1 视角数扫描 & L2#2 帧序排列敏感性
python -m track2.run_l2 --exp viewcount  --config configs/l2_viewcount.yaml
python -m track2.run_l2 --exp frameorder --config configs/l2_frameorder.yaml
```

### 4.4 L3 门控鲁棒 BA 12 格全对称消融（`Table L3-summary`, `Table L3-detail`）

```bash
# 在 9 个 report_scenes（或单场景）上运行 13 个变体（none + {depth, p3d} × {uncond, gated, conf_gate} × {linear, cauchy}）
python -m track2.run_l3 --base vggt       --all-scenes --out results/l3_ablation.jsonl
python -m track2.run_l3 --base vggt_omega --all-scenes --out results/l3_ablation.jsonl
```

### 4.5 零 GPU 一键生成全部报告表格、分析图与 3D 可视化

```bash
# 1) 生成全部主表、L1/L3 汇总表、L2 校准表与 dev_scenes 附录（产出 docs/tables.md）
python -m track2.make_tables --results results --out docs/tables.md

# 2) 生成全部 7 张分析图（docs/figs/fig1_l3_ablation.png ~ fig7_failure_cases.png）
python -m track2.make_figures --results results --outdir docs/figs

# 3) 导出 TUM-RGBD 与 7-Scenes 的三方法轨迹对比图与 VGGT / VGGT-Ω 彩色 3D 点云（PLY/PNG）
python -m track2.export_view --dataset tum_rgbd \
    --scenes rgbd_dataset_freiburg1_xyz rgbd_dataset_freiburg2_xyz rgbd_dataset_freiburg3_long_office_household \
    --methods colmap vggt vggt_omega --out views/export
python -m track2.export_view --dataset 7scenes \
    --scenes fire heads office pumpkin redkitchen stairs \
    --methods colmap vggt vggt_omega --out views/export/7scenes

# 4) COLMAP 与 VGGT 点云 Sim(3) 同框叠加对比（TUM-RGBD）
python -m track2.compare_clouds --dataset tum_rgbd \
    --scenes rgbd_dataset_freiburg1_xyz rgbd_dataset_freiburg2_xyz rgbd_dataset_freiburg3_long_office_household

# 5) 南头古城城门 OOD 实拍 100 帧重建与可视化（COLMAP + VGGT-1B + VGGT-Ω + L3 gated_p3d BA；仅重绘可加 --render-only）
CUDA_VISIBLE_DEVICES=1 python scripts/run_nantou.py
```

各论文基准数字与协议对比请见 [paper_comparison.md](docs/paper_comparison.md)。

---

## 5. 代码与模型归属清单（Code & Model Attribution · Rubric B2 / R3）

### 5.1 复用的开源仓库、库与预训练权重

| 组件 | 来源 | 本项目用途 |
|---|---|---|
| `third_party/vggt` & `facebook/VGGT-1B` | Wang et al., CVPR 2025 (`facebookresearch/vggt`) | 前馈基础几何与相机位姿推理基线（`VGGTRunner`） |
| `third_party/vggt-omega` & `vggt_omega_1b_416_reproduce.pt` | Wang et al., CVPR 2026 (`facebookresearch/vggt-omega`, FAIR Noncommercial License) | 新一代前馈多视角推理基线（`VGGTOmegaRunner`）及官方基准对比数字出处 |
| `pycolmap` | Schönberger & Frahm (COLMAP) | 传统增量式 SfM 基线（特征提取、穷举匹配、增量重建与稀疏点云导出） |
| `scipy.optimize.least_squares` | SciPy | L3 非线性稀疏 TRF 求解器（支持 `linear` 与 `cauchy` 鲁棒损失函数） |
| `evo`（可选交叉验证） | MichaelGrupp/evo | `selftest.py` 中对自研 Sim(3) ATE 实现进行数值等价交叉校验 |

### 5.2 团队自研编写 / 修改的核心模块与函数

| 文件 | 团队编写 / 修改的关键功能与函数 |
|---|---|
| `track2/prepare.py`, `track2/check_data.py` | 统一将 7-Scenes / TUM-RGBD 转换并校验为标准的 c2w OpenCV 位姿与对齐时间戳图像序列 |
| `track2/eval_pose.py`, `track2/eval_depth.py`, `track2/eval_geo.py` | `umeyama()`, `evaluate()`（Sim(3)/SE(3) ATE/RPE、相对位姿 AUC@5/15/30、`--pred-ids` 子集对齐、`main()` 自动读取 `.meta.json` 计算/成本元数据）；`eval_depth.py`（回放 `prepare.py` 采样验证帧 0 字节一致后评测 `AbsRel` / $\delta_{1.25}$ / `RMSE`）；点云对称 Chamfer 与 F-score |
| `track2/run_l1.py` | `ColmapRunner`, `VGGTRunner`, `VGGTOmegaRunner` 统一适配层与 `runtime_s` / `peak_vram_gb` / `input_res` / `registration_rate` 记录 |
| `track2/run_l2.py` | `exp_viewcount()`, `exp_frameorder()`, `exp_calibration()`, `pair_geometry()`, `ause()`, **`fit_geometric_gate()`**（仅在 `dev_scenes` 上按目标保留率二分标定几何门控阈值并导出 `configs/gate_thresholds.yaml`） |
| `track2/run_l3.py` | **完全重写的门控 BA 引擎**：固定像素槽位 Jacobian 修复、`gated_scale` 稀疏度矩阵列补充、`pairwise_umeyama()` + `init_from_pairs()` 投影 3D-3D 生成树串联初值、`refine()`（深度一致性残差）与 teammates 联合开发的 **`refine_p3d()`**（3D 点图一致性残差，含 `NaN` 过滤），以及 12 格全对称控制变量矩阵驱动器 |
| `track2/make_tables.py` | `load_dev_scenes()`, `classify()`, `dedupe()`, `summarize_l3()`；按 R2 将 `dev_scenes` 完全隔离至附录；生成 `Table L1-summary`、`Table L3-summary`、无污染的 `Table L2#4` 及 LaTeX 输出 |
| `track2/make_figures.py` | 生成全套 7 张图表：`fig1_l3_ablation`, `fig2_viewcount`, `fig3_scale_diagnosis`, `fig4_frameorder`, **`fig5_pareto_cost`**（精度–耗时–显存 Pareto + L3 加速）, **`fig6_l2_calibration`**（Spearman $\rho$ 与 AUSE）, **`fig7_failure_cases`**（3 类真实失败案例剖析） |
| `track2/export_view.py`, `track2/compare_clouds.py` | 支持 `--pred-ids` 丢帧对齐与 `NaN` 安全过滤的多视角轨迹图、VGGT / VGGT-$\Omega$ 彩色点云 PLY/PNG 导出与云对齐比较 |
| `track2/selftest.py`, `scripts/synth_check_l3.py` | 包含正/反例的自动化测试套件（Sim3 尺度、R2 隔离、几何规则门控、`init_from_pairs` 精确恢复、`refine_p3d` `NaN` 安全性与误差下降验证） |
| `scripts/run_nantou.py` | 南头古城城门（`nantou/gate100`，100 张实拍竖屏照片）OOD 端到端重建、L3 `gated_p3d` BA 精化、COLMAP 伪真值对比与展示图导出（结果存 `docs/figs/nantou/`） |

---

## 6. 数据契约与三条不可违背规则（[eval_protocol.yaml](docs/eval_protocol.yaml) v2.3）

1. **对齐口径固定**：跨方法位姿比较统一使用 **`sim3`** 主口径；`se3` 仅作尺度诊断列（报告必分析 $\Delta_{\text{scale}} = \text{ATE}_{\text{se3}} / \text{ATE}_{\text{sim3}}$），绝不混入同一子表。
2. **严格的 dev/test 隔离（Rubric R2）**：几何门控阈值仅在 `dev_scenes`（`7scenes/chess`, `tum_rgbd/rgbd_dataset_freiburg2_desk`）上标定；主表与正文结论只使用 9 个 `report_scenes`。
3. **数字可追溯与 append-only（Rubric R1）**：公开基准以 results/*.jsonl 为准，南头补充实验以 experiments/gate100/evidence 和 records 为准，严禁手工编辑 `.jsonl`；任何进入主表的新结果必须先通过 `python -m track2.selftest`。组员提交代码前需运行 `source scripts/me.sh <姓名>` 以记录各自 Git 贡献历史。

## 南头城门复现与核对

从仓库根目录运行。第一条仅需 Python 标准库，第二条需要 Pillow，第三条需要 NumPy 和 Pillow。输出图写到当前目录，避免覆盖报告原图。

~~~sh
python experiments/gate100/verify_evidence.py --self-test --runs-dir experiments/gate100/records
python scripts/plot_gate100_graph.py --runs-dir experiments/gate100/records --output gate100_constraint_graph.png
python scripts/plot_rev2_deck_figs.py --repo . --calibration l2_spearman_pose_error.png --trajectory gate100_traj_error.png
~~~

36 份原始记录覆盖两种骨干、六种 BA 设置和三个种子。报告约束图取原配对、种子 0 的六份记录，按 valid_end > 0 连边。置信度图使用九场景校准数据，轨迹图使用冻结位姿。字体差异可能改变图像字节。输入摘要见 experiments/gate100/SHA256SUMS，在该子目录下可用 sha256sum -c SHA256SUMS 核对。以上命令核验保存的结果，不重跑推理或 BA。完整实验的额外输入见 experiments/gate100/README.md。

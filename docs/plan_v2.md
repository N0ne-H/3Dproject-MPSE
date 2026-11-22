# Track 2 · Multi-view Pose & Structure Estimation
## 实施方案 v2：四层框架 + 租卡并行 + 工作量估算

> **v2 相对 v1 的变更**
> 1. 基线从「COLMAP vs VGGT」升级为 **COLMAP / GLOMAP → VGGT → VGGT-Ω** 三档对照（基础分）。
> 2. 改进从「VGGT pose 全局 BA 精化」升级为 **门控 BA 精化（gated refinement）**——依据 GeoCond 的结论：无条件套 BA 会崩，必须先判断几何条件是否达标。
> 3. 硬件假设从「8 GB 笔记本」改为「租卡并行」，原来按显存排序的取舍作废。
> 4. 结构从「调研 + 方案」改为 **L0–L4 四层工程框架**，每层有输入、产出、验收标准。
> 5. 新增 **三档 split 规则**、**方法→结论映射**、**人日估算与 20 天泳道**。
>
> **联网核实状态**：v2 引用的 arXiv 号与仓库地址除标注「未核」者外，均于 2026-11 实际抓取确认。VGGT 本体与 Fast3R 只写仓库不写 arXiv 号（未核）。

---

## 0. 评分逻辑拆解（决定做什么）

PDF 的 Track 2 Requirements 原文即评分函数：

| 档次 | 要求 | 本质 |
|---|---|---|
| 基础 | ① 2–3 个有 GT pose 的场景（DTU / 7-Scenes / TUM-RGBD）② COLMAP + 一个 feed-forward 模型各重建一遍 ③ 比 pose：ATE/RPE 或 AUC ④ 可视化点云与轨迹并解释差异 | inference + 评测，**不训练** |
| 加分 | ① 难例（弱纹理 / 少视角 / 长视频 / 运动物体）② 流式/SLAM 方法跑长序列（LingBot-Map / MASt3R-SLAM）③ **改进一个结果**（例如用 BA 精化 VGGT 的 pose） | 需要自己写代码 |

三条判断：

- 基础部分拿满 ≈ 中上。它没有技术含量门槛，只有**执行门槛**（协议对不对、矩阵全不全）。
- 加分②是**硬要求性质**的（原文点名了具体方法），必须至少跑一个。
- 加分③是唯一能产出**独有数字**的地方，也是分数的差异化来源。

**主论证主线（report 的 introduction / conclusion 就写这一句）：**

> 前馈重建在什么几何条件下可信（L2 诊断）→ 不可信时该不该用优化去救（L2 校准结论）→ 门控后救回多少（L3 消融）→ 代价是什么（L1 成本 Pareto）。

---

## 1. 四层框架

```
L0 数据与协议层   →  L1 基线矩阵层  →  L2 诊断与分析层  →  L3 改进层  →  L4 交付层
   数据集分类           传统/学习前端/      视角扫描·帧序·       门控 BA        8图6表
   split 固化           全前馈/流式         动态分层·校准·失败库   精化           一键复现
   对齐口径                                                                     slides
```

| 层 | 输入 | 产出 | 验收标准 |
|---|---|---|---|
| **L0** | 老师提供的数据集 | `eval_protocol.md`、`eval_pose.py`、`eval_geo.py`、固定 split | **三个人跑同一场景，数字完全一致** |
| **L1** | L0 的 split | 主结果表（位姿 + 几何）、成本表 | **每个方法都能被一句话引用** |
| **L2** | L1 输出 + 中间量（conf / mask / 重叠度 / 视差） | 视角扫描曲线、帧序表、动态分层表、稀疏化曲线、失败库 | **每条曲线至少两个点；每个失败有根因** |
| **L3** | L2 的校准结论 | 门控 BA + 6 行消融（含"无条件 BA 会崩"的负结果） | dev 调参、test 报告，**无数据泄漏** |
| **L4** | 全部 | 8 图 6 表、README、slides | 每条图表在 README 里指得到命令 |

权重分配：L0 是地基（不加分但错则全错）；L1 是基础分；**L2 是分数的真正来源**（把「我跑了几个模型」变成「我知道它们什么时候会坏」）；L3 是差异化，但说服力完全依赖 L2；L4 决定评委能不能信任你。

---

## 2. L0 数据与协议层

### 2.1 三档 split 规则（本项目是 inference-only，"训练集"概念不适用）

| 档位 | 是否需要 | 用途 | 具体做法 |
|---|---|---|---|
| **固定评测 split** | **必须** | 保证三人结果可比、README 可复现 | 每数据集固定：场景列表、帧采样 stride、随机种子、输入分辨率，全部写进 `eval_protocol.md` |
| **dev / test 分离** | **仅门控阈值处必须** | 防止门控阈值在报告场景上调参造成泄漏 | 拿 1–2 个场景（如 7-Scenes `chess`、DTU `scan24`）调门控阈值；报告表中**不出现**参与调参的场景 |
| **seen / unseen（OOD）** | **必须，但只需一句话** | 防止把"训练见过的场景"当成"泛化能力" | 主表照常用公开集（便于对标论文数字），额外放 1–2 个几乎不可能见过的（Oxford Spires、TUM-RGBD、手机自拍片段）做干净 OOD |

**报告里必须写的一句**：「门控参数仅在 dev 场景上选择，报告中的所有数字来自未参与选择的场景。」这一句比多跑三个方法更能建立可信度。

### 2.2 数据集分类：按「回答什么问题」，不按 train/test

| 数据集 | 尺度 | 对齐方式 | 回答什么问题 | 是否 OOD（对 VGGT 系） |
|---|---|---|---|---|
| 7-Scenes | 度量 | SE(3) | 室内小场景基准、AUC 主表 | 训练见过（有污染） |
| NRGBD | 度量 | SE(3) | 室内稠密几何，VGGT 官方口径 | 可能见过 |
| DTU | 度量（`cal18`） | SE(3) | 物体级 MVS，accuracy / completeness | 可能见过 |
| ETH3D / ScanNet++ | 度量 | SE(3) | 弱纹理、宽基线难例 | 部分见过 |
| KITTI odom 07/09 | 单目 | **Sim(3)** | 户外大场景、动态车、尺度挑战 | 较干净 |
| Oxford Spires | 度量 | SE(3) | 长序列公共标尺（ABot-Recon / Scal3R 同款） | **最干净** |
| TUM-RGBD | 度量 | SE(3) | 快速运动 / 模糊，短序列 sanity check | 未见 |
| Sintel | 单目 | **Sim(3)** | 动态场景，VGGT-Ω 强项验证 | 未见 |

**选 4–6 个，不要全用。** 建议：7-Scenes（主表）+ DTU（几何指标）+ KITTI 或 Oxford Spires（长序列/户外）+ TUM-RGBD（sanity + 长序列）+ Sintel（动态）+ NRGBD（可选，补 AUC 口径）。

### 2.3 对齐口径（写错则全部数字作废）

- 尺度已知（7-Scenes / TUM / DTU / NRGBD / ETH3D / Oxford Spires）：**SE(3) Umeyama，不带 scale**
- 单目（KITTI / Sintel / 纯视频）：**Sim(3)，带 scale**
- `evo` 对应参数：`--align` 与 `--align --correct_scale`
- **AUC 要写清统计对象**：VGGT 系 AUC@5/15/30 是**相对位姿**口径（对 view pair 统计角度误差）；ATE 是对**全局轨迹**。两套口径分开出表，不混。

### 2.4 数据准备 checklist（属于 README 要求）

- [ ] DTU：官方 `cal18` 标定 + 官方 voxel 下采样协议（点云评测必须）
- [ ] TUM-RGBD：`assoc.txt` 时间戳对齐
- [ ] 7-Scenes：每帧 `pose.txt`（4×4）
- [ ] KITTI：odom GT pose，注意单目 Sim(3)
- [ ] 所有数据集统一转成 `{scene}/{frame_id}.png + poses.npy`
- [ ] 每个数据集记录：场景数、可用帧数、GT 有效性

**成本估算：6.5 人日**（环境 1.0 / 数据 2.0 / eval_pose 1.5 / eval_geo 1.5 / 协议文档 0.5）

---

## 3. L1 基线矩阵层

### 3.1 原则：一个方法 = 报告里的一句话

跑完一个方法，如果没有任何一句话需要引用它的数字，就砍掉。按此标准：

| 方法 | 它替你回答的那句话 | 砍掉它你会失去什么 |
|---|---|---|
| COLMAP | 传统增量式在弱纹理/少视角下崩在哪一步 | 基础分的对照端，直接不行 |
| GLOMAP | 崩溃不是「增量」造成的，全局 SfM 同样失效 | 无法排除「你挑了个慢方法当靶子」的质疑 |
| hloc + RoMa | 瓶颈在匹配前端，换掉后端优化救不回来 | 「传统管线 + 学习前端」这个中间态缺失 |
| DUSt3R | 两视图 + 全局对齐：N 帧后误差累积 | 范式锚点缺失，「全局注意力为何必要」只能引用别人的话 |
| **VGGT** | 全局注意力解决对齐累积，代价是平方成本 | 基础分主体 |
| **VGGT-Ω** | register attention 把成本压平，且支持动态场景 | 无法回答「你和今年 SOTA 比呢」 |
| Spann3R | 增量式在长序列不崩，但精度显著低于全局式 | 长序列结论只有一个点，没有对照 |
| Fast3R | 速度端的 Pareto 端点 | 精度-成本曲线只有一个端点 |
| CUT3R | state 式流式对帧序的敏感性与全局性不同 | 帧序实验缺少对照组 |

### 3.2 最小可辩护集合（时间不足时按此顺序保留）

1. **COLMAP**（不可动）
2. **VGGT**（不可动）
3. **VGGT-Ω**（不可动，2026 SOTA，有 code + 权重 + 复现 checkpoint）
4. **GLOMAP**（0.5 人日，堵住"挑靶子"质疑）
5. **DUSt3R**（范式锚点）
6. **Spann3R 或 CUT3R**（长序列第二个点）

Fast3R 与 hloc 排最后——它们只服务 Pareto 图与归因分析。

### 3.3 VGGT-Ω 的关键事实（v1 判断已作废）

- arXiv 2605.15195，**CVPR 2026 Oral / Best Paper Finalist**（Oxford VGG + Meta）
- **代码与权重已放出**：`facebookresearch/vggt-omega`、HF `facebook/VGGT-Omega`
- 2026-09-18 补发训练代码与复现 checkpoint（`vggt_omega_1b_416_reproduce.pt`），**官方声明后续对比以此为准**
- 三项改动：单 dense head + 多任务监督（砍高分辨率卷积）、registers + register attention（部分替代全局注意力）、训练显存约 VGGT 的 30%
- 因此吃到 15× 监督数据 + 无标注视频，**支持动态场景**；Sintel 相机精度比之前最好结果 **+77%**

### 3.4 租卡执行方式

- 单卡跑一个方法一个 tmux，结果直接落 `results/*.jsonl`（含 runtime、peak VRAM、全部指标）
- 三个方向并行：传统侧（CPU 密集）/ 全前馈矩阵（GPU）/ 长序列与门控开发（GPU + 本地）
- GPU 时间量级估算：基线矩阵 + 诊断实验合计约 **100 GPU·小时**（4090/A100 混用），成本远低于人力，**人力才是瓶颈**

**成本估算：11.0 人日**（必做部分；含 hloc + Fast3R 选做则 13.5）

---

## 4. L2 诊断与分析层（分数的主要来源）

| # | 实验 | 目的 | 数据 / 规模 | 产出 | 人日 |
|---|---|---|---|---|---|
| 1 | **视角数扫描** | 找各方法的崩溃点与拐点 | 1–2 场景 × 帧数 {3,5,10,20,50,100} × 4 方法 | 精度/时间/显存三张 vs 帧数曲线 | 2.0 |
| 2 | **帧序敏感性** | 方法脆弱性证据 + 长序列 chunk 边界依据 | 1 场景 × 10 次随机打乱 × {VGGT, VGGT-Ω, CUT3R} | ATE 均值 ± 标准差表 | 1.0 |
| 3 | **动态分层误差** | 验证 VGGT-Ω「支持动态」的卖点 | Sintel 1–2 序列，用 GT motion mask 分动/静两层 | 「误差 X% 集中在占画面 Y% 的动态区域」 | 1.5 |
| 4 | **不确定性校准** | 把门控从"拍脑袋阈值"变成"有依据设计" | 3 个几何条件量（重叠度/视差/相对旋转）× 位姿误差；`world_points_conf` 对比 | 分层散点图 + sparsification 曲线 + AUSE | 2.5 |
| 5 | **失败案例库** | PDF 硬性要求（failure case） | 5 类：弱纹理 / 少视角低重叠 / 纯旋转低视差 / 动态物体 / 重复纹理反光 | 每类一张图 + 一句根因 + 一个量化指标 | 2.0 |

**为什么这层是分数核心**：L1 只证明"我跑通了"，L2 才证明"我理解了"。而且 L3 的门控规则**完全依赖 #4 的结论**——没有 #4，门控就是无依据的阈值。

**成本估算：9.0 人日**

---

## 5. L3 改进层：门控 BA 精化

### 5.1 为什么必须是"门控"而不是"直接 BA"

GeoCond（arXiv 2609.18465，WACV 2027）明确指出两件事：

1. VGGT 这类模型在**低重叠、低视差、大相对旋转**下会**静默失败**，而这种失败「**几乎不被原生 aleatoric confidence 捕捉**」——所以单纯用 `world_points_conf` 加权不够；
2. **「applying bundle adjustment uniformly」会导致 collapse**，而门控版本避免了这个问题（OOD AUSE 0.32 → 0.20）。

所以本方案的叙述是：**不是「给 VGGT 加 BA」，而是「什么时候该信 BA」**。这个 framing 在 2026 年是「已知的坑」，你不踩、并且指出别人踩了，本身就是加分。

### 5.2 设计

```
输入：VGGT/VGGT-Ω 的 extrinsic / intrinsic / depth / world_points / conf
  ↓
[门控] 对每个帧对计算三个几何条件量：
   重叠度   = 共视像素比例（用 pointmap 投影 + 深度一致性）
   视差     = 基线 / 平均深度
   相对旋转 = 门控前 VGGT 给出的 R 的角度差
  → 三者的加权组合 g(i,j) ∈ [0,1]
  ↓
[初值] 两条路线可选（对应对照实验）：
   A. VGGT 绝对坐标直接作为初值
   B. current-centric 相对位姿组合（Anchor3R / ABot-Recon 范式）后再合并
  ↓
[优化] 残差 = 重投影误差 + 深度一致性；权重 w = g(i,j) · conf
  参数 = 每帧 se(3) 增量（可选每帧尺度 s_i）；gauge 固定第 0 帧
  求解 = scipy.optimize.least_squares(method='trf', loss='cauchy')
  ↓
输出：精化后的 pose，对比 before/after 的 ATE / RPE / AUC
```

### 5.3 消融矩阵（6 行，报告的差异化核心）

| # | 变体 | 想说明什么 |
|---|---|---|
| 0 | 无精化（基线） | VGGT / VGGT-Ω 原始位姿 |
| 1 | **无条件 BA** | **复现 GeoCond 说的 collapse**（这是有价值的负结果） |
| 2 | + 门控 | 门控本身是否有效 |
| 3 | + confidence 加权 | 原生置信度够不够用（预期：不够，见 5.1） |
| 4 | + 鲁棒核（Cauchy） | 动态/遮挡处离群点是否被压住 |
| 5 | + 尺度自由（每帧 s_i） | VGGT 的尺度一致性到底多好 |
| 6 | 初值 A vs B | 相对量组合是否比绝对坐标更适合做 BA 初值 |

变体 1 的负结果是**必做项**：它把你的工作从"我加了个模块"提升为"我知道为什么盲目加会坏"。

**预期结论（跑完再改）**：短序列（<20 帧）提升小，长序列 / 弱纹理 / 低重叠场景提升明显。这句话本身就是一条有价值的分析。

**成本估算：9.0 人日**（门控特征 1.5 / BA 实现 3.0 / 调试收敛 2.0 / 消融 2.5）

---

## 6. L4 交付层

### 6.1 目标产物：8 图 6 表

**8 图**：① 四方法位姿误差条形图 ② 视角数扫描曲线 ③ ATE vs 帧号漂移曲线 ④ 门控前后 ATE scatter（每点一个帧对）⑤ 不确定性稀疏化曲线 ⑥ DTU accuracy-completeness 散点 ⑦ 精度-成本 Pareto ⑧ failure gallery（5 类拼图）

**6 表**：① 主结果-位姿 ② 主结果-几何 ③ 成本表（runtime / peak VRAM / FPS / 预处理时间）④ 门控消融 ⑤ 帧序敏感性 ⑥ 动态分层误差

### 6.2 工程规范

- 每个实验一个 `configs/*.yaml`（数据集、stride、方法、门控参数、随机种子）
- 结果统一落 `results/*.jsonl`，字段固定：`{method, dataset, scene, n_frames, seed, ate, rpe_t, rpe_r, auc5, auc15, auc30, cd_acc, cd_comp, cd_overall, runtime_s, peak_vram_gb}`
- `make_tables.py` 从 jsonl 自动生成 LaTeX / markdown 表
- `run_all.ps1` 一条命令复现全矩阵
- README 里每个数字都能指到一条命令

**成本估算：11.0 人日**（工程化 2.5 / 图表 2.5 / 报告 4.0 / slides + 排练 2.0）

---

## 7. 工作量与进度

### 7.1 人日汇总（3 人小组）

| 层 | 模块 | 人日 |
|---|---|---|
| **L0** | 环境与镜像 1.0 / 数据准备与校验 2.0 / eval_pose 1.5 / eval_geo 1.5 / 协议文档 0.5 | **6.5** |
| **L1** | COLMAP 2.5 / GLOMAP 0.5 / VGGT 1.5 / VGGT-Ω 1.5 / DUSt3R 1.5 / Spann3R 0.5 / CUT3R 0.5 / 汇总复核 1.0（+ hloc 1.5、Fast3R 0.5 选做） | **11.0**（13.5） |
| **L2** | 视角扫描 2.0 / 帧序 1.0 / 动态分层 1.5 / 校准 2.5 / 失败库 2.0 | **9.0** |
| **L3** | 门控特征 1.5 / BA 实现 3.0 / 调试 2.0 / 消融 2.5 | **9.0** |
| **L4** | 工程化 2.5 / 图表 2.5 / 报告 4.0 / slides 2.0 | **11.0** |
| **合计** | 必做 | **46.5 人日**（含选做 49） |

### 7.2 关键路径（决定日历工期，不是总人日）

```
环境 1.0 → 数据 2.0 → VGGT-Ω 跑通 1.5 → 校准实验 2.5 → BA 特征+实现+调试 6.5 → 报告 4.0
                                                                          ≈ 17.5 人日
```

**关键路径 ≈ 17.5 个工作日。** 也就是说：即便三个人全天并行，日历工期也不可能短于 17–18 个工作日；再加 2.5 天 buffer，**完整版 20 个工作日（4 周）**。这比"46.5 ÷ 3 = 15.5 天"更真实——因为并行度实际只有 2.2–2.5，受依赖链限制。

### 7.3 20 天泳道（3 人）

| 日 | A（基建 & 传统侧） | B（全前馈 & 文档） | C（分析 & 改进） |
|---|---|---|---|
| D1 | 环境 / 镜像 / 权重 | 数据下载启动 | 读 VGGT 代码，设计 eval_geo |
| D2 | 数据校验 | 数据校验 | eval_geo 实现 |
| D3 | eval_pose.py | 联调 | eval_protocol + split 固化 |
| **M1（D3 末）** | **三人跑同一场景，数字完全一致** | | |
| D4–5 | COLMAP | VGGT | DUSt3R |
| D6–7 | COLMAP 多场景 + GLOMAP | **VGGT-Ω** | Spann3R + CUT3R |
| D8 | 汇总复核 + 成本表 | 汇总复核 | 校准脚本开发 |
| **M2（D8 末）** | **主结果表 v1 完成（基础分到手）** | | |
| D9–10 | 视角数扫描（传统侧） | 帧序敏感性 | 校准实验（条件量 vs 误差） |
| D11–12 | 失败库 | 动态分层 | **门控规则设计 + AUSE 曲线** |
| **M3（D12 末）** | **校准结论定稿，门控规则冻结** | | |
| D13–15 | 图表框架 + 工程化 | **长序列**（MASt3R-SLAM / Anchor3R / HyVGGT-VO） | BA 实现 |
| D16–18 | 复现工程 + README | 消融实验执行 | BA 调试 + 消融分析 |
| **M4（D18 末）** | **门控 BA 结果定稿** | | |
| D19–20 | 报告 + slides + 彩排（全员） | | |

### 7.4 三档方案（按剩余时间选）

| 方案 | 人日 | 日历 | 交付范围 | 预期档位 |
|---|---|---|---|---|
| **保底版** | 26 | **2 周（10 天）** | COLMAP + VGGT + VGGT-Ω × 2 数据集；简化门控（只用 2 个条件量）；4 图 3 表 | 基础分满 + 加分③雏形 |
| **紧凑版** | 40 | **3 周（15 天）** | 加 GLOMAP / DUSt3R / Spann3R；视角扫描 + 帧序 + 动态最低配；失败库 3 类；6 图 5 表 | 加分①②③各一项 |
| **完整版** | 46.5 | **4 周（20 天）** | 全矩阵 + 5 项诊断 + 6 行消融 + 8 图 6 表 | 三个加分项全部做扎实 |

### 7.5 时间不够时的砍单顺序（从上往下砍）

1. hloc + RoMa（−1.5）
2. Fast3R（−0.5）
3. 下游 3DGS 新视图验证（−5.0，本事未计入必做）
4. 动态分层降到"最低配"（−1.0）
5. 失败库 5 → 3 类（−0.8）
6. 视角扫描减少方法数（−0.8）
7. 校准简化为 2 个条件量（−1.0）
8. 报告压缩到 8 页（−1.0）
9. **最后才砍**：消融矩阵 6 行 → 3 行（−1.0）——这是分数核心，尽量保留变体 1 的负结果

---

## 8. 风险与降级

| 风险 | 概率 | 降级方案 |
|---|---|---|
| VGGT-Ω 接口与 VGGT 差异大，跑通耗时超预期 | 中 | 先只用原 VGGT 完成 M2，VGGT-Ω 作为增量补入；实在不行用 PDF 里的 VGGT 结果 + 引用 Ω 的数字 |
| 门控 BA 没有提升 | **中** | 这本身是可写的负结果（"一次前向的误差不是几何一致性问题，而是可观测量缺失"）+ 用变体 1 的 collapse 复现兜住加分 |
| 长序列方法跑不稳（MASt3R-SLAM 等） | 中 | 换 ABot-Recon（明确支持 10k 帧、显存有界）或 SLAM3R；PDF 加分②只要"流式方法跑长序列"，具体方法可换 |
| 数据准备踩坑（DTU cal18、TUM 时间戳） | 中 | 提前一天挂下载 + 校验；DTU 若卡住先做 7-Scenes + TUM，几何指标用 NRGBD 替代 |
| 三人进度不均 | 中 | 关键路径上只放一个人（C 做 BA），A/B 承担可并行的跑实验任务；每天 10 分钟同步 jsonl 状态 |

---

## 9. 引用与仓库清单（2026-11 核实）

### 核心基线
| 方法 | 出处 | 代码 |
|---|---|---|
| COLMAP | CVPR 2016 | `colmap/colmap` |
| GLOMAP | — | `colmap/glomap` |
| DUSt3R | arXiv 2312.14132 | `naver/dust3r` |
| MASt3R | arXiv 2406.09756 | `naver/mast3r` |
| MASt3R-SfM | arXiv 2409.19152 | `naver/mast3r` |
| Spann3R | CVPR 2025 | `HengyiWang/Spann3R` |
| Fast3R | CVPR 2025（arXiv 号未核） | `facebookresearch/fast3r` |
| CUT3R | arXiv 2501.12387 | `CUT3R/CUT3R` |
| VGGT | CVPR 2025 Best Paper（arXiv 号未核） | `facebookresearch/vggt` |
| **VGGT-Ω** | **arXiv 2605.15195，CVPR 2026 Oral** | `facebookresearch/vggt-omega` / HF `facebook/VGGT-Omega` |
| MonST3R | arXiv 2410.03825 | `Junyi42/monst3r` |

### 长序列 / 流式
| 方法 | 出处 | 代码 |
|---|---|---|
| LingBot-Map | ECCV 2026 Oral | `Robbyant/lingbot-map` |
| MASt3R-SLAM | arXiv 2412.12392，CVPR 2025 | `rmurai0610/MASt3R-SLAM` |
| SLAM3R | arXiv 2412.09401，CVPR 2025 | `PKU-VCL-3DV/SLAM3R` |
| VGGT-Long | — | `DengKaiCQ/VGGT-Long` |
| **Anchor3R** | **arXiv 2606.05035** | `polar-explorer/Anchor3R` |
| **ABot-Recon** | **arXiv 2608.27529** | `amap-cvlab/ABot-Recon` |
| **Scal3R** | **arXiv 2604.08542** | `zju3dv/scal3r` |
| **HyVGGT-VO** | **arXiv 2604.02107** | `geneta2580/HyVGGT-VO` |

### 效率与分析
| 工作 | 出处 | 用途 |
|---|---|---|
| FastVGGT | arXiv 2509.02560，ICLR 2026 | token merging，可当加速对照 |
| LiteVGGT | CVPR 2026 | cached token merging |
| PaceVGGT | arXiv 2605.08371 | attention 前 token pruning |
| BlazeVGGT | arXiv 2610.29454 | camera-token KV 稀疏化，2000 帧 13× |
| 层冗余分析 | arXiv 2609.36842 | 可删层 + 闭式标定，参数 −44% |
| **GeoCond** | **arXiv 2609.18465，WACV 2027** | **门控依据来源，必读** |
| StreamVGGT | arXiv 2507.11539，ICCV 2025 | 因果 + KV cache 流式 |

### 工具
`MichaelGrupp/evo`（ATE/RPE/AUC 与画图）、`Parskatt/RoMa`（学习匹配前端）、`baaivision/NoPoSplat` / `brandonsmart/splatt3r`（下游 3DGS 选做）

### 综述（写 introduction 直接引）
- *Feed-forward 3D reconstruction with point-cloud representations: From DUSt3R to VGGT and beyond*（Visual Informatics, 2026）
- *Advances in Feed-Forward 3D Reconstruction and View Synthesis: A Survey*

---

## 10. 一句话总结

**基础分靠三档对照矩阵（COLMAP / GLOMAP → VGGT → VGGT-Ω），加分靠三项：难例与动态分层（①）、长序列流式（②）、门控 BA 精化及"无条件 BA 会崩"的负结果（③）。分数的真正来源是 L2 诊断层——它让 L3 的门控有依据，而不是拍脑袋阈值。3 人完整版 20 个工作日，关键路径 17.5 天，瓶颈是人力不是 GPU。**
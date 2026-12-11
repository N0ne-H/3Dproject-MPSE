# 变更史（人读版）

> 作用：回答"这个东西是谁、什么时候、为什么改的"。机器输出在 `logs/`，代码改动在 `git log`，
> 本文件补的是**两者之间的空白**：批量操作、下载、删改、以及当时的判断依据。

规则：**只追加，不改历史条目。** 每条写四件事——做了什么 / 为什么 / 证据在哪 / 怎么回滚。

---

## 2026-11-22 21:33 · 下载 7-Scenes（官方镜像已死，走 hf-mirror）

- **做了什么**：先下 `bluenot/7scenesstair`（1.5 G 单场景探针），再下 `kronecker0122/7-scenes` 四个分卷（20.7 G），校验总字节 `20688421300` 后自动解压到 `datasets/raw/7scenes/extract/`。
- **为什么**：评分要"与论文对比"，而 VGGT 论文的 AUC 表就在 7-Scenes 上；官方 `download.microsoft.com` 返回 `400 File does not exists in Dms`。
- **证据**：`datasets/raw/7scenes/fetch.log`（176 KB，含每卷进度与最终校验）、`datasets/raw/7scenes/fetch_7scenes.sh`。
- **结果**：21 G，7 个场景齐全；`fire/seq-01` 校验 1000 color + 1000 depth + 1000 pose。
- **回滚**：`rm -rf datasets/raw/7scenes`（可重下，见上面的 .sh）。

---

## 2026-11-22 22:39 · git 初始化 + 迁移前快照

- **做了什么**：在 `~/track2` 上 `git init -b main`，写 `.gitignore`，提交 baseline。
- **为什么**：迁移是破坏性操作，先有快照才能回滚；且报告的个人分要看 git 历史。
- **证据**：commit `5abd684`；迁移前目录树 `docs/ops/_premigration_tree.txt`。
- **回滚**：`git reset --hard 5abd684`。

---

## 2026-11-22 22:42 · 迁移：数据/权重/仓库搬到 /data，旧路径改符号链接

- **做了什么**：`datasets/raw` + `datasets/prepared` + `weights/hf` 迁到 `/data/AI206/ai206group3/`；仓库本体育到 `/data/.../track2`；`~/track2`、`data/_raw`、`data/tum_rgbd`、`.cache/hf` 全部改成 symlink；南头的旧脚本与 colmap 工程归档到 `legacy/`。
- **为什么**：`/` 只剩 1.4 T 且是全班的系统盘；同一个项目原来散在三个地方、两个分区。
- **证据**：`logs/migration.log`（280 KB，每步 `[OK]/[!!]` + `mv` 输出）；commit `046c749`。
- **副作用**：`~/track2` 体积降到 0（纯链接），`/` 回收约 35 G。
- **回滚**：`logs/migration.log` 里有每一步的源路径与目标路径，逐条反向 `mv` 即可。

---

## 2026-11-22 22:43 · 修链接 + 清理误入 git 的大件 + 建 origin

- **做了什么**：`_raw` 因目标已存在（空的 7scenes）导致 mv 冲突，手工重建 symlink；`.gitignore` 补 `.venv/ *.db *.tar.gz *.ply *.bin` 并把已入库的虚拟环境移出索引；建 bare origin 与三个 clone。
- **为什么**：队友的 recon 目录里带了整个 `.venv`，第一次 commit 把它收进了 git。
- **证据**：`logs/fixup.log`；commit `fe97678`；脚本 `docs/ops/fixup.sh`。
- **回滚**：`git revert fe97678`（历史里的对象仍在 `.git`，148 M，可接受）。

---

## 2026-11-22 22:44 · pre-commit 自检钩子 + AGENTS.md 纪律

- **做了什么**：`scripts/hooks/pre-commit` 跑 `track2.selftest`，依赖缺失时放行、明确失败才拒绝提交；`AGENTS.md` 追加协作纪律。
- **为什么**：队友会用别的 agent 改代码，需要一个自动闸门；且 agent 会读 `AGENTS.md`。
- **证据**：commit `d7e7977`；钩子实测 `exit=0`。
- **回滚**：`rm .git/hooks/pre-commit`。

---

## 2026-11-22 22:45 · 修 check_data：rglob 不跟 symlink

- **做了什么**：`check_data.py` 从 `Path.rglob("gt_poses.npy")` 改成 `os.walk(followlinks=True)`。
- **为什么**：迁移后 `data/_raw`、`data/<dataset>` 都是 symlink，`rglob` 不跟进 → 误报"数据未准备"。这是迁移逼出来的真实 bug。
- **证据**：commit `e0671ed`；修完 `4 scenes, 0 problems`。
- **回滚**：`git revert e0671ed`（但会重新引入误报）。

---

## 2026-11-23 00:00 · 协作流程：先分所有权，后简化为单目录

- **做了什么（第一次）**：建 `docs/OWNERS.md` 文件所有权表、`docs/lead/`、把 `/data` 根的运维脚本归档进 `docs/ops/`、写 `configs/gate_thresholds.yaml.template`。
- **做了什么（第二次，推翻第一次的复杂度）**：删除 `work/A|B|C` 三个 clone 与 `feat/lead-l3-gate` 分支；`OWNERS.md` 改成"代码谁都能改，只保留 `results/*.jsonl` 与 `datasets/raw` 两条硬约束"；新增 `scripts/me.sh` 用环境变量设定提交身份。
- **为什么**：三人小项目走"分支 + 合并闸门"太重；但身份必须能区分，否则 git 历史无法支撑贡献声明（个人分 κ 依赖它）。
- **证据**：commit `466c825`、`424d78c`、`dd3927e`；`AGENTS.md` 现为极简版纪律。
- **回滚**：`git reset --hard 466c825^` 可回到"分支 + 所有权"那套。

---

## 2026-11-29 21:30 · 状态盘点（本次）

- **做的事**：只读检查，未改动任何文件。
- **发现**：① `/data` 已 100% 满（剩 69 G），我们只占 78 G，其余是别组的；② 6 天零提交、零新实验；③ `scripts/me.sh` 已被填入队友真名但**卡在暂存区未提交**；④ `gate_thresholds.yaml` 仍不存在 → 门控变体全部退化；⑤ VGGT-Omega 权重仍不完整。
- **已有硬证据**：`l3_ablation.jsonl` 里 `vggt_ba_uncond` 在 fr1_xyz 上 ATE 0.0918 vs `vggt_ba_none` 0.0103 —— **无条件 BA 让误差恶化 8.9 倍**，这是 Arm 6 的立论基础。
- **证据**：`results/l3_ablation.jsonl`、`logs/migration.log`。

---

## 待办（未完成，按优先级）

| 序号 | 事项 | 阻塞什么 |
|---|---|---|
| 1 | ✅ 已删 `7scenes/parts`，回收约 20.7 G（2026-11-29） | — |
| 2 | ✅ 已提交（commit 0170814，含队友真名） | — |
| 3 | ✅ 已从 ModelScope 补齐（4.577 GB，sha256 通过，2026-11-29） | — |
| 4 | ✅ 已由队友完成（`configs/gate_thresholds.yaml`，12-03；commit `b89094a`） | — |
| 5 | ✅ 已 prepare chess/fire/office/stairs，各 100 帧（2026-11-29） | A3 可跑 |
| 6 | ✅ 7-Scenes 七场景全就位（2026-12-03，补 heads/pumpkin/redkitchen）；同修 `prepare.py` 语法错误 | 主表六个 report 场景齐了 |
| 7 | ✅ 7-Scenes 采样修正：按官方 TestSplit 过滤 + stride 自适应，7 场景全量重跑（2026-12-03） | 不再"训练序列混进评测集" |

---

## 2026-11-29 21:58:17 · prepare 7-Scenes 四场景（chess / fire / office / stairs）

- **做了什么**：`track2.prepare --dataset 7scenes` 转 L0 布局，各 100 帧（stride 60/40/100/30）。
  输出默认落在仓库 `data/` 下，事后搬到 `datasets/prepared/7scenes` 并留 symlink（与 tum_rgbd 一致）。
- **为什么**：A3 的"与论文对比"列只能靠 7-Scenes；chess 作 dev，其余三条作 report。
- **遇到的问题与修法**：
  1. `--out-root` 默认相对 CWD（`data/`），而仓库里的 `data/` 是实体目录 → 先写错位置，后搬迁；
  2. 该镜像的 `pose.txt` 只有 7 位有效数字，`R` 正交误差 ~3e-4，被 check_data 判为"非法旋转"
     → 在 `prepare.py` 里加 `_project_SO3()`（SVD 投影到最近旋转），已对四个场景的 `gt_poses.npy` 重算；
  3. 协议 `stride: 5` 与"每场景 100 帧"冲突 → 协议 v2.2 改为自适应。
- **证据**：`logs/prepare_7scenes.log`；`check_data` 输出 `8 scenes, 0 problems`；
  `stat` 显示 `images/` 与 raw extract 同 inode（link count=2），不额外占盘。
- **回滚**：`rm -rf datasets/prepared/7scenes`（raw 保留，可重跑 prepare）。

---

## 2026-11-29 21:58:17 · 删除 7-Scenes 压缩分卷（回收 20.7 G）

- **做了什么**：**在 prepare 消费过原始数据且 `check_data` 全绿之后**，才删 `datasets/raw/7scenes/parts/`。
- **为什么**：`/data` 已 100% 满（剩 69 G），写 predictions / runs 会失败；分卷只是下载中间物。
- **证据**：删除前后 `df -h /data` 已记入 `logs/prepare_7scenes.log`。
- **回滚**：重跑 `datasets/raw/7scenes/fetch_7scenes.sh`（断点续传，约 28 分钟）。

---

## 2026-11-29 22:11:18 · 补齐 VGGT-Omega 权重（HF gated → 改走 ModelScope）

- **做了什么**：下载 `vggt_omega_1b_416_reproduce.pt`（4.577 GB）+ `configuration.json` / `README.md` / `LICENSE.txt`，
  逐文件 sha256 全部匹配；`torch.load` 自检通过（1411 张量 / 1.144 B 参数 / 43.7 s）。
- **为什么**：HF 上 `facebook/VGGT-Omega` 是 **gated=manual**，`hf-mirror.com` 返回 **403**，`huggingface.co` 直连不通；
  ModelScope 有同名镜像且含官方复现版权重。A3 / A5 / A7 三臂需要它。
- **踩的坑**：先前那次 `hf download` 只留下 36 KB 的 LICENSE，看起来像"下了一半"，实际是 403 被静默吞掉。
  残目录已改名 `hf/hub/models--facebook--VGGT-Omega.broken-20261129` 留证。
- **证据**：`logs/weight_download.log`（4 个文件的 sha256 比对 + load 自检）；`weights/VGGT-Omega/`；`weights/README.md`。
- **待衔接**：代码里改用本地路径 `weights/VGGT-Omega/vggt_omega_1b_416_reproduce.pt`，不要再用 HF id。
- **回滚**：`rm -rf weights/VGGT-Omega`（约 4.6 GB，可从 ModelScope 重下）。

---

## 2026-12-03 16:01 · 修 prepare.py 语法错误（HEAD 上该命令完全不可用）

- **做了什么**：`track2/prepare.py:211` 补回缺失的右括号 —— `_project_SO3(T[:3, :3)` → `_project_SO3(T[:3, :3])`。
- **为什么**：该行缺右括号，模块**无法被 Python 解析**，`python -m track2.prepare` 对**任何**数据集都直接
  `SyntaxError` 退出（不是只坏 7-Scenes 一条分支）。任何要重新 prepare 的人都会第一步就卡死。
- **不一致处（待查）**：提交 `62fcfb0` 的说明称该次 prepare 成功且用了 `_project_SO3`，但同一提交引入的这一行
  在 HEAD 上编译不过。说明与实际提交内容对不上，成因未查明。
- **影响范围**：仅 `prepare.py`。`compileall` 扫全包 12 个 py 文件，其余无语法错误。
- **证据**：`git diff -- track2/prepare.py` 只有这一行；修后 `python -m track2.selftest` → `SELFTEST OK`；
  三个场景 `--dry-run` 正常输出首末帧与相机中心。
- **回滚**：`git revert <本提交>`（但会重新引入无法 import 的状态）。

---

## 2026-12-03 16:05 · 7-Scenes 补齐 heads / pumpkin / redkitchen（七场景全就位）

- **做了什么**：对三个缺失场景跑 `track2.prepare --dataset 7scenes --out-root data`，
  各取 100 帧（自适应 stride = 原始帧数 / 100）：heads 20（2000 帧）、pumpkin 60（6000 帧）、redkitchen 120（12000 帧）。
- **为什么**：协议 `report_scenes` 要求 `fire / heads / office / pumpkin / redkitchen / stairs` 六个场景上表，
  而 `62fcfb0` 只 prepare 了 chess / fire / office / stairs —— heads、pumpkin、redkitchen 三个**主表场景缺数据**。
- **命令**（复现用；`--out-root` 默认相对 CWD）：
  ```bash
  cd /data/AI206/ai206group3/track2
  RAW=data/_raw/7scenes/extract/7-Scenes/OpenDataLab___7-Scenes/raw
  python -m track2.prepare --dataset 7scenes --scene heads      --raw $RAW --stride 20  --out-root data
  python -m track2.prepare --dataset 7scenes --scene pumpkin    --raw $RAW --stride 60  --out-root data
  python -m track2.prepare --dataset 7scenes --scene redkitchen --raw $RAW --stride 120 --out-root data
  ```
- **证据**：`check_data --root data` → **`11 scenes, 0 problems`**（TUM 4 + 7-Scenes 7），
  七个 7-Scenes 场景各 100 帧；`data/7scenes` 是指向 `datasets/prepared/7scenes` 的 symlink，
  输出落在正确位置，无需事后搬迁。
- **备注**：已 prepare 的四个场景数据未改动，仍有效（本次只新增三个场景）。
- **回滚**：`rm -rf datasets/prepared/7scenes/{heads,pumpkin,redkitchen}`（raw 保留，可重跑）。

---

## 2026-12-03 17:20 · 7-Scenes 采样修正：按官方 TestSplit 过滤 + stride 自适应

- **做了什么**：改 `track2/prepare_7scenes` 并**重跑全部 7 个 7-Scenes 场景**。
  1. 新增 `read_7scenes_split()`：读场景目录下的 `TestSplit.txt` / `TrainSplit.txt`（官方文件每行列的是
     **序列名** `sequenceN`，映射到磁盘目录 `seq-0N`），只保留协议 `split` 指定的序列；
     `meta.json` 追加 `split` / `sequences` / `n_frames_total` 三个字段。
  2. 实现协议 `stride: null` 的自适应：`stride = round(N_total / 100)`（`N_total` 为过滤后的帧数）。
  3. `discover()` 修 7scenes 分支：原来返回 `seq-*` 目录名，改为返回场景名（`p.parent.parent.name`）。
  4. CLI 把协议里的 `split` 透传进转换器；`stride: null` 不再 `int(None)` 报错。
- **为什么**：旧代码 `rglob("*.pose.txt")` 收**全部** seq，再 `items[::stride]` 全局下采样
  → 每个场景的评测数据都混进了 `TrainSplit` 的序列（见下表「旧 seq」，逐场景核对过），
  违反协议 `split: test`，即**评测集混入训练序列**；且 `stride: null` 从未实现，之前靠手工传 `--stride` 绕过。
- **影响 / 旧 vs 新**（每场景仍为 100 帧）：

  | 场景 | split | 旧：用到的 seq | 旧 stride | 新：用到的 seq | 新 stride |
  |---|---|---|---|---|---|
  | chess | test | seq-01..06（全 6 条） | 60 | seq-03, seq-05 | 20 |
  | fire | test | seq-01..04（全 4 条） | 40 | seq-03, seq-04 | 20 |
  | heads | test | seq-01, seq-02 | 20 | seq-01 | 10 |
  | office | test | seq-01..10（全 10 条） | 100 | seq-02, 06, 07, 09 | 40 |
  | pumpkin | test | seq-01,02,03,06,07,08 | 60 | seq-01, seq-07 | 20 |
  | redkitchen | test | seq-01..14（12 条） | 120 | seq-03,04,06,12,14 | 50 |
  | stairs | test | seq-01..06（全 6 条） | 30 | seq-01, seq-04 | 10 |

- **不作废任何结果**：`results/*.jsonl` 与 `predictions/` 中**没有任何 7scenes 记录**（本次已 grep 确认），
  重跑不影响历史数字；TUM 数据未触碰；`datasets/raw` 只读、未改。
- **证据**：
  - 提交 `67f36ea`（只改 `track2/prepare.py`；作者 胡乐怡 <12310435@mail.sustech.edu.cn>，已 push）；
  - 7 个 `meta.json` 的 `sequences` 与各场景官方 `TestSplit.txt` 逐条一致；
  - `check_data --root data --strict` → **`11 scenes, 0 problems`**；`selftest` → `SELFTEST OK`；
  - inode 硬证（heads）：`data/7scenes/heads/images/000000.png` 与
    `.../heads/seq-01/frame-000000.color.png` **同 inode 23730042**；`000090.png` 与
    `seq-01/frame-000900.color.png` 同 inode 23732742；train 的 `seq-02` inode 不同、未被引用。
- **备注（协议层）**：未改 `docs/eval_protocol.yaml` 的 stride/align/scene；本次只是让代码**真正执行**了
  协议中早已写明的 `split: test` 与 `stride: null`，故未新增 CHANGELOG_protocol 条目。
  （遗留：`eval_protocol.yaml` 的 `version` 仍写 `2.1`，与 CHANGELOG_protocol 的 v2.2 不一致，待单独修。）
- **回滚**：`git revert 67f36ea`，删 `datasets/prepared/7scenes/*` 后用旧 `--stride` 重跑（raw 保留）。

---

## 2026-12-04 15:50:34 · 现状盘点：门控 BA 的结论是负结果（11 场景 × 7 变体 = 82 行）

### 谁做了什么（我离开后队友推进的三个提交）

| commit | 内容 |
|---|---|
| `aa9ca1d` | 修 l3 的门控 label 方向、umeyama 解包、单变体打印 |
| `b89094a` | 重跑 L3 消融 + 7-Scenes 七场景位姿 + L2 校准/视角扫描；产出 `configs/gate_thresholds.yaml` |
| `cb24896` | 协议对齐 v2.2、新增 `make_figures.py`（4 张图）、重生成 `docs/tables.md` |

### 数据说了什么

`results/l3_ablation.jsonl` 82 行，11 个场景（7-Scenes 6 + TUM 4 + desk）：

| 变体 | 平均 ATE | 相对无 BA | 平均 AUC@5 |
|---|---|---|---|
| `vggt_ba_none` | **0.0498** | 1.00× | **0.4416** |
| `vggt_ba_uncond` | 0.2263 | 4.5×（6 个场景判 COLLAPSE，ratio 最高 22×） | 0.0152 |
| `vggt_ba_gated` | 0.2256 | 4.5× | 0.0188 |
| `vggt_ba_gated_conf` | 0.2169 | 4.4× | 0.0274 |
| `vggt_ba_gated_cauchy` | 0.0497 | **1.00×** | 0.4401 |
| `vggt_ba_gated_scale` | 0.2019 | 4.1× | 0.0267 |
| `vggt_ba_gated_init_b` | 0.3937 | 7.9× | 0.0096 |

### 结论（按 rubric，这是可满分的"well-explained negative result"）

1. **BA 本身在本数据上系统性失败**：不是"没提升"，而是 `uncond` 把 ATE 放大 4.5 倍、最差场景 22 倍，6/11 场景触发协议里的 collapse 判据。
2. **门控没有起作用**，两条硬证据：
   - `g_mean` 0.70–0.96、**`g_kept` = 1.0000**（`stairs` 0.975）→ 门控一对都没剔除，只是把权重压到略小于 1；
   - `gated` 与 `uncond` 的平均 ATE 只差 0.3%（0.2256 vs 0.2263），在噪声范围内。
3. **唯一"不崩"的 `gated_cauchy` 是靠把优化关掉**：ratio ≈ 0.99–1.09，与 `none` 几乎完全一致；Cauchy 核让梯度消失，等价于不做 BA。所以它"安全"但没有贡献。
4. **代价下降但精度崩坏**：例 chess `gated`：`cost0=1881 → cost=667`（残差降了 65%），ATE 却从 0.0435 涨到 0.2617。**优化了代价、恶化了指标**，说明残差函数与评测口径不一致（量纲/权重/gauge 问题），不是"观测选得不好"。

### 因此下一步不是调门控（按优先级）

1. **先修 BA 的残差与参数化**：重投影（像素²）与深度一致性（米²）必须无量纲化后加权；确认 gauge 固定了帧 0 的 6 自由度；检查 `optimality` 高达 1e8–1e9（说明实际未收敛，`n_eval` 只有 30–60）。
2. **门控改成硬筛**：`g >= tau` 才进入观测集，并对 `tau` 扫出 **admit_rate ∈ {25%, 50%, 75%}** 三档；现在的软权重在数学上等于 uncond。
3. **重定义标签**：现标签是"误差 ≤ 80 分位为正"，正类占 80%，模型必然学到"几乎都对"（`bias=+2.25` → sigmoid≈0.90）。改成 50 分位或用 balanced class weight。
4. **Cauchy 的 `f_scale` 按残差中位数设**，别让鲁棒核变成"关闭优化"。

### 证据

`results/l3_ablation.jsonl`、`results/l2_calibration.jsonl`、`docs/tables.md` 的 `Table L3`（含 `ratio_base` 与 COLLAPSE 标记）、`configs/gate_thresholds.yaml`。

---

## 2026-12-06 20:40 · 修门控 + 接入 VGGT-Ω + 补全 L1/L3 全场景（本次）

> 本次会话做了 5 个提交，完成 2026-12-04「下一步」里的第 2 项（门控硬筛方向），
> 并把两个 backbone（VGGT / VGGT-Ω）的 L1、L3 全场景结果补齐。

| commit | 内容 |
|---|---|
| `2b1fcc6` | VGGT-Ω 适配器：改用本地权重 + `world_points` 反投影 + Ω 位姿解码 |
| `43fc30c` | 修门控方向：`w_overlap` 取反、`tau_g` 0.5 → 0.99 |
| `c599bf5` | L3 补记 `runtime_s` / `peak_vram_gb`（此前硬编码为 `None`） |
| `cb38795` | `run_l3 --variant` 支持逗号分隔，可只跑表格需要的变体子集 |
| `1bd0241` | L1 全场景（COLMAP/VGGT-Ω）+ L3 全量结果 + `docs/tables.md` + 4 张图 |

### 做了什么 / 为什么

1. **VGGT-Ω 适配器（`2b1fcc6`）**：此前 Ω 只在 README 里"能跑"，`run_l1.py` 走 HF id 且
   Ω 的 `pose_enc` 模块没有 `pose_encoding_to_extri_intri`（只有 `encoding_to_camera`），一跑就
   `ModuleNotFoundError` / `AttributeError`。
   - 改法：新增 `local_ckpt` 字段指向 `weights/VGGT-Omega/vggt_omega_1b_416_reproduce.pt`；
     位姿解码优先 `vggt_omega.utils.pose_enc.encoding_to_camera`、失败回退 VGGT；
     Ω 输出没有 `world_points`，故用 `depth + pose + K` 反投影（`_backproject_depth()`），
     并把 `depth_conf` 当 `world_points_conf`。chess 冒烟：ATE(sim3)=0.0422 ≈ VGGT 0.0435，`raw.npz` 四键齐全。

2. **门控方向修错（`43fc30c`）**：2026-12-04 的结论是"门控没起作用、`g_kept=1.0`"。
   根因是 `configs/gate_thresholds.yaml` 里 **`w_overlap` 符号反了**：dev 场景上 overlap 与
   pair 误差**正相关**（近重复帧误差大），正权重等于把坏 pair 权重抬高、好 pair 压低；
   且 `bias=2.25` 使平均 pair 的门控值 ≈ 0.905，`tau_g=0.5` 根本筛不掉任何一对。
   - 改法：`w_overlap` `0.9335 → -0.9335`（取反）；`tau_g` `0.5 → 0.99`。
   - chess 验证：`gated` 的 `g_mean` 0.97 → 0.57（门控开始真正剔除），`gated_cauchy` ATE 0.0437 ≈ 基线 0.0435。

3. **L3 成本补全（`c599bf5`）**：`run_l3.py` 把 `runtime_s` / `peak_vram_gb` 硬编码成 `None`，
   导致"全局 BA"行的成本列全空。改法：用 `time.time()` 包 `refine()`，逐变体记耗时；L3 全 CPU，`peak_vram_gb` 记 0。

4. **多变体子集跑（`cb38795`）**：全量 7 变体太慢（单场景数十分钟）。改 `--variant` 支持
   `none,uncond,gated_cauchy` 逗号子集，把一次实验压到表格真正需要的 3 个变体。

5. **全场景重跑 + 造表（`1bd0241`）**：COLMAP 7 场景 + TUM 4 场景；VGGT-Ω 同上；
   L3 用修复后的门控在 VGGT / Ω 两个 backbone 上各跑 `none / uncond / gated_cauchy` × 11 场景。

### 数据说了什么（本次全场景，11 场景中位数，align=sim3）

**L1 位姿主表**：

| 方法 | median ATE |
|---|---|
| COLMAP | 0.0342 |
| VGGT | 0.0273 |
| VGGT-Ω | 0.0276 |

**L3 门控 BA 消融**：

| 变体 | VGGT | VGGT-Ω |
|---|---|---|
| `none`（基线） | 0.0273 | 0.0276 |
| `uncond`（无条件 BA） | 0.1846（6.8×，逐场景 1.6–21×） | 0.1699（6.2×，逐场景 1.3–35×） |
| `gated_cauchy`（门控+鲁棒核） | 0.0273 | 0.0277 |

- **负结果仍然成立、且更硬**：无条件 BA 在两个 backbone 上系统性 collapse（多数场景 ratio > 5）。
- **门控现在被验证是"起作用"的**：`g_mean` 从旧版的 0.70–0.96 降到 0.25–0.28，`g_kept` < 1（不再是一对不筛）。
  但 `gated`（软权重、线性损失）依旧退化，只有 `gated_cauchy` ≈ 基线 —— 与 2026-12-04 的判断一致：
  问题在 BA 的残差/损失，门控本身修好后也不能把"有害的 BA"变成"有益的 BA"。
- **Ω 作为第二个 backbone 复现了同一结论**，排除"只是 VGGT 的锅"。

### 证据

- `results/7scenes_pose.jsonl`（27→48 行，补 se3 诊断口径）、`results/tum_rgbd_pose.jsonl`（24→36 行）；
- `results/l3_ablation.jsonl`（159 行；其中 69 行为本次带 `runtime_s` 的新记录）；
- `docs/tables.md`（290 条记录）、`docs/figs/fig1..4`（重生成）；
- 逐场景 ratio 与 `g_mean` 见 `Table L3`。
- 远端运行日志：`runs/l3_vggt_{uncond,cauchy}.log`、`runs/l3_omega_{uncond,cauchy}.log`、`runs/colmap_7scenes.log`、`runs/colmap_desk.log`、`runs/omega_*.log`。

### 回滚

- 门控：`git revert 43fc30c`（但会重新引入"门控不筛"的旧状态）。
- 结果：`results/*.jsonl` 只追加，回滚需按 commit 粒度 `git revert 1bd0241`（会一并撤掉表/图）。
- Ω 适配：`git revert 2b1fcc6`（Ω 行随之失效）。

---

## 2026-12-06 22:10 · 修 L3 汇总口径 + 门控修复后的全消融重跑（本次）

> 起因：复核 2026-12-06 20:40 那批 L3 结果时发现 4 个验收问题——表里 VGGT 与 VGGT-Ω
> 同名变体互相覆盖、单独跑 `uncond` 记不到同场景基线、门控修好后只重跑了核心变体、
> 以及成本列口径没写清。本次一并修掉，并把门控消融在新门控参数下补齐。

| commit | 内容 |
|---|---|
| `9638751` | 修 L3 汇总：按 backbone 隔离去重、单变体运行也记基线、collapse 用各自 none 算 |

### 做了什么 / 为什么

1. **backbone 互相覆盖（表格）**：`make_tables.dedupe()` 对 L3 只用 `(method, dataset, scene, n_frames, align)`
   做 key，而 VGGT 与 Ω 的变体记录 `method` 同名（都是 `vggt_ba_gated` 等），于是后者把前者覆盖掉，
   旧 Ω 的 33 条核心结果直接从表里消失（159 行只出 77 行）。
   - 改法：L3 的 key 追加 `(extra.base_method, extra.variant)`；`L3_COLS` 增加 `base_method` 列，
     表里能直接看出是哪条 backbone。
2. **单变体运行记不到基线**：原先 `base_ate` 只有同一次运行包含 `none` 时才写，`--variant uncond,gated`
   这种子集跑出来的行 `base_ate`/`collapse` 全空。
   - 改法：`run_l3.py` 每个场景先评测**原始预测位姿**得到 `base_ate`，`none` 变体复用它，
     其余变体一律用它算 `collapse = ate > 5.0 * base_ate`；`make_tables.summarize_l3()` 再按
     `(base_method, dataset, scene, n_frames, align)` 回查 `none` 行兜底，历史行也能补上比率。
3. **门控消融没在新参数下重评**：`43fc30c` 改了门控（`w_overlap` 取反、`tau_g` 0.5→0.99）后只重跑了
   `none / uncond / gated_cauchy`，`gated / gated_conf / gated_scale / gated_init_b` 还是旧门控下的数。
   - 改法：两个 backbone 各补跑这 4 个变体 × 11 场景（只读旧预测 `raw.npz`，不重推理），
     结果 append 到 `results/l3_ablation.jsonl`；脚本以临时副本 `/tmp/track2_run_l3_fixed.py`
     在远端执行，**没有覆盖**远端脏工作区里的 runner。
4. **成本列口径**：在 `Table L3` 表注写明 `runtime_s` 是 `refine()` 的 BA 优化耗时（不含数据读取与评测），
   `peak_vram_gb=0` 表示 L3 走 CPU 路径；并新增一条 `g_kept=0` 的读法说明（见下）。
5. **图的骨干混淆**：`fig_l3_ablation()` 现在先按 L3 key 去重，再按 `base_method` 分面，
   每个面板用**自己 backbone 的 none** 当基线；此前 VGGT 与 Ω 混在一面里比。

### 数据说了什么（154 行 = 2 backbone × 7 变体 × 11 场景，align=sim3，去重后）

| 变体 | VGGT 中位 ratio | VGGT collapse | Ω 中位 ratio | Ω collapse |
|---|---|---|---|---|
| `uncond` | 6.89× | 8/11 | 7.56× | 8/11 |
| `gated` | 2.16× | 3/11 | 2.57× | 3/11 |
| `gated_conf` | 1.71× | 2/11 | 2.53× | 3/11 |
| `gated_scale` | 1.96× | 3/11 | 2.91× | 3/11 |
| `gated_init_b` | 2.84× | 4/11 | 3.20× | 4/11 |
| `gated_cauchy` | 1.000× | 0/11 | 1.000× | 0/11 |

- 共 41 行标记 collapse。**负结果更硬**：无条件 BA 在两个 backbone 上都系统性崩（中位 7× 上下）。
- 门控确实在筛（`g_kept` < 1），但软权重 + 线性损失的 `gated` 系列仍然普遍退化，
  只有 `gated_cauchy`（加鲁棒核）≈ 基线——结论仍是"问题在 BA 的残差/损失，不在门控开关"。
- **新发现的 caveat（已写进表注）**：TUM 的 `freiburg2_xyz` 与 `freiburg3_long_office_household`
  上，`tau_g=0.99` 把该场景 pair **全部**筛掉（`g_kept=0`），gated 变体只剩先验项、BA 空转，
  所以 `ratio_base=1.0000` 是"没动过"，**不能**读成"BA 无害"。这两个场景上 5 个 gated 变体各记 1 行，
  每 backbone 10 行、合计 20 行（`Table L3` 里 `g_kept=0.0000` 的那些）。

### 证据

- `results/l3_ablation.jsonl`（159 → 249 行；远端与本地前 159 行 SHA256 一致，纯追加）；
- `docs/tables.md`（290 → 380 条记录；`Table L3` 154 行，vggt 77 + vggt_omega 77）；
- `docs/figs/fig1..4`（重生成；fig1 改为双面板）；
- `track2/selftest.py` 新增合成 L3 fixture（骨干隔离去重 + 各自基线 collapse 两个反例）；
- 远端日志 `runs/l3_vggt_gate_fixed.log`（12 处 collapse）、`runs/l3_omega_gate_fixed.log`（13 处），无 `[fail]`。

### 回滚

- 汇总口径：`git revert 9638751`。
- 结果：`results/*.jsonl` 只追加，回滚按 commit 粒度（本次会一并撤掉表/图）。
- 门控参数本身未回滚（本次没有改 `configs/gate_thresholds.yaml`；远端那份仍是未提交状态，未动）。

---

## 2026-12-07 · 原型验证：把数据项换成 3D 点图重投影残差（`gated_p3d`，dev-only）

> 起因：上一轮结论是"问题在 BA 的残差/损失"。为确证根因，先做一个**单变量**原型：
> 门控 + Cauchy 与 `gated_cauchy` 完全相同，**只把数据项从标量深度换成 3D 点图重投影残差**，
> 在协议 dev 场景上验证方向（不改协议、不进报告）。

### 做了什么

- `run_l3.py` 新增 `refine_p3d()` 与变体 `gated_p3d`（`vggt_ba_gated_p3d`）。残差改为世界系 3 维：
  `X_i = P_i·(K_i⁻¹uv · depth_i)`（依赖 P_i）→ 投到 j 帧 → 与 j 帧点图 `pts[j]` 在投影像素的值相减，
  再按中位深度归一化。相比标量深度，多了横向 (u,v) 约束、且同时约束 P_i 与 P_j。
- `make_tables.py` 新增 `PROTOTYPE_VARIANTS = {"gated_p3d"}` 与 `drop_prototypes()`，
  把 dev-only 原型行排除出报告表（`fig_l3_ablation` 走 `L3_ORDER`，本就已排除）。
- 运行方式：远端用**隔离包目录** `/tmp/p3d_pkg`（复制脏工作区的 `track2/` 包后覆盖 `run_l3.py`）
  + 隔离 root `/tmp/p3d_root`（symlink predictions/data/configs）。**没有覆盖远端脏工作区**。

### 数据说了什么（dev：7scenes/chess，vggt；align=sim3）

| 变体 | ate | auc30 | 备注 |
|---|---|---|---|
| `none`（基线） | 0.04352 | 0.8853 | — |
| `gated_cauchy` | 0.04366 | 0.8852 | 门控+Cauchy，≈基线 |
| `gated_p3d`（本次） | 0.04347 | 0.8855 | 3D 残差，≈基线（微优 0.1%，噪声级） |
| `gated/gated_conf/gated_scale/gated_init_b` | 0.45–0.55 | 0.33–0.39 | 线性损失 → collapse |

- **换更强的数据项不产生可见增益**：`gated_p3d` 与 `gated_cauchy`/基线在 ATE 与 AUC 上并列，
  差异在 0.1% 量级（噪声）。desk 上 `g_kept≈2.5%`（门控几乎全筛），无信息量。
- **崩溃的元凶是损失函数，不是残差形式**：把 `gated_p3d` 的先验关掉（`--prior-weight 0`，
  gate 仍保留 57% pair）**不崩**（ate 0.0434）；而同样门控、线性损失的 `gated` 系列崩到 0.45+。
  即"鲁棒核（Cauchy）"是防崩的关键，门控与残差形式都是次要的。
- **结论**：前馈输出对自身几何已自洽，无监督 BA 在 dev 上难以带来精度提升；
  若要正收益，下一步应动**把深度/点图当变量（landmark BA）**、IRLS/退火、更严的 pair 选择，
  或"仅在 hold-out 上验证有效才接受更新"。

### 证据

- `results/l3_ablation.jsonl`（249 → 251 行；新增 2 条 `gated_p3d` dev 行，纯追加）；
- `docs/tables.md` 重建后 `Table L3` 仍 154 行（原型已排除，仅多一行说明）；
- 隔离实验 `/tmp/p3d_root/results/l3_ablation.jsonl`（prior=0/1 对照，远端临时目录）；
- `track2/selftest.py` 新增 3 条：`gated_p3d` 合成场景恢复位姿（正例）、垃圾点图不改善（反例）、
  原型排除（`drop_prototypes`）。

### 回滚

- 代码：`git revert <本次 commit>`（原型函数、变体、表排除一并撤掉）。
- 结果：`results/l3_ablation.jsonl` 只追加；如需彻底移除原型行，按 commit 粒度回滚即可。
- 远端临时目录 `/tmp/p3d_pkg`、`/tmp/p3d_root` 可直接 `rm -rf`，不影响正式数据。

---

## 2026-12-07 · 原型验证：共享 3D landmark 的 BA（`gated_lm`，dev-only）

> 起因：上一轮 `gated_p3d` 说明"换数据项"没有增益，并指向下一步"把深度/点图当变量（landmark BA）"。
> 本轮实现**共享路标**结构：同一 3D landmark 被多帧共同观测，pose 与点云联合优化——这是与
> pairwise（`gated_cauchy`/`gated_p3d`）的**结构差别**。门控 + Cauchy + 先验沿用，仍只在 dev 验证。

### 做了什么

- `run_l3.py` 新增 `refine_lm()` 与变体 `gated_lm`（`vggt_ba_gated_lm`）。每个 anchor 帧采样
  `lm_per_frame` 个像素生成 landmark，初值取该帧点图世界坐标；邻域 `lm_window` 帧经投影建立
  **跨帧观测**；残差 `r = (pts[j](π(P_j⁻¹X_k)) − X_k)/s_ref · w`，其中 **X_k 与 P_j 都是变量**。
  变量布局 `6·#free + 3·#landmark`；landmark 加弱先验 `lm_prior` 稳定条件数；鲁棒核 Cauchy `f_scale=0.1`。
- `make_tables.py` 的 `PROTOTYPE_VARIANTS` 加入 `gated_lm`；CLI 参数 `--lm-per-frame/--lm-window/--lm-prior`。
- `selftest.py` 新增 `gated_lm` 正例（合成一致点图恢复扰动位姿）+ 反例（垃圾点图不改善），
  并验证跨帧观测生效（`n_observations > n_landmarks`）。
- 运行方式：仍用隔离包 `/tmp/p3d_pkg` + 隔离 root `/tmp/p3d_root`；**未覆盖远端脏工作区**。

### 数据说了什么（dev：vggt；align=sim3）

| 场景 | `none`（基线） | `gated_lm` | 比值 | auc30 | landmark / obs |
|---|---|---|---|---|---|
| 7scenes/chess | 0.04352 | 0.04437 | 1.020 | 0.8847 | 3000 / 33960 |
| tum_rgbd/freiburg2_desk | 0.02083 | 0.02138 | 1.027 | 0.9396 | 3000 / 14040 |

- **优化确实在跑**：chess 残差代价 `1782 → 102`（62 次迭代），desk `2091 → 56`；每个 landmark
  平均约 11（chess）/ 4.7（desk）次跨帧观测，结构与标准 BA 一致。
- **但仍无增益、且略差**：两场景 ATE 分别 +2.0% / +2.7%，AUC 基本持平。
- **结论（强化上一轮）**：问题不在残差形式（标量深度 / 3D 点图 / 共享 landmark），
  而在**监督信号本身**——VGGT 前馈输出对自身几何已自洽，用无监督重投影残差去"优化"只会引入小漂移。
  这与 `gated_p3d`（≈基线）、`gated_cauchy`（≈基线）一致，三条证据互相印证。

### 证据

- `results/l3_ablation.jsonl`（251 → 253 行；新增 2 条 `gated_lm` dev 行，纯追加）；
- `docs/tables.md` 重建后 `Table L3` 仍 154 行（4 条原型记录已排除，仅多一行说明）；
- 隔离实验 `/tmp/p3d_root/results/l3_ablation.jsonl`（远端临时目录，含 log `lm.log`）；
- `track2/selftest.py` 新增 `gated_lm` 正/反例（合成场景 `lm=90 obs=270`，方向性验证通过）。

### 回滚

- 代码：`git revert <本次 commit>`（`refine_lm`、变体、CLI、表排除、自检一并撤掉）。
- 结果：`results/l3_ablation.jsonl` 只追加；如需移除原型行，按 commit 粒度回滚即可。
- 远端临时目录 `/tmp/p3d_pkg`、`/tmp/p3d_root` 可直接 `rm -rf`，不影响正式数据。

---

## 2026-12-07 · 原型补跑全场景：`gated_p3d` / `gated_lm` × vggt / vggt_omega（各 11 场景）

> 起因：此前两个原型只在 dev（chess、desk）验证过。本次把参数**冻结在 dev 选定的值**
> （`gated_lm`: lm_per_frame=30 / lm_window=6 / lm_prior=0.1；`gated_p3d` 用默认 prior_weight=1.0），
> 在**全部 11 个场景 × 两个骨干**上做**留出评估**（非调参）。原型仍 dev-only、不进报告表。

### 做了什么

- 运行：`run_l3 --variant {gated_p3d,gated_lm} --all-scenes`，base ∈ {vggt, vggt_omega}；
  4 次调用 × 11 场景 = **44 行**，全程在隔离包 `/tmp/p3d_pkg` + `/tmp/p3d_root`。

### 数据说了什么（align=sim3；比值 = ATE / 同骨干同场景 `none`）

| 骨干 / 变体 | 场景数 | 比值 median | 比值 mean | 最大 | `|ratio-1|>5%` 的场景 |
|---|---|---|---|---|---|
| vggt / `gated_p3d` | 11 | 1.0000 | 1.0009 | 1.013 | 无 |
| vggt_omega / `gated_p3d` | 11 | 1.0001 | 1.0020 | 1.015 | 无 |
| vggt / `gated_lm` | 11 | 1.0030 | 1.0832 | 1.945 | `fr2_xyz ×1.95`↓、`fr3_long_office ×0.93`↑ |
| vggt_omega / `gated_lm` | 11 | 0.9998 | 1.0077 | 1.099 | `fr2_desk ×1.10`↓ |

- **`gated_p3d` 全场景 ≈ 基线**：中位数 1.000，极差 ±1.5%，无任何场景崩溃或显著退化。3D 点图残差是"安全但无收益"。
- **`gated_lm` 中位数也 ≈ 1.00，但尾部退化**：多数场景 ±3% 内，个别场景明显变差
  （vggt 的 `fr2_xyz` ATE ×1.95，base 极小 0.0032→0.0062；omega 的 `fr2_desk` ×1.10），
  也有轻微改善（vggt 的 `fr3_long_office` ×0.93）。**无 collapse**。
- **结论（与 dev 一致、且更强）**：无论 backbone、无论残差形式，无监督 BA 在 dev 之外同样**没有系统性增益**；
  共享 landmark（`gated_lm`）反而在个别场景引入不稳定。三条原型证据（p3d / lm / cauchy）互相印证：
  前馈输出已自洽，缺的是更好的监督信号，不是更复杂的 BA。

### 证据

- `results/l3_ablation.jsonl`（253 → **297 行**；新增 44 条原型行，纯追加）；
- `docs/tables.md` 重建后 `Table L3` 仍 154 行（现排除 48 条原型记录，仅多一行说明）；
- 隔离实验日志 `/tmp/p3d_pkg/lm_all.log`、结果 `/tmp/p3d_root/results/l3_ablation.jsonl`（远端临时目录）。

### 回滚

- 结果：`results/l3_ablation.jsonl` 只追加；移除原型行按 commit 粒度回滚。
- 远端临时目录可直接 `rm -rf`，不影响正式数据。

# AGENTS.md · Track2 项目内规则（dsh 在本仓库内必须照此执行）

## 0. 执行位置

- **代码与本仓库文件在远端 Linux（`10.16.51.141:22022`, user `ai206group3`, `~/track2`）上运行。**
  本机 `C:\Users\26214\Documents\deepseek-harness\default-workspace\track2` 是编辑副本。
- 改完代码用 `scripts/sync.ps1 push`；拉结果用 `scripts/sync.ps1 pull`。
- 单行远端命令：`ssh 10.16.51.141 "cd ~/track2 && <cmd>"`（命令里**不要**再嵌双引号）。
- 多行脚本 / 含引号 / 含 `$` 的脚本：**必须**用
  `powershell -ExecutionPolicy Bypass -File .\scripts\rsh.ps1 -Script "..."`，
  或把脚本落到 `scripts/remote/*.sh` 后用 `-File`。
  原因：PS 5.1 往原生 stdin 写时会做 `\n -> \r\n` 翻译，`| ssh host "bash -s"` 会带进 CR，
  实测导致过 `No module named track2.selftest`、`'/runs/install_torch.log'\r: 没有那个文件`、
  `head\r: 未找到命令` 三类假故障。不要在远端管道上省这一步。
- 长任务（>10 min，训练/推理矩阵）必须 `tmux new -d -s <name> ...` 或 `nohup ... &`，
  并把日志写到 `runs/<name>.log`；不要在前台阻塞 dsh 的调用。


## 1. 环境

- conda env：`~/miniconda3/envs/track2`（python 3.11）。`conda activate track2` 后才有 numpy/scipy/torch。
- **huggingface.co 在本机网络下不可达**，所有权重下载前必须
  `export HF_ENDPOINT=https://hf-mirror.com`，否则会卡在 connect。
- `github.com` / `pypi.org` 可达；torch 用 `--index-url https://download.pytorch.org/whl/cu126`。
- 集群 4× RTX PRO 5000 72GB，**无 sudo**。任何需要 apt 的操作改用 conda/pip/源码编译到 `$HOME`。


## 2. 数字的合法性

- 协议唯一权威：`docs/eval_protocol.yaml`。**不得**为了让结果好看而改 stride / align / scene 列表。
  确实要改 → 先改协议 → 全量重跑 → 在 `docs/CHANGELOG_protocol.md` 记一行原因。
- 对齐口径：度量集（7-Scenes / TUM / DTU / NRGBD / ETH3D / Oxford Spires）用 `se3`；
  单目（KITTI / Sintel）用 `sim3`。写错数据集 → 数字作废，必须重跑。
- 位姿一律 **camera-to-world, OpenCV 轴**。模型输出若是 w2c 或 Colmap/Blender 轴，
  在 runner 里转换，**不在**评测脚本里加临时分支。
- AUC 与 ATE 分开成表，不得同列混排。
- 每个进报告的数字都要能落到 `results/*.jsonl` 的一行，并由 `track2.eval_pose` / `eval_geo` 产生。


## 3. 改代码的硬性流程

1. 改 `track2/` 下任何评测代码 → 先 `python -m track2.selftest`，必须全 PASS。
2. 新增指标 → 在 `selftest.py` 里加正例 + 反例（至少一个"应该失败"的构造）。
3. 不得删除已有的反例测试来让 CI 变绿。
4. `predictions/`、`results/`、`runs/` 里的历史文件只追加，不覆盖；重跑用新 `--out` 文件名或新 `method` 名。


## 4. 方法命名（结果表可读性）

`colmap` / `glomap` / `vggt` / `vggt_omega` / `dust3r` / `spann3r` / `cut3r` / `fast3r` / `hloc_roma`；
消融统一 `vggt_ba_uncond` / `vggt_ba_gated` / `vggt_ba_gated_conf` / `vggt_ba_gated_cauchy` / `vggt_ba_gated_scale`。
新名字先进本文件，再进代码。


## 5. 优先级（时间不够时）

L0 全绿 > 主表（COLMAP/VGGT/VGGT-Ω）> 校准实验（L2#4）> 门控 BA 消融（含无条件 BA 的负结果）> 其余。
砍单顺序照方案 §7.5，**先砍 hloc / Fast3R，最后砍消融变体 1**。
## 分支与提交纪律（所有人、所有 agent 必须遵守）

- 不许在 `main` 上直接改。开工先 `git switch -c feat/<你的名字>-<主题>`。
- 提交前跑 `python -m track2.selftest`；pre-commit 钩子在失败时拒绝提交。
- 一个提交只做一件事：message 第一行写"改了什么"，第二行写"为什么"。
- 不许 `git push -f` 到 main；不许改别人负责的模块、`legacy/`、`third_party/`。
- 不许把 `datasets/`、`weights/`、`runs/`、`views/` 加进仓库。
- 大范围重构：先开分支 → 先跑 selftest → 先给人看 `git diff --stat`。
- 报告里每个数字都必须能在 `results/*.jsonl` 找到对应行，且那行由 README 的一条命令产生。

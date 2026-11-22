# RUNBOOK · 用 dsh 跑 Track2 这件事

本文件写给"下一个接手的人/下一个会话的 agent"。所有命令都在本机
`C:\Users\26214\Documents\deepseek-harness\default-workspace\track2` 下执行，
除了标注「远端」的那些。

## 0. 拓扑

```
本机 Windows (dsh)  ── ssh ──>  10.16.51.141:22022  ai206group3@ai-gpu-4rtxpro5000
   track2/  (编辑副本)              ~/track2/  (执行副本, conda env: track2)
   VSCode Remote-SSH  ──────────>  同一条 SSH 目标（与 dsh 互不干扰，隧道不可共享）
```

- 代码：本机改 → `sync.ps1 push` → 远端跑。
- 结果：远端 `results/*.jsonl` → `sync.ps1 pull` → 本机出表出图。
- 数据：只存在远端 `~/track2/data/`（3.6T 盘，别往本机拉）。

## 1. 三条常用命令

```powershell
# 推送代码（排除 data/results/predictions/runs）
powershell -ExecutionPolicy Bypass -File .\scripts\sync.ps1 push

# 拉回结果与表
powershell -ExecutionPolicy Bypass -File .\scripts\sync.ps1 pull

# 在远端跑任意脚本（多行/带引号一律用这个，别用 `| ssh host "bash -s"`）
powershell -ExecutionPolicy Bypass -File .\scripts\rsh.ps1 -Script @'
cd ~/track2 && ~/miniconda3/envs/track2/bin/python -m track2.selftest
'@
```

## 2. 远端长任务模板（训练/推理矩阵）

```bash
# 远端
cd ~/track2
tmux new -d -s l1-vggt "cd ~/track2 && export HF_ENDPOINT=https://hf-mirror.com && \
  ~/miniconda3/envs/track2/bin/python -m track2.run_l1 --config configs/l1_main.yaml \
  2>&1 | tee runs/l1-vggt.log"
tmux ls; tail -f runs/l1-vggt.log
```

用 `tmux`/`nohup` 的原因：dsh 的一次工具调用有超时，长任务必须脱手；日志落 `runs/`，
`sync.ps1 pull` 会一起拉回来。

## 3. 里程碑的"过关动作"

M1（三人同场景数字一致）唯一验收方式：三个人各自在自己机器上跑

```bash
python -m track2.selftest                                   # 指标代码一致
python -m track2.check_data --root data --strict            # 数据口径一致
python -m track2.eval_pose --pred <同一个 pred.npy> --gt <同一个 gt.npy> --align se3 \
    --method parity --dataset 7scenes --scene fire --out results/parity.jsonl
```

三个人 `parity.jsonl` 里 `ate/auc5/auc15/auc30` 必须**逐位相同**（同一份 numpy 代码、
同一份输入）。差异只可能来自：numpy 版本（用同一个 env 镜像）、BLAS 线程数
（`OMP_NUM_THREADS=1` 写进 `run_all.sh` 更稳）、或读错文件。

## 4. 环境事实（已验证）

| 项 | 值 |
|---|---|
| GPU | 4× RTX PRO 5000 72GB（Blackwell），driver 595.99.02，`torch.cuda.device_count()==4` |
| Python | conda env `track2` = 3.11 + numpy/scipy/pyyaml/evo 1.38.1/matplotlib 3.11 |
| PyTorch | **2.14.1+cu126**（torchvision 0.29.1+cu126，triton 3.8.0），`--index-url https://download.pytorch.org/whl/cu126` |
| 权重下载 | **`huggingface.co` 不可达，必须 `export HF_ENDPOINT=https://hf-mirror.com`**；`facebook/VGGT-1B/resolve/main/model.pt` 经镜像返回 302，可直接下 |
| 代码 | `facebookresearch/vggt`、`facebookresearch/vggt-omega` 均可 `git clone`（github 200） |
| 其它网 | github.com / pypi.org / download.pytorch.org 均可达 |
| 权限 | 无 sudo；一切装到 `$HOME`（conda / pip --user） |
| 磁盘 | `/` 3.6T，已用 1.4T |

## 5. 进度（2026-11-15 更新）

已落地（自检全 PASS 才往下走）：

| 模块 | 状态 | 备注 |
|---|---|---|
| `track2/eval_pose.py` | ✅ | 新增 `--pred-ids`：只比注册上的帧（COLMAP 丢帧必需），selftest 有正反例 |
| `track2/eval_geo.py` | ✅ | DTU 协议 |
| `track2/selftest.py` | ✅ 15/15 PASS | 含 evo 交叉验证、sim3 尺度回捞、ids 错位反例 |
| `track2/prepare.py` | ✅ | `7scenes / tum_rgbd / kitti_odom / dtu`，`--dry-run` 先看首末位姿再落盘 |
| `track2/run_l1.py` | ✅ | 方法注册表；`colmap`=pycolmap 全流程已通；`vggt / vggt_omega` 已接，等权重 |
| `track2/run_l2.py` | ✅ | viewcount / frameorder / calibration 三个子实验 |
| `track2/run_l3.py` | ✅ | 7 个变体 + 稀疏 Jacobian + collapse 判定；GT 不进优化器 |
| `docs/eval_protocol.yaml` | ✅ v2 | 尺度策略改成「按方法定」，见 `docs/CHANGELOG_protocol.md` |

远端已就位：pycolmap 4.2.1、TUM-RGBD 三条序列（stride 10：80 / 367 / 259 帧）、`check_data` 全绿。

还没做：

1. **VGGT 权重与代码**：github 克隆只有 ~15 KB/s，`~/third_party/vggt` 还在下；HF 镜像权重未开始。
2. `glomap`（`conda install -c conda-forge glomap`）、`dust3r / spann3r / cut3r / fast3r` 适配器。
3. 7-Scenes：微软官方下载链接已失效（返回 `File does not exists in Dms`），需换镜像。
4. DTU `SampleSet.zip` 6.9 GB 在下载中；GT 点云 + `cal18` 待接。
5. `configs/gate_thresholds.yaml` 只能由 `run_l2 --exp calibration` 在 dev 场景产出，现在缺 `.raw.npz` 输入。
6. M1 三人复现验收（`selftest` + `check_data --strict` + 同一 pred/gt 的 `eval_pose` 逐位一致）。

### 常用命令

```bash
export PYTHONPATH=$HOME/track2 OMP_NUM_THREADS=1
python -m track2.selftest
python -m track2.check_data --root data --strict
python -m track2.prepare --dataset tum_rgbd --raw data/_raw/tum_rgbd --stride 10 --dry-run
python -m track2.run_l1 --config configs/l1_main.yaml --method colmap --dataset tum_rgbd --scene rgbd_dataset_freiburg1_xyz
python -m track2.run_l2 --exp viewcount --config configs/l2_viewcount.yaml --methods colmap
python -m track2.run_l3  --base vggt --variant all --all-scenes
python -m track2.make_tables --results results --out docs/tables.md --latex
```

## 6. 防坑清单（都踩过）

- **别用 `| ssh host "bash -s"`**：PS 5.1 会把 `\n` 翻成 `\r\n`，报错长得像"文件不存在"。
- **别在 `ssh "..."` 里嵌双引号**：远端 bash 会 `寻找匹配的 '"' 时遇到了未预期的 EOF`。单行用双引号、复杂用 `rsh.ps1`。
- `scp -r local track2 host:~/` 会产生 `~/track2/track2`，所以 `sync.ps1` 走 tar 文件 + `--strip-components=1`。
- `tar | ssh tar` 在 PS 5.1 下必然损坏（二进制管道被当字符串），必须"本地打包→scp→远端解包"。
- `-ExecutionPolicy Bypass` 必须带，否则 `.ps1` 直接被拒绝加载。
## 7. GPU 验收（2026-11-15 修正，比 §3 更要紧）

**`torch.cuda.is_available()` 返回 True 不代表能用。** 本机 GPU 是 Blackwell（compute capability 12.0 / sm_120），
原环境装的 `torch 2.14.1+cu126` 的 `arch_list` 只到 `sm_90`，于是：

```
torch.cuda.is_available() -> True          # 假安全感
torch.cuda.device_count() -> 4             # 也没有用
任何 kernel 调用 -> CUDA error: no kernel image is available for execution on the device
```

**必须装的版本**：`torch==2.14.1+cu130` + `torchvision==0.29.1+cu130`
（cu130 的 arch_list = `sm_75 sm_80 sm_86 sm_90 sm_100 sm_120`）。

```bash
~/miniconda3/envs/track2/bin/python -m pip install \
  --index-url https://download.pytorch.org/whl/cu130 --force-reinstall \
  "torch==2.14.1+cu130" torchvision
```

坑：`pip install torch==2.14.1` 会**静默不动**——PEP 440 里 `==2.14.1` 匹配 `2.14.1+cu126`
（本地版本段被忽略），所以它认为"已满足"。必须写全 `==2.14.1+cu130` 并 `--force-reinstall`。

**验收脚本**（不要只看 is_available）：

```bash
python -c "
import torch
print(torch.__version__, torch.cuda.get_arch_list())
a = torch.randn(4096,4096, device='cuda:0'); (a@a).sum().item()
print('fp32 ok')
(a.bfloat16()@a.bfloat16()).sum().item(); print('bf16 ok')"
```

期望看到 `sm_120` 出现在 arch_list 里，且两行 ok 都打出来。
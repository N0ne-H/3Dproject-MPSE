# Track2 · Multi-view Pose & Structure Estimation（工程骨架）

配套方案：`Track2_前沿调研与复现方案.md`。本仓库只放**可执行的东西**：固定协议、评测脚本、实验配置、结果表。

当前状态（dsh 维护）：**L0 已落地可自测**；L1 各方法的 runner 待接；L2/L3 的配置与指标口径已冻结。

```
track2/
├── docs/eval_protocol.yaml     # 唯一权威：split / 对齐口径 / 结果字段
├── track2/                     # 可 import 的评测库
│   ├── eval_pose.py            # ATE / RPE / 相对位姿 AUC（SE3 / Sim3）
│   ├── eval_geo.py             # DTU 口径 accuracy / completeness
│   ├── make_tables.py          # results/*.jsonl -> markdown + LaTeX
│   └── selftest.py             # 改完代码先跑这个，全绿才可信
├── configs/                    # 每个实验一份 yaml
├── scripts/
│   ├── run_all.sh              # 远端一键跑矩阵
│   └── sync.ps1                # 本机 <-> 远端 代码同步
├── predictions/                # 各方法输出（git 忽略）：{method}/{dataset}/{scene}.npy
└── results/                    # 唯一结果源：*.jsonl
```

## 数据契约（最重要的一条）

任何方法只负责产出两样东西，评测与画图全部由本仓库统一完成：

```
predictions/{method}/{dataset}/{scene}.npy     # (N,4,4) float64, camera-to-world, OpenCV 轴
predictions/{method}/{dataset}/{scene}.meta.json  # {"runtime_s":..,"peak_vram_gb":..,"n_frames":..}
```

`N` 必须与 GT 帧序**严格一一对应**（同一 stride、同一排序）。位姿统一 c2w，转置错一个全部数字作废——所以 `eval_pose.py` 的 selftest 里有 scale/旋转/相似变换三组反例。

## 快速开始（远端）

```bash
cd ~/track2
conda activate track2
python -m track2.selftest                      # 1) 指标代码自检
python -m track2.eval_pose --pred predictions/vggt/7scenes/fire.npy \
    --gt data/7scenes/fire/gt_poses.npy --align se3 \
    --method vggt --dataset 7scenes --scene fire --out results/main_pose.jsonl
python -m track2.make_tables --results results --out docs/tables.md
```

## 三条不许破的规矩

1. **对齐口径按数据集固定**：度量集 SE(3)，单目集 Sim(3)。混用 = 数字作废。
2. **dev/test 分离**：门控阈值只在 `dev_scenes` 上选，主表只出现 `report_scenes`。
3. **任何进入报告的数字都必须能落到 `results/*.jsonl` 的一行**，且那行由上面两条命令产生。
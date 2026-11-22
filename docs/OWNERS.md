# 文件所有权（谁改哪一块）

> 规则：**一个文件只有一个所有者，别人只读。** 需要改别人的文件，先在群里说，由所有者改。
> `AGENTS.md` 里已写明这条纪律，队友的 agent 也会读到。

## 一、按人划分

| 路径 | 所有者 | 说明 |
|---|---|---|
| `configs/`（全部 yaml） | **组长** | 参数唯一来源；`l2_calibration.yaml` / `l3_ablation.yaml` / `gate_thresholds.yaml` 尤其只能组长动 |
| `docs/eval_protocol.yaml`、`docs/CHANGELOG_protocol.md` | **组长** | 评测口径，改一次 = 之前所有数字作废 |
| `manifests/`（帧列表 / split / alias） | **组长** | 口径的一部分 |
| `track2/run_l2.py`（校准 / 帧序 / 视角数） | **组长** | 产出门控权重的唯一入口 |
| `track2/run_l3.py`（门控 BA + 7 变体消融） | **组长** | Arm 4/5/6 的实现 |
| `track2/make_tables.py`、`docs/tables.md` | **组长** | 出表，报告直接引用 |
| `track2/eval_pose.py`、`track2/selftest.py` | **组长**（口径代码） | 任何人要改先打招呼 |
| `track2/prepare.py`、`track2/check_data.py`、`track2/eval_geo.py` | **队友 A** | 数据准备 / 校验 / 几何指标 |
| `track2/run_l1.py`、`track2/export_view.py`、`track2/compare_clouds.py` | **队友 B** | 方法矩阵 / 可视化导出 / 点云对比 |
| `legacy/nantou_colmap_20261117_*` | **队友 A**（只读归档） | 历史脚本与 summary，永不修改 |
| `third_party/` | **队友 B**（谁 clone 谁负责） | 不修改，要改就抽到 track2/ |

## 二、只读区（任何人不得写入）

| 路径 | 理由 |
|---|---|
| `results/*.jsonl` | 唯一结果源，只能由评测脚本追加 |
| `datasets/raw/` | 原始数据，入库后只读 |
| `legacy/`、`third_party/` | 归档与上游代码 |

## 三、共享可写区（写之前打招呼）

| 路径 | 约定 |
|---|---|
| `runs/` | 各自实验目录，用 `--tag <代号>` 区分，不覆盖别人 |
| `cache/` | 推理中间产物，谁生成谁负责清理 |
| `docs/figs/` | 文件名带来源（`F09_gate_auc.png`），不覆盖 |

## 四、我的私有区

`docs/lead/` —— 组长的待办与设计笔记，别人不需要看，也不会被引用进报告。

## 五、目录归属（谁用哪个 work/）

| 工作区 | 使用者 | 说明 |
|---|---|---|
| `work/A/track2` | **组长** | 组长的开发区：`run_l2.py` / `run_l3.py` / `make_tables.py` / `configs/` |
| `work/B/track2` | 队友 1（前馈与成本） | `run_l1.py` / `export_view.py` / `compare_clouds.py` |
| `work/C/track2` | 队友 2（数据与几何） | `prepare.py` / `check_data.py` / `eval_geo.py` |
| `track2/` | 组长 | **集成区**：只做 fetch / merge / push，不写代码 |

每个 clone 里都要设自己的 git 身份（`git config --local user.name`），
这决定报告贡献声明和 git 历史里的作者，直接影响个人分 κ。

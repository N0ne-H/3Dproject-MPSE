set -uo pipefail
D=/data/AI206/ai206group3
W=$D/work/C/track2
R=$D/track2
cd "$W" || exit 1

echo "##### 1. 身份 + 分支 #####"
git config --local user.name  "黄贺鸣"
git config --local user.email "12511303@mail.sustech.edu.cn"
git switch main >/dev/null 2>&1 || true
git pull --ff-only -q 2>/dev/null || true
git switch -c feat/lead-l3-gate 2>/dev/null || git switch feat/lead-l3-gate
echo "  branch=$(git rev-parse --abbrev-ref HEAD)  user=$(git config user.name)"
ls -l data .cache

echo; echo "##### 2. 建我的私有区 #####"
mkdir -p docs/lead docs/ops

cat > docs/OWNERS.md <<'EOF'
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
EOF

cat > docs/lead/TODO.md <<'EOF'
# 组长待办（私有）

## 本周（D1–D2）
- [ ] 修 VGGT-Ω 权重（只有 blob，snapshot 不完整）→ 交给 B，但我要验收
- [ ] 跑 `run_l2 --exp calibration` 产出 `configs/gate_thresholds.yaml`
      （**现在缺这个文件 = 门控全关，variant 2–6 全部退化成 variant 1**）
- [ ] 7-Scenes prepare（`seq-XX/frame-*.color.png` 结构 + TrainSplit/TestSplit 定 split）
- [ ] A1 COLMAP 在 TUM 四条序列上跑一遍，把失败 run 也写进 jsonl

## 本周（D3–D5）
- [ ] `run_l3` 跑出 variant 0 vs 1（无 BA vs 无条件 BA），确认有没有 collapse
- [ ] 若有 collapse → 这就是 Arm 6 的证据链起点
- [ ] 若没有 → 改写 E 的叙述为"前馈位姿已自洽"的负结果

## 报告相关
- [ ] 8 图 6 表的进度对齐（见 docs/tables.md）
- [ ] 贡献声明初稿（决定个人分 κ）
EOF

cat > docs/ops/README.md <<'EOF'
# 运维脚本留档

这些是 2026-11-22 目录迁移时用的一次性脚本，留作审计与回滚参考，**日常不需要运行**。

| 文件 | 作用 |
|---|---|
| `migrate.sh` | git init + baseline commit → 数据/权重搬到 `/data` → symlink → 二次 commit |
| `fixup.sh` | 修 `data/_raw` 链接、清掉误入 git 的 `.venv/db/ply`、建 bare origin 与三个 clone |
| `fixup2.sh` | 重写 pre-commit 钩子、写 AGENTS.md 纪律、分发到三个 clone |
| `_premigration_tree.txt` | 迁移前的两层目录树快照（回滚时对照用） |

迁移产生的日志（`migration.log` / `fixup.log`）留在 `/data/AI206/ai206group3/`，不进 git（`*.log` 已忽略）。
EOF

cat > configs/gate_thresholds.yaml.template <<'EOF'
# 门控权重表（模板 —— 不要把本文件改名为 gate_thresholds.yaml 手填数字）
#
# 正式文件必须由 L2 校准在 **dev 场景**上拟合产出：
#   python -m track2.run_l2 --exp calibration --config configs/l2_calibration.yaml
# dev 场景 = tum_rgbd/rgbd_dataset_freiburg2_desk（configs/l2_calibration.yaml 里写死）
#
# 背景：track2/run_l3.py 的 load_gate() 在文件缺失时返回 {"enabled": False}，
# 于是 gate_values() 恒返回 1.0 —— 也就是说：
#   缺这个文件 ⇒ variant 2~6（gated / gated_conf / gated_cauchy / gated_scale / init_b）
#                 全部退化成 variant 1（无条件 BA）。
# 所以做 Arm 6 之前，必须先把这一步跑出来，否则"门控"根本没生效。
#
# 需要的字段（fit_gate 的产物）：

enabled: true                    # 由 load_gate 自动判定，取决于下面六个字段是否齐全
w_overlap: 0.0                   # 三个权重（logistic 回归系数，方向由数据定，不要手调符号）
w_parallax: 0.0
w_rotation: 0.0
mu_overlap: 0.0                  # 标准化用的均值
mu_parallax: 0.0
mu_rotation: 0.0
sd_overlap: 1.0                  # 标准化用的标准差
sd_parallax: 1.0
sd_rotation: 1.0
tau_g: 0.5                       # 硬门控阈值：g >= tau_g 才准入
bias: 0.0
calibration_split: {"dataset": "tum_rgbd", "scene": "rgbd_dataset_freiburg2_desk", "is_dev": true}
EOF

echo; echo "##### 3. 归档 /data 根上的运维脚本 #####"
for f in migrate.sh fixup.sh fixup2.sh _premigration_tree.txt; do
  if [ -f "$D/$f" ]; then mv "$D/$f" docs/ops/ && echo "  moved $f"; fi
done
ls -l docs/ops

echo; echo "##### 4. 提交并推送 #####"
git add -A
git status --short
git commit -m "chore(lead): 划分代码所有权与组长私有区

- docs/OWNERS.md：按文件声明所有者（一个文件一个 owner）
- docs/lead/TODO.md：组长私有待办
- docs/ops/：迁移脚本留档（回滚参考）
- configs/gate_thresholds.yaml.template：说明该文件必须由 L2 校准产出

原因：缺 gate_thresholds.yaml 时 load_gate() 返回 enabled=False，
variant 2~6 会静默退化成无条件 BA，Arm 6 等于没做。" || echo "  (nothing to commit)"
git push -u origin feat/lead-l3-gate 2>&1 | tail -3
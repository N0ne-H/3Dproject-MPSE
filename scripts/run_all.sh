#!/usr/bin/env bash
# Track2 远端一键运行骨架。
#   ./scripts/run_all.sh stage=l0            # 自检 + 数据校验
#   ./scripts/run_all.sh stage=l1            # 跑 L1 矩阵（各方法 runner 需先接好）
#   ./scripts/run_all.sh stage=l2            # 诊断实验
#   ./scripts/run_all.sh stage=tables        # 只重建表
# 任何 stage 失败即退出（set -e），并把 stdout/stderr 落 runs/。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
STAGE="${1:-all}"
STAGE="${STAGE#stage=}"
export HF_ENDPOINT="${HF_ENDPOINT:-https://hf-mirror.com}"
export HF_HOME="${HF_HOME:-$ROOT/.cache/hf}"
export PYTHONPATH="$ROOT:${PYTHONPATH:-}"
mkdir -p results predictions runs docs

PY="${PY:-python}"
log() { printf '\n=== %s ===\n' "$*"; }

run_pose() { # method dataset scene align
  local m=$1 ds=$2 sc=$3 al=$4
  local pred="predictions/$m/$ds/$sc.npy"
  local gt="data/$ds/$sc/gt_poses.npy"
  local ids="predictions/$m/$ds/$sc.ids.npy"
  [[ -f "$pred" ]] || { echo "SKIP (no prediction): $pred"; return 0; }
  [[ -f "$gt"   ]] || { echo "SKIP (no gt): $gt"; return 0; }
  local extra=()
  [[ -f "$ids" ]] && extra=(--pred-ids "$ids")   # COLMAP 丢帧时只比注册上的帧
  "$PY" -m track2.eval_pose --pred "$pred" --gt "$gt" --align "$al" "${extra[@]}" \
      --method "$m" --dataset "$ds" --scene "$sc" \
      --out "results/${ds}_pose.jsonl"
}

# 数据集目录里真实存在的场景（不再硬编码 scene 列表，避免"只在好场景上报"）
scenes_of() { ls -1 "data/$1" 2>/dev/null | while read -r d; do [[ -f "data/$1/$d/gt_poses.npy" ]] && echo "$d"; done; }

case "$STAGE" in
  l0)
    log "selftest"; "$PY" -m track2.selftest
    log "data check"; "$PY" -m track2.check_data --root data || true
    ;;
  l1)
    log "L1 main matrix (align=sim3 主口径, 见 docs/CHANGELOG_protocol.md v2)"
    for ds in 7scenes tum_rgbd dtu kitti_odom; do
      [[ -d "data/$ds" ]] || continue
      for sc in $(scenes_of "$ds"); do
        for m in colmap glomap vggt vggt_omega dust3r; do run_pose "$m" "$ds" "$sc" sim3; done
      done
    done
    log "geometry (DTU)"
    for sc in scan24 scan37 scan40 scan55 scan63; do
      for m in vggt vggt_omega; do
        p="predictions/$m/dtu/$sc.npy"
        [[ -f "$p" ]] && "$PY" -m track2.eval_geo --pred "$p" --gt "data/dtu/$sc/gt_points.npy" \
            --method "$m" --dataset dtu --scene "$sc" --out results/dtu_geo.jsonl
      done
    done
    ;;
  l2)
    log "L2 diagnostics (each writes its own results file)"
    for cfg in configs/l2_viewcount.yaml configs/l2_frameorder.yaml configs/l2_calibration.yaml; do
      [[ -f "$cfg" ]] && echo "-> $cfg (runner pending)" || echo "missing $cfg"
    done
    ;;
  tables)
    ;;
  all)
    "$0" stage=l0; "$0" stage=l1; "$0" stage=tables
    ;;
esac

if [[ "$STAGE" == "tables" || "$STAGE" == "all" ]]; then
  log "tables"
  "$PY" -m track2.make_tables --results results --out docs/tables.md --latex
fi
echo "done: $STAGE"
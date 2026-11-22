#!/usr/bin/env bash
# 一次性环境/数据准备（可重复执行，已存在的跳过）
set -u
export HF_ENDPOINT=${HF_ENDPOINT:-https://hf-mirror.com}
export HF_HOME=${HF_HOME:-$HOME/track2/.cache/hf}
ROOT=$HOME/track2
PY=$HOME/miniconda3/envs/track2/bin/python
RAW=$ROOT/data/_raw
TP=$HOME/third_party
mkdir -p "$RAW"/{tum_rgbd,dtu,kitti_odom,7scenes} "$TP" "$ROOT/runs"
cd "$ROOT"

step() { printf '\n=== [%s] %s ===\n' "$(date +%H:%M:%S)" "$*"; }

step "pip: pycolmap / huggingface_hub / open3d"
$PY -m pip install -q --upgrade pycolmap huggingface_hub 2>&1 | tail -5
$PY -c "import pycolmap;print('pycolmap',pycolmap.__version__)" || echo "PYCOLMAP_FAIL"

step "TUM-RGBD 三条序列"
base=https://cvg.cit.tum.de/rgbd/dataset
for s in freiburg1/rgbd_dataset_freiburg1_xyz freiburg2/rgbd_dataset_freiburg2_xyz freiburg3/rgbd_dataset_freiburg3_long_office_household; do
  f="$RAW/tum_rgbd/$(basename $s).tgz"
  if [ ! -s "$f" ]; then echo "down $s"; curl -L --retry 3 -C - -o "$f" "$base/$s.tgz"; fi
  ls -lh "$f"
done

step "DTU SampleSet (6.9G)"
f="$RAW/dtu/SampleSet.zip"
[ -s "$f" ] || curl -L --retry 3 -C - -o "$f" https://roboimagedata2.compute.dtu.dk/data/MVS/SampleSet.zip
ls -lh "$f"

step "git clone vggt / vggt-omega"
for r in vggt vggt-omega; do
  [ -d "$TP/$r/.git" ] || git clone --depth 1 "https://github.com/facebookresearch/$r.git" "$TP/$r"
done
ls -d "$TP"/vggt* 

step "weights"
$PY - <<'PYEOF'
import os
from huggingface_hub import snapshot_download
print("HF_ENDPOINT:", os.environ.get("HF_ENDPOINT"))
for repo in ["facebook/VGGT-1B", "facebook/VGGT-Omega"]:
    try:
        p = snapshot_download(repo_id=repo, allow_patterns=["*.pt", "*.safetensors", "*.json", "*.txt", "*.yaml"])
        print("OK", repo, p)
    except Exception as e:
        print("FAIL", repo, type(e).__name__, str(e)[:300])
PYEOF

step "DONE"
du -sh "$RAW"/* 2>/dev/null
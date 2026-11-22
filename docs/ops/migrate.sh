#!/usr/bin/env bash
# 迁移脚本：git init -> 搬家 + symlink + 归档 -> 二次 commit
# 判据见 REMOTE_LAYOUT.md §8
set -uo pipefail

D=/data/AI206/ai206group3
LOG=$D/migration.log
mkdir -p "$D"
exec > >(tee -a "$LOG") 2>&1

say(){ echo; echo "##### $* #####"; }
ok(){ echo "  [OK] $*"; }
bad(){ echo "  [!!] $*"; }

echo "===== START $(date '+%F %T') ====="

# ---------------- PHASE 0: 预检 ----------------
say "PHASE 0 preflight"
df -h / /data | tail -3
echo "cwd 位于 ~/track2 的进程（应为空）:"
ls -l /proc/*/cwd 2>/dev/null | grep "/home/ai206/ai206group3/track2" || echo "  none"
find ~/track2 -maxdepth 2 | sort > "$D/_premigration_tree.txt"
ok "premigration tree -> $D/_premigration_tree.txt"
du -sh ~/track2 ~/third_party 2>/dev/null

# ---------------- PHASE 1: git init + baseline ----------------
say "PHASE 1 git init + baseline commit"
cd "$HOME" || exit 1
if [ -d ~/track2/.git ]; then
  echo "  已经是 git 仓库，跳过 init"
else
  git -C ~/track2 init -b main
fi

cat > ~/track2/.gitignore <<'EOF'
# ---- 大件：永不进仓库 ----
data/
datasets/
cache/
.cache/
weights/
runs/
views/
third_party/
__pycache__/
*.pyc
*.log
# ---- 可重建的推理中间产物 ----
predictions/**/*.raw.npz
predictions/**/*.ids.npy
EOF
ok ".gitignore 已写（含 .cache/ 与 views/，避免 9.4G 权重进 git）"

git -C ~/track2 add -A
git -C ~/track2 -c user.name="ai206group3" -c user.email="ai206group3@ai206.local" \
    commit -m "baseline: 迁移前现状快照（代码 + 配置 + results jsonl）" \
    || echo "  (nothing to commit)"
git -C ~/track2 log --oneline | head -3
git -C ~/track2 count-objects -vH | grep -E "size-pack|count"

# ---------------- PHASE 2: 搬家 ----------------
say "PHASE 2 migrate"
cd / || exit 1

mkdir -p $D/datasets/raw $D/datasets/prepared $D/weights $D/repo $D/work $D/datasets/raw/nantou

say "2.1 数据与权重搬到 /data"
mv ~/track2/data/_raw/*    $D/datasets/raw/          && ok "_raw -> datasets/raw"      || bad "_raw move FAILED"
mv ~/track2/data/tum_rgbd  $D/datasets/prepared/tum_rgbd && ok "tum_rgbd -> prepared/"  || bad "tum_rgbd move FAILED"
mv ~/track2/.cache/hf      $D/weights/hf             && ok "hf -> weights/hf"          || bad "hf move FAILED"
mv ~/third_party           $D/_third_party_tmp       && ok "third_party -> tmp"        || bad "third_party move FAILED"

say "2.2 仓库本体搬到 /data"
mv ~/track2                $D/track2                 && ok "repo -> $D/track2"         || bad "repo move FAILED"
if [ -d ~/track2 ] && [ ! -L ~/track2 ]; then rmdir ~/track2 2>/dev/null || bad "~/track2 仍存在且非空"; fi
ln -sfnT $D/track2         ~/track2                  && ok "~/track2 -> $D/track2 (symlink)" || bad "symlink FAILED"

say "2.3 仓库内建链接（保住 ~/track2/data/... 的写法）"
rmdir $D/track2/data/_raw 2>/dev/null
ln -sfnT $D/datasets/raw               $D/track2/data/_raw
ln -sfnT $D/datasets/prepared/tum_rgbd $D/track2/data/tum_rgbd
ln -sfnT $D/weights/hf                 $D/track2/.cache/hf
ls -l $D/track2/data $D/track2/.cache

say "2.4 third_party 归位"
mv $D/_third_party_tmp $D/track2/third_party && ok "third_party -> track2/" || bad "third_party FAILED"

say "2.5 南头归位"
mv $D/nantou-all109-20261117          $D/datasets/raw/nantou/all109_20261117       && ok "nantou all109 -> datasets/raw" || bad "nantou all109 FAILED"
mv $D/nantou-reconstruction-20261117  $D/datasets/raw/nantou/probe11_20261117      && ok "nantou probe11 -> datasets/raw" || bad "nantou probe11 FAILED"
mv $D/nantou-reconstruction-20261117-input.zip \
   $D/datasets/raw/nantou/probe11_20261117/input.zip 2>/dev/null || true

say "2.6 legacy 归档（队友的旧脚本 + colmap 工程）"
mkdir -p $D/track2/legacy
mv ~/nantou-all109-20261117         $D/track2/legacy/nantou_colmap_20261117_all109_run  && ok "legacy all109_run" || bad "legacy all109 FAILED"
mv ~/nantou-reconstruction-20261117 $D/track2/legacy/nantou_colmap_20261117_recon_run  && ok "legacy recon_run"  || bad "legacy recon FAILED"

say "2.7 结果核对"
ls -l $D
du -sh $D/track2 $D/datasets $D/weights 2>/dev/null
du -sh ~/track2 2>/dev/null
df -h / /data | tail -2

# ---------------- PHASE 3: 二次提交 ----------------
say "PHASE 3 commit after move"
cd $D/track2 || exit 1
git add -A
git -c user.name="ai206group3" -c user.email="ai206group3@ai206.local" \
    commit -m "reorg: 数据与权重迁至 /data，data/ 改 symlink，南头脚本归档 legacy/" \
    || echo "  (nothing to commit)"
git log --oneline | head -3
git status --short | head -5

echo "===== END $(date '+%F %T') ====="
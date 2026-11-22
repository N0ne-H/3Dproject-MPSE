#!/usr/bin/env bash
# 迁移收尾：修 _raw 链接 -> 清理误入 git 的大件 -> bare origin -> 三个 clone
set -uo pipefail
D=/data/AI206/ai206group3
R=$D/track2
LOG=$D/fixup.log
exec > >(tee -a "$LOG") 2>&1
say(){ echo; echo "##### $* #####"; }
echo "===== FIXUP START $(date '+%F %T') ====="
cd "$R" || exit 1

# ---------------- A. 修 data/_raw 链接 ----------------
say "A. 修 _raw 与 .cache/hf 链接"
ls -la data/_raw
rmdir data/_raw/7scenes 2>/dev/null || true
rmdir data/_raw 2>/dev/null && echo "  _raw 空目录已删" || echo "  !! _raw 非空，跳过"
ln -sfnT $D/datasets/raw data/_raw
ln -sfnT $D/weights/hf   .cache/hf
ls -l data .cache

# ---------------- B. 清理误入 git 的大件 ----------------
say "B. .gitignore 补规则 + 取消跟踪大件"
for p in ".venv/" "*.db" "*.tar.gz" "*.ply" "*.bin"; do
  grep -qxF "$p" .gitignore || echo "$p" >> .gitignore
done
cat .gitignore

git rm -r --cached legacy -q 2>/dev/null || true
git add -A
echo "--- 将提交的变更（前 15 行）---"
git status --short | head -15
git -c user.name="ai206group3" -c user.email="ai206group3@ai206.local" \
    commit -m "chore(repo): 忽略 .venv/db/ply/tar.gz/bin；legacy 只保留脚本与 summary" \
    || echo "  (nothing to commit)"
echo "--- 仓库体积 ---"
du -sh .git; git count-objects -vH | grep -E "size-pack|count"

# ---------------- C. bare origin + push ----------------
say "C. bare origin + push"
if [ -d $D/repo/track2.git ]; then echo "  origin 已存在"; else git init --bare $D/repo/track2.git; fi
git remote remove origin 2>/dev/null || true
git remote add origin $D/repo/track2.git
git push -u origin main 2>&1 | tail -3
git remote -v

# ---------------- D. 三个 clone ----------------
say "D. 三个独立工作区"
for who in A B C; do
  W=$D/work/$who/track2
  if [ -d "$W/.git" ]; then
    echo "  $who 已存在，跳过 clone"
  else
    git clone $D/repo/track2.git "$W" >/dev/null 2>&1 && echo "  cloned -> $W"
  fi
  mkdir -p "$W/data" "$W/.cache"
  ln -sfnT $D/datasets/raw               "$W/data/_raw"
  ln -sfnT $D/datasets/prepared/tum_rgbd "$W/data/tum_rgbd"
  ln -sfnT $D/weights/hf                 "$W/.cache/hf"
  git -C "$W" config --local user.name  "member-$who"
  git -C "$W" config --local user.email "member-$who@ai206.local"
done
ls -l $D/work
ls -l $D/work/A/track2/data

# ---------------- E. selftest 决定是否装 hook ----------------
say "E. selftest + pre-commit hook"
PY=$HOME/miniconda3/envs/track2/bin/python
[ -x "$PY" ] || PY=python3
if ( cd "$R" && "$PY" -m track2.selftest >/tmp/selftest.out 2>&1 ); then
  echo "  selftest PASS"; tail -5 /tmp/selftest.out
  mkdir -p scripts/hooks
  cat > scripts/hooks/pre-commit <<'EOF'
#!/usr/bin/env bash
# 提交前跑 selftest，失败则拒绝提交
cd "$(git rev-parse --show-toplevel)" || exit 1
python -m track2.selftest >/dev/null 2>&1 || { echo "selftest 失败，拒绝提交"; exit 1; }
EOF
  chmod +x scripts/hooks/pre-commit
  for who in A B C; do
    cp scripts/hooks/pre-commit $D/work/$who/track2/.git/hooks/pre-commit 2>/dev/null && chmod +x $D/work/$who/track2/.git/hooks/pre-commit
  done
  cp scripts/hooks/pre-commit .git/hooks/pre-commit; chmod +x .git/hooks/pre-commit
  git add scripts/hooks/pre-commit
  git -c user.name="ai206group3" -c user.email="ai206group3@ai206.local" \
      commit -m "chore(repo): 加 pre-commit 自检钩子（selftest 不过不许提交）" || true
  git push origin main 2>&1 | tail -2
else
  echo "  selftest 未通过（或无法运行），暂不装 hook"; tail -10 /tmp/selftest.out
fi

# ---------------- F. 验证 ----------------
say "F. 验收"
echo "--- git log ---"; git log --oneline | head -5
echo "--- 占用 ---"; du -sh $R $R/.git $D/datasets $D/weights; du -sh ~/track2
echo "--- 分区 ---"; df -h / /data | tail -2
echo "--- 链接 ---"; ls -l ~ | grep track2; ls -l $R/data $R/.cache
echo "--- check_data ---"
( cd $R && "$PY" -m track2.check_data --root ~/track2/data 2>&1 | tail -15 )
echo "===== FIXUP END $(date '+%F %T') ====="
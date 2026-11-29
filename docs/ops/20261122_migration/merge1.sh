set -uo pipefail
D=/data/AI206/ai206group3; R=$D/track2
cd "$R"
echo "##### 1. 评审（合并前必看）#####"
git fetch origin --prune -q
git log --oneline main..origin/feat/lead-l3-gate
git diff main...origin/feat/lead-l3-gate --stat
echo
echo "##### 2. 合并 #####"
git merge --no-ff --ff-only origin/feat/lead-l3-gate
echo
echo "##### 3. 验证 #####"
python -m track2.selftest 2>&1 | tail -3
git status -s
echo
echo "##### 4. 发布 #####"
git push origin main 2>&1 | tail -2
echo
echo "##### 5. 结果 #####"
git log --oneline -3
echo "--- 分支全景 ---"
git branch -a
echo "--- /data 根（应该只剩 6 项）---"
ls $D
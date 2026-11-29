set -uo pipefail
D=/data/AI206/ai206group3; R=$D/track2
cd "$R" || exit 1

echo "##### 1. 删除 feat 分支（本地 + 远端）#####"
git push origin --delete feat/lead-l3-gate 2>&1 | tail -2
git branch -D feat/lead-l3-gate 2>/dev/null || true

echo; echo "##### 2. 删除三个 clone，只留一个代码目录 #####"
rm -rf $D/work
ls $D

echo; echo "##### 3. 提交并推送 #####"
git add -A
source scripts/me.sh hhm
git status --short
git commit -m "refactor(collab): 改为一目录协作，谁都能直接改并推 main

- 删除 feat 分支与三个 clone，代码只留 track2/
- docs/OWNERS.md：取消文件所有权，只保留 results/*.jsonl 与 datasets/raw 两条硬约束
- AGENTS.md：不建分支，pull --rebase 后直接 commit/push
- scripts/me.sh：source 设定提交身份，保住 git 归因（贡献声明要用）

原因：三人小项目走「分支 + 合并闸门」太重，日常三条命令就够。" || echo "  (nothing to commit)"
git push origin main 2>&1 | tail -2

echo; echo "##### 4. 验收 #####"
git log --oneline -3
echo "--- 分支 ---"; git branch -a
echo "--- 顶层 ---"; ls $D
echo "--- AGENTS 纪律段 ---"; sed -n "/协作纪律/,\$p" AGENTS.md | head -14
echo "--- me.sh 测试 ---"; bash -c "source scripts/me.sh hhm && git var GIT_AUTHOR_IDENT"
echo "--- selftest ---"; $HOME/miniconda3/envs/track2/bin/python -m track2.selftest 2>&1 | tail -2
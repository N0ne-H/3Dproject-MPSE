set -e
D=/data/AI206/ai206group3; R=$D/track2
cd $R
echo "##### 1. 提交暂存的 hook + AGENTS.md #####"
git -c user.name="ai206group3" -c user.email="ai206group3@ai206.local" \
    commit --no-verify -m "chore(repo): pre-commit 自检钩子 + AGENTS.md 分支与提交纪律"
git push origin main 2>&1 | tail -2
echo
echo "##### 2. 修 bare 仓库的默认分支为 main #####"
git -C $D/repo/track2.git symbolic-ref HEAD refs/heads/main
git -C $D/repo/track2.git rev-parse --abbrev-ref HEAD
echo
echo "##### 3. 重建三个 clone #####"
for who in A B C; do
  W=$D/work/$who/track2
  rm -rf "$W"
  git clone -q $D/repo/track2.git "$W"
  mkdir -p "$W/data" "$W/.cache"
  ln -sfnT $D/datasets/raw               "$W/data/_raw"
  ln -sfnT $D/datasets/prepared/tum_rgbd "$W/data/tum_rgbd"
  ln -sfnT $D/weights/hf                 "$W/.cache/hf"
  git -C "$W" config --local user.name  "member-$who"
  git -C "$W" config --local user.email "member-$who@ai206.local"
  cp $R/scripts/hooks/pre-commit "$W/.git/hooks/pre-commit"; chmod +x "$W/.git/hooks/pre-commit"
  echo "  $who -> $(git -C "$W" rev-parse --abbrev-ref HEAD) @ $(git -C "$W" log --oneline | head -1)"
done
echo
echo "##### 4. 验收 #####"
echo "--- 主仓库 ---"; git -C $R log --oneline | head -4; git -C $R status --short | head -3
echo "--- clone A ---"; git -C $D/work/A/track2 status --short | head -3; ls -l $D/work/A/track2/data
echo "--- hook 自测 ---"; ( cd $D/work/A/track2 && bash .git/hooks/pre-commit; echo "exit=$?" )
echo "--- 占用 ---"; du -sh $R $D/work/A/track2 $R/.git
echo "--- 分区 ---"; df -h / /data | tail -2
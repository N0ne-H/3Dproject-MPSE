set -e
D=/data/AI206/ai206group3; R=$D/track2
cd $R
git add -A
git -c user.name="ai206group3" -c user.email="ai206group3@ai206.local" \
    commit -m "fix(check_data): 用 os.walk(followlinks=True) 替代 rglob

迁移后 data/_raw 与 data/<dataset> 都是 symlink，pathlib.rglob 不跟进，
导致 check_data 报 no gt_poses.npy。改用 os.walk 后 4 条 TUM 序列全部通过。"
git push origin main 2>&1 | tail -2
for who in A B C; do git -C $D/work/$who/track2 pull -q --ff-only && echo "  $who updated"; done
echo "--- log ---"; git log --oneline | head -5
echo "--- clone A ---"; git -C $D/work/A/track2 log --oneline | head -2
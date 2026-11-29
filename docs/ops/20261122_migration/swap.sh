set -uo pipefail
D=/data/AI206/ai206group3
A=$D/work/A/track2
C=$D/work/C/track2
echo "##### 1. work/A 接管为组长开发区 #####"
cd "$A" || exit 1
git config --local user.name  "黄贺鸣"
git config --local user.email "12511303@mail.sustech.edu.cn"
git fetch origin --prune -q
git switch main >/dev/null 2>&1 || true
git pull --ff-only -q
git switch -c feat/lead-l3-gate origin/feat/lead-l3-gate 2>/dev/null || git switch feat/lead-l3-gate
echo "  branch=$(git rev-parse --abbrev-ref HEAD)  user=$(git config user.name)  head=$(git log --oneline -1)"

echo; echo "##### 2. work/C 交还给队友（清掉组长身份）#####"
cd "$C" || exit 1
git config --local user.name  "member-C"
git config --local user.email "member-C@ai206.local"
git switch main >/dev/null 2>&1 || true
git pull --ff-only -q
git branch -D feat/lead-l3-gate 2>/dev/null || true
echo "  branch=$(git rev-parse --abbrev-ref HEAD)  user=$(git config user.name)"

echo; echo "##### 3. 在 OWNERS.md 补一节「目录归属」 #####"
cd "$A"
if ! grep -q "目录归属" docs/OWNERS.md; then
cat >> docs/OWNERS.md <<'EOF'

## 五、目录归属（谁用哪个 work/）

| 工作区 | 使用者 | 说明 |
|---|---|---|
| `work/A/track2` | **组长** | 组长的开发区：`run_l2.py` / `run_l3.py` / `make_tables.py` / `configs/` |
| `work/B/track2` | 队友 1（前馈与成本） | `run_l1.py` / `export_view.py` / `compare_clouds.py` |
| `work/C/track2` | 队友 2（数据与几何） | `prepare.py` / `check_data.py` / `eval_geo.py` |
| `track2/` | 组长 | **集成区**：只做 fetch / merge / push，不写代码 |

每个 clone 里都要设自己的 git 身份（`git config --local user.name`），
这决定报告贡献声明和 git 历史里的作者，直接影响个人分 κ。
EOF
echo "  已追加"
fi

echo; echo "##### 4. 提交 + 合并到 main #####"
git add -A
git -c user.name="黄贺鸣" -c user.email="12511303@mail.sustech.edu.cn" \
    commit -m "docs(owners): 补目录归属，组长开发区改为 work/A" || echo "  (nothing to commit)"
git push 2>&1 | tail -2
cd $D/track2
git fetch origin --prune -q
git merge --no-ff --ff-only origin/feat/lead-l3-gate 2>&1 | tail -3
$HOME/miniconda3/envs/track2/bin/python -m track2.selftest 2>&1 | tail -2
git push origin main 2>&1 | tail -2

echo; echo "##### 5. 验收 #####"
echo "--- 三个 clone 的状态 ---"
for w in A B C; do
  cd $D/work/$w/track2
  echo "$w: $(git rev-parse --abbrev-ref HEAD) | $(git config user.name) | $(git log --oneline -1)"
done
echo "--- main ---"
cd $D/track2 && git log --oneline -2
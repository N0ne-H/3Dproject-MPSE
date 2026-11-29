set -uo pipefail
D=/data/AI206/ai206group3; R=$D/track2
PY=$HOME/miniconda3/envs/track2/bin/python
echo "##### 用 conda 解释器复验 #####"
cd $R && $PY -m track2.selftest 2>&1 | tail -3
echo
echo "##### 把两个日志挪进 logs/ ，根目录只留 6 项 #####"
mkdir -p $D/logs
mv $D/migration.log $D/fixup.log $D/logs/ 2>/dev/null || true
ls $D
echo
echo "##### 三个 clone 拉最新 main #####"
for w in A B C; do ( cd $D/work/$w/track2 && git pull --ff-only -q && echo "  $w -> $(git log --oneline -1)" ); done
echo
echo "##### 我的私有区确认 #####"
cd $D/work/C/track2
ls docs/lead docs/ops
echo "branch=$(git rev-parse --abbrev-ref HEAD) user=$(git config user.name) email=$(git config user.email)"
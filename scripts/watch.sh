#!/usr/bin/env bash
# 在 VSCode 终端里看所有任务进度：
#   bash scripts/watch.sh                  # 默认盯 runs/ 下正在写的几个
#   bash scripts/watch.sh runs/xxx.log ... # 指定日志
# Ctrl-C 退出，不会杀掉后台任务。
set -u
cd "$(dirname "$0")/.."

echo "================ 当前在跑的进程 ================"
ps -eo etime,pcpu,rss,cmd --sort=-pcpu \
  | grep -E "run_l1|run_l2|run_l3|pip install" | grep -v grep | head -6
echo "================ 产出 ================"
printf "predictions: %s 个 .npy\n" "$(find predictions -name '*.npy' 2>/dev/null | wc -l)"
printf "results    : %s 行\n" "$(cat results/*.jsonl 2>/dev/null | wc -l)"
echo "================================================"

logs=("$@")
if [ ${#logs[@]} -eq 0 ]; then
  # 按修改时间取最近 4 个日志，正在写的排前面
  mapfile -t logs < <(ls -1t runs/*.log 2>/dev/null | head -4)
fi
existing=()
for f in "${logs[@]}"; do [ -f "$f" ] && existing+=("$f"); done
if [ ${#existing[@]} -eq 0 ]; then
  echo "runs/ 下还没有日志。可用："; ls -1 runs 2>/dev/null | head; exit 1
fi

echo "跟踪：${existing[*]}"
echo

for f in "${existing[@]}"; do
  tag="$(basename "$f" .log)"
  # -u 不缓冲，否则 VSCode 终端里要等 4KB 才刷出来
  tail -n 15 -F "$f" 2>/dev/null | sed -u "s/^/[${tag}] /" &
done
trap 'kill $(jobs -p) 2>/dev/null' EXIT INT TERM
wait
# 组长待办（私有）

## 本周（D1–D2）
- [ ] 修 VGGT-Ω 权重（只有 blob，snapshot 不完整）→ 交给 B，但我要验收
- [ ] 跑 `run_l2 --exp calibration` 产出 `configs/gate_thresholds.yaml`
      （**现在缺这个文件 = 门控全关，variant 2–6 全部退化成 variant 1**）
- [ ] 7-Scenes prepare（`seq-XX/frame-*.color.png` 结构 + TrainSplit/TestSplit 定 split）
- [ ] A1 COLMAP 在 TUM 四条序列上跑一遍，把失败 run 也写进 jsonl

## 本周（D3–D5）
- [ ] `run_l3` 跑出 variant 0 vs 1（无 BA vs 无条件 BA），确认有没有 collapse
- [ ] 若有 collapse → 这就是 Arm 6 的证据链起点
- [ ] 若没有 → 改写 E 的叙述为"前馈位姿已自洽"的负结果

## 报告相关
- [ ] 8 图 6 表的进度对齐（见 docs/tables.md）
- [ ] 贡献声明初稿（决定个人分 κ）

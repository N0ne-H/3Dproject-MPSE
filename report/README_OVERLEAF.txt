Overleaf 使用说明（AI206 Track 2 Group 3 中文报告）
==================================================

1. 在 Overleaf 新建空白项目，将 main.tex、refs.bib 与整个 figs 目录上传至项目根目录，保留图片子目录结构。
2. **重要**：上传后点击左上角 Menu -> Settings -> Compiler，将编译器改为 **XeLaTeX**（本报告使用 `ctexart` 中文宏包，必须用 XeLaTeX 编译）。
3. Main document 选择 `main.tex`，点击 Recompile 即可生成 PDF。

文件清单
--------
- `main.tex`             : 单栏中文报告正文源码（已嵌入全部实验数据、公式、表格与图片引用）
- `refs.bib`             : BibTeX 参考文献数据库（使用 unsrt 样式）
- `figs/*.png`           : 全部 22 张图（原 19 张，另加下列 3 张）
    - `gate100_constraint_graph.png`：南头约束图，与英文汇报第 16 页为同一文件
    - `gate100_traj_error.png`：南头轨迹与逐帧偏差图，与英文汇报第 15 页一致
    - `l2_spearman_pose_error.png`：置信度等特征与帧对位姿误差的相关性，与英文汇报第 9 页一致
    原图 `gate100_traj_compare.png` 与 `fig6_l2_calibration.png` 仍保留，但正文不再引用
- `README_OVERLEAF.txt`  : 本说明文件

提交前建议人工检查项
--------------------
1. 第 19 页列出基准研究、算法与南头实景实验的分工。请按组内实际贡献核对。
2. 如需调整章节篇幅或导出最终提交 PDF，直接编辑 `main.tex` 并重新编译即可。
3. 本报告中实验数字源自仓库 `docs/tables.md`、`docs/paper_comparison.md`、`docs/figs/nantou/summary.json`、`results/*.jsonl` 与 `experiments/gate100/evidence/*.csv`，修改文字时请勿改动实测数据以符合课程 Rubric R1/C3 要求。
4. 约束图由 `scripts/plot_gate100_graph.py` 读取 6 个原始运行 JSON 绘制。运行记录见 experiments/gate100/records，重绘命令见仓库 README。另两张新图由 `scripts/plot_rev2_deck_figs.py` 读取仓库内数据绘制。
5. 本地 PDF 使用 Tectonic 离线编译，共 20 页。不同 TeX 发行版可能导致分页变化，重新编译后请检查浮动体与交叉引用。

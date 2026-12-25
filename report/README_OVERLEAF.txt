Overleaf 使用说明（AI206 Track 2 Group 3 中文报告）
==================================================

1. 打开 https://www.overleaf.com/ -> New Project -> Upload Project，直接上传本 `report.zip`。
2. **重要**：上传后点击左上角 Menu -> Settings -> Compiler，将编译器改为 **XeLaTeX**（本报告使用 `ctexart` 中文宏包，必须用 XeLaTeX 编译）。
3. Main document 选择 `main.tex`，点击 Recompile 即可生成 PDF。

文件清单
--------
- `main.tex`             : 单栏中文报告正文源码（已嵌入全部实验数据、公式、表格与图片引用）
- `refs.bib`             : BibTeX 参考文献数据库（使用 unsrt 样式）
- `figs/*.png`           : 全部 19 张实验分析图、轨迹点云图与南头古城 OOD 对比图（含 6 张与英文汇报第 14 页一致的同视角点云图）
- `README_OVERLEAF.txt`  : 本说明文件

提交前建议人工检查项
--------------------
1. 第 9 节「团队贡献声明」中三位成员（黄贺鸣、胡乐怡、刘沛轩）的分工描述与学号，请按实际情况确认或微调。
2. 如需调整章节篇幅或导出最终提交 PDF，直接编辑 `main.tex` 并重新编译即可。
3. 本报告中全部实验数字均源自仓库 `docs/tables.md`、`docs/paper_comparison.md` 与 `docs/figs/nantou/summary.json`，修改文字时请勿改动实测数据以符合课程 Rubric R1/C3 要求。

# 南头南城门 gate100 · 软门控对照

在同一批 100 帧、两种骨干、两种配对、三个种子共 12 个配对比较中，软门控没有稳定优于无门控点图 BA。12 组共享同一场景，不能作为 12 个独立场景推断显著性。建议项目保留这一负结果，单独展示覆盖与精度之间的取舍。

## 设计与验证

从工作站 track2 只读取得 100 张 540×960 图像、两套预测、位姿、相机参数、COLMAP 点云与轨迹。在本机运行冻结预测的 pose-only BA，未重跑神经网络。原图文件哈希、预测哈希和 0 至 99 的帧号已核对。contact.jpg 为抽样图，主要覆盖外墙、门面和两侧。此前 26 帧集包含通道，属于不同实验。

每个骨干包含原始预测和 6 个 BA 变体。原配对为 99 对间隔 1、21 对间隔 2。多跨度为间隔 1、2、4、8、10 分别取 99、6、5、5、5 对。每种分别跑硬门控、软门控、无门控，固定 400 像素槽每对、位姿先验系数 0.1、Cauchy 尺度 0.1、种子 0/1/2。无门控也保留鲁棒核和位姿先验。配对校验了相同候选边与初始有效像素槽数。软门控与无门控均形成一个连通分量，全部 120 条边保留。主试验 36 次中 16 次未满足收敛条件。对软门控及无门控中未收敛的 12 次从同一初始状态重跑，上限升至 120，原已收敛的 12 次复用。仍有 2 次未收敛。耗时受本机并发和求解停止条件影响。

### 方案与命名对照

|中文名|CSV `method`|`run_l3` 变体名|配对采样|说明|
|---|---|---|---|---|
|原始|`none`|（无 BA）|—|冻结骨干原始输出|
|硬门控|`gated_p3d`|`vggt_ba_gated_p3d`|原配对（`legacy`）|几何硬阈值门控|
|多跨度硬门控|`multi_gated_p3d`|`vggt_ba_multi_gated_p3d`|多跨度（`multi`）|几何硬阈值门控，本地变体|
|软门控|`soft_p3d`|`vggt_ba_soft_p3d`|原配对（`legacy`）|`gate_type=soft_coverage`，本地变体|
|多跨度软门控|`multi_soft_p3d`|`vggt_ba_multi_soft_p3d`|多跨度（`multi`）|`gate_type=soft_coverage`，本地变体|
|无门控|`uncond_p3d_cauchy`|`vggt_ba_uncond_p3d_cauchy`|原配对（`legacy`）|保留 Cauchy 核与位姿先验|
|多跨度无门控|`multi_uncond_p3d_cauchy`|`vggt_ba_multi_uncond_p3d_cauchy`|多跨度（`multi`）|保留 Cauchy 核与位姿先验，本地变体|

注：原配对对应 `paired*.csv` 中的 `legacy`，多跨度对应 `multi`。`soft_p3d`、`multi_soft_p3d` 的 `gate_type` 记为 `soft_coverage`。上述本地变体（`multi_uncond_p3d_cauchy`、`soft_p3d`、`multi_gated_p3d`、`multi_soft_p3d`）在 `track2/run_l3.py` 中强制使用 `--out` 写入独立路径，与冻结 L3 表分开。

## 三个种子的中位数，60 次函数评估预算

|骨干与方案|ATE ↓|AUC30 ↑|重投影中位数 px ↓|重投影 P90 px ↓|
|---|---:|---:|---:|---:|
|VGGT 原始|0.152462|0.892396|39.873|101.786|
|硬门控|0.152288|0.891932|39.870|101.866|
|多跨度硬门控|0.152316|0.892429|39.863|101.779|
|软门控|0.152091|0.889718|39.933|101.463|
|无门控|0.152388|0.891140|39.910|101.508|
|多跨度软门控|0.152231|0.891534|39.806|101.544|
|多跨度无门控|0.152329|0.892071|39.856|101.526|
|Omega 原始|0.042513|0.939187|4.049|10.789|
|硬门控|0.043144|0.938285|4.076|10.661|
|多跨度硬门控|0.043084|0.938071|4.110|10.632|
|软门控|0.043018|0.937582|4.172|10.665|
|无门控|0.042881|0.937934|4.071|10.569|
|多跨度软门控|0.043244|0.936911|4.129|10.679|
|多跨度无门控|0.043060|0.936942|4.119|10.588|

用 COLMAP 作伪参考，ATE 为 Sim(3) 对齐后的相对尺度。重投影用 COLMAP 轨迹间隔 3、5、7、9、11 的 465 对，涉及 15,971 条轨迹、46,487 个对应点，每对最多 100 个。先用冻结深度双向投影，再在原图像素尺度取两向平均距离。选用的帧对均未进入 BA，但共享图像及特征轨迹，不是独立传感器真值。VGGT 的水平与竖直焦距估计差异较大，绝对像素偏差还受内参和深度影响。没有重标定。

## 逐种子配对判定

|软门控优于同配对无门控|上限 60|上限 120|
|---|---:|---:|
|ATE 更低|4/12|5/12|
|重投影中位误差更低|4/12|4/12|
|以上两项同时更低|1/12|2/12|
|AUC30 更高|1/12|1/12|
|重投影 P90 更低|5/12|5/12|

60 次预算下，VGGT 原配对的三次 ATE 均改善，但重投影中位误差三次均变差。Omega 的六次 ATE 均未优于无门控。软门控把原硬筛的碎片图重新连通，然而无门控也保持连通。按相同深度、内参和 100 视角固定采样分别建云，COLMAP 到预测点云的中位距离软门控胜 6/12，反向胜 4/12。

## 约束图拓扑

候选帧对均为 120 个，节点为 100 帧。边指优化结束时仍有有效观测的帧对，三个种子的拓扑相同。

|骨干与方案|边|连通分量|孤立帧|
|---|---:|---:|---:|
|VGGT 硬门控|17|84|80|
|VGGT 多跨度硬门控|15|85|76|
|Omega 硬门控|30|71|58|
|Omega 多跨度硬门控|28|72|56|
|软门控与无门控（两种骨干、两种配对）|120|1|0|

孤立帧没有帧对约束，但仍受位姿先验约束。软门控的比较基线是同骨干、同配对、同种子的无门控。ΔATE（软门控减无门控）中位数在预算 60 与 120 下分别为 +0.000018 与 +0.000010。Omega 的 18 次 BA 的 ATE 均高于原始位姿。

## 复核旧报告

另按旧采样器重建，VGGT 的原生点图、原位姿深度反投影和历史硬门控位姿深度反投影的单向距离为 0.254919、0.110698、0.110239。只改变位姿时，该距离降低 0.42%。Omega 三项为 0.021199、0.021186、0.021273，只改变位姿时升高 0.41%。旧采样使用 14 或 12 个视角，不与本轮 100 视角最近邻距离直接比较。

## 文件与复现

metrics.csv 含两条基线和 36 条主试验。medians.csv 为中位汇总。paired60.csv 与 paired120.csv 是软门控减无门控的逐种子差。budget120.csv 为扩展预算结果，historical_abc.csv 为历史对照。runs 保存位姿、每条边的权重与求解记录，errors 保存逐匹配误差。原图和预测仅供组内研究。

## 复现

从仓库根目录运行，依赖 NumPy、SciPy、Pandas、Pillow、PyYAML 及仓库依赖（脚本按 Python 3.12 编写；本轮 `track2.selftest` 与 `verify_evidence.py` 在 Python 3.13 上复核通过）。设置 GATE100_INPUT 指向已获授权的 input 目录，默认 runs/gate100/input。目录需包含 gate100/images 下的 000000.jpg 至 000099.jpg、gate100/meta.json、colmap、vggt、vggt_omega 三组 gate100.npy 与 gate100.ids.npy，以及两个网络的 gate100.meta.json、gate100.raw.npz，另需 gate100_colmap_points.ply 和 colmap_tracks.bin。图像、轨迹和稠密预测未随代码提交。使用仓库 predictions 中对应的原始及历史硬门控位姿。

~~~sh
python experiments/gate100/run100.py
python experiments/gate100/score100.py
python experiments/gate100/budget_check.py
python experiments/gate100/paired.py
python experiments/gate100/recheck_historical.py
python experiments/gate100/verify_evidence.py
~~~

`verify_evidence.py` 为只读核对脚本，仅用标准库，不需要冻结图像或预测即可校验 `evidence/` 下的 6 份 CSV 与本说明文档中的数字是否一致。加 `--self-test` 会在内存中注入故障并要求全部检出。加 `--runs-dir` 会由原始记录重算 36 次运行的约束图。

## 南头城门复现与核对

从仓库根目录运行。第一条仅需 Python 标准库，第二条需要 Pillow，第三条需要 NumPy 和 Pillow。输出图写到当前目录，避免覆盖报告原图。

~~~sh
python experiments/gate100/verify_evidence.py --self-test --runs-dir experiments/gate100/records
python scripts/plot_gate100_graph.py --runs-dir experiments/gate100/records --output gate100_constraint_graph.png
python scripts/plot_rev2_deck_figs.py --repo . --calibration l2_spearman_pose_error.png --trajectory gate100_traj_error.png
~~~

36 份原始记录覆盖两种骨干、六种 BA 设置和三个种子。第 16 页取原配对、种子 0 的六份记录，按 valid_end > 0 连边。第 9 页使用九场景校准数据，第 15 页使用冻结轨迹。字体差异可能改变图像字节。输入摘要见 experiments/gate100/SHA256SUMS，在该子目录下可用 sha256sum -c SHA256SUMS 核对。以上命令核验保存的结果，不重跑推理或 BA。完整实验的额外输入见 experiments/gate100/README.md。

脚本读取冻结的预测，输出到 runs/gate100，已有结果按名称复用。更换输入或算法时使用干净的工作副本。evidence 保存本次统计快照，供独立核对。运行时间随硬件而变。26 帧通道试验另见 scripts/local_gate_test.py 和 scripts/summarize_local_gate.py，不合并这两批样本。

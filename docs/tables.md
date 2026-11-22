# Auto-generated tables

source: `results` — 24 records
| 实验族 | 行数 |
|---|---|
| geo | 0 |
| l1 | 12 |
| l2_calib | 1 |
| l2_frameorder | 2 |
| l2_viewcount | 6 |
| l3 | 3 |


## Table L1: pose 基线主表 (ATE / RPE / AUC)


主口径 `align=sim3`；`align=se3` 行是诊断列，不与主口径比较。


### tum_rgbd / rgbd_dataset_freiburg1_xyz / n_frames=80 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | se3 | 3.5648 | 2.0977 | 0.8009 | 0.2538 | 0.6247 | 0.7921 | 92.7000 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | se3 | 0.0471 | 0.0267 | 0.6196 | 0.4654 | 0.7768 | 0.8805 | 9.0000 | 12.6000 |


### tum_rgbd / rgbd_dataset_freiburg1_xyz / n_frames=80 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0191 | 0.0106 | 0.8009 | 0.2538 | 0.6247 | 0.7921 | 92.7000 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0068 | 0.6196 | 0.4654 | 0.7768 | 0.8805 | 9.0000 | 12.6000 |


### tum_rgbd / rgbd_dataset_freiburg2_xyz / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | se3 | 3.1737 | 0.2473 | 0.2931 | 0.6351 | 0.8656 | 0.9308 | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | se3 | 0.1377 | 0.0106 | 0.2863 | 0.7545 | 0.9065 | 0.9521 | — | — |


### tum_rgbd / rgbd_dataset_freiburg2_xyz / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0035 | 0.0018 | 0.2931 | 0.6351 | 0.8656 | 0.9308 | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.7545 | 0.9065 | 0.9521 | — | — |


### tum_rgbd / rgbd_dataset_freiburg3_long_office_household / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | se3 | 1.8484 | 0.1043 | 0.3607 | 0.7133 | 0.9022 | 0.9510 | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | se3 | 1.1460 | 0.0629 | 0.5094 | 0.7014 | 0.8945 | 0.9465 | — | — |


### tum_rgbd / rgbd_dataset_freiburg3_long_office_household / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0272 | 0.0067 | 0.3607 | 0.7133 | 0.9022 | 0.9510 | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.7014 | 0.8945 | 0.9465 | — | — |


## Table L1-b: 尺度诊断 (Δ_scale = ATE_se3 / ATE_sim3)

Δ_scale 越大 = 该方法的度量尺度越不可信。这不是误差，是单目重建的自由 gauge。

| method | dataset | scene | n_frames | ate_se3 | ate_sim3 | delta_scale | align_scale |
|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | 3.5648 | 0.0191 | 186.7072 | 0.0492 |
| colmap | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | 3.1737 | 0.0035 | 907.5183 | 0.0849 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 1.8484 | 0.0272 | 68.0711 | 0.4804 |
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | 0.0471 | 0.0103 | 4.5800 | 1.3295 |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | 0.1377 | 0.0032 | 43.5371 | 1.8784 |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 1.1460 | 0.0273 | 41.9699 | 3.0337 |

## Table L2#1: 视角数扫描 (viewcount)

固定场景、只改输入帧数（`contiguous_prefix` 采样）。

| method | dataset | scene | n_frames | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | n_registered |
|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 3 | — | — | — | — | — | — | — | — |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 5 | — | — | — | — | — | — | — | — |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 10 | 0.0082 | 0.0085 | 0.2784 | 0.4564 | 0.7232 | 0.8388 | 3.6219 | 10 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 20 | 0.0119 | 0.0108 | 0.2770 | 0.4304 | 0.7856 | 0.8875 | 7.1082 | 20 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 50 | 0.0202 | 0.0080 | 0.3330 | 0.6986 | 0.8943 | 0.9467 | 18.1373 | 50 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 0.0265 | 0.0067 | 0.3582 | 0.7166 | 0.9033 | 0.9515 | 47.3191 | 100 |

## Table L2#2: 帧序敏感性 (frameorder)

打乱帧序后按新顺序重建，再按原帧 id 映射回来评测；`*_perm_agg` = 各次打乱的 mean ± std。

| method | dataset | scene | n_frames | kind | perm_seed | ate | ate_std | rpe_r | rpe_r_std | auc30 | n_perm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | identity | — | 0.0103 | — | 0.6196 | — | 0.8805 | — |
| vggt_perm0 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 0 | 0.0103 | — | 0.6189 | — | 0.8790 | — |

## Table L2#4: 条件量 / 置信度 与误差的相关性 (calibration)

`ate` 列在此表**不是轨迹 ATE**，是 pair 混合误差（0.5·rot + 0.5·trans_dir，单位：度）的中位数。ρ 为 Spearman（负数 = 该量越“像坏对”越大，越接近 +1 越好）。

| method | dataset | scene | split | n_pairs | err_mix_median_deg | conf_rho | overlap_rho | parallax_rho | relrot_rho | ause_conf | ause_overlap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt_calib | tum_rgbd | rgbd_dataset_freiburg1_xyz | report | 140 | 1.9096 | -0.1308 | 0.3748 | -0.4732 | -0.1815 | 0.4126 | 0.6564 |

## Table L3: 门控 BA 消融

`ratio_base` = ATE / ATE(同场景 none)；> 5 判 collapse（协议硬规则，`uncond` 是必报负结果）。所有变体的优化器输入只有网络输出，GT 只在评测端出现（`gt_used_in_optimizer=False`）。

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc30 | base_ate | ratio_base | g_mean | g_kept | collapse |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0068 | 0.6196 | 0.8805 | 0.0103 | 1.0000 | 0.0000 | — |  |
| vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.9521 | 0.0032 | 1.0000 | 0.0000 | — |  |
| vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.9465 | 0.0273 | 1.0000 | 0.0000 | — |  |
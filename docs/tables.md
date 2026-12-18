# Auto-generated tables

source: `results` — 738 records (主表已按 R2 规则剔除 dev_scenes)
| 实验族 | 行数 |
|---|---|
| depth | 22 |
| geo | 0 |
| l1 | 66 |
| l2_calib | 12 |
| l2_frameorder | 12 |
| l2_viewcount | 24 |
| l3 | 320 |

（已排除 24 条 dev-only 原型记录：['gated_lm']，不进报告）


## Table L1: pose 基线主表 (ATE / RPE / AUC)


主口径 `align=sim3`；`align=se3` 行是诊断列，不与主口径比较；已剔除 `dev_scenes`（见文末附录）。


### Table L1-summary: report_scenes 汇总 (align=sim3)

| dataset | method | n_scenes | reg_frames | mean_ate_m ↓ | median_ate_m ↓ | mean_rpe_t_m ↓ | mean_rpe_r_deg ↓ | mean_auc5 ↑ | mean_auc15 ↑ | mean_auc30 ↑ | mean_runtime_s ↓ | peak_vram_gb ↓ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 7scenes | colmap | 6 | 598/600 | 0.0735 | 0.0702 | 0.0333 | 1.3537 | 0.3025 | 0.6823 | 0.8268 | 28.4703 | 0.0000 |
| 7scenes | vggt | 6 | 600/600 | 0.0738 | 0.0647 | 0.0349 | 1.5494 | 0.3041 | 0.6736 | 0.8208 | 12.6473 | 13.9909 |
| 7scenes | vggt_omega | 6 | 600/600 | 0.0704 | 0.0685 | 0.0316 | 1.4870 | 0.3193 | 0.6869 | 0.8299 | 4.0877 | 11.8611 |
| tum_rgbd | colmap | 3 | 280/280 | 0.0166 | 0.0191 | 0.0064 | 0.4849 | 0.5341 | 0.7975 | 0.8913 | 74.8794 | 0.0000 |
| tum_rgbd | vggt | 3 | 280/280 | 0.0136 | 0.0103 | 0.0058 | 0.4718 | 0.6404 | 0.8593 | 0.9264 | 11.3805 | 13.9903 |
| tum_rgbd | vggt_omega | 3 | 280/280 | 0.0088 | 0.0101 | 0.0052 | 0.4351 | 0.6710 | 0.8752 | 0.9356 | 3.7065 | 11.8638 |


### 7scenes / fire / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | fire | 100 | se3 | 2.9295 | 0.9912 | 0.7159 | 0.4485 | 0.7995 | 0.8991 | 23.2626 | 0.0000 |
| vggt | 7scenes | fire | 100 | se3 | 0.3398 | 0.1151 | 0.7830 | 0.4422 | 0.8060 | 0.9028 | 12.5624 | 13.9909 |
| vggt_omega | 7scenes | fire | 100 | se3 | 0.3427 | 0.1164 | 0.7889 | 0.4245 | 0.7995 | 0.8997 | 4.5702 | 11.8568 |


### 7scenes / fire / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | fire | 100 | sim3 | 0.0342 | 0.0162 | 0.7159 | 0.4485 | 0.7995 | 0.8991 | 23.2626 | 0.0000 |
| vggt | 7scenes | fire | 100 | sim3 | 0.0268 | 0.0121 | 0.7830 | 0.4422 | 0.8060 | 0.9028 | 12.5624 | 13.9909 |
| vggt_omega | 7scenes | fire | 100 | sim3 | 0.0276 | 0.0091 | 0.7889 | 0.4245 | 0.7995 | 0.8997 | 4.5702 | 11.8568 |


### 7scenes / heads / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | heads | 100 | se3 | 3.0892 | 0.4418 | 0.6295 | 0.4165 | 0.7863 | 0.8921 | 11.5586 | 0.0000 |
| vggt | 7scenes | heads | 100 | se3 | 0.0475 | 0.0097 | 0.5884 | 0.5235 | 0.8297 | 0.9145 | 12.3592 | 13.9909 |
| vggt_omega | 7scenes | heads | 100 | se3 | 0.0202 | 0.0064 | 0.5370 | 0.5875 | 0.8559 | 0.9279 | 3.9656 | 11.8611 |


### 7scenes / heads / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | heads | 100 | sim3 | 0.0199 | 0.0073 | 0.6295 | 0.4165 | 0.7863 | 0.8921 | 11.5586 | 0.0000 |
| vggt | 7scenes | heads | 100 | sim3 | 0.0151 | 0.0065 | 0.5884 | 0.5235 | 0.8297 | 0.9145 | 12.3592 | 13.9909 |
| vggt_omega | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0059 | 0.5370 | 0.5875 | 0.8559 | 0.9279 | 3.9656 | 11.8611 |


### 7scenes / office / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | office | 98 | se3 | 2.7021 | 1.4499 | 2.0103 | 0.1946 | 0.5905 | 0.7755 | 13.4747 | 0.0000 |
| vggt | 7scenes | office | 100 | se3 | 0.5450 | 0.3008 | 2.8222 | 0.1356 | 0.5051 | 0.7244 | 12.8760 | 13.9909 |
| vggt_omega | 7scenes | office | 100 | se3 | 0.5658 | 0.3140 | 2.5225 | 0.1723 | 0.5516 | 0.7574 | 3.9869 | 11.8611 |


### 7scenes / office / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | office | 98 | sim3 | 0.1128 | 0.0498 | 2.0103 | 0.1946 | 0.5905 | 0.7755 | 13.4747 | 0.0000 |
| vggt | 7scenes | office | 100 | sim3 | 0.1365 | 0.0636 | 2.8222 | 0.1356 | 0.5051 | 0.7244 | 12.8760 | 13.9909 |
| vggt_omega | 7scenes | office | 100 | sim3 | 0.1118 | 0.0449 | 2.5225 | 0.1723 | 0.5516 | 0.7574 | 3.9869 | 11.8611 |


### 7scenes / pumpkin / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | pumpkin | 100 | se3 | 3.0612 | 0.8725 | 1.5577 | 0.1558 | 0.5291 | 0.7174 | 37.5930 | 0.0000 |
| vggt | 7scenes | pumpkin | 100 | se3 | 0.5322 | 0.1524 | 1.6579 | 0.1362 | 0.5177 | 0.7107 | 12.7211 | 13.9909 |
| vggt_omega | 7scenes | pumpkin | 100 | se3 | 0.5297 | 0.1522 | 1.6362 | 0.1440 | 0.5255 | 0.7178 | 3.9993 | 11.8611 |


### 7scenes / pumpkin / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | pumpkin | 100 | sim3 | 0.1338 | 0.0593 | 1.5577 | 0.1558 | 0.5291 | 0.7174 | 37.5930 | 0.0000 |
| vggt | 7scenes | pumpkin | 100 | sim3 | 0.1348 | 0.0560 | 1.6579 | 0.1362 | 0.5177 | 0.7107 | 12.7211 | 13.9909 |
| vggt_omega | 7scenes | pumpkin | 100 | sim3 | 0.1309 | 0.0560 | 1.6362 | 0.1440 | 0.5255 | 0.7178 | 3.9993 | 11.8611 |


### 7scenes / redkitchen / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | redkitchen | 100 | se3 | 2.2725 | 1.0966 | 2.5567 | 0.2366 | 0.6681 | 0.8270 | 18.7517 | 0.0000 |
| vggt | 7scenes | redkitchen | 100 | se3 | 0.8831 | 0.4425 | 2.7631 | 0.2102 | 0.6443 | 0.8138 | 12.5850 | 13.9909 |
| vggt_omega | 7scenes | redkitchen | 100 | se3 | 0.8962 | 0.4489 | 2.7578 | 0.2091 | 0.6463 | 0.8161 | 4.0034 | 11.8611 |


### 7scenes / redkitchen / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | redkitchen | 100 | sim3 | 0.0859 | 0.0518 | 2.5567 | 0.2366 | 0.6681 | 0.8270 | 18.7517 | 0.0000 |
| vggt | 7scenes | redkitchen | 100 | sim3 | 0.0902 | 0.0541 | 2.7631 | 0.2102 | 0.6443 | 0.8138 | 12.5850 | 13.9909 |
| vggt_omega | 7scenes | redkitchen | 100 | sim3 | 0.0857 | 0.0543 | 2.7578 | 0.2091 | 0.6463 | 0.8161 | 4.0034 | 11.8611 |


### 7scenes / stairs / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | stairs | 100 | se3 | 2.6586 | 0.8367 | 0.6518 | 0.3629 | 0.7204 | 0.8496 | 66.1813 | 0.0000 |
| vggt | 7scenes | stairs | 100 | se3 | 0.5014 | 0.1602 | 0.6819 | 0.3769 | 0.7387 | 0.8585 | 12.7803 | 13.9909 |
| vggt_omega | 7scenes | stairs | 100 | se3 | 0.5048 | 0.1640 | 0.6798 | 0.3782 | 0.7425 | 0.8607 | 4.0010 | 11.8611 |


### 7scenes / stairs / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | stairs | 100 | sim3 | 0.0546 | 0.0154 | 0.6518 | 0.3629 | 0.7204 | 0.8496 | 66.1813 | 0.0000 |
| vggt | 7scenes | stairs | 100 | sim3 | 0.0392 | 0.0174 | 0.6819 | 0.3769 | 0.7387 | 0.8585 | 12.7803 | 13.9909 |
| vggt_omega | 7scenes | stairs | 100 | sim3 | 0.0513 | 0.0198 | 0.6798 | 0.3782 | 0.7425 | 0.8607 | 4.0010 | 11.8611 |


### tum_rgbd / rgbd_dataset_freiburg1_xyz / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | se3 | 3.5648 | 2.0977 | 0.8009 | 0.2538 | 0.6247 | 0.7921 | 92.7000 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | se3 | 0.0471 | 0.0267 | 0.6196 | 0.4654 | 0.7768 | 0.8805 | 9.0000 | 12.6000 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | se3 | 0.0580 | 0.0333 | 0.6446 | 0.4173 | 0.7683 | 0.8788 | 3.1287 | 10.7690 |


### tum_rgbd / rgbd_dataset_freiburg1_xyz / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0191 | 0.0106 | 0.8009 | 0.2538 | 0.6247 | 0.7921 | 92.7000 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0068 | 0.6196 | 0.4654 | 0.7768 | 0.8805 | 9.0000 | 12.6000 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0101 | 0.0074 | 0.6446 | 0.4173 | 0.7683 | 0.8788 | 3.1287 | 10.7690 |


### tum_rgbd / rgbd_dataset_freiburg2_xyz / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | se3 | 3.1737 | 0.2473 | 0.2931 | 0.6351 | 0.8656 | 0.9308 | 92.5038 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | se3 | 0.1377 | 0.0106 | 0.2863 | 0.7545 | 0.9065 | 0.9521 | 12.1627 | 13.9903 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | se3 | 0.0963 | 0.0073 | 0.2789 | 0.7798 | 0.9217 | 0.9605 | 4.0022 | 11.8638 |


### tum_rgbd / rgbd_dataset_freiburg2_xyz / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0035 | 0.0018 | 0.2931 | 0.6351 | 0.8656 | 0.9308 | 92.5038 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.7545 | 0.9065 | 0.9521 | 12.1627 | 13.9903 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0014 | 0.2789 | 0.7798 | 0.9217 | 0.9605 | 4.0022 | 11.8638 |


### tum_rgbd / rgbd_dataset_freiburg3_long_office_household / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | se3 | 1.8484 | 0.1043 | 0.3607 | 0.7133 | 0.9022 | 0.9510 | 39.4344 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | se3 | 1.1460 | 0.0629 | 0.5094 | 0.7014 | 0.8945 | 0.9465 | 12.9788 | 13.9903 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | se3 | 1.1619 | 0.0638 | 0.3817 | 0.8158 | 0.9354 | 0.9675 | 3.9887 | 11.8638 |


### tum_rgbd / rgbd_dataset_freiburg3_long_office_household / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0272 | 0.0067 | 0.3607 | 0.7133 | 0.9022 | 0.9510 | 39.4344 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.7014 | 0.8945 | 0.9465 | 12.9788 | 13.9903 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0136 | 0.0067 | 0.3817 | 0.8158 | 0.9354 | 0.9675 | 3.9887 | 11.8638 |


## Table L1-b: 尺度诊断 (Δ_scale = ATE_se3 / ATE_sim3)

Δ_scale 越大 = 该方法的度量尺度越不可信。这不是误差，是单目重建的自由 gauge。

| method | dataset | scene | n_frames | ate_se3 | ate_sim3 | delta_scale | align_scale |
|---|---|---|---|---|---|---|---|
| colmap | 7scenes | fire | 100 | 2.9295 | 0.0342 | 85.6937 | 0.2045 |
| colmap | 7scenes | heads | 100 | 3.0892 | 0.0199 | 155.0348 | 0.1430 |
| colmap | 7scenes | office | 98 | 2.7021 | 0.1128 | 23.9593 | 0.2586 |
| colmap | 7scenes | pumpkin | 100 | 3.0612 | 0.1338 | 22.8710 | 0.2002 |
| colmap | 7scenes | redkitchen | 100 | 2.2725 | 0.0859 | 26.4575 | 0.3668 |
| colmap | 7scenes | stairs | 100 | 2.6586 | 0.0546 | 48.6900 | 0.2253 |
| colmap | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | 3.5648 | 0.0191 | 186.7072 | 0.0492 |
| colmap | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | 3.1737 | 0.0035 | 907.5183 | 0.0849 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 1.8484 | 0.0272 | 68.0711 | 0.4804 |
| vggt | 7scenes | fire | 100 | 0.3398 | 0.0268 | 12.6776 | 1.8169 |
| vggt | 7scenes | heads | 100 | 0.0475 | 0.0151 | 3.1570 | 0.9196 |
| vggt | 7scenes | office | 100 | 0.5450 | 0.1365 | 3.9925 | 2.2875 |
| vggt | 7scenes | pumpkin | 100 | 0.5322 | 0.1348 | 3.9463 | 3.0550 |
| vggt | 7scenes | redkitchen | 100 | 0.8831 | 0.0902 | 9.7949 | 3.0108 |
| vggt | 7scenes | stairs | 100 | 0.5014 | 0.0392 | 12.7981 | 2.8248 |
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | 0.0471 | 0.0103 | 4.5800 | 1.3295 |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | 0.1377 | 0.0032 | 43.5371 | 1.8784 |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 1.1460 | 0.0273 | 41.9699 | 3.0337 |
| vggt_omega | 7scenes | fire | 100 | 0.3427 | 0.0276 | 12.4036 | 1.8295 |
| vggt_omega | 7scenes | heads | 100 | 0.0202 | 0.0152 | 1.3296 | 0.9748 |
| vggt_omega | 7scenes | office | 100 | 0.5658 | 0.1118 | 5.0595 | 2.4366 |
| vggt_omega | 7scenes | pumpkin | 100 | 0.5297 | 0.1309 | 4.0450 | 3.0310 |
| vggt_omega | 7scenes | redkitchen | 100 | 0.8962 | 0.0857 | 10.4591 | 3.1062 |
| vggt_omega | 7scenes | stairs | 100 | 0.5048 | 0.0513 | 9.8308 | 2.8539 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | 0.0580 | 0.0101 | 5.7362 | 1.4455 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | 0.0963 | 0.0026 | 36.9841 | 1.4858 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 1.1619 | 0.0136 | 85.2862 | 3.1228 |

## Table L1-depth: 几何深度精度 (Structure / Depth, report_scenes)

单目每场景全局中位数尺度对齐（有效范围 `[0.1, 10.0] m`），评测指标 `AbsRel ↓`、`δ₁.₂₅ ↑`、`δ₁.₂₅² ↑`、`RMSE [m] ↓`；仅使用 `report_scenes`，已按 R2 剔除 `dev_scenes`（见文末附录）。


### Table L1-depth-summary: report_scenes 汇总

| dataset | method | n_scenes | mean_abs_rel ↓ | median_abs_rel ↓ | mean_delta_125 ↑ | mean_delta_125_2 ↑ | mean_rmse_m ↓ |
|---|---|---|---|---|---|---|---|
| 7scenes | vggt | 6 | 0.0672 | 0.0629 | 0.9329 | 0.9738 | 0.2425 |
| 7scenes | vggt_omega | 6 | 0.0681 | 0.0681 | 0.9359 | 0.9734 | 0.2775 |
| tum_rgbd | vggt | 3 | 0.0386 | 0.0443 | 0.9618 | 0.9848 | 0.2363 |
| tum_rgbd | vggt_omega | 3 | 0.0288 | 0.0240 | 0.9745 | 0.9890 | 0.1950 |

### Table L1-depth-detail: 逐场景明细

| method | dataset | scene | n_frames | abs_rel ↓ | delta_125 ↑ | delta_125_2 ↑ | rmse_m ↓ | scale_global | abs_rel_per_frame ↓ |
|---|---|---|---|---|---|---|---|---|---|
| vggt | 7scenes | fire | 100 | 0.0551 | 0.9330 | 0.9819 | 0.1741 | 1.8453 | 0.0537 |
| vggt_omega | 7scenes | fire | 100 | 0.0541 | 0.9396 | 0.9840 | 0.1822 | 1.8503 | 0.0530 |
| vggt | 7scenes | heads | 100 | 0.0713 | 0.9426 | 0.9793 | 0.1186 | 0.9192 | 0.0669 |
| vggt_omega | 7scenes | heads | 100 | 0.0702 | 0.9422 | 0.9766 | 0.1226 | 0.9786 | 0.0676 |
| vggt | 7scenes | office | 100 | 0.0576 | 0.9455 | 0.9852 | 0.1981 | 2.4690 | 0.0528 |
| vggt_omega | 7scenes | office | 100 | 0.0555 | 0.9439 | 0.9840 | 0.1982 | 2.5672 | 0.0538 |
| vggt | 7scenes | pumpkin | 100 | 0.0611 | 0.9483 | 0.9773 | 0.3001 | 3.1289 | 0.0596 |
| vggt_omega | 7scenes | pumpkin | 100 | 0.0662 | 0.9600 | 0.9783 | 0.4289 | 3.1103 | 0.0643 |
| vggt | 7scenes | redkitchen | 100 | 0.0647 | 0.9350 | 0.9721 | 0.2676 | 3.0809 | 0.0620 |
| vggt_omega | 7scenes | redkitchen | 100 | 0.0701 | 0.9289 | 0.9678 | 0.3361 | 3.1767 | 0.0684 |
| vggt | 7scenes | stairs | 100 | 0.0933 | 0.8928 | 0.9472 | 0.3965 | 2.9311 | 0.0874 |
| vggt_omega | 7scenes | stairs | 100 | 0.0926 | 0.9007 | 0.9499 | 0.3968 | 2.9445 | 0.0795 |
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | 0.0504 | 0.9396 | 0.9787 | 0.1741 | 1.3511 | 0.0486 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | 0.0240 | 0.9837 | 0.9935 | 0.1142 | 1.4152 | 0.0232 |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | 0.0210 | 0.9872 | 0.9925 | 0.1622 | 1.9071 | 0.0208 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | 0.0223 | 0.9830 | 0.9900 | 0.1741 | 1.4793 | 0.0222 |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 0.0443 | 0.9587 | 0.9831 | 0.3726 | 3.0158 | 0.0385 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 0.0402 | 0.9568 | 0.9834 | 0.2966 | 3.0887 | 0.0387 |

## Table L2#1: 视角数扫描 (viewcount)

固定场景、只改输入帧数（`contiguous_prefix` 采样）。

| method | dataset | scene | n_frames | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | n_registered |
|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt | 7scenes | fire | 3 | 0.0028 | 0.0016 | 1.0293 | 0.2415 | 0.7472 | 0.8735 | 0.9468 | 3 |
| vggt | 7scenes | fire | 5 | 0.0110 | 0.0151 | 0.8276 | 0.1828 | 0.7221 | 0.8612 | 0.4321 | 5 |
| vggt | 7scenes | fire | 10 | 0.0204 | 0.0116 | 0.8254 | 0.4278 | 0.8041 | 0.9021 | 0.5356 | 10 |
| vggt | 7scenes | fire | 20 | 0.0241 | 0.0169 | 0.7830 | 0.3417 | 0.7747 | 0.8873 | 1.2772 | 20 |
| vggt | 7scenes | fire | 50 | 0.0254 | 0.0131 | 0.6131 | 0.4575 | 0.8127 | 0.9063 | 4.4450 | 50 |
| vggt | 7scenes | fire | 100 | 0.0268 | 0.0121 | 0.7830 | 0.4422 | 0.8060 | 0.9028 | 11.6726 | 100 |
| vggt | 7scenes | office | 3 | 0.0082 | 0.0135 | 1.3416 | 0.4638 | 0.8212 | 0.9105 | 0.2899 | 3 |
| vggt | 7scenes | office | 5 | 0.0263 | 0.0210 | 1.2491 | 0.4934 | 0.8277 | 0.9139 | 0.2843 | 5 |
| vggt | 7scenes | office | 10 | 0.0662 | 0.0356 | 2.2863 | 0.1317 | 0.4738 | 0.7058 | 0.8217 | 10 |
| vggt | 7scenes | office | 20 | 0.1046 | 0.0483 | 2.1445 | 0.1041 | 0.4379 | 0.6801 | 1.2353 | 20 |
| vggt | 7scenes | office | 50 | 0.1010 | 0.0484 | 2.9499 | 0.1203 | 0.5022 | 0.7249 | 4.2980 | 50 |
| vggt | 7scenes | office | 100 | 0.1365 | 0.0636 | 2.8222 | 0.1356 | 0.5051 | 0.7244 | 11.9126 | 100 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 3 | — | — | — | — | — | — | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 3 | 0.0018 | 0.0035 | 0.1501 | 0.1118 | 0.6412 | 0.8208 | 0.1574 | 3 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 5 | — | — | — | — | — | — | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 5 | 0.0027 | 0.0043 | 0.1893 | 0.0661 | 0.6752 | 0.8376 | 0.4762 | 5 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 10 | 0.0082 | 0.0085 | 0.2784 | 0.4564 | 0.7232 | 0.8388 | 3.6219 | 10 |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 10 | 0.0048 | 0.0054 | 0.1953 | 0.6253 | 0.8592 | 0.9297 | 0.6376 | 10 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 20 | 0.0119 | 0.0108 | 0.2770 | 0.4304 | 0.7856 | 0.8875 | 7.1082 | 20 |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 20 | 0.0093 | 0.0066 | 0.2592 | 0.6407 | 0.8728 | 0.9365 | 1.2846 | 20 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 50 | 0.0202 | 0.0080 | 0.3330 | 0.6986 | 0.8943 | 0.9467 | 18.1373 | 50 |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 50 | 0.0182 | 0.0065 | 0.3154 | 0.7188 | 0.9042 | 0.9520 | 4.4625 | 50 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 0.0265 | 0.0067 | 0.3582 | 0.7166 | 0.9033 | 0.9515 | 47.3191 | 100 |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 0.0273 | 0.0087 | 0.5094 | 0.7014 | 0.8945 | 0.9465 | 11.9377 | 100 |

## Table L2#2: 帧序敏感性 (frameorder)

打乱帧序后按新顺序重建，再按原帧 id 映射回来评测；`*_perm_agg` = 各次打乱的 mean ± std。

| method | dataset | scene | n_frames | kind | perm_seed | ate | ate_std | rpe_r | rpe_r_std | auc30 | n_perm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | identity | — | 0.0103 | — | 0.6196 | — | 0.8805 | — |
| vggt_perm0 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 0 | 0.0103 | — | 0.6189 | — | 0.8790 | — |
| vggt_perm1 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 1 | 0.0106 | — | 0.6239 | — | 0.8773 | — |
| vggt_perm2 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 2 | 0.0105 | — | 0.6187 | — | 0.8767 | — |
| vggt_perm3 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 3 | 0.0105 | — | 0.6190 | — | 0.8790 | — |
| vggt_perm4 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 4 | 0.0107 | — | 0.6231 | — | 0.8764 | — |
| vggt_perm5 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 5 | 0.0099 | — | 0.6090 | — | 0.8852 | — |
| vggt_perm6 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 6 | 0.0105 | — | 0.6273 | — | 0.8760 | — |
| vggt_perm7 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 7 | 0.0104 | — | 0.6241 | — | 0.8794 | — |
| vggt_perm8 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 8 | 0.0106 | — | 0.6204 | — | 0.8789 | — |
| vggt_perm9 | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | random | 9 | 0.0105 | — | 0.6234 | — | 0.8776 | — |
| vggt_perm_agg | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | aggregate(mean±std) | — | 0.0105 | 0.0002 | 0.6208 | 0.0050 | 0.8785 | 10 |

## Table L2#4: 条件量 / 置信度 与误差的相关性 (calibration)

`ate` 列在此表**不是轨迹 ATE**，是 pair 混合误差（0.5·rot + 0.5·trans_dir，单位：度）的中位数。ρ 为 Spearman 相关系数：`overlap`/`parallax`/`conf` 为负表示值越大、误差越小；`relrot` 为正表示旋转越大、误差越大。已按 R2 剔除 `dev_scenes`（见文末附录）。

| method | dataset | scene | split | n_pairs | err_mix_median_deg | conf_rho | overlap_rho | parallax_rho | relrot_rho | ause_conf | ause_overlap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt_calib | 7scenes | fire | report | 176 | 1.8219 | -0.0423 | 0.0161 | -0.2020 | 0.0558 | 0.3118 | 0.3338 |
| vggt_calib | 7scenes | heads | report | 176 | 2.3608 | -0.1484 | 0.0252 | -0.2349 | 0.0380 | 0.2858 | 0.3764 |
| vggt_calib | 7scenes | office | report | 176 | 5.6695 | -0.3715 | -0.3143 | -0.4308 | 0.4247 | 0.2763 | 0.3218 |
| vggt_calib | 7scenes | pumpkin | report | 176 | 5.6709 | -0.3680 | -0.2049 | -0.5822 | 0.3817 | 0.2885 | 0.4638 |
| vggt_calib | 7scenes | redkitchen | report | 176 | 3.6339 | -0.2000 | -0.0837 | -0.4797 | 0.1523 | 0.3523 | 0.4093 |
| vggt_calib | 7scenes | stairs | report | 176 | 5.1713 | -0.2878 | 0.2324 | -0.6753 | 0.0736 | 0.2137 | 0.4871 |
| vggt_calib | tum_rgbd | rgbd_dataset_freiburg1_xyz | report | 140 | 1.9096 | -0.1308 | 0.3748 | -0.4732 | -0.1815 | 0.4126 | 0.6564 |
| vggt_calib | tum_rgbd | rgbd_dataset_freiburg2_xyz | report | 176 | 1.9950 | 0.0412 | 0.3907 | -0.6777 | -0.3016 | 0.4119 | 0.5710 |
| vggt_calib | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | report | 176 | 1.9000 | -0.0950 | -0.1907 | -0.3354 | 0.0650 | 0.4824 | 0.3692 |

> **Active Dev-Only Gate Summary** (`vggt_gate`): type=`geometric_rules`, min_overlap=0.4788, min_parallax=0.0422, max_rotation_deg=19.91, dev_admit_rate=0.503, dev_scenes=['tum_rgbd/rgbd_dataset_freiburg2_desk', '7scenes/chess']


## Table L3: 门控 BA 消融 (report_scenes)

`ratio_base` = ATE / ATE(同 backbone、同场景 none)；> 5 标记 collapse。`runtime_s` 是 BA refine 优化耗时（不含评测）；`peak_vram_gb=0` 表示 CPU 路径。GT 只在评测端出现（`gt_used_in_optimizer=False`）；已剔除 `dev_scenes`。


### Table L3-summary: 9 个 report 场景中位数汇总

| base_method | variant | n_scenes | median_ate | median_ratio | collapse_count | median_auc5 | median_auc30 | median_g_kept | median_runtime_s |
|---|---|---|---|---|---|---|---|---|---|
| vggt | none | 9 | 0.0273 | 1.0000 | 0 | 0.4422 | 0.8805 | — | 0.0000 |
| vggt | uncond | 9 | 0.1710 | 6.3783 | 6 | 0.0166 | 0.4529 | 1.0000 | 25.6490 |
| vggt | uncond_cauchy | 9 | 0.0273 | 0.9988 | 0 | 0.4432 | 0.8799 | 1.0000 | 32.1820 |
| vggt | gated | 9 | 0.1372 | 2.0226 | 3 | 0.1034 | 0.6857 | 0.6333 | 11.2110 |
| vggt | gated_cauchy | 9 | 0.0272 | 1.0005 | 0 | 0.4424 | 0.8801 | 0.6333 | 14.4410 |
| vggt | conf_gate | 9 | 0.1562 | 3.0243 | 4 | 0.0787 | 0.6197 | 0.6333 | 14.4470 |
| vggt | conf_gate_cauchy | 9 | 0.0272 | 0.9998 | 0 | 0.4430 | 0.8802 | 0.6333 | 16.0270 |
| vggt | uncond_p3d | 9 | 0.0630 | 2.3060 | 1 | 0.1966 | 0.7456 | 1.0000 | 26.7900 |
| vggt | uncond_p3d_cauchy | 9 | 0.0269 | 0.9994 | 0 | 0.4439 | 0.8802 | 1.0000 | 34.6010 |
| vggt | gated_p3d_linear | 9 | 0.0648 | 2.4168 | 0 | 0.2147 | 0.8097 | 0.6333 | 14.9980 |
| vggt | gated_p3d | 9 | 0.0269 | 0.9986 | 0 | 0.4427 | 0.8810 | 0.6333 | 16.9920 |
| vggt | conf_gate_p3d_linear | 9 | 0.0647 | 1.5120 | 0 | 0.2230 | 0.8143 | 0.6333 | 21.0690 |
| vggt | conf_gate_p3d | 9 | 0.0269 | 0.9989 | 0 | 0.4450 | 0.8809 | 0.6333 | 16.8490 |
| vggt_omega | none | 9 | 0.0276 | 1.0000 | 0 | 0.4173 | 0.8788 | — | 0.0000 |
| vggt_omega | uncond | 9 | 0.1515 | 6.3963 | 5 | 0.0115 | 0.4696 | 1.0000 | 21.5970 |
| vggt_omega | uncond_cauchy | 9 | 0.0279 | 1.0015 | 0 | 0.4102 | 0.8773 | 1.0000 | 34.8010 |
| vggt_omega | gated | 9 | 0.1302 | 4.4690 | 3 | 0.1103 | 0.6733 | 0.6750 | 15.7250 |
| vggt_omega | gated_cauchy | 9 | 0.0281 | 0.9993 | 0 | 0.4082 | 0.8772 | 0.6750 | 15.7310 |
| vggt_omega | conf_gate | 9 | 0.1470 | 3.1291 | 4 | 0.1042 | 0.6589 | 0.6750 | 13.2750 |
| vggt_omega | conf_gate_cauchy | 9 | 0.0277 | 0.9997 | 0 | 0.4119 | 0.8778 | 0.6750 | 22.8130 |
| vggt_omega | uncond_p3d | 9 | 0.0643 | 2.4376 | 1 | 0.1495 | 0.7443 | 1.0000 | 29.9340 |
| vggt_omega | uncond_p3d_cauchy | 9 | 0.0280 | 0.9993 | 0 | 0.4155 | 0.8784 | 1.0000 | 38.2580 |
| vggt_omega | gated_p3d_linear | 9 | 0.0623 | 2.2542 | 1 | 0.2134 | 0.8155 | 0.6750 | 11.8600 |
| vggt_omega | gated_p3d | 9 | 0.0280 | 0.9983 | 0 | 0.4122 | 0.8773 | 0.6750 | 13.9450 |
| vggt_omega | conf_gate_p3d_linear | 9 | 0.0644 | 1.5771 | 0 | 0.2159 | 0.8137 | 0.6750 | 16.6830 |
| vggt_omega | conf_gate_p3d | 9 | 0.0277 | 0.9998 | 0 | 0.4169 | 0.8788 | 0.6750 | 13.9630 |

### Table L3-detail: 逐场景明细

| base_method | method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc30 | base_ate | ratio_base | g_mean | g_kept | collapse | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt | vggt_ba_none | 7scenes | fire | 100 | sim3 | 0.0268 | 0.0121 | 0.7830 | 0.9028 | 0.0268 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | fire | 100 | sim3 | 0.1710 | 0.0473 | 2.8315 | 0.5924 | 0.0268 | 6.3783 | 1.0000 | 1.0000 | **COLLAPSE** | 20.9270 | 0.0000 |
| vggt | vggt_ba_uncond_cauchy | 7scenes | fire | 100 | sim3 | 0.0268 | 0.0122 | 0.7816 | 0.9030 | 0.0268 | 1.0008 | 1.0000 | 1.0000 |  | 24.2870 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | fire | 100 | sim3 | 0.0964 | 0.0422 | 2.6639 | 0.7300 | 0.0268 | 3.5952 | 0.8583 | 0.8583 |  | 17.4070 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | fire | 100 | sim3 | 0.0268 | 0.0124 | 0.7797 | 0.9029 | 0.0268 | 1.0009 | 0.8583 | 0.8583 |  | 26.8170 | 0.0000 |
| vggt | vggt_ba_conf_gate | 7scenes | fire | 100 | sim3 | 0.1825 | 0.0699 | 3.4204 | 0.5863 | 0.0268 | 6.8089 | 0.8583 | 0.8583 | **COLLAPSE** | 15.0210 | 0.0000 |
| vggt | vggt_ba_conf_gate_cauchy | 7scenes | fire | 100 | sim3 | 0.0269 | 0.0123 | 0.7856 | 0.9030 | 0.0268 | 1.0025 | 0.8583 | 0.8583 |  | 30.3950 | 0.0000 |
| vggt | vggt_ba_uncond_p3d | 7scenes | fire | 100 | sim3 | 0.0694 | 0.0314 | 2.2690 | 0.8026 | 0.0268 | 2.5880 | 1.0000 | 1.0000 |  | 32.1530 | 0.0000 |
| vggt | vggt_ba_uncond_p3d_cauchy | 7scenes | fire | 100 | sim3 | 0.0269 | 0.0119 | 0.7802 | 0.9032 | 0.0268 | 1.0027 | 1.0000 | 1.0000 |  | 28.0800 | 0.0000 |
| vggt | vggt_ba_gated_p3d_linear | 7scenes | fire | 100 | sim3 | 0.0648 | 0.0355 | 2.5933 | 0.8097 | 0.0268 | 2.4168 | 0.8583 | 0.8583 |  | 38.8000 | 0.0000 |
| vggt | vggt_ba_gated_p3d | 7scenes | fire | 100 | sim3 | 0.0269 | 0.0123 | 0.7843 | 0.9029 | 0.0268 | 1.0039 | 0.8583 | 0.8583 |  | 19.9220 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d_linear | 7scenes | fire | 100 | sim3 | 0.0647 | 0.0420 | 2.4970 | 0.8143 | 0.0268 | 2.4122 | 0.8583 | 0.8583 |  | 37.2780 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d | 7scenes | fire | 100 | sim3 | 0.0269 | 0.0117 | 0.7804 | 0.9034 | 0.0268 | 1.0022 | 0.8583 | 0.8583 |  | 33.2940 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | heads | 100 | sim3 | 0.0151 | 0.0065 | 0.5884 | 0.9145 | 0.0151 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | heads | 100 | sim3 | 0.1198 | 0.0229 | 3.1886 | 0.4529 | 0.0151 | 7.9583 | 1.0000 | 1.0000 | **COLLAPSE** | 27.9940 | 0.0000 |
| vggt | vggt_ba_uncond_cauchy | 7scenes | heads | 100 | sim3 | 0.0147 | 0.0063 | 0.5809 | 0.9155 | 0.0151 | 0.9790 | 1.0000 | 1.0000 |  | 39.0690 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | heads | 100 | sim3 | 0.1372 | 0.0288 | 3.8105 | 0.3944 | 0.0151 | 9.1168 | 0.9417 | 0.9417 | **COLLAPSE** | 35.8520 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | heads | 100 | sim3 | 0.0147 | 0.0063 | 0.5833 | 0.9153 | 0.0151 | 0.9792 | 0.9417 | 0.9417 |  | 32.2170 | 0.0000 |
| vggt | vggt_ba_conf_gate | 7scenes | heads | 100 | sim3 | 0.1084 | 0.0557 | 4.6733 | 0.5659 | 0.0151 | 7.1997 | 0.9417 | 0.9417 | **COLLAPSE** | 25.0240 | 0.0000 |
| vggt | vggt_ba_conf_gate_cauchy | 7scenes | heads | 100 | sim3 | 0.0148 | 0.0063 | 0.5876 | 0.9151 | 0.0151 | 0.9837 | 0.9417 | 0.9417 |  | 34.0830 | 0.0000 |
| vggt | vggt_ba_uncond_p3d | 7scenes | heads | 100 | sim3 | 0.0418 | 0.0159 | 1.8820 | 0.8265 | 0.0151 | 2.7748 | 1.0000 | 1.0000 |  | 26.7900 | 0.0000 |
| vggt | vggt_ba_uncond_p3d_cauchy | 7scenes | heads | 100 | sim3 | 0.0148 | 0.0063 | 0.5855 | 0.9151 | 0.0151 | 0.9832 | 1.0000 | 1.0000 |  | 36.0950 | 0.0000 |
| vggt | vggt_ba_gated_p3d_linear | 7scenes | heads | 100 | sim3 | 0.0404 | 0.0165 | 1.7694 | 0.8338 | 0.0151 | 2.6870 | 0.9417 | 0.9417 |  | 20.6460 | 0.0000 |
| vggt | vggt_ba_gated_p3d | 7scenes | heads | 100 | sim3 | 0.0148 | 0.0063 | 0.5839 | 0.9151 | 0.0151 | 0.9831 | 0.9417 | 0.9417 |  | 33.2370 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d_linear | 7scenes | heads | 100 | sim3 | 0.0452 | 0.0291 | 2.6836 | 0.8331 | 0.0151 | 3.0062 | 0.9417 | 0.9417 |  | 38.5550 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d | 7scenes | heads | 100 | sim3 | 0.0148 | 0.0063 | 0.5896 | 0.9151 | 0.0151 | 0.9852 | 0.9417 | 0.9417 |  | 34.3990 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | office | 100 | sim3 | 0.1365 | 0.0636 | 2.8222 | 0.7244 | 0.1365 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | office | 100 | sim3 | 0.2975 | 0.1193 | 6.5810 | 0.4218 | 0.1365 | 2.1794 | 1.0000 | 1.0000 |  | 23.2590 | 0.0000 |
| vggt | vggt_ba_uncond_cauchy | 7scenes | office | 100 | sim3 | 0.1361 | 0.0632 | 2.8270 | 0.7251 | 0.1365 | 0.9972 | 1.0000 | 1.0000 |  | 32.1820 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | office | 100 | sim3 | 0.1555 | 0.0822 | 4.3374 | 0.6818 | 0.1365 | 1.1391 | 0.2917 | 0.2917 |  | 3.2810 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | office | 100 | sim3 | 0.1363 | 0.0634 | 2.8274 | 0.7248 | 0.1365 | 0.9985 | 0.2917 | 0.2917 |  | 8.3990 | 0.0000 |
| vggt | vggt_ba_conf_gate | 7scenes | office | 100 | sim3 | 0.1562 | 0.0715 | 4.1053 | 0.6794 | 0.1365 | 1.1440 | 0.2917 | 0.2917 |  | 11.4820 | 0.0000 |
| vggt | vggt_ba_conf_gate_cauchy | 7scenes | office | 100 | sim3 | 0.1367 | 0.0634 | 2.8206 | 0.7243 | 0.1365 | 1.0011 | 0.2917 | 0.2917 |  | 9.1730 | 0.0000 |
| vggt | vggt_ba_uncond_p3d | 7scenes | office | 100 | sim3 | 0.1557 | 0.0819 | 3.7419 | 0.6732 | 0.1365 | 1.1405 | 1.0000 | 1.0000 |  | 31.1320 | 0.0000 |
| vggt | vggt_ba_uncond_p3d_cauchy | 7scenes | office | 100 | sim3 | 0.1366 | 0.0633 | 2.8093 | 0.7257 | 0.1365 | 1.0004 | 1.0000 | 1.0000 |  | 35.7420 | 0.0000 |
| vggt | vggt_ba_gated_p3d_linear | 7scenes | office | 100 | sim3 | 0.1591 | 0.0794 | 3.7120 | 0.6724 | 0.1365 | 1.1656 | 0.2917 | 0.2917 |  | 8.6270 | 0.0000 |
| vggt | vggt_ba_gated_p3d | 7scenes | office | 100 | sim3 | 0.1365 | 0.0636 | 2.8187 | 0.7250 | 0.1365 | 0.9998 | 0.2917 | 0.2917 |  | 3.5680 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d_linear | 7scenes | office | 100 | sim3 | 0.1385 | 0.0697 | 3.2377 | 0.7107 | 0.1365 | 1.0148 | 0.2917 | 0.2917 |  | 7.3780 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d | 7scenes | office | 100 | sim3 | 0.1365 | 0.0634 | 2.8152 | 0.7246 | 0.1365 | 0.9996 | 0.2917 | 0.2917 |  | 9.8120 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | pumpkin | 100 | sim3 | 0.1348 | 0.0560 | 1.6579 | 0.7107 | 0.1348 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | pumpkin | 100 | sim3 | 0.2372 | 0.0671 | 2.6223 | 0.4903 | 0.1348 | 1.7591 | 1.0000 | 1.0000 |  | 18.0060 | 0.0000 |
| vggt | vggt_ba_uncond_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1347 | 0.0559 | 1.6497 | 0.7111 | 0.1348 | 0.9990 | 1.0000 | 1.0000 |  | 21.6710 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | pumpkin | 100 | sim3 | 0.1469 | 0.0640 | 2.2816 | 0.6582 | 0.1348 | 1.0897 | 0.6333 | 0.6333 |  | 7.3760 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1349 | 0.0561 | 1.6490 | 0.7104 | 0.1348 | 1.0005 | 0.6333 | 0.6333 |  | 11.7460 | 0.0000 |
| vggt | vggt_ba_conf_gate | 7scenes | pumpkin | 100 | sim3 | 0.1573 | 0.0796 | 2.8031 | 0.6346 | 0.1348 | 1.1665 | 0.6333 | 0.6333 |  | 14.4470 | 0.0000 |
| vggt | vggt_ba_conf_gate_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1348 | 0.0560 | 1.6552 | 0.7110 | 0.1348 | 0.9997 | 0.6333 | 0.6333 |  | 16.0270 | 0.0000 |
| vggt | vggt_ba_uncond_p3d | 7scenes | pumpkin | 100 | sim3 | 0.1497 | 0.0658 | 2.4054 | 0.6595 | 0.1348 | 1.1099 | 1.0000 | 1.0000 |  | 20.5950 | 0.0000 |
| vggt | vggt_ba_uncond_p3d_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1348 | 0.0556 | 1.6534 | 0.7108 | 0.1348 | 1.0000 | 1.0000 | 1.0000 |  | 15.5740 | 0.0000 |
| vggt | vggt_ba_gated_p3d_linear | 7scenes | pumpkin | 100 | sim3 | 0.1449 | 0.0739 | 2.5411 | 0.6592 | 0.1348 | 1.0743 | 0.6333 | 0.6333 |  | 14.9980 | 0.0000 |
| vggt | vggt_ba_gated_p3d | 7scenes | pumpkin | 100 | sim3 | 0.1348 | 0.0559 | 1.6567 | 0.7106 | 0.1348 | 0.9998 | 0.6333 | 0.6333 |  | 11.4380 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d_linear | 7scenes | pumpkin | 100 | sim3 | 0.1581 | 0.0773 | 2.5567 | 0.6488 | 0.1348 | 1.1724 | 0.6333 | 0.6333 |  | 24.1690 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d | 7scenes | pumpkin | 100 | sim3 | 0.1348 | 0.0559 | 1.6588 | 0.7110 | 0.1348 | 0.9995 | 0.6333 | 0.6333 |  | 16.8490 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | redkitchen | 100 | sim3 | 0.0902 | 0.0541 | 2.7631 | 0.8138 | 0.0902 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | redkitchen | 100 | sim3 | 0.4880 | 0.1928 | 8.6969 | 0.2632 | 0.0902 | 5.4122 | 1.0000 | 1.0000 | **COLLAPSE** | 34.1480 | 0.0000 |
| vggt | vggt_ba_uncond_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0900 | 0.0539 | 2.7652 | 0.8141 | 0.0902 | 0.9982 | 1.0000 | 1.0000 |  | 24.6550 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | redkitchen | 100 | sim3 | 0.1503 | 0.0890 | 4.5531 | 0.7228 | 0.0902 | 1.6665 | 0.3750 | 0.3750 |  | 7.5520 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0902 | 0.0539 | 2.7631 | 0.8138 | 0.0902 | 1.0006 | 0.3750 | 0.3750 |  | 12.9770 | 0.0000 |
| vggt | vggt_ba_conf_gate | 7scenes | redkitchen | 100 | sim3 | 0.2727 | 0.1709 | 6.3556 | 0.6197 | 0.0902 | 3.0243 | 0.3750 | 0.3750 |  | 8.2770 | 0.0000 |
| vggt | vggt_ba_conf_gate_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0901 | 0.0543 | 2.7635 | 0.8138 | 0.0902 | 0.9998 | 0.3750 | 0.3750 |  | 13.8380 | 0.0000 |
| vggt | vggt_ba_uncond_p3d | 7scenes | redkitchen | 100 | sim3 | 0.1368 | 0.0911 | 4.8496 | 0.7214 | 0.0902 | 1.5169 | 1.0000 | 1.0000 |  | 40.5550 | 0.0000 |
| vggt | vggt_ba_uncond_p3d_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0894 | 0.0537 | 2.7636 | 0.8142 | 0.0902 | 0.9915 | 1.0000 | 1.0000 |  | 34.6010 | 0.0000 |
| vggt | vggt_ba_gated_p3d_linear | 7scenes | redkitchen | 100 | sim3 | 0.1420 | 0.0825 | 3.9918 | 0.7431 | 0.0902 | 1.5754 | 0.3750 | 0.3750 |  | 14.6370 | 0.0000 |
| vggt | vggt_ba_gated_p3d | 7scenes | redkitchen | 100 | sim3 | 0.0897 | 0.0538 | 2.7639 | 0.8138 | 0.0902 | 0.9945 | 0.3750 | 0.3750 |  | 13.5970 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d_linear | 7scenes | redkitchen | 100 | sim3 | 0.1363 | 0.0903 | 4.1288 | 0.7525 | 0.0902 | 1.5120 | 0.3750 | 0.3750 |  | 13.7420 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d | 7scenes | redkitchen | 100 | sim3 | 0.0899 | 0.0542 | 2.7638 | 0.8139 | 0.0902 | 0.9973 | 0.3750 | 0.3750 |  | 12.7180 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | stairs | 100 | sim3 | 0.0392 | 0.0174 | 0.6819 | 0.8585 | 0.0392 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | stairs | 100 | sim3 | 0.1137 | 0.0347 | 1.9016 | 0.6109 | 0.0392 | 2.9028 | 1.0000 | 1.0000 |  | 25.3380 | 0.0000 |
| vggt | vggt_ba_uncond_cauchy | 7scenes | stairs | 100 | sim3 | 0.0390 | 0.0171 | 0.6818 | 0.8597 | 0.0392 | 0.9952 | 1.0000 | 1.0000 |  | 37.8280 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | stairs | 100 | sim3 | 0.0792 | 0.0494 | 1.8537 | 0.7378 | 0.0392 | 2.0226 | 0.4750 | 0.4750 |  | 11.2110 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | stairs | 100 | sim3 | 0.0391 | 0.0174 | 0.6827 | 0.8584 | 0.0392 | 0.9993 | 0.4750 | 0.4750 |  | 14.4410 | 0.0000 |
| vggt | vggt_ba_conf_gate | 7scenes | stairs | 100 | sim3 | 0.0794 | 0.0357 | 1.8162 | 0.7352 | 0.0392 | 2.0270 | 0.4750 | 0.4750 |  | 9.3220 | 0.0000 |
| vggt | vggt_ba_conf_gate_cauchy | 7scenes | stairs | 100 | sim3 | 0.0391 | 0.0173 | 0.6759 | 0.8589 | 0.0392 | 0.9990 | 0.4750 | 0.4750 |  | 16.6080 | 0.0000 |
| vggt | vggt_ba_uncond_p3d | 7scenes | stairs | 100 | sim3 | 0.0520 | 0.0238 | 1.1725 | 0.8155 | 0.0392 | 1.3263 | 1.0000 | 1.0000 |  | 20.4640 | 0.0000 |
| vggt | vggt_ba_uncond_p3d_cauchy | 7scenes | stairs | 100 | sim3 | 0.0385 | 0.0172 | 0.6818 | 0.8603 | 0.0392 | 0.9831 | 1.0000 | 1.0000 |  | 31.7430 | 0.0000 |
| vggt | vggt_ba_gated_p3d_linear | 7scenes | stairs | 100 | sim3 | 0.0540 | 0.0256 | 1.4324 | 0.8100 | 0.0392 | 1.3779 | 0.4750 | 0.4750 |  | 8.8710 | 0.0000 |
| vggt | vggt_ba_gated_p3d | 7scenes | stairs | 100 | sim3 | 0.0388 | 0.0177 | 0.6805 | 0.8592 | 0.0392 | 0.9893 | 0.4750 | 0.4750 |  | 16.9920 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d_linear | 7scenes | stairs | 100 | sim3 | 0.0445 | 0.0228 | 1.2678 | 0.8373 | 0.0392 | 1.1353 | 0.4750 | 0.4750 |  | 20.4100 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d | 7scenes | stairs | 100 | sim3 | 0.0391 | 0.0174 | 0.6762 | 0.8587 | 0.0392 | 0.9975 | 0.4750 | 0.4750 |  | 8.0690 | 0.0000 |
| vggt | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0068 | 0.6196 | 0.8805 | 0.0103 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0806 | 0.0279 | 1.9929 | 0.3581 | 0.0103 | 7.8390 | 1.0000 | 1.0000 | **COLLAPSE** | 25.6490 | 0.0000 |
| vggt | vggt_ba_uncond_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0068 | 0.6389 | 0.8799 | 0.0103 | 1.0038 | 1.0000 | 1.0000 |  | 31.1940 | 0.0000 |
| vggt | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0951 | 0.0389 | 2.3651 | 0.3201 | 0.0103 | 9.2474 | 0.7750 | 0.7750 | **COLLAPSE** | 25.1640 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0069 | 0.6451 | 0.8801 | 0.0103 | 1.0039 | 0.7750 | 0.7750 |  | 28.0580 | 0.0000 |
| vggt | vggt_ba_conf_gate | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0628 | 0.0246 | 2.3806 | 0.4622 | 0.0103 | 6.1125 | 0.7750 | 0.7750 | **COLLAPSE** | 16.4520 | 0.0000 |
| vggt | vggt_ba_conf_gate_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0069 | 0.6282 | 0.8802 | 0.0103 | 1.0027 | 0.7750 | 0.7750 |  | 12.4550 | 0.0000 |
| vggt | vggt_ba_uncond_p3d | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0264 | 0.0200 | 1.3620 | 0.7095 | 0.0103 | 2.5687 | 1.0000 | 1.0000 |  | 29.7540 | 0.0000 |
| vggt | vggt_ba_uncond_p3d_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0067 | 0.6389 | 0.8802 | 0.0103 | 0.9994 | 1.0000 | 1.0000 |  | 37.5710 | 0.0000 |
| vggt | vggt_ba_gated_p3d_linear | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0318 | 0.0249 | 1.8362 | 0.6891 | 0.0103 | 3.0980 | 0.7750 | 0.7750 |  | 16.9260 | 0.0000 |
| vggt | vggt_ba_gated_p3d | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0068 | 0.6415 | 0.8810 | 0.0103 | 0.9986 | 0.7750 | 0.7750 |  | 21.8820 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d_linear | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0280 | 0.0233 | 1.4487 | 0.7011 | 0.0103 | 2.7192 | 0.7750 | 0.7750 |  | 21.0690 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0068 | 0.6311 | 0.8809 | 0.0103 | 0.9989 | 0.7750 | 0.7750 |  | 28.2560 | 0.0000 |
| vggt | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.9521 | 0.0032 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0780 | 0.0233 | 0.9347 | 0.3851 | 0.0032 | 24.6540 | 1.0000 | 1.0000 | **COLLAPSE** | 31.9070 | 0.0000 |
| vggt | vggt_ba_uncond_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0033 | 0.0019 | 0.2875 | 0.9496 | 0.0032 | 1.0397 | 1.0000 | 1.0000 |  | 38.7860 | 0.0000 |
| vggt | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0050 | 0.0035 | 0.3553 | 0.9429 | 0.0032 | 1.5949 | 0.0167 | 0.0167 |  | 0.4450 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0020 | 0.2933 | 0.9513 | 0.0032 | 1.0176 | 0.0167 | 0.0167 |  | 0.6520 | 0.0000 |
| vggt | vggt_ba_conf_gate | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0035 | 0.0027 | 0.3065 | 0.9492 | 0.0032 | 1.1210 | 0.0167 | 0.0167 |  | 0.4280 | 0.0000 |
| vggt | vggt_ba_conf_gate_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.9521 | 0.0032 | 1.0003 | 0.0167 | 0.0167 |  | 0.4570 | 0.0000 |
| vggt | vggt_ba_uncond_p3d | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0246 | 0.0120 | 0.5008 | 0.7456 | 0.0032 | 7.7773 | 1.0000 | 1.0000 | **COLLAPSE** | 26.1470 | 0.0000 |
| vggt | vggt_ba_uncond_p3d_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0033 | 0.0019 | 0.2951 | 0.9498 | 0.0032 | 1.0373 | 1.0000 | 1.0000 |  | 33.0360 | 0.0000 |
| vggt | vggt_ba_gated_p3d_linear | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0089 | 0.0095 | 0.3072 | 0.9312 | 0.0032 | 2.8093 | 0.0167 | 0.0167 |  | 0.8080 | 0.0000 |
| vggt | vggt_ba_gated_p3d | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0018 | 0.2846 | 0.9519 | 0.0032 | 1.0029 | 0.0167 | 0.0167 |  | 1.0260 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d_linear | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0044 | 0.0032 | 0.3098 | 0.9445 | 0.0032 | 1.3980 | 0.0167 | 0.0167 |  | 0.3890 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2871 | 0.9516 | 0.0032 | 1.0061 | 0.0167 | 0.0167 |  | 1.1070 | 0.0000 |
| vggt | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.9465 | 0.0273 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.2406 | 0.0649 | 3.8441 | 0.5800 | 0.0273 | 8.8112 | 1.0000 | 1.0000 | **COLLAPSE** | 27.9100 | 0.0000 |
| vggt | vggt_ba_uncond_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0082 | 0.5063 | 0.9465 | 0.0273 | 0.9988 | 1.0000 | 1.0000 |  | 39.5130 | 0.0000 |
| vggt | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.2382 | 0.1455 | 4.2919 | 0.6857 | 0.0273 | 8.7246 | 0.8500 | 0.8500 | **COLLAPSE** | 15.2190 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0272 | 0.0080 | 0.5031 | 0.9465 | 0.0273 | 0.9967 | 0.8500 | 0.8500 |  | 26.9020 | 0.0000 |
| vggt | vggt_ba_conf_gate | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.3520 | 0.1055 | 4.1052 | 0.4996 | 0.0273 | 12.8911 | 0.8500 | 0.8500 | **COLLAPSE** | 23.0400 | 0.0000 |
| vggt | vggt_ba_conf_gate_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0272 | 0.0082 | 0.5022 | 0.9468 | 0.0273 | 0.9970 | 0.8500 | 0.8500 |  | 28.8360 | 0.0000 |
| vggt | vggt_ba_uncond_p3d | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0630 | 0.0270 | 1.3770 | 0.8661 | 0.0273 | 2.3060 | 1.0000 | 1.0000 |  | 20.7430 | 0.0000 |
| vggt | vggt_ba_uncond_p3d_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0265 | 0.0083 | 0.5059 | 0.9469 | 0.0273 | 0.9696 | 1.0000 | 1.0000 |  | 37.6330 | 0.0000 |
| vggt | vggt_ba_gated_p3d_linear | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0856 | 0.0587 | 1.9862 | 0.8394 | 0.0273 | 3.1366 | 0.8500 | 0.8500 |  | 36.5610 | 0.0000 |
| vggt | vggt_ba_gated_p3d | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0267 | 0.0085 | 0.5050 | 0.9463 | 0.0273 | 0.9778 | 0.8500 | 0.8500 |  | 18.1900 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d_linear | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0777 | 0.0389 | 1.5344 | 0.8526 | 0.0273 | 2.8460 | 0.8500 | 0.8500 |  | 26.9220 | 0.0000 |
| vggt | vggt_ba_conf_gate_p3d | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0267 | 0.0089 | 0.5088 | 0.9464 | 0.0273 | 0.9760 | 0.8500 | 0.8500 |  | 33.4260 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | fire | 100 | sim3 | 0.0276 | 0.0091 | 0.7889 | 0.8997 | 0.0276 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | fire | 100 | sim3 | 0.1767 | 0.0495 | 2.6136 | 0.5996 | 0.0276 | 6.3963 | 1.0000 | 1.0000 | **COLLAPSE** | 16.6040 | 0.0000 |
| vggt_omega | vggt_ba_uncond_cauchy | 7scenes | fire | 100 | sim3 | 0.0279 | 0.0096 | 0.7953 | 0.8997 | 0.0276 | 1.0092 | 1.0000 | 1.0000 |  | 35.5070 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | fire | 100 | sim3 | 0.1246 | 0.0621 | 3.0509 | 0.6733 | 0.0276 | 4.5100 | 0.8667 | 0.8667 |  | 31.5700 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | fire | 100 | sim3 | 0.0281 | 0.0099 | 0.7995 | 0.8993 | 0.0276 | 1.0180 | 0.8667 | 0.8667 |  | 31.8680 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate | 7scenes | fire | 100 | sim3 | 0.1833 | 0.0680 | 3.5923 | 0.5256 | 0.0276 | 6.6327 | 0.8667 | 0.8667 | **COLLAPSE** | 14.0650 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_cauchy | 7scenes | fire | 100 | sim3 | 0.0277 | 0.0095 | 0.7943 | 0.8998 | 0.0276 | 1.0041 | 0.8667 | 0.8667 |  | 23.9340 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d | 7scenes | fire | 100 | sim3 | 0.0673 | 0.0353 | 2.0741 | 0.8088 | 0.0276 | 2.4376 | 1.0000 | 1.0000 |  | 18.4190 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d_cauchy | 7scenes | fire | 100 | sim3 | 0.0280 | 0.0093 | 0.7950 | 0.8995 | 0.0276 | 1.0134 | 1.0000 | 1.0000 |  | 38.9450 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d_linear | 7scenes | fire | 100 | sim3 | 0.0623 | 0.0382 | 2.3735 | 0.8187 | 0.0276 | 2.2542 | 0.8667 | 0.8667 |  | 30.2940 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | 7scenes | fire | 100 | sim3 | 0.0280 | 0.0095 | 0.7927 | 0.8994 | 0.0276 | 1.0121 | 0.8667 | 0.8667 |  | 33.2900 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d_linear | 7scenes | fire | 100 | sim3 | 0.0669 | 0.0346 | 2.1720 | 0.8137 | 0.0276 | 2.4215 | 0.8667 | 0.8667 |  | 32.1320 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d | 7scenes | fire | 100 | sim3 | 0.0277 | 0.0095 | 0.7960 | 0.8998 | 0.0276 | 1.0025 | 0.8667 | 0.8667 |  | 31.7470 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0059 | 0.5370 | 0.9279 | 0.0152 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | heads | 100 | sim3 | 0.1515 | 0.0253 | 3.2430 | 0.3109 | 0.0152 | 9.9477 | 1.0000 | 1.0000 | **COLLAPSE** | 36.2130 | 0.0000 |
| vggt_omega | vggt_ba_uncond_cauchy | 7scenes | heads | 100 | sim3 | 0.0151 | 0.0056 | 0.5377 | 0.9281 | 0.0152 | 0.9933 | 1.0000 | 1.0000 |  | 34.8010 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | heads | 100 | sim3 | 0.1756 | 0.0247 | 3.3763 | 0.2871 | 0.0152 | 11.5347 | 0.9333 | 0.9333 | **COLLAPSE** | 28.7970 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0056 | 0.5350 | 0.9279 | 0.0152 | 0.9954 | 0.9333 | 0.9333 |  | 29.6670 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate | 7scenes | heads | 100 | sim3 | 0.1722 | 0.0518 | 4.3316 | 0.3148 | 0.0152 | 11.3110 | 0.9333 | 0.9333 | **COLLAPSE** | 24.8900 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_cauchy | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0056 | 0.5335 | 0.9278 | 0.0152 | 0.9977 | 0.9333 | 0.9333 |  | 33.1960 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d | 7scenes | heads | 100 | sim3 | 0.0371 | 0.0158 | 1.5933 | 0.8379 | 0.0152 | 2.4376 | 1.0000 | 1.0000 |  | 32.6720 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d_cauchy | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0056 | 0.5366 | 0.9278 | 0.0152 | 0.9987 | 1.0000 | 1.0000 |  | 38.2580 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d_linear | 7scenes | heads | 100 | sim3 | 0.0370 | 0.0149 | 1.5990 | 0.8413 | 0.0152 | 2.4287 | 0.9333 | 0.9333 |  | 31.3930 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0056 | 0.5366 | 0.9279 | 0.0152 | 0.9963 | 0.9333 | 0.9333 |  | 31.9050 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d_linear | 7scenes | heads | 100 | sim3 | 0.0369 | 0.0134 | 1.6633 | 0.8378 | 0.0152 | 2.4203 | 0.9333 | 0.9333 |  | 32.6390 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0056 | 0.5374 | 0.9277 | 0.0152 | 0.9993 | 0.9333 | 0.9333 |  | 36.7880 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | office | 100 | sim3 | 0.1118 | 0.0449 | 2.5225 | 0.7574 | 0.1118 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | office | 100 | sim3 | 0.2761 | 0.1182 | 5.8392 | 0.4696 | 0.1118 | 2.4691 | 1.0000 | 1.0000 |  | 18.4960 | 0.0000 |
| vggt_omega | vggt_ba_uncond_cauchy | 7scenes | office | 100 | sim3 | 0.1120 | 0.0447 | 2.5185 | 0.7572 | 0.1118 | 1.0015 | 1.0000 | 1.0000 |  | 27.0450 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | office | 100 | sim3 | 0.1302 | 0.0764 | 3.5408 | 0.7126 | 0.1118 | 1.1639 | 0.3583 | 0.3583 |  | 12.6330 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | office | 100 | sim3 | 0.1117 | 0.0449 | 2.5204 | 0.7575 | 0.1118 | 0.9993 | 0.3583 | 0.3583 |  | 12.3990 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate | 7scenes | office | 100 | sim3 | 0.1441 | 0.0740 | 3.9902 | 0.6937 | 0.1118 | 1.2883 | 0.3583 | 0.3583 |  | 11.2880 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_cauchy | 7scenes | office | 100 | sim3 | 0.1118 | 0.0448 | 2.5231 | 0.7576 | 0.1118 | 0.9997 | 0.3583 | 0.3583 |  | 11.2290 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d | 7scenes | office | 100 | sim3 | 0.1285 | 0.0609 | 3.5563 | 0.7068 | 0.1118 | 1.1488 | 1.0000 | 1.0000 |  | 21.4550 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d_cauchy | 7scenes | office | 100 | sim3 | 0.1118 | 0.0448 | 2.5176 | 0.7575 | 0.1118 | 0.9993 | 1.0000 | 1.0000 |  | 17.9560 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d_linear | 7scenes | office | 100 | sim3 | 0.1427 | 0.0774 | 3.5432 | 0.6888 | 0.1118 | 1.2761 | 0.3583 | 0.3583 |  | 8.4020 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | 7scenes | office | 100 | sim3 | 0.1116 | 0.0450 | 2.5219 | 0.7575 | 0.1118 | 0.9983 | 0.3583 | 0.3583 |  | 12.7660 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d_linear | 7scenes | office | 100 | sim3 | 0.1188 | 0.0542 | 3.3287 | 0.7227 | 0.1118 | 1.0623 | 0.3583 | 0.3583 |  | 10.4240 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d | 7scenes | office | 100 | sim3 | 0.1117 | 0.0448 | 2.5234 | 0.7576 | 0.1118 | 0.9989 | 0.3583 | 0.3583 |  | 9.1260 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | pumpkin | 100 | sim3 | 0.1309 | 0.0560 | 1.6362 | 0.7178 | 0.1309 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | pumpkin | 100 | sim3 | 0.1804 | 0.0744 | 2.9687 | 0.6040 | 0.1309 | 1.3779 | 1.0000 | 1.0000 |  | 23.1820 | 0.0000 |
| vggt_omega | vggt_ba_uncond_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1312 | 0.0567 | 1.6362 | 0.7173 | 0.1309 | 1.0019 | 1.0000 | 1.0000 |  | 25.6040 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | pumpkin | 100 | sim3 | 0.2434 | 0.1216 | 4.2113 | 0.5066 | 0.1309 | 1.8585 | 0.6750 | 0.6750 |  | 6.5840 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1310 | 0.0561 | 1.6366 | 0.7175 | 0.1309 | 1.0001 | 0.6750 | 0.6750 |  | 15.8930 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate | 7scenes | pumpkin | 100 | sim3 | 0.1470 | 0.0703 | 2.6917 | 0.6589 | 0.1309 | 1.1229 | 0.6750 | 0.6750 |  | 22.0540 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1310 | 0.0561 | 1.6378 | 0.7175 | 0.1309 | 1.0005 | 0.6750 | 0.6750 |  | 22.8130 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d | 7scenes | pumpkin | 100 | sim3 | 0.1449 | 0.0700 | 2.4942 | 0.6742 | 0.1309 | 1.1062 | 1.0000 | 1.0000 |  | 37.4110 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1312 | 0.0562 | 1.6350 | 0.7174 | 0.1309 | 1.0022 | 1.0000 | 1.0000 |  | 37.0410 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d_linear | 7scenes | pumpkin | 100 | sim3 | 0.1519 | 0.0889 | 3.4390 | 0.6443 | 0.1309 | 1.1603 | 0.6750 | 0.6750 |  | 11.8600 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | 7scenes | pumpkin | 100 | sim3 | 0.1310 | 0.0561 | 1.6367 | 0.7174 | 0.1309 | 1.0005 | 0.6750 | 0.6750 |  | 7.8940 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d_linear | 7scenes | pumpkin | 100 | sim3 | 0.1545 | 0.0795 | 3.1326 | 0.6648 | 0.1309 | 1.1797 | 0.6750 | 0.6750 |  | 25.9410 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d | 7scenes | pumpkin | 100 | sim3 | 0.1310 | 0.0562 | 1.6376 | 0.7177 | 0.1309 | 1.0000 | 0.6750 | 0.6750 |  | 8.2480 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | redkitchen | 100 | sim3 | 0.0857 | 0.0543 | 2.7578 | 0.8161 | 0.0857 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | redkitchen | 100 | sim3 | 0.4270 | 0.1911 | 8.5623 | 0.2937 | 0.0857 | 4.9834 | 1.0000 | 1.0000 |  | 22.5290 | 0.0000 |
| vggt_omega | vggt_ba_uncond_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0860 | 0.0546 | 2.7599 | 0.8156 | 0.0857 | 1.0038 | 1.0000 | 1.0000 |  | 33.5220 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | redkitchen | 100 | sim3 | 0.1605 | 0.0970 | 5.5903 | 0.7126 | 0.0857 | 1.8733 | 0.3917 | 0.3917 |  | 7.7300 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0858 | 0.0543 | 2.7582 | 0.8158 | 0.0857 | 1.0011 | 0.3917 | 0.3917 |  | 12.9930 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate | 7scenes | redkitchen | 100 | sim3 | 0.2681 | 0.2340 | 9.5481 | 0.6533 | 0.0857 | 3.1291 | 0.3917 | 0.3917 |  | 10.6610 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0857 | 0.0543 | 2.7568 | 0.8160 | 0.0857 | 1.0003 | 0.3917 | 0.3917 |  | 14.8470 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d | 7scenes | redkitchen | 100 | sim3 | 0.1230 | 0.0794 | 4.1783 | 0.7443 | 0.0857 | 1.4356 | 1.0000 | 1.0000 |  | 36.7790 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0858 | 0.0546 | 2.7623 | 0.8159 | 0.0857 | 1.0018 | 1.0000 | 1.0000 |  | 25.4570 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d_linear | 7scenes | redkitchen | 100 | sim3 | 0.1136 | 0.0714 | 3.4401 | 0.7665 | 0.0857 | 1.3253 | 0.3917 | 0.3917 |  | 8.5420 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | 7scenes | redkitchen | 100 | sim3 | 0.0856 | 0.0542 | 2.7568 | 0.8162 | 0.0857 | 0.9988 | 0.3917 | 0.3917 |  | 13.9450 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d_linear | 7scenes | redkitchen | 100 | sim3 | 0.1351 | 0.0908 | 4.8794 | 0.7361 | 0.0857 | 1.5771 | 0.3917 | 0.3917 |  | 10.0560 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d | 7scenes | redkitchen | 100 | sim3 | 0.0857 | 0.0543 | 2.7559 | 0.8159 | 0.0857 | 1.0002 | 0.3917 | 0.3917 |  | 13.9630 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | stairs | 100 | sim3 | 0.0513 | 0.0198 | 0.6798 | 0.8607 | 0.0513 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | stairs | 100 | sim3 | 0.0749 | 0.0244 | 1.7454 | 0.6668 | 0.0513 | 1.4582 | 1.0000 | 1.0000 |  | 18.4240 | 0.0000 |
| vggt_omega | vggt_ba_uncond_cauchy | 7scenes | stairs | 100 | sim3 | 0.0505 | 0.0176 | 0.6886 | 0.8621 | 0.0513 | 0.9844 | 1.0000 | 1.0000 |  | 32.3710 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | stairs | 100 | sim3 | 0.0693 | 0.0354 | 1.7543 | 0.7649 | 0.0513 | 1.3494 | 0.4750 | 0.4750 |  | 15.7250 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | stairs | 100 | sim3 | 0.0510 | 0.0183 | 0.6848 | 0.8616 | 0.0513 | 0.9929 | 0.4750 | 0.4750 |  | 13.6990 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate | 7scenes | stairs | 100 | sim3 | 0.0765 | 0.0334 | 2.3326 | 0.7305 | 0.0513 | 1.4899 | 0.4750 | 0.4750 |  | 11.5810 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_cauchy | 7scenes | stairs | 100 | sim3 | 0.0513 | 0.0196 | 0.6809 | 0.8611 | 0.0513 | 0.9988 | 0.4750 | 0.4750 |  | 16.8480 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d | 7scenes | stairs | 100 | sim3 | 0.0643 | 0.0298 | 1.6763 | 0.7882 | 0.0513 | 1.2520 | 1.0000 | 1.0000 |  | 39.6980 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d_cauchy | 7scenes | stairs | 100 | sim3 | 0.0509 | 0.0183 | 0.6856 | 0.8611 | 0.0513 | 0.9914 | 1.0000 | 1.0000 |  | 28.8350 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d_linear | 7scenes | stairs | 100 | sim3 | 0.0594 | 0.0305 | 1.6588 | 0.8155 | 0.0513 | 1.1576 | 0.4750 | 0.4750 |  | 11.3180 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | 7scenes | stairs | 100 | sim3 | 0.0510 | 0.0186 | 0.6827 | 0.8611 | 0.0513 | 0.9928 | 0.4750 | 0.4750 |  | 12.8810 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d_linear | 7scenes | stairs | 100 | sim3 | 0.0583 | 0.0258 | 1.3532 | 0.8226 | 0.0513 | 1.1352 | 0.4750 | 0.4750 |  | 13.5670 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d | 7scenes | stairs | 100 | sim3 | 0.0513 | 0.0196 | 0.6798 | 0.8608 | 0.0513 | 0.9998 | 0.4750 | 0.4750 |  | 18.1170 | 0.0000 |
| vggt_omega | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0101 | 0.0074 | 0.6446 | 0.8788 | 0.0101 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.1017 | 0.0404 | 2.7047 | 0.2855 | 0.0101 | 10.0520 | 1.0000 | 1.0000 | **COLLAPSE** | 21.5970 | 0.0000 |
| vggt_omega | vggt_ba_uncond_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0099 | 0.0071 | 0.6898 | 0.8773 | 0.0101 | 0.9813 | 1.0000 | 1.0000 |  | 36.2250 | 0.0000 |
| vggt_omega | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0994 | 0.0445 | 2.3894 | 0.3317 | 0.0101 | 9.8241 | 0.7917 | 0.7917 | **COLLAPSE** | 17.1580 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0100 | 0.0070 | 0.6753 | 0.8772 | 0.0101 | 0.9845 | 0.7917 | 0.7917 |  | 15.7310 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0677 | 0.0373 | 2.5030 | 0.4765 | 0.0101 | 6.6955 | 0.7917 | 0.7917 | **COLLAPSE** | 13.4980 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0099 | 0.0070 | 0.6642 | 0.8778 | 0.0101 | 0.9802 | 0.7917 | 0.7917 |  | 26.2660 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0327 | 0.0196 | 1.4664 | 0.6780 | 0.0101 | 3.2319 | 1.0000 | 1.0000 |  | 25.0710 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0100 | 0.0071 | 0.6812 | 0.8784 | 0.0101 | 0.9851 | 1.0000 | 1.0000 |  | 39.0660 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d_linear | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0428 | 0.0255 | 1.8335 | 0.6223 | 0.0101 | 4.2292 | 0.7917 | 0.7917 |  | 32.9270 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0100 | 0.0070 | 0.6803 | 0.8773 | 0.0101 | 0.9887 | 0.7917 | 0.7917 |  | 23.6880 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d_linear | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0378 | 0.0256 | 2.0428 | 0.6639 | 0.0101 | 3.7420 | 0.7917 | 0.7917 |  | 16.6830 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0100 | 0.0072 | 0.6643 | 0.8788 | 0.0101 | 0.9885 | 0.7917 | 0.7917 |  | 12.1000 | 0.0000 |
| vggt_omega | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0014 | 0.2789 | 0.9605 | 0.0026 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0911 | 0.0171 | 0.8453 | 0.3270 | 0.0026 | 34.9862 | 1.0000 | 1.0000 | **COLLAPSE** | 36.8920 | 0.0000 |
| vggt_omega | vggt_ba_uncond_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0028 | 0.0017 | 0.2921 | 0.9557 | 0.0026 | 1.0865 | 1.0000 | 1.0000 |  | 35.1240 | 0.0000 |
| vggt_omega | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0116 | 0.0115 | 0.5846 | 0.9295 | 0.0026 | 4.4690 | 0.0250 | 0.0250 |  | 0.6790 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0015 | 0.2810 | 0.9597 | 0.0026 | 1.0108 | 0.0250 | 0.0250 |  | 1.3010 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0034 | 0.0023 | 0.3346 | 0.9545 | 0.0026 | 1.3208 | 0.0250 | 0.0250 |  | 0.9110 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0015 | 0.2801 | 0.9602 | 0.0026 | 1.0110 | 0.0250 | 0.0250 |  | 1.1330 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0369 | 0.0175 | 0.7208 | 0.7105 | 0.0026 | 14.1684 | 1.0000 | 1.0000 | **COLLAPSE** | 29.9340 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0028 | 0.0017 | 0.2967 | 0.9564 | 0.0026 | 1.0777 | 1.0000 | 1.0000 |  | 39.3390 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d_linear | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0107 | 0.0106 | 0.5285 | 0.9276 | 0.0026 | 4.0932 | 0.0250 | 0.0250 |  | 0.6540 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0015 | 0.2793 | 0.9598 | 0.0026 | 1.0109 | 0.0250 | 0.0250 |  | 1.1040 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d_linear | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0036 | 0.0027 | 0.3295 | 0.9530 | 0.0026 | 1.3912 | 0.0250 | 0.0250 |  | 0.6820 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0015 | 0.2815 | 0.9601 | 0.0026 | 1.0145 | 0.0250 | 0.0250 |  | 0.5640 | 0.0000 |
| vggt_omega | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0136 | 0.0067 | 0.3817 | 0.9675 | 0.0136 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.1064 | 0.0317 | 1.7425 | 0.7857 | 0.0136 | 7.8066 | 1.0000 | 1.0000 | **COLLAPSE** | 16.9990 | 0.0000 |
| vggt_omega | vggt_ba_uncond_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0131 | 0.0057 | 0.3803 | 0.9684 | 0.0136 | 0.9611 | 1.0000 | 1.0000 |  | 36.0930 | 0.0000 |
| vggt_omega | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.2216 | 0.1143 | 4.0700 | 0.6674 | 0.0136 | 16.2648 | 0.8333 | 0.8333 | **COLLAPSE** | 21.5100 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0131 | 0.0061 | 0.3817 | 0.9684 | 0.0136 | 0.9619 | 0.8333 | 0.8333 |  | 24.1570 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.2092 | 0.0944 | 3.4877 | 0.6989 | 0.0136 | 15.3566 | 0.8333 | 0.8333 | **COLLAPSE** | 13.2750 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0132 | 0.0059 | 0.3843 | 0.9680 | 0.0136 | 0.9680 | 0.8333 | 0.8333 |  | 30.5080 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0483 | 0.0201 | 1.0367 | 0.9045 | 0.0136 | 3.5417 | 1.0000 | 1.0000 |  | 25.6880 | 0.0000 |
| vggt_omega | vggt_ba_uncond_p3d_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0134 | 0.0059 | 0.3816 | 0.9675 | 0.0136 | 0.9805 | 1.0000 | 1.0000 |  | 40.6110 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d_linear | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0758 | 0.0409 | 1.5510 | 0.8585 | 0.0136 | 5.5608 | 0.8333 | 0.8333 | **COLLAPSE** | 36.3410 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0134 | 0.0059 | 0.3836 | 0.9674 | 0.0136 | 0.9846 | 0.8333 | 0.8333 |  | 32.7690 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d_linear | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0644 | 0.0346 | 1.4790 | 0.8854 | 0.0136 | 4.7280 | 0.8333 | 0.8333 |  | 35.5610 | 0.0000 |
| vggt_omega | vggt_ba_conf_gate_p3d | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0134 | 0.0062 | 0.3880 | 0.9672 | 0.0136 | 0.9829 | 0.8333 | 0.8333 |  | 32.2890 | 0.0000 |

## Table: geometry (DTU protocol)

暂无数据：DTU 完整集下载返回 HTTP 404（`eval_protocol.yaml` 中标记为 `blocked`），按评分标准 A2 如实报告，不伪造数据。


## Appendix: dev_scenes (仅用于门控阈值标定，禁止进入报告主表)


### Appendix L1 (dev_scenes)

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | chess | 100 | se3 | 2.7662 | 1.2756 | 1.0616 | 0.4346 | 0.7838 | 0.8900 | 15.6250 | 0.0000 |
| vggt | 7scenes | chess | 100 | se3 | 0.4897 | 0.2196 | 1.2078 | 0.4063 | 0.7741 | 0.8853 | 12.6219 | 13.9903 |
| vggt_omega | 7scenes | chess | 100 | se3 | 0.4852 | 0.2175 | 1.1911 | 0.4138 | 0.7794 | 0.8883 | 4.4625 | 11.8568 |
| colmap | 7scenes | chess | 100 | sim3 | 0.0435 | 0.0214 | 1.0616 | 0.4346 | 0.7838 | 0.8900 | 15.6250 | 0.0000 |
| vggt | 7scenes | chess | 100 | sim3 | 0.0435 | 0.0193 | 1.2078 | 0.4063 | 0.7741 | 0.8853 | 12.6219 | 13.9903 |
| vggt_omega | 7scenes | chess | 100 | sim3 | 0.0422 | 0.0185 | 1.1911 | 0.4138 | 0.7794 | 0.8883 | 4.4625 | 11.8568 |
| colmap | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | se3 | 2.1658 | 0.2237 | 0.4476 | 0.7288 | 0.9058 | 0.9526 | 48.6488 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | se3 | 1.0796 | 0.1122 | 0.4651 | 0.7052 | 0.8897 | 0.9437 | 13.3292 | 13.9903 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | se3 | 1.0587 | 0.1106 | 0.4389 | 0.7153 | 0.9016 | 0.9504 | 4.0100 | 11.8638 |
| colmap | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0224 | 0.0052 | 0.4476 | 0.7288 | 0.9058 | 0.9526 | 48.6488 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0208 | 0.0053 | 0.4651 | 0.7052 | 0.8897 | 0.9437 | 13.3292 | 13.9903 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0116 | 0.0045 | 0.4389 | 0.7153 | 0.9016 | 0.9504 | 4.0100 | 11.8638 |

### Appendix L1-depth (dev_scenes)

| method | dataset | scene | n_frames | abs_rel ↓ | delta_125 ↑ | delta_125_2 ↑ | rmse_m ↓ | scale_global | abs_rel_per_frame ↓ |
|---|---|---|---|---|---|---|---|---|---|
| vggt | 7scenes | chess | 100 | 0.0733 | 0.8920 | 0.9619 | 0.2895 | 2.5082 | 0.0714 |
| vggt_omega | 7scenes | chess | 100 | 0.0710 | 0.8981 | 0.9641 | 0.2794 | 2.4533 | 0.0698 |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | 0.0442 | 0.9627 | 0.9758 | 0.4303 | 2.6256 | 0.0412 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | 0.0413 | 0.9627 | 0.9760 | 0.4317 | 2.5280 | 0.0408 |

### Appendix L2#4 (dev_scenes)

| method | dataset | scene | split | n_pairs | err_mix_median_deg | conf_rho | overlap_rho | parallax_rho | relrot_rho | ause_conf | ause_overlap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt_calib | 7scenes | chess | dev | 176 | 2.1764 | -0.2767 | 0.0260 | -0.3100 | 0.1587 | 0.2877 | 0.3559 |
| vggt_calib | tum_rgbd | rgbd_dataset_freiburg2_desk | dev | 176 | 1.7211 | -0.0121 | 0.1723 | -0.4767 | -0.2943 | 0.3271 | 0.5322 |

### Appendix L3 (dev_scenes)

| base_method | method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc30 | base_ate | ratio_base | g_mean | g_kept | collapse | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt | vggt_ba_gated | 7scenes | chess | 100 | sim3 | 0.4673 | 0.2596 | 7.4026 | 0.3838 | 0.0435 | 10.7377 | 0.5654 | 0.5667 | **COLLAPSE** | 236.0570 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | chess | 100 | sim3 | 0.0437 | 0.0193 | 1.2114 | 0.8852 | 0.0435 | 1.0033 | 0.5654 | 0.5667 |  | 86.1090 | 0.0000 |
| vggt | vggt_ba_gated_conf | 7scenes | chess | 100 | sim3 | 0.4910 | 0.2409 | 8.3171 | 0.3728 | 0.0435 | 11.2827 | 0.5654 | 0.5667 | **COLLAPSE** | 336.7880 | 0.0000 |
| vggt | vggt_ba_gated_init_b | 7scenes | chess | 100 | sim3 | 0.5525 | 0.3021 | 11.0741 | 0.3253 | 0.0435 | 12.6950 | 0.5654 | 0.5667 | **COLLAPSE** | 364.4520 | 0.0000 |
| vggt | vggt_ba_gated_p3d | 7scenes | chess | 100 | sim3 | 0.0435 | 0.0193 | 1.2067 | 0.8855 | 0.0435 | 0.9988 | 0.5654 | 0.5667 |  | 24.3440 | 0.0000 |
| vggt | vggt_ba_gated_scale | 7scenes | chess | 100 | sim3 | 0.4501 | 0.2481 | 7.8170 | 0.3916 | 0.0435 | 10.3434 | 0.5654 | 0.5667 | **COLLAPSE** | 290.5020 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | chess | 100 | sim3 | 0.0435 | 0.0193 | 1.2078 | 0.8853 | 0.0435 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | chess | 100 | sim3 | 0.3222 | 0.0853 | 5.3487 | 0.3773 | 0.0435 | 7.4038 | 1.0000 | 1.0000 | **COLLAPSE** | 309.9040 | 0.0000 |
| vggt | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0591 | 0.0869 | 2.7072 | 0.9249 | 0.0208 | 2.8351 | 0.0249 | 0.0250 |  | 0.5680 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0207 | 0.0053 | 0.4634 | 0.9433 | 0.0208 | 0.9959 | 0.0249 | 0.0250 |  | 1.7370 | 0.0000 |
| vggt | vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0355 | 0.0417 | 1.2969 | 0.9340 | 0.0208 | 1.7058 | 0.0249 | 0.0250 |  | 0.4550 | 0.0000 |
| vggt | vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0591 | 0.0869 | 2.7072 | 0.9249 | 0.0208 | 2.8351 | 0.0249 | 0.0250 |  | 0.5810 | 0.0000 |
| vggt | vggt_ba_gated_p3d | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0208 | 0.0051 | 0.4634 | 0.9435 | 0.0208 | 0.9963 | 0.0249 | 0.0250 |  | 0.9490 | 0.0000 |
| vggt | vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0668 | 0.0940 | 3.4966 | 0.9222 | 0.0208 | 3.2081 | 0.0249 | 0.0250 |  | 0.6970 | 0.0000 |
| vggt | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0208 | 0.0053 | 0.4651 | 0.9437 | 0.0208 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.1294 | 0.0490 | 2.0832 | 0.5961 | 0.0208 | 6.2133 | 1.0000 | 1.0000 | **COLLAPSE** | 219.1450 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | chess | 100 | sim3 | 0.3406 | 0.2080 | 7.0454 | 0.4900 | 0.0422 | 8.0749 | 0.5404 | 0.5417 | **COLLAPSE** | 228.7700 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | chess | 100 | sim3 | 0.0424 | 0.0189 | 1.1889 | 0.8878 | 0.0422 | 1.0059 | 0.5404 | 0.5417 |  | 30.8350 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | 7scenes | chess | 100 | sim3 | 0.2933 | 0.1824 | 5.1964 | 0.5366 | 0.0422 | 6.9527 | 0.5404 | 0.5417 | **COLLAPSE** | 244.8010 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | 7scenes | chess | 100 | sim3 | 0.3371 | 0.2273 | 9.3553 | 0.4903 | 0.0422 | 7.9900 | 0.5404 | 0.5417 | **COLLAPSE** | 305.4370 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | 7scenes | chess | 100 | sim3 | 0.0423 | 0.0187 | 1.1879 | 0.8879 | 0.0422 | 1.0036 | 0.5404 | 0.5417 |  | 12.3020 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | 7scenes | chess | 100 | sim3 | 0.3438 | 0.2491 | 7.2059 | 0.5145 | 0.0422 | 8.1487 | 0.5404 | 0.5417 | **COLLAPSE** | 198.0750 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | chess | 100 | sim3 | 0.0422 | 0.0185 | 1.1911 | 0.8883 | 0.0422 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | chess | 100 | sim3 | 0.2362 | 0.0787 | 4.9438 | 0.5221 | 0.0422 | 5.5984 | 1.0000 | 1.0000 | **COLLAPSE** | 237.9950 | 0.0000 |
| vggt_omega | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0373 | 0.0495 | 2.1612 | 0.9377 | 0.0116 | 3.2015 | 0.0083 | 0.0083 |  | 0.4380 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0118 | 0.0046 | 0.4724 | 0.9504 | 0.0116 | 1.0096 | 0.0083 | 0.0083 |  | 1.0130 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0403 | 0.0386 | 2.6453 | 0.9346 | 0.0116 | 3.4602 | 0.0083 | 0.0083 |  | 0.5030 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0373 | 0.0495 | 2.1612 | 0.9377 | 0.0116 | 3.2015 | 0.0083 | 0.0083 |  | 0.4400 | 0.0000 |
| vggt_omega | vggt_ba_gated_p3d | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0118 | 0.0048 | 0.4389 | 0.9501 | 0.0116 | 1.0145 | 0.0083 | 0.0083 |  | 0.2940 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0339 | 0.0433 | 1.9348 | 0.9396 | 0.0116 | 2.9132 | 0.0083 | 0.0083 |  | 0.4720 | 0.0000 |
| vggt_omega | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0116 | 0.0045 | 0.4389 | 0.9504 | 0.0116 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.1480 | 0.0419 | 1.7818 | 0.5942 | 0.0116 | 12.7117 | 1.0000 | 1.0000 | **COLLAPSE** | 169.3190 | 0.0000 |
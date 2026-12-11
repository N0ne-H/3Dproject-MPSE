# Auto-generated tables

source: `results` — 380 records
| 实验族 | 行数 |
|---|---|
| geo | 0 |
| l1 | 66 |
| l2_calib | 5 |
| l2_frameorder | 12 |
| l2_viewcount | 24 |
| l3 | 154 |

（已排除 48 条 dev-only 原型记录：['gated_lm', 'gated_p3d']，不进报告）


## Table L1: pose 基线主表 (ATE / RPE / AUC)


主口径 `align=sim3`；`align=se3` 行是诊断列，不与主口径比较。


### 7scenes / chess / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | chess | 100 | se3 | 2.7662 | 1.2756 | 1.0616 | 0.4346 | 0.7838 | 0.8900 | — | — |
| vggt | 7scenes | chess | 100 | se3 | 0.4897 | 0.2196 | 1.2078 | 0.4063 | 0.7741 | 0.8853 | — | — |
| vggt_omega | 7scenes | chess | 100 | se3 | 0.4852 | 0.2175 | 1.1911 | 0.4138 | 0.7794 | 0.8883 | — | — |


### 7scenes / chess / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | chess | 100 | sim3 | 0.0435 | 0.0214 | 1.0616 | 0.4346 | 0.7838 | 0.8900 | — | — |
| vggt | 7scenes | chess | 100 | sim3 | 0.0435 | 0.0193 | 1.2078 | 0.4063 | 0.7741 | 0.8853 | — | — |
| vggt_omega | 7scenes | chess | 100 | sim3 | 0.0422 | 0.0185 | 1.1911 | 0.4138 | 0.7794 | 0.8883 | — | — |


### 7scenes / fire / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | fire | 100 | se3 | 2.9295 | 0.9912 | 0.7159 | 0.4485 | 0.7995 | 0.8991 | — | — |
| vggt | 7scenes | fire | 100 | se3 | 0.3398 | 0.1151 | 0.7830 | 0.4422 | 0.8060 | 0.9028 | — | — |
| vggt_omega | 7scenes | fire | 100 | se3 | 0.3427 | 0.1164 | 0.7889 | 0.4245 | 0.7995 | 0.8997 | — | — |


### 7scenes / fire / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | fire | 100 | sim3 | 0.0342 | 0.0162 | 0.7159 | 0.4485 | 0.7995 | 0.8991 | — | — |
| vggt | 7scenes | fire | 100 | sim3 | 0.0268 | 0.0121 | 0.7830 | 0.4422 | 0.8060 | 0.9028 | — | — |
| vggt_omega | 7scenes | fire | 100 | sim3 | 0.0276 | 0.0091 | 0.7889 | 0.4245 | 0.7995 | 0.8997 | — | — |


### 7scenes / heads / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | heads | 100 | se3 | 3.0892 | 0.4418 | 0.6295 | 0.4165 | 0.7863 | 0.8921 | — | — |
| vggt | 7scenes | heads | 100 | se3 | 0.0475 | 0.0097 | 0.5884 | 0.5235 | 0.8297 | 0.9145 | — | — |
| vggt_omega | 7scenes | heads | 100 | se3 | 0.0202 | 0.0064 | 0.5370 | 0.5875 | 0.8559 | 0.9279 | — | — |


### 7scenes / heads / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | heads | 100 | sim3 | 0.0199 | 0.0073 | 0.6295 | 0.4165 | 0.7863 | 0.8921 | — | — |
| vggt | 7scenes | heads | 100 | sim3 | 0.0151 | 0.0065 | 0.5884 | 0.5235 | 0.8297 | 0.9145 | — | — |
| vggt_omega | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0059 | 0.5370 | 0.5875 | 0.8559 | 0.9279 | — | — |


### 7scenes / office / n_frames=98 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | office | 98 | se3 | 2.7021 | 1.4499 | 2.0103 | 0.1946 | 0.5905 | 0.7755 | — | — |


### 7scenes / office / n_frames=98 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | office | 98 | sim3 | 0.1128 | 0.0498 | 2.0103 | 0.1946 | 0.5905 | 0.7755 | — | — |


### 7scenes / office / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt | 7scenes | office | 100 | se3 | 0.5450 | 0.3008 | 2.8222 | 0.1356 | 0.5051 | 0.7244 | — | — |
| vggt_omega | 7scenes | office | 100 | se3 | 0.5658 | 0.3140 | 2.5225 | 0.1723 | 0.5516 | 0.7574 | — | — |


### 7scenes / office / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt | 7scenes | office | 100 | sim3 | 0.1365 | 0.0636 | 2.8222 | 0.1356 | 0.5051 | 0.7244 | — | — |
| vggt_omega | 7scenes | office | 100 | sim3 | 0.1118 | 0.0449 | 2.5225 | 0.1723 | 0.5516 | 0.7574 | — | — |


### 7scenes / pumpkin / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | pumpkin | 100 | se3 | 3.0612 | 0.8725 | 1.5577 | 0.1558 | 0.5291 | 0.7174 | — | — |
| vggt | 7scenes | pumpkin | 100 | se3 | 0.5322 | 0.1524 | 1.6579 | 0.1362 | 0.5177 | 0.7107 | — | — |
| vggt_omega | 7scenes | pumpkin | 100 | se3 | 0.5297 | 0.1522 | 1.6362 | 0.1440 | 0.5255 | 0.7178 | — | — |


### 7scenes / pumpkin / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | pumpkin | 100 | sim3 | 0.1338 | 0.0593 | 1.5577 | 0.1558 | 0.5291 | 0.7174 | — | — |
| vggt | 7scenes | pumpkin | 100 | sim3 | 0.1348 | 0.0560 | 1.6579 | 0.1362 | 0.5177 | 0.7107 | — | — |
| vggt_omega | 7scenes | pumpkin | 100 | sim3 | 0.1309 | 0.0560 | 1.6362 | 0.1440 | 0.5255 | 0.7178 | — | — |


### 7scenes / redkitchen / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | redkitchen | 100 | se3 | 2.2725 | 1.0966 | 2.5567 | 0.2366 | 0.6681 | 0.8270 | — | — |
| vggt | 7scenes | redkitchen | 100 | se3 | 0.8831 | 0.4425 | 2.7631 | 0.2102 | 0.6443 | 0.8138 | — | — |
| vggt_omega | 7scenes | redkitchen | 100 | se3 | 0.8962 | 0.4489 | 2.7578 | 0.2091 | 0.6463 | 0.8161 | — | — |


### 7scenes / redkitchen / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | redkitchen | 100 | sim3 | 0.0859 | 0.0518 | 2.5567 | 0.2366 | 0.6681 | 0.8270 | — | — |
| vggt | 7scenes | redkitchen | 100 | sim3 | 0.0902 | 0.0541 | 2.7631 | 0.2102 | 0.6443 | 0.8138 | — | — |
| vggt_omega | 7scenes | redkitchen | 100 | sim3 | 0.0857 | 0.0543 | 2.7578 | 0.2091 | 0.6463 | 0.8161 | — | — |


### 7scenes / stairs / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | stairs | 100 | se3 | 2.6586 | 0.8367 | 0.6518 | 0.3629 | 0.7204 | 0.8496 | — | — |
| vggt | 7scenes | stairs | 100 | se3 | 0.5014 | 0.1602 | 0.6819 | 0.3769 | 0.7387 | 0.8585 | — | — |
| vggt_omega | 7scenes | stairs | 100 | se3 | 0.5048 | 0.1640 | 0.6798 | 0.3782 | 0.7425 | 0.8607 | — | — |


### 7scenes / stairs / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | 7scenes | stairs | 100 | sim3 | 0.0546 | 0.0154 | 0.6518 | 0.3629 | 0.7204 | 0.8496 | — | — |
| vggt | 7scenes | stairs | 100 | sim3 | 0.0392 | 0.0174 | 0.6819 | 0.3769 | 0.7387 | 0.8585 | — | — |
| vggt_omega | 7scenes | stairs | 100 | sim3 | 0.0513 | 0.0198 | 0.6798 | 0.3782 | 0.7425 | 0.8607 | — | — |


### tum_rgbd / rgbd_dataset_freiburg1_xyz / n_frames=80 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | se3 | 3.5648 | 2.0977 | 0.8009 | 0.2538 | 0.6247 | 0.7921 | 92.7000 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | se3 | 0.0471 | 0.0267 | 0.6196 | 0.4654 | 0.7768 | 0.8805 | 9.0000 | 12.6000 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | se3 | 0.0580 | 0.0333 | 0.6446 | 0.4173 | 0.7683 | 0.8788 | — | — |


### tum_rgbd / rgbd_dataset_freiburg1_xyz / n_frames=80 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0191 | 0.0106 | 0.8009 | 0.2538 | 0.6247 | 0.7921 | 92.7000 | 0.0000 |
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0068 | 0.6196 | 0.4654 | 0.7768 | 0.8805 | 9.0000 | 12.6000 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0101 | 0.0074 | 0.6446 | 0.4173 | 0.7683 | 0.8788 | — | — |


### tum_rgbd / rgbd_dataset_freiburg2_desk / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | se3 | 2.1658 | 0.2237 | 0.4476 | 0.7288 | 0.9058 | 0.9526 | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | se3 | 1.0796 | 0.1122 | 0.4651 | 0.7052 | 0.8897 | 0.9437 | — | — |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | se3 | 1.0587 | 0.1106 | 0.4389 | 0.7153 | 0.9016 | 0.9504 | — | — |


### tum_rgbd / rgbd_dataset_freiburg2_desk / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0224 | 0.0052 | 0.4476 | 0.7288 | 0.9058 | 0.9526 | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0208 | 0.0053 | 0.4651 | 0.7052 | 0.8897 | 0.9437 | — | — |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0116 | 0.0045 | 0.4389 | 0.7153 | 0.9016 | 0.9504 | — | — |


### tum_rgbd / rgbd_dataset_freiburg2_xyz / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | se3 | 3.1737 | 0.2473 | 0.2931 | 0.6351 | 0.8656 | 0.9308 | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | se3 | 0.1377 | 0.0106 | 0.2863 | 0.7545 | 0.9065 | 0.9521 | — | — |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | se3 | 0.0963 | 0.0073 | 0.2789 | 0.7798 | 0.9217 | 0.9605 | — | — |


### tum_rgbd / rgbd_dataset_freiburg2_xyz / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0035 | 0.0018 | 0.2931 | 0.6351 | 0.8656 | 0.9308 | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.7545 | 0.9065 | 0.9521 | — | — |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0014 | 0.2789 | 0.7798 | 0.9217 | 0.9605 | — | — |


### tum_rgbd / rgbd_dataset_freiburg3_long_office_household / n_frames=100 / align=se3  **[diagnostic, not comparable]**

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | se3 | 1.8484 | 0.1043 | 0.3607 | 0.7133 | 0.9022 | 0.9510 | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | se3 | 1.1460 | 0.0629 | 0.5094 | 0.7014 | 0.8945 | 0.9465 | — | — |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | se3 | 1.1619 | 0.0638 | 0.3817 | 0.8158 | 0.9354 | 0.9675 | — | — |


### tum_rgbd / rgbd_dataset_freiburg3_long_office_household / n_frames=100 / align=sim3

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc5 | auc15 | auc30 | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0272 | 0.0067 | 0.3607 | 0.7133 | 0.9022 | 0.9510 | — | — |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.7014 | 0.8945 | 0.9465 | — | — |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0136 | 0.0067 | 0.3817 | 0.8158 | 0.9354 | 0.9675 | — | — |


## Table L1-b: 尺度诊断 (Δ_scale = ATE_se3 / ATE_sim3)

Δ_scale 越大 = 该方法的度量尺度越不可信。这不是误差，是单目重建的自由 gauge。

| method | dataset | scene | n_frames | ate_se3 | ate_sim3 | delta_scale | align_scale |
|---|---|---|---|---|---|---|---|
| colmap | 7scenes | chess | 100 | 2.7662 | 0.0435 | 63.5502 | 0.2296 |
| colmap | 7scenes | fire | 100 | 2.9295 | 0.0342 | 85.6937 | 0.2045 |
| colmap | 7scenes | heads | 100 | 3.0892 | 0.0199 | 155.0348 | 0.1430 |
| colmap | 7scenes | office | 98 | 2.7021 | 0.1128 | 23.9593 | 0.2586 |
| colmap | 7scenes | pumpkin | 100 | 3.0612 | 0.1338 | 22.8710 | 0.2002 |
| colmap | 7scenes | redkitchen | 100 | 2.2725 | 0.0859 | 26.4575 | 0.3668 |
| colmap | 7scenes | stairs | 100 | 2.6586 | 0.0546 | 48.6900 | 0.2253 |
| colmap | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | 3.5648 | 0.0191 | 186.7072 | 0.0492 |
| colmap | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | 2.1658 | 0.0224 | 96.5409 | 0.4510 |
| colmap | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | 3.1737 | 0.0035 | 907.5183 | 0.0849 |
| colmap | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 1.8484 | 0.0272 | 68.0711 | 0.4804 |
| vggt | 7scenes | chess | 100 | 0.4897 | 0.0435 | 11.2528 | 2.4498 |
| vggt | 7scenes | fire | 100 | 0.3398 | 0.0268 | 12.6776 | 1.8169 |
| vggt | 7scenes | heads | 100 | 0.0475 | 0.0151 | 3.1570 | 0.9196 |
| vggt | 7scenes | office | 100 | 0.5450 | 0.1365 | 3.9925 | 2.2875 |
| vggt | 7scenes | pumpkin | 100 | 0.5322 | 0.1348 | 3.9463 | 3.0550 |
| vggt | 7scenes | redkitchen | 100 | 0.8831 | 0.0902 | 9.7949 | 3.0108 |
| vggt | 7scenes | stairs | 100 | 0.5014 | 0.0392 | 12.7981 | 2.8248 |
| vggt | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | 0.0471 | 0.0103 | 4.5800 | 1.3295 |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | 1.0796 | 0.0208 | 51.8267 | 2.5429 |
| vggt | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | 0.1377 | 0.0032 | 43.5371 | 1.8784 |
| vggt | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 1.1460 | 0.0273 | 41.9699 | 3.0337 |
| vggt_omega | 7scenes | chess | 100 | 0.4852 | 0.0422 | 11.5011 | 2.4176 |
| vggt_omega | 7scenes | fire | 100 | 0.3427 | 0.0276 | 12.4036 | 1.8295 |
| vggt_omega | 7scenes | heads | 100 | 0.0202 | 0.0152 | 1.3296 | 0.9748 |
| vggt_omega | 7scenes | office | 100 | 0.5658 | 0.1118 | 5.0595 | 2.4366 |
| vggt_omega | 7scenes | pumpkin | 100 | 0.5297 | 0.1309 | 4.0450 | 3.0310 |
| vggt_omega | 7scenes | redkitchen | 100 | 0.8962 | 0.0857 | 10.4591 | 3.1062 |
| vggt_omega | 7scenes | stairs | 100 | 0.5048 | 0.0513 | 9.8308 | 2.8539 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | 0.0580 | 0.0101 | 5.7362 | 1.4455 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | 1.0587 | 0.0116 | 90.9511 | 2.4694 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | 0.0963 | 0.0026 | 36.9841 | 1.4858 |
| vggt_omega | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | 1.1619 | 0.0136 | 85.2862 | 3.1228 |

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

`ate` 列在此表**不是轨迹 ATE**，是 pair 混合误差（0.5·rot + 0.5·trans_dir，单位：度）的中位数。ρ 为 Spearman（负数 = 该量越“像坏对”越大，越接近 +1 越好）。

| method | dataset | scene | split | n_pairs | err_mix_median_deg | conf_rho | overlap_rho | parallax_rho | relrot_rho | ause_conf | ause_overlap |
|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt_calib | tum_rgbd | rgbd_dataset_freiburg1_xyz | report | 140 | 1.9096 | -0.1308 | 0.3748 | -0.4732 | -0.1815 | 0.4126 | 0.6564 |
| vggt_calib | tum_rgbd | rgbd_dataset_freiburg2_desk | dev | 176 | 1.7211 | -0.0121 | 0.1723 | -0.4767 | -0.2943 | 0.3271 | 0.5322 |
| vggt_calib | tum_rgbd | rgbd_dataset_freiburg2_xyz | report | 176 | 1.9950 | 0.0412 | 0.3907 | -0.6777 | -0.3016 | 0.4119 | 0.5710 |
| vggt_calib | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | report | 176 | 1.9000 | -0.0950 | -0.1907 | -0.3354 | 0.0650 | 0.4824 | 0.3692 |
| vggt_gate | - | - | — | — | — | — | — | — | — | — | — |

## Table L3: 门控 BA 消融

`ratio_base` = ATE / ATE(同 backbone、同场景 none)；> 5 标记 collapse。`runtime_s` 是 BA refine 优化耗时（不含评测）；`peak_vram_gb=0` 表示 CPU 路径。GT 只在评测端出现（`gt_used_in_optimizer=False`）。注意 `g_kept=0` 表示门控（`tau_g` 硬筛）把该场景的 pair 全部剔除，此时 gated 变体只余先验项、退化为 no-op，`ratio_base=1.0` 是「没动过」，不能读成「BA 无害」；这类行需与同场景 `uncond` 一并看。

| base_method | method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc30 | base_ate | ratio_base | g_mean | g_kept | collapse | runtime_s | peak_vram_gb |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt | vggt_ba_gated | 7scenes | chess | 100 | sim3 | 0.4673 | 0.2596 | 7.4026 | 0.3838 | 0.0435 | 10.7377 | 0.5654 | 0.5667 | **COLLAPSE** | 236.0570 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | chess | 100 | sim3 | 0.0437 | 0.0193 | 1.2114 | 0.8852 | 0.0435 | 1.0033 | 0.5654 | 0.5667 |  | 86.1090 | 0.0000 |
| vggt | vggt_ba_gated_conf | 7scenes | chess | 100 | sim3 | 0.4910 | 0.2409 | 8.3171 | 0.3728 | 0.0435 | 11.2827 | 0.5654 | 0.5667 | **COLLAPSE** | 336.7880 | 0.0000 |
| vggt | vggt_ba_gated_init_b | 7scenes | chess | 100 | sim3 | 0.5525 | 0.3021 | 11.0741 | 0.3253 | 0.0435 | 12.6950 | 0.5654 | 0.5667 | **COLLAPSE** | 364.4520 | 0.0000 |
| vggt | vggt_ba_gated_scale | 7scenes | chess | 100 | sim3 | 0.4501 | 0.2481 | 7.8170 | 0.3916 | 0.0435 | 10.3434 | 0.5654 | 0.5667 | **COLLAPSE** | 290.5020 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | chess | 100 | sim3 | 0.0435 | 0.0193 | 1.2078 | 0.8853 | 0.0435 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | chess | 100 | sim3 | 0.3222 | 0.0853 | 5.3487 | 0.3773 | 0.0435 | 7.4038 | 1.0000 | 1.0000 | **COLLAPSE** | 309.9040 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | fire | 100 | sim3 | 0.1155 | 0.0857 | 4.1576 | 0.7486 | 0.0268 | 4.3086 | 0.3238 | 0.3250 |  | 144.6960 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | fire | 100 | sim3 | 0.0268 | 0.0122 | 0.7798 | 0.9029 | 0.0268 | 1.0000 | 0.3238 | 0.3250 |  | 49.7750 | 0.0000 |
| vggt | vggt_ba_gated_conf | 7scenes | fire | 100 | sim3 | 0.1087 | 0.0813 | 3.9779 | 0.7551 | 0.0268 | 4.0544 | 0.3238 | 0.3250 |  | 95.0750 | 0.0000 |
| vggt | vggt_ba_gated_init_b | 7scenes | fire | 100 | sim3 | 0.1613 | 0.1208 | 5.6992 | 0.7045 | 0.0268 | 6.0163 | 0.3238 | 0.3250 | **COLLAPSE** | 150.7470 | 0.0000 |
| vggt | vggt_ba_gated_scale | 7scenes | fire | 100 | sim3 | 0.1184 | 0.0949 | 4.3055 | 0.7497 | 0.0268 | 4.4188 | 0.3238 | 0.3250 |  | 127.9130 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | fire | 100 | sim3 | 0.0268 | 0.0121 | 0.7830 | 0.9028 | 0.0268 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | fire | 100 | sim3 | 0.1846 | 0.0500 | 2.7971 | 0.5604 | 0.0268 | 6.8859 | 1.0000 | 1.0000 | **COLLAPSE** | 137.5520 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | heads | 100 | sim3 | 0.0206 | 0.0119 | 2.1930 | 0.8873 | 0.0151 | 1.3666 | 0.0914 | 0.0917 |  | 3.6960 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | heads | 100 | sim3 | 0.0151 | 0.0065 | 0.5862 | 0.9145 | 0.0151 | 1.0007 | 0.0914 | 0.0917 |  | 3.3360 | 0.0000 |
| vggt | vggt_ba_gated_conf | 7scenes | heads | 100 | sim3 | 0.0210 | 0.0124 | 2.1930 | 0.8854 | 0.0151 | 1.3940 | 0.0914 | 0.0917 |  | 1.6090 | 0.0000 |
| vggt | vggt_ba_gated_init_b | 7scenes | heads | 100 | sim3 | 0.0206 | 0.0119 | 2.1930 | 0.8873 | 0.0151 | 1.3666 | 0.0914 | 0.0917 |  | 3.7300 | 0.0000 |
| vggt | vggt_ba_gated_scale | 7scenes | heads | 100 | sim3 | 0.0221 | 0.0148 | 2.2366 | 0.8886 | 0.0151 | 1.4695 | 0.0914 | 0.0917 |  | 2.0460 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | heads | 100 | sim3 | 0.0151 | 0.0065 | 0.5884 | 0.9145 | 0.0151 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | heads | 100 | sim3 | 0.1319 | 0.0227 | 3.3064 | 0.4420 | 0.0151 | 8.7628 | 1.0000 | 1.0000 | **COLLAPSE** | 244.6050 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | office | 100 | sim3 | 0.2944 | 0.1424 | 5.9259 | 0.4239 | 0.1365 | 2.1567 | 0.8822 | 0.8833 |  | 186.6070 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | office | 100 | sim3 | 0.1362 | 0.0633 | 2.8247 | 0.7248 | 0.1365 | 0.9978 | 0.8822 | 0.8833 |  | 79.0400 | 0.0000 |
| vggt | vggt_ba_gated_conf | 7scenes | office | 100 | sim3 | 0.2525 | 0.1323 | 5.7289 | 0.4831 | 0.1365 | 1.8500 | 0.8822 | 0.8833 |  | 175.9850 | 0.0000 |
| vggt | vggt_ba_gated_init_b | 7scenes | office | 100 | sim3 | 0.6620 | 0.3357 | 21.9533 | 0.1678 | 0.1365 | 4.8494 | 0.8822 | 0.8833 |  | 294.9130 | 0.0000 |
| vggt | vggt_ba_gated_scale | 7scenes | office | 100 | sim3 | 0.2668 | 0.1370 | 6.1578 | 0.4659 | 0.1365 | 1.9545 | 0.8822 | 0.8833 |  | 169.6290 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | office | 100 | sim3 | 0.1365 | 0.0636 | 2.8222 | 0.7244 | 0.1365 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | office | 100 | sim3 | 0.3188 | 0.1071 | 6.1503 | 0.3941 | 0.1365 | 2.3356 | 1.0000 | 1.0000 |  | 169.5920 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | pumpkin | 100 | sim3 | 0.1386 | 0.0639 | 2.2822 | 0.6897 | 0.1348 | 1.0277 | 0.1080 | 0.1083 |  | 3.4780 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1349 | 0.0560 | 1.6533 | 0.7110 | 0.1348 | 1.0002 | 0.1080 | 0.1083 |  | 3.6750 | 0.0000 |
| vggt | vggt_ba_gated_conf | 7scenes | pumpkin | 100 | sim3 | 0.1375 | 0.0645 | 2.0611 | 0.6954 | 0.1348 | 1.0194 | 0.1080 | 0.1083 |  | 1.9110 | 0.0000 |
| vggt | vggt_ba_gated_init_b | 7scenes | pumpkin | 100 | sim3 | 0.1386 | 0.0639 | 2.2822 | 0.6897 | 0.1348 | 1.0277 | 0.1080 | 0.1083 |  | 3.5260 | 0.0000 |
| vggt | vggt_ba_gated_scale | 7scenes | pumpkin | 100 | sim3 | 0.1376 | 0.0643 | 2.0863 | 0.6950 | 0.1348 | 1.0207 | 0.1080 | 0.1083 |  | 2.8720 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | pumpkin | 100 | sim3 | 0.1348 | 0.0560 | 1.6579 | 0.7107 | 0.1348 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | pumpkin | 100 | sim3 | 0.2206 | 0.0654 | 2.4878 | 0.5025 | 0.1348 | 1.6360 | 1.0000 | 1.0000 |  | 70.5300 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | redkitchen | 100 | sim3 | 0.5173 | 0.3127 | 10.0569 | 0.4286 | 0.0902 | 5.7376 | 0.8071 | 0.8083 | **COLLAPSE** | 152.8170 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0898 | 0.0541 | 2.7663 | 0.8143 | 0.0902 | 0.9956 | 0.8071 | 0.8083 |  | 60.3310 | 0.0000 |
| vggt | vggt_ba_gated_conf | 7scenes | redkitchen | 100 | sim3 | 0.5845 | 0.3500 | 13.7942 | 0.3932 | 0.0902 | 6.4826 | 0.8071 | 0.8083 | **COLLAPSE** | 215.3890 | 0.0000 |
| vggt | vggt_ba_gated_init_b | 7scenes | redkitchen | 100 | sim3 | 0.6001 | 0.3918 | 14.8732 | 0.3541 | 0.0902 | 6.6561 | 0.8071 | 0.8083 | **COLLAPSE** | 149.8710 | 0.0000 |
| vggt | vggt_ba_gated_scale | 7scenes | redkitchen | 100 | sim3 | 0.4900 | 0.2832 | 9.1938 | 0.4031 | 0.0902 | 5.4347 | 0.8071 | 0.8083 | **COLLAPSE** | 95.0240 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | redkitchen | 100 | sim3 | 0.0902 | 0.0541 | 2.7631 | 0.8138 | 0.0902 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | redkitchen | 100 | sim3 | 0.5349 | 0.1974 | 10.5499 | 0.2164 | 0.0902 | 5.9324 | 1.0000 | 1.0000 | **COLLAPSE** | 191.6430 | 0.0000 |
| vggt | vggt_ba_gated | 7scenes | stairs | 100 | sim3 | 0.0392 | 0.0168 | 0.6739 | 0.8581 | 0.0392 | 1.0005 | 0.0083 | 0.0083 |  | 0.4290 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | 7scenes | stairs | 100 | sim3 | 0.0394 | 0.0175 | 0.6689 | 0.8580 | 0.0392 | 1.0065 | 0.0083 | 0.0083 |  | 0.7700 | 0.0000 |
| vggt | vggt_ba_gated_conf | 7scenes | stairs | 100 | sim3 | 0.0392 | 0.0168 | 0.6747 | 0.8580 | 0.0392 | 1.0008 | 0.0083 | 0.0083 |  | 0.4040 | 0.0000 |
| vggt | vggt_ba_gated_init_b | 7scenes | stairs | 100 | sim3 | 0.0392 | 0.0168 | 0.6739 | 0.8581 | 0.0392 | 1.0005 | 0.0083 | 0.0083 |  | 0.4230 | 0.0000 |
| vggt | vggt_ba_gated_scale | 7scenes | stairs | 100 | sim3 | 0.0392 | 0.0168 | 0.6731 | 0.8581 | 0.0392 | 0.9999 | 0.0083 | 0.0083 |  | 0.4030 | 0.0000 |
| vggt | vggt_ba_none | 7scenes | stairs | 100 | sim3 | 0.0392 | 0.0174 | 0.6819 | 0.8585 | 0.0392 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | 7scenes | stairs | 100 | sim3 | 0.1225 | 0.0307 | 2.0259 | 0.5569 | 0.0392 | 3.1280 | 1.0000 | 1.0000 |  | 136.1780 | 0.0000 |
| vggt | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0617 | 0.0580 | 4.5081 | 0.6366 | 0.0103 | 6.0032 | 0.2159 | 0.2167 | **COLLAPSE** | 22.2230 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0104 | 0.0071 | 0.6175 | 0.8795 | 0.0103 | 1.0143 | 0.2159 | 0.2167 |  | 9.4050 | 0.0000 |
| vggt | vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0498 | 0.0438 | 3.8893 | 0.6482 | 0.0103 | 4.8435 | 0.2159 | 0.2167 |  | 22.6120 | 0.0000 |
| vggt | vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0927 | 0.0877 | 8.3789 | 0.6049 | 0.0103 | 9.0208 | 0.2159 | 0.2167 | **COLLAPSE** | 21.2850 | 0.0000 |
| vggt | vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0578 | 0.0510 | 4.5373 | 0.6224 | 0.0103 | 5.6254 | 0.2159 | 0.2167 | **COLLAPSE** | 33.3670 | 0.0000 |
| vggt | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0068 | 0.6196 | 0.8805 | 0.0103 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0968 | 0.0367 | 2.4215 | 0.3055 | 0.0103 | 9.4137 | 1.0000 | 1.0000 | **COLLAPSE** | 143.1750 | 0.0000 |
| vggt | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0591 | 0.0869 | 2.7072 | 0.9249 | 0.0208 | 2.8351 | 0.0249 | 0.0250 |  | 0.5680 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0207 | 0.0053 | 0.4634 | 0.9433 | 0.0208 | 0.9959 | 0.0249 | 0.0250 |  | 1.7370 | 0.0000 |
| vggt | vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0355 | 0.0417 | 1.2969 | 0.9340 | 0.0208 | 1.7058 | 0.0249 | 0.0250 |  | 0.4550 | 0.0000 |
| vggt | vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0591 | 0.0869 | 2.7072 | 0.9249 | 0.0208 | 2.8351 | 0.0249 | 0.0250 |  | 0.5810 | 0.0000 |
| vggt | vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0668 | 0.0940 | 3.4966 | 0.9222 | 0.0208 | 3.2081 | 0.0249 | 0.0250 |  | 0.6970 | 0.0000 |
| vggt | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0208 | 0.0053 | 0.4651 | 0.9437 | 0.0208 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.1294 | 0.0490 | 2.0832 | 0.5961 | 0.0208 | 6.2133 | 1.0000 | 1.0000 | **COLLAPSE** | 219.1450 | 0.0000 |
| vggt | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.9521 | 0.0032 | 1.0000 | 0.0000 | 0.0000 |  | 0.0520 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.9521 | 0.0032 | 1.0000 | 0.0000 | 0.0000 |  | 0.2070 | 0.0000 |
| vggt | vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.9521 | 0.0032 | 1.0000 | 0.0000 | 0.0000 |  | 0.0510 | 0.0000 |
| vggt | vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.9521 | 0.0032 | 1.0000 | 0.0000 | 0.0000 |  | 0.0490 | 0.0000 |
| vggt | vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.9521 | 0.0032 | 1.0000 | 0.0000 | 0.0000 |  | 0.0710 | 0.0000 |
| vggt | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.9521 | 0.0032 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0678 | 0.0187 | 0.8671 | 0.5088 | 0.0032 | 21.4439 | 1.0000 | 1.0000 | **COLLAPSE** | 165.8580 | 0.0000 |
| vggt | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.9465 | 0.0273 | 1.0000 | 0.0000 | 0.0000 |  | 0.0510 | 0.0000 |
| vggt | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.9465 | 0.0273 | 1.0000 | 0.0000 | 0.0000 |  | 0.0690 | 0.0000 |
| vggt | vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.9465 | 0.0273 | 1.0000 | 0.0000 | 0.0000 |  | 0.0530 | 0.0000 |
| vggt | vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.9465 | 0.0273 | 1.0000 | 0.0000 | 0.0000 |  | 0.0540 | 0.0000 |
| vggt | vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.9465 | 0.0273 | 1.0000 | 0.0000 | 0.0000 |  | 0.0510 | 0.0000 |
| vggt | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.9465 | 0.0273 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.3594 | 0.0814 | 3.8504 | 0.4207 | 0.0273 | 13.1630 | 1.0000 | 1.0000 | **COLLAPSE** | 274.8430 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | chess | 100 | sim3 | 0.3406 | 0.2080 | 7.0454 | 0.4900 | 0.0422 | 8.0749 | 0.5404 | 0.5417 | **COLLAPSE** | 228.7700 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | chess | 100 | sim3 | 0.0424 | 0.0189 | 1.1889 | 0.8878 | 0.0422 | 1.0059 | 0.5404 | 0.5417 |  | 30.8350 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | 7scenes | chess | 100 | sim3 | 0.2933 | 0.1824 | 5.1964 | 0.5366 | 0.0422 | 6.9527 | 0.5404 | 0.5417 | **COLLAPSE** | 244.8010 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | 7scenes | chess | 100 | sim3 | 0.3371 | 0.2273 | 9.3553 | 0.4903 | 0.0422 | 7.9900 | 0.5404 | 0.5417 | **COLLAPSE** | 305.4370 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | 7scenes | chess | 100 | sim3 | 0.3438 | 0.2491 | 7.2059 | 0.5145 | 0.0422 | 8.1487 | 0.5404 | 0.5417 | **COLLAPSE** | 198.0750 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | chess | 100 | sim3 | 0.0422 | 0.0185 | 1.1911 | 0.8883 | 0.0422 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | chess | 100 | sim3 | 0.2362 | 0.0787 | 4.9438 | 0.5221 | 0.0422 | 5.5984 | 1.0000 | 1.0000 | **COLLAPSE** | 237.9950 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | fire | 100 | sim3 | 0.0898 | 0.0661 | 3.2267 | 0.7916 | 0.0276 | 3.2498 | 0.2576 | 0.2583 |  | 110.4650 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | fire | 100 | sim3 | 0.0277 | 0.0093 | 0.7880 | 0.8997 | 0.0276 | 1.0043 | 0.2576 | 0.2583 |  | 17.8160 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | 7scenes | fire | 100 | sim3 | 0.1207 | 0.0954 | 5.4764 | 0.7458 | 0.0276 | 4.3699 | 0.2576 | 0.2583 |  | 137.0730 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | 7scenes | fire | 100 | sim3 | 0.1743 | 0.1323 | 6.5494 | 0.6968 | 0.0276 | 6.3069 | 0.2576 | 0.2583 | **COLLAPSE** | 125.4800 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | 7scenes | fire | 100 | sim3 | 0.1206 | 0.0866 | 3.8077 | 0.7521 | 0.0276 | 4.3657 | 0.2576 | 0.2583 |  | 101.1690 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | fire | 100 | sim3 | 0.0276 | 0.0091 | 0.7889 | 0.8997 | 0.0276 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | fire | 100 | sim3 | 0.2088 | 0.0519 | 3.0726 | 0.5391 | 0.0276 | 7.5570 | 1.0000 | 1.0000 | **COLLAPSE** | 182.4700 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | heads | 100 | sim3 | 0.0186 | 0.0112 | 1.4736 | 0.9116 | 0.0152 | 1.2228 | 0.0748 | 0.0750 |  | 2.7850 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0059 | 0.5353 | 0.9281 | 0.0152 | 0.9966 | 0.0748 | 0.0750 |  | 3.0590 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | 7scenes | heads | 100 | sim3 | 0.0192 | 0.0129 | 1.7420 | 0.9081 | 0.0152 | 1.2602 | 0.0748 | 0.0750 |  | 1.8550 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | 7scenes | heads | 100 | sim3 | 0.0186 | 0.0112 | 1.4736 | 0.9116 | 0.0152 | 1.2228 | 0.0748 | 0.0750 |  | 2.7140 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | 7scenes | heads | 100 | sim3 | 0.0177 | 0.0091 | 1.3132 | 0.9144 | 0.0152 | 1.1634 | 0.0748 | 0.0750 |  | 2.0350 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0059 | 0.5370 | 0.9279 | 0.0152 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | heads | 100 | sim3 | 0.1699 | 0.0260 | 3.2314 | 0.2601 | 0.0152 | 11.1548 | 1.0000 | 1.0000 | **COLLAPSE** | 271.3580 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | office | 100 | sim3 | 0.2874 | 0.1492 | 6.5198 | 0.4471 | 0.1118 | 2.5697 | 0.8406 | 0.8417 |  | 137.0800 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | office | 100 | sim3 | 0.1120 | 0.0448 | 2.5125 | 0.7569 | 0.1118 | 1.0013 | 0.8406 | 0.8417 |  | 41.7350 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | 7scenes | office | 100 | sim3 | 0.2833 | 0.1456 | 6.6151 | 0.4524 | 0.1118 | 2.5331 | 0.8406 | 0.8417 |  | 134.7450 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | 7scenes | office | 100 | sim3 | 0.4042 | 0.2537 | 10.4554 | 0.3834 | 0.1118 | 3.6143 | 0.8406 | 0.8417 |  | 186.6570 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | 7scenes | office | 100 | sim3 | 0.3746 | 0.1855 | 8.7920 | 0.3544 | 0.1118 | 3.3494 | 0.8406 | 0.8417 |  | 217.7000 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | office | 100 | sim3 | 0.1118 | 0.0449 | 2.5225 | 0.7574 | 0.1118 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | office | 100 | sim3 | 0.2867 | 0.1182 | 4.9563 | 0.4765 | 0.1118 | 2.5637 | 1.0000 | 1.0000 |  | 160.9090 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | pumpkin | 100 | sim3 | 0.1438 | 0.0749 | 2.8190 | 0.6906 | 0.1309 | 1.0981 | 0.0997 | 0.1000 |  | 2.8060 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1310 | 0.0560 | 1.6354 | 0.7178 | 0.1309 | 1.0002 | 0.0997 | 0.1000 |  | 2.9700 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | 7scenes | pumpkin | 100 | sim3 | 0.1427 | 0.0726 | 2.7120 | 0.6913 | 0.1309 | 1.0896 | 0.0997 | 0.1000 |  | 3.2380 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | 7scenes | pumpkin | 100 | sim3 | 0.1438 | 0.0749 | 2.8190 | 0.6906 | 0.1309 | 1.0981 | 0.0997 | 0.1000 |  | 2.4560 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | 7scenes | pumpkin | 100 | sim3 | 0.1899 | 0.1983 | 6.2313 | 0.6560 | 0.1309 | 1.4505 | 0.0997 | 0.1000 |  | 2.2970 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | pumpkin | 100 | sim3 | 0.1309 | 0.0560 | 1.6362 | 0.7178 | 0.1309 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | pumpkin | 100 | sim3 | 0.1767 | 0.0717 | 2.8129 | 0.6137 | 0.1309 | 1.3493 | 1.0000 | 1.0000 |  | 90.8170 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | redkitchen | 100 | sim3 | 0.4661 | 0.3308 | 10.5629 | 0.4473 | 0.0857 | 5.4390 | 0.7739 | 0.7750 | **COLLAPSE** | 197.1850 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0857 | 0.0544 | 2.7593 | 0.8161 | 0.0857 | 0.9997 | 0.7739 | 0.7750 |  | 39.6130 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | 7scenes | redkitchen | 100 | sim3 | 0.4559 | 0.2992 | 9.7725 | 0.4518 | 0.0857 | 5.3198 | 0.7739 | 0.7750 | **COLLAPSE** | 229.4380 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | 7scenes | redkitchen | 100 | sim3 | 0.5018 | 0.3456 | 10.8669 | 0.4049 | 0.0857 | 5.8564 | 0.7739 | 0.7750 | **COLLAPSE** | 197.8210 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | 7scenes | redkitchen | 100 | sim3 | 0.4416 | 0.3053 | 9.1503 | 0.4498 | 0.0857 | 5.1537 | 0.7739 | 0.7750 | **COLLAPSE** | 173.9630 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | redkitchen | 100 | sim3 | 0.0857 | 0.0543 | 2.7578 | 0.8161 | 0.0857 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | redkitchen | 100 | sim3 | 0.4951 | 0.2125 | 8.1984 | 0.2477 | 0.0857 | 5.7779 | 1.0000 | 1.0000 | **COLLAPSE** | 198.5470 | 0.0000 |
| vggt_omega | vggt_ba_gated | 7scenes | stairs | 100 | sim3 | 0.0515 | 0.0173 | 0.7986 | 0.8588 | 0.0513 | 1.0032 | 0.0083 | 0.0083 |  | 0.4880 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | 7scenes | stairs | 100 | sim3 | 0.0512 | 0.0182 | 0.6787 | 0.8609 | 0.0513 | 0.9969 | 0.0083 | 0.0083 |  | 0.6780 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | 7scenes | stairs | 100 | sim3 | 0.0525 | 0.0185 | 0.8530 | 0.8565 | 0.0513 | 1.0223 | 0.0083 | 0.0083 |  | 0.4760 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | 7scenes | stairs | 100 | sim3 | 0.0515 | 0.0173 | 0.7986 | 0.8588 | 0.0513 | 1.0032 | 0.0083 | 0.0083 |  | 0.5940 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | 7scenes | stairs | 100 | sim3 | 0.0517 | 0.0173 | 0.9480 | 0.8576 | 0.0513 | 1.0071 | 0.0083 | 0.0083 |  | 0.4420 | 0.0000 |
| vggt_omega | vggt_ba_none | 7scenes | stairs | 100 | sim3 | 0.0513 | 0.0198 | 0.6798 | 0.8607 | 0.0513 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | 7scenes | stairs | 100 | sim3 | 0.0746 | 0.0241 | 1.6710 | 0.6655 | 0.0513 | 1.4532 | 1.0000 | 1.0000 |  | 96.2580 | 0.0000 |
| vggt_omega | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0514 | 0.0543 | 3.5725 | 0.6656 | 0.0101 | 5.0775 | 0.1910 | 0.1917 | **COLLAPSE** | 7.3270 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0076 | 0.6473 | 0.8772 | 0.0101 | 1.0165 | 0.1910 | 0.1917 |  | 8.6100 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0551 | 0.0567 | 5.0765 | 0.6455 | 0.0101 | 5.4464 | 0.1910 | 0.1917 | **COLLAPSE** | 4.4730 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.1308 | 0.1162 | 10.0799 | 0.6222 | 0.0101 | 12.9288 | 0.1910 | 0.1917 | **COLLAPSE** | 4.6140 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0571 | 0.0557 | 3.9852 | 0.6457 | 0.0101 | 5.6417 | 0.1910 | 0.1917 | **COLLAPSE** | 4.6950 | 0.0000 |
| vggt_omega | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0101 | 0.0074 | 0.6446 | 0.8788 | 0.0101 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.1130 | 0.0456 | 2.9091 | 0.2471 | 0.0101 | 11.1754 | 1.0000 | 1.0000 | **COLLAPSE** | 136.8340 | 0.0000 |
| vggt_omega | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0373 | 0.0495 | 2.1612 | 0.9377 | 0.0116 | 3.2015 | 0.0083 | 0.0083 |  | 0.4380 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0118 | 0.0046 | 0.4724 | 0.9504 | 0.0116 | 1.0096 | 0.0083 | 0.0083 |  | 1.0130 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0403 | 0.0386 | 2.6453 | 0.9346 | 0.0116 | 3.4602 | 0.0083 | 0.0083 |  | 0.5030 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0373 | 0.0495 | 2.1612 | 0.9377 | 0.0116 | 3.2015 | 0.0083 | 0.0083 |  | 0.4400 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0339 | 0.0433 | 1.9348 | 0.9396 | 0.0116 | 2.9132 | 0.0083 | 0.0083 |  | 0.4720 | 0.0000 |
| vggt_omega | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0116 | 0.0045 | 0.4389 | 0.9504 | 0.0116 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.1480 | 0.0419 | 1.7818 | 0.5942 | 0.0116 | 12.7117 | 1.0000 | 1.0000 | **COLLAPSE** | 169.3190 | 0.0000 |
| vggt_omega | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0014 | 0.2789 | 0.9605 | 0.0026 | 1.0000 | 0.0000 | 0.0000 |  | 0.0560 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0014 | 0.2789 | 0.9605 | 0.0026 | 1.0000 | 0.0000 | 0.0000 |  | 0.0560 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0014 | 0.2789 | 0.9605 | 0.0026 | 1.0000 | 0.0000 | 0.0000 |  | 0.0550 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0014 | 0.2789 | 0.9605 | 0.0026 | 1.0000 | 0.0000 | 0.0000 |  | 0.0560 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0014 | 0.2789 | 0.9605 | 0.0026 | 1.0000 | 0.0000 | 0.0000 |  | 0.0700 | 0.0000 |
| vggt_omega | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0014 | 0.2789 | 0.9605 | 0.0026 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0920 | 0.0194 | 0.8623 | 0.3116 | 0.0026 | 35.3322 | 1.0000 | 1.0000 | **COLLAPSE** | 246.0370 | 0.0000 |
| vggt_omega | vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0136 | 0.0067 | 0.3817 | 0.9675 | 0.0136 | 1.0000 | 0.0000 | 0.0000 |  | 0.0580 | 0.0000 |
| vggt_omega | vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0136 | 0.0067 | 0.3817 | 0.9675 | 0.0136 | 1.0000 | 0.0000 | 0.0000 |  | 0.0590 | 0.0000 |
| vggt_omega | vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0136 | 0.0067 | 0.3817 | 0.9675 | 0.0136 | 1.0000 | 0.0000 | 0.0000 |  | 0.0580 | 0.0000 |
| vggt_omega | vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0136 | 0.0067 | 0.3817 | 0.9675 | 0.0136 | 1.0000 | 0.0000 | 0.0000 |  | 0.0620 | 0.0000 |
| vggt_omega | vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0136 | 0.0067 | 0.3817 | 0.9675 | 0.0136 | 1.0000 | 0.0000 | 0.0000 |  | 0.0600 | 0.0000 |
| vggt_omega | vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0136 | 0.0067 | 0.3817 | 0.9675 | 0.0136 | 1.0000 | 0.0000 | — |  | 0.0000 | 0.0000 |
| vggt_omega | vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.1036 | 0.0297 | 1.8146 | 0.7882 | 0.0136 | 7.6022 | 1.0000 | 1.0000 | **COLLAPSE** | 154.3550 | 0.0000 |
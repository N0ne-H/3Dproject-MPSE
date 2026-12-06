# Auto-generated tables

source: `results` — 290 records
| 实验族 | 行数 |
|---|---|
| geo | 0 |
| l1 | 66 |
| l2_calib | 5 |
| l2_frameorder | 12 |
| l2_viewcount | 24 |
| l3 | 77 |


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

`ratio_base` = ATE / ATE(同场景 none)；> 5 判 collapse（协议硬规则，`uncond` 是必报负结果）。所有变体的优化器输入只有网络输出，GT 只在评测端出现（`gt_used_in_optimizer=False`）。

| method | dataset | scene | n_frames | align | ate | rpe_t | rpe_r | auc30 | base_ate | ratio_base | g_mean | g_kept | collapse |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vggt_ba_gated | 7scenes | chess | 100 | sim3 | 0.2617 | 0.1047 | 4.9316 | 0.3996 | 0.0435 | 6.0124 | 0.9465 | 1.0000 |  |
| vggt_ba_gated_cauchy | 7scenes | chess | 100 | sim3 | 0.0424 | 0.0189 | 1.1889 | 0.8878 | — | — | 0.5404 | 0.5417 |  |
| vggt_ba_gated_conf | 7scenes | chess | 100 | sim3 | 0.2200 | 0.0798 | 4.7742 | 0.4682 | 0.0435 | 5.0561 | 0.9465 | 1.0000 |  |
| vggt_ba_gated_init_b | 7scenes | chess | 100 | sim3 | 0.3733 | 0.1632 | 10.3081 | 0.2519 | — | — | 0.9465 | 1.0000 |  |
| vggt_ba_gated_scale | 7scenes | chess | 100 | sim3 | 0.3148 | 0.1189 | 6.5831 | 0.4050 | 0.0435 | 7.2340 | 0.9465 | 1.0000 |  |
| vggt_ba_none | 7scenes | chess | 100 | sim3 | 0.0435 | 0.0193 | 1.2078 | 0.8853 | 0.0435 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | 7scenes | chess | 100 | sim3 | 0.2362 | 0.0787 | 4.9438 | 0.5221 | 0.0422 | 5.5984 | 1.0000 | 1.0000 | **COLLAPSE** |
| vggt_ba_gated | 7scenes | fire | 100 | sim3 | 0.1953 | 0.0530 | 2.9072 | 0.5459 | 0.0268 | 7.2876 | 0.9457 | 1.0000 |  |
| vggt_ba_gated_cauchy | 7scenes | fire | 100 | sim3 | 0.0277 | 0.0093 | 0.7880 | 0.8997 | — | — | 0.2576 | 0.2583 |  |
| vggt_ba_gated_conf | 7scenes | fire | 100 | sim3 | 0.2325 | 0.0650 | 3.1473 | 0.4981 | 0.0268 | 8.6728 | 0.9457 | 1.0000 |  |
| vggt_ba_gated_init_b | 7scenes | fire | 100 | sim3 | 0.3677 | 0.1186 | 6.5281 | 0.3030 | — | — | 0.9457 | 1.0000 |  |
| vggt_ba_gated_scale | 7scenes | fire | 100 | sim3 | 0.1857 | 0.0509 | 2.9640 | 0.5467 | 0.0268 | 6.9290 | 0.9457 | 1.0000 |  |
| vggt_ba_none | 7scenes | fire | 100 | sim3 | 0.0268 | 0.0121 | 0.7830 | 0.9028 | 0.0268 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | 7scenes | fire | 100 | sim3 | 0.2088 | 0.0519 | 3.0726 | 0.5391 | — | — | 1.0000 | 1.0000 |  |
| vggt_ba_gated | 7scenes | heads | 100 | sim3 | 0.1251 | 0.0230 | 3.5027 | 0.4442 | 0.0151 | 8.3107 | 0.9088 | 1.0000 |  |
| vggt_ba_gated_cauchy | 7scenes | heads | 100 | sim3 | 0.0152 | 0.0059 | 0.5353 | 0.9281 | — | — | 0.0748 | 0.0750 |  |
| vggt_ba_gated_conf | 7scenes | heads | 100 | sim3 | 0.1231 | 0.0224 | 3.3155 | 0.4719 | 0.0151 | 8.1815 | 0.9088 | 1.0000 |  |
| vggt_ba_gated_init_b | 7scenes | heads | 100 | sim3 | 0.1494 | 0.0336 | 4.2329 | 0.3736 | — | — | 0.9088 | 1.0000 |  |
| vggt_ba_gated_scale | 7scenes | heads | 100 | sim3 | 0.1107 | 0.0222 | 3.2317 | 0.5292 | 0.0151 | 7.3539 | 0.9088 | 1.0000 |  |
| vggt_ba_none | 7scenes | heads | 100 | sim3 | 0.0151 | 0.0065 | 0.5884 | 0.9145 | 0.0151 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | 7scenes | heads | 100 | sim3 | 0.1699 | 0.0260 | 3.2314 | 0.2601 | — | — | 1.0000 | 1.0000 |  |
| vggt_ba_gated | 7scenes | office | 100 | sim3 | 0.2931 | 0.1200 | 5.9798 | 0.4197 | 0.1365 | 2.1472 | 0.9592 | 1.0000 |  |
| vggt_ba_gated_cauchy | 7scenes | office | 100 | sim3 | 0.1120 | 0.0448 | 2.5125 | 0.7569 | — | — | 0.8406 | 0.8417 |  |
| vggt_ba_gated_conf | 7scenes | office | 100 | sim3 | 0.2576 | 0.1144 | 5.9058 | 0.4734 | 0.1365 | 1.8871 | 0.9592 | 1.0000 |  |
| vggt_ba_gated_init_b | 7scenes | office | 100 | sim3 | 0.7689 | 0.3757 | 29.3637 | 0.0471 | — | — | 0.9592 | 1.0000 |  |
| vggt_ba_gated_scale | 7scenes | office | 100 | sim3 | 0.2399 | 0.1050 | 5.9085 | 0.4816 | 0.1365 | 1.7571 | 0.9592 | 1.0000 |  |
| vggt_ba_none | 7scenes | office | 100 | sim3 | 0.1365 | 0.0636 | 2.8222 | 0.7244 | 0.1365 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | 7scenes | office | 100 | sim3 | 0.2867 | 0.1182 | 4.9563 | 0.4765 | — | — | 1.0000 | 1.0000 |  |
| vggt_ba_gated | 7scenes | pumpkin | 100 | sim3 | 0.2020 | 0.0616 | 2.3417 | 0.5356 | 0.1348 | 1.4977 | 0.8153 | 1.0000 |  |
| vggt_ba_gated_cauchy | 7scenes | pumpkin | 100 | sim3 | 0.1310 | 0.0560 | 1.6354 | 0.7178 | — | — | 0.0997 | 0.1000 |  |
| vggt_ba_gated_conf | 7scenes | pumpkin | 100 | sim3 | 0.1870 | 0.0636 | 2.4418 | 0.5665 | 0.1348 | 1.3865 | 0.8153 | 1.0000 |  |
| vggt_ba_gated_init_b | 7scenes | pumpkin | 100 | sim3 | 0.6389 | 0.1333 | 7.8230 | 0.1276 | — | — | 0.8153 | 1.0000 |  |
| vggt_ba_gated_scale | 7scenes | pumpkin | 100 | sim3 | 0.1919 | 0.0607 | 2.2921 | 0.5491 | 0.1348 | 1.4230 | 0.8153 | 1.0000 |  |
| vggt_ba_none | 7scenes | pumpkin | 100 | sim3 | 0.1348 | 0.0560 | 1.6579 | 0.7107 | 0.1348 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | 7scenes | pumpkin | 100 | sim3 | 0.2206 | 0.0654 | 2.4878 | 0.5025 | — | — | 1.0000 | 1.0000 |  |
| vggt_ba_gated | 7scenes | redkitchen | 100 | sim3 | 0.6204 | 0.2338 | 12.1697 | 0.1653 | 0.0902 | 6.8806 | 0.9478 | 1.0000 |  |
| vggt_ba_gated_cauchy | 7scenes | redkitchen | 100 | sim3 | 0.0857 | 0.0544 | 2.7593 | 0.8161 | — | — | 0.7739 | 0.7750 |  |
| vggt_ba_gated_conf | 7scenes | redkitchen | 100 | sim3 | 0.6034 | 0.2099 | 11.7536 | 0.1895 | 0.0902 | 6.6921 | 0.9478 | 1.0000 |  |
| vggt_ba_gated_init_b | 7scenes | redkitchen | 100 | sim3 | 0.8381 | 0.4144 | 29.0074 | 0.0514 | — | — | 0.9478 | 1.0000 |  |
| vggt_ba_gated_scale | 7scenes | redkitchen | 100 | sim3 | 0.4946 | 0.2245 | 9.1635 | 0.2736 | 0.0902 | 5.4853 | 0.9478 | 1.0000 |  |
| vggt_ba_none | 7scenes | redkitchen | 100 | sim3 | 0.0902 | 0.0541 | 2.7631 | 0.8138 | 0.0902 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | 7scenes | redkitchen | 100 | sim3 | 0.5349 | 0.1974 | 10.5499 | 0.2164 | — | — | 1.0000 | 1.0000 |  |
| vggt_ba_gated | 7scenes | stairs | 100 | sim3 | 0.1363 | 0.0465 | 2.1019 | 0.5660 | 0.0392 | 3.4781 | 0.7473 | 0.9750 |  |
| vggt_ba_gated_cauchy | 7scenes | stairs | 100 | sim3 | 0.0512 | 0.0182 | 0.6787 | 0.8609 | — | — | 0.0083 | 0.0083 |  |
| vggt_ba_gated_conf | 7scenes | stairs | 100 | sim3 | 0.1263 | 0.0438 | 1.9938 | 0.5719 | 0.0392 | 3.2251 | 0.7473 | 0.9750 |  |
| vggt_ba_gated_init_b | 7scenes | stairs | 100 | sim3 | 0.1384 | 0.0558 | 2.3942 | 0.5407 | — | — | 0.7473 | 0.9750 |  |
| vggt_ba_gated_scale | 7scenes | stairs | 100 | sim3 | 0.1283 | 0.0509 | 2.2921 | 0.5514 | 0.0392 | 3.2754 | 0.7473 | 0.9750 |  |
| vggt_ba_none | 7scenes | stairs | 100 | sim3 | 0.0392 | 0.0174 | 0.6819 | 0.8585 | 0.0392 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | 7scenes | stairs | 100 | sim3 | 0.0746 | 0.0241 | 1.6710 | 0.6655 | — | — | 1.0000 | 1.0000 |  |
| vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.1113 | 0.0436 | 2.4367 | 0.2941 | 0.0103 | 10.8312 | 0.8845 | 1.0000 |  |
| vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0076 | 0.6473 | 0.8772 | — | — | 0.1910 | 0.1917 |  |
| vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.1009 | 0.0387 | 2.4291 | 0.2949 | 0.0103 | 9.8121 | 0.8845 | 1.0000 |  |
| vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.1660 | 0.0875 | 7.7352 | 0.1039 | — | — | 0.8845 | 1.0000 |  |
| vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.1067 | 0.0413 | 2.3614 | 0.2814 | 0.0103 | 10.3820 | 0.8845 | 1.0000 |  |
| vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.0103 | 0.0068 | 0.6196 | 0.8805 | 0.0103 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg1_xyz | 80 | sim3 | 0.1130 | 0.0456 | 2.9091 | 0.2471 | — | — | 1.0000 | 1.0000 |  |
| vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.1761 | 0.0771 | 3.0836 | 0.5884 | 0.0208 | 8.4531 | 0.7736 | 1.0000 |  |
| vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0118 | 0.0046 | 0.4724 | 0.9504 | — | — | 0.0083 | 0.0083 |  |
| vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0800 | 0.0361 | 1.6841 | 0.7753 | 0.0208 | 3.8417 | 0.7736 | 1.0000 |  |
| vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.4507 | 0.0998 | 3.8072 | 0.3303 | — | — | 0.7736 | 1.0000 |  |
| vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.1204 | 0.0489 | 1.9358 | 0.6849 | 0.0208 | 5.7813 | 0.7736 | 1.0000 |  |
| vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.0208 | 0.0053 | 0.4651 | 0.9437 | 0.0208 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg2_desk | 100 | sim3 | 0.1480 | 0.0419 | 1.7818 | 0.5942 | — | — | 1.0000 | 1.0000 |  |
| vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0696 | 0.0203 | 0.9220 | 0.4844 | 0.0032 | 22.0087 | 0.7020 | 1.0000 |  |
| vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0026 | 0.0014 | 0.2789 | 0.9605 | — | — | 0.0000 | 0.0000 |  |
| vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0580 | 0.0219 | 0.9080 | 0.5703 | 0.0032 | 18.3213 | 0.7020 | 1.0000 |  |
| vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0910 | 0.0261 | 1.0835 | 0.3218 | — | — | 0.7020 | 1.0000 |  |
| vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0458 | 0.0189 | 0.8377 | 0.6275 | 0.0032 | 14.4724 | 0.7020 | 1.0000 |  |
| vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0032 | 0.0017 | 0.2863 | 0.9521 | 0.0032 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg2_xyz | 100 | sim3 | 0.0920 | 0.0194 | 0.8623 | 0.3116 | — | — | 1.0000 | 1.0000 |  |
| vggt_ba_gated | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.2907 | 0.0656 | 2.8486 | 0.5130 | 0.0273 | 10.6447 | 0.8117 | 1.0000 |  |
| vggt_ba_gated_cauchy | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0136 | 0.0067 | 0.3817 | 0.9675 | — | — | 0.0000 | 0.0000 |  |
| vggt_ba_gated_conf | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.3973 | 0.0810 | 3.6098 | 0.4240 | 0.0273 | 14.5513 | 0.8117 | 1.0000 |  |
| vggt_ba_gated_init_b | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.3481 | 0.0837 | 4.0976 | 0.4329 | — | — | 0.8117 | 1.0000 |  |
| vggt_ba_gated_scale | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.2822 | 0.0585 | 2.9640 | 0.5075 | 0.0273 | 10.3337 | 0.8117 | 1.0000 |  |
| vggt_ba_none | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.0273 | 0.0087 | 0.5094 | 0.9465 | 0.0273 | 1.0000 | 0.0000 | — |  |
| vggt_ba_uncond | tum_rgbd | rgbd_dataset_freiburg3_long_office_household | 100 | sim3 | 0.1036 | 0.0297 | 1.8146 | 0.7882 | — | — | 1.0000 | 1.0000 |  |

## LaTeX


### pose
```latex
\begin{tabular}{lllrrrrrrrrrr}
\toprule
method & dataset & scene & n\_frames & align & ate & rpe\_t & rpe\_r & auc5 & auc15 & auc30 & runtime\_s & peak\_vram\_gb \\
\midrule
colmap & 7scenes & chess & 100 & sim3 & 0.0435 & 0.0214 & 1.0616 & 0.4346 & 0.7838 & 0.8900 & — & — \\
colmap & 7scenes & chess & 100 & se3 & 2.7662 & 1.2756 & 1.0616 & 0.4346 & 0.7838 & 0.8900 & — & — \\
vggt & 7scenes & chess & 100 & sim3 & 0.0435 & 0.0193 & 1.2078 & 0.4063 & 0.7741 & 0.8853 & — & — \\
vggt & 7scenes & chess & 100 & se3 & 0.4897 & 0.2196 & 1.2078 & 0.4063 & 0.7741 & 0.8853 & — & — \\
vggt_omega & 7scenes & chess & 100 & sim3 & 0.0422 & 0.0185 & 1.1911 & 0.4138 & 0.7794 & 0.8883 & — & — \\
vggt_omega & 7scenes & chess & 100 & se3 & 0.4852 & 0.2175 & 1.1911 & 0.4138 & 0.7794 & 0.8883 & — & — \\
colmap & 7scenes & fire & 100 & sim3 & 0.0342 & 0.0162 & 0.7159 & 0.4485 & 0.7995 & 0.8991 & — & — \\
colmap & 7scenes & fire & 100 & se3 & 2.9295 & 0.9912 & 0.7159 & 0.4485 & 0.7995 & 0.8991 & — & — \\
vggt & 7scenes & fire & 100 & sim3 & 0.0268 & 0.0121 & 0.7830 & 0.4422 & 0.8060 & 0.9028 & — & — \\
vggt & 7scenes & fire & 100 & se3 & 0.3398 & 0.1151 & 0.7830 & 0.4422 & 0.8060 & 0.9028 & — & — \\
vggt_omega & 7scenes & fire & 100 & sim3 & 0.0276 & 0.0091 & 0.7889 & 0.4245 & 0.7995 & 0.8997 & — & — \\
vggt_omega & 7scenes & fire & 100 & se3 & 0.3427 & 0.1164 & 0.7889 & 0.4245 & 0.7995 & 0.8997 & — & — \\
colmap & 7scenes & heads & 100 & sim3 & 0.0199 & 0.0073 & 0.6295 & 0.4165 & 0.7863 & 0.8921 & — & — \\
colmap & 7scenes & heads & 100 & se3 & 3.0892 & 0.4418 & 0.6295 & 0.4165 & 0.7863 & 0.8921 & — & — \\
vggt & 7scenes & heads & 100 & sim3 & 0.0151 & 0.0065 & 0.5884 & 0.5235 & 0.8297 & 0.9145 & — & — \\
vggt & 7scenes & heads & 100 & se3 & 0.0475 & 0.0097 & 0.5884 & 0.5235 & 0.8297 & 0.9145 & — & — \\
vggt_omega & 7scenes & heads & 100 & sim3 & 0.0152 & 0.0059 & 0.5370 & 0.5875 & 0.8559 & 0.9279 & — & — \\
vggt_omega & 7scenes & heads & 100 & se3 & 0.0202 & 0.0064 & 0.5370 & 0.5875 & 0.8559 & 0.9279 & — & — \\
colmap & 7scenes & office & 98 & sim3 & 0.1128 & 0.0498 & 2.0103 & 0.1946 & 0.5905 & 0.7755 & — & — \\
colmap & 7scenes & office & 98 & se3 & 2.7021 & 1.4499 & 2.0103 & 0.1946 & 0.5905 & 0.7755 & — & — \\
vggt & 7scenes & office & 100 & sim3 & 0.1365 & 0.0636 & 2.8222 & 0.1356 & 0.5051 & 0.7244 & — & — \\
vggt & 7scenes & office & 100 & se3 & 0.5450 & 0.3008 & 2.8222 & 0.1356 & 0.5051 & 0.7244 & — & — \\
vggt_omega & 7scenes & office & 100 & sim3 & 0.1118 & 0.0449 & 2.5225 & 0.1723 & 0.5516 & 0.7574 & — & — \\
vggt_omega & 7scenes & office & 100 & se3 & 0.5658 & 0.3140 & 2.5225 & 0.1723 & 0.5516 & 0.7574 & — & — \\
colmap & 7scenes & pumpkin & 100 & sim3 & 0.1338 & 0.0593 & 1.5577 & 0.1558 & 0.5291 & 0.7174 & — & — \\
colmap & 7scenes & pumpkin & 100 & se3 & 3.0612 & 0.8725 & 1.5577 & 0.1558 & 0.5291 & 0.7174 & — & — \\
vggt & 7scenes & pumpkin & 100 & sim3 & 0.1348 & 0.0560 & 1.6579 & 0.1362 & 0.5177 & 0.7107 & — & — \\
vggt & 7scenes & pumpkin & 100 & se3 & 0.5322 & 0.1524 & 1.6579 & 0.1362 & 0.5177 & 0.7107 & — & — \\
vggt_omega & 7scenes & pumpkin & 100 & sim3 & 0.1309 & 0.0560 & 1.6362 & 0.1440 & 0.5255 & 0.7178 & — & — \\
vggt_omega & 7scenes & pumpkin & 100 & se3 & 0.5297 & 0.1522 & 1.6362 & 0.1440 & 0.5255 & 0.7178 & — & — \\
colmap & 7scenes & redkitchen & 100 & sim3 & 0.0859 & 0.0518 & 2.5567 & 0.2366 & 0.6681 & 0.8270 & — & — \\
colmap & 7scenes & redkitchen & 100 & se3 & 2.2725 & 1.0966 & 2.5567 & 0.2366 & 0.6681 & 0.8270 & — & — \\
vggt & 7scenes & redkitchen & 100 & sim3 & 0.0902 & 0.0541 & 2.7631 & 0.2102 & 0.6443 & 0.8138 & — & — \\
vggt & 7scenes & redkitchen & 100 & se3 & 0.8831 & 0.4425 & 2.7631 & 0.2102 & 0.6443 & 0.8138 & — & — \\
vggt_omega & 7scenes & redkitchen & 100 & sim3 & 0.0857 & 0.0543 & 2.7578 & 0.2091 & 0.6463 & 0.8161 & — & — \\
vggt_omega & 7scenes & redkitchen & 100 & se3 & 0.8962 & 0.4489 & 2.7578 & 0.2091 & 0.6463 & 0.8161 & — & — \\
colmap & 7scenes & stairs & 100 & sim3 & 0.0546 & 0.0154 & 0.6518 & 0.3629 & 0.7204 & 0.8496 & — & — \\
colmap & 7scenes & stairs & 100 & se3 & 2.6586 & 0.8367 & 0.6518 & 0.3629 & 0.7204 & 0.8496 & — & — \\
vggt & 7scenes & stairs & 100 & sim3 & 0.0392 & 0.0174 & 0.6819 & 0.3769 & 0.7387 & 0.8585 & — & — \\
vggt & 7scenes & stairs & 100 & se3 & 0.5014 & 0.1602 & 0.6819 & 0.3769 & 0.7387 & 0.8585 & — & — \\
vggt_omega & 7scenes & stairs & 100 & sim3 & 0.0513 & 0.0198 & 0.6798 & 0.3782 & 0.7425 & 0.8607 & — & — \\
vggt_omega & 7scenes & stairs & 100 & se3 & 0.5048 & 0.1640 & 0.6798 & 0.3782 & 0.7425 & 0.8607 & — & — \\
colmap & tum_rgbd & rgbd_dataset_freiburg1_xyz & 80 & se3 & 3.5648 & 2.0977 & 0.8009 & 0.2538 & 0.6247 & 0.7921 & 92.7000 & 0.0000 \\
colmap & tum_rgbd & rgbd_dataset_freiburg1_xyz & 80 & sim3 & 0.0191 & 0.0106 & 0.8009 & 0.2538 & 0.6247 & 0.7921 & 92.7000 & 0.0000 \\
vggt & tum_rgbd & rgbd_dataset_freiburg1_xyz & 80 & sim3 & 0.0103 & 0.0068 & 0.6196 & 0.4654 & 0.7768 & 0.8805 & 9.0000 & 12.6000 \\
vggt & tum_rgbd & rgbd_dataset_freiburg1_xyz & 80 & se3 & 0.0471 & 0.0267 & 0.6196 & 0.4654 & 0.7768 & 0.8805 & 9.0000 & 12.6000 \\
vggt_omega & tum_rgbd & rgbd_dataset_freiburg1_xyz & 80 & sim3 & 0.0101 & 0.0074 & 0.6446 & 0.4173 & 0.7683 & 0.8788 & — & — \\
vggt_omega & tum_rgbd & rgbd_dataset_freiburg1_xyz & 80 & se3 & 0.0580 & 0.0333 & 0.6446 & 0.4173 & 0.7683 & 0.8788 & — & — \\
colmap & tum_rgbd & rgbd_dataset_freiburg2_desk & 100 & sim3 & 0.0224 & 0.0052 & 0.4476 & 0.7288 & 0.9058 & 0.9526 & — & — \\
colmap & tum_rgbd & rgbd_dataset_freiburg2_desk & 100 & se3 & 2.1658 & 0.2237 & 0.4476 & 0.7288 & 0.9058 & 0.9526 & — & — \\
vggt & tum_rgbd & rgbd_dataset_freiburg2_desk & 100 & sim3 & 0.0208 & 0.0053 & 0.4651 & 0.7052 & 0.8897 & 0.9437 & — & — \\
vggt & tum_rgbd & rgbd_dataset_freiburg2_desk & 100 & se3 & 1.0796 & 0.1122 & 0.4651 & 0.7052 & 0.8897 & 0.9437 & — & — \\
vggt_omega & tum_rgbd & rgbd_dataset_freiburg2_desk & 100 & sim3 & 0.0116 & 0.0045 & 0.4389 & 0.7153 & 0.9016 & 0.9504 & — & — \\
vggt_omega & tum_rgbd & rgbd_dataset_freiburg2_desk & 100 & se3 & 1.0587 & 0.1106 & 0.4389 & 0.7153 & 0.9016 & 0.9504 & — & — \\
colmap & tum_rgbd & rgbd_dataset_freiburg2_xyz & 100 & sim3 & 0.0035 & 0.0018 & 0.2931 & 0.6351 & 0.8656 & 0.9308 & — & — \\
colmap & tum_rgbd & rgbd_dataset_freiburg2_xyz & 100 & se3 & 3.1737 & 0.2473 & 0.2931 & 0.6351 & 0.8656 & 0.9308 & — & — \\
vggt & tum_rgbd & rgbd_dataset_freiburg2_xyz & 100 & sim3 & 0.0032 & 0.0017 & 0.2863 & 0.7545 & 0.9065 & 0.9521 & — & — \\
vggt & tum_rgbd & rgbd_dataset_freiburg2_xyz & 100 & se3 & 0.1377 & 0.0106 & 0.2863 & 0.7545 & 0.9065 & 0.9521 & — & — \\
vggt_omega & tum_rgbd & rgbd_dataset_freiburg2_xyz & 100 & sim3 & 0.0026 & 0.0014 & 0.2789 & 0.7798 & 0.9217 & 0.9605 & — & — \\
vggt_omega & tum_rgbd & rgbd_dataset_freiburg2_xyz & 100 & se3 & 0.0963 & 0.0073 & 0.2789 & 0.7798 & 0.9217 & 0.9605 & — & — \\
colmap & tum_rgbd & rgbd_dataset_freiburg3_long_office_household & 100 & sim3 & 0.0272 & 0.0067 & 0.3607 & 0.7133 & 0.9022 & 0.9510 & — & — \\
colmap & tum_rgbd & rgbd_dataset_freiburg3_long_office_household & 100 & se3 & 1.8484 & 0.1043 & 0.3607 & 0.7133 & 0.9022 & 0.9510 & — & — \\
vggt & tum_rgbd & rgbd_dataset_freiburg3_long_office_household & 100 & sim3 & 0.0273 & 0.0087 & 0.5094 & 0.7014 & 0.8945 & 0.9465 & — & — \\
vggt & tum_rgbd & rgbd_dataset_freiburg3_long_office_household & 100 & se3 & 1.1460 & 0.0629 & 0.5094 & 0.7014 & 0.8945 & 0.9465 & — & — \\
vggt_omega & tum_rgbd & rgbd_dataset_freiburg3_long_office_household & 100 & sim3 & 0.0136 & 0.0067 & 0.3817 & 0.8158 & 0.9354 & 0.9675 & — & — \\
vggt_omega & tum_rgbd & rgbd_dataset_freiburg3_long_office_household & 100 & se3 & 1.1619 & 0.0638 & 0.3817 & 0.8158 & 0.9354 & 0.9675 & — & — \\
\bottomrule
\end{tabular}

```

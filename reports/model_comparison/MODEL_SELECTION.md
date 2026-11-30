# FoodCalorieAI - Model Selection

## Object Detection

Both models recognize the same 50 food classes.

| Metric | YOLO11n | YOLO26n |
|---|---:|---:|
| Precision | 84.7454% | 84.8141% |
| Recall | 83.6155% | 81.4696% |
| mAP50 | 88.2903% | 86.9594% |
| mAP50-95 | 67.9376% | 67.0519% |
| Parameters | 2616790 | 2557700 |
| Mean CPU latency | 46.8951 ms | 47.4874 ms |
| P95 CPU latency | 62.8562 ms | 69.7996 ms |

Selected model: YOLO26n.

YOLO11n achieved higher aggregate mAP scores.
However, YOLO26n detected both fried rice and fried egg
in a practical multi-food test where YOLO11n missed
the fried rice.

The deployment decision prioritizes practical meal
analysis, model size and comparable CPU latency.

The practical comparison contains 10 images without
complete ground-truth annotations. It does not establish
that YOLO26n is universally more accurate.

## Weight Regression

| Metric | EfficientNet-B0 | ResNet18 |
|---|---:|---:|
| Test MAE (g) | 25.3089 | 25.0814 |
| Test RMSE (g) | 36.6399 | 37.5891 |
| R2 | 0.9364 | 0.9331 |
| MAPE (%) | 20.5103 | 23.0052 |
| Parameters | 4171645 | 11242305 |
| Mean CPU latency (ms) | 28.4416 | 28.6569 |

Selected model: EfficientNet-B0.

EfficientNet-B0 provides a smaller architecture,
lower RMSE and MAPE, higher R2, and comparable
MAE and CPU latency.

## Official Deployment

- Detection: YOLO26n, 50 classes
- Weight estimation: EfficientNet-B0
- Detection image size: 640
- Default confidence: 0.25
- Automatic single-food and multi-food estimation

## Limitations

- Food detection may miss or misclassify objects.
- Weight regression estimates total meal weight.
- Individual food weights are allocated using
  crop-based predictions and normalization.
- Individual portion accuracy has not been validated
  against measured per-food ground truth.
- Nutrition values are estimates.
- Detection accuracy metrics originate from Kaggle tests.
- CPU latency was measured locally on 30 images,
  with three repetitions per detection model.

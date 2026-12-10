# Fogo & Flame Kitchen — Forecasting Evaluation & FVA Report

## 1. Validation Design (Zero Data Leakage)
- **Method**: 4-fold expanding-window rolling-origin cross-validation across `FY2027 P7`–`P10` (28-day test horizons per fold), holding out `P11` as live forward horizon.
- **Strict Leakage Controls**: All lagged target features (`lag_7`, `lag_14`, `lag_21`, `lag_28`, `ma4w_dow`, `roll7_lag7`) are computed strictly prior to `test_start` (`max(train_date) < min(test_date)`), and partial intraday `2026-12-10` is excluded from full-day training.

## 2. Model Benchmark Summary (4-Fold Mean Out-of-Sample Metrics)

| Model | WAPE_Pct | MAE_RM | RMSE_RM | Bias_Pct |
| --- | --- | --- | --- | --- |
| HistGradientBoosting | 9.72 | 737.8 | 964.25 | 0.93 |
| RidgeCalendar | 9.83 | 745.51 | 989.76 | 0.63 |
| HoltWintersETS | 10.64 | 808.02 | 1124.51 | -0.68 |
| SeasonalNaive4W | 11.76 | 892.34 | 1206.44 | -0.19 |

**Selected Production Model**: `HistGradientBoosting` (lowest out-of-sample WAPE = **9.72%**).

## 3. Per-Fold Model Comparison

| Fold | Model | WAPE_Pct | MAE_RM | RMSE_RM | Bias_Pct |
| --- | --- | --- | --- | --- | --- |
| Fold1_FY27_P7 | SeasonalNaive4W | 12.7 | 984.71 | 1332.38 | -3.07 |
| Fold1_FY27_P7 | HoltWintersETS | 12.09 | 937.12 | 1264.05 | -5.28 |
| Fold1_FY27_P7 | RidgeCalendar | 9.98 | 773.66 | 1050.87 | 0.89 |
| Fold1_FY27_P7 | HistGradientBoosting | 10.25 | 794.76 | 1053.81 | 0.76 |
| Fold2_FY27_P8 | SeasonalNaive4W | 11.87 | 887.44 | 1141.13 | 2.5 |
| Fold2_FY27_P8 | HoltWintersETS | 9.52 | 711.8 | 978.56 | -0.26 |
| Fold2_FY27_P8 | RidgeCalendar | 9.23 | 690.19 | 865.97 | 0.52 |
| Fold2_FY27_P8 | HistGradientBoosting | 8.98 | 671.4 | 874.88 | -2.66 |
| Fold3_FY27_P9 | SeasonalNaive4W | 11.05 | 839.82 | 1218.34 | -2.23 |
| Fold3_FY27_P9 | HoltWintersETS | 10.05 | 764.34 | 1170.32 | -2.13 |
| Fold3_FY27_P9 | RidgeCalendar | 9.92 | 754.17 | 1030.39 | -1.78 |
| Fold3_FY27_P9 | HistGradientBoosting | 8.98 | 682.4 | 897.46 | 0.21 |
| Fold4_FY27_P10 | SeasonalNaive4W | 11.42 | 857.39 | 1133.91 | 2.04 |
| Fold4_FY27_P10 | HoltWintersETS | 10.91 | 818.81 | 1085.1 | 4.95 |
| Fold4_FY27_P10 | RidgeCalendar | 10.18 | 764.03 | 1011.82 | 2.9 |
| Fold4_FY27_P10 | HistGradientBoosting | 10.69 | 802.65 | 1030.84 | 5.4 |

## 4. Forecast Value Added (Manager Override Analysis)
- **System Original Forecast WAPE (`HistGradientBoosting`)**: **9.73%** (Bias: `+0.93%`)
- **Manager Forecast WAPE**: **8.56%** (Bias: `+1.00%`)
- **Net Forecast Value Added (FVA)**: **`+1.17 pp`**

| CasaID | Original_WAPE_Pct | Manager_WAPE_Pct | FVA_pp | Original_Bias_Pct | Manager_Bias_Pct |
| --- | --- | --- | --- | --- | --- |
| SBJ | 13.25 | 11.67 | 1.58 | -0.3 | -0.3 |
| CLF | 10.63 | 9.16 | 1.47 | 1.8 | 1.88 |
| MVG | 9.1 | 7.86 | 1.24 | 1.19 | 0.95 |
| BTG | 8.89 | 7.8 | 1.09 | 1.81 | 2.06 |
| CIC | 9.78 | 8.79 | 0.99 | -0.18 | 0.08 |
| SWP | 8.63 | 7.74 | 0.89 | 1.1 | 1.28 |

## 5. Generated Visual Artifacts
- `outputs/charts/forecast_backtest_model_comparison.png`
- `outputs/charts/forecast_actual_vs_pred_casas.png`
- `outputs/charts/forecast_fva_by_casa.png`
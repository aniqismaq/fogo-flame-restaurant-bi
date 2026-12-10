"""Rolling-origin time-series cross-validation and model selection (zero leakage)."""
from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
import pandas as pd

from python.forecasting.feature_engineering import build_daily_forecast_frame
from python.forecasting.model_training import (
    predict_hist_gbm,
    predict_holt_winters_ets,
    predict_ridge_calendar,
    predict_seasonal_naive_4w,
)


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Compute WAPE%, MAE, RMSE, and Bias%."""
    denom = float(np.sum(y_true))
    abs_err = np.abs(y_true - y_pred)
    wape = 100.0 * float(np.sum(abs_err)) / denom if denom > 0 else 0.0
    mae = float(np.mean(abs_err))
    rmse = float(np.sqrt(np.mean((y_true - y_pred) ** 2)))
    bias = 100.0 * float(np.sum(y_pred - y_true)) / denom if denom > 0 else 0.0
    return {
        "WAPE_Pct": round(wape, 2),
        "MAE_RM": round(mae, 2),
        "RMSE_RM": round(rmse, 2),
        "Bias_Pct": round(bias, 2),
    }


def run_rolling_origin_backtest() -> Tuple[pd.DataFrame, pd.DataFrame, str, pd.DataFrame]:
    """Evaluate 4 models across 4 rolling 28-day folds (FY2027 P7-P10) + holdout P11."""
    df = build_daily_forecast_frame()

    # 4 expanding-window folds covering FY2027 P7, P8, P9, P10 (each 28 days)
    folds = [
        ("Fold1_FY27_P7", pd.Timestamp("2026-08-17"), pd.Timestamp("2026-09-13")),
        ("Fold2_FY27_P8", pd.Timestamp("2026-09-14"), pd.Timestamp("2026-10-11")),
        ("Fold3_FY27_P9", pd.Timestamp("2026-10-12"), pd.Timestamp("2026-11-08")),
        ("Fold4_FY27_P10", pd.Timestamp("2026-11-09"), pd.Timestamp("2026-12-06")),
    ]

    fold_records = []
    oof_preds = []

    for fold_name, test_start, test_end in folds:
        train_df = df[(df["FullDate"] < test_start) & df["IsFullElapsedDay"]].copy()
        test_df = df[(df["FullDate"] >= test_start) & (df["FullDate"] <= test_end)].copy().reset_index(drop=True)
        assert train_df["FullDate"].max() < test_df["FullDate"].min(), "Data leakage detected!"

        y_true = test_df["ActualNetSalesRM"].to_numpy(dtype=float)
        models = {
            "SeasonalNaive4W": predict_seasonal_naive_4w(test_df),
            "HoltWintersETS": predict_holt_winters_ets(train_df, test_df),
            "RidgeCalendar": predict_ridge_calendar(train_df, test_df),
            "HistGradientBoosting": predict_hist_gbm(train_df, test_df),
        }

        fold_df = test_df[["DateKey", "FullDate", "FiscalPeriod", "CasaID", "OutletTier", "ActualNetSalesRM", "IsSpecialDay"]].copy()
        fold_df["Fold"] = fold_name
        for mname, y_hat in models.items():
            metrics = compute_metrics(y_true, y_hat)
            fold_records.append({"Fold": fold_name, "Model": mname, **metrics})
            fold_df[f"Pred_{mname}"] = np.round(y_hat, 2)
        oof_preds.append(fold_df)

    cv_results = pd.DataFrame(fold_records)
    summary = (
        cv_results.groupby("Model", as_index=False)[["WAPE_Pct", "MAE_RM", "RMSE_RM", "Bias_Pct"]]
        .mean()
        .sort_values("WAPE_Pct")
        .reset_index(drop=True)
    )
    summary["WAPE_Pct"] = summary["WAPE_Pct"].round(2)
    summary["MAE_RM"] = summary["MAE_RM"].round(2)
    summary["RMSE_RM"] = summary["RMSE_RM"].round(2)
    summary["Bias_Pct"] = summary["Bias_Pct"].round(2)

    winner_model = str(summary.iloc[0]["Model"])
    oof_all = pd.concat(oof_preds, ignore_index=True)
    return cv_results, summary, winner_model, oof_all

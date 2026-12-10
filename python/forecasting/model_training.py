"""Forecasting model definitions: Baseline Naive, Holt-Winters ETS, Ridge, HistGradientBoosting."""
from __future__ import annotations

import warnings
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from python.forecasting.feature_engineering import FEATURE_COLS


def predict_seasonal_naive_4w(test_df: pd.DataFrame) -> np.ndarray:
    """Baseline 1: Causal 4-week same-weekday moving average."""
    preds = test_df["ma4w_dow"].fillna(test_df["lag_7"]).fillna(test_df["TargetSalesRM"]).to_numpy(dtype=float)
    return np.maximum(0.0, preds)


def predict_holt_winters_ets(train_df: pd.DataFrame, test_df: pd.DataFrame) -> np.ndarray:
    """Model 2: Per-Casa Holt-Winters Exponential Smoothing (weekly seasonal period=7)."""
    preds = np.zeros(len(test_df), dtype=float)
    for cid, sub_test in test_df.groupby("CasaID"):
        sub_train = train_df[train_df["CasaID"] == cid].sort_values("FullDate")
        y = sub_train["ActualNetSalesRM"].to_numpy(dtype=float)
        horizon = len(sub_test)
        if len(y) < 28:
            preds[sub_test.index] = sub_test["ma4w_dow"].to_numpy(dtype=float)
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                fit = ExponentialSmoothing(
                    y,
                    trend="add",
                    seasonal="mul",
                    seasonal_periods=7,
                    initialization_method="estimated",
                ).fit(optimized=True)
                fc = fit.forecast(horizon)
            except Exception:
                fc = np.repeat(np.mean(y[-28:]), horizon)
        preds[sub_test.index] = np.maximum(0.0, fc)
    return preds


def predict_ridge_calendar(train_df: pd.DataFrame, test_df: pd.DataFrame) -> np.ndarray:
    """Model 3: Standardized Ridge Regression with Malaysian calendar & causal lag features."""
    tr = train_df.dropna(subset=FEATURE_COLS + ["ActualNetSalesRM"]).copy()
    X_tr = tr[FEATURE_COLS].astype(float).to_numpy()
    y_tr = tr["ActualNetSalesRM"].to_numpy(dtype=float)

    X_te = test_df[FEATURE_COLS].astype(float).fillna(0.0).to_numpy()
    pipe = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
    pipe.fit(X_tr, y_tr)
    return np.maximum(0.0, pipe.predict(X_te))


def predict_hist_gbm(train_df: pd.DataFrame, test_df: pd.DataFrame) -> np.ndarray:
    """Model 4: HistGradientBoostingRegressor on calendar & causal lag features."""
    tr = train_df.dropna(subset=FEATURE_COLS + ["ActualNetSalesRM"]).copy()
    X_tr = tr[FEATURE_COLS].astype(float).to_numpy()
    y_tr = tr["ActualNetSalesRM"].to_numpy(dtype=float)

    X_te = test_df[FEATURE_COLS].astype(float).fillna(0.0).to_numpy()
    model = HistGradientBoostingRegressor(
        max_iter=200,
        max_depth=5,
        learning_rate=0.05,
        min_samples_leaf=20,
        random_state=42,
    )
    model.fit(X_tr, y_tr)
    return np.maximum(0.0, model.predict(X_te))

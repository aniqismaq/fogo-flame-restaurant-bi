"""Integration tests for leakage-free time-series CV forecasting & FVA."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.forecasting.backtest_evaluator import run_rolling_origin_backtest
from python.forecasting.feature_engineering import build_daily_forecast_frame
from python.utils.db_connector import query_df


def test_strict_chronological_lag_no_leakage() -> None:
    """Verify lag_7 and ma4w_dow never peek at current or future actuals."""
    df = build_daily_forecast_frame()
    btg = df[df["CasaID"] == "BTG"].sort_values("FullDate").reset_index(drop=True)
    # Row 14's lag_7 must equal Row 7's ActualNetSalesRM
    assert abs(btg.loc[14, "lag_7"] - btg.loc[7, "ActualNetSalesRM"]) < 0.01
    # Future rows beyond 2026-12-10 must have NaN y_obs
    fut = btg[btg["FullDate"] >= pd.Timestamp("2026-12-10")]
    assert fut["y_obs"].isna().all()


def test_rolling_cv_benchmarks_and_finite_metrics() -> None:
    """Ensure 4 models benchmark cleanly with finite WAPE/MAE/RMSE/Bias and reasonable accuracy."""
    cv_results, summary_df, winner, oof_df = run_rolling_origin_backtest()
    assert len(summary_df) == 4
    assert winner in summary_df["Model"].tolist()
    assert np.isfinite(summary_df[["WAPE_Pct", "MAE_RM", "RMSE_RM", "Bias_Pct"]].to_numpy()).all()
    assert float(summary_df.iloc[0]["WAPE_Pct"]) < 20.0


def test_forecast_table_populated_in_duckdb() -> None:
    """Confirm FactSalesForecast is updated with winning model and contains zero Inf/NaN."""
    df = query_df("SELECT * FROM vw_forecast_accuracy_fva WHERE FiscalYear = 'FY2027' AND FiscalPeriod = 'P10'")
    assert not df.empty
    assert not np.isinf(df["OriginalForecastRM"].to_numpy()).any()
    assert not df["OriginalForecastRM"].isna().any()

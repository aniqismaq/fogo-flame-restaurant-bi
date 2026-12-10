"""Leakage-free feature engineering for daily Casa sales forecasting."""
from __future__ import annotations

import numpy as np
import pandas as pd

from python.utils.db_connector import query_df


def build_daily_forecast_frame() -> pd.DataFrame:
    """Load daily Casa sales + full calendar attributes and build strictly past-only lag features."""
    sql = """
        WITH daily_actual AS (
            SELECT
                DateKey,
                CasaID,
                SUM(CASE WHEN IsValidOrder THEN NetSalesRM ELSE 0 END) AS ActualNetSalesRM
            FROM FactSales
            GROUP BY DateKey, CasaID
        ),
        daily_target AS (
            SELECT
                DateKey,
                CasaID,
                SUM(TargetSalesRM) AS TargetSalesRM
            FROM FactSalesTarget
            GROUP BY DateKey, CasaID
        )
        SELECT
            d.DateKey,
            d.FullDate,
            d.FiscalYear,
            d.FiscalPeriod,
            d.FiscalPeriodNum,
            d.FiscalWeekNum,
            d.WeekOfPeriod,
            d.DayOfWeekNum,
            d.IsWeekend,
            d.IsSchoolHoliday,
            d.IsPublicHoliday,
            d.IsStateHolidaySelangor,
            d.IsGovPayday,
            d.IsPromotionDay,
            d.IsSpecialDay,
            d.IsElapsedDate,
            ca.CasaID,
            ca.OutletTier,
            COALESCE(da.ActualNetSalesRM, 0.0) AS ActualNetSalesRM,
            COALESCE(dt.TargetSalesRM, 0.0) AS TargetSalesRM
        FROM DimDate d
        CROSS JOIN DimCasa ca
        LEFT JOIN daily_actual da ON d.DateKey = da.DateKey AND ca.CasaID = da.CasaID
        LEFT JOIN daily_target dt ON d.DateKey = dt.DateKey AND ca.CasaID = dt.CasaID
        ORDER BY ca.CasaID, d.FullDate
    """
    df = query_df(sql)
    df["FullDate"] = pd.to_datetime(df["FullDate"])
    # Exclude partial live day (2026-12-10) from full-day actuals training target
    df["IsFullElapsedDay"] = df["FullDate"] < pd.Timestamp("2026-12-10")

    # Sort strictly by CasaID, FullDate before computing causal lags
    df = df.sort_values(["CasaID", "FullDate"]).reset_index(drop=True)

    # Known exogenous calendar features (safe for any future horizon)
    day_of_yr = df["FullDate"].dt.dayofyear.astype(float)
    df["sin_yr_1"] = np.sin(2.0 * np.pi * day_of_yr / 365.25)
    df["cos_yr_1"] = np.cos(2.0 * np.pi * day_of_yr / 365.25)
    df["sin_wk_1"] = np.sin(2.0 * np.pi * df["DayOfWeekNum"] / 7.0)
    df["cos_wk_1"] = np.cos(2.0 * np.pi * df["DayOfWeekNum"] / 7.0)
    df["is_fy27"] = (df["FiscalYear"] == "FY2027").astype(float)

    # Strictly causal past-only lags (replace non-full-elapsed actuals with NaN prior to shifting!)
    df["y_obs"] = np.where(df["IsFullElapsedDay"], df["ActualNetSalesRM"], np.nan)
    grp = df.groupby("CasaID")["y_obs"]
    df["lag_7"] = grp.shift(7)
    df["lag_14"] = grp.shift(14)
    df["lag_21"] = grp.shift(21)
    df["lag_28"] = grp.shift(28)
    # Same-weekday 4-week causal moving average (uses t-7, t-14, t-21, t-28 only)
    df["ma4w_dow"] = df[["lag_7", "lag_14", "lag_21", "lag_28"]].mean(axis=1)
    # Shifted 7-day rolling mean ending at t-7 (safe for 7-day ahead operational forecasts)
    df["roll7_lag7"] = grp.shift(7).rolling(7, min_periods=1).mean().reset_index(level=0, drop=True)

    # One-hot CasaID
    for cid in sorted(df["CasaID"].unique()):
        df[f"casa_{cid}"] = (df["CasaID"] == cid).astype(float)

    return df


FEATURE_COLS = [
    "DayOfWeekNum", "WeekOfPeriod", "FiscalPeriodNum",
    "IsWeekend", "IsSchoolHoliday", "IsPublicHoliday",
    "IsStateHolidaySelangor", "IsGovPayday", "IsPromotionDay", "IsSpecialDay",
    "sin_yr_1", "cos_yr_1", "sin_wk_1", "cos_wk_1", "is_fy27",
    "lag_7", "lag_14", "lag_21", "lag_28", "ma4w_dow", "roll7_lag7",
    "casa_BTG", "casa_CIC", "casa_CLF", "casa_MVG", "casa_SBJ", "casa_SWP",
]

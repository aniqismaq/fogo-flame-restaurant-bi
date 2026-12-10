# Forecasting & FVA Methodology

## 1. Granularity & Disaggregation
- **Primary Forecast Grain**: Daily Net Sales (`RM`) per `CasaID`, rolled up to Weekly/Periodic horizons and disaggregated to 30-minute intraday slots via rolling historical intraday weights (`vw_sales_intraday_30min`) to drive `Production Planning` (`BirdsToCook` & station prep).

## 2. Leakage-Free Feature Engineering (`python/forecasting/feature_engineering.py`)
- **Strictly Causal Lags**: `lag_7`, `lag_14`, `lag_21`, `lag_28`, `ma4w_dow` (4-week same-weekday moving average), and `roll7_lag7` (7-day rolling mean ending at `t-7`). Incomplete intraday `2026-12-10` is masked to `NaN` prior to shifting.
- **Known Malaysian Exogenous Calendar**: `DayOfWeekNum`, `WeekOfPeriod`, `FiscalPeriodNum`, `IsWeekend`, `IsPublicHoliday`, `IsStateHolidaySelangor`, `IsSchoolHoliday`, `IsGovPayday`, `IsPromotionDay`, annual & weekly Fourier `sin`/`cos` terms, and `CasaID` indicators.

## 3. Model Benchmarking & Selection (`backtest_evaluator.py`)
Four models are benchmarked across **4 expanding-window rolling-origin folds** (`FY2027 P7`–`P10`, 28 days each):
1. **`SeasonalNaive4W`** (Baseline): 4-week causal same-weekday average.
2. **`HoltWintersETS`**: Per-Casa additive trend + multiplicative weekly seasonality (`seasonal_periods=7`).
3. **`RidgeCalendar`**: L2-regularized linear model with Malaysian calendar & causal lag features.
4. **`HistGradientBoosting`**: Non-linear tree ensemble on calendar & lag features.

Selection is governed strictly by out-of-sample **WAPE** (`SUM(|Actual - Forecast|) / SUM(Actual) × 100`).

## 4. Forecast Value Added (`FVA`)
`FVA = Original Model WAPE % - Manager Override WAPE %`. Positive FVA confirms Patrao overrides around Malaysian Special Days improved forecast accuracy.

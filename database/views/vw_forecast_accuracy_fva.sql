CREATE OR REPLACE VIEW vw_forecast_accuracy_fva AS
WITH daily_actuals AS (
    SELECT
        DateKey,
        CasaID,
        SUM(CASE WHEN IsValidOrder THEN NetSalesRM ELSE 0 END) AS ActualNetSalesRM
    FROM FactSales
    GROUP BY DateKey, CasaID
)
SELECT
    d.DateKey,
    d.FullDate,
    d.FiscalYear,
    d.FiscalPeriod,
    d.FiscalWeek,
    d.IsElapsedDate,
    d.IsSpecialDay,
    d.PublicHolidayName,
    ca.CasaID,
    ca.CasaName,
    ca.OutletTier,
    fc.ModelName,
    fc.OriginalForecastRM,
    fc.ManagerForecastRM,
    fc.FinalForecastRM,
    fc.TargetSalesRM,
    COALESCE(da.ActualNetSalesRM, 0) AS ActualNetSalesRM,
    fc.AdjReason,
    fc.Remarks,
    fc.SubmittedBy,
    fc.IsOnTimeTuesdaySubmission,
    ABS(COALESCE(da.ActualNetSalesRM, 0) - fc.OriginalForecastRM) AS OriginalAbsErrorRM,
    ABS(COALESCE(da.ActualNetSalesRM, 0) - fc.ManagerForecastRM) AS ManagerAbsErrorRM,
    100.0 * ABS(COALESCE(da.ActualNetSalesRM, 0) - fc.OriginalForecastRM) / NULLIF(da.ActualNetSalesRM, 0) AS OriginalAPE_Pct,
    100.0 * ABS(COALESCE(da.ActualNetSalesRM, 0) - fc.ManagerForecastRM) / NULLIF(da.ActualNetSalesRM, 0) AS ManagerAPE_Pct,
    (fc.ManagerForecastRM - fc.OriginalForecastRM) AS ManagerOverrideDeltaRM
FROM FactSalesForecast fc
JOIN DimDate d ON fc.DateKey = d.DateKey
JOIN DimCasa ca ON fc.CasaID = ca.CasaID
LEFT JOIN daily_actuals da ON fc.DateKey = da.DateKey AND fc.CasaID = da.CasaID;

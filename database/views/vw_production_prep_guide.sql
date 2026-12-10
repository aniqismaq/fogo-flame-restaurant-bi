CREATE OR REPLACE VIEW vw_production_prep_guide AS
SELECT
    d.DateKey,
    d.FullDate,
    d.FiscalYear,
    d.FiscalPeriod,
    d.FiscalWeek,
    d.DayName,
    ca.CasaID,
    ca.CasaName,
    ca.OutletTier,
    pi.PrepItemID,
    pi.PrepCode,
    pi.DisplayName,
    pi.PrepStation,
    pi.PrepUOM,
    pi.ShelfLifeLabel,
    pi.CanCarryOver,
    pi.MOQ,
    pi.PrepMultiplier,
    pi.PrepMultiplierRemarks,
    pr.Daypart,
    COALESCE(fc.FinalForecastRM, 0) AS DaySalesForecastRM,
    pr.PlannedQty,
    pr.ActualPreppedQty,
    pr.ConsumedQty,
    pr.CarryOverQty,
    pr.ProductionWasteQty,
    pr.ProductionVarianceQty,
    CASE
        WHEN pr.PlannedQty > 0 AND pr.PlannedQty < 0.5 AND pi.PrepUOM IN ('batch', 'tray') THEN 'Sml'
        ELSE CAST(ROUND(pr.PlannedQty, 2) AS VARCHAR)
    END AS DisplayPlannedQty
FROM FactProduction pr
JOIN DimDate d ON pr.DateKey = d.DateKey
JOIN DimCasa ca ON pr.CasaID = ca.CasaID
JOIN DimPrepItem pi ON pr.PrepItemID = pi.PrepItemID
LEFT JOIN FactSalesForecast fc ON pr.DateKey = fc.DateKey AND pr.CasaID = fc.CasaID;

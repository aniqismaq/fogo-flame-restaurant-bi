CREATE OR REPLACE VIEW vw_inventory_period_reconciliation AS
WITH snap_period AS (
    SELECT
        d.FiscalYear,
        d.FiscalPeriod,
        d.FiscalPeriodNum,
        s.CasaID,
        s.SKU_ID,
        MIN(s.DateKey) AS MinDateKey,
        MAX(s.DateKey) AS MaxDateKey,
        SUM(s.ReceiveQty) AS ReceiveQty,
        SUM(s.ReturnQty) AS ReturnQty,
        SUM(s.NetTransferQty) AS NetTransferQty,
        SUM(s.TheoreticalUsageQty) AS TheoreticalUsageQty,
        SUM(s.WasteQty) AS WasteQty,
        SUM(s.ReceiveQty * s.UnitCostRM) AS ReceiveCostRM,
        SUM(s.ReturnQty * s.UnitCostRM) AS ReturnCostRM,
        SUM(s.NetTransferQty * s.UnitCostRM) AS NetTransferCostRM,
        SUM(s.TheoreticalUsageQty * s.UnitCostRM) AS TheoreticalUsageCostRM,
        SUM(s.WasteQty * s.UnitCostRM) AS WasteCostRM,
        AVG(s.UnitCostRM) AS AvgUnitCostRM
    FROM FactInventoryDailySnapshot s
    JOIN DimDate d ON s.DateKey = d.DateKey
    GROUP BY d.FiscalYear, d.FiscalPeriod, d.FiscalPeriodNum, s.CasaID, s.SKU_ID
),
open_snap AS (
    SELECT DateKey, CasaID, SKU_ID, OpeningQty, OpeningCostRM
    FROM FactInventoryDailySnapshot
),
close_snap AS (
    SELECT DateKey, CasaID, SKU_ID, SysClosingQty, SysClosingCostRM, ActualClosingQty, ActualClosingCostRM, DaysUntilExpiry
    FROM FactInventoryDailySnapshot
),
sales_period AS (
    SELECT
        d.FiscalYear,
        d.FiscalPeriod,
        fs.CasaID,
        SUM(CASE WHEN fs.IsValidOrder THEN fs.NetSalesRM ELSE 0 END) AS PeriodNetSalesRM
    FROM FactSales fs
    JOIN DimDate d ON fs.DateKey = d.DateKey
    GROUP BY d.FiscalYear, d.FiscalPeriod, fs.CasaID
)
SELECT
    sp.FiscalYear,
    sp.FiscalPeriod,
    sp.FiscalPeriodNum,
    ca.CasaID,
    ca.CasaName,
    ca.OutletTier,
    i.SKU_ID,
    i.SKU_Name,
    i.H1_Category,
    i.H2_GroupName,
    i.H3_ConsolidatedName,
    i.RecipeUOM,
    i.CountType,
    i.ShelfLifeDays,
    os.OpeningQty,
    os.OpeningCostRM,
    sp.ReceiveQty,
    sp.ReceiveCostRM,
    sp.ReturnQty,
    sp.ReturnCostRM,
    sp.NetTransferQty,
    sp.NetTransferCostRM,
    sp.TheoreticalUsageQty,
    sp.TheoreticalUsageCostRM,
    sp.WasteQty,
    sp.WasteCostRM,
    cs.SysClosingQty,
    cs.SysClosingCostRM,
    cs.ActualClosingQty,
    cs.ActualClosingCostRM,
    sp.AvgUnitCostRM,
    cs.DaysUntilExpiry,
    (cs.ActualClosingQty - cs.SysClosingQty) AS ClosingVarianceQty,
    (cs.ActualClosingCostRM - cs.SysClosingCostRM) AS ClosingVarianceCostRM,
    ((cs.ActualClosingQty - cs.SysClosingQty) - sp.WasteQty) AS TotalVarianceQty,
    ((cs.ActualClosingCostRM - cs.SysClosingCostRM) - sp.WasteCostRM) AS TotalVarianceCostRM,
    COALESCE(sl.PeriodNetSalesRM, 0) AS PeriodNetSalesRM,
    100.0 * ((cs.ActualClosingCostRM - cs.SysClosingCostRM) - sp.WasteCostRM) / NULLIF(sl.PeriodNetSalesRM, 0) AS ShrinkagePctOfNetSales,
    1000.0 * sp.TheoreticalUsageQty / NULLIF(sl.PeriodNetSalesRM, 0) AS UsageUPT,
    cs.ActualClosingCostRM / NULLIF(sp.TheoreticalUsageCostRM / 28.0, 0) AS DOH_Days,
    (sp.TheoreticalUsageCostRM / NULLIF((os.OpeningCostRM + cs.ActualClosingCostRM) / 2.0, 0)) AS InventoryTurnover
FROM snap_period sp
JOIN open_snap os ON sp.MinDateKey = os.DateKey AND sp.CasaID = os.CasaID AND sp.SKU_ID = os.SKU_ID
JOIN close_snap cs ON sp.MaxDateKey = cs.DateKey AND sp.CasaID = cs.CasaID AND sp.SKU_ID = cs.SKU_ID
JOIN DimCasa ca ON sp.CasaID = ca.CasaID
JOIN DimInventoryItem i ON sp.SKU_ID = i.SKU_ID
LEFT JOIN sales_period sl ON sp.FiscalYear = sl.FiscalYear AND sp.FiscalPeriod = sl.FiscalPeriod AND sp.CasaID = sl.CasaID;

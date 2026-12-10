CREATE OR REPLACE VIEW vw_recipe_food_cost_variance AS
WITH theo_sales AS (
    SELECT
        d.FiscalYear,
        d.FiscalPeriod,
        li.CasaID,
        SUM(li.LineNetSalesRM) AS LineNetSalesRM,
        SUM(li.TheoreticalFoodCostRM) AS TheoreticalFoodCostRM
    FROM FactSalesLineItems li
    JOIN DimDate d ON li.DateKey = d.DateKey
    GROUP BY d.FiscalYear, d.FiscalPeriod, li.CasaID
),
actual_food_inv AS (
    SELECT
        FiscalYear,
        FiscalPeriod,
        CasaID,
        SUM(OpeningCostRM + ReceiveCostRM - ReturnCostRM + NetTransferCostRM - ActualClosingCostRM) AS ActualFoodUsageCostRM,
        SUM(WasteCostRM) AS RecordedFoodWasteCostRM,
        SUM(ClosingVarianceCostRM) AS FoodClosingVarianceCostRM
    FROM vw_inventory_period_reconciliation
    WHERE H1_Category = 'Food'
    GROUP BY FiscalYear, FiscalPeriod, CasaID
)
SELECT
    t.FiscalYear,
    t.FiscalPeriod,
    t.CasaID,
    c.CasaName,
    c.OutletTier,
    t.LineNetSalesRM AS NetSalesRM,
    t.TheoreticalFoodCostRM,
    a.ActualFoodUsageCostRM,
    a.RecordedFoodWasteCostRM,
    a.FoodClosingVarianceCostRM,
    100.0 * t.TheoreticalFoodCostRM / NULLIF(t.LineNetSalesRM, 0) AS TheoreticalFoodCostPct,
    100.0 * a.ActualFoodUsageCostRM / NULLIF(t.LineNetSalesRM, 0) AS ActualFoodCostPct,
    100.0 * (a.ActualFoodUsageCostRM - t.TheoreticalFoodCostRM) / NULLIF(t.LineNetSalesRM, 0) AS FoodCostVariancePct,
    (a.ActualFoodUsageCostRM - t.TheoreticalFoodCostRM) AS FoodCostVarianceRM
FROM theo_sales t
JOIN DimCasa c ON t.CasaID = c.CasaID
LEFT JOIN actual_food_inv a
  ON t.FiscalYear = a.FiscalYear
 AND t.FiscalPeriod = a.FiscalPeriod
 AND t.CasaID = a.CasaID;

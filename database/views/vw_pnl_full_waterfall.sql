CREATE OR REPLACE VIEW vw_pnl_full_waterfall AS
WITH base_pnl AS (
    SELECT
        p.FiscalYear,
        p.FiscalPeriod,
        CAST(REPLACE(p.FiscalPeriod, 'P', '') AS INTEGER) AS FiscalPeriodNum,
        p.CasaID,
        c.CasaName,
        c.Region,
        c.OutletTier,
        g.GLAccountID,
        g.GLAccountCode,
        g.Level1Section,
        g.Level2Group,
        g.Level3LineItem,
        g.NormalSign,
        g.VarianceFavorableDirection,
        g.DisplayOrder,
        p.ActualRM,
        p.BudgetRM,
        p.PriorYearRM,
        p.FullYearBudgetRM
    FROM FactPNL p
    JOIN DimCasa c ON p.CasaID = c.CasaID
    JOIN DimGLAccount g ON p.GLAccountID = g.GLAccountID
),
net_sales_period AS (
    SELECT
        FiscalYear,
        FiscalPeriod,
        CasaID,
        SUM(CASE WHEN Level1Section = 'Net Sales' THEN ActualRM ELSE 0 END) AS PeriodNetSalesActualRM,
        SUM(CASE WHEN Level1Section = 'Net Sales' THEN BudgetRM ELSE 0 END) AS PeriodNetSalesBudgetRM,
        SUM(CASE WHEN Level1Section = 'Net Sales' THEN PriorYearRM ELSE 0 END) AS PeriodNetSalesPriorYearRM
    FROM base_pnl
    GROUP BY FiscalYear, FiscalPeriod, CasaID
)
SELECT
    b.*,
    ns.PeriodNetSalesActualRM,
    100.0 * b.ActualRM / NULLIF(ns.PeriodNetSalesActualRM, 0) AS PctOfNetSales,
    CASE
        WHEN b.VarianceFavorableDirection = 'HIGHER_IS_BETTER' THEN b.ActualRM - b.BudgetRM
        ELSE b.BudgetRM - b.ActualRM
    END AS VarianceVsBudgetFavorableRM,
    CASE
        WHEN b.VarianceFavorableDirection = 'HIGHER_IS_BETTER' THEN (b.ActualRM - b.BudgetRM) / NULLIF(ABS(b.BudgetRM), 0)
        ELSE (b.BudgetRM - b.ActualRM) / NULLIF(ABS(b.BudgetRM), 0)
    END AS VarianceVsBudgetPct,
    CASE
        WHEN b.VarianceFavorableDirection = 'HIGHER_IS_BETTER' THEN b.ActualRM - b.PriorYearRM
        ELSE b.PriorYearRM - b.ActualRM
    END AS VarianceVsLYFavorableRM,
    b.ActualRM - b.BudgetRM AS RawDiffVsBudgetRM
FROM base_pnl b
JOIN net_sales_period ns
  ON b.FiscalYear = ns.FiscalYear
 AND b.FiscalPeriod = ns.FiscalPeriod
 AND b.CasaID = ns.CasaID;

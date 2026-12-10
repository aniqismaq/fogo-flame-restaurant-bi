CREATE OR REPLACE VIEW vw_pnl_variance_drivers AS
SELECT
    FiscalYear,
    FiscalPeriod,
    CasaID,
    CasaName,
    Level1Section,
    Level2Group,
    Level3LineItem,
    ActualRM,
    BudgetRM,
    VarianceVsBudgetFavorableRM,
    VarianceVsBudgetPct,
    RANK() OVER (
        PARTITION BY FiscalYear, FiscalPeriod, CasaID, Level1Section
        ORDER BY VarianceVsBudgetFavorableRM DESC
    ) AS TopFavorableRank,
    RANK() OVER (
        PARTITION BY FiscalYear, FiscalPeriod, CasaID, Level1Section
        ORDER BY VarianceVsBudgetFavorableRM ASC
    ) AS TopUnfavorableRank
FROM vw_pnl_full_waterfall;

"""Recipe costing, Menu Engineering Matrix, and Theoretical vs. Actual Food Cost variance."""
from __future__ import annotations

import pandas as pd
from python.utils.db_connector import query_df


def compute_menu_engineering(fiscal_year: str = "FY2027") -> pd.DataFrame:
    """Classify menu items into Star / Plowhorse / Puzzle / Dog using margin x popularity."""
    sql = """
        SELECT
            m.MenuItemID,
            m.MenuItemName,
            m.MenuCategory,
            m.SellingPriceRM,
            m.StandardFoodCostRM,
            m.StandardMarginRM,
            SUM(li.Quantity) AS UnitsSold,
            SUM(li.LineNetSalesRM) AS TotalNetSalesRM,
            SUM(li.TheoreticalFoodCostRM) AS TotalTheoCostRM,
            SUM(li.LineNetSalesRM) - SUM(li.TheoreticalFoodCostRM) AS TotalContributionMarginRM
        FROM FactSalesLineItems li
        JOIN DimMenuItem m ON li.MenuItemID = m.MenuItemID
        JOIN DimDate d ON li.DateKey = d.DateKey
        WHERE d.FiscalYear = ?
        GROUP BY 1, 2, 3, 4, 5, 6
    """
    df = query_df(sql, [fiscal_year])
    if df.empty:
        return df

    avg_units = df["UnitsSold"].mean() * 0.70  # standard Kasavana & Smith 70% popularity benchmark
    avg_margin = df["StandardMarginRM"].mean()

    def _classify(r: pd.Series) -> str:
        hi_pop = r["UnitsSold"] >= avg_units
        hi_mgn = r["StandardMarginRM"] >= avg_margin
        if hi_pop and hi_mgn:
            return "Top Performer (High Sales & High Profit)"
        if hi_pop and not hi_mgn:
            return "Crowd Favorite (High Sales, Lower Profit)"
        if not hi_pop and hi_mgn:
            return "Hidden Gem (Lower Sales, High Profit)"
        return "Needs Review (Low Sales & Low Profit)"

    df["MenuQuadrant"] = df.apply(_classify, axis=1)
    return df.sort_values("TotalContributionMarginRM", ascending=False).reset_index(drop=True)


def get_food_cost_variance(fiscal_year: str = "FY2027") -> pd.DataFrame:
    """Return Theoretical vs Actual Food Cost % by Casa and Period."""
    return query_df(
        "SELECT * FROM vw_recipe_food_cost_variance WHERE FiscalYear = ? ORDER BY FiscalPeriod, CasaID",
        [fiscal_year],
    )

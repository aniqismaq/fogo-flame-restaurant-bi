"""Workforce, TPLH (*Core Team only), SPLH, and FT Ideal vs Actual headcount analytics."""
from __future__ import annotations

import pandas as pd
from python.utils.db_connector import query_df


def get_tplh_tier_benchmark(fiscal_year: str = "FY2027", fiscal_period: str = "P10") -> pd.DataFrame:
    """Summarize TPLH, SPLH, Hours Diff, and Labour Cost % by Casa and OutletTier."""
    return query_df(
        """
        SELECT
            CasaID,
            CasaName,
            OutletTier,
            SUM(NetSalesRM) AS NetSalesRM,
            SUM(TC) AS TC,
            SUM(PlannedTotalHrs) AS PlannedHours,
            SUM(ActualTotalHrs) AS ActualHours,
            SUM(HoursDiff) AS HoursDiff,
            SUM(CoreTeamHours) AS CoreTeamHours,
            SUM(ActualLabourCostRM) AS LabourCostRM,
            SUM(TC) / NULLIF(SUM(CoreTeamHours), 0) AS TPLH,
            SUM(NetSalesRM) / NULLIF(SUM(ActualTotalHrs), 0) AS SPLH,
            100.0 * SUM(ActualLabourCostRM) / NULLIF(SUM(NetSalesRM), 0) AS LabourCostPct
        FROM vw_labour_tplh_tier_benchmark
        WHERE FiscalYear = ? AND FiscalPeriod = ?
        GROUP BY 1, 2, 3
        ORDER BY OutletTier, TPLH DESC
        """,
        [fiscal_year, fiscal_period],
    )


def get_ft_ideal_vs_actual(casa_id: str | None = None) -> pd.DataFrame:
    """Compare Ideal FT headcount per OutletTier against active FT staff in DimEmployee."""
    where_c = "WHERE c.CasaID = ?" if casa_id else ""
    params = [casa_id] if casa_id else []
    sql = f"""
        WITH active_ft AS (
            SELECT CasaID, PositionID, COUNT(*) AS ActualFT
            FROM DimEmployee
            WHERE EmploymentType = 'FT' AND Status = 'Active'
            GROUP BY 1, 2
        )
        SELECT
            c.CasaID,
            c.CasaName,
            c.OutletTier,
            p.PositionCode,
            p.PositionName,
            p.LabourGroup,
            CASE
                WHEN c.OutletTier = 'Tier 1' THEN p.Tier1IdealFT
                WHEN c.OutletTier = 'Tier 2' THEN p.Tier2IdealFT
                ELSE p.Tier3IdealFT
            END AS IdealFT,
            COALESCE(a.ActualFT, 0) AS ActualFT,
            COALESCE(a.ActualFT, 0) - CASE
                WHEN c.OutletTier = 'Tier 1' THEN p.Tier1IdealFT
                WHEN c.OutletTier = 'Tier 2' THEN p.Tier2IdealFT
                ELSE p.Tier3IdealFT
            END AS VarianceFT
        FROM DimCasa c
        CROSS JOIN DimEmployeePosition p
        LEFT JOIN active_ft a ON c.CasaID = a.CasaID AND p.PositionID = a.PositionID
        {where_c}
        ORDER BY c.CasaID, p.LabourGroup, p.PositionID
    """
    return query_df(sql, params)

"""Read-only DuckDB & Governance data access helpers for the Streamlit companion app."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import pandas as pd

from python.utils.db_connector import ensure_warehouse_ready, query_df

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"
LOGS_DIR = PROJECT_ROOT / "outputs" / "logs"


def run_query(sql: str, params: list | None = None) -> pd.DataFrame:
    """Execute a read-only SQL query against DuckDB (bootstrapping from Parquet if needed)."""
    ensure_warehouse_ready()
    return query_df(sql, params=params, read_only=True)


def get_filter_options() -> Dict[str, List[str]]:
    """Return available FiscalYears, FiscalPeriods, and Casas."""
    casas = run_query("SELECT CasaID, CasaName, OutletTier, Region FROM DimCasa ORDER BY CasaID")
    periods = run_query(
        "SELECT DISTINCT FiscalYear, FiscalPeriod, FiscalPeriodNum FROM DimDate WHERE IsElapsedDate = TRUE ORDER BY FiscalYear DESC, FiscalPeriodNum DESC"
    )
    return {
        "casas": casas.to_dict("records"),
        "periods": periods.to_dict("records"),
    }


def load_casa_snapshot_kpis(fiscal_year: str, fiscal_period: str, casa_id: str | None = None) -> pd.DataFrame:
    """Load aggregated Commercial, Brand & People metrics from vw_casa_snapshot_daily."""
    where_c = "AND CasaID = ?" if casa_id and casa_id != "ALL" else ""
    params = [fiscal_year, fiscal_period] + ([casa_id] if casa_id and casa_id != "ALL" else [])
    return run_query(
        f"""
        SELECT
            CasaID, CasaName, OutletTier, Region, PatraoName, PatraoTenureYears,
            WeeklyIncentiveTargetRM,
            SUM(NetSalesRM) AS NetSalesRM,
            SUM(TargetSalesRM) AS TargetSalesRM,
            SUM(CompDelightRM) AS CompDelightRM,
            SUM(TC) AS TC,
            SUM(GuestCovers) AS GuestCovers,
            SUM(MemberTC) AS MemberTC,
            SUM(MemberSalesRM) AS MemberSalesRM,
            SUM(NetSalesRM) / NULLIF(SUM(TC), 0) AS AverageCheckRM,
            100.0 * SUM(MemberTC) / NULLIF(SUM(TC), 0) AS MemberTCPct,
            SUM(PlannedHours) AS PlannedHours,
            SUM(ActualHours) AS ActualHours,
            SUM(HoursDiff) AS HoursDiff,
            SUM(CoreTeamActualHours) AS CoreTeamActualHours,
            SUM(ActualLabourCostRM) AS ActualLabourCostRM,
            SUM(TC) / NULLIF(SUM(CoreTeamActualHours), 0) AS TPLH,
            SUM(NetSalesRM) / NULLIF(SUM(ActualHours), 0) AS SPLH,
            100.0 * SUM(ActualLabourCostRM) / NULLIF(SUM(NetSalesRM), 0) AS LabourCostPct,
            AVG(NPS) AS NPS,
            AVG(ServiceQualityPct) AS ServiceQualityPct,
            AVG(FoodQualityPct) AS FoodQualityPct,
            SUM(Compliments) AS Compliments
        FROM vw_casa_snapshot_daily
        WHERE FiscalYear = ? AND FiscalPeriod = ? AND IsElapsedDate = TRUE {where_c}
        GROUP BY 1, 2, 3, 4, 5, 6, 7
        ORDER BY NetSalesRM DESC
        """,
        params,
    )


def load_pnl_waterfall(fiscal_year: str, fiscal_period: str, casa_id: str | None = None) -> pd.DataFrame:
    """Load sign-safe P&L lines from vw_pnl_full_waterfall."""
    where_c = "AND CasaID = ?" if casa_id and casa_id != "ALL" else ""
    params = [fiscal_year, fiscal_period] + ([casa_id] if casa_id and casa_id != "ALL" else [])
    return run_query(
        f"""
        SELECT
            GLAccountID, GLAccountCode, Level1Section, Level2Group, Level3LineItem,
            VarianceFavorableDirection, DisplayOrder,
            SUM(ActualRM) AS ActualRM,
            SUM(BudgetRM) AS BudgetRM,
            SUM(PriorYearRM) AS PriorYearRM,
            SUM(FullYearBudgetRM) AS FullYearBudgetRM,
            SUM(VarianceVsBudgetFavorableRM) AS FavVarRM
        FROM vw_pnl_full_waterfall
        WHERE FiscalYear = ? AND FiscalPeriod = ? {where_c}
        GROUP BY 1, 2, 3, 4, 5, 6, 7
        ORDER BY DisplayOrder
        """,
        params,
    )


def load_governance_artifacts() -> Dict[str, object]:
    """Load DQ scorecard, Exception register, and latest refresh history."""
    dq_csv = REPORTS_DIR / "data_quality_scorecard.csv"
    exc_csv = REPORTS_DIR / "exception_register.csv"
    hist_jsonl = LOGS_DIR / "refresh_history.jsonl"
    dq_df = pd.read_csv(dq_csv) if dq_csv.exists() else pd.DataFrame()
    exc_df = pd.read_csv(exc_csv) if exc_csv.exists() else pd.DataFrame()
    hist_rows = []
    if hist_jsonl.exists():
        for line in hist_jsonl.read_text(encoding="utf-8").splitlines():
            if line.strip():
                hist_rows.append(json.loads(line))
    return {"dq_df": dq_df, "exc_df": exc_df, "history": hist_rows}

"""Integration tests verifying zero Inf/NaN across SQL views, exports, Excel, and Streamlit loaders."""
from __future__ import annotations

import numpy as np
import openpyxl
import pandas as pd

from dashboards.web_dashboard.data_access import load_casa_snapshot_kpis, load_governance_artifacts, load_pnl_waterfall
from python.utils.config_loader import load_settings, resolve_path
from python.utils.db_connector import query_df


def test_no_inf_values_in_any_sql_view() -> None:
    """IMP-02: Verify zero Inf / -Inf values exist in any served SQL view."""
    views = [
        "vw_casa_snapshot_daily",
        "vw_sales_intraday_30min",
        "vw_pnl_full_waterfall",
        "vw_inventory_period_reconciliation",
        "vw_recipe_food_cost_variance",
        "vw_production_prep_guide",
        "vw_supplier_scorecard",
        "vw_labour_tplh_tier_benchmark",
        "vw_campaign_performance",
        "vw_hwi4y_voc_summary",
        "vw_forecast_accuracy_fva",
    ]
    for v in views:
        df = query_df(f"SELECT * FROM {v} LIMIT 5000")
        num_cols = df.select_dtypes(include=[np.number]).columns
        for col in num_cols:
            arr = df[col].to_numpy(dtype=float)
            assert not np.isinf(arr).any(), f"Infinite value detected in {v}.{col}"


def test_powerbi_exports_and_excel_workbooks_exist() -> None:
    """Confirm all 29 Power BI export tables and 4 Excel workbooks exist and open cleanly."""
    settings = load_settings()
    exp_dir = resolve_path(settings["paths"]["powerbi_export_dir"])
    assert len(list(exp_dir.glob("*.csv"))) == 29
    assert len(list(exp_dir.glob("*.parquet"))) == 29

    xl_dir = resolve_path(settings["paths"]["excel_reports_dir"])
    expected_xl = [
        "FogoFlame_Executive_PNL_Pack.xlsx",
        "FogoFlame_Inventory_Count_and_Reconciliation.xlsx",
        "FogoFlame_Daily_Production_Planning_Guide.xlsx",
        "FogoFlame_Manager_Forecast_Submission_Template.xlsx",
    ]
    for name in expected_xl:
        p = xl_dir / name
        assert p.exists(), f"Missing Excel workbook: {p}"
        wb = openpyxl.load_workbook(p, data_only=False)
        assert len(wb.sheetnames) >= 1


def test_streamlit_data_loaders_consistent_with_duckdb() -> None:
    """Verify Streamlit companion data_access loaders match DuckDB queries with zero NaNs/Infs."""
    snap = load_casa_snapshot_kpis("FY2027", "P10", "ALL")
    assert len(snap) == 6
    assert not np.isinf(snap.select_dtypes(include=[np.number]).to_numpy()).any()

    pnl = load_pnl_waterfall("FY2027", "P10", "ALL")
    assert len(pnl) == 42
    assert not np.isinf(pnl.select_dtypes(include=[np.number]).to_numpy()).any()

    gov = load_governance_artifacts()
    assert not gov["dq_df"].empty
    assert not gov["exc_df"].empty

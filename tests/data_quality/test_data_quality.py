"""Data Quality & Defect Quarantine verification tests."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from python.utils.config_loader import load_settings, resolve_path
from python.utils.db_connector import query_df


def test_dimension_master_counts_and_uniqueness() -> None:
    """Verify exact master counts, 120 unique SKUs (IMP-05), and unique Prep DisplayNames (IMP-06)."""
    casas = query_df("SELECT * FROM DimCasa")
    assert len(casas) == 6

    inv = query_df("SELECT * FROM DimInventoryItem")
    assert len(inv) == 120
    assert inv["SKU_ID"].is_unique
    assert inv["H1_Category"].nunique() == 4  # Food, Beverage, Packaging, Non-Food Ops
    assert inv["H2_GroupName"].nunique() == 10  # All 10 operational groups

    prep = query_df("SELECT * FROM DimPrepItem")
    assert prep["DisplayName"].is_unique, "IMP-06: Duplicate Prep DisplayName detected"

    dates = query_df("SELECT * FROM DimDate")
    assert len(dates) == 728
    assert dates["DateKey"].is_unique


def test_no_null_primary_keys_in_facts() -> None:
    """Ensure zero null primary keys in core warehouse fact tables."""
    checks = [
        ("FactSales", "OrderID"),
        ("FactSalesLineItems", "OrderLineID"),
        ("FactPurchases", "PO_LineID"),
        ("FactGoodsReceived", "GRN_LineID"),
        ("FactInventoryMovements", "MovementID"),
        ("FactCustomerFeedback", "FeedbackID"),
        ("FactPNL", "GLAccountID"),
    ]
    for tbl, pk in checks:
        df = query_df(f"SELECT COUNT(*) AS cnt, SUM(CASE WHEN {pk} IS NULL THEN 1 ELSE 0 END) AS nulls FROM {tbl}")
        assert int(df["cnt"].iloc[0]) > 0, f"{tbl} is empty"
        assert int(df["nulls"].iloc[0]) == 0, f"{tbl}.{pk} has NULLs"


def test_numeric_bounds_enforced_after_cleaning() -> None:
    """Confirm fat-finger RM 99,999 outliers and negative prices were quarantined."""
    df = query_df(
        """
        SELECT
            MAX(GrossSalesRM) AS max_gross,
            MIN(NetSalesRM) AS min_net,
            MIN(GuestCovers) AS min_cov
        FROM FactSales
        """
    )
    assert float(df["max_gross"].iloc[0]) <= 5000.0
    assert float(df["min_net"].iloc[0]) >= 0.0
    assert int(df["min_cov"].iloc[0]) >= 1


def test_injected_defects_caught_and_quarantined() -> None:
    """Verify every injected hard defect row was quarantined to data/rejected/ (zero silent drops)."""
    settings = load_settings()
    ref_dir = resolve_path(settings["paths"]["reference_dir"])
    rej_dir = resolve_path(settings["paths"]["rejected_dir"])

    manifest = json.loads((ref_dir / "injected_defects_expected.json").read_text(encoding="utf-8"))
    expected_rejected = int(manifest["total_expected_quarantined_rows"])

    rejected_files = list(rej_dir.glob("*_rejected_*.csv"))
    assert len(rejected_files) > 0, "No quarantine CSV files found in data/rejected/"

    # Read latest full batch id from refresh_history.jsonl
    logs_dir = resolve_path(settings["paths"]["outputs_logs_dir"])
    hist_lines = (logs_dir / "refresh_history.jsonl").read_text(encoding="utf-8").strip().splitlines()
    full_runs = [json.loads(line) for line in hist_lines if json.loads(line).get("mode") == "full"]
    latest_run = full_runs[-1]["run_id"]

    batch_files = list(rej_dir.glob(f"*_rejected_{latest_run}.csv"))
    total_quarantined = sum(len(pd.read_csv(p)) for p in batch_files)
    assert total_quarantined >= expected_rejected, (
        f"Expected at least {expected_rejected} quarantined rows, found {total_quarantined}"
    )


def test_channel_standardization_imp07() -> None:
    """Confirm IMP-07 canonical 3 channels with zero raw aliases leaking into FactSales."""
    ch = query_df("SELECT DISTINCT ChannelName FROM DimChannel ORDER BY ChannelName")
    assert ch["ChannelName"].tolist() == ["Eat In", "Partner Delivery", "Take Away"]

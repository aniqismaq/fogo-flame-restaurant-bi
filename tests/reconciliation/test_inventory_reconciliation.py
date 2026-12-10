"""Inventory Continuity, GRN Tie-Out, Recipe BOM, and Negative Stock Exception Tests."""
from __future__ import annotations

import pandas as pd
from python.analytics.inventory_reconciliation import detect_inventory_exceptions
from python.utils.db_connector import query_df


def test_inventory_continuity_equation_all_rows() -> None:
    """Opening + Receive - Return + NetTransfer - Usage - Waste == SysClosing for every row."""
    df = query_df(
        """
        SELECT MAX(ABS((OpeningQty + ReceiveQty - ReturnQty + NetTransferQty - TheoreticalUsageQty - WasteQty) - SysClosingQty)) AS max_diff
        FROM FactInventoryDailySnapshot
        """
    )
    assert float(df["max_diff"].iloc[0]) < 0.01


def test_grn_ties_to_inventory_receive_movements() -> None:
    """Total GRN ReceivedQty must match FactInventoryMovements RECEIVE qty."""
    df = query_df(
        """
        WITH g AS (SELECT SUM(ReceivedQty) AS g_qty FROM FactGoodsReceived),
             m AS (SELECT SUM(QuantityRecipeUOM) AS m_qty FROM FactInventoryMovements WHERE MovementType = 'RECEIVE')
        SELECT ABS(g.g_qty - m.m_qty) AS diff FROM g, m
        """
    )
    assert float(df["diff"].iloc[0]) < 0.10


def test_bom_explosion_matches_theoretical_usage_food_bev() -> None:
    """Sales line items exploded through DimRecipeBOM must match snapshot TheoreticalUsageQty for BOM SKUs."""
    df = query_df(
        """
        WITH bom_calc AS (
            SELECT li.DateKey, li.CasaID, b.SKU_ID, SUM(li.Quantity * b.EffectiveQtyPerServing) AS exp_qty
            FROM FactSalesLineItems li
            JOIN DimRecipeBOM b ON li.MenuItemID = b.MenuItemID
            GROUP BY 1, 2, 3
        ),
        snap AS (
            SELECT DateKey, CasaID, SKU_ID, TheoreticalUsageQty
            FROM FactInventoryDailySnapshot
        )
        SELECT MAX(ABS(b.exp_qty - s.TheoreticalUsageQty)) AS max_diff
        FROM bom_calc b
        JOIN snap s ON b.DateKey = s.DateKey AND b.CasaID = s.CasaID AND b.SKU_ID = s.SKU_ID
        """
    )
    assert float(df["max_diff"].iloc[0]) < 0.05


def test_negative_stock_exception_is_flagged() -> None:
    """Intentional BTG SKU-004 negative stock event must be surfaced by detect_inventory_exceptions()."""
    exc = detect_inventory_exceptions()
    neg = exc[exc["ExceptionType"] == "NEGATIVE_SYSTEM_STOCK"]
    assert not neg.empty
    assert "BTG" in neg["CasaID"].tolist()
    assert "SKU-004" in neg["SKU_ID"].tolist()

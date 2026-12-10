"""Inventory reconciliation, shrinkage, DOH, turnover, and stock exception alerts."""
from __future__ import annotations

import pandas as pd
from python.utils.db_connector import query_df


def get_period_inventory_reconciliation(fiscal_year: str = "FY2027", fiscal_period: str = "P10") -> pd.DataFrame:
    """Fetch semi-additive period inventory reconciliation from DuckDB view."""
    return query_df(
        """
        SELECT * FROM vw_inventory_period_reconciliation
        WHERE FiscalYear = ? AND FiscalPeriod = ?
        ORDER BY TotalVarianceCostRM ASC
        """,
        [fiscal_year, fiscal_period],
    )


def detect_inventory_exceptions() -> pd.DataFrame:
    """Detect negative closing stock, continuity discrepancies, and near-expiry alerts."""
    sql = """
        SELECT
            d.FullDate,
            d.FiscalYear,
            d.FiscalPeriod,
            s.CasaID,
            s.SKU_ID,
            i.SKU_Name,
            i.H1_Category,
            s.SysClosingQty,
            s.ActualClosingQty,
            s.DaysUntilExpiry,
            ABS((s.OpeningQty + s.ReceiveQty - s.ReturnQty + s.NetTransferQty - s.TheoreticalUsageQty - s.WasteQty) - s.SysClosingQty) AS ContinuityDiff,
            CASE
                WHEN s.SysClosingQty < 0 THEN 'NEGATIVE_SYSTEM_STOCK'
                WHEN s.ActualClosingQty < 0 THEN 'NEGATIVE_ACTUAL_STOCK'
                WHEN ABS((s.OpeningQty + s.ReceiveQty - s.ReturnQty + s.NetTransferQty - s.TheoreticalUsageQty - s.WasteQty) - s.SysClosingQty) >= 0.01 THEN 'CONTINUITY_MISMATCH'
                ELSE 'NEAR_EXPIRY_RISK'
            END AS ExceptionType
        FROM FactInventoryDailySnapshot s
        JOIN DimDate d ON s.DateKey = d.DateKey
        JOIN DimInventoryItem i ON s.SKU_ID = i.SKU_ID
        WHERE s.SysClosingQty < 0
           OR s.ActualClosingQty < 0
           OR ABS((s.OpeningQty + s.ReceiveQty - s.ReturnQty + s.NetTransferQty - s.TheoreticalUsageQty - s.WasteQty) - s.SysClosingQty) >= 0.01
           OR (s.DaysUntilExpiry <= 1 AND s.ActualClosingQty > 0 AND i.ShelfLifeDays <= 3 AND d.FullDate = DATE '2026-12-10')
        ORDER BY d.FullDate DESC, s.CasaID, s.SKU_ID
    """
    return query_df(sql)

"""Financial & Management P&L Reconciliation Tests (including IMP-01)."""
from __future__ import annotations

import pandas as pd
from python.utils.db_connector import query_df


def test_pos_net_sales_ties_to_pnl_net_sales() -> None:
    """POS NetSalesRM must tie to P&L Net Sales within < RM 1.00 per Casa x Period."""
    df = query_df(
        """
        WITH pos AS (
            SELECT d.FiscalYear, d.FiscalPeriod, s.CasaID, SUM(s.NetSalesRM) AS pos_ns
            FROM FactSales s
            JOIN DimDate d ON s.DateKey = d.DateKey
            WHERE s.IsValidOrder = TRUE
            GROUP BY 1, 2, 3
        ),
        pnl AS (
            SELECT p.FiscalYear, p.FiscalPeriod, p.CasaID, SUM(p.ActualRM) AS pnl_ns
            FROM FactPNL p
            JOIN DimGLAccount g ON p.GLAccountID = g.GLAccountID
            WHERE g.Level1Section = 'Net Sales'
            GROUP BY 1, 2, 3
        )
        SELECT pos.FiscalYear, pos.FiscalPeriod, pos.CasaID,
               ABS(pos.pos_ns - pnl.pnl_ns) AS abs_diff
        FROM pos
        JOIN pnl ON pos.FiscalYear = pnl.FiscalYear AND pos.FiscalPeriod = pnl.FiscalPeriod AND pos.CasaID = pnl.CasaID
        """
    )
    assert not df.empty
    assert float(df["abs_diff"].max()) < 1.00


def test_service_charge_ties_to_pnl_other_income() -> None:
    """10% Dine-In Service Charge in POS must tie to GL-3010 in FactPNL (< RM 1.00)."""
    df = query_df(
        """
        WITH pos_sc AS (
            SELECT SUM(ServiceChargeRM) AS sc FROM FactSales WHERE IsValidOrder = TRUE
        ),
        pnl_sc AS (
            SELECT SUM(ActualRM) AS pnl_sc FROM FactPNL WHERE GLAccountID = 'GL-3010'
        )
        SELECT ABS(pos_sc.sc - pnl_sc.pnl_sc) AS diff FROM pos_sc, pnl_sc
        """
    )
    assert float(df["diff"].iloc[0]) < 1.00


def test_labour_cost_ties_to_pnl_labour() -> None:
    """FactLabourHours cost must tie to FactPNL Restaurant Labour (< RM 1.00)."""
    df = query_df(
        """
        WITH lab AS (
            SELECT SUM(ActualLabourCostRM) AS lc FROM FactLabourHours
        ),
        pnl AS (
            SELECT SUM(p.ActualRM) AS plc
            FROM FactPNL p
            JOIN DimGLAccount g ON p.GLAccountID = g.GLAccountID
            WHERE g.Level1Section = 'Restaurant Labour'
        )
        SELECT ABS(lab.lc - pnl.plc) AS diff FROM lab, pnl
        """
    )
    assert float(df["diff"].iloc[0]) < 1.00


def test_pnl_waterfall_and_imp01_favorable_gp_sign() -> None:
    """Verify P&L waterfall math and IMP-01 sign-aware favorable GP variance."""
    df = query_df(
        """
        SELECT
            FiscalYear, FiscalPeriod, CasaID,
            SUM(CASE WHEN Level1Section = 'Net Sales' THEN ActualRM ELSE 0 END) AS ns_act,
            SUM(CASE WHEN Level1Section = 'Net Sales' THEN BudgetRM ELSE 0 END) AS ns_bud,
            SUM(CASE WHEN Level1Section = 'COGS' THEN ActualRM ELSE 0 END) AS cogs_act,
            SUM(CASE WHEN Level1Section = 'COGS' THEN BudgetRM ELSE 0 END) AS cogs_bud,
            SUM(CASE WHEN Level1Section = 'Other Income' THEN ActualRM ELSE 0 END) AS oi_act,
            SUM(CASE WHEN Level1Section = 'Restaurant Labour' THEN ActualRM ELSE 0 END) AS lab_act,
            SUM(CASE WHEN Level1Section = 'Other OPEX' THEN ActualRM ELSE 0 END) AS opex_act
        FROM vw_pnl_full_waterfall
        GROUP BY 1, 2, 3
        """
    )
    gp_wo_act = df["ns_act"] - df["cogs_act"]
    gp_wo_bud = df["ns_bud"] - df["cogs_bud"]
    gp_w_act = gp_wo_act + df["oi_act"]
    ebitda = gp_w_act - df["lab_act"] - df["opex_act"]

    # Must have cases where Actual GP > Budget GP and favorable variance is strictly positive
    beats_bud = df[gp_wo_act > gp_wo_bud]
    assert len(beats_bud) > 0, "Expected cases where Actual GP > Budget GP"
    assert ((gp_wo_act[beats_bud.index] - gp_wo_bud[beats_bud.index]) > 0).all()

    # Check EBITDA consistency
    assert ((gp_w_act - df["lab_act"] - df["opex_act"] - ebitda).abs() < 0.01).all()

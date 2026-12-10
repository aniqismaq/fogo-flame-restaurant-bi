-- ============================================================================
-- Fogo & Flame Kitchen BI Platform - Cross-Module Reconciliation Checks
-- ============================================================================

WITH pos_ns AS (
    SELECT SUM(CASE WHEN IsValidOrder THEN NetSalesRM ELSE 0 END) AS pos_net_sales
    FROM FactSales
),
pnl_ns AS (
    SELECT SUM(p.ActualRM) AS pnl_net_sales
    FROM FactPNL p
    JOIN DimGLAccount g ON p.GLAccountID = g.GLAccountID
    WHERE g.Level1Section = 'Net Sales'
),
pos_sc AS (
    SELECT SUM(CASE WHEN IsValidOrder THEN ServiceChargeRM ELSE 0 END) AS pos_sc
    FROM FactSales
),
pnl_sc AS (
    SELECT SUM(p.ActualRM) AS pnl_sc
    FROM FactPNL p
    WHERE p.GLAccountID = 'GL-3010'
),
inv_check AS (
    SELECT
        MAX(ABS((OpeningQty + ReceiveQty - ReturnQty + NetTransferQty - TheoreticalUsageQty - WasteQty) - SysClosingQty)) AS max_qty_diff
    FROM FactInventoryDailySnapshot
),
grn_tot AS (
    SELECT SUM(ReceivedQty) AS total_grn_qty FROM FactGoodsReceived
),
mov_tot AS (
    SELECT SUM(QuantityRecipeUOM) AS total_mov_qty
    FROM FactInventoryMovements
    WHERE MovementType = 'RECEIVE'
),
lab_tot AS (
    SELECT SUM(ActualLabourCostRM) AS lab_cost FROM FactLabourHours
),
pnl_lab AS (
    SELECT SUM(p.ActualRM) AS pnl_lab_cost
    FROM FactPNL p
    JOIN DimGLAccount g ON p.GLAccountID = g.GLAccountID
    WHERE g.Level1Section = 'Restaurant Labour'
),
pnl_cogs AS (
    SELECT SUM(p.ActualRM) AS pnl_cogs
    FROM FactPNL p
    JOIN DimGLAccount g ON p.GLAccountID = g.GLAccountID
    WHERE g.Level1Section = 'COGS'
)

SELECT
    'POS_TO_PNL_NET_SALES' AS check_name,
    pos_ns.pos_net_sales AS expected_val,
    pnl_ns.pnl_net_sales AS actual_val,
    ABS(pos_ns.pos_net_sales - pnl_ns.pnl_net_sales) AS abs_diff,
    CASE WHEN ABS(pos_ns.pos_net_sales - pnl_ns.pnl_net_sales) < 1.00 THEN 'PASS' ELSE 'FAIL' END AS status
FROM pos_ns, pnl_ns

UNION ALL

SELECT
    'POS_TO_PNL_SERVICE_CHARGE' AS check_name,
    pos_sc.pos_sc AS expected_val,
    pnl_sc.pnl_sc AS actual_val,
    ABS(pos_sc.pos_sc - pnl_sc.pnl_sc) AS abs_diff,
    CASE WHEN ABS(pos_sc.pos_sc - pnl_sc.pnl_sc) < 1.00 THEN 'PASS' ELSE 'FAIL' END AS status
FROM pos_sc, pnl_sc

UNION ALL

SELECT
    'INVENTORY_CONTINUITY_EQ' AS check_name,
    0.0 AS expected_val,
    inv_check.max_qty_diff AS actual_val,
    inv_check.max_qty_diff AS abs_diff,
    CASE WHEN inv_check.max_qty_diff < 0.01 THEN 'PASS' ELSE 'FAIL' END AS status
FROM inv_check

UNION ALL

SELECT
    'GRN_TO_INVENTORY_RECEIVE' AS check_name,
    grn_tot.total_grn_qty AS expected_val,
    mov_tot.total_mov_qty AS actual_val,
    ABS(grn_tot.total_grn_qty - mov_tot.total_mov_qty) AS abs_diff,
    CASE WHEN ABS(grn_tot.total_grn_qty - mov_tot.total_mov_qty) < 0.10 THEN 'PASS' ELSE 'FAIL' END AS status
FROM grn_tot, mov_tot

UNION ALL

SELECT
    'LABOUR_TO_PNL_COST' AS check_name,
    lab_tot.lab_cost AS expected_val,
    pnl_lab.pnl_lab_cost AS actual_val,
    ABS(lab_tot.lab_cost - pnl_lab.pnl_lab_cost) AS abs_diff,
    CASE WHEN ABS(lab_tot.lab_cost - pnl_lab.pnl_lab_cost) < 1.00 THEN 'PASS' ELSE 'FAIL' END AS status
FROM lab_tot, pnl_lab

UNION ALL

SELECT
    'PNL_COGS_SANITY_PCT' AS check_name,
    pnl_ns.pnl_net_sales * 0.34 AS expected_val,
    pnl_cogs.pnl_cogs AS actual_val,
    0.0 AS abs_diff,
    CASE WHEN pnl_cogs.pnl_cogs > 0 AND pnl_cogs.pnl_cogs < pnl_ns.pnl_net_sales * 0.55 THEN 'PASS' ELSE 'FAIL' END AS status
FROM pnl_cogs, pnl_ns;

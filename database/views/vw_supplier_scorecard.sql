CREATE OR REPLACE VIEW vw_supplier_scorecard AS
WITH po_agg AS (
    SELECT
        p.CasaID,
        p.SupplierID,
        d.FiscalYear,
        d.FiscalPeriod,
        COUNT(DISTINCT p.PO_Number) AS TotalPOs,
        COUNT(*) AS TotalPOLines,
        SUM(p.OrderedAmountRM) AS TotalOrderedRM
    FROM FactPurchases p
    JOIN DimDate d ON p.PO_DateKey = d.DateKey
    GROUP BY p.CasaID, p.SupplierID, d.FiscalYear, d.FiscalPeriod
),
grn_agg AS (
    SELECT
        g.CasaID,
        g.SupplierID,
        d.FiscalYear,
        d.FiscalPeriod,
        COUNT(*) AS TotalGRNLines,
        SUM(g.ReceivedQty) AS TotalReceivedQty,
        SUM(g.ReceivedAmountRM) AS TotalReceivedRM,
        SUM(g.PPV_AmountRM) AS TotalPPV_RM,
        AVG(g.DeliveryLeadTimeDays) AS AvgLeadTimeDays,
        100.0 * AVG(CASE WHEN g.IsOnTime THEN 1.0 ELSE 0.0 END) AS OnTimePct,
        100.0 * AVG(CASE WHEN g.IsInFull THEN 1.0 ELSE 0.0 END) AS InFullPct,
        100.0 * AVG(CASE WHEN g.IsOnTime AND g.IsInFull THEN 1.0 ELSE 0.0 END) AS OTIF_Pct
    FROM FactGoodsReceived g
    JOIN DimDate d ON g.GRN_DateKey = d.DateKey
    GROUP BY g.CasaID, g.SupplierID, d.FiscalYear, d.FiscalPeriod
)
SELECT
    s.SupplierID,
    s.SupplierName,
    s.SupplierCategory,
    s.ContractLeadTimeDays,
    s.PaymentTermsDays,
    s.HalalCertExpiry,
    s.State,
    ca.CasaID,
    ca.CasaName,
    COALESCE(g.FiscalYear, p.FiscalYear) AS FiscalYear,
    COALESCE(g.FiscalPeriod, p.FiscalPeriod) AS FiscalPeriod,
    COALESCE(p.TotalPOs, 0) AS TotalPOs,
    COALESCE(p.TotalOrderedRM, 0) AS TotalOrderedRM,
    COALESCE(g.TotalGRNLines, 0) AS TotalGRNLines,
    COALESCE(g.TotalReceivedQty, 0) AS TotalReceivedQty,
    COALESCE(g.TotalReceivedRM, 0) AS TotalReceivedRM,
    COALESCE(g.TotalPPV_RM, 0) AS TotalPPV_RM,
    g.AvgLeadTimeDays,
    g.OnTimePct,
    g.InFullPct,
    g.OTIF_Pct
FROM grn_agg g
FULL OUTER JOIN po_agg p
  ON g.CasaID = p.CasaID
 AND g.SupplierID = p.SupplierID
 AND g.FiscalYear = p.FiscalYear
 AND g.FiscalPeriod = p.FiscalPeriod
JOIN DimSupplier s ON COALESCE(g.SupplierID, p.SupplierID) = s.SupplierID
JOIN DimCasa ca ON COALESCE(g.CasaID, p.CasaID) = ca.CasaID;

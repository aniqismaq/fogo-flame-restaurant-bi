CREATE OR REPLACE VIEW vw_campaign_performance AS
WITH daily_sales AS (
    SELECT
        DateKey,
        CasaID,
        SUM(CASE WHEN IsValidOrder THEN NetSalesRM ELSE 0 END) AS CasaNetSalesRM
    FROM FactSales
    GROUP BY DateKey, CasaID
)
SELECT
    d.DateKey,
    d.FullDate,
    d.FiscalYear,
    d.FiscalPeriod,
    d.FiscalWeek,
    ca.CasaID,
    ca.CasaName,
    ca.OutletTier,
    cm.CampaignID,
    cm.CampaignName,
    cm.SubCampaignName,
    cm.IsSpecificCasa,
    ct.TargetQty,
    ct.TargetUPT,
    ct.ActualQty,
    ct.ActualAmtRM,
    ct.IsLiveToday,
    COALESCE(ds.CasaNetSalesRM, 0) AS CasaNetSalesRM,
    (ct.ActualQty - ct.TargetQty) AS VarianceQty,
    (ct.ActualQty - ct.TargetQty) / NULLIF(ct.TargetQty, 0) AS VariancePct,
    1000.0 * ct.ActualQty / NULLIF(ds.CasaNetSalesRM, 0) AS ActualUPT,
    ((1000.0 * ct.ActualQty / NULLIF(ds.CasaNetSalesRM, 0)) - ct.TargetUPT) / NULLIF(ct.TargetUPT, 0) AS VarianceUPTPct,
    GREATEST(0.0, (ct.TargetQty - ct.ActualQty) / NULLIF(ct.TargetQty, 0)) AS BalanceToGoPct
FROM FactCampaignTargets ct
JOIN DimDate d ON ct.DateKey = d.DateKey
JOIN DimCasa ca ON ct.CasaID = ca.CasaID
JOIN DimCampaign cm ON ct.CampaignID = cm.CampaignID
LEFT JOIN daily_sales ds ON ct.DateKey = ds.DateKey AND ct.CasaID = ds.CasaID;

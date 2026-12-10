CREATE OR REPLACE VIEW vw_labour_tplh_tier_benchmark AS
WITH daily_labour AS (
    SELECT
        l.DateKey,
        l.CasaID,
        SUM(l.StaffHC) AS TotalStaffHC,
        SUM(l.PlannedRegularHrs + l.PlannedOTHrs) AS PlannedTotalHrs,
        SUM(l.ActualRegularHrs + l.ActualOTHrs) AS ActualTotalHrs,
        SUM(CASE WHEN p.LabourGroup = 'Core Team' THEN l.ActualRegularHrs + l.ActualOTHrs ELSE 0 END) AS CoreTeamHours,
        SUM(CASE WHEN p.LabourGroup = 'Casa Mgmt' THEN l.ActualRegularHrs + l.ActualOTHrs ELSE 0 END) AS MgmtHours,
        SUM(l.ActualLabourCostRM) AS ActualLabourCostRM
    FROM FactLabourHours l
    JOIN DimEmployeePosition p ON l.PositionID = p.PositionID
    GROUP BY l.DateKey, l.CasaID
),
daily_sales AS (
    SELECT
        DateKey,
        CasaID,
        SUM(CASE WHEN IsValidOrder THEN NetSalesRM ELSE 0 END) AS NetSalesRM,
        COUNT(DISTINCT CASE WHEN IsValidOrder THEN OrderID END) AS TC
    FROM FactSales
    GROUP BY DateKey, CasaID
),
combined AS (
    SELECT
        d.DateKey,
        d.FullDate,
        d.FiscalYear,
        d.FiscalPeriod,
        d.FiscalWeek,
        c.CasaID,
        c.CasaName,
        c.OutletTier,
        dl.TotalStaffHC,
        dl.PlannedTotalHrs,
        dl.ActualTotalHrs,
        (dl.ActualTotalHrs - dl.PlannedTotalHrs) AS HoursDiff,
        dl.CoreTeamHours,
        dl.MgmtHours,
        dl.ActualLabourCostRM,
        COALESCE(ds.NetSalesRM, 0) AS NetSalesRM,
        COALESCE(ds.TC, 0) AS TC,
        COALESCE(ds.TC, 0) / NULLIF(dl.CoreTeamHours, 0) AS TPLH,
        COALESCE(ds.NetSalesRM, 0) / NULLIF(dl.ActualTotalHrs, 0) AS SPLH,
        100.0 * dl.ActualLabourCostRM / NULLIF(ds.NetSalesRM, 0) AS LabourCostPct
    FROM daily_labour dl
    JOIN DimDate d ON dl.DateKey = d.DateKey
    JOIN DimCasa c ON dl.CasaID = c.CasaID
    LEFT JOIN daily_sales ds ON dl.DateKey = ds.DateKey AND dl.CasaID = ds.CasaID
)
SELECT
    *,
    AVG(TPLH) OVER (PARTITION BY DateKey, OutletTier) AS TierPeerAvgTPLH,
    AVG(SPLH) OVER (PARTITION BY DateKey, OutletTier) AS TierPeerAvgSPLH
FROM combined;

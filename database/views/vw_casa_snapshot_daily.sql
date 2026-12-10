CREATE OR REPLACE VIEW vw_casa_snapshot_daily AS
WITH sales_agg AS (
    SELECT
        s.DateKey,
        s.CasaID,
        SUM(CASE WHEN s.IsValidOrder THEN s.NetSalesRM ELSE 0 END) AS NetSalesRM,
        SUM(CASE WHEN s.IsValidOrder THEN s.GrossSalesRM ELSE 0 END) AS GrossSalesRM,
        SUM(CASE WHEN s.IsValidOrder THEN s.CompDelightRM ELSE 0 END) AS CompDelightRM,
        COUNT(DISTINCT CASE WHEN s.IsValidOrder THEN s.OrderID END) AS TC,
        SUM(CASE WHEN s.IsValidOrder THEN s.GuestCovers ELSE 0 END) AS GuestCovers,
        COUNT(DISTINCT CASE WHEN s.IsValidOrder AND c.IsLoyaltyMember THEN s.OrderID END) AS MemberTC,
        SUM(CASE WHEN s.IsValidOrder AND c.IsLoyaltyMember THEN s.NetSalesRM ELSE 0 END) AS MemberSalesRM
    FROM FactSales s
    JOIN DimCustomer c ON s.CustomerID = c.CustomerID
    GROUP BY s.DateKey, s.CasaID
),
target_agg AS (
    SELECT
        DateKey,
        CasaID,
        SUM(TargetSalesRM) AS TargetSalesRM,
        SUM(TargetTC) AS TargetTC
    FROM FactSalesTarget
    GROUP BY DateKey, CasaID
),
labour_agg AS (
    SELECT
        l.DateKey,
        l.CasaID,
        SUM(l.StaffHC) AS TotalStaffHC,
        SUM(l.PlannedRegularHrs + l.PlannedOTHrs) AS PlannedHours,
        SUM(l.ActualRegularHrs + l.ActualOTHrs) AS ActualHours,
        SUM(CASE WHEN p.LabourGroup = 'Core Team' THEN l.ActualRegularHrs + l.ActualOTHrs ELSE 0 END) AS CoreTeamActualHours,
        SUM(l.ActualRegularHrs) AS ActualRegularHrs,
        SUM(l.ActualOTHrs) AS ActualOTHrs,
        SUM(l.ActualLabourCostRM) AS ActualLabourCostRM
    FROM FactLabourHours l
    JOIN DimEmployeePosition p ON l.PositionID = p.PositionID
    GROUP BY l.DateKey, l.CasaID
),
voc_agg AS (
    SELECT
        DateKey,
        CasaID,
        COUNT(*) AS SurveyResponses,
        SUM(CASE WHEN NPS_Bucket = 'Promoter' THEN 1 ELSE 0 END) AS Promoters,
        SUM(CASE WHEN NPS_Bucket = 'Detractor' THEN 1 ELSE 0 END) AS Detractors,
        SUM(CASE WHEN ServiceRating = 5 THEN 1 ELSE 0 END) AS ServiceTopBox,
        SUM(CASE WHEN FoodRating = 5 THEN 1 ELSE 0 END) AS FoodTopBox,
        SUM(CASE WHEN FeedbackSentiment = 'Compliment' THEN 1 ELSE 0 END) AS Compliments
    FROM FactCustomerFeedback
    GROUP BY DateKey, CasaID
),
forecast_agg AS (
    SELECT DateKey, CasaID, OriginalForecastRM, ManagerForecastRM, FinalForecastRM
    FROM FactSalesForecast
)
SELECT
    d.DateKey,
    d.FullDate,
    d.FiscalYear,
    d.FiscalPeriod,
    d.FiscalPeriodNum,
    d.FiscalWeek,
    d.FiscalWeekNum,
    d.DayName,
    d.IsElapsedDate,
    ca.CasaID,
    ca.CasaName,
    ca.Region,
    ca.RSMName,
    ca.BMName,
    ca.OutletTier,
    ca.PatraoName,
    ca.PatraoTenureYears,
    ca.WeeklyIncentiveTargetRM,
    COALESCE(sa.NetSalesRM, 0) AS NetSalesRM,
    COALESCE(sa.GrossSalesRM, 0) AS GrossSalesRM,
    COALESCE(sa.CompDelightRM, 0) AS CompDelightRM,
    COALESCE(sa.TC, 0) AS TC,
    COALESCE(sa.GuestCovers, 0) AS GuestCovers,
    COALESCE(sa.MemberTC, 0) AS MemberTC,
    COALESCE(sa.MemberSalesRM, 0) AS MemberSalesRM,
    COALESCE(ta.TargetSalesRM, 0) AS TargetSalesRM,
    COALESCE(ta.TargetTC, 0) AS TargetTC,
    COALESCE(fa.OriginalForecastRM, 0) AS OriginalForecastRM,
    COALESCE(fa.ManagerForecastRM, 0) AS ManagerForecastRM,
    COALESCE(fa.FinalForecastRM, 0) AS FinalForecastRM,
    (COALESCE(sa.NetSalesRM, 0) - COALESCE(ta.TargetSalesRM, 0)) / NULLIF(ta.TargetSalesRM, 0) AS SalesVsTargetPct,
    COALESCE(sa.NetSalesRM, 0) / NULLIF(sa.TC, 0) AS AverageCheckRM,
    COALESCE(la.TotalStaffHC, 0) AS StaffHC,
    COALESCE(la.PlannedHours, 0) AS PlannedHours,
    COALESCE(la.ActualHours, 0) AS ActualHours,
    COALESCE(la.ActualHours, 0) - COALESCE(la.PlannedHours, 0) AS HoursDiff,
    COALESCE(la.CoreTeamActualHours, 0) AS CoreTeamActualHours,
    COALESCE(la.ActualLabourCostRM, 0) AS ActualLabourCostRM,
    COALESCE(sa.TC, 0) / NULLIF(la.CoreTeamActualHours, 0) AS TPLH,
    COALESCE(sa.NetSalesRM, 0) / NULLIF(la.ActualHours, 0) AS SPLH,
    100.0 * (COALESCE(va.Promoters, 0) - COALESCE(va.Detractors, 0)) / NULLIF(va.SurveyResponses, 0) AS NPS,
    100.0 * COALESCE(va.ServiceTopBox, 0) / NULLIF(va.SurveyResponses, 0) AS ServiceQualityPct,
    100.0 * COALESCE(va.FoodTopBox, 0) / NULLIF(va.SurveyResponses, 0) AS FoodQualityPct,
    COALESCE(va.SurveyResponses, 0) AS SurveyResponses,
    COALESCE(va.Compliments, 0) AS Compliments
FROM DimDate d
CROSS JOIN DimCasa ca
LEFT JOIN sales_agg sa ON d.DateKey = sa.DateKey AND ca.CasaID = sa.CasaID
LEFT JOIN target_agg ta ON d.DateKey = ta.DateKey AND ca.CasaID = ta.CasaID
LEFT JOIN labour_agg la ON d.DateKey = la.DateKey AND ca.CasaID = la.CasaID
LEFT JOIN voc_agg va ON d.DateKey = va.DateKey AND ca.CasaID = va.CasaID
LEFT JOIN forecast_agg fa ON d.DateKey = fa.DateKey AND ca.CasaID = fa.CasaID;

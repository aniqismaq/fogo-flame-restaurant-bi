CREATE OR REPLACE VIEW vw_sales_intraday_30min AS
WITH sales_slot AS (
    SELECT
        DateKey,
        TimeSlotKey,
        CasaID,
        ChannelID,
        SUM(CASE WHEN IsValidOrder THEN NetSalesRM ELSE 0 END) AS NetSalesRM,
        COUNT(DISTINCT CASE WHEN IsValidOrder THEN OrderID END) AS TC,
        SUM(CASE WHEN IsValidOrder THEN GuestCovers ELSE 0 END) AS GuestCovers
    FROM FactSales
    GROUP BY DateKey, TimeSlotKey, CasaID, ChannelID
),
target_slot AS (
    SELECT
        DateKey,
        TimeSlotKey,
        CasaID,
        ChannelID,
        SUM(TargetSalesRM) AS TargetSalesRM,
        SUM(TargetTC) AS TargetTC,
        SUM(HistoricalAvgSalesRM) AS HistoricalAvgSalesRM
    FROM FactSalesTarget
    GROUP BY DateKey, TimeSlotKey, CasaID, ChannelID
)
SELECT
    d.DateKey,
    d.FullDate,
    d.FiscalYear,
    d.FiscalPeriod,
    d.FiscalWeek,
    d.IsPublicHoliday,
    d.IsSchoolHoliday,
    d.FestivalName,
    d.IsElapsedDate,
    t.TimeSlotKey,
    t.StartTime,
    t.EndTime,
    t.HourLabel,
    t.HourNum,
    t.Daypart2,
    t.Daypart3,
    ca.CasaID,
    ca.CasaName,
    ca.OutletTier,
    ch.ChannelID,
    ch.ChannelName,
    COALESCE(ss.NetSalesRM, 0) AS NetSalesRM,
    COALESCE(ss.TC, 0) AS TC,
    COALESCE(ss.GuestCovers, 0) AS GuestCovers,
    COALESCE(ts.TargetSalesRM, 0) AS TargetSalesRM,
    COALESCE(ts.TargetTC, 0) AS TargetTC,
    COALESCE(ts.HistoricalAvgSalesRM, 0) AS HistoricalAvgSalesRM,
    COALESCE(ss.NetSalesRM, 0) / NULLIF(ss.TC, 0) AS AverageCheckRM
FROM target_slot ts
JOIN DimDate d ON ts.DateKey = d.DateKey
JOIN DimTimeSlot t ON ts.TimeSlotKey = t.TimeSlotKey
JOIN DimCasa ca ON ts.CasaID = ca.CasaID
JOIN DimChannel ch ON ts.ChannelID = ch.ChannelID
LEFT JOIN sales_slot ss
    ON ts.DateKey = ss.DateKey
   AND ts.TimeSlotKey = ss.TimeSlotKey
   AND ts.CasaID = ss.CasaID
   AND ts.ChannelID = ss.ChannelID;

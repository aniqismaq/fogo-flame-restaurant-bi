CREATE OR REPLACE VIEW vw_hwi4y_voc_summary AS
WITH daily_covers AS (
    SELECT
        DateKey,
        CasaID,
        SUM(CASE WHEN IsValidOrder THEN GuestCovers ELSE 0 END) AS GuestCovers,
        SUM(CASE WHEN IsValidOrder THEN NetSalesRM ELSE 0 END) AS NetSalesRM
    FROM FactSales
    GROUP BY DateKey, CasaID
),
voc_daily AS (
    SELECT
        f.DateKey,
        f.CasaID,
        COUNT(*) AS TotalResponses,
        SUM(CASE WHEN f.NPS_Bucket = 'Promoter' THEN 1 ELSE 0 END) AS Promoters,
        SUM(CASE WHEN f.NPS_Bucket = 'Passive' THEN 1 ELSE 0 END) AS Passives,
        SUM(CASE WHEN f.NPS_Bucket = 'Detractor' THEN 1 ELSE 0 END) AS Detractors,
        SUM(CASE WHEN f.ServiceRating = 5 THEN 1 ELSE 0 END) AS ServiceTopBoxCount,
        SUM(CASE WHEN f.FoodRating = 5 THEN 1 ELSE 0 END) AS FoodTopBoxCount,
        SUM(CASE WHEN f.FeedbackSentiment = 'Compliment' THEN 1 ELSE 0 END) AS ComplimentCount,
        SUM(CASE WHEN f.FeedbackSentiment = 'Complaint' THEN 1 ELSE 0 END) AS ComplaintCount,
        SUM(CASE WHEN f.FeedbackSentiment = 'Suggestion' THEN 1 ELSE 0 END) AS SuggestionCount
    FROM FactCustomerFeedback f
    GROUP BY f.DateKey, f.CasaID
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
    v.TotalResponses,
    v.Promoters,
    v.Passives,
    v.Detractors,
    100.0 * (v.Promoters - v.Detractors) / NULLIF(v.TotalResponses, 0) AS NPS,
    100.0 * v.ServiceTopBoxCount / NULLIF(v.TotalResponses, 0) AS ServiceQualityPct,
    100.0 * v.FoodTopBoxCount / NULLIF(v.TotalResponses, 0) AS FoodQualityPct,
    v.ComplimentCount,
    v.ComplaintCount,
    v.SuggestionCount,
    COALESCE(dc.GuestCovers, 0) AS GuestCovers,
    COALESCE(dc.NetSalesRM, 0) AS NetSalesRM,
    1000.0 * v.ComplaintCount / NULLIF(dc.GuestCovers, 0) AS ComplaintsPer1000Covers,
    1000.0 * v.ComplimentCount / NULLIF(dc.GuestCovers, 0) AS ComplimentsPer1000Covers,
    GREATEST(0, CAST(CEIL((0.60 * v.TotalResponses - (v.Promoters - v.Detractors)) / 0.40) AS INTEGER)) AS PromotersNeededFor60NPS
FROM voc_daily v
JOIN DimDate d ON v.DateKey = d.DateKey
JOIN DimCasa ca ON v.CasaID = ca.CasaID
LEFT JOIN daily_covers dc ON v.DateKey = dc.DateKey AND v.CasaID = dc.CasaID;

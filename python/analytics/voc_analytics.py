"""HWI4Y Customer VoC analytics: NPS, Top-Box Quality, Promoters Needed, and Complaint Drivers."""
from __future__ import annotations

import math
import pandas as pd
from python.utils.db_connector import query_df


def compute_promoters_needed(promoters: int, detractors: int, total: int, target_nps: float = 0.60) -> int:
    """Calculate minimum additional 9-10 Promoter responses needed to reach target NPS."""
    if total <= 0:
        return 0
    current_nps = (promoters - detractors) / total
    if current_nps >= target_nps:
        return 0
    needed = math.ceil((target_nps * total - (promoters - detractors)) / (1.0 - target_nps))
    return max(0, int(needed))


def get_voc_casa_summary(fiscal_year: str = "FY2027") -> pd.DataFrame:
    """Return NPS, Top-Box Service/Food Quality %, Promoters Needed, and Guest Covers rates."""
    df = query_df(
        """
        SELECT
            CasaID,
            CasaName,
            OutletTier,
            SUM(TotalResponses) AS TotalResponses,
            SUM(Promoters) AS Promoters,
            SUM(Passives) AS Passives,
            SUM(Detractors) AS Detractors,
            SUM(ComplimentCount) AS Compliments,
            SUM(ComplaintCount) AS Complaints,
            SUM(GuestCovers) AS GuestCovers,
            100.0 * (SUM(Promoters) - SUM(Detractors)) / NULLIF(SUM(TotalResponses), 0) AS NPS,
            1000.0 * SUM(ComplaintCount) / NULLIF(SUM(GuestCovers), 0) AS ComplaintsPer1000Covers
        FROM vw_hwi4y_voc_summary
        WHERE FiscalYear = ?
        GROUP BY 1, 2, 3
        ORDER BY NPS DESC
        """,
        [fiscal_year],
    )
    if not df.empty:
        df["PromotersNeededFor60NPS"] = df.apply(
            lambda r: compute_promoters_needed(int(r["Promoters"]), int(r["Detractors"]), int(r["TotalResponses"]), 0.60),
            axis=1,
        )
    return df

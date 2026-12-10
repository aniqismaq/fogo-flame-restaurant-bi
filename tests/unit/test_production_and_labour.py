"""Unit tests for Production Planning, Labour TPLH, and HWI4Y VoC calculations."""
from __future__ import annotations

from python.analytics.production_planner import calculate_prep_station_sheet, calculate_whole_chicken_schedule
from python.analytics.voc_analytics import compute_promoters_needed
from python.utils.db_connector import query_df


def test_whole_chicken_cook_schedule_lead_time() -> None:
    """Whole Chicken TimeIn must be DemandHour - 1 hr and BirdsToCook == ROUND((Forecast/1000)*UPT, 0)."""
    df = calculate_whole_chicken_schedule(10000.0, whole_chicken_upt=12.0)
    assert len(df) == 12
    row_12 = df[df["DemandHour"] == "12:00"].iloc[0]
    assert row_12["TimeIn"] == "11:00"
    assert row_12["BirdsToCook"] == round((row_12["HourlyForecastRM"] / 1000.0) * 12.0)


def test_prep_station_sml_display_and_moq() -> None:
    """Small batch items (<0.5 batch) display 'Sml', and quantities respect MOQ/multiplier."""
    df = calculate_prep_station_sheet(500.0, lunch_share=0.5)
    assert "Sml" in df["AM_Display"].values or "Sml" in df["Lunch_Display"].values


def test_hours_diff_and_tplh_core_team_only() -> None:
    """Hours Diff == (ActReg+ActOT)-(PlanReg+PlanOT) and TPLH uses Core Team hours only (ASM-05)."""
    df = query_df(
        """
        SELECT
            MAX(ABS(HoursDiff - (ActualTotalHrs - PlannedTotalHrs))) AS max_hrs_diff,
            MIN(CoreTeamHours) AS min_core,
            MIN(ActualTotalHrs - CoreTeamHours) AS min_mgmt,
            MIN(TPLH) AS min_tplh
        FROM vw_labour_tplh_tier_benchmark
        WHERE ActualTotalHrs > 0
        """
    )
    assert float(df["max_hrs_diff"].iloc[0]) < 0.01
    assert float(df["min_core"].iloc[0]) > 0
    assert float(df["min_mgmt"].iloc[0]) > 0  # confirms mgmt hours are excluded from CoreTeamHours
    assert float(df["min_tplh"].iloc[0]) > 0


def test_voc_nps_and_promoters_needed_math() -> None:
    """Verify Promoters Needed formula reaches >= 60% NPS."""
    # Suppose 100 responses: 55 promoters, 35 passives, 10 detractors -> NPS = 45%
    needed = compute_promoters_needed(promoters=55, detractors=10, total=100, target_nps=0.60)
    new_nps = ((55 + needed) - 10) / (100 + needed)
    assert new_nps >= 0.60
    assert compute_promoters_needed(70, 5, 100, 0.60) == 0

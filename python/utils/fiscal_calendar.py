"""13-Period Retail Fiscal Calendar & Malaysian Holiday Generator."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Dict, Tuple

import pandas as pd

from python.utils.config_loader import load_settings


# Malaysian Federal & Selangor State Public Holidays (2025-03-03 to 2027-02-28)
PUBLIC_HOLIDAYS: Dict[date, Tuple[str, bool, str]] = {
    # date: (HolidayName, IsStateHolidaySelangor, SeasonLabel)
    date(2025, 3, 18): ("Nuzul Al-Quran", True, "Ramadan"),
    date(2025, 3, 31): ("Hari Raya Aidilfitri Day 1", False, "Aidilfitri"),
    date(2025, 4, 1): ("Hari Raya Aidilfitri Day 2", False, "Aidilfitri"),
    date(2025, 5, 1): ("Labour Day", False, "Federal Holiday"),
    date(2025, 5, 12): ("Wesak Day", False, "Federal Holiday"),
    date(2025, 6, 2): ("Agong's Birthday", False, "Federal Holiday"),
    date(2025, 6, 7): ("Hari Raya Haji", False, "Aidiladha"),
    date(2025, 6, 27): ("Awal Muharram", False, "Islamic New Year"),
    date(2025, 8, 31): ("Merdeka Day", False, "National Day"),
    date(2025, 9, 1): ("Merdeka Day Observed", False, "National Day"),
    date(2025, 9, 5): ("Maulidur Rasul", False, "Islamic Holiday"),
    date(2025, 9, 16): ("Malaysia Day", False, "National Day"),
    date(2025, 10, 20): ("Deepavali", False, "Deepavali"),
    date(2025, 12, 11): ("Sultan of Selangor's Birthday", True, "Selangor Holiday"),
    date(2025, 12, 25): ("Christmas Day", False, "Year-End Festive"),
    date(2026, 1, 1): ("New Year's Day", False, "New Year"),
    date(2026, 2, 1): ("Thaipusam", True, "Thaipusam"),
    date(2026, 2, 17): ("Chinese New Year Day 1", False, "CNY"),
    date(2026, 2, 18): ("Chinese New Year Day 2", False, "CNY"),
    date(2026, 3, 7): ("Nuzul Al-Quran", True, "Ramadan"),
    date(2026, 3, 20): ("Hari Raya Aidilfitri Day 1", False, "Aidilfitri"),
    date(2026, 3, 21): ("Hari Raya Aidilfitri Day 2", False, "Aidilfitri"),
    date(2026, 5, 1): ("Labour Day", False, "Federal Holiday"),
    date(2026, 5, 27): ("Hari Raya Haji", False, "Aidiladha"),
    date(2026, 5, 31): ("Wesak Day", False, "Federal Holiday"),
    date(2026, 6, 1): ("Agong's Birthday", False, "Federal Holiday"),
    date(2026, 6, 17): ("Awal Muharram", False, "Islamic New Year"),
    date(2026, 8, 26): ("Maulidur Rasul", False, "Islamic Holiday"),
    date(2026, 8, 31): ("Merdeka Day", False, "National Day"),
    date(2026, 9, 16): ("Malaysia Day", False, "National Day"),
    date(2026, 11, 8): ("Deepavali", False, "Deepavali"),
    date(2026, 11, 9): ("Deepavali Observed", False, "Deepavali"),
    date(2026, 12, 11): ("Sultan of Selangor's Birthday", True, "Selangor Holiday"),
    date(2026, 12, 25): ("Christmas Day", False, "Year-End Festive"),
    date(2027, 1, 1): ("New Year's Day", False, "New Year"),
    date(2027, 1, 22): ("Thaipusam", True, "Thaipusam"),
    date(2027, 2, 6): ("Chinese New Year Day 1", False, "CNY"),
    date(2027, 2, 7): ("Chinese New Year Day 2", False, "CNY"),
}

# Malaysian MOE School Holiday Windows
SCHOOL_HOLIDAY_RANGES = [
    (date(2025, 5, 29), date(2025, 6, 9)),
    (date(2025, 9, 13), date(2025, 9, 21)),
    (date(2025, 12, 20), date(2026, 1, 11)),
    (date(2026, 3, 21), date(2026, 3, 29)),
    (date(2026, 5, 23), date(2026, 6, 7)),
    (date(2026, 8, 29), date(2026, 9, 6)),
    (date(2026, 12, 19), date(2027, 1, 3)),
]

FESTIVAL_WINDOWS = [
    (date(2025, 3, 3), date(2025, 4, 6), "Ramadan & Aidilfitri"),
    (date(2025, 10, 15), date(2025, 10, 24), "Deepavali"),
    (date(2025, 12, 20), date(2026, 1, 2), "Christmas & New Year"),
    (date(2026, 2, 10), date(2026, 2, 24), "Chinese New Year"),
    (date(2026, 2, 19), date(2026, 3, 27), "Ramadan & Aidilfitri"),
    (date(2026, 11, 1), date(2026, 11, 12), "Deepavali"),
    (date(2026, 12, 18), date(2027, 1, 2), "Christmas & New Year"),
    (date(2027, 1, 30), date(2027, 2, 14), "Chinese New Year"),
]

PROMOTION_DATES = [
    # Monthly payday weekend promos & Merdeka/Ramadan promos
    (date(2025, 3, 24), date(2025, 3, 30)),
    (date(2025, 6, 25), date(2025, 6, 29)),
    (date(2025, 8, 29), date(2025, 9, 1)),
    (date(2025, 11, 25), date(2025, 11, 30)),
    (date(2026, 3, 16), date(2026, 3, 22)),
    (date(2026, 5, 25), date(2026, 5, 31)),
    (date(2026, 8, 28), date(2026, 9, 2)),
    (date(2026, 11, 25), date(2026, 12, 10)),
]


def _in_ranges(d: date, ranges: list[tuple[date, date]]) -> bool:
    return any(start <= d <= end for start, end in ranges)


def _get_festival_name(d: date) -> str:
    for start, end, name in FESTIVAL_WINDOWS:
        if start <= d <= end:
            return name
    return "None"


def build_dim_date_df() -> pd.DataFrame:
    """Build the 728-day DimDate table covering FY2026 and FY2027."""
    settings = load_settings()
    fc = settings["fiscal_calendar"]
    fy26_start = date.fromisoformat(fc["fy2026_start"])
    fy27_start = date.fromisoformat(fc["fy2027_start"])
    fy27_end = date.fromisoformat(fc["fy2027_end"])
    as_of_date = date.fromisoformat(fc["as_of_date"])

    rows = []
    cur = fy26_start
    while cur <= fy27_end:
        if cur < fy27_start:
            fy = "FY2026"
            day_offset = (cur - fy26_start).days
        else:
            fy = "FY2027"
            day_offset = (cur - fy27_start).days

        period_num = (day_offset // 28) + 1
        week_num = (day_offset // 7) + 1
        week_of_period = ((day_offset % 28) // 7) + 1
        dow_num = cur.isoweekday()  # 1=Mon..7=Sun
        day_name = cur.strftime("%A")
        is_weekend = dow_num >= 5  # Fri-Sun peak hospitality weekend or Sat-Sun; keep Sat-Sun standard weekend
        is_weekend = dow_num >= 6

        ph = PUBLIC_HOLIDAYS.get(cur)
        is_ph = ph is not None
        ph_name = ph[0] if ph else "None"
        is_selangor = ph[1] if ph else False
        ph_season = ph[2] if ph else "Regular"

        is_school_hol = _in_ranges(cur, SCHOOL_HOLIDAY_RANGES)
        festival_name = _get_festival_name(cur)
        is_gov_payday = cur.day in (24, 25)
        is_promo_day = _in_ranges(cur, PROMOTION_DATES)
        is_special_day = bool(is_ph or is_school_hol or is_gov_payday or is_promo_day)
        is_elapsed = cur <= as_of_date

        rows.append(
            {
                "DateKey": int(cur.strftime("%Y%m%d")),
                "FullDate": cur,
                "FiscalYear": fy,
                "FiscalPeriod": f"P{period_num}",
                "FiscalPeriodNum": period_num,
                "FiscalWeek": f"WK{week_num:02d}",
                "FiscalWeekNum": week_num,
                "WeekOfPeriod": week_of_period,
                "DayOfWeekNum": dow_num,
                "DayName": day_name,
                "IsWeekend": is_weekend,
                "IsSchoolHoliday": is_school_hol,
                "IsPublicHoliday": is_ph,
                "PublicHolidayName": ph_name,
                "IsStateHolidaySelangor": is_selangor,
                "PublicHolidaySeason": ph_season,
                "FestivalName": festival_name,
                "IsGovPayday": is_gov_payday,
                "IsPromotionDay": is_promo_day,
                "IsSpecialDay": is_special_day,
                "IsElapsedDate": is_elapsed,
            }
        )
        cur += timedelta(days=1)

    return pd.DataFrame(rows)

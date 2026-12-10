"""Kitchen Production Planning Guide calculator (Whole Chicken hourly + 4 prep stations)."""
from __future__ import annotations

import pandas as pd
from python.utils.db_connector import query_df


def calculate_whole_chicken_schedule(
    day_forecast_rm: float,
    whole_chicken_upt: float = 11.5,
    hourly_shares: dict[int, float] | None = None,
) -> pd.DataFrame:
    """Compute hourly Whole Chicken cook schedule with Time In = Demand Hour - 1 hr."""
    if hourly_shares is None:
        hourly_shares = {
            10: 0.03, 11: 0.07, 12: 0.14, 13: 0.13, 14: 0.08, 15: 0.05,
            16: 0.05, 17: 0.07, 18: 0.12, 19: 0.13, 20: 0.09, 21: 0.04,
        }
    rows = []
    for hr, share in sorted(hourly_shares.items()):
        slot_fc = day_forecast_rm * share
        birds = int(round((slot_fc / 1000.0) * whole_chicken_upt))
        time_in = f"{hr - 1:02d}:00"
        demand_hr = f"{hr:02d}:00"
        rows.append(
            {
                "TimeIn": time_in,
                "DemandHour": demand_hr,
                "HourlySalesSharePct": round(share * 100.0, 1),
                "HourlyForecastRM": round(slot_fc, 2),
                "WholeChickenUPT": whole_chicken_upt,
                "BirdsToCook": birds,
            }
        )
    return pd.DataFrame(rows)


def calculate_prep_station_sheet(day_forecast_rm: float, lunch_share: float = 0.48) -> pd.DataFrame:
    """Compute prep quantities across Combi, Core, Other, and Thawing stations (ASM-06)."""
    prep_df = query_df("SELECT * FROM DimPrepItem ORDER BY PrepStation, PrepItemID")
    dinner_share = 1.0 - lunch_share
    rows = []
    for _, r in prep_df.iterrows():
        station = r["PrepStation"]
        base_upt = 1.4 if r["PrepUOM"] in ("batch", "tray") else 3.2
        mult = float(r["PrepMultiplier"])
        moq = float(r["MOQ"])

        if station == "Combi":
            splits = [("AM", lunch_share), ("PM", dinner_share)]
        elif station == "Core":
            splits = [("AM", 0.30), ("Noon", 0.32), ("PM", 0.38)]
        elif station == "Other":
            splits = [("Lunch", lunch_share), ("Dinner", dinner_share)]
        else:
            splits = [("Total", 1.0)]

        rec = {
            "PrepItemID": r["PrepItemID"],
            "PrepCode": r["PrepCode"],
            "DisplayName": r["DisplayName"],
            "PrepStation": station,
            "PrepUOM": r["PrepUOM"],
            "ShelfLifeLabel": r["ShelfLifeLabel"],
            "MOQ": moq,
            "PrepMultiplier": mult,
            "PrepMultiplierRemarks": r["PrepMultiplierRemarks"],
        }
        total_qty = 0.0
        for dp_name, sh in splits:
            raw_qty = (day_forecast_rm * sh / 1000.0) * base_upt * mult
            if r["PrepUOM"] in ("batch", "tray") and raw_qty < 0.5:
                disp = "Sml"
                num_q = round(raw_qty, 2)
            else:
                num_q = round(max(moq * sh, raw_qty), 2)
                disp = f"{num_q:.2f}"
            rec[f"{dp_name}_Qty"] = num_q
            rec[f"{dp_name}_Display"] = disp
            total_qty += num_q
        rec["TotalPrepQty"] = round(total_qty, 2)
        rows.append(rec)
    return pd.DataFrame(rows)

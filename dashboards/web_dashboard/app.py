"""Fogo & Flame Kitchen — Public-Friendly Restaurant Analytics & BI Dashboard (Streamlit)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboards.web_dashboard.data_access import (
    get_filter_options,
    load_casa_snapshot_kpis,
    load_governance_artifacts,
    load_pnl_waterfall,
    run_query,
)
from python.analytics.labour_analytics import get_ft_ideal_vs_actual
from python.analytics.pnl_commentary_engine import generate_pnl_commentaries
from python.analytics.production_planner import calculate_prep_station_sheet, calculate_whole_chicken_schedule
from python.analytics.recipe_costing import compute_menu_engineering, get_food_cost_variance
from python.analytics.voc_analytics import get_voc_casa_summary

st.set_page_config(
    page_title="Fogo & Flame Kitchen — Restaurant BI Platform",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Section 22 Corporate Design System CSS
st.markdown(
    """
    <style>
        .stApp { background-color: #F8FAFC; color: #1E293B; }
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #0F766E;
            border-radius: 8px;
            padding: 12px 16px;
            margin-bottom: 10px;
        }
        .kpi-label { font-size: 12px; color: #64748B; font-weight: 600; text-transform: uppercase; }
        .kpi-value { font-size: 24px; color: #1E293B; font-weight: 700; margin-top: 2px; }
        .kpi-sub-pos { font-size: 12px; color: #15803D; font-weight: 600; }
        .kpi-sub-neg { font-size: 12px; color: #B91C1C; font-weight: 600; }
        .companion-banner {
            background: #EFF6FF;
            border: 1px solid #BFDBFE;
            border-radius: 6px;
            padding: 10px 14px;
            font-size: 13px;
            color: #1E293B;
            margin-bottom: 14px;
        }
        .comment-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            padding: 10px 14px;
            margin-bottom: 8px;
            font-size: 13px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

ROLE_LABELS = {
    "PATRAO": "Store Manager",
    "AP": "Assistant Manager",
    "MT": "Mgmt Trainee",
    "SV": "Shift Supervisor",
    "BT": "Bar Specialist",
    "GRILLER": "Flame Griller",
    "HOST": "Host / Cashier",
    "CREW": "Kitchen & Floor Crew",
}

MODEL_LABELS = {
    "HistGradientBoosting": "Gradient Boosted Trees (ML)",
    "RidgeCalendar": "Calendar Regression",
    "HoltWintersETS": "Holt-Winters Trend",
    "SeasonalNaive4W": "4-Week Average Baseline",
}

MENU_QUADRANT_COLORS = {
    "Flagship": "#0F766E",
    "Traffic Driver": "#1E293B",
    "Hidden Gem": "#B45309",
    "Underrated": "#B91C1C",
}


def kpi_card(label: str, value: str, sub: str = "", positive: bool = True) -> None:
    sub_cls = "kpi-sub-pos" if positive else "kpi-sub-neg"
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="{sub_cls}">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def main() -> None:
    st.sidebar.markdown("## 🔥 Fogo & Flame Kitchen")
    st.sidebar.caption("Restaurant Operations & Financial BI Demo")

    opts = get_filter_options()
    outlet_list = ["ALL"] + [c["CasaID"] for c in opts["casas"]]
    outlet_names = {"ALL": "All 6 Outlets (Group)"} | {
        c["CasaID"]: f"{c['CasaName']} ({c['CasaID']})" for c in opts["casas"]
    }

    fy_choices = sorted({p["FiscalYear"] for p in opts["periods"]}, reverse=True)
    sel_fy = st.sidebar.selectbox("Fiscal Year", fy_choices, index=0)
    fp_choices = [p["FiscalPeriod"] for p in opts["periods"] if p["FiscalYear"] == sel_fy]
    default_fp_idx = fp_choices.index("P10") if "P10" in fp_choices else 0
    sel_fp = st.sidebar.selectbox("4-Week Fiscal Period", fp_choices, index=default_fp_idx)
    sel_casa = st.sidebar.selectbox("Restaurant Outlet", outlet_list, format_func=lambda x: outlet_names[x])

    pages = [
        "1. Outlet Scorecard",
        "2. Live Sales & Channel Mix",
        "3. Sales Forecasting & Accuracy",
        "4. Kitchen Prep Planner",
        "5. Profit & Loss (P&L)",
        "6. Inventory & Stock Control",
        "7. Menu Profit & Suppliers",
        "8. Promotions & Campaigns",
        "9. Customer Feedback & Reviews",
        "10. Data Accuracy & Audit",
    ]
    page = st.sidebar.radio("Dashboard Pages", pages)

    with st.sidebar.expander("Quick Metric Guide"):
        st.caption(
            "**Net Sales**: Revenue after discounts/refunds, excluding 6% tax and 10% dine-in service charge.\n\n"
            "**Average Order Value**: Net Sales divided by total completed orders.\n\n"
            "**Orders / Floor Staff Hour**: Completed orders per frontline crew hour (excludes salaried managers).\n\n"
            "**5-Star Rating %**: Percentage of customer surveys giving the maximum 5/5 score.\n\n"
            "**Customer Loyalty Score (NPS)**: % of delighted Promoters (9–10) minus % of unhappy Detractors (0–6)."
        )

    st.sidebar.markdown("---")
    st.sidebar.caption("Snapshot as of `10 Dec 2026, 4:00 PM`  \nAll monetary figures in Malaysian Ringgit (`RM`)")

    st.markdown(
        '<div class="companion-banner"><b>Interactive Restaurant BI Demo</b> — '
        'Explore sales, kitchen prep, 120-item inventory, staff productivity, customer reviews, and Profit &amp; Loss '
        'across 6 Malaysian outlets (simulated 2-year demonstration dataset).</div>',
        unsafe_allow_html=True,
    )

    # 1. OUTLET SCORECARD
    if page == "1. Outlet Scorecard":
        st.title(f"Outlet Executive Scorecard — {sel_fy} {sel_fp}")
        st.caption("High-level health check combining Sales, Customer Experience, and Team Productivity across all 6 outlets.")
        tab_dyn, tab_yest, tab_lw = st.tabs(["Selected Period", "Yesterday (9 Dec 2026)", "Last Full Week (WK40)"])

        with tab_dyn:
            snap = load_casa_snapshot_kpis(sel_fy, sel_fp, sel_casa)
            if snap.empty:
                st.info("No activity recorded for this selection.")
            else:
                tot_ns = float(snap["NetSalesRM"].sum())
                tot_tgt = float(snap["TargetSalesRM"].sum())
                tot_tc = int(snap["TC"].sum())
                tot_core_hrs = float(snap["CoreTeamActualHours"].sum())
                ac = tot_ns / tot_tc if tot_tc else 0.0
                tplh = tot_tc / tot_core_hrs if tot_core_hrs else 0.0
                vs_tgt = (tot_ns - tot_tgt) / tot_tgt * 100 if tot_tgt else 0.0
                hrs_diff = float(snap["HoursDiff"].sum())

                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    kpi_card("Net Sales", f"RM {tot_ns:,.0f}", f"{vs_tgt:+.1f}% vs. Sales Target", vs_tgt >= 0)
                with c2:
                    kpi_card("Average Order Value", f"RM {ac:,.2f}", f"{tot_tc:,} Orders | {snap['MemberTCPct'].mean():.1f}% Loyalty Members", True)
                with c3:
                    kpi_card("Customer Loyalty (NPS)", f"{snap['NPS'].mean():.1f}%", f"5-Star Service {snap['ServiceQualityPct'].mean():.1f}% | Food {snap['FoodQualityPct'].mean():.1f}%", snap["NPS"].mean() >= 55)
                with c4:
                    kpi_card("Orders / Floor Staff Hour", f"{tplh:.2f}", f"Schedule Hours Variance: {hrs_diff:+,.1f} hrs", hrs_diff <= 0)

                st.subheader("Outlet Performance Breakdown")
                disp_snap = snap[[
                    "CasaID", "CasaName", "OutletTier", "PatraoName", "PatraoTenureYears",
                    "NetSalesRM", "TargetSalesRM", "TC", "AverageCheckRM", "TPLH", "SPLH",
                    "LabourCostPct", "NPS", "ServiceQualityPct", "FoodQualityPct",
                ]].round(2).rename(columns={
                    "CasaID": "Code",
                    "CasaName": "Outlet",
                    "OutletTier": "Volume Tier",
                    "PatraoName": "Store Manager",
                    "PatraoTenureYears": "Manager Tenure (Yrs)",
                    "NetSalesRM": "Net Sales (RM)",
                    "TargetSalesRM": "Target Sales (RM)",
                    "TC": "Orders",
                    "AverageCheckRM": "Avg Order (RM)",
                    "TPLH": "Orders / Floor Hr",
                    "SPLH": "Sales / Total Hr (RM)",
                    "LabourCostPct": "Labour Cost %",
                    "NPS": "Loyalty Score (NPS %)",
                    "ServiceQualityPct": "5-Star Service %",
                    "FoodQualityPct": "5-Star Food %",
                })
                st.dataframe(disp_snap, use_container_width=True)

                st.subheader("Full-Time Staffing: Target vs. Actual Headcount")
                ft_df = get_ft_ideal_vs_actual(None if sel_casa == "ALL" else sel_casa)
                ft_df["Role"] = ft_df["PositionCode"].map(ROLE_LABELS).fillna(ft_df["PositionCode"])
                ft_melt = (
                    ft_df.groupby("Role", as_index=False)[["IdealFT", "ActualFT"]]
                    .sum()
                    .rename(columns={"IdealFT": "Target Full-Time Staff", "ActualFT": "Actual Full-Time Staff"})
                    .melt(id_vars="Role", var_name="Staffing", value_name="Headcount")
                )
                fig_ft = px.bar(
                    ft_melt,
                    x="Role", y="Headcount", color="Staffing", barmode="group",
                    color_discrete_map={"Target Full-Time Staff": "#1E293B", "Actual Full-Time Staff": "#0F766E"},
                    title="Full-Time Staff Headcount by Restaurant Role",
                )
                st.plotly_chart(fig_ft, use_container_width=True)

        with tab_yest:
            y_df = run_query(
                "SELECT CasaID, CasaName, OutletTier, NetSalesRM, TargetSalesRM, TC, AverageCheckRM, TPLH, HoursDiff, NPS "
                "FROM vw_casa_snapshot_daily WHERE FullDate = DATE '2026-12-09' ORDER BY NetSalesRM DESC"
            ).round(2).rename(columns={
                "CasaID": "Code", "CasaName": "Outlet", "OutletTier": "Tier",
                "NetSalesRM": "Net Sales (RM)", "TargetSalesRM": "Target Sales (RM)",
                "TC": "Orders", "AverageCheckRM": "Avg Order (RM)",
                "TPLH": "Orders / Floor Hr", "HoursDiff": "Hours Variance", "NPS": "NPS %",
            })
            st.dataframe(y_df, use_container_width=True)

        with tab_lw:
            lw_df = run_query(
                "SELECT CasaID, CasaName, OutletTier, SUM(NetSalesRM) AS NetSalesRM, SUM(TargetSalesRM) AS TargetSalesRM, "
                "SUM(TC) AS TC, SUM(TC)/NULLIF(SUM(CoreTeamActualHours),0) AS TPLH "
                "FROM vw_casa_snapshot_daily WHERE FiscalYear='FY2027' AND FiscalWeek='WK40' GROUP BY 1,2,3 ORDER BY NetSalesRM DESC"
            ).round(2).rename(columns={
                "CasaID": "Code", "CasaName": "Outlet", "OutletTier": "Tier",
                "NetSalesRM": "Net Sales (RM)", "TargetSalesRM": "Target Sales (RM)",
                "TC": "Orders", "TPLH": "Orders / Floor Hr",
            })
            st.dataframe(lw_df, use_container_width=True)

    # 2. LIVE SALES & CHANNEL MIX
    elif page == "2. Live Sales & Channel Mix":
        st.title("Sales Overview — Live Intraday Pacing & Channel Mix")
        st.caption("Track half-hourly sales against daily targets, compare Dine-In vs. Takeaway vs. Delivery, and see holiday effects.")
        t_live, t_det, t_day = st.tabs(["Live Pacing (10 Dec, 4:00 PM)", "Period Pacing by Outlet", "Hourly Trends & Holidays"])

        with t_live:
            where_c = f"AND CasaID = '{sel_casa}'" if sel_casa != "ALL" else ""
            live_df = run_query(
                f"""
                SELECT StartTime, SUM(NetSalesRM) AS LiveSalesRM, SUM(TargetSalesRM) AS TargetSalesRM,
                       SUM(HistoricalAvgSalesRM) AS HistAvgRM, SUM(TC) AS LiveTC
                FROM vw_sales_intraday_30min
                WHERE FullDate = DATE '2026-12-10' {where_c}
                GROUP BY StartTime ORDER BY StartTime
                """
            )
            tot_live = float(live_df["LiveSalesRM"].sum())
            tot_day_tgt = float(live_df["TargetSalesRM"].sum())
            ptd_tgt = float(
                run_query(
                    f"SELECT SUM(TargetSalesRM) AS p FROM vw_sales_intraday_30min WHERE FullDate = DATE '2026-12-10' AND StartTime < '16:00' {where_c}"
                )["p"].iloc[0]
            )
            live_tc = int(live_df["LiveTC"].sum())
            live_ac = tot_live / live_tc if live_tc else 78.0
            rem_rm = max(0.0, tot_day_tgt - tot_live)
            rem_tc = int(np.ceil(rem_rm / max(live_ac, 1.0)))
            pace_diff = tot_live - ptd_tgt

            c1, c2, c3 = st.columns(3)
            with c1:
                kpi_card("Sales So Far (up to 4:00 PM)", f"RM {tot_live:,.0f}", f"{'Ahead of' if pace_diff >= 0 else 'Behind'} intraday pace by RM {abs(pace_diff):,.0f}", pace_diff >= 0)
            with c2:
                kpi_card("Full-Day Sales Target", f"RM {tot_day_tgt:,.0f}", f"Remaining Needed Today: RM {rem_rm:,.0f}", True)
            with c3:
                kpi_card("Estimated Orders Needed", f"{rem_tc:,} Orders", f"At today's RM {live_ac:,.2f} average order value", True)

            fig_l = go.Figure()
            fig_l.add_bar(x=live_df["StartTime"], y=live_df["LiveSalesRM"], name="Actual Sales", marker_color="#0F766E")
            fig_l.add_scatter(x=live_df["StartTime"], y=live_df["TargetSalesRM"], name="Target Pace", line=dict(color="#D9480F", width=2.5))
            fig_l.add_scatter(x=live_df["StartTime"], y=live_df["HistAvgRM"], name="Typical Historical Day", line=dict(color="#64748B", dash="dot"))
            fig_l.update_layout(title="30-Minute Sales Pacing (10 Dec 2026)", xaxis_title="Time Slot", yaxis_title="Sales (RM)")
            st.plotly_chart(fig_l, use_container_width=True)

            ch_df = run_query(
                f"SELECT ChannelName, SUM(NetSalesRM) AS NetSalesRM, SUM(TC) AS TC FROM vw_sales_intraday_30min WHERE FullDate = DATE '2026-12-10' {where_c} GROUP BY 1"
            ).rename(columns={"ChannelName": "Dining Channel", "NetSalesRM": "Net Sales (RM)", "TC": "Orders"})
            fig_ch = px.bar(
                ch_df, x="Net Sales (RM)", y="Dining Channel", orientation="h", color="Dining Channel",
                color_discrete_sequence=["#0F766E", "#D9480F", "#1E293B"], title="Today's Sales by Channel",
            )
            st.plotly_chart(fig_ch, use_container_width=True)

        with t_det:
            det_df = run_query(
                f"""
                SELECT CasaID, CasaName,
                    SUM(CASE WHEN IsElapsedDate THEN NetSalesRM ELSE 0 END) AS ActualSalesRM,
                    SUM(CASE WHEN IsElapsedDate THEN TargetSalesRM ELSE 0 END) AS PTD_TargetRM,
                    SUM(TargetSalesRM) AS FullPeriodTargetRM,
                    GREATEST(0, SUM(TargetSalesRM) - SUM(CASE WHEN IsElapsedDate THEN NetSalesRM ELSE 0 END)) AS BalanceToGoRM
                FROM vw_casa_snapshot_daily
                WHERE FiscalYear = '{sel_fy}' AND FiscalPeriod = '{sel_fp}'
                GROUP BY 1, 2 ORDER BY ActualSalesRM DESC
                """
            )
            det_df["vs_Elapsed_Target_%"] = np.where(
                det_df["PTD_TargetRM"] > 0,
                100.0 * (det_df["ActualSalesRM"] - det_df["PTD_TargetRM"]) / det_df["PTD_TargetRM"],
                0.0,
            )
            det_df = det_df.round(2).rename(columns={
                "CasaID": "Code", "CasaName": "Outlet",
                "ActualSalesRM": "Actual Sales (RM)",
                "PTD_TargetRM": "Target to Date (RM)",
                "FullPeriodTargetRM": "Full 4-Week Target (RM)",
                "BalanceToGoRM": "Remaining to Full Target (RM)",
                "vs_Elapsed_Target_%": "Pace vs. Target to Date (%)",
            })
            st.caption("Compares sales completed so far against the target for elapsed days only, alongside the full 4-week target.")
            st.dataframe(det_df, use_container_width=True)

        with t_day:
            hol_df = run_query(
                f"""
                SELECT CASE WHEN IsPublicHoliday THEN 'Public Holiday' WHEN IsSchoolHoliday THEN 'School Holiday' ELSE 'Regular Day' END AS DayType,
                       HourLabel, AVG(NetSalesRM) AS AvgSlotSalesRM
                FROM vw_sales_intraday_30min
                WHERE FiscalYear = '{sel_fy}' AND IsElapsedDate = TRUE
                GROUP BY 1, 2, HourNum ORDER BY HourNum
                """
            ).rename(columns={"DayType": "Calendar Day Type", "HourLabel": "Hour of Day", "AvgSlotSalesRM": "Avg Sales per 30-Min Slot (RM)"})
            fig_h = px.line(hol_df, x="Hour of Day", y="Avg Sales per 30-Min Slot (RM)", color="Calendar Day Type", title="Hourly Sales Pattern: Public Holidays vs. School Holidays vs. Regular Days")
            st.plotly_chart(fig_h, use_container_width=True)

    # 3. SALES FORECASTING & ACCURACY
    elif page == "3. Sales Forecasting & Accuracy":
        st.title("Sales Forecasting & Manager Accuracy")
        st.caption("Compares automated machine-learning daily sales forecasts against Store Manager adjustments.")
        where_c = f"AND CasaID = '{sel_casa}'" if sel_casa != "ALL" else ""
        fc_df = run_query(
            f"""
            SELECT FullDate, FiscalPeriod, CasaID, ModelName, OriginalForecastRM, ManagerForecastRM,
                   TargetSalesRM, ActualNetSalesRM, AdjReason, IsSpecialDay, IsOnTimeTuesdaySubmission
            FROM vw_forecast_accuracy_fva
            WHERE FiscalYear = '{sel_fy}' AND FiscalPeriod IN ('P7','P8','P9','P10','P11') {where_c}
            ORDER BY FullDate DESC, CasaID
            """
        )
        eval_sub = fc_df[(fc_df["ActualNetSalesRM"] > 0) & (fc_df["FullDate"].astype(str) < "2026-12-10")]
        if not eval_sub.empty:
            o_wape = 100.0 * (eval_sub["ActualNetSalesRM"] - eval_sub["OriginalForecastRM"]).abs().sum() / eval_sub["ActualNetSalesRM"].sum()
            m_wape = 100.0 * (eval_sub["ActualNetSalesRM"] - eval_sub["ManagerForecastRM"]).abs().sum() / eval_sub["ActualNetSalesRM"].sum()
            fva = o_wape - m_wape
            raw_m = str(eval_sub["ModelName"].iloc[0])
            c1, c2, c3 = st.columns(3)
            with c1:
                kpi_card("Automated Model Error", f"{o_wape:.2f}%", f"Best Model: {MODEL_LABELS.get(raw_m, raw_m)}", True)
            with c2:
                kpi_card("After Manager Review Error", f"{m_wape:.2f}%", "With store-level event adjustments", True)
            with c3:
                kpi_card("Manager Accuracy Lift", f"{fva:+.2f} pp", "Positive = Manager overrides improved accuracy", fva >= 0)

        chart_p = PROJECT_ROOT / "outputs" / "charts" / "forecast_backtest_model_comparison.png"
        if chart_p.exists():
            st.image(str(chart_p), caption="Forecasting Model Comparison Across 4 Historical Test Windows (Lower Error % is Better)", width=680)
        st.subheader("Recent Daily Forecasts & Manager Adjustments")
        disp_fc = fc_df.head(200).copy()
        disp_fc["ModelName"] = disp_fc["ModelName"].map(MODEL_LABELS).fillna(disp_fc["ModelName"])
        disp_fc = disp_fc.rename(columns={
            "FullDate": "Date", "FiscalPeriod": "Period", "CasaID": "Outlet",
            "ModelName": "Forecast Model", "OriginalForecastRM": "Model Forecast (RM)",
            "ManagerForecastRM": "Manager Forecast (RM)", "TargetSalesRM": "Sales Target (RM)",
            "ActualNetSalesRM": "Actual Sales (RM)", "AdjReason": "Adjustment Reason",
            "IsSpecialDay": "Holiday / Promo Day", "IsOnTimeTuesdaySubmission": "Submitted On Time (Tue)",
        })
        st.dataframe(disp_fc, use_container_width=True)

    # 4. KITCHEN PREP PLANNER
    elif page == "4. Kitchen Prep Planner":
        st.title("Daily Kitchen Prep & Chicken Cooking Planner")
        st.caption("Adjust today's expected Lunch and Dinner sales below to calculate hourly chicken cook batches (with a 1-hour lead time) and station prep quantities.")
        c1, c2, c3 = st.columns(3)
        lunch_fc = c1.number_input("Expected Lunch Sales (RM)", min_value=500.0, max_value=50000.0, value=5800.0, step=200.0)
        dinner_fc = c2.number_input("Expected Dinner Sales (RM)", min_value=500.0, max_value=50000.0, value=6600.0, step=200.0)
        wc_upt = c3.number_input("Whole Chickens per RM 1,000 Sales", min_value=1.0, max_value=30.0, value=11.5, step=0.5)

        tot_fc = lunch_fc + dinner_fc
        st.subheader(f"Hourly Whole Chicken Cooking Schedule (Total Expected Sales: RM {tot_fc:,.0f})")
        wc_df = calculate_whole_chicken_schedule(tot_fc, wc_upt).rename(columns={
            "TimeIn": "Start Cooking At",
            "DemandHour": "Ready for Hour",
            "HourlySalesSharePct": "Share of Day Sales (%)",
            "HourlyForecastRM": "Expected Hour Sales (RM)",
            "WholeChickenUPT": "Chickens / RM 1K",
            "BirdsToCook": "Whole Chickens to Cook",
        })
        st.dataframe(wc_df, use_container_width=True)

        st.subheader("Kitchen Station Prep Quantities")
        st.caption("'Sml' indicates a small partial batch (< 0.5 batch/tray) to avoid unnecessary food waste.")
        prep_df = calculate_prep_station_sheet(tot_fc, lunch_fc / max(tot_fc, 1.0)).rename(columns={
            "PrepCode": "Code", "DisplayName": "Prep Item", "PrepStation": "Kitchen Station",
            "PrepUOM": "Unit", "ShelfLifeLabel": "Shelf Life", "MOQ": "Min Batch",
            "PrepMultiplier": "Yield Factor", "PrepMultiplierRemarks": "Notes",
            "TotalPrepQty": "Total Prep Qty",
        })
        st.dataframe(prep_df, use_container_width=True)

    # 5. PROFIT & LOSS (P&L)
    elif page == "5. Profit & Loss (P&L)":
        st.title(f"Profit & Loss Statement (P&L) — {sel_fy} {sel_fp}")
        st.caption("Shows how restaurant revenue flows down through food/supply costs, staff wages, and operating expenses to operating profit (in RM thousands).")
        pnl_df = load_pnl_waterfall(sel_fy, sel_fp, sel_casa)
        if pnl_df.empty:
            st.info("No financial ledger data available for this selection.")
        else:
            ns = float(pnl_df.loc[pnl_df["Level1Section"] == "Net Sales", "ActualRM"].sum())
            cogs = float(pnl_df.loc[pnl_df["Level1Section"] == "COGS", "ActualRM"].sum())
            oi = float(pnl_df.loc[pnl_df["Level1Section"] == "Other Income", "ActualRM"].sum())
            lab = float(pnl_df.loc[pnl_df["Level1Section"] == "Restaurant Labour", "ActualRM"].sum())
            opex = float(pnl_df.loc[pnl_df["Level1Section"] == "Other OPEX", "ActualRM"].sum())
            gp_wo = ns - cogs
            gp_w = gp_wo + oi
            ebitda = gp_w - lab - opex

            ns_bud = float(pnl_df.loc[pnl_df["Level1Section"] == "Net Sales", "BudgetRM"].sum())
            cogs_bud = float(pnl_df.loc[pnl_df["Level1Section"] == "COGS", "BudgetRM"].sum())
            gp_wo_var = gp_wo - (ns_bud - cogs_bud)

            c1, c2, c3, c4 = st.columns(4)
            with c1:
                kpi_card("Net Sales", f"RM {ns/1000:,.1f}K", f"vs. Budget: {(ns-ns_bud)/1000:+,.1f}K", ns >= ns_bud)
            with c2:
                kpi_card("Gross Profit (Excl. Service Charge)", f"RM {gp_wo/1000:,.1f}K", f"vs. Budget: {gp_wo_var/1000:+,.1f}K (+ = Better)", gp_wo_var >= 0)
            with c3:
                kpi_card("Gross Profit (Incl. Service Charge)", f"RM {gp_w/1000:,.1f}K", f"Gross Margin: {100*gp_w/max(ns,1):.1f}%", True)
            with c4:
                kpi_card("Operating Profit (EBITDA)", f"RM {ebitda/1000:,.1f}K", f"Profit Margin: {100*ebitda/max(ns,1):.1f}%", ebitda >= 0)

            col_tbl, col_com = st.columns([2, 1])
            with col_tbl:
                disp = pnl_df.copy()
                for c in ("ActualRM", "BudgetRM", "PriorYearRM", "FavVarRM"):
                    disp[c] = (disp[c] / 1000.0).round(2)
                disp["% of Sales"] = (100.0 * pnl_df["ActualRM"] / max(ns, 1.0)).round(1)
                st.dataframe(
                    disp[["GLAccountCode", "Level1Section", "Level2Group", "Level3LineItem", "ActualRM", "% of Sales", "BudgetRM", "FavVarRM", "PriorYearRM"]].rename(
                        columns={
                            "GLAccountCode": "Account",
                            "Level1Section": "P&L Section",
                            "Level2Group": "Category",
                            "Level3LineItem": "Line Item",
                            "ActualRM": "Actual (RM 'K)",
                            "BudgetRM": "Budget (RM 'K)",
                            "FavVarRM": "vs. Budget (+ = Better)",
                            "PriorYearRM": "Last Year (RM 'K)",
                        }
                    ),
                    use_container_width=True,
                    height=540,
                )
            with col_com:
                st.subheader("Automated Performance Notes")
                comms = generate_pnl_commentaries(sel_fy, sel_fp, None if sel_casa == "ALL" else sel_casa)
                for k, txt in comms.items():
                    st.markdown(f'<div class="comment-card"><b>{k}</b><br>{txt}</div>', unsafe_allow_html=True)

    # 6. INVENTORY & STOCK CONTROL
    elif page == "6. Inventory & Stock Control":
        st.title(f"Inventory Tracking & Full 120-Item Catalog — {sel_fy} {sel_fp}")
        st.caption("Monitors food, drinks, packaging, cleaning supplies, and uniforms from delivery to physical stocktake.")
        t_det, t_mst = st.tabs(["Stock Movement & Waste", "Full 120-Item Catalog"])
        with t_det:
            unit_mode = st.radio("View Values In", ["Cost (RM)", "Quantity"], horizontal=True)
            where_c = f"AND CasaID = '{sel_casa}'" if sel_casa != "ALL" else ""
            inv_df = run_query(
                f"""
                SELECT SKU_ID, SKU_Name, H1_Category, H2_GroupName, RecipeUOM,
                       SUM(OpeningQty) AS OpeningQty, SUM(ReceiveQty) AS ReceiveQty,
                       SUM(TheoreticalUsageQty) AS UsageQty, SUM(WasteQty) AS WasteQty,
                       SUM(SysClosingQty) AS SysClosingQty, SUM(ActualClosingQty) AS ActualClosingQty,
                       SUM(OpeningCostRM) AS OpeningCostRM, SUM(ReceiveCostRM) AS ReceiveCostRM,
                       SUM(TheoreticalUsageCostRM) AS UsageCostRM, SUM(WasteCostRM) AS WasteCostRM,
                       SUM(ActualClosingCostRM) AS ActualClosingCostRM,
                       SUM(TotalVarianceCostRM) AS TotalVarianceCostRM,
                       AVG(ShrinkagePctOfNetSales) AS ShrinkagePct
                FROM vw_inventory_period_reconciliation
                WHERE FiscalYear = '{sel_fy}' AND FiscalPeriod = '{sel_fp}' {where_c}
                GROUP BY 1, 2, 3, 4, 5
                ORDER BY TotalVarianceCostRM ASC
                """
            )
            top_shk = inv_df.head(10).sort_values("TotalVarianceCostRM").rename(columns={
                "TotalVarianceCostRM": "Unexplained Loss + Waste (RM)",
                "SKU_Name": "Item Name",
                "H1_Category": "Department",
            })
            fig_s = px.bar(
                top_shk, x="Unexplained Loss + Waste (RM)", y="Item Name", orientation="h",
                color="Department", title="Top 10 Stock Loss & Waste Cost Drivers (RM)",
            )
            st.plotly_chart(fig_s, use_container_width=True)

            if unit_mode == "Cost (RM)":
                disp_inv = inv_df[["SKU_ID", "SKU_Name", "H1_Category", "H2_GroupName", "RecipeUOM", "OpeningCostRM", "ReceiveCostRM", "UsageCostRM", "WasteCostRM", "ActualClosingCostRM", "TotalVarianceCostRM"]].round(2).rename(columns={
                    "SKU_ID": "Item Code", "SKU_Name": "Item Name", "H1_Category": "Department", "H2_GroupName": "Sub-Category",
                    "RecipeUOM": "Unit", "OpeningCostRM": "Opening Stock (RM)", "ReceiveCostRM": "Deliveries (RM)",
                    "UsageCostRM": "Expected Usage (RM)", "WasteCostRM": "Recorded Waste (RM)",
                    "ActualClosingCostRM": "Physical Count (RM)", "TotalVarianceCostRM": "Total Loss / Variance (RM)",
                })
            else:
                disp_inv = inv_df[["SKU_ID", "SKU_Name", "H1_Category", "H2_GroupName", "RecipeUOM", "OpeningQty", "ReceiveQty", "UsageQty", "WasteQty", "SysClosingQty", "ActualClosingQty"]].round(2).rename(columns={
                    "SKU_ID": "Item Code", "SKU_Name": "Item Name", "H1_Category": "Department", "H2_GroupName": "Sub-Category",
                    "RecipeUOM": "Unit", "OpeningQty": "Opening Qty", "ReceiveQty": "Deliveries Qty",
                    "UsageQty": "Expected Usage Qty", "WasteQty": "Recorded Waste Qty",
                    "SysClosingQty": "Expected Closing Qty", "ActualClosingQty": "Physical Count Qty",
                })
            st.dataframe(disp_inv, use_container_width=True)

        with t_mst:
            mst_df = run_query(
                "SELECT SKU_ID, SKU_Name, H1_Category, H2_GroupName, H3_ConsolidatedName, PurchaseUOM, RecipeUOM, "
                "PackToRecipeFactor, StandardCostPerRecipeUOM, CountType, ShelfLifeDays, HalalCertified, PrimarySupplierID "
                "FROM DimInventoryItem ORDER BY SKU_ID"
            )
            cat_counts = mst_df.groupby(["H1_Category", "H2_GroupName"], as_index=False)["SKU_ID"].count().rename(columns={
                "H1_Category": "Department", "H2_GroupName": "Category Group", "SKU_ID": "Number of Items",
            })
            st.caption(f"{len(mst_df)} unique stock items across {len(cat_counts)} operational categories (with separate branch-level pricing).")
            st.dataframe(cat_counts, use_container_width=True)
            st.dataframe(mst_df.rename(columns={
                "SKU_ID": "Item Code", "SKU_Name": "Item Name", "H1_Category": "Department",
                "H2_GroupName": "Category Group", "H3_ConsolidatedName": "Item Family",
                "PurchaseUOM": "Order Unit", "RecipeUOM": "Kitchen Unit",
                "PackToRecipeFactor": "Units per Pack", "StandardCostPerRecipeUOM": "Std Cost / Unit (RM)",
                "CountType": "Count Frequency", "ShelfLifeDays": "Shelf Life (Days)",
                "HalalCertified": "Halal Certified", "PrimarySupplierID": "Supplier Code",
            }), use_container_width=True)

    # 7. MENU PROFIT & SUPPLIERS
    elif page == "7. Menu Profit & Suppliers":
        st.title("Menu Profitability, Food Cost & Supplier Performance")
        st.caption("Identifies which dishes drive both sales volume and profit, compares ideal vs. actual food cost, and scores supplier reliability.")
        c1, c2 = st.columns(2)
        with c1:
            fc_var = get_food_cost_variance(sel_fy)
            fc_p = fc_var[fc_var["FiscalPeriod"] == sel_fp] if not fc_var.empty else fc_var
            fc_melt = fc_p.rename(columns={
                "TheoreticalFoodCostPct": "Ideal Recipe Cost %",
                "ActualFoodCostPct": "Actual Kitchen Cost %",
            }).melt(id_vars="CasaID", value_vars=["Ideal Recipe Cost %", "Actual Kitchen Cost %"], var_name="Cost Basis", value_name="Food Cost % of Sales")
            fig_fc = px.bar(
                fc_melt, x="CasaID", y="Food Cost % of Sales", color="Cost Basis", barmode="group",
                color_discrete_map={"Ideal Recipe Cost %": "#0F766E", "Actual Kitchen Cost %": "#D9480F"},
                title=f"Ideal Recipe vs. Actual Food Cost % ({sel_fy} {sel_fp})",
            )
            fig_fc.update_layout(xaxis_title="Outlet")
            st.plotly_chart(fig_fc, use_container_width=True)
        with c2:
            me = compute_menu_engineering(sel_fy)
            fig_me = px.scatter(
                me, x="UnitsSold", y="StandardMarginRM", color="MenuQuadrant", hover_name="MenuItemName",
                size="TotalNetSalesRM", color_discrete_map=MENU_QUADRANT_COLORS,
                labels={
                    "UnitsSold": "Total Portions Sold",
                    "StandardMarginRM": "Profit per Dish (RM)",
                    "MenuQuadrant": "Menu Performance Group",
                    "TotalNetSalesRM": "Total Sales (RM)",
                },
                title=f"Menu Profitability vs. Popularity Matrix ({sel_fy})",
            )
            st.plotly_chart(fig_me, use_container_width=True)
            st.caption("Flagship = High Sales & High Profit | Traffic Driver = High Sales, Lower Profit | Hidden Gem = Lower Sales, High Profit | Underrated = Lower Sales & Lower Profit")

        sup_df = run_query(
            f"""
            SELECT SupplierID, SupplierName, SupplierCategory,
                   SUM(TotalPOs) AS TotalPOs, SUM(TotalReceivedRM) AS ReceivedRM,
                   SUM(TotalPPV_RM) AS PPV_RM, AVG(AvgLeadTimeDays) AS AvgLeadDays,
                   AVG(OTIF_Pct) AS OTIF_Pct
            FROM vw_supplier_scorecard
            WHERE FiscalYear = '{sel_fy}' AND FiscalPeriod = '{sel_fp}'
            GROUP BY 1, 2, 3 ORDER BY ReceivedRM DESC
            """
        ).round(2).rename(columns={
            "SupplierID": "Code", "SupplierName": "Supplier Name", "SupplierCategory": "Category",
            "TotalPOs": "Purchase Orders", "ReceivedRM": "Deliveries Value (RM)",
            "PPV_RM": "Price Variance vs. Contract (RM)", "AvgLeadDays": "Avg Delivery Days",
            "OTIF_Pct": "On-Time & Complete %",
        })
        st.subheader("Supplier Reliability & Price Variance Scorecard")
        st.dataframe(sup_df, use_container_width=True)

    # 8. PROMOTIONS & CAMPAIGNS
    elif page == "8. Promotions & Campaigns":
        st.title(f"Promotions & Marketing Campaigns — {sel_fy} {sel_fp}")
        st.caption("Tracks how promotional combos and app deals perform against unit and sales targets.")
        where_c = f"AND CasaID = '{sel_casa}'" if sel_casa != "ALL" else ""
        cmp_df = run_query(
            f"""
            SELECT CampaignID, CampaignName, SubCampaignName, IsSpecificCasa,
                   SUM(TargetQty) AS TargetQty, SUM(ActualQty) AS ActualQty,
                   SUM(ActualAmtRM) AS ActualAmtRM, AVG(TargetUPT) AS TargetUPT,
                   AVG(ActualUPT) AS ActualUPT
            FROM vw_campaign_performance
            WHERE FiscalYear = '{sel_fy}' AND FiscalPeriod = '{sel_fp}' {where_c}
            GROUP BY 1, 2, 3, 4 ORDER BY ActualAmtRM DESC
            """
        )
        if cmp_df.empty:
            st.info("No campaign activity recorded for this selection.")
        else:
            cmp_df["vsTargetPct"] = (100.0 * (cmp_df["ActualQty"] - cmp_df["TargetQty"]) / cmp_df["TargetQty"].replace(0, np.nan)).fillna(0.0)
            disp_cmp = cmp_df.round(2).rename(columns={
                "CampaignID": "Code", "CampaignName": "Campaign", "SubCampaignName": "Offer Name",
                "IsSpecificCasa": "Selected Outlets Only", "TargetQty": "Target Units",
                "ActualQty": "Actual Units Sold", "ActualAmtRM": "Promo Revenue (RM)",
                "TargetUPT": "Target Units / RM 1K", "ActualUPT": "Actual Units / RM 1K",
                "vsTargetPct": "vs. Target (%)",
            })
            st.dataframe(disp_cmp, use_container_width=True)

    # 9. CUSTOMER FEEDBACK & REVIEWS
    elif page == "9. Customer Feedback & Reviews":
        st.title("Customer Experience, Ratings & Reviews")
        st.caption("Monitors guest satisfaction, 5-star food & service consistency, and what guests say in their own words.")
        voc = get_voc_casa_summary(sel_fy)
        if not voc.empty:
            tot_r = int(voc["TotalResponses"].sum())
            prom = int(voc["Promoters"].sum())
            detr = int(voc["Detractors"].sum())
            nps = 100.0 * (prom - detr) / max(tot_r, 1)
            needed = int(voc["PromotersNeededFor60NPS"].sum())
            c1, c2, c3 = st.columns(3)
            with c1:
                kpi_card("Customer Loyalty Score (NPS)", f"{nps:.1f}%", "Company Target: 60.0%", nps >= 60.0)
            with c2:
                kpi_card("Target Tracker", f"{needed:,} Happy Guests Needed" if nps < 60 else "On Target!", "Additional 9–10 ratings needed to hit 60% NPS", nps >= 60)
            with c3:
                kpi_card("Complaints / 1,000 Guests", f"{voc['ComplaintsPer1000Covers'].mean():.2f}", "Measured per 1,000 dining & takeaway guests", True)

            disp_voc = voc.round(2).rename(columns={
                "CasaID": "Code", "CasaName": "Outlet", "OutletTier": "Tier",
                "TotalResponses": "Surveys", "Promoters": "Promoters (9–10)",
                "Passives": "Passives (7–8)", "Detractors": "Detractors (0–6)",
                "Compliments": "Compliments", "Complaints": "Complaints",
                "GuestCovers": "Total Guests Served", "NPS": "Loyalty Score (NPS %)",
                "ComplaintsPer1000Covers": "Complaints / 1,000 Guests",
                "PromotersNeededFor60NPS": "Promoters Needed for 60%",
            })
            st.dataframe(disp_voc, use_container_width=True)

        fb_verbatims = run_query(
            f"""
            SELECT f.FeedbackID, d.FullDate, f.CasaID, t.ComplaintCategory, t.FoodType,
                   f.Source, f.NPS_Score, f.ServiceRating, f.FoodRating, f.FeedbackSentiment, f.CommentText
            FROM FactCustomerFeedback f
            JOIN DimDate d ON f.DateKey = d.DateKey
            JOIN DimFeedbackTaxonomy t ON f.FeedbackCategoryID = t.FeedbackCategoryID
            WHERE d.FiscalYear = '{sel_fy}'
            ORDER BY d.FullDate DESC LIMIT 100
            """
        ).rename(columns={
            "FeedbackID": "Review ID", "FullDate": "Date", "CasaID": "Outlet",
            "ComplaintCategory": "Topic", "FoodType": "Menu Area",
            "Source": "Channel", "NPS_Score": "Recommend (0–10)",
            "ServiceRating": "Service (1–5)", "FoodRating": "Food (1–5)",
            "FeedbackSentiment": "Type", "CommentText": "Guest Comment",
        })
        st.subheader("Recent Guest Comments")
        st.dataframe(fb_verbatims, use_container_width=True)

    # 10. DATA ACCURACY & AUDIT
    else:
        st.title("Data Accuracy & Financial Reconciliation Audit")
        st.caption("Automated checks proving that POS tills, warehouse stocktakes, payroll, and Profit & Loss accounts agree with zero unexplained gaps.")
        gov = load_governance_artifacts()
        recon_df = run_query((PROJECT_ROOT / "database" / "queries" / "reconciliation_checks.sql").read_text(encoding="utf-8"))
        check_labels = {
            "POS_TO_PNL_NET_SALES": "POS Till Sales vs. P&L Net Sales",
            "POS_TO_PNL_SERVICE_CHARGE": "Dine-In Service Charge vs. P&L Other Income",
            "INVENTORY_CONTINUITY_EQ": "Opening + Deliveries - Usage - Waste = Expected Closing",
            "GRN_TO_INVENTORY_RECEIVE": "Supplier Deliveries (GRN) vs. Stock Received",
            "LABOUR_TO_PNL_COST": "Staff Timesheet Cost vs. P&L Labour Expense",
            "PNL_COGS_SANITY_PCT": "Food & Supply Cost % Within Expected Range",
        }
        recon_df["check_name"] = recon_df["check_name"].map(check_labels).fillna(recon_df["check_name"])
        recon_df = recon_df.rename(columns={
            "check_name": "Audit Check", "expected_val": "Expected Value",
            "actual_val": "Actual Value", "abs_diff": "Difference", "status": "Result",
        })
        st.subheader("Automated Cross-System Tie-Outs")
        st.dataframe(recon_df, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Table Completeness Scorecard")
            st.dataframe(gov["dq_df"], use_container_width=True)
        with c2:
            st.subheader("Flagged Operational Exceptions & Quarantined Rows")
            st.dataframe(gov["exc_df"], use_container_width=True)


if __name__ == "__main__":
    main()

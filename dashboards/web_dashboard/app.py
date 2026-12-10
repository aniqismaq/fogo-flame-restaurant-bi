"""Fogo & Flame Kitchen BI Platform — Companion & QA Web Dashboard (Streamlit)."""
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
from python.analytics.labour_analytics import get_ft_ideal_vs_actual, get_tplh_tier_benchmark
from python.analytics.pnl_commentary_engine import generate_pnl_commentaries
from python.analytics.production_planner import calculate_prep_station_sheet, calculate_whole_chicken_schedule
from python.analytics.recipe_costing import compute_menu_engineering, get_food_cost_variance
from python.analytics.voc_analytics import get_voc_casa_summary

st.set_page_config(
    page_title="Fogo & Flame Kitchen BI Companion",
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
            padding: 8px 14px;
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


def kpi_card(label: str, value: str, sub: str = "", positive: bool = True) -> None:
    sub_cls = "kpi-sub-pos" if positive else "kpi-sub-neg"
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="{sub_cls}">{sub}</div></div>',
        unsafe_allow_html=True,
    )


def main() -> None:
    st.sidebar.markdown("## 🔥 Fogo & Flame BI")
    st.sidebar.caption("Interactive Companion & QA Layer over DuckDB Warehouse")

    opts = get_filter_options()
    casa_list = ["ALL"] + [c["CasaID"] for c in opts["casas"]]
    casa_names = {"ALL": "All 6 Casas (Group)"} | {c["CasaID"]: f"{c['CasaID']} — {c['CasaName']}" for c in opts["casas"]}

    fy_choices = sorted({p["FiscalYear"] for p in opts["periods"]}, reverse=True)
    sel_fy = st.sidebar.selectbox("Fiscal Year", fy_choices, index=0)
    fp_choices = [p["FiscalPeriod"] for p in opts["periods"] if p["FiscalYear"] == sel_fy]
    default_fp_idx = fp_choices.index("P10") if "P10" in fp_choices else 0
    sel_fp = st.sidebar.selectbox("Fiscal Period", fp_choices, index=default_fp_idx)
    sel_casa = st.sidebar.selectbox("Casa (Branch)", casa_list, format_func=lambda x: casa_names[x])

    pages = [
        "1. Casa Snapshot",
        "2. Sales Overview & Live Insights",
        "3. Sales Forecast & FVA",
        "4. Production Planning Guide",
        "5. Management P&L",
        "6. Inventory & Master (120 SKUs)",
        "7. Recipe Costing & Purchasing",
        "8. Campaign Tracker",
        "9. HWI4Y Customer VoC",
        "10. Data Quality & Reconciliation",
    ]
    page = st.sidebar.radio("Navigation", pages)
    st.sidebar.markdown("---")
    st.sidebar.caption("As-of: `2026-12-10 16:00` (`FY2027 P11`)  \n`*Core Team only` | `**Rating 5 only` | `Units in 'K`")

    st.markdown(
        '<div class="companion-banner"><b>Interactive Companion & QA Verification Layer</b> — '
        'Mirrors the 10-module Power BI enterprise model directly from <code>database/fogo_flame_bi.duckdb</code>. '
        'All figures are synthetic demonstration data.</div>',
        unsafe_allow_html=True,
    )

    # 1. CASA SNAPSHOT
    if page == "1. Casa Snapshot":
        st.title(f"Casa Executive Scorecard — {sel_fy} {sel_fp}")
        tab_dyn, tab_yest, tab_lw = st.tabs(["Dynamic Period", "Yesterday (2026-12-09)", "Last Week (WK40)"])

        with tab_dyn:
            snap = load_casa_snapshot_kpis(sel_fy, sel_fp, sel_casa)
            if snap.empty:
                st.info("No Activity for selection.")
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
                    kpi_card("Commercial: Net Sales", f"RM {tot_ns:,.0f}", f"{vs_tgt:+.1f}% vs Target", vs_tgt >= 0)
                with c2:
                    kpi_card("Commercial: AC / TC", f"RM {ac:,.2f}", f"{tot_tc:,} TC | {snap['MemberTCPct'].mean():.1f}% Loyalty", True)
                with c3:
                    kpi_card("Brand: Avg NPS", f"{snap['NPS'].mean():.1f}%", f"Svc {snap['ServiceQualityPct'].mean():.1f}%** | Food {snap['FoodQualityPct'].mean():.1f}%**", snap['NPS'].mean() >= 55)
                with c4:
                    kpi_card("People: TPLH (*Core Team only)", f"{tplh:.2f}", f"Hours Diff: {hrs_diff:+,.1f} hrs", hrs_diff <= 0)

                st.subheader("Branch Scorecard & Tier Benchmarking")
                st.dataframe(
                    snap[[
                        "CasaID", "CasaName", "OutletTier", "PatraoName", "PatraoTenureYears",
                        "NetSalesRM", "TargetSalesRM", "TC", "AverageCheckRM", "TPLH", "SPLH",
                        "LabourCostPct", "NPS", "ServiceQualityPct", "FoodQualityPct"
                    ]].round(2),
                    use_container_width=True,
                )

                st.subheader("FT Ideal vs. Actual Headcount")
                ft_df = get_ft_ideal_vs_actual(None if sel_casa == "ALL" else sel_casa)
                fig_ft = px.bar(
                    ft_df.groupby("PositionCode", as_index=False)[["IdealFT", "ActualFT"]].sum().melt(id_vars="PositionCode"),
                    x="PositionCode", y="value", color="variable", barmode="group",
                    color_discrete_map={"IdealFT": "#1E293B", "ActualFT": "#0F766E"},
                    title="Full-Time Staffing: Ideal vs. Actual by Role",
                )
                st.plotly_chart(fig_ft, use_container_width=True)

        with tab_yest:
            y_df = run_query(
                "SELECT CasaID, CasaName, OutletTier, NetSalesRM, TargetSalesRM, TC, AverageCheckRM, TPLH, HoursDiff, NPS FROM vw_casa_snapshot_daily WHERE FullDate = DATE '2026-12-09' ORDER BY NetSalesRM DESC"
            )
            st.dataframe(y_df.round(2), use_container_width=True)

        with tab_lw:
            lw_df = run_query(
                "SELECT CasaID, CasaName, OutletTier, SUM(NetSalesRM) AS NetSalesRM, SUM(TargetSalesRM) AS TargetSalesRM, SUM(TC) AS TC, SUM(TC)/NULLIF(SUM(CoreTeamActualHours),0) AS TPLH FROM vw_casa_snapshot_daily WHERE FiscalYear='FY2027' AND FiscalWeek='WK40' GROUP BY 1,2,3 ORDER BY NetSalesRM DESC"
            )
            st.dataframe(lw_df.round(2), use_container_width=True)

    # 2. SALES OVERVIEW
    elif page == "2. Sales Overview & Live Insights":
        st.title("Sales Overview — Intraday Pacing & Channel Mix")
        t_live, t_det, t_day = st.tabs(["Live Insights (2026-12-10 16:00)", "Casa Detailed (PTD vs Full)", "Daypart & Malaysian Calendar"])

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
                kpi_card("Live Sales (thru 16:00)", f"RM {tot_live:,.0f}", f"{'Ahead' if pace_diff >= 0 else 'Behind'} PTD pace by RM {abs(pace_diff):,.0f}", pace_diff >= 0)
            with c2:
                kpi_card("Full-Day Target", f"RM {tot_day_tgt:,.0f}", f"Balance to Go: RM {rem_rm:,.0f}", True)
            with c3:
                kpi_card("Prescriptive Coaching", f"{rem_tc:,} TC Needed", f"At Live AC RM {live_ac:,.2f} to hit full-day target", True)

            fig_l = go.Figure()
            fig_l.add_bar(x=live_df["StartTime"], y=live_df["LiveSalesRM"], name="Live Sales", marker_color="#0F766E")
            fig_l.add_scatter(x=live_df["StartTime"], y=live_df["TargetSalesRM"], name="30-Min Target", line=dict(color="#D9480F", width=2.5))
            fig_l.add_scatter(x=live_df["StartTime"], y=live_df["HistAvgRM"], name="Historical Avg", line=dict(color="#64748B", dash="dot"))
            fig_l.update_layout(title="30-Minute Intraday Sales Pacing (2026-12-10)", xaxis_title="Slot", yaxis_title="RM")
            st.plotly_chart(fig_l, use_container_width=True)

            ch_df = run_query(
                f"SELECT ChannelName, SUM(NetSalesRM) AS NetSalesRM, SUM(TC) AS TC FROM vw_sales_intraday_30min WHERE FullDate = DATE '2026-12-10' {where_c} GROUP BY 1"
            )
            fig_ch = px.bar(ch_df, x="NetSalesRM", y="ChannelName", orientation="h", color="ChannelName",
                            color_discrete_sequence=["#0F766E", "#D9480F", "#1E293B"], title="Channel Mix (Live Today)")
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
            det_df["vs_PTD_Target_%"] = np.where(det_df["PTD_TargetRM"] > 0, 100.0 * (det_df["ActualSalesRM"] - det_df["PTD_TargetRM"]) / det_df["PTD_TargetRM"], 0.0)
            st.caption("IMP-03 Fix: Displays both PTD Target (elapsed dates only) and Full Period Target + Balance to Go.")
            st.dataframe(det_df.round(2), use_container_width=True)

        with t_day:
            hol_df = run_query(
                f"""
                SELECT CASE WHEN IsPublicHoliday THEN 'Public Holiday' WHEN IsSchoolHoliday THEN 'School Holiday' ELSE 'Regular Day' END AS DayType,
                       HourLabel, AVG(NetSalesRM) AS AvgSlotSalesRM
                FROM vw_sales_intraday_30min
                WHERE FiscalYear = '{sel_fy}' AND IsElapsedDate = TRUE
                GROUP BY 1, 2, HourNum ORDER BY HourNum
                """
            )
            fig_h = px.line(hol_df, x="HourLabel", y="AvgSlotSalesRM", color="DayType", title="Hourly Sales Profile by Malaysian Calendar Day Type")
            st.plotly_chart(fig_h, use_container_width=True)

    # 3. SALES FORECAST & FVA
    elif page == "3. Sales Forecast & FVA":
        st.title("Sales Forecast & Forecast Value Added (FVA)")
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
            c1, c2, c3 = st.columns(3)
            with c1:
                kpi_card("Winning ML Model WAPE", f"{o_wape:.2f}%", f"Model: {eval_sub['ModelName'].iloc[0]}", True)
            with c2:
                kpi_card("Manager Override WAPE", f"{m_wape:.2f}%", "After SmartOps Patrao review", True)
            with c3:
                kpi_card("Forecast Value Added (FVA)", f"{fva:+.2f} pp", "Positive = Manager improved accuracy", fva >= 0)

        chart_p = PROJECT_ROOT / "outputs" / "charts" / "forecast_backtest_model_comparison.png"
        if chart_p.exists():
            st.image(str(chart_p), caption="4-Fold Rolling-Origin Out-of-Sample CV Benchmark", width=680)
        st.subheader("Daily Forecast & Override Log")
        st.dataframe(fc_df.head(200), use_container_width=True)

    # 4. PRODUCTION PLANNING
    elif page == "4. Production Planning Guide":
        st.title("Kitchen Production Planning Guide & Item Mapping")
        c1, c2, c3 = st.columns(3)
        lunch_fc = c1.number_input("Lunch Sales Forecast (RM)", min_value=500.0, max_value=50000.0, value=5800.0, step=200.0)
        dinner_fc = c2.number_input("Dinner Sales Forecast (RM)", min_value=500.0, max_value=50000.0, value=6600.0, step=200.0)
        wc_upt = c3.number_input("Whole Chicken UPT", min_value=1.0, max_value=30.0, value=11.5, step=0.5)

        tot_fc = lunch_fc + dinner_fc
        st.subheader(f"Hourly Whole Chicken Cook Schedule (Total Forecast: RM {tot_fc:,.0f} | 1-Hour Lead Time)")
        wc_df = calculate_whole_chicken_schedule(tot_fc, wc_upt)
        st.dataframe(wc_df, use_container_width=True)

        st.subheader("4-Station Prep Matrix (IMP-06 Unique DisplayNames & 'Sml' Threshold)")
        prep_df = calculate_prep_station_sheet(tot_fc, lunch_fc / max(tot_fc, 1.0))
        st.dataframe(prep_df, use_container_width=True)

    # 5. MANAGEMENT P&L
    elif page == "5. Management P&L":
        st.title(f"Management P&L — {sel_fy} {sel_fp} (Units in 'K)")
        pnl_df = load_pnl_waterfall(sel_fy, sel_fp, sel_casa)
        if pnl_df.empty:
            st.info("No P&L data available for selection.")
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
                kpi_card("Net Sales", f"RM {ns/1000:,.1f}K", f"vs Bud: {(ns-ns_bud)/1000:+,.1f}K", ns >= ns_bud)
            with c2:
                kpi_card("GP without Service Charge", f"RM {gp_wo/1000:,.1f}K", f"vs Bud: {gp_wo_var/1000:+,.1f}K (IMP-01)", gp_wo_var >= 0)
            with c3:
                kpi_card("GP with Service Charge", f"RM {gp_w/1000:,.1f}K", f"Margin: {100*gp_w/max(ns,1):.1f}%", True)
            with c4:
                kpi_card("EBITDA (Before LTIP & FOREX)", f"RM {ebitda/1000:,.1f}K", f"EBITDA %: {100*ebitda/max(ns,1):.1f}%", ebitda >= 0)

            col_tbl, col_com = st.columns([2, 1])
            with col_tbl:
                disp = pnl_df.copy()
                for c in ("ActualRM", "BudgetRM", "PriorYearRM", "FavVarRM"):
                    disp[c] = (disp[c] / 1000.0).round(2)
                disp["% Net Sales"] = (100.0 * pnl_df["ActualRM"] / max(ns, 1.0)).round(1)
                st.dataframe(
                    disp[["GLAccountCode", "Level1Section", "Level2Group", "Level3LineItem", "ActualRM", "% Net Sales", "BudgetRM", "FavVarRM", "PriorYearRM"]].rename(
                        columns={"ActualRM": "Actual ('K)", "BudgetRM": "Budget ('K)", "FavVarRM": "Fav Var ('K)", "PriorYearRM": "Prior Yr ('K)"}
                    ),
                    use_container_width=True,
                    height=540,
                )
            with col_com:
                st.subheader("5 Dynamic vs. Budget Commentaries")
                comms = generate_pnl_commentaries(sel_fy, sel_fp, None if sel_casa == "ALL" else sel_casa)
                for k, txt in comms.items():
                    st.markdown(f'<div class="comment-card"><b>{k}</b><br>{txt}</div>', unsafe_allow_html=True)

    # 6. INVENTORY & MASTER
    elif page == "6. Inventory & Master (120 SKUs)":
        st.title(f"Inventory Detailed & 120-SKU Master — {sel_fy} {sel_fp}")
        t_det, t_mst = st.tabs(["Inventory Detailed & Shrinkage", "120-SKU Master & Branch Cost"])
        with t_det:
            unit_mode = st.radio("Display Unit", ["Cost (RM)", "Quantity"], horizontal=True)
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
            top_shk = inv_df.head(10).sort_values("TotalVarianceCostRM")
            fig_s = px.bar(top_shk, x="TotalVarianceCostRM", y="SKU_Name", orientation="h",
                           color="H1_Category", title="Top 10 Inventory Total Variance / Shrinkage Cost Drivers (RM)")
            st.plotly_chart(fig_s, use_container_width=True)
            cols = ["SKU_ID", "SKU_Name", "H1_Category", "H2_GroupName", "RecipeUOM"]
            cols += ["OpeningCostRM", "ReceiveCostRM", "UsageCostRM", "WasteCostRM", "ActualClosingCostRM", "TotalVarianceCostRM"] if unit_mode == "Cost (RM)" else ["OpeningQty", "ReceiveQty", "UsageQty", "WasteQty", "SysClosingQty", "ActualClosingQty"]
            st.dataframe(inv_df[cols].round(2), use_container_width=True)

        with t_mst:
            mst_df = run_query("SELECT SKU_ID, SKU_Name, H1_Category, H2_GroupName, H3_ConsolidatedName, PurchaseUOM, RecipeUOM, PackToRecipeFactor, StandardCostPerRecipeUOM, CountType, ShelfLifeDays, HalalCertified, PrimarySupplierID FROM DimInventoryItem ORDER BY SKU_ID")
            cat_counts = mst_df.groupby(["H1_Category", "H2_GroupName"], as_index=False)["SKU_ID"].count().rename(columns={"SKU_ID": "SKU_Count"})
            st.caption(f"Total Active Restaurant SKUs: {len(mst_df)} across {len(cat_counts)} sub-categories (IMP-05 normalized).")
            st.dataframe(cat_counts, use_container_width=True)
            st.dataframe(mst_df, use_container_width=True)

    # 7. RECIPE & PURCHASING
    elif page == "7. Recipe Costing & Purchasing":
        st.title("Recipe Costing, Menu Engineering & Supplier Scorecard")
        c1, c2 = st.columns(2)
        with c1:
            fc_var = get_food_cost_variance(sel_fy)
            fc_p = fc_var[fc_var["FiscalPeriod"] == sel_fp] if not fc_var.empty else fc_var
            fig_fc = px.bar(fc_p.melt(id_vars="CasaID", value_vars=["TheoreticalFoodCostPct", "ActualFoodCostPct"]),
                            x="CasaID", y="value", color="variable", barmode="group",
                            color_discrete_map={"TheoreticalFoodCostPct": "#0F766E", "ActualFoodCostPct": "#D9480F"},
                            title=f"Theoretical vs. Actual Food Cost % ({sel_fy} {sel_fp})")
            st.plotly_chart(fig_fc, use_container_width=True)
        with c2:
            me = compute_menu_engineering(sel_fy)
            fig_me = px.scatter(me, x="UnitsSold", y="StandardMarginRM", color="MenuQuadrant", hover_name="MenuItemName",
                                size="TotalNetSalesRM", title=f"Menu Engineering Matrix ({sel_fy})")
            st.plotly_chart(fig_me, use_container_width=True)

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
        )
        st.subheader("Supplier Scorecard (OTIF % & Purchase Price Variance)")
        st.dataframe(sup_df.round(2), use_container_width=True)

    # 8. CAMPAIGN TRACKER
    elif page == "8. Campaign Tracker":
        st.title(f"Campaign & Promotion Tracker — {sel_fy} {sel_fp}")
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
            st.info("No Campaign Activity in selection.")
        else:
            cmp_df["vsTargetPct"] = (100.0 * (cmp_df["ActualQty"] - cmp_df["TargetQty"]) / cmp_df["TargetQty"].replace(0, np.nan)).fillna(0.0)
            st.dataframe(cmp_df.round(2), use_container_width=True)

    # 9. HWI4Y CUSTOMER VOC
    elif page == "9. HWI4Y Customer VoC":
        st.title("HWI4Y — Customer Experience & VoC Analytics")
        voc = get_voc_casa_summary(sel_fy)
        if not voc.empty:
            tot_r = int(voc["TotalResponses"].sum())
            prom = int(voc["Promoters"].sum())
            detr = int(voc["Detractors"].sum())
            nps = 100.0 * (prom - detr) / max(tot_r, 1)
            needed = int(voc["PromotersNeededFor60NPS"].sum())
            c1, c2, c3 = st.columns(3)
            with c1:
                kpi_card("Group NPS", f"{nps:.1f}%", "Target: 60.0%", nps >= 60.0)
            with c2:
                kpi_card("NPS Target Tracker", f"{needed:,} Promoters Needed" if nps < 60 else "On Target!", "To reach 60.0% NPS across Casas", nps >= 60)
            with c3:
                kpi_card("Complaints / 1,000 Guest Covers", f"{voc['ComplaintsPer1000Covers'].mean():.2f}", "IMP-08: Explicit Guest Covers denominator", True)

            st.dataframe(voc.round(2), use_container_width=True)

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
        )
        st.subheader("Recent Survey Verbatim Comments")
        st.dataframe(fb_verbatims, use_container_width=True)

    # 10. DATA QUALITY & RECONCILIATION
    else:
        st.title("Data Quality & Cross-Module Reconciliation Control Tower")
        gov = load_governance_artifacts()
        recon_df = run_query((PROJECT_ROOT / "database" / "queries" / "reconciliation_checks.sql").read_text(encoding="utf-8"))
        st.subheader("Cross-Module Reconciliation Checks")
        st.dataframe(recon_df, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Warehouse Data Quality Scorecard")
            st.dataframe(gov["dq_df"], use_container_width=True)
        with c2:
            st.subheader("Exception & Quarantine Register")
            st.dataframe(gov["exc_df"], use_container_width=True)


if __name__ == "__main__":
    main()

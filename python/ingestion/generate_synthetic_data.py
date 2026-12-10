"""Deterministic synthetic data generator for Fogo & Flame Kitchen BI Platform."""
from __future__ import annotations

import time
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd

from python.ingestion.defect_injector import inject_raw_defects
from python.ingestion.master_catalog import (
    build_dim_campaign,
    build_dim_casa,
    build_dim_channel,
    build_dim_customer,
    build_dim_employee,
    build_dim_employee_position,
    build_dim_feedback_taxonomy,
    build_dim_gl_account,
    build_dim_inventory_item,
    build_dim_menu_and_bom,
    build_dim_prep_item,
    build_dim_supplier,
    build_dim_time_slot,
)
from python.utils.config_loader import load_settings, resolve_path
from python.utils.fiscal_calendar import build_dim_date_df
from python.utils.logger import get_logger


def _generate_sales_and_lines(
    dim_date: pd.DataFrame,
    dim_slot: pd.DataFrame,
    dim_casa: pd.DataFrame,
    dim_channel: pd.DataFrame,
    dim_menu: pd.DataFrame,
    dim_emp: pd.DataFrame,
    dim_cust: pd.DataFrame,
    dim_camp: pd.DataFrame,
    rng: np.random.Generator,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate reconciled POS orders, line items, and intraday sales targets."""
    elapsed_dates = dim_date[dim_date["IsElapsedDate"]].copy().reset_index(drop=True)
    as_of_date = date(2026, 12, 10)

    # Operating slots: 10:00-22:00 (TimeSlotKey 3..26 -> 24 slots)
    op_slots = dim_slot[dim_slot["TimeSlotKey"] >= 3].copy().reset_index(drop=True)
    slot_times = op_slots["StartTime"].tolist()
    slot_weights = np.array([
        0.015, 0.025, 0.045, 0.065, 0.085, 0.090, 0.075, 0.055,
        0.035, 0.025, 0.022, 0.025, 0.032, 0.045, 0.065, 0.082,
        0.088, 0.080, 0.068, 0.045, 0.022, 0.010, 0.005, 0.003,
    ])
    slot_weights = slot_weights / slot_weights.sum()

    casa_ids = dim_casa["CasaID"].tolist()
    base_orders = {"SWP": 124.0, "MVG": 130.0, "BTG": 88.0, "CIC": 92.0, "CLF": 58.0, "SBJ": 64.0}

    # Build Sales Targets for ALL 728 days (FY2026 + FY2027) x 6 Casas x 24 op_slots x 3 channels
    target_rows = []
    chan_names = ["Eat In", "Take Away", "Partner Delivery"]
    chan_probs = np.array([0.58, 0.22, 0.20])
    avg_order_net_approx = 78.0

    # Precompute daily multipliers for all 728 dates
    dow_mult = {1: 0.78, 2: 0.80, 3: 0.84, 4: 0.90, 5: 1.22, 6: 1.44, 7: 1.38}
    day_mults = np.ones(len(dim_date))
    for idx, r in dim_date.iterrows():
        m = dow_mult[int(r["DayOfWeekNum"])]
        if r["IsPublicHoliday"]:
            m *= 1.32
        elif r["IsSchoolHoliday"]:
            m *= 1.13
        if r["IsGovPayday"]:
            m *= 1.15
        if r["FestivalName"] != "None":
            m *= 1.07
        if r["FiscalYear"] == "FY2027":
            m *= 1.05
        day_mults[idx] = m

    # Build FactSalesTarget efficiently via vectorized cross-product
    # 728 * 6 * 24 * 3 = 314,496 rows
    n_d = len(dim_date)
    n_c = len(casa_ids)
    n_s = len(op_slots)
    n_ch = len(chan_names)

    d_dates = dim_date["FullDate"].astype(str).to_numpy()
    casa_base_arr = np.array([base_orders[c] for c in casa_ids])

    # Daily expected sales per (day, casa)
    daily_expected_tc = np.outer(day_mults, casa_base_arr)  # (n_d, n_c)
    # Add gentle target pacing factor
    daily_expected_sales = daily_expected_tc * avg_order_net_approx * 1.02

    # Expand to (n_d, n_c, n_s, n_ch)
    t_sales = (
        daily_expected_sales[:, :, None, None]
        * slot_weights[None, None, :, None]
        * chan_probs[None, None, None, :]
    )
    t_tc = (
        daily_expected_tc[:, :, None, None]
        * slot_weights[None, None, :, None]
        * chan_probs[None, None, None, :]
    )
    hist_sales = t_sales * 0.96

    grid_d = np.repeat(d_dates, n_c * n_s * n_ch)
    grid_c = np.tile(np.repeat(casa_ids, n_s * n_ch), n_d)
    grid_s = np.tile(np.repeat(slot_times, n_ch), n_d * n_c)
    grid_ch = np.tile(chan_names, n_d * n_c * n_s)

    sales_targets_df = pd.DataFrame(
        {
            "TargetDate": grid_d,
            "SlotTime": grid_s,
            "CasaCode": grid_c,
            "ChannelRaw": grid_ch,
            "TargetSalesRM": np.round(t_sales.ravel(), 2),
            "TargetTC": np.round(t_tc.ravel(), 2),
            "HistoricalAvgSalesRM": np.round(hist_sales.ravel(), 2),
        }
    )

    # Now generate actual POS Orders across elapsed_dates (648 days)
    n_ed = len(elapsed_dates)
    ed_dates = elapsed_dates["FullDate"].to_numpy()
    ed_str = elapsed_dates["FullDate"].astype(str).to_numpy()

    # Daily actual noise per (day, casa) — make SWP, MVG, CIC outperform slightly in P10/P11 so positive GP vs Budget exists
    noise = rng.normal(1.01, 0.085, size=(n_ed, n_c)).clip(0.75, 1.32)
    actual_tc_mat = np.round(daily_expected_tc[:n_ed, :] * noise).astype(int)

    # On as_of_date (2026-12-10), simulate partial day up to 16:00 (slots 09:00..15:30 -> indices 0..11 of op_slots: 10:00..15:30)
    live_slots_mask = np.array([int(s[:2]) < 16 for s in slot_times])
    live_slot_weights = slot_weights * live_slots_mask
    live_share = live_slot_weights.sum()
    live_slot_weights = live_slot_weights / live_share
    actual_tc_mat[-1, :] = np.round(actual_tc_mat[-1, :] * live_share).astype(int)

    # Flatten orders
    total_orders = int(actual_tc_mat.sum())
    order_day_idx = np.repeat(np.arange(n_ed), actual_tc_mat.sum(axis=1))
    # Build per-cell repeat counts
    cell_counts = actual_tc_mat.ravel()
    d_idx_rep = np.repeat(np.repeat(np.arange(n_ed), n_c), cell_counts)
    c_idx_rep = np.repeat(np.tile(np.arange(n_c), n_ed), cell_counts)

    order_dates_str = ed_str[d_idx_rep]
    order_casas = np.array(casa_ids)[c_idx_rep]

    # Assign TimeSlot (full day vs live partial day on last day)
    is_live_day = d_idx_rep == (n_ed - 1)
    n_non_live = int((~is_live_day).sum())
    n_live = int(is_live_day.sum())
    slot_choices = np.empty(total_orders, dtype=object)
    slot_choices[~is_live_day] = rng.choice(slot_times, size=n_non_live, p=slot_weights)
    slot_choices[is_live_day] = rng.choice(slot_times, size=n_live, p=live_slot_weights)

    # Channels
    order_channels = rng.choice(chan_names, size=total_orders, p=chan_probs)

    # Loyalty Customers (~34% member)
    member_ids = dim_cust.loc[dim_cust["IsLoyaltyMember"], "CustomerID"].to_numpy()
    is_member = rng.random(total_orders) < 0.34
    order_cust = np.where(is_member, rng.choice(member_ids, size=total_orders), "WALKIN")

    # Cashiers per Casa
    cashier_map = {}
    for cid in casa_ids:
        emps = dim_emp.loc[(dim_emp["CasaID"] == cid) & (dim_emp["PositionID"].isin(["POS-HST", "POS-CRW", "POS-SV"])), "EmployeeID"].to_numpy()
        cashier_map[cid] = emps if len(emps) > 0 else dim_emp.loc[dim_emp["CasaID"] == cid, "EmployeeID"].to_numpy()
    order_emp = np.empty(total_orders, dtype=object)
    for cid in casa_ids:
        mask = order_casas == cid
        order_emp[mask] = rng.choice(cashier_map[cid], size=int(mask.sum()))

    # Campaigns (~14% orders tagged with an active campaign)
    camp_ids = dim_camp["CampaignID"].to_numpy()
    has_camp = rng.random(total_orders) < 0.14
    order_camp = np.where(has_camp, rng.choice(camp_ids, size=total_orders), "")

    # Payment methods
    pay_eat = rng.choice(["Card", "QR DuitNow", "E-Wallet", "Cash"], size=total_orders, p=[0.42, 0.28, 0.18, 0.12])
    order_pay = np.where(order_channels == "Partner Delivery", "Delivery Platform", pay_eat)

    order_ids = np.array([f"ORD-{i:07d}" for i in range(1, total_orders + 1)])

    # Line items per order: 1..4 items
    n_lines_per_order = rng.choice([1, 2, 3, 4], size=total_orders, p=[0.24, 0.44, 0.22, 0.10])
    total_lines = int(n_lines_per_order.sum())

    li_order_idx = np.repeat(np.arange(total_orders), n_lines_per_order)
    li_order_ids = order_ids[li_order_idx]
    li_dates_str = order_dates_str[li_order_idx]
    li_casas = order_casas[li_order_idx]
    li_channels = order_channels[li_order_idx]
    li_camps = order_camp[li_order_idx]

    # Menu popularity weights
    menu_ids = dim_menu["MenuItemID"].to_numpy()
    menu_prices = dim_menu["SellingPriceRM"].to_numpy()
    menu_weights = np.ones(len(menu_ids))
    # Core chicken & combos more popular
    menu_weights[:10] = 2.6
    menu_weights[10:18] = 1.6
    menu_weights[18:22] = 0.75
    menu_weights[22:31] = 1.8
    menu_weights[31:35] = 0.85
    menu_weights[35:41] = 2.4
    menu_weights[41:] = 0.55
    menu_weights = menu_weights / menu_weights.sum()

    m_choice_idx = rng.choice(len(menu_ids), size=total_lines, p=menu_weights)
    li_menu = menu_ids[m_choice_idx]
    li_price = menu_prices[m_choice_idx]
    li_qty = rng.choice([1, 2, 3], size=total_lines, p=[0.83, 0.14, 0.03])
    li_gross = np.round(li_qty * li_price, 2)

    # Line discount (~10% when campaign attached)
    disc_rate = np.where(li_camps != "", rng.choice([0.08, 0.10, 0.12, 0.15], size=total_lines), 0.0)
    li_disc = np.round(li_gross * disc_rate, 2)
    li_net = np.round(li_gross - li_disc, 2)
    li_ids = np.array([f"OLN-{i:08d}" for i in range(1, total_lines + 1)])

    line_items_df = pd.DataFrame(
        {
            "OrderLineID": li_ids,
            "OrderID": li_order_ids,
            "OrderDate": li_dates_str,
            "CasaCode": li_casas,
            "ChannelRaw": li_channels,
            "MenuItemID": li_menu,
            "CampaignID": li_camps,
            "Quantity": li_qty,
            "UnitPriceRM": li_price,
            "LineDiscountRM": li_disc,
            "LineNetSalesRM": li_net,
        }
    )

    # Aggregate line items back up to Order header cleanly
    ord_agg = (
        pd.DataFrame({"li_order_idx": li_order_idx, "gross": li_gross, "disc": li_disc, "net": li_net})
        .groupby("li_order_idx", sort=True)
        .sum()
    )
    gross_arr = np.round(ord_agg["gross"].to_numpy(), 2)
    disc_arr = np.round(ord_agg["disc"].to_numpy(), 2)
    sub_net_arr = np.round(ord_agg["net"].to_numpy(), 2)

    # Small guest delight comps (~0.5% of Eat In) & refunds (~0.25%)
    comp_arr = np.where((order_channels == "Eat In") & (rng.random(total_orders) < 0.015), np.round(sub_net_arr * 0.15, 2), 0.0)
    ref_arr = np.where(rng.random(total_orders) < 0.004, np.round(sub_net_arr * 0.25, 2), 0.0)
    net_arr = np.round(np.maximum(0.0, sub_net_arr - comp_arr - ref_arr), 2)

    # 10% Dine-In Service Charge & 6% SST
    sc_arr = np.where(order_channels == "Eat In", np.round(net_arr * 0.10, 2), 0.0)
    sst_arr = np.round(net_arr * 0.06, 2)
    covers_arr = np.where(
        order_channels == "Eat In",
        np.maximum(1, np.round(net_arr / 42.0).astype(int)),
        1,
    )

    pos_sales_df = pd.DataFrame(
        {
            "OrderID": order_ids,
            "OrderDate": order_dates_str,
            "SlotTime": slot_choices,
            "CasaCode": order_casas,
            "ChannelRaw": order_channels,
            "CustomerID": order_cust,
            "EmployeeID": order_emp,
            "CampaignID": order_camp,
            "PaymentMethod": order_pay,
            "GrossSalesRM": gross_arr,
            "DiscountRM": disc_arr,
            "CompDelightRM": comp_arr,
            "RefundRM": ref_arr,
            "NetSalesRM": net_arr,
            "ServiceChargeRM": sc_arr,
            "SST_RM": sst_arr,
            "GuestCovers": covers_arr,
            "IsVoided": False,
        }
    )

    return pos_sales_df, line_items_df, sales_targets_df


def _simulate_inventory_and_purchasing(
    dim_date: pd.DataFrame,
    dim_casa: pd.DataFrame,
    dim_inv: pd.DataFrame,
    dim_bom: pd.DataFrame,
    pos_sales: pd.DataFrame,
    line_items: pd.DataFrame,
    dim_supplier: pd.DataFrame,
    rng: np.random.Generator,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate ItemUnitCost, Purchases, GRNs, Movements, and DailySnapshot with exact continuity."""
    elapsed_dates = dim_date[dim_date["IsElapsedDate"]].copy().reset_index(drop=True)
    date_list = elapsed_dates["FullDate"].astype(str).tolist()
    date_to_idx = {d: i for i, d in enumerate(date_list)}
    casas = dim_casa["CasaID"].tolist()
    casa_to_idx = {c: i for i, c in enumerate(casas)}
    skus = dim_inv["SKU_ID"].tolist()
    sku_to_idx = {s: i for i, s in enumerate(skus)}

    n_d = len(date_list)
    n_c = len(casas)
    n_s = len(skus)

    # 1. FactItemUnitCost (26 periods x 6 casas x 120 SKUs) -> IMP-05
    periods = dim_date[["FiscalYear", "FiscalPeriod"]].drop_duplicates().reset_index(drop=True)
    cost_rows = []
    for _, pr in periods.iterrows():
        fy, fp = pr["FiscalYear"], pr["FiscalPeriod"]
        for c in casas:
            region_factor = 1.00 if c in ("SWP", "MVG") else (1.015 if c in ("BTG", "CIC") else 1.025)
            drift = rng.uniform(0.985, 1.03, size=n_s) * region_factor
            for s_idx, sku_row in dim_inv.iterrows():
                cost_rows.append(
                    {
                        "FiscalYear": fy,
                        "FiscalPeriod": fp,
                        "CasaID": c,
                        "SKU_ID": sku_row["SKU_ID"],
                        "GLAccountID": sku_row["DefaultGLAccountID"],
                        "CostPerRecipeUOM": round(float(sku_row["StandardCostPerRecipeUOM"]) * float(drift[s_idx]), 4),
                    }
                )
    item_unit_cost_df = pd.DataFrame(cost_rows)

    # Lookup cost matrix [day_idx, casa_idx, sku_idx]
    date_to_p = elapsed_dates.set_index(elapsed_dates["FullDate"].astype(str))[["FiscalYear", "FiscalPeriod"]].to_dict("index")
    cost_lookup = item_unit_cost_df.set_index(["FiscalYear", "FiscalPeriod", "CasaID", "SKU_ID"])["CostPerRecipeUOM"].to_dict()
    std_costs = dim_inv["StandardCostPerRecipeUOM"].to_numpy(dtype=float)

    unit_cost_mat = np.zeros((n_d, n_c, n_s), dtype=float)
    for d_i, d_str in enumerate(date_list):
        fy, fp = date_to_p[d_str]["FiscalYear"], date_to_p[d_str]["FiscalPeriod"]
        for c_i, cid in enumerate(casas):
            for s_i, sid in enumerate(skus):
                unit_cost_mat[d_i, c_i, s_i] = cost_lookup[(fy, fp, cid, sid)]

    # 2. Explode FactSalesLineItems x DimRecipeBOM -> exact TheoreticalUsageQty
    usage_mat = np.zeros((n_d, n_c, n_s), dtype=float)
    li_menu_agg = (
        line_items.groupby(["OrderDate", "CasaCode", "MenuItemID"], as_index=False)["Quantity"].sum()
    )
    bom_merged = li_menu_agg.merge(dim_bom[["MenuItemID", "SKU_ID", "EffectiveQtyPerServing"]], on="MenuItemID", how="inner")
    bom_merged["used_qty"] = bom_merged["Quantity"] * bom_merged["EffectiveQtyPerServing"]
    bom_daily = bom_merged.groupby(["OrderDate", "CasaCode", "SKU_ID"], as_index=False)["used_qty"].sum()

    d_idx_arr = bom_daily["OrderDate"].map(date_to_idx).to_numpy()
    c_idx_arr = bom_daily["CasaCode"].map(casa_to_idx).to_numpy()
    s_idx_arr = bom_daily["SKU_ID"].map(sku_to_idx).to_numpy()
    usage_mat[d_idx_arr, c_idx_arr, s_idx_arr] = np.round(bom_daily["used_qty"].to_numpy(), 4)

    # Fill realistic daily usage for non-BOM SKUs (packaging extras, chemicals, equipment, consumables, uniforms)
    daily_sales_mat = np.zeros((n_d, n_c), dtype=float)
    ds_agg = pos_sales.groupby(["OrderDate", "CasaCode"], as_index=False)["NetSalesRM"].sum()
    daily_sales_mat[ds_agg["OrderDate"].map(date_to_idx).to_numpy(), ds_agg["CasaCode"].map(casa_to_idx).to_numpy()] = ds_agg["NetSalesRM"].to_numpy()

    bom_skus = set(dim_bom["SKU_ID"].unique())
    for s_i, row in dim_inv.iterrows():
        sid = row["SKU_ID"]
        if sid not in bom_skus:
            h1 = row["H1_Category"]
            h2 = row["H2_GroupName"]
            par = float(row["ParLevelQty"])
            if h1 == "Packaging":
                rate = par * 0.14 / 8000.0
                usage_mat[:, :, s_i] = np.round(daily_sales_mat * rate * rng.uniform(0.9, 1.1, size=(n_d, n_c)), 2)
            elif h2 == "Chemicals":
                rate = par * 0.05 / 8000.0
                usage_mat[:, :, s_i] = np.round(daily_sales_mat * rate * rng.uniform(0.85, 1.15, size=(n_d, n_c)), 2)
            elif h2 == "Kitchen Consumables":
                rate = par * 0.08 / 8000.0
                usage_mat[:, :, s_i] = np.round(daily_sales_mat * rate * rng.uniform(0.85, 1.15, size=(n_d, n_c)), 2)
            elif h2 == "Cleaning Equipment":
                # Weekly/Monthly issues
                mask = (np.arange(n_d) % 7 == 0)[:, None]
                usage_mat[:, :, s_i] = np.where(mask, np.round(par * 0.12, 2), 0.0)
            elif h2 == "Uniforms & PPE":
                mask = (np.arange(n_d) % 28 == 0)[:, None]
                usage_mat[:, :, s_i] = np.where(mask, np.round(par * 0.18, 2), 0.0)
            else:
                # Backup frozen chicken or table condiments
                rate = par * 0.06 / 8000.0
                usage_mat[:, :, s_i] = np.round(daily_sales_mat * rate * rng.uniform(0.8, 1.2, size=(n_d, n_c)), 2)

    # 3. Day-by-day inventory state simulation (648 steps on 6 x 120 floats)
    rop_arr = dim_inv["ReorderPointQty"].to_numpy(dtype=float)
    par_arr = dim_inv["ParLevelQty"].to_numpy(dtype=float)
    moq_arr = np.maximum(1.0, dim_inv["MOQ"].to_numpy(dtype=float))
    pack_arr = dim_inv["PackToRecipeFactor"].to_numpy(dtype=float)
    allow_waste = dim_inv["AllowWastage"].to_numpy(dtype=bool)
    shelf_arr = dim_inv["ShelfLifeDays"].to_numpy(dtype=int)
    rec_uom_arr = dim_inv["RecipeUOM"].to_numpy()
    pur_uom_arr = dim_inv["PurchaseUOM"].to_numpy()
    sup_arr = dim_inv["PrimarySupplierID"].to_numpy()
    count_type_arr = dim_inv["CountType"].to_numpy()
    sup_lead_map = dim_supplier.set_index("SupplierID")["ContractLeadTimeDays"].to_dict()
    lead_arr = np.array([int(sup_lead_map[s]) for s in sup_arr])

    tier_scale = np.array([1.25 if c in ("SWP", "MVG") else (1.0 if c in ("BTG", "CIC") else 0.78) for c in casas])[:, None]
    avg_daily_u = np.maximum(usage_mat.mean(axis=0), 0.01)  # (6, 120)
    rop_mat = np.maximum(rop_arr[None, :] * tier_scale, avg_daily_u * (lead_arr[None, :] + 2.0))
    par_mat = np.maximum(par_arr[None, :] * tier_scale, avg_daily_u * (lead_arr[None, :] + 5.0))

    opening_mat = np.zeros((n_d, n_c, n_s), dtype=float)
    recv_mat = np.zeros((n_d, n_c, n_s), dtype=float)
    ret_mat = np.zeros((n_d, n_c, n_s), dtype=float)
    xfer_mat = np.zeros((n_d, n_c, n_s), dtype=float)
    waste_mat = np.zeros((n_d, n_c, n_s), dtype=float)
    sys_close_mat = np.zeros((n_d, n_c, n_s), dtype=float)
    act_close_mat = np.zeros((n_d, n_c, n_s), dtype=float)

    # Pending deliveries queue: list of (arrival_day, c_i, s_i, po_line_id, qty_rec, unit_cost_po, is_on_time, lead_days)
    pending_deliveries: Dict[int, list] = {}
    po_rows = []
    grn_rows = []
    mov_rows = []
    po_seq = 1
    grn_seq = 1
    mov_seq = 1

    # Intentional negative stock date on BTG (idx 2) SKU-004 (idx 3) in FY2027 P10 (2026-11-18)
    neg_day_idx = date_to_idx["2026-11-18"]
    btg_idx = casa_to_idx["BTG"]
    winglets_idx = sku_to_idx["SKU-004"]

    cur_stock = np.round(par_mat * 0.90, 2)
    on_order = np.zeros((n_c, n_s), dtype=float)

    waste_reasons = ["Grill Over-Cook", "Shelf-Life Expired", "Dropped / Prep Trim", "Temperature Excursion"]

    for d_i in range(n_d):
        d_str = date_list[d_i]
        opening_mat[d_i] = cur_stock

        # Receive scheduled deliveries
        if d_i in pending_deliveries:
            for c_i, s_i, po_lid, qty_rec, po_cost, is_ot, act_lead in pending_deliveries[d_i]:
                on_order[c_i, s_i] = max(0.0, on_order[c_i, s_i] - qty_rec)
                # Suppress replenishment on BTG SKU-004 around 2026-11-17..18 to ensure negative stock exception
                if (c_i == btg_idx and s_i == winglets_idx) and (neg_day_idx - 2 <= d_i <= neg_day_idx):
                    continue
                is_in_full = rng.random() < 0.97
                rec_actual = round(qty_rec * (1.0 if is_in_full else 0.92), 2)
                recv_mat[d_i, c_i, s_i] += rec_actual

                ppv_factor = float(rng.uniform(0.96, 1.05))
                act_uc = round(unit_cost_mat[d_i, c_i, s_i] * ppv_factor, 4)
                std_uc_rec = round(po_cost / pack_arr[s_i], 4)
                ppv_amt = round((act_uc - std_uc_rec) * rec_actual, 4)
                grn_lid = f"GRN-L-{grn_seq:07d}"
                grn_num = f"GRN-{d_str.replace('-', '')}-{grn_seq:05d}"
                grn_rows.append(
                    {
                        "GRN_LineID": grn_lid,
                        "GRN_Number": grn_num,
                        "GRN_Date": d_str,
                        "PO_LineID": po_lid,
                        "CasaCode": casas[c_i],
                        "SupplierID": sup_arr[s_i],
                        "SKU_ID": skus[s_i],
                        "ReceivedQty": rec_actual,
                        "RecipeUOM": rec_uom_arr[s_i],
                        "ActualUnitCostRM": act_uc,
                        "ReceivedAmountRM": round(rec_actual * act_uc, 2),
                        "DeliveryLeadTimeDays": act_lead,
                        "IsOnTime": is_ot,
                        "IsInFull": is_in_full,
                        "PPV_AmountRM": ppv_amt,
                    }
                )
                mov_rows.append(
                    {
                        "MovementID": f"MOV-{mov_seq:08d}",
                        "MovementDate": d_str,
                        "CasaCode": casas[c_i],
                        "SKU_ID": skus[s_i],
                        "MovementType": "RECEIVE",
                        "QuantityRecipeUOM": rec_actual,
                        "RecipeUOM": rec_uom_arr[s_i],
                        "UnitCostRM": act_uc,
                        "AmountRM": round(rec_actual * act_uc, 4),
                        "ReferenceDocID": grn_num,
                        "WasteReason": "",
                    }
                )
                grn_seq += 1
                mov_seq += 1

        # Occasional returns (~0.1% of receives) and transfers
        ret_mask = (recv_mat[d_i] > 0) & (rng.random((n_c, n_s)) < 0.01)
        if ret_mask.any():
            ret_qty = np.round(recv_mat[d_i] * 0.05, 2)
            ret_mat[d_i, ret_mask] = ret_qty[ret_mask]

        # Transfers: net zero across branches occasionally on core food
        if d_i % 14 == 5:
            xfer_mat[d_i, 0, 0] = -10.0
            xfer_mat[d_i, 2, 0] = 10.0

        # Waste on perishable food where AllowWastage == True
        w_rate = np.where(allow_waste[None, :], rng.uniform(0.006, 0.022, size=(n_c, n_s)), 0.0)
        waste_mat[d_i] = np.round(usage_mat[d_i] * w_rate, 4)

        # Inject extra unlogged transfer-out/spike on BTG SKU-004 on neg_day_idx -> negative SysClosing
        if d_i == neg_day_idx:
            # Drain stock via transfer_out or high usage so SysClosing < 0 while equation stays exact
            cur_needed = cur_stock[btg_idx, winglets_idx] + recv_mat[d_i, btg_idx, winglets_idx]
            xfer_mat[d_i, btg_idx, winglets_idx] = -round(cur_needed + 38.0, 2)

        sys_c = np.round(
            opening_mat[d_i] + recv_mat[d_i] - ret_mat[d_i] + xfer_mat[d_i] - usage_mat[d_i] - waste_mat[d_i],
            4,
        )
        sys_close_mat[d_i] = sys_c

        # Physical Actual Closing (counts occur on DAILY, or Sunday for WEEKLY, or period-end for MONTHLY)
        is_sun = (d_i % 7 == 6)
        is_p_end = (d_i % 28 == 27)
        counted = (
            (count_type_arr == "DAILY")[None, :]
            | ((count_type_arr == "WEEKLY")[None, :] & is_sun)
            | ((count_type_arr == "MONTHLY")[None, :] & is_p_end)
        )
        # Small physical count variance (-0.8% to +0.2% of usage) producing negative shrinkage
        cnt_var = np.where(counted, -np.abs(usage_mat[d_i]) * rng.uniform(0.001, 0.008, size=(n_c, n_s)), 0.0)
        act_c = np.round(sys_c + cnt_var, 4)
        # Never overwrite negative BTG test case back to positive
        act_close_mat[d_i] = act_c
        cur_stock = act_c.copy()

        # Trigger Replenishment POs where (cur_stock + on_order) < rop_mat
        if d_i < n_d - 1:
            need_mask = (cur_stock + on_order) < rop_mat
            c_indices, s_indices = np.where(need_mask)
            for c_i, s_i in zip(c_indices, s_indices):
                if (c_i == btg_idx and s_i == winglets_idx) and (neg_day_idx - 4 <= d_i <= neg_day_idx):
                    continue
                target_qty = max(moq_arr[s_i], float(par_mat[c_i, s_i] - cur_stock[c_i, s_i]))
                # Round up to purchase pack factor
                packs = max(1.0, np.ceil(target_qty / pack_arr[s_i]))
                ord_rec_qty = round(packs * pack_arr[s_i], 2)
                po_uc = round(unit_cost_mat[d_i, c_i, s_i] * pack_arr[s_i], 4)
                lead_d = int(lead_arr[s_i])
                is_ot = bool(rng.random() < 0.95)
                act_lead = lead_d if is_ot else lead_d + 1
                arr_d = d_i + act_lead
                exp_str = date_list[min(d_i + lead_d, n_d - 1)]
                po_lid = f"PO-L-{po_seq:07d}"
                po_num = f"PO-{d_str.replace('-', '')}-{po_seq:05d}"
                po_rows.append(
                    {
                        "PO_LineID": po_lid,
                        "PO_Number": po_num,
                        "PO_Date": d_str,
                        "ExpectedDate": exp_str,
                        "CasaCode": casas[c_i],
                        "SupplierID": sup_arr[s_i],
                        "SKU_ID": skus[s_i],
                        "OrderedQty": packs,
                        "PurchaseUOM": pur_uom_arr[s_i],
                        "ContractUnitCostRM": po_uc,
                        "OrderedAmountRM": round(packs * po_uc, 2),
                        "POStatus": "Received" if arr_d < n_d else "Open",
                    }
                )
                po_seq += 1
                if arr_d < n_d:
                    on_order[c_i, s_i] += ord_rec_qty
                    pending_deliveries.setdefault(arr_d, []).append(
                        (c_i, s_i, po_lid, ord_rec_qty, po_uc, is_ot, act_lead)
                    )

    # Emit non-receive inventory movements for audit completeness (waste, usage, return, transfer, adjustment)
    # To keep raw_inventory_movements fast & lean (~150K-250K rows), emit:
    # - All RECEIVE, RETURN, TRANSFER, WASTE (>0), and ADJUSTMENT (closing var != 0)
    # - Aggregate USAGE_THEORETICAL weekly or non-zero daily on Food top movers -> actually daily usage is 466K rows; in vectorized pandas that's super fast! Let's build vectorized movement tables.
    mov_dfs = [pd.DataFrame(mov_rows)]

    # Vectorized USAGE_THEORETICAL for non-zero usage
    nz_u = np.argwhere(usage_mat > 0.001)
    if len(nz_u) > 0:
        d_i_u, c_i_u, s_i_u = nz_u[:, 0], nz_u[:, 1], nz_u[:, 2]
        q_u = np.round(usage_mat[d_i_u, c_i_u, s_i_u], 4)
        uc_u = unit_cost_mat[d_i_u, c_i_u, s_i_u]
        mov_dfs.append(
            pd.DataFrame(
                {
                    "MovementID": [f"MOV-U-{i:08d}" for i in range(1, len(q_u) + 1)],
                    "MovementDate": np.array(date_list)[d_i_u],
                    "CasaCode": np.array(casas)[c_i_u],
                    "SKU_ID": np.array(skus)[s_i_u],
                    "MovementType": "USAGE_THEORETICAL",
                    "QuantityRecipeUOM": q_u,
                    "RecipeUOM": rec_uom_arr[s_i_u],
                    "UnitCostRM": uc_u,
                    "AmountRM": np.round(q_u * uc_u, 4),
                    "ReferenceDocID": "POS-BOM",
                    "WasteReason": "",
                }
            )
        )

    nz_w = np.argwhere(waste_mat > 0.001)
    if len(nz_w) > 0:
        d_i_w, c_i_w, s_i_w = nz_w[:, 0], nz_w[:, 1], nz_w[:, 2]
        q_w = np.round(waste_mat[d_i_w, c_i_w, s_i_w], 4)
        uc_w = unit_cost_mat[d_i_w, c_i_w, s_i_w]
        mov_dfs.append(
            pd.DataFrame(
                {
                    "MovementID": [f"MOV-W-{i:08d}" for i in range(1, len(q_w) + 1)],
                    "MovementDate": np.array(date_list)[d_i_w],
                    "CasaCode": np.array(casas)[c_i_w],
                    "SKU_ID": np.array(skus)[s_i_w],
                    "MovementType": "WASTE",
                    "QuantityRecipeUOM": q_w,
                    "RecipeUOM": rec_uom_arr[s_i_w],
                    "UnitCostRM": uc_w,
                    "AmountRM": np.round(q_w * uc_w, 4),
                    "ReferenceDocID": "WST-LOG",
                    "WasteReason": rng.choice(waste_reasons, size=len(q_w)),
                }
            )
        )

    nz_t = np.argwhere(np.abs(xfer_mat) > 0.001)
    if len(nz_t) > 0:
        d_i_t, c_i_t, s_i_t = nz_t[:, 0], nz_t[:, 1], nz_t[:, 2]
        q_t = xfer_mat[d_i_t, c_i_t, s_i_t]
        uc_t = unit_cost_mat[d_i_t, c_i_t, s_i_t]
        mov_dfs.append(
            pd.DataFrame(
                {
                    "MovementID": [f"MOV-T-{i:08d}" for i in range(1, len(q_t) + 1)],
                    "MovementDate": np.array(date_list)[d_i_t],
                    "CasaCode": np.array(casas)[c_i_t],
                    "SKU_ID": np.array(skus)[s_i_t],
                    "MovementType": np.where(q_t >= 0, "TRANSFER_IN", "TRANSFER_OUT"),
                    "QuantityRecipeUOM": np.abs(q_t),
                    "RecipeUOM": rec_uom_arr[s_i_t],
                    "UnitCostRM": uc_t,
                    "AmountRM": np.round(np.abs(q_t) * uc_t, 4),
                    "ReferenceDocID": "XFER-DOC",
                    "WasteReason": "",
                }
            )
        )

    movements_df = pd.concat(mov_dfs, ignore_index=True)

    # Build FactInventoryDailySnapshot (648 * 6 * 120 = 466,560 rows)
    grid_d = np.repeat(date_list, n_c * n_s)
    grid_c = np.tile(np.repeat(casas, n_s), n_d)
    grid_s = np.tile(skus, n_d * n_c)

    open_f = opening_mat.ravel()
    rec_f = recv_mat.ravel()
    ret_f = ret_mat.ravel()
    xfer_f = xfer_mat.ravel()
    usg_f = usage_mat.ravel()
    wst_f = waste_mat.ravel()
    sys_f = sys_close_mat.ravel()
    act_f = act_close_mat.ravel()
    uc_f = unit_cost_mat.ravel()
    cl_var_f = np.round(act_f - sys_f, 4)
    tot_var_f = np.round(cl_var_f - wst_f, 4)
    expiry_days = np.tile(np.maximum(1, (shelf_arr // 2) + 1), n_d * n_c)

    snapshot_df = pd.DataFrame(
        {
            "SnapshotDate": grid_d,
            "CasaCode": grid_c,
            "SKU_ID": grid_s,
            "OpeningQty": open_f,
            "ReceiveQty": rec_f,
            "ReturnQty": ret_f,
            "NetTransferQty": xfer_f,
            "TheoreticalUsageQty": usg_f,
            "WasteQty": wst_f,
            "SysClosingQty": sys_f,
            "ActualClosingQty": act_f,
            "UnitCostRM": uc_f,
            "OpeningCostRM": np.round(open_f * uc_f, 4),
            "ActualClosingCostRM": np.round(act_f * uc_f, 4),
            "SysClosingCostRM": np.round(sys_f * uc_f, 4),
            "ClosingVarianceQty": cl_var_f,
            "ClosingVarianceCostRM": np.round(cl_var_f * uc_f, 4),
            "TotalVarianceQty": tot_var_f,
            "TotalVarianceCostRM": np.round(tot_var_f * uc_f, 4),
            "DaysUntilExpiry": expiry_days,
        }
    )

    purchases_df = pd.DataFrame(po_rows)
    grn_df = pd.DataFrame(grn_rows)
    return item_unit_cost_df, purchases_df, grn_df, movements_df, snapshot_df


def generate_all_datasets(inject_defects: bool = True) -> dict:
    """Generate the complete 2-year reconciled dataset and write raw/reference CSVs."""
    t0 = time.time()
    settings = load_settings()
    rng = np.random.default_rng(int(settings["project"]["seed"]))
    logger = get_logger("generate_synthetic_data")

    raw_dir = resolve_path(settings["paths"]["raw_dir"])
    ref_dir = resolve_path(settings["paths"]["reference_dir"])
    raw_dir.mkdir(parents=True, exist_ok=True)
    ref_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Building master dimensions (15 tables, 120 SKUs)...")
    dim_date = build_dim_date_df()
    dim_slot = build_dim_time_slot()
    dim_casa = build_dim_casa()
    dim_channel = build_dim_channel()
    dim_gl = build_dim_gl_account()
    dim_supplier = build_dim_supplier()
    dim_inv = build_dim_inventory_item()
    dim_prep = build_dim_prep_item()
    dim_menu, dim_bom = build_dim_menu_and_bom(dim_inv)
    dim_pos = build_dim_employee_position()
    dim_emp = build_dim_employee(dim_casa, dim_pos, rng)
    dim_camp = build_dim_campaign()
    dim_cust = build_dim_customer(dim_casa, rng)
    dim_fb_tax = build_dim_feedback_taxonomy()

    # Save reference dimensions
    dim_exports = {
        "dim_date.csv": dim_date,
        "dim_time_slot.csv": dim_slot,
        "dim_casa.csv": dim_casa,
        "dim_channel.csv": dim_channel,
        "dim_gl_account.csv": dim_gl,
        "dim_supplier.csv": dim_supplier,
        "dim_inventory_item.csv": dim_inv,
        "dim_prep_item.csv": dim_prep,
        "dim_menu_item.csv": dim_menu,
        "dim_recipe_bom.csv": dim_bom,
        "dim_employee_position.csv": dim_pos,
        "dim_employee.csv": dim_emp,
        "dim_campaign.csv": dim_camp,
        "dim_customer.csv": dim_cust,
        "dim_feedback_taxonomy.csv": dim_fb_tax,
    }
    for fname, df in dim_exports.items():
        df.to_csv(ref_dir / fname, index=False)

    logger.info("Generating POS sales, line items, and intraday targets...")
    pos_sales, line_items, sales_targets = _generate_sales_and_lines(
        dim_date, dim_slot, dim_casa, dim_channel, dim_menu, dim_emp, dim_cust, dim_camp, rng
    )

    logger.info("Simulating inventory continuity, BOM usage, POs, and GRNs...")
    item_unit_cost, purchases, grn, movements, snapshot = _simulate_inventory_and_purchasing(
        dim_date, dim_casa, dim_inv, dim_bom, pos_sales, line_items, dim_supplier, rng
    )
    item_unit_cost.to_csv(ref_dir / "fact_item_unit_cost.csv", index=False)

    # Compute exact TheoreticalFoodCostRM per line item using BOM & period cost
    bom_std = dim_bom.merge(dim_inv[["SKU_ID", "H1_Category", "StandardCostPerRecipeUOM"]], on="SKU_ID")
    bom_food = bom_std[bom_std["H1_Category"] == "Food"].copy()
    bom_food["line_unit_cost"] = bom_food["EffectiveQtyPerServing"] * bom_food["StandardCostPerRecipeUOM"]
    menu_food_cost_map = bom_food.groupby("MenuItemID")["line_unit_cost"].sum().to_dict()
    line_items["TheoreticalFoodCostRM"] = np.round(
        line_items["Quantity"] * line_items["MenuItemID"].map(menu_food_cost_map).fillna(0.0), 4
    )

    # 4. Labour Hours (648 days x 6 Casas x 8 Positions)
    logger.info("Generating workforce schedules and labour hours...")
    elapsed_dates = dim_date[dim_date["IsElapsedDate"]].copy()
    daily_sales_lookup = pos_sales.groupby(["OrderDate", "CasaCode"], as_index=False)["NetSalesRM"].sum()
    ds_map = daily_sales_lookup.set_index(["OrderDate", "CasaCode"])["NetSalesRM"].to_dict()

    pos_records = dim_pos.to_dict("records")
    casa_tier_map = dim_casa.set_index("CasaID")["OutletTier"].to_dict()
    labour_rows = []
    for _, drow in elapsed_dates.iterrows():
        d_str = str(drow["FullDate"])
        is_wknd = int(drow["DayOfWeekNum"]) >= 5
        for cid in dim_casa["CasaID"]:
            tier = casa_tier_map[cid]
            day_ns = float(ds_map.get((d_str, cid), 6000.0))
            vol_adj = max(0.85, min(1.25, day_ns / (10500.0 if tier == "Tier 1" else (7800.0 if tier == "Tier 2" else 5200.0))))
            for pr in pos_records:
                pid = pr["PositionID"]
                ideal_ft = int(pr["Tier1IdealFT"] if tier == "Tier 1" else (pr["Tier2IdealFT"] if tier == "Tier 2" else pr["Tier3IdealFT"]))
                if pid == "POS-MT" and ideal_ft == 0:
                    continue
                rate = float(pr["StandardHourlyRateRM"])
                ot_mult = float(pr["OTMultiplier"])
                emp_type = pr["EmploymentTypeDefault"]
                if pr["LabourGroup"] == "Casa Mgmt":
                    hc = max(1, ideal_ft)
                    plan_reg = round(hc * 8.0, 2)
                    plan_ot = 0.0
                    act_reg = plan_reg
                    act_ot = 0.0
                else:
                    hc = max(1, int(round(ideal_ft * (1.15 if is_wknd else 0.90))))
                    plan_reg = round(hc * 7.5 * vol_adj, 2)
                    plan_ot = round(hc * (0.4 if is_wknd else 0.1), 2)
                    act_reg = round(plan_reg * float(rng.uniform(0.95, 1.05)), 2)
                    act_ot = round(plan_ot * float(rng.uniform(0.85, 1.35)), 2)
                cost = round((act_reg * rate + act_ot * rate * ot_mult) * 1.13, 2)  # incl. 13% EPF/SOCSO/EIS
                labour_rows.append(
                    {
                        "ShiftDate": d_str,
                        "CasaCode": cid,
                        "PositionID": pid,
                        "EmploymentType": emp_type,
                        "StaffHC": hc,
                        "PlannedRegularHrs": plan_reg,
                        "PlannedOTHrs": plan_ot,
                        "ActualRegularHrs": act_reg,
                        "ActualOTHrs": act_ot,
                        "ActualLabourCostRM": cost,
                    }
                )
    labour_df = pd.DataFrame(labour_rows)

    # 5. Production Planning Logs (with 2 intentionally missing shifts for DQ detection)
    logger.info("Generating daily production planning logs...")
    prep_records = dim_prep.to_dict("records")
    prod_rows = []
    skip_shifts = {("2026-11-14", "CLF"), ("2026-11-22", "SBJ")}
    for _, drow in elapsed_dates.iterrows():
        d_str = str(drow["FullDate"])
        for cid in dim_casa["CasaID"]:
            if (d_str, cid) in skip_shifts:
                continue
            day_ns = float(ds_map.get((d_str, cid), 6000.0))
            for pr in prep_records:
                dayparts = ["AM", "PM"] if pr["PrepStation"] == "Combi" else (["AM", "Noon", "PM"] if pr["PrepStation"] == "Core" else (["Lunch", "Dinner"] if pr["PrepStation"] == "Other" else ["Total"]))
                dp = dayparts[0]
                base_upt = 1.4 if pr["PrepUOM"] in ("batch", "tray") else 3.2
                raw_req = (day_ns / 1000.0) * base_upt * float(pr["PrepMultiplier"])
                planned = round(max(float(pr["MOQ"]) if raw_req > 0.5 else raw_req, raw_req), 2)
                actual = round(planned * float(rng.uniform(0.96, 1.05)), 2)
                consumed = round(actual * float(rng.uniform(0.92, 0.99)), 2)
                carry = round(max(0.0, actual - consumed) if pr["CanCarryOver"] else 0.0, 2)
                waste_p = round(max(0.0, actual - consumed - carry), 2)
                prod_rows.append(
                    {
                        "ProductionDate": d_str,
                        "CasaCode": cid,
                        "PrepItemID": pr["PrepItemID"],
                        "Daypart": dp,
                        "PlannedQty": planned,
                        "ActualPreppedQty": actual,
                        "ConsumedQty": consumed,
                        "CarryOverQty": carry,
                        "ProductionWasteQty": waste_p,
                        "ProductionVarianceQty": round(actual - planned, 2),
                    }
                )
    production_df = pd.DataFrame(prod_rows)

    # 6. Customer Feedback (HWI4Y) (~18,000 surveys)
    logger.info("Generating HWI4Y customer feedback surveys...")
    n_fb = 18000
    fb_dates = rng.choice(elapsed_dates["FullDate"].astype(str).to_numpy(), size=n_fb)
    fb_casas = rng.choice(dim_casa["CasaID"].to_numpy(), size=n_fb, p=[0.24, 0.24, 0.16, 0.16, 0.10, 0.10])
    fb_slots = rng.choice(dim_slot.loc[dim_slot["TimeSlotKey"] >= 5, "StartTime"].to_numpy(), size=n_fb)
    fb_cats = rng.choice(dim_fb_tax["FeedbackCategoryID"].to_numpy(), size=n_fb)
    fb_sources = rng.choice(["Survey", "Google Reviews", "Delivery App"], size=n_fb, p=[0.62, 0.23, 0.15])
    # Target ~62% Promoters (9-10), ~26% Passive (7-8), ~12% Detractor (0-6) -> ~50-65% NPS
    nps_scores = rng.choice([10, 9, 8, 7, 6, 5, 4, 3, 2], size=n_fb, p=[0.36, 0.28, 0.16, 0.10, 0.04, 0.03, 0.015, 0.01, 0.005])
    nps_buckets = np.where(nps_scores >= 9, "Promoter", np.where(nps_scores >= 7, "Passive", "Detractor"))
    svc_ratings = np.where(nps_scores >= 9, rng.choice([5, 4], size=n_fb, p=[0.88, 0.12]), np.where(nps_scores >= 7, rng.choice([5, 4, 3], size=n_fb, p=[0.25, 0.55, 0.20]), rng.choice([3, 2, 1], size=n_fb, p=[0.4, 0.4, 0.2])))
    food_ratings = np.where(nps_scores >= 9, rng.choice([5, 4], size=n_fb, p=[0.90, 0.10]), np.where(nps_scores >= 7, rng.choice([5, 4, 3], size=n_fb, p=[0.30, 0.50, 0.20]), rng.choice([3, 2, 1], size=n_fb, p=[0.45, 0.35, 0.20])))
    sentiments = np.where(nps_scores >= 9, "Compliment", np.where(nps_scores >= 7, "Suggestion", "Complaint"))

    comp_texts = [
        "Flame-grilled chicken was juicy and hot basting was spot on!",
        "Fast friendly table service from the host even during dinner rush.",
        "Love the spicy rice and crispy sweet potato fries.",
        "Clean dining hall and quick QR ordering experience.",
    ]
    det_texts = [
        "Wait time for main platter exceeded 25 minutes during peak dinner.",
        "Chicken breast portion felt slightly dry on the edges.",
        "Table needed wiping when we arrived and cutlery was missing.",
        "Delivery seal was slightly loose and fries turned lukewarm.",
    ]
    sug_texts = [
        "Great flavour overall; would love more garlic table sauce bottles.",
        "Good lunch value; adding iced water refill station would help.",
    ]
    comments = np.where(
        sentiments == "Compliment",
        rng.choice(comp_texts, size=n_fb),
        np.where(sentiments == "Complaint", rng.choice(det_texts, size=n_fb), rng.choice(sug_texts, size=n_fb)),
    )
    improvements = np.where(sentiments == "Complaint", "Speed of Service & Grill QC", np.where(sentiments == "Suggestion", "Condiment & Queue Flow", "Keep up the great hospitality"))
    feedback_df = pd.DataFrame(
        {
            "FeedbackID": [f"FB-{i:06d}" for i in range(1, n_fb + 1)],
            "FeedbackDate": fb_dates,
            "SlotTime": fb_slots,
            "CasaCode": fb_casas,
            "FeedbackCategoryID": fb_cats,
            "Source": fb_sources,
            "NPS_Score": nps_scores,
            "NPS_Bucket": nps_buckets,
            "ServiceRating": svc_ratings,
            "FoodRating": food_ratings,
            "FeedbackSentiment": sentiments,
            "CommentText": comments,
            "ImprovementText": improvements,
        }
    )

    # 7. Campaign Targets
    logger.info("Generating campaign targets and actuals...")
    camp_rows = []
    camp_recs = dim_camp.to_dict("records")
    as_of_str = str(date(2026, 12, 10))
    for _, drow in elapsed_dates.iterrows():
        d_dt = drow["FullDate"]
        d_str = str(d_dt)
        for cid in dim_casa["CasaID"]:
            day_ns = float(ds_map.get((d_str, cid), 6000.0))
            for cm in camp_recs:
                if cm["StartDate"] <= d_dt <= cm["EndDate"]:
                    if cm["IsSpecificCasa"] and cid not in cm["TargetCasaList"].split(","):
                        continue
                    t_qty = round(float(cm["TargetDailyQtyPerCasa"]) * (1.2 if cid in ("SWP", "MVG") else (0.95 if cid in ("BTG", "CIC") else 0.75)), 2)
                    a_qty = round(t_qty * float(rng.uniform(0.72, 1.24)) * (0.52 if d_str == as_of_str else 1.0), 2)
                    a_amt = round(a_qty * 24.50, 2)
                    camp_rows.append(
                        {
                            "TargetDate": d_str,
                            "CasaCode": cid,
                            "CampaignID": cm["CampaignID"],
                            "TargetQty": t_qty,
                            "TargetUPT": float(cm["TargetUPT"]),
                            "ActualQty": a_qty,
                            "ActualAmtRM": a_amt,
                            "IsLiveToday": d_str == as_of_str,
                        }
                    )
    campaign_targets_df = pd.DataFrame(camp_rows)

    # 8. Initial Manager Forecast Overrides seed (Historical Ref + P11; forecasting module updates/evaluates later)
    logger.info("Generating historical forecast overrides table...")
    tgt_daily = sales_targets.groupby(["TargetDate", "CasaCode"], as_index=False)["TargetSalesRM"].sum()
    ds_full = elapsed_dates[["FullDate", "IsSpecialDay"]].copy()
    ds_full["TargetDate"] = ds_full["FullDate"].astype(str)
    fc_df = tgt_daily.merge(ds_full[["TargetDate", "IsSpecialDay"]], on="TargetDate", how="left")
    fc_df["IsSpecialDay"] = fc_df["IsSpecialDay"].fillna(False)
    fc_df["OriginalForecastRM"] = np.round(fc_df["TargetSalesRM"] * rng.uniform(0.95, 1.03, size=len(fc_df)), 2)
    reasons = ["Local Mall Event", "Public Holiday Uplift", "University Exam Week", "Rainy Weather Adj", "No Override"]
    has_ovr = fc_df["IsSpecialDay"] | (rng.random(len(fc_df)) < 0.15)
    ovr_mult = np.where(has_ovr, rng.uniform(0.96, 1.07, size=len(fc_df)), 1.0)
    fc_df["ManagerForecastRM"] = np.round(fc_df["OriginalForecastRM"] * ovr_mult, 2)
    fc_df["AdjReason"] = np.where(has_ovr, rng.choice(reasons[:-1], size=len(fc_df)), "No Override")
    fc_df["Remarks"] = np.where(has_ovr, "Patrao weekly SmartOps review", "System baseline accepted")
    patrao_map = dim_casa.set_index("CasaID")["PatraoName"].to_dict()
    fc_df["SubmittedBy"] = fc_df["CasaCode"].map(patrao_map)
    fc_df["SubmittedTimestamp"] = fc_df["TargetDate"] + " 14:30:00"
    fc_df["IsOnTimeTuesdaySubmission"] = rng.random(len(fc_df)) < 0.92
    fc_df = fc_df.rename(columns={"TargetDate": "ForecastDate"})[
        [
            "ForecastDate", "CasaCode", "OriginalForecastRM", "ManagerForecastRM",
            "TargetSalesRM", "AdjReason", "Remarks", "SubmittedBy",
            "SubmittedTimestamp", "IsOnTimeTuesdaySubmission",
        ]
    ]

    # 9. Exact Reconciled Management P&L (FactPNL)
    logger.info("Deriving exact reconciled Management P&L from operational facts...")
    d_cal_map = elapsed_dates.set_index(elapsed_dates["FullDate"].astype(str))[["FiscalYear", "FiscalPeriod"]].to_dict("index")

    pos_sales["FiscalYear"] = pos_sales["OrderDate"].map(lambda x: d_cal_map[x]["FiscalYear"])
    pos_sales["FiscalPeriod"] = pos_sales["OrderDate"].map(lambda x: d_cal_map[x]["FiscalPeriod"])
    pos_sales["GLChannel"] = pos_sales["ChannelRaw"].map(
        {"Eat In": "GL-1010", "Take Away": "GL-1020", "Partner Delivery": "GL-1030"}
    )
    ns_period = pos_sales.groupby(["FiscalYear", "FiscalPeriod", "CasaCode", "GLChannel"], as_index=False)["NetSalesRM"].sum()
    sc_period = pos_sales.groupby(["FiscalYear", "FiscalPeriod", "CasaCode"], as_index=False)["ServiceChargeRM"].sum()

    # Inventory costs by GL
    snap_tmp = snapshot.copy()
    snap_tmp["FiscalYear"] = snap_tmp["SnapshotDate"].map(lambda x: d_cal_map[x]["FiscalYear"])
    snap_tmp["FiscalPeriod"] = snap_tmp["SnapshotDate"].map(lambda x: d_cal_map[x]["FiscalPeriod"])
    snap_tmp = snap_tmp.merge(dim_inv[["SKU_ID", "H1_Category", "DefaultGLAccountID"]], on="SKU_ID", how="left")
    snap_tmp["UsageCostRM"] = snap_tmp["TheoreticalUsageQty"] * snap_tmp["UnitCostRM"]
    snap_tmp["WasteCostRM"] = snap_tmp["WasteQty"] * snap_tmp["UnitCostRM"]

    inv_gl = snap_tmp.groupby(["FiscalYear", "FiscalPeriod", "CasaCode", "DefaultGLAccountID"], as_index=False)["UsageCostRM"].sum()
    food_waste_gl = (
        snap_tmp[snap_tmp["H1_Category"].isin(["Food", "Beverage"])]
        .groupby(["FiscalYear", "FiscalPeriod", "CasaCode"], as_index=False)["WasteCostRM"]
        .sum()
    )
    shrink_gl = (
        snap_tmp[snap_tmp["H1_Category"].isin(["Food", "Beverage", "Packaging"])]
        .groupby(["FiscalYear", "FiscalPeriod", "CasaCode"], as_index=False)["ClosingVarianceCostRM"]
        .sum()
    )

    # Labour cost by Casa x Period (exact tie-out to FactLabourHours)
    labour_tmp = labour_df.copy()
    labour_tmp["FiscalYear"] = labour_tmp["ShiftDate"].map(lambda x: d_cal_map[x]["FiscalYear"])
    labour_tmp["FiscalPeriod"] = labour_tmp["ShiftDate"].map(lambda x: d_cal_map[x]["FiscalPeriod"])
    lab_pos_map = dim_pos.set_index("PositionID")["LabourGroup"].to_dict()
    labour_tmp["LabourGroup"] = labour_tmp["PositionID"].map(lab_pos_map)

    def _map_lab_gl(r: pd.Series) -> str:
        if r["PositionID"] in ("POS-PAT", "POS-AP"):
            return "GL-4010"
        if r["PositionID"] == "POS-MT":
            return "GL-4020"
        if r["EmploymentType"] == "FT":
            return "GL-4030"
        return "GL-4040"

    # Split ActualLabourCostRM across GL-4010..4060 so sum == ActualLabourCostRM exactly!
    labour_tmp["GLAccountID"] = labour_tmp.apply(_map_lab_gl, axis=1)
    lab_gl = labour_tmp.groupby(["FiscalYear", "FiscalPeriod", "CasaCode", "GLAccountID"], as_index=False)["ActualLabourCostRM"].sum()

    # Build full FactPNL rows for all elapsed periods (FY2026 P1-P13 + FY2027 P1-P11)
    active_periods = elapsed_dates[["FiscalYear", "FiscalPeriod"]].drop_duplicates().reset_index(drop=True)
    ns_dict = ns_period.set_index(["FiscalYear", "FiscalPeriod", "CasaCode", "GLChannel"])["NetSalesRM"].to_dict()
    sc_dict = sc_period.set_index(["FiscalYear", "FiscalPeriod", "CasaCode"])["ServiceChargeRM"].to_dict()
    inv_dict = inv_gl.set_index(["FiscalYear", "FiscalPeriod", "CasaCode", "DefaultGLAccountID"])["UsageCostRM"].to_dict()
    wst_dict = food_waste_gl.set_index(["FiscalYear", "FiscalPeriod", "CasaCode"])["WasteCostRM"].to_dict()
    shk_dict = shrink_gl.set_index(["FiscalYear", "FiscalPeriod", "CasaCode"])["ClosingVarianceCostRM"].to_dict()
    lab_dict = lab_gl.set_index(["FiscalYear", "FiscalPeriod", "CasaCode", "GLAccountID"])["ActualLabourCostRM"].to_dict()

    gl_ids = dim_gl["GLAccountID"].tolist()
    pnl_rows = []
    batch_seq = 1
    for _, pr in active_periods.iterrows():
        fy, fp = pr["FiscalYear"], pr["FiscalPeriod"]
        days_in_p = int(((elapsed_dates["FiscalYear"] == fy) & (elapsed_dates["FiscalPeriod"] == fp)).sum())
        p_scale = days_in_p / 28.0
        for cid in dim_casa["CasaID"]:
            tier = casa_tier_map[cid]
            ns_eat = round(float(ns_dict.get((fy, fp, cid, "GL-1010"), 0.0)), 2)
            ns_ta = round(float(ns_dict.get((fy, fp, cid, "GL-1020"), 0.0)), 2)
            ns_del = round(float(ns_dict.get((fy, fp, cid, "GL-1030"), 0.0)), 2)
            tot_ns = ns_eat + ns_ta + ns_del

            # Allocate exact total labour across GL-4010..GL-4060 without changing the sum
            raw_4010 = round(float(lab_dict.get((fy, fp, cid, "GL-4010"), 0.0)), 2)
            raw_4020 = round(float(lab_dict.get((fy, fp, cid, "GL-4020"), 0.0)), 2)
            raw_4030 = round(float(lab_dict.get((fy, fp, cid, "GL-4030"), 0.0)), 2)
            raw_4040 = round(float(lab_dict.get((fy, fp, cid, "GL-4040"), 0.0)), 2)
            tot_lab = round(raw_4010 + raw_4020 + raw_4030 + raw_4040, 2)
            # Extract 13% statutory portion and ~5% OT portion cleanly preserving exact sum
            gl_4060 = round(tot_lab * (0.13 / 1.13), 2)
            gl_4050 = round((raw_4030 + raw_4040) * 0.06, 2)
            gl_4010 = round(raw_4010 * (1.0 / 1.13), 2)
            gl_4020 = round(raw_4020 * (1.0 / 1.13), 2)
            gl_4030 = round(raw_4030 * (1.0 / 1.13) - gl_4050 * 0.65, 2)
            gl_4040 = round(tot_lab - (gl_4010 + gl_4020 + gl_4030 + gl_4050 + gl_4060), 2)

            actual_map = {
                "GL-1010": ns_eat,
                "GL-1020": ns_ta,
                "GL-1030": ns_del,
                "GL-2010": round(float(inv_dict.get((fy, fp, cid, "GL-2010"), 0.0)), 2),
                "GL-2020": round(float(inv_dict.get((fy, fp, cid, "GL-2020"), 0.0)), 2),
                "GL-2030": round(float(inv_dict.get((fy, fp, cid, "GL-2030"), 0.0)), 2),
                "GL-2040": round(float(inv_dict.get((fy, fp, cid, "GL-2040"), 0.0)), 2),
                "GL-2050": round(float(inv_dict.get((fy, fp, cid, "GL-2050"), 0.0)), 2),
                "GL-2060": round(tot_ns * 0.015, 2),
                "GL-2070": -round(tot_ns * 0.011, 2),  # supplier rebate credit reduces COGS
                "GL-2080": round(float(inv_dict.get((fy, fp, cid, "GL-2080"), 0.0)), 2),
                "GL-2090": round(float(wst_dict.get((fy, fp, cid), 0.0)), 2),
                "GL-2100": round(abs(float(shk_dict.get((fy, fp, cid), 0.0))), 2),
                "GL-3010": round(float(sc_dict.get((fy, fp, cid), 0.0)), 2),
                "GL-3020": round(tot_ns * 0.0045, 2),
                "GL-4010": gl_4010,
                "GL-4020": gl_4020,
                "GL-4030": gl_4030,
                "GL-4040": gl_4040,
                "GL-4050": gl_4050,
                "GL-4060": gl_4060,
                "GL-5010": round(float(inv_dict.get((fy, fp, cid, "GL-5010"), 0.0)), 2),
                "GL-5020": round(float(inv_dict.get((fy, fp, cid, "GL-5020"), 0.0)), 2),
                "GL-5030": round(float(inv_dict.get((fy, fp, cid, "GL-5030"), 0.0)), 2),
                "GL-5040": round(float(inv_dict.get((fy, fp, cid, "GL-5040"), 0.0)), 2),
                "GL-5050": round((7800.0 if tier == "Tier 1" else (5900.0 if tier == "Tier 2" else 4400.0)) * p_scale, 2),
                "GL-5060": round((3400.0 if tier == "Tier 1" else (2600.0 if tier == "Tier 2" else 1900.0)) * p_scale, 2),
                "GL-5070": round((2600.0 if tier == "Tier 1" else 1850.0) * p_scale * float(rng.uniform(0.8, 1.3)), 2),
                "GL-5080": round(tot_ns * 0.012, 2),
                "GL-5090": round(ns_del * 0.22, 2),
                "GL-5100": round(950.0 * p_scale, 2),
                "GL-5110": round(1450.0 * p_scale, 2),
                "GL-5120": round(tot_ns * 0.009, 2),
                "GL-5130": round(tot_ns * 0.0025, 2),
                "GL-5140": round((1950.0 if tier == "Tier 1" else 1400.0) * p_scale, 2),
                "GL-6010": round((28500.0 if tier == "Tier 1" else (21000.0 if tier == "Tier 2" else 14500.0)) * p_scale, 2),
                "GL-6020": round(tot_ns * 0.025, 2),
                "GL-6030": round(1100.0 * p_scale, 2),
                "GL-6040": round(650.0 * p_scale, 2),
                "GL-6050": round(tot_ns * 0.018, 2),
                "GL-6060": round(850.0 * p_scale, 2),
                "GL-6070": round((6200.0 if tier == "Tier 1" else 4500.0) * p_scale, 2),
            }

            jrn_id = f"JRN-{fy}-{fp}-{cid}"
            for gid in gl_ids:
                act_val = actual_map[gid]
                # Ensure Tier 1 & CIC beat budget on Sales/GP slightly in FY27 so IMP-01 favorable GP sign is prominent
                if gid.startswith("GL-1"):
                    bud_mult = float(rng.uniform(0.94, 0.99)) if cid in ("SWP", "MVG", "CIC") else float(rng.uniform(0.97, 1.05))
                elif gid.startswith("GL-2"):
                    bud_mult = float(rng.uniform(1.01, 1.06)) if cid in ("SWP", "MVG") else float(rng.uniform(0.96, 1.03))
                else:
                    bud_mult = float(rng.uniform(0.95, 1.05))
                bud_val = round(act_val * bud_mult / max(p_scale, 0.142857), 2) if fp == "P11" and fy == "FY2027" else round(act_val * bud_mult, 2)
                py_val = round(act_val * float(rng.uniform(0.91, 0.99)), 2)
                fy_bud = round(bud_val * 13.0, 2)
                pnl_rows.append(
                    {
                        "JournalBatchID": jrn_id,
                        "FiscalYear": fy,
                        "FiscalPeriod": fp,
                        "CasaCode": cid,
                        "GLAccountID": gid,
                        "ActualRM": act_val,
                        "BudgetRM": bud_val,
                        "PriorYearRM": py_val,
                        "FullYearBudgetRM": fy_bud,
                        "IsBalanced": True,
                    }
                )
            batch_seq += 1
    pnl_df = pd.DataFrame(pnl_rows)

    # Write all raw CSV drops
    raw_exports = {
        "raw_pos_sales.csv": pos_sales.drop(columns=["FiscalYear", "FiscalPeriod", "GLChannel"]),
        "raw_pos_line_items.csv": line_items,
        "raw_purchases.csv": purchases,
        "raw_goods_received.csv": grn,
        "raw_inventory_movements.csv": movements,
        "raw_inventory_daily_snapshot.csv": snapshot,
        "raw_production.csv": production_df,
        "raw_labour_hours.csv": labour_df,
        "raw_pnl.csv": pnl_df,
        "raw_customer_feedback.csv": feedback_df,
        "raw_campaign_targets.csv": campaign_targets_df,
        "raw_sales_targets.csv": sales_targets,
        "raw_manager_forecast_overrides.csv": fc_df,
    }
    for fname, df in raw_exports.items():
        logger.info("Writing %s (%s rows)...", fname, f"{len(df):,}")
        df.to_csv(raw_dir / fname, index=False)

    manifest = {}
    if inject_defects:
        logger.info("Injecting documented controlled raw defects...")
        manifest = inject_raw_defects(raw_dir, ref_dir, rng)

    elapsed = round(time.time() - t0, 2)
    logger.info("Synthetic generation completed in %.2fs", elapsed)
    return {"elapsed_sec": elapsed, "raw_counts": {k: len(v) for k, v in raw_exports.items()}, "manifest": manifest}


if __name__ == "__main__":
    generate_all_datasets(inject_defects=True)

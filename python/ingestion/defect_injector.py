"""Controlled raw data defect injector for testing validation & quarantine."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import numpy as np
import pandas as pd


def inject_raw_defects(
    raw_dir: Path,
    ref_dir: Path,
    rng: np.random.Generator,
) -> Dict[str, Any]:
    """Inject documented defects into raw CSVs and save expected defect manifest."""
    manifest: Dict[str, Any] = {"defects": [], "total_expected_quarantined_rows": 0}

    def record(domain: str, defect_type: str, rule_id: str, count: int, action: str, notes: str) -> None:
        manifest["defects"].append(
            {
                "domain": domain,
                "defect_type": defect_type,
                "rule_id": rule_id,
                "injected_count": int(count),
                "expected_action": action,
                "notes": notes,
            }
        )
        if action == "REJECT":
            manifest["total_expected_quarantined_rows"] += int(count)

    # 1. POS Sales defects
    pos_path = raw_dir / "raw_pos_sales.csv"
    pos_df = pd.read_csv(pos_path, dtype=str)
    n_pos_orig = len(pos_df)

    # 1a. Dirty branch names & channel aliases (auto-repaired)
    dirty_casa_idx = rng.choice(n_pos_orig, size=80, replace=False)
    pos_df.loc[dirty_casa_idx[:40], "CasaCode"] = "AEON BKT TINGGI"
    pos_df.loc[dirty_casa_idx[40:], "CasaCode"] = "bukit tinggi "
    # Note: only reassign rows that were BTG? No, let's only apply dirty BTG alias to actual BTG rows so net sales per branch don't shift!
    pos_df = pd.read_csv(pos_path, dtype=str)  # reload clean copy to modify carefully
    btg_idx = pos_df.index[pos_df["CasaCode"] == "BTG"].to_numpy()
    if len(btg_idx) >= 60:
        pick = rng.choice(btg_idx, size=60, replace=False)
        pos_df.loc[pick[:30], "CasaCode"] = "AEON BKT TINGGI"
        pos_df.loc[pick[30:], "CasaCode"] = " bukit tinggi "
        record("raw_pos_sales", "Dirty Casa aliases", "STD_CASA", 60, "AUTO_REPAIR", "Mapped AEON BKT TINGGI / bukit tinggi -> BTG")

    swp_idx = pos_df.index[pos_df["CasaCode"] == "SWP"].to_numpy()
    if len(swp_idx) >= 30:
        pick = rng.choice(swp_idx, size=30, replace=False)
        pos_df.loc[pick, "CasaCode"] = "SUNWAY PYRAMID"
        record("raw_pos_sales", "Dirty Casa alias SWP", "STD_CASA", 30, "AUTO_REPAIR", "Mapped SUNWAY PYRAMID -> SWP")

    ta_idx = pos_df.index[pos_df["ChannelRaw"] == "Take Away"].to_numpy()
    if len(ta_idx) >= 50:
        pos_df.loc[rng.choice(ta_idx, size=50, replace=False), "ChannelRaw"] = "Take Out"
    del_idx = pos_df.index[pos_df["ChannelRaw"] == "Partner Delivery"].to_numpy()
    if len(del_idx) >= 50:
        pos_df.loc[rng.choice(del_idx, size=50, replace=False), "ChannelRaw"] = "Partner Sales / Delivery"
    record("raw_pos_sales", "Inconsistent channel aliases", "STD_CHANNEL", 100, "AUTO_REPAIR", "Take Out -> Take Away; Partner Sales / Delivery -> Partner Delivery")

    # 1b. Mixed valid date formats (auto-repaired)
    dt_pick = rng.choice(n_pos_orig, size=80, replace=False)
    for i in dt_pick[:40]:
        parts = pos_df.at[i, "OrderDate"].split("-")
        pos_df.at[i, "OrderDate"] = f"{parts[2]}/{parts[1]}/{parts[0]}"
    for i in dt_pick[40:]:
        dt = pd.to_datetime(pos_df.at[i, "OrderDate"])
        pos_df.at[i, "OrderDate"] = dt.strftime("%d-%b-%y")
    record("raw_pos_sales", "Mixed valid date formats (DD/MM/YYYY & DD-Mon-YY)", "STD_DATE", 80, "AUTO_REPAIR", "Parsed and standardized to YYYY-MM-DD")

    # 1c. Missing CustomerID -> auto-repaired to WALKIN
    cust_pick = rng.choice(n_pos_orig, size=25, replace=False)
    pos_df.loc[cust_pick, "CustomerID"] = ""
    record("raw_pos_sales", "Null/blank CustomerID", "IMPUTE_WALKIN", 25, "AUTO_REPAIR", "Imputed blank CustomerID to WALKIN")

    # 1d. Duplicate POS rows (hard-rejected)
    dup_rows = pos_df.sample(n=120, random_state=42).copy()
    record("raw_pos_sales", "Duplicate POS OrderID rows", "DQ_DUP_PK", 120, "REJECT", "Exact duplicate OrderIDs quarantined")

    # 1e. Invalid date rows (hard-rejected)
    bad_dates = pos_df.sample(n=12, random_state=43).copy()
    bad_dates["OrderID"] = [f"BAD-DT-{i:04d}" for i in range(1, 13)]
    bad_dates["OrderDate"] = "2026-02-30"
    record("raw_pos_sales", "Invalid calendar date (2026-02-30)", "DQ_INVALID_DATE", 12, "REJECT", "Invalid dates quarantined")

    # 1f. Fat-finger RM 99,999 outliers (hard-rejected)
    outliers = pos_df.sample(n=5, random_state=44).copy()
    outliers["OrderID"] = [f"BAD-OUT-{i:04d}" for i in range(1, 6)]
    outliers["GrossSalesRM"] = "99999.00"
    outliers["NetSalesRM"] = "99999.00"
    record("raw_pos_sales", "Extreme POS outlier RM 99,999", "DQ_OUTLIER_BOUNDS", 5, "REJECT", "Outliers > RM 5,000 quarantined")

    # 1g. Negative price / invalid Casa (hard-rejected)
    bad_neg = pos_df.sample(n=6, random_state=45).copy()
    bad_neg["OrderID"] = [f"BAD-NEG-{i:04d}" for i in range(1, 7)]
    bad_neg["NetSalesRM"] = "-45.00"
    record("raw_pos_sales", "Negative NetSalesRM", "DQ_OUTLIER_BOUNDS", 6, "REJECT", "Negative net sales quarantined")

    bad_emp = pos_df.sample(n=4, random_state=46).copy()
    bad_emp["OrderID"] = [f"BAD-EMP-{i:04d}" for i in range(1, 5)]
    bad_emp["EmployeeID"] = "EMP-9999"
    record("raw_pos_sales", "Orphan EmployeeID FK", "DQ_FK_EMPLOYEE", 4, "REJECT", "Unmapped EmployeeID quarantined")

    pos_out = pd.concat([pos_df, dup_rows, bad_dates, outliers, bad_neg, bad_emp], ignore_index=True)
    pos_out.to_csv(pos_path, index=False)

    # 2. POS Line Items defects: zero/negative price & orphan MenuItemID
    li_path = raw_dir / "raw_pos_line_items.csv"
    li_df = pd.read_csv(li_path, dtype=str)
    bad_li_price = li_df.sample(n=8, random_state=47).copy()
    bad_li_price["OrderLineID"] = [f"BAD-LIP-{i:04d}" for i in range(1, 9)]
    bad_li_price["UnitPriceRM"] = "-12.50"
    bad_li_menu = li_df.sample(n=5, random_state=48).copy()
    bad_li_menu["OrderLineID"] = [f"BAD-LIM-{i:04d}" for i in range(1, 6)]
    bad_li_menu["MenuItemID"] = "MNU-999"
    record("raw_pos_line_items", "Negative UnitPriceRM", "DQ_OUTLIER_BOUNDS", 8, "REJECT", "Negative unit prices quarantined")
    record("raw_pos_line_items", "Orphan MenuItemID", "DQ_FK_MENU", 5, "REJECT", "Unknown MenuItemID quarantined")
    pd.concat([li_df, bad_li_price, bad_li_menu], ignore_index=True).to_csv(li_path, index=False)

    # 3. Purchases defects: duplicate POs & missing SupplierID
    po_path = raw_dir / "raw_purchases.csv"
    po_df = pd.read_csv(po_path, dtype=str)
    dup_po = po_df.sample(n=15, random_state=49).copy()
    bad_sup = po_df.sample(n=5, random_state=50).copy()
    bad_sup["PO_LineID"] = [f"BAD-SUP-{i:04d}" for i in range(1, 6)]
    bad_sup["SupplierID"] = ""
    record("raw_purchases", "Duplicate PO_LineID", "DQ_DUP_PK", 15, "REJECT", "Duplicate PO lines quarantined")
    record("raw_purchases", "Missing SupplierID", "DQ_FK_SUPPLIER", 5, "REJECT", "Blank SupplierID quarantined")
    pd.concat([po_df, dup_po, bad_sup], ignore_index=True).to_csv(po_path, index=False)

    # 4. Inventory Movements defects: UOM aliases, invalid UOM, orphan SKU, negative non-return qty
    mov_path = raw_dir / "raw_inventory_movements.csv"
    mov_df = pd.read_csv(mov_path, dtype=str)
    g_idx = mov_df.index[mov_df["RecipeUOM"] == "g"].to_numpy()
    if len(g_idx) >= 40:
        pick = rng.choice(g_idx, size=40, replace=False)
        mov_df.loc[pick[:20], "RecipeUOM"] = "gm"
        mov_df.loc[pick[20:], "RecipeUOM"] = "Gram"
        record("raw_inventory_movements", "UOM alias mismatch (gm / Gram)", "STD_UOM", 40, "AUTO_REPAIR", "Standardized gm/Gram -> g")

    bad_sku = mov_df.sample(n=6, random_state=51).copy()
    bad_sku["MovementID"] = [f"BAD-SKU-{i:04d}" for i in range(1, 7)]
    bad_sku["SKU_ID"] = "SKU-9999"
    bad_uom = mov_df.sample(n=4, random_state=52).copy()
    bad_uom["MovementID"] = [f"BAD-UOM-{i:04d}" for i in range(1, 5)]
    bad_uom["RecipeUOM"] = "UNKNOWN_UOM"
    bad_qty = mov_df.sample(n=5, random_state=53).copy()
    bad_qty["MovementID"] = [f"BAD-NQTY-{i:04d}" for i in range(1, 6)]
    bad_qty["MovementType"] = "RECEIVE"
    bad_qty["QuantityRecipeUOM"] = "-50.0"
    record("raw_inventory_movements", "Orphan SKU_ID (SKU-9999)", "DQ_FK_SKU", 6, "REJECT", "Unmapped SKU_ID quarantined")
    record("raw_inventory_movements", "Invalid RecipeUOM", "DQ_INVALID_UOM", 4, "REJECT", "Unrecognized UOM quarantined")
    record("raw_inventory_movements", "Negative Qty on non-return RECEIVE", "DQ_NEG_NON_RETURN", 5, "REJECT", "Negative RECEIVE qty quarantined")
    pd.concat([mov_df, bad_sku, bad_uom, bad_qty], ignore_index=True).to_csv(mov_path, index=False)

    # 5. P&L unbalanced GL journal batch (hard-rejected)
    pnl_path = raw_dir / "raw_pnl.csv"
    pnl_df = pd.read_csv(pnl_path, dtype=str)
    bad_pnl = pnl_df.sample(n=3, random_state=54).copy()
    bad_pnl["JournalBatchID"] = "JRN-UNBAL-999"
    bad_pnl["IsBalanced"] = "False"
    bad_pnl["ActualRM"] = "12345.67"
    record("raw_pnl", "Unbalanced GL Journal Batch", "DQ_UNBALANCED_PNL", 3, "REJECT", "Unbalanced GL batch quarantined")
    pd.concat([pnl_df, bad_pnl], ignore_index=True).to_csv(pnl_path, index=False)

    # 6. Operational exceptions preserved in clean data (caught by audit/reconciliation)
    record("raw_inventory_daily_snapshot", "Unlogged outbound transfer causing negative SysClosing", "OP_NEG_STOCK", 1, "EXCEPTION_FLAG", "BTG SKU-004 negative SysClosing in FY2027 P10 flagged in Exception Register")
    record("raw_production", "Missing production shift logs (2 shifts)", "OP_MISSING_SHIFT", 2, "EXCEPTION_FLAG", "CLF 2026-11-14 & SBJ 2026-11-22 missing production rows flagged in DQ Scorecard")

    manifest_path = ref_dir / "injected_defects_expected.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest

"""Deterministic data standardization, cleaning, and quarantine pipeline."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

import numpy as np
import pandas as pd

from python.cleaning.quarantine_manager import QuarantineManager
from python.utils.config_loader import (
    load_settings,
    load_source_mapping,
    load_validation_rules,
    resolve_path,
)
from python.utils.logger import get_logger


def _parse_mixed_dates(series: pd.Series, formats: List[str]) -> Tuple[pd.Series, int]:
    """Parse ISO dates fast, then fallback formats only on failed entries."""
    s = series.astype(str).str.strip()
    parsed = pd.to_datetime(s, format=formats[0], errors="coerce")
    repaired_count = 0
    for fmt in formats[1:]:
        mask = parsed.isna() & s.notna() & (s != "") & (s != "nan")
        if not mask.any():
            break
        sub = pd.to_datetime(s[mask], format=fmt, errors="coerce")
        hit = sub.notna()
        if hit.any():
            repaired_count += int(hit.sum())
            parsed.loc[sub.index[hit]] = sub[hit]
    return parsed, repaired_count


def _standardize_casa(df: pd.DataFrame, col: str, alias_map: Dict[str, str]) -> Tuple[pd.Series, int]:
    raw_clean = df[col].fillna("").astype(str).str.strip().str.upper()
    mapped = raw_clean.map(alias_map)
    repaired = int(((raw_clean != mapped) & mapped.notna()).sum())
    return mapped, repaired


def _standardize_channel(df: pd.DataFrame, col: str, alias_map: Dict[str, str], id_map: Dict[str, int]) -> Tuple[pd.Series, pd.Series, int]:
    raw_clean = df[col].fillna("").astype(str).str.strip().str.upper()
    code = raw_clean.map(alias_map)
    canon_names = {"EAT_IN": "Eat In", "TAKE_AWAY": "Take Away", "DELIVERY": "Partner Delivery"}
    repaired = int(((df[col].fillna("").astype(str).str.strip() != code.map(canon_names)) & code.notna()).sum())
    ch_id = code.map(id_map)
    return code, ch_id, repaired


def _standardize_uom(df: pd.DataFrame, col: str, uom_map: Dict[str, str]) -> Tuple[pd.Series, int]:
    raw = df[col].fillna("").astype(str).str.strip()
    mapped = raw.str.upper().map(uom_map)
    repaired = int(((raw != mapped) & mapped.notna()).sum())
    return mapped, repaired


class DataCleaner:
    """Runs cleaning & quarantine across all discovered raw domain tables."""

    def __init__(self, run_id: str) -> None:
        self.run_id = run_id
        self.settings = load_settings()
        self.mapping = load_source_mapping()
        self.rules = load_validation_rules()
        self.qm = QuarantineManager(run_id)
        self.logger = get_logger("data_cleaner", run_id=run_id)
        self.staging_dir = resolve_path(self.settings["paths"]["staging_dir"])
        self.staging_dir.mkdir(parents=True, exist_ok=True)
        self.ref_dir = resolve_path(self.settings["paths"]["reference_dir"])
        self.audit: Dict[str, Any] = {"run_id": run_id, "domains": {}, "summary": {}}

        # Load reference FK sets
        self.valid_casas: Set[str] = set(pd.read_csv(self.ref_dir / "dim_casa.csv")["CasaID"])
        self.valid_skus: Set[str] = set(pd.read_csv(self.ref_dir / "dim_inventory_item.csv")["SKU_ID"])
        self.valid_menus: Set[str] = set(pd.read_csv(self.ref_dir / "dim_menu_item.csv")["MenuItemID"])
        self.valid_preps: Set[str] = set(pd.read_csv(self.ref_dir / "dim_prep_item.csv")["PrepItemID"])
        self.valid_sups: Set[str] = set(pd.read_csv(self.ref_dir / "dim_supplier.csv")["SupplierID"])
        self.valid_emps: Set[str] = set(pd.read_csv(self.ref_dir / "dim_employee.csv")["EmployeeID"])
        self.valid_gls: Set[str] = set(pd.read_csv(self.ref_dir / "dim_gl_account.csv")["GLAccountID"])
        self.valid_dates_df = pd.read_csv(self.ref_dir / "dim_date.csv")
        self.date_to_key: Dict[str, int] = dict(
            zip(self.valid_dates_df["FullDate"].astype(str), self.valid_dates_df["DateKey"].astype(int))
        )
        slot_df = pd.read_csv(self.ref_dir / "dim_time_slot.csv")
        self.slot_to_key: Dict[str, int] = dict(zip(slot_df["StartTime"], slot_df["TimeSlotKey"].astype(int)))

    def _drop_and_quarantine(self, domain: str, df: pd.DataFrame, bad_mask: pd.Series, rule_id: str, reason: str) -> pd.DataFrame:
        if bad_mask.any():
            self.qm.quarantine(domain, df.loc[bad_mask], rule_id, reason)
            return df.loc[~bad_mask].copy()
        return df

    def clean_all(self, raw_files: Dict[str, Path]) -> Dict[str, Path]:
        """Clean every discovered raw CSV and write Parquet files to data/staging/."""
        staged: Dict[str, Path] = {}
        total_in = 0
        total_clean = 0
        total_rep = 0
        total_rej = 0

        for domain, path in raw_files.items():
            self.logger.info("Cleaning %s from %s...", domain, path.name)
            df = pd.read_csv(path, low_memory=False)
            n_in = len(df)
            repaired = 0
            rule_cfg = self.rules["schema_rules"][domain]
            pk_cols = rule_cfg["primary_key"]

            # 0. Pre-PK domain rules (e.g. unbalanced GL journal batches must be logged as DQ_UNBALANCED_PNL before PK dedup)
            if domain == "raw_pnl":
                unbal = df["IsBalanced"].astype(str).str.lower().isin(["false", "0", "no"])
                df = self._drop_and_quarantine(domain, df, unbal, "DQ_UNBALANCED_PNL", "Unbalanced GL journal batch")

            # 1. Deduplicate on PK
            dup_mask = df.duplicated(subset=pk_cols, keep="first")
            df = self._drop_and_quarantine(domain, df, dup_mask, "DQ_DUP_PK", f"Duplicate primary key {pk_cols}")

            # 2. Standardize & validate Dates
            for dcol in rule_cfg.get("date_columns", []):
                parsed, rep = _parse_mixed_dates(df[dcol], self.mapping["date_formats"])
                repaired += rep
                bad_dt = parsed.isna()
                df = self._drop_and_quarantine(domain, df, bad_dt, "DQ_INVALID_DATE", f"Unparseable date in {dcol}")
                iso_str = parsed.loc[df.index].dt.strftime("%Y-%m-%d")
                out_range = ~iso_str.isin(self.date_to_key)
                df = self._drop_and_quarantine(domain, df, out_range, "DQ_DATE_OUT_OF_CALENDAR", f"Date outside DimDate in {dcol}")
                df[dcol] = parsed.loc[df.index].dt.strftime("%Y-%m-%d")

            # 3. Standardize CasaCode -> CasaID
            if "CasaCode" in df.columns:
                mapped_casa, rep_c = _standardize_casa(df, "CasaCode", self.mapping["casa_aliases"])
                repaired += rep_c
                bad_casa = mapped_casa.isna() | ~mapped_casa.isin(self.valid_casas)
                df = self._drop_and_quarantine(domain, df, bad_casa, "DQ_INVALID_CASA", "Unrecognized CasaCode")
                df["CasaID"] = mapped_casa.loc[df.index]

            # 4. Standardize ChannelRaw -> ChannelID
            if "ChannelRaw" in df.columns:
                ch_code, ch_id, rep_ch = _standardize_channel(
                    df, "ChannelRaw", self.mapping["channel_aliases"], self.mapping["channel_ids"]
                )
                repaired += rep_ch
                bad_ch = ch_id.isna()
                df = self._drop_and_quarantine(domain, df, bad_ch, "DQ_INVALID_CHANNEL", "Unrecognized ChannelRaw")
                df["ChannelID"] = ch_id.loc[df.index].astype(int)

            # 5. Standardize UOMs
            for ucol in ("RecipeUOM", "PurchaseUOM"):
                if ucol in df.columns:
                    mapped_u, rep_u = _standardize_uom(df, ucol, self.mapping["uom_aliases"])
                    repaired += rep_u
                    allowed_u = set(self.rules["master_integrity_rules"]["allowed_uom_set"])
                    bad_u = mapped_u.isna() | ~mapped_u.isin(allowed_u)
                    df = self._drop_and_quarantine(domain, df, bad_u, "DQ_INVALID_UOM", f"Unrecognized UOM in {ucol}")
                    df[ucol] = mapped_u.loc[df.index]

            # 6. Numeric bounds checks
            for ncol, bnd in rule_cfg.get("numeric_bounds", {}).items():
                if ncol in df.columns:
                    vals = pd.to_numeric(df[ncol], errors="coerce")
                    bad_num = vals.isna() | (vals < float(bnd["min"])) | (vals > float(bnd["max"]))
                    df = self._drop_and_quarantine(
                        domain, df, bad_num, "DQ_OUTLIER_BOUNDS",
                        f"{ncol} outside bounds [{bnd['min']}, {bnd['max']}]"
                    )
                    df[ncol] = pd.to_numeric(df[ncol])

            # 7. Domain-specific FK, Imputation & Business Rules
            if domain == "raw_pos_sales":
                blank_cust = df["CustomerID"].isna() | (df["CustomerID"].astype(str).str.strip() == "")
                if blank_cust.any():
                    repaired += int(blank_cust.sum())
                    df.loc[blank_cust, "CustomerID"] = self.mapping["default_fallbacks"]["anonymous_customer_id"]
                bad_emp = ~df["EmployeeID"].astype(str).isin(self.valid_emps)
                df = self._drop_and_quarantine(domain, df, bad_emp, "DQ_FK_EMPLOYEE", "Orphan EmployeeID")
                df["DateKey"] = df["OrderDate"].map(self.date_to_key).astype(int)
                df["TimeSlotKey"] = df["SlotTime"].astype(str).str.strip().map(self.slot_to_key).astype(int)
                df["IsVoided"] = df["IsVoided"].astype(bool)
                df["IsValidOrder"] = ~df["IsVoided"] & (df["NetSalesRM"] >= 0)

            elif domain == "raw_pos_line_items":
                bad_menu = ~df["MenuItemID"].astype(str).isin(self.valid_menus)
                df = self._drop_and_quarantine(domain, df, bad_menu, "DQ_FK_MENU", "Orphan MenuItemID")
                df["DateKey"] = df["OrderDate"].map(self.date_to_key).astype(int)

            elif domain == "raw_purchases":
                bad_sup = df["SupplierID"].isna() | ~df["SupplierID"].astype(str).isin(self.valid_sups)
                df = self._drop_and_quarantine(domain, df, bad_sup, "DQ_FK_SUPPLIER", "Missing/Orphan SupplierID")
                bad_sku = ~df["SKU_ID"].astype(str).isin(self.valid_skus)
                df = self._drop_and_quarantine(domain, df, bad_sku, "DQ_FK_SKU", "Orphan SKU_ID")
                df["PO_DateKey"] = df["PO_Date"].map(self.date_to_key).astype(int)
                df["ExpectedDateKey"] = df["ExpectedDate"].map(self.date_to_key).astype(int)

            elif domain == "raw_goods_received":
                bad_sup = ~df["SupplierID"].astype(str).isin(self.valid_sups)
                df = self._drop_and_quarantine(domain, df, bad_sup, "DQ_FK_SUPPLIER", "Orphan SupplierID")
                bad_sku = ~df["SKU_ID"].astype(str).isin(self.valid_skus)
                df = self._drop_and_quarantine(domain, df, bad_sku, "DQ_FK_SKU", "Orphan SKU_ID")
                df["GRN_DateKey"] = df["GRN_Date"].map(self.date_to_key).astype(int)

            elif domain == "raw_inventory_movements":
                bad_sku = ~df["SKU_ID"].astype(str).isin(self.valid_skus)
                df = self._drop_and_quarantine(domain, df, bad_sku, "DQ_FK_SKU", "Orphan SKU_ID")
                qty = pd.to_numeric(df["QuantityRecipeUOM"], errors="coerce")
                bad_neg = qty.isna() | ((df["MovementType"] != "ADJUSTMENT") & (qty < 0))
                df = self._drop_and_quarantine(domain, df, bad_neg, "DQ_NEG_NON_RETURN", "Negative qty on non-adjustment movement")
                df["DateKey"] = df["MovementDate"].map(self.date_to_key).astype(int)

            elif domain == "raw_inventory_daily_snapshot":
                bad_sku = ~df["SKU_ID"].astype(str).isin(self.valid_skus)
                df = self._drop_and_quarantine(domain, df, bad_sku, "DQ_FK_SKU", "Orphan SKU_ID")
                df["DateKey"] = df["SnapshotDate"].map(self.date_to_key).astype(int)

            elif domain == "raw_production":
                bad_prep = ~df["PrepItemID"].astype(str).isin(self.valid_preps)
                df = self._drop_and_quarantine(domain, df, bad_prep, "DQ_FK_PREP", "Orphan PrepItemID")
                df["DateKey"] = df["ProductionDate"].map(self.date_to_key).astype(int)

            elif domain == "raw_labour_hours":
                df["DateKey"] = df["ShiftDate"].map(self.date_to_key).astype(int)

            elif domain == "raw_pnl":
                bad_gl = ~df["GLAccountID"].astype(str).isin(self.valid_gls)
                df = self._drop_and_quarantine(domain, df, bad_gl, "DQ_FK_GL", "Orphan GLAccountID")

            elif domain == "raw_customer_feedback":
                df["DateKey"] = df["FeedbackDate"].map(self.date_to_key).astype(int)
                df["TimeSlotKey"] = df["SlotTime"].astype(str).str.strip().map(self.slot_to_key).astype(int)

            elif domain == "raw_campaign_targets":
                df["DateKey"] = df["TargetDate"].map(self.date_to_key).astype(int)

            elif domain == "raw_sales_targets":
                df["DateKey"] = df["TargetDate"].map(self.date_to_key).astype(int)
                df["TimeSlotKey"] = df["SlotTime"].astype(str).str.strip().map(self.slot_to_key).astype(int)

            elif domain == "raw_manager_forecast_overrides":
                df["DateKey"] = df["ForecastDate"].map(self.date_to_key).astype(int)

            out_path = self.staging_dir / f"{domain.replace('raw_', 'stg_')}.parquet"
            df.to_parquet(out_path, index=False)
            staged[domain] = out_path

            n_clean = len(df)
            n_rej = self.qm.summary_counts.get(domain, 0)
            dq_pct = round(100.0 * n_clean / max(n_in, 1), 2)
            self.audit["domains"][domain] = {
                "input_rows": n_in,
                "cleaned_rows": n_clean,
                "auto_repaired_fields": repaired,
                "rejected_rows": n_rej,
                "pass_rate_pct": dq_pct,
            }
            total_in += n_in
            total_clean += n_clean
            total_rep += repaired
            total_rej += n_rej

        self.audit["summary"] = {
            "total_input_rows": total_in,
            "total_cleaned_rows": total_clean,
            "total_auto_repaired_fields": total_rep,
            "total_rejected_rows": total_rej,
            "overall_clean_yield_pct": round(100.0 * total_clean / max(total_in, 1), 4),
        }
        audit_path = resolve_path(self.settings["paths"]["outputs_logs_dir"]) / f"cleaning_audit_{self.run_id}.json"
        audit_path.parent.mkdir(parents=True, exist_ok=True)
        audit_path.write_text(json.dumps(self.audit, indent=2), encoding="utf-8")
        self.logger.info(
            "Cleaning finished: %s input -> %s clean (%s rejected, %s auto-repaired)",
            f"{total_in:,}", f"{total_clean:,}", f"{total_rej:,}", f"{total_rep:,}",
        )
        return staged

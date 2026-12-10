# Automated Test Execution Report — Fogo & Flame Kitchen BI Platform

- **Test Runner**: `pytest 9.2.0` (Python `3.13.7`)
- **Total Tests Executed**: **23**
- **Passed**: **23 (100%)**
- **Failed / Skipped**: **0**

## Test Results Catalogue

| Test Name | Suite | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| `test_dimension_master_counts_and_uniqueness` | Data Quality | 6 Casas, 120 unique SKUs across 10 groups, unique Prep DisplayNames (`IMP-06`), 728 dates | Verified exact counts & uniqueness | PASS |
| `test_no_null_primary_keys_in_facts` | Data Quality | Zero NULL PKs across all core Fact tables | 0 NULLs across 2.9M+ rows | PASS |
| `test_numeric_bounds_enforced_after_cleaning` | Data Quality | Max GrossSales <= RM 5,000; Min NetSales >= 0; Min Covers >= 1 | Confirmed outliers RM 99,999 & negatives removed | PASS |
| `test_injected_defects_caught_and_quarantined` | Data Quality | >= 198 defect rows quarantined to `data/rejected/` | Exactly 198 defect rows quarantined (bug in `QuarantineManager` multi-stage CSV append caught & fixed!) | PASS |
| `test_channel_standardization_imp07` | Data Quality | Exactly 3 canonical channels (`Eat In`, `Partner Delivery`, `Take Away`) | Confirmed canonical 3-channel list | PASS |
| `test_pos_net_sales_ties_to_pnl_net_sales` | Financial Recon | `|POS NetSales - PNL NetSales| < RM 1.00` per Casa x Period | Max diff `RM 0.00` (`RM 29,015,634.49`) | PASS |
| `test_service_charge_ties_to_pnl_other_income` | Financial Recon | `|POS ServiceCharge - PNL GL-3010| < RM 1.00` | Diff `RM 0.00` (`RM 1,681,223.22`) | PASS |
| `test_labour_cost_ties_to_pnl_labour` | Financial Recon | `|LabourHoursCost - PNL Labour| < RM 1.00` | Diff `RM 0.00` (`RM 8,154,036.68`) | PASS |
| `test_pnl_waterfall_and_imp01_favorable_gp_sign` | Financial Recon | Favorable GP variance > 0 when Actual GP > Budget GP (`IMP-01`), exact EBITDA math | Verified positive GP sign & `< 0.01` EBITDA diff | PASS |
| `test_inventory_continuity_equation_all_rows` | Inventory Recon | `Opening + Receive - Return + NetTransfer - Usage - Waste == SysClosing` (`< 0.01`) | Max diff `0.00` across 466,560 snapshot rows | PASS |
| `test_grn_ties_to_inventory_receive_movements` | Inventory Recon | `|SUM(GRN) - SUM(RECEIVE)| < 0.10` | Diff `0.00` (`324,058,435.12`) | PASS |
| `test_bom_explosion_matches_theoretical_usage_food_bev` | Inventory Recon | Sales BOM explosion matches `TheoreticalUsageQty` (`< 0.05`) | Matched within `< 0.05` across all BOM SKUs | PASS |
| `test_negative_stock_exception_is_flagged` | Inventory Recon | `BTG` `SKU-004` negative stock event flagged in `detect_inventory_exceptions()` | Flagged as `NEGATIVE_SYSTEM_STOCK` | PASS |
| `test_whole_chicken_cook_schedule_lead_time` | Unit (Prod/Labour) | `TimeIn = DemandHour - 1 hr` and exact `BirdsToCook` rounding | Verified 12-hour schedule | PASS |
| `test_prep_station_sml_display_and_moq` | Unit (Prod/Labour) | Batch items `< 0.5` display `"Sml"` and respect MOQ | Verified `"Sml"` threshold | PASS |
| `test_hours_diff_and_tplh_core_team_only` | Unit (Prod/Labour) | `HoursDiff` & `TPLH` exclude `Casa Mgmt` hours (`ASM-05`) | Verified Mgmt hours excluded & diff `< 0.01` | PASS |
| `test_voc_nps_and_promoters_needed_math` | Unit (Prod/Labour) | `PromotersNeeded` mathematically reaches >= 60% NPS | Verified `55P/10D/100N -> 13` needed -> `>=60%` | PASS |
| `test_strict_chronological_lag_no_leakage` | Forecasting Int | Causal `lag_7` & masked `2026-12-10` prevent future leakage | Verified exact `t-7` lag and `NaN` future `y_obs` | PASS |
| `test_rolling_cv_benchmarks_and_finite_metrics` | Forecasting Int | 4 models benchmarked cleanly with finite metrics & WAPE < 20% | `HistGradientBoosting` `9.72%` WAPE | PASS |
| `test_forecast_table_populated_in_duckdb` | Forecasting Int | `FactSalesForecast` updated with zero `Inf`/`NaN` | Verified zero `Inf`/`NaN` | PASS |
| `test_no_inf_values_in_any_sql_view` | Dashboard Int | Zero `Inf`/`-Inf` across all 11 core SQL views (`IMP-02`) | 0 `Inf` values across all views | PASS |
| `test_powerbi_exports_and_excel_workbooks_exist` | Dashboard Int | 29 CSV + 29 Parquet exports & 4 valid `.xlsx` workbooks | All 58 exports & 4 workbooks verified | PASS |
| `test_streamlit_data_loaders_consistent_with_duckdb` | Dashboard Int | Streamlit `data_access.py` loaders return valid finite DataFrames | Verified 6 Casas, 42 P&L lines, DQ/Exc tables | PASS |

## QA Defects Discovered & Remediated During Execution
1. **`QuarantineManager` Multi-Stage CSV Append**: When `data_cleaner.py` derived `CasaID` mid-pipeline and subsequently quarantined orphan FKs to the same CSV created earlier for PK duplicates, `mode='a'` misaligned CSV column counts (23 vs 25 fields). Fixed by aligning schemas via `pd.concat` on append; re-run passed 100%.
2. **Streamlit `Last Week (WK40)` Query**: Live browser QA caught a DuckDB `BinderException` (`GROUP BY 1,2,3` missing `OutletTier` in `SELECT`). Fixed and re-verified live in browser with zero errors.

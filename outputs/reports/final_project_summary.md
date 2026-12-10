# Final Project Executive Summary — Fogo & Flame Kitchen BI Platform

## 1. Platform Delivery Summary
Built and verified an end-to-end Restaurant Management Analytics & Business Intelligence platform for **Fogo & Flame Kitchen Sdn. Bhd.** (6 Klang Valley & Selangor Casas across 3 volume tiers, covering `FY2026` and `FY2027` through `2026-12-10 16:00`).

> **Note**: All financial, operational, and customer figures are synthetic demonstration data (`seed=42`) engineered for full cross-domain reconciliation.

## 2. Verified Pipeline & Quality Metrics

| Metric / Verification Area | Verified Outcome |
| :--- | :--- |
| **Raw Input Rows Processed** | `3,172,855` rows across 13 domain feeds |
| **Clean Rows Loaded to Warehouse** | `3,172,657` rows (`99.9938%` clean yield) |
| **Defects Quarantined (`data/rejected/`)** | `198` injected defect rows caught (100% of manifest, zero silent drops) |
| **Fields Auto-Repaired** | `335` standardized aliases, date formats & `WALKIN` fallbacks |
| **Warehouse Data Quality Score** | `100.00%` across 16 audited Star Schema tables |
| **Cross-Module Reconciliation (`6 SQL Checks`)** | **100% PASS** (`0.00` diff on POS-to-P&L Net Sales `RM 29,015,634.49`, Service Charge `RM 1,681,223.22`, Labour `RM 8,154,036.68`, Inventory Continuity, and GRN-to-Receive) |
| **120-SKU Catalog & Master Governance** | `120` unique SKUs across 10 full-restaurant categories (`IMP-05`), `35` unique Prep Items (`IMP-06`) |
| **Best Forecasting Model (4-Fold CV)** | `HistGradientBoosting` (**WAPE `9.72%`** vs Baseline `11.76%`), Manager Override WAPE **`8.56%`** (`FVA = +1.17 pp`) |
| **`FY2027 P10` Group P&L Snapshot** | Net Sales `RM 1,261.3K`, GP w/o SC `RM 809.9K` (`64.2%`), GP w/ SC `RM 888.8K` (`70.5%`), EBITDA `RM 86.8K` (`6.9%`) |
| **`FY2027` Customer VoC (`7,919` surveys)** | NPS `53.69%`, Top-Box Service Quality `63.16%**`, Food Quality `65.84%**` |
| **Automated Test Suite (`pytest -v`)** | **23 / 23 PASSED (100%)** |
| **Serving Deliverables Generated** | DuckDB Warehouse (15 Dims, 14 Facts, 12 Views), 29 Power BI CSV+Parquet files, 8 `.dax` files, `.pq` M scripts, JSON theme, 22-page Assembly Guide, 4 formula-driven Excel workbooks, 4 branded PDFs, and 10-page Streamlit companion app |

# Fogo & Flame Kitchen BI Platform

End-to-end Multi-Branch Restaurant Operations, Financial P&L, 120-SKU Inventory, Kitchen Production Planning, Workforce (`TPLH`), Customer VoC (`HWI4Y`), and Leakage-Free Demand Forecasting platform built for **Fogo & Flame Kitchen Sdn. Bhd.** (6 Klang Valley & Selangor outlets).

> **Note**: Powered by a deterministic (`seed=42`) 2-year synthetic dataset (`FY2026` + `FY2027` through `2026-12-10 16:00`) with intentional, quarantined raw defects and exact cross-module reconciliation.

---

## Key Verified Metrics (Latest Full Run)
- **Records Processed**: `3,172,855` raw input rows → `3,172,657` clean rows (`198` quarantined to `data/rejected/`, `335` auto-repaired, **`100.00%`** Warehouse DQ Score).
- **Cross-Module Reconciliation**: **6 / 6 PASS (`0.00` diff)** — POS Net Sales (`RM 29,015,634.49`) == P&L Net Sales; Service Charge (`RM 1,681,223.22`) == `GL-3010`; Labour Cost (`RM 8,154,036.68`) == P&L Labour; Inventory Continuity == `0.00`; GRN == Inventory `RECEIVE`.
- **Forecasting Benchmark (4-Fold Rolling CV)**: **`HistGradientBoosting`** (`9.72%` WAPE) beat `RidgeCalendar` (`9.83%`), `HoltWintersETS` (`10.64%`), and `SeasonalNaive4W` (`11.76%`); Manager Overrides yielded **`8.56%` WAPE (`+1.17 pp` FVA)**.
- **Automated Test Suite**: **`23 / 23` `pytest` checks PASSED (100%)**.

---

## Architecture Overview

1. **Ingestion & Governance (`python/ingestion/`, `python/cleaning/`)**: Schema validation (`validation_rules.yaml`), alias/date/UOM standardization (`source_mapping.yaml`), and zero-silent-discard quarantine (`data/rejected/`).
2. **DuckDB Star Schema (`database/fogo_flame_bi.duckdb`)**: 15 Dimensions (120 SKUs across 10 categories, 45 menu items, 35 unique-name prep items, 42 GL accounts, 728 fiscal calendar days) + 14 Facts + 12 SQL views.
3. **Analytics & Forecasting (`python/analytics/`, `python/forecasting/`)**: Recipe BOM costing & Menu Engineering, P&L 5-card commentary engine, Whole Chicken 1-hr lead-time & 4-station prep planner, `TPLH` Tier benchmarks, `HWI4Y` NPS Target Tracker, and rolling-origin ML forecasting.
4. **Power BI Implementation Pack (`powerbi/`)**: 29 clean CSV/Parquet tables (`data/processed/powerbi_export/`), modular Power Query `.pq` scripts, 8 `.dax` files, JSON theme (`fogo_flame_theme.json`), ERD, and 22-page PBIX Assembly Guide.
5. **Excel & PDF Deliverables (`excel/reports/`, `outputs/reports/`)**: 4 formula-driven `openpyxl` workbooks and 4 corporate `fpdf2` PDF reports.
6. **Companion Web Dashboard (`dashboards/web_dashboard/app.py`)**: 10-module Streamlit + Plotly app reading directly from DuckDB.

---

## Quickstart Commands

```powershell
# 1. Activate workspace
cd C:\Users\USER\.gemini\antigravity\scratch\fogo-flame-restaurant-bi

# 2. Run full 15-step pipeline (generate data, clean, load DuckDB, forecast, reconcile, export Power BI/Excel/PDF)
.venv\Scripts\python.exe automation\run_pipeline.py --mode full

# 3. Run incremental drop refresh
.venv\Scripts\python.exe automation\run_pipeline.py --mode incremental --drop-dir data\raw\incoming

# 4. Execute full automated test suite
.venv\Scripts\python.exe -m pytest -v

# 5. Launch companion Streamlit web dashboard
.venv\Scripts\streamlit.exe run dashboards\web_dashboard\app.py
```

---

## Documentation Index
- [Data Contract](file:///C:/Users/USER/.gemini/antigravity/scratch/fogo-flame-restaurant-bi/docs/architecture/data_contract.md) & [System Architecture](file:///C:/Users/USER/.gemini/antigravity/scratch/fogo-flame-restaurant-bi/docs/architecture/system_architecture.md)
- [Screenshot Analysis & Improvements (`IMP-01`–`IMP-09`)](file:///C:/Users/USER/.gemini/antigravity/scratch/fogo-flame-restaurant-bi/docs/business_requirements/screenshot_analysis_and_improvements.md)
- [KPI Catalogue](file:///C:/Users/USER/.gemini/antigravity/scratch/fogo-flame-restaurant-bi/docs/kpi_definitions/kpi_catalogue.md) & [Power BI Assembly Guide](file:///C:/Users/USER/.gemini/antigravity/scratch/fogo-flame-restaurant-bi/powerbi/assembly_guide/pbix_assembly_guide.md)
- [Reconciliation Report](file:///C:/Users/USER/.gemini/antigravity/scratch/fogo-flame-restaurant-bi/outputs/reports/reconciliation_report.md) | [Test Execution Report](file:///C:/Users/USER/.gemini/antigravity/scratch/fogo-flame-restaurant-bi/outputs/reports/test_execution_report.md) | [Portfolio Case Study](file:///C:/Users/USER/.gemini/antigravity/scratch/fogo-flame-restaurant-bi/docs/portfolio/portfolio_case_study.md)

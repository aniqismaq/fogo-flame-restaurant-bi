# Fogo & Flame Kitchen — Multi-Outlet Restaurant Analytics & BI Platform

An end-to-end Restaurant Management Analytics & Business Intelligence platform for **Fogo & Flame Kitchen Sdn. Bhd.**, a simulated 6-outlet Malaysian flame-grilled chicken casual-dining group.

- **Live Interactive Dashboard**: https://fogo-flame-restaurant-bi.streamlit.app/
- **Portfolio Case Study**: https://aniqismaq.vercel.app/projects/fogo-flame-restaurant-bi

> **Demonstration Data Note**: Powered by a reproducible 2-year simulated dataset (`March 2025 – December 2026`, `seed=42`) with intentional raw data defects injected to prove automated cleaning, quarantine, and accounting tie-outs.

---

## Verified Highlights
- **Data Cleaning & Quality**: `3,172,855` raw rows → `3,172,657` clean records (`198` bad rows quarantined to `data/rejected/`, `335` formatting/branch/unit inconsistencies auto-repaired, **`100.00%`** warehouse completeness).
- **Zero-Gap Financial & Stock Tie-Outs**: **6 / 6 automated accounting checks pass (`0.00` variance)** across POS Till Sales (`RM 29,015,634.49`), 10% Dine-In Service Charge (`RM 1,681,223.22`), Staff Payroll (`RM 8,154,036.68`), Daily Stock Continuity (`466,560` snapshots), and Supplier Deliveries.
- **Full-Restaurant Inventory (120 Items)**: Tracks fresh poultry, frozen goods, fresh produce, dry pantry/sauces, beverages, packaging, cleaning chemicals, sanitation tools, kitchen consumables, and staff uniforms.
- **Sales Forecasting**: Benchmarked 4 forecasting methods across 4 historical test windows; **Gradient Boosted Trees** achieved **`9.72%`** average error (vs. `11.76%` 4-week baseline), and Store Manager holiday adjustments improved accuracy to **`8.56%`** (`+1.17` percentage points).
- **Automated Verification**: **`23 / 23` `pytest` checks pass (100%)**.

---

## Platform Components

1. **Automated Data Pipeline (`automation/run_pipeline.py`)**: Validates schemas, repairs inconsistent branch/channel/unit names, quarantines invalid records, loads DuckDB, runs analytics & forecasting, exports Power BI files, and builds Excel & PDF packs.
2. **DuckDB Warehouse (`database/`)**: 15 master tables, 14 operational/financial fact tables, 12 analytical views, and 6 SQL reconciliation checks. Cold-starts automatically from Parquet exports on Streamlit Community Cloud.
3. **Interactive 10-Page Web App (`dashboards/web_dashboard/app.py`)**: Outlet Scorecard, Live Intraday Sales, Sales Forecasting & Accuracy, Daily Kitchen Prep Planner, Profit & Loss (P&L), 120-Item Inventory, Menu Profit & Suppliers, Promotions, Customer Feedback & Reviews, and Data Accuracy & Audit.
4. **Power BI Implementation Kit (`powerbi/`)**: 29 clean Parquet/CSV exports, parameterized Power Query M scripts, 8 modular DAX measure files, corporate JSON theme, Star Schema diagram, and 22-page Assembly Guide.
5. **Automated Excel & PDF Packs (`excel/reports/`, `outputs/reports/`)**: 4 formula-driven Excel workbooks (P&L Pack, 120-Item Stock Count, Dynamic Kitchen Prep Calculator, Manager Forecast Form) and 4 executive PDF reports.

---

## Quickstart Commands

```powershell
cd C:\Users\USER\.gemini\antigravity\scratch\fogo-flame-restaurant-bi

# Run full 15-step pipeline
.venv\Scripts\python.exe automation\run_pipeline.py --mode full

# Run automated test suite (23 checks)
.venv\Scripts\python.exe -m pytest -v

# Launch interactive web dashboard locally
.venv\Scripts\streamlit.exe run dashboards\web_dashboard\app.py
```

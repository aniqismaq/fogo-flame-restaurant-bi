# Dashboard & Excel User Guide

## 1. Launching the Companion Streamlit Dashboard
```powershell
cd C:\Users\USER\.gemini\antigravity\scratch\fogo-flame-restaurant-bi
.venv\Scripts\streamlit.exe run dashboards\web_dashboard\app.py
```
- Use the left sidebar to filter by **Fiscal Year**, **Fiscal Period**, and **Casa (Branch)** (`ALL` or any of the 6 Casas).
- Navigate across all 10 modules (`1. Casa Snapshot` through `10. Data Quality & Reconciliation`).
- On `4. Production Planning Guide`, adjust **Lunch Forecast (RM)**, **Dinner Forecast (RM)**, and **Whole Chicken UPT** to dynamically recalculate hourly cook schedules (`Time In = Demand Hour - 1 hr`) and 4-station prep batches.

## 2. Using the 4 Automated Excel Workbooks (`excel/reports/`)
1. `FogoFlame_Executive_PNL_Pack.xlsx`: Select `FiscalYear` (`B2`) and `FiscalPeriod` (`D2`) dropdowns on `Periodic_PNL_Summary` to update all `SUMIFS` actuals, budgets, `IMP-01` favorable variances, and waterfall totals.
2. `FogoFlame_Inventory_Count_and_Reconciliation.xlsx`: Enter physical counts in yellow column `O` (`ActualCountQty (Input)`) to recalculate `ClosingVarQty`, `TotalVarCost (RM)`, and `Shrinkage % of Sales`.
3. `FogoFlame_Daily_Production_Planning_Guide.xlsx`: Enter `Lunch` (`B4`) and `Dinner` (`B5`) sales forecasts to recalculate Whole Chicken birds and station prep (`"Sml"` appears automatically when `<0.5` batch/tray).
4. `FogoFlame_Manager_Forecast_Submission_Template.xlsx`: Update yellow override cells (`G`, `K`, `N`); `Cutoff Status` (`O`) validates Tuesday 17:00 deadline compliance.

## 3. Assembling the Power BI `.pbix` File
Follow `powerbi/assembly_guide/pbix_assembly_guide.md` using `data/processed/powerbi_export/`, `powerbi/power_query/*.pq`, `powerbi/dax/*.dax`, and `powerbi/themes/fogo_flame_theme.json`.

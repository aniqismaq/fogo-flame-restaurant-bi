# Fogo & Flame Kitchen — Power BI (.pbix) Assembly Guide

**Important Note on Deliverables**: Power BI Desktop `.pbix` is a proprietary binary container; rather than fabricating binary files, this repository supplies the complete export layer (`data/processed/powerbi_export/`), Power Query M scripts (`powerbi/power_query/*.pq`), verified DAX library (`powerbi/dax/*.dax`), valid JSON theme (`powerbi/themes/fogo_flame_theme.json`), and this exact 22-page assembly blueprint.

---

## Step-by-Step Build Instructions

1. Open **Power BI Desktop** → **View** → **Themes** → **Browse for themes** → select `powerbi/themes/fogo_flame_theme.json`.
2. **Home** → **Transform data** → **Manage Parameters** → create `pDataFolder` (`powerbi/power_query/pDataFolder.pq`).
3. Create `fnLoadExportTable` (`powerbi/power_query/fnLoadExportTable.pq`) and load all 15 Dimensions + 14 Facts from `data/processed/powerbi_export/`.
4. In **Model view**, configure all `1:*` single-direction relationships per `powerbi/model_documentation/star_schema_erd.md`. Mark `DimDate` as Date Table (`DimDate[FullDate]`).
5. Create a dedicated `_Measures` table and copy all 8 DAX files (`powerbi/dax/01_*` through `08_*`) into their respective Display Folders.
6. Build the 10 report modules / 22 pages using the left-rail bookmark navigation layout below (`16:9`, `1280×720`, canvas `#F8FAFC`).

---

## Report Pages Blueprint (10 Modules / 22 Pages)

### 1. Casa Snapshot (3 Pages: `Yesterday`, `Last Week`, `Dynamic`)
- **Audience**: Patraos, BMs, RSMs.
- **Visual Grid**:
  - Top Header Bar: `CasaName`, `PatraoName` + `PatraoTenureYears`, `OutletTier` badge, `WeeklyIncentiveTargetRM` gauge.
  - 3-Pillar Cards: **Commercial** (`Net Sales`, `Sales vs PTD Target %`, `Average Check`), **Brand** (`NPS %`, `Service Quality % **Rating 5 only`, `Food Quality % **Rating 5 only`, `Customer Delight Comps`), **People** (`TPLH *Core Team only`, `Tier Peer Avg TPLH`, `Hours Diff`, `Regular/OT Split`).
  - Bottom Matrix: Period × Weekday sales matrix (`Safe Sales Variance % Display` — zero `-Infinity`), `FT Ideal vs Actual` staffing bar, `Plan vs Actual Hours` waterfall.
- **Drill-Through**: Right-click `CasaName` → `Sales Detailed` or `Management P&L`.

### 2. Sales Overview (3 Pages: `Live Insights`, `Casa Detailed`, `Casa Daypart Detailed`)
- **Visual Grid**:
  - `Live Insights`: 30-minute intraday combo chart (`Net Sales (RM)` bars vs `PTD Target (RM)` & `Historical Avg Sales (RM)` lines), `Live Sales Coaching Narrative` card, `FP_Sales_Metric` switch (`Sales`/`TC`/`AC`), horizontal Channel Mix stacked bar (`Eat In` / `Take Away` / `Partner Delivery`), `Member TC %` & `Member AC (RM)` KPIs.
  - `Casa Detailed`: Period/Week/Date drill-down matrix comparing `Net Sales (RM)`, `PTD Target (RM)`, `Full Period Target (RM)`, and `Balance to Go Sales Target (RM)` (`IMP-03`).
  - `Casa Daypart Detailed`: 10:00–22:00 hourly bar chart with Malaysian `IsPublicHoliday`, `IsSchoolHoliday`, `FestivalName`, and `IsGovPayday` slicers.

### 3. Sales Forecast (2 Pages: `Manager Forecast`, `Historical Ref.`)
- **Visual Grid**:
  - `Manager Forecast`: Daily override table (`Original Sales Forecast`, `Manager Sales Forecast`, `TargetSalesRM`, `Forecast vs Target Variance %`, `AdjReason`, `Remarks`, `IsOnTimeTuesdaySubmission`), Special Days flag matrix.
  - `Historical Ref.`: `Original Forecast WAPE %`, `Manager Forecast WAPE %`, `Forecast Value Added (FVA pp)` bar by Casa, and Actual vs Forecast trend line.

### 4. Production Planning (2 Pages: `Production Planning Guide`, `Item Mapping`)
- **Visual Grid**:
  - `Production Planning Guide`: `Lunch` vs `Dinner` forecast split card, Hourly Whole Chicken Cook Schedule (`Time In = Demand Hour - 1 hr`, `BirdsToCook`), 4 station matrices (`Combi AM/PM`, `Core AM/Noon/PM`, `Other Lunch/Dinner`, `Thawing Total`) with `"Sml"` formatting for `<0.5` batch.
  - `Item Mapping`: Master reference table of all 35 unique `DisplayName` prep items (`IMP-06`), `PrepUOM`, `ShelfLifeLabel`, `MOQ`, `PrepMultiplier`, `LinkedSKU_ID`.

### 5. Management P&L (4 Pages: `Periodic`, `Year-To-Date`, `Period View (P1–P13)`, `Casas View`)
- **Visual Grid**:
  - Top KPI Cards: `PNL Net Sales (RM)`, `PNL GP without Service Charge (RM)`, `PNL GP with Service Charge (RM)`, `PNL EBITDA (Before LTIP & FOREX) (RM)` formatted in `'K` (`RM #,##0.0K`) with `Units in 'K` footnote.
  - Hierarchical P&L Matrix (`Level1Section` → `Level2Group` → `Level3LineItem`): Columns `Actual`, `% Net Sales`, `Budget`, `vs Bud` (using `PNL Favorable Variance vs Budget (RM)` so higher GP is green positive per `IMP-01`!), `vs LY`, `Balance to Go`.
  - Right Panel: 5 Dynamic Variance Commentary cards (`PNL Net Sales vs Bud Commentary`..`PNL NonControllable OPEX Commentary`).
  - Conditional Formatting: `#15803D` on `#DCFCE7` for Favorable (`>= 0`), `#B91C1C` on `#FEE2E2` for Unfavorable (`< 0`).

### 6. Inventory Detailed (1 Page)
- **Visual Grid**: `FP_Inventory_Unit_Toggle` (`Quantity` vs `Cost (RM)`), 3-level hierarchy (`H1_Category` / `H2_GroupName` / `H3_ConsolidatedName`), reconciliation matrix (`Inventory Opening`, `Receive`, `Return`, `Net Transfer`, `Theoretical Usage`, `Waste`, `Sys Closing`, `Actual Closing`, `Closing Variance`, `Total Variance`, `Shrinkage % of Net Sales`), Top 10 `Shrinkage %` bar chart, `DOH (Days)` & `Inventory Turnover` cards.

### 7. Inventory Master & Governance (1 Page)
- **Visual Grid**: Searchable 120-SKU catalog across all 10 categories (`DimInventoryItem`), `CountType` (`DAILY`/`WEEKLY`/`MONTHLY`), `HalalCertified` badge, plus drill-down to `FactItemUnitCost` (`IMP-05` branch-period cost & `GLAccountID`).

### 8. Campaign Tracker (2 Pages: `Live Insights`, `Overview`)
- **Visual Grid**: Active sub-campaign progress gauges (using `COALESCE` empty-state wrappers per `IMP-04`), `Campaign Actual Qty`, `Campaign Target Qty`, `Campaign vs Target %`, `Campaign Actual UPT` vs `Target UPT`, `Campaign Balance To Go %`, `Avg Qty per Day per Casa`, `IsSpecificCasa` badge.

### 9. HWI4Y Customer VoC (3 Pages: `Summary`, `Detailed Feedback`, `Compliments`)
- **Visual Grid**: `NPS Target Tracker Narrative` banner, `NPS %` gauge (60% target), `Service Quality % (**Rating 5 only)` & `Food Quality % (**Rating 5 only)` gauges, `Compliment Count` vs `Complaint Count` stacked bar, complaint category breakdown (`Food`, `SOS`, `Cleanliness`, `Comfort`, `Ordering`, `People`, `Others`), `FeedbackDaypart` donuts (`10am-3pm`/`3pm-6pm`/`6pm-10pm`), `FP_HWI4Y_Denominator` (`vs Guest Covers` vs `vs Net Sales`), searchable verbatim comments table.

### 10. Extension Modules (2 Pages: `Recipe & Purchasing`, `Data Quality & Reconciliation`)
- **Visual Grid**:
  - `Recipe & Purchasing`: Menu Engineering 4-quadrant scatter (`StandardMarginRM` × `UnitsSold`), `Theoretical Food Cost %` vs `Actual Food Cost %` clustered bar, Supplier Scorecard (`OTIF %`, `Purchase Price Variance (PPV RM)`, `Avg Lead Time`).
  - `Data Quality & Reconciliation`: Imported `data_quality_scorecard.csv` & `exception_register.csv` tables showing completeness %, quarantined defect counts, negative stock alerts, and tie-out status.

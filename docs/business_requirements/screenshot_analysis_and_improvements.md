# Screenshot Analysis, Reference-vs-Improvement Register & Assumptions

## 1. Reference Report Inventory (9 Reference Reports / 20 Pages + 3 Extensions)
1. **Casa Snapshot** (`Yesterday`, `Last Week`, `Dynamic`): 3-pillar scorecard (Commercial / Brand / People), Patrao tenure, SmartOps forecast & Weekly Incentive tracker, Tier-benchmarked `TPLH`/`NPS`/`Service`/`Food Quality`, `FT Ideal vs Actual`, `Plan vs Actual Hours` waterfall.
2. **Sales Overview** (`Live Insights`, `Casa Detailed`, `Casa Daypart Detailed`): 30-min intraday pacing, prescriptive coaching card, channel mix, loyalty share, Malaysian holiday/festival slicers.
3. **Sales Forecast** (`Manager Forecast`, `Historical Ref.`): Tuesday cutoff override workflow, Special Days matrix, Forecast Accuracy & FVA.
4. **Production Planning** (`Production Planning Guide`, `Item Mapping`): Hourly Whole Chicken cook schedule (`Time In = Demand - 1 hr`) + 4 station matrices (`Combi`, `Core`, `Other`, `Thawing`).
5. **Management P&L** (`Periodic`, `YTD`, `Period View P1–P13`, `Casas View`): Net Sales → COGS → GP w/o SC → Other Income → GP w/ SC → Labour → Controllable/Non-Controllable OPEX → EBITDA (Before LTIP & FOREX) + 5 dynamic variance commentaries.
6. **Inventory Detailed** (`Inventory Detailed`): Semi-additive Opening/Closing + flow movements + `Shrinkage%` + `Quantity`/`Cost` toggle.
7. **Inventory Master** (`Inventory Master & Governance`): 120-SKU full-restaurant catalog across 10 categories with separated `FactItemUnitCost`.
8. **Campaign Tracker** (`Live Insights`, `Overview`): Live & historical sub-campaign tracking.
9. **HWI4Y (Customer VoC)** (`Summary`, `Detailed Feedback`, `Compliments`): `NPS`, Top-Box Rating-5 Quality, `Promoters Needed` tracker, complaint categories, daypart donuts, verbatim comments.
10. **Extension Modules**: `Recipe & Food Cost`, `Purchasing & Suppliers`, `Data Quality & Reconciliation`.

## 2. Mandatory Improvements Register (`IMP-01` – `IMP-09`)

| ID | Defect Observed | Implemented Fix | Verification |
| :--- | :--- | :--- | :--- |
| `IMP-01` | GP > Budget displayed in red parentheses | Explicit `NormalSign` & `VarianceFavorableDirection` in `DimGLAccount` + sign-aware DAX/SQL | `test_pnl_waterfall_and_imp01_favorable_gp_sign` |
| `IMP-02` | `-Infinity` on 0/blank actuals | Safe `DIVIDE(..., ..., BLANK())` in DAX & `NULLIF(..., 0)` in SQL | `test_no_inf_values_in_any_sql_view` |
| `IMP-03` | Partial-period actuals vs full-period target | Added `PTD Target (RM)` via `IsElapsedDate` alongside `Full Period Target` & `Balance to Go` | `vw_casa_snapshot_daily` + Streamlit `Casa Detailed` |
| `IMP-04` | Raw `(Blank)` KPIs & `"untill"` typo | `COALESCE()` wrappers & `"No Activity"` labels + standardized copy | `06_Campaign_Loyalty_Measures.dax` |
| `IMP-05` | Repeated SKU rows without Branch grain | Normalized `DimInventoryItem` (120 unique SKUs) + `FactItemUnitCost` (`FY×Period×Casa×SKU`) | `test_dimension_master_counts_and_uniqueness` |
| `IMP-06` | Duplicate prep display names | Enforced unique `DimPrepItem.DisplayName` (`Spicy Rice (Combi Batch)` vs `(Individual Portion)`) | `test_dimension_master_counts_and_uniqueness` |
| `IMP-07` | Inconsistent channel aliases | Canonical `DimChannel` (`Eat In`, `Take Away`, `Partner Delivery`) via `source_mapping.yaml` | `test_channel_standardization_imp07` |
| `IMP-08` | `HC` ambiguity across Labour vs HWI4Y | Distinct `StaffHC` (Labour) vs `GuestCovers` (HWI4Y) | `business_glossary.md` & `07_Customer_VoC_Measures.dax` |
| `IMP-09` | Narrow food-only SKU & missing BOM/PO | Full 120-SKU catalog across 10 categories + Recipe BOM + PO/GRN/PPV/OTIF | `DimInventoryItem`, `DimRecipeBOM`, `FactPurchases`, `FactGoodsReceived` |

# Portfolio Case Study: End-to-End Multi-Branch Restaurant BI & Analytics Platform (Fogo & Flame Kitchen Sdn. Bhd.)

> **Synthetic Data Disclosure**: This case study documents an architectural and engineering demonstration built on deterministic synthetic data (`seed=42`) modeled after a 6-outlet Malaysian flame-grilled casual-dining group. All operational patterns, variances, and forecasting benchmarks reflect controlled simulation rather than real-world audited corporate financials.

---

## 1. Business Problem & Objectives
Multi-outlet restaurant operators struggle with disconnected POS exports, stocktake spreadsheets, kitchen prep guesswork, and P&L reporting defects (inverted gross profit variance signs, `-Infinity` on zero-sales days, partial-period target distortions, and duplicate SKU cost-center rows).  
**Objective**: Architect a single-source-of-truth BI engineering platform unifying POS Sales, Recipe BOMs, 120-SKU Full-Restaurant Inventory, Purchasing (PO/GRN), Kitchen Production, Workforce (`TPLH`), Marketing Campaigns, Customer VoC (`HWI4Y`), Management P&L, and Demand Forecasting.

## 2. Data Sources & Malaysian Operational Context
- **Footprint**: 6 outlets ("Casas": `SWP`, `MVG`, `BTG`, `CIC`, `CLF`, `SBJ`) across 3 volume tiers (`Tier 1`, `Tier 2`, `Tier 3`), 2 RSM regions, and 3 BMs.
- **13-Period Retail Fiscal Calendar**: `FY2026` (`2025-03-03`–`2026-03-01`) and `FY2027` (`2026-03-02`–`2027-02-28`, elapsed through `2026-12-10 16:00` in `P11 WK41`), enriched with Malaysian Federal/Selangor holidays (including Sultan of Selangor's Birthday on `11 Dec`), MOE school holidays, festive seasons, and civil-servant Gov Paydays (`24th–25th`).
- **13 Raw Domain Feeds**: POS orders, POS line items, intraday targets, POs, GRNs, stock movements, daily stock snapshots, kitchen production, labour timesheets, Management P&L journals, VoC surveys, campaign targets, and manager forecast overrides.

## 3. Data Challenges & Cleaning Process
To prove production resilience, `198` hard defects and `335` formatting/alias inconsistencies were injected into `data/raw/`. The YAML-driven cleaning pipeline (`schema_validator.py`, `data_cleaner.py`, `quarantine_manager.py`):
- **Auto-Repaired (`335` fields)**: Canonicalized branch aliases (`AEON BKT TINGGI` → `BTG`), channel aliases (`Take Out` → `Take Away`, `Partner Sales / Delivery` → `Partner Delivery` per `IMP-07`), UOM aliases (`gm`/`Gram` → `g`), mixed date formats, and blank walk-in `CustomerID`s (`WALKIN`).
- **Quarantined (`198` rows)**: Routed duplicate PKs (`135`), invalid calendar dates (`2026-02-30`), extreme `RM 99,999` POS outliers, negative prices, orphan FKs (`SKU-9999`, `MNU-999`, `EMP-9999`), negative non-return receives, invalid UOMs, and an unbalanced GL journal batch directly to `data/rejected/`.

## 4. Star Schema Data Model & Reference Improvements (`IMP-01`–`IMP-09`)
Built a **15-Dimension, 14-Fact Star Schema** in DuckDB preventing fact-to-fact fan-out:
- **Normalized SKU Cost Grain (`IMP-05`)**: Separated 120 unique SKUs (`DimInventoryItem`) from branch-period costs (`FactItemUnitCost`).
- **Sign-Safe P&L (`IMP-01`)**: `DimGLAccount` carries `NormalSign` and `VarianceFavorableDirection` so higher Gross Profit vs. Budget renders positively in green (`#15803D`), never in red parentheses.
- **Semi-Additive Snapshots**: Aggregated inventory Opening (`MIN(DateKey)`) and Closing (`MAX(DateKey)`) separately from additive flows (`Receive`, `Usage`, `Waste`).

## 5. Tech Stack
- **Warehouse & SQL**: DuckDB (`database/fogo_flame_bi.duckdb`), 12 SQL views with `NULLIF()` guards (`IMP-02`), and 6 reconciliation audit queries.
- **Python ETL, Analytics & ML**: Python `3.13`, `pandas`, `numpy`, `pyarrow`, `statsmodels`, `scikit-learn`, `openpyxl`, `fpdf2`, `matplotlib`.
- **BI & Visualization**: Modular Power BI pack (`.pq`, `.dax`, JSON theme, 22-page Assembly Guide) + live **Streamlit + Plotly** companion app (`dashboards/web_dashboard/app.py`).

## 6. Analytical & Forecasting Methods
1. **Leakage-Free Rolling-Origin CV**: 4 expanding 28-day folds (`FY2027 P7–P10`) using strictly past-only causal lags (`lag_7..28`, `ma4w_dow`) and Malaysian calendar features. **`HistGradientBoosting`** achieved the lowest out-of-sample WAPE (**`9.72%`**), outperforming `RidgeCalendar` (`9.83%`), `HoltWintersETS` (`10.64%`), and `SeasonalNaive4W` (`11.76%`).
2. **Forecast Value Added (`FVA`)**: Simulated Patrao overrides around Special Days lowered WAPE from `9.73%` to **`8.56%`** (**`+1.17 pp` FVA**).
3. **Automated 5-Card P&L Variance Engine**: Ranks top favorable and unfavorable GL sub-accounts dynamically for Net Sales, COGS, Labour, Controllable OPEX, and Non-Controllable OPEX.

## 7. Demonstration Insights (Derived from Synthetic Simulation Data)
- **Tier Benchmarking (`FY2027 P10`)**: `Tier 1` outlets (`MVG`, `SWP`) generated `RM 288.4K` and `RM 281.7K` at `1.07` and `1.04` `TPLH`, while `CIC` (`Tier 2`) led floor productivity at `1.10 TPLH` (`27.19%` Labour Cost) and `CLF` (`Tier 3`) trailed at `0.99 TPLH` (`31.57%` Labour Cost).
- **Group Margin Structure (`FY2027 P10`)**: Synthetic group Net Sales of `RM 1,261.3K` yielded `64.2%` GP without Service Charge (`RM 809.9K`), `70.5%` GP with Service Charge (`RM 888.8K`), and `6.9%` Restaurant EBITDA (`RM 86.8K`).
- **VoC & Operational Exceptions**: `FY2027` NPS averaged `53.69%` (below the `60%` target), while the Exception Register flagged `2` missing production shifts and `63` negative-stock snapshots (including the injected `BTG SKU-004` transfer anomaly).

## 8. Operational Recommendations & Future Enhancements
1. Deploy daily automated ingestion with Tuesday `17:00` SmartOps cutoff enforcement so positive FVA overrides around Malaysian holidays feed directly into `Production Planning`.
2. Investigate `Tier 3` off-peak rostering (`CLF` `31.57%` Labour Cost) and enforce mandatory physical cycle counts on `DAILY` fresh proteins (`SKU-001`–`SKU-014`).
3. **Next Steps for Production**: Connect live POS APIs, ERP GL feeds, and Power Apps write-back into the existing `config/validation_rules.yaml` ingestion contract.

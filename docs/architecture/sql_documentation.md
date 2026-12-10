# SQL Architecture & Views Documentation

## 1. DDL Scripts (`database/schema/`)
- `01_create_dimensions.sql`: Creates all 15 Dimension tables with explicit `PRIMARY KEY`, `NOT NULL`, and `CHECK` constraints (e.g. `OutletTier IN ('Tier 1', 'Tier 2', 'Tier 3')`, `NormalSign IN (1, -1)`).
- `02_create_facts.sql`: Creates all 14 Fact tables covering POS sales, line items, purchasing, GRNs, inventory movements, semi-additive daily stock snapshots, periodic unit costs (`IMP-05`), production, labour, VoC, targets, forecasts, P&L, and campaigns.

## 2. Analytical Views (`database/views/`)
All 12 views isolate fact tables in separate CTEs before joining on conformed dimensions (zero fact-to-fact fan-out) and guard every division with `NULLIF(..., 0)` (`IMP-02`):
1. `vw_casa_snapshot_daily.sql`: 3-pillar outlet scorecard (`Commercial`, `Brand`, `People`), `TPLH (*Core Team only)`, `HoursDiff`, `NPS`.
2. `vw_sales_intraday_30min.sql`: 30-min slot actuals vs target & historical avg with Malaysian holiday flags.
3. `vw_pnl_full_waterfall.sql`: Full P&L lines with `% Net Sales` and `IMP-01` sign-aware `VarianceVsBudgetFavorableRM`.
4. `vw_pnl_variance_drivers.sql`: Window-ranked top favorable and unfavorable P&L sub-accounts per period & Casa.
5. `vw_inventory_period_reconciliation.sql`: Semi-additive `MIN(DateKey)` Opening and `MAX(DateKey)` Closing + summed flows, `ShrinkagePctOfNetSales`, `UsageUPT`, `DOH_Days`, `InventoryTurnover`.
6. `vw_recipe_food_cost_variance.sql`: Theoretical vs Actual Food Cost % per Casa × Period.
7. `vw_production_prep_guide.sql`: Kitchen prep logs with `"Sml"` display formatting (`<0.5` batch/tray).
8. `vw_supplier_scorecard.sql`: Supplier POs, GRNs, Lead Time, `OTIF_Pct`, and `PPV_AmountRM`.
9. `vw_labour_tplh_tier_benchmark.sql`: Core Team `TPLH`, `SPLH`, and window-averaged `OutletTier` peer benchmarks.
10. `vw_campaign_performance.sql`: Campaign `ActualQty`, `TargetQty`, `ActualUPT`, and `BalanceToGoPct`.
11. `vw_hwi4y_voc_summary.sql`: `NPS`, Top-Box `ServiceQualityPct`/`FoodQualityPct`, `ComplaintsPer1000Covers`, and `PromotersNeededFor60NPS`.
12. `vw_forecast_accuracy_fva.sql`: `OriginalForecastRM` vs `ManagerForecastRM` vs `ActualNetSalesRM` error metrics.

## 3. Reconciliation Audit (`database/queries/reconciliation_checks.sql`)
Executes 6 automated tie-out queries checking POS-to-P&L Net Sales (`< RM 1.00`), Service Charge tie-out (`< RM 1.00`), Inventory continuity equation (`< 0.01`), GRN-to-Receive tie-out (`< 0.10`), Labour-to-P&L cost (`< RM 1.00`), and COGS % sanity.

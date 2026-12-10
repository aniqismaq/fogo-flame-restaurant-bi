# Fogo & Flame Kitchen — Data Quality Scorecard

- **Run ID**: `20261210_121913`
- **Overall Warehouse DQ Score**: **100.00%**
- **Total Raw Input Rows**: `5`
- **Total Cleaned Rows Loaded**: `5`
- **Auto-Repaired Fields**: `0`
- **Quarantined Defect Rows**: `0`

## Warehouse Table Scorecard

| Table | WarehouseRows | CompletenessPct | UniquenessPct | ValidityPct | ReferentialIntegrityPct | OverallDQScore |
| --- | --- | --- | --- | --- | --- | --- |
| DimDate | 728 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| DimCasa | 6 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| DimInventoryItem | 120 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| DimPrepItem | 35 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| DimGLAccount | 42 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactSales | 410201 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactSalesLineItems | 893861 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactPurchases | 38787 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactGoodsReceived | 38688 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactInventoryMovements | 786839 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactInventoryDailySnapshot | 466560 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactProduction | 136010 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactLabourHours | 29808 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactCustomerFeedback | 18000 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactPNL | 6048 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| FactSalesForecast | 4368 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |

## Ingestion Domain Pass Rates

| Domain | input_rows | cleaned_rows | auto_repaired_fields | rejected_rows | pass_rate_pct |
| --- | --- | --- | --- | --- | --- |
| raw_campaign_targets | 5 | 5 | 0 | 0 | 100.0 |
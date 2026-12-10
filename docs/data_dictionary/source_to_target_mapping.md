# Source-to-Target Lineage Mapping

| Raw CSV (`data/raw/`) | Cleaning & Standardization Rules | Quarantine Output (`data/rejected/`) | Staging Parquet (`data/staging/`) | DuckDB Fact Table |
| :--- | :--- | :--- | :--- | :--- |
| `raw_pos_sales.csv` | Dedup `OrderID`; parse mixed dates; map `CasaCode` & `ChannelRaw` aliases; impute blank `CustomerID` -> `WALKIN`; bounds `[0, 5000]` | `raw_pos_sales_rejected_<run_id>.csv` | `stg_pos_sales.parquet` | `FactSales` |
| `raw_pos_line_items.csv` | Dedup `OrderLineID`; FK `MenuItemID` & `OrderID`; `UnitPriceRM > 0` | `raw_pos_line_items_rejected_<run_id>.csv` | `stg_pos_line_items.parquet` | `FactSalesLineItems` |
| `raw_purchases.csv` | Dedup `PO_LineID`; FK `SupplierID` & `SKU_ID`; UOM standardization | `raw_purchases_rejected_<run_id>.csv` | `stg_purchases.parquet` | `FactPurchases` |
| `raw_goods_received.csv` | Dedup `GRN_LineID`; UOM standardization; bounds `[0.01, 500000]` | `raw_goods_received_rejected_<run_id>.csv` | `stg_goods_received.parquet` | `FactGoodsReceived` |
| `raw_inventory_movements.csv` | Dedup `MovementID`; UOM standardization (`gm/Gram -> g`); forbid negative non-adjustment qty; FK `SKU_ID` | `raw_inventory_movements_rejected_<run_id>.csv` | `stg_inventory_movements.parquet` | `FactInventoryMovements` |
| `raw_inventory_daily_snapshot.csv` | Dedup `(SnapshotDate, CasaCode, SKU_ID)`; FK `SKU_ID`; derive `DateKey` | `raw_inventory_daily_snapshot_rejected_<run_id>.csv` | `stg_inventory_daily_snapshot.parquet` | `FactInventoryDailySnapshot` |
| `raw_production.csv` | Dedup `(ProductionDate, CasaCode, PrepItemID, Daypart)`; FK `PrepItemID` | `raw_production_rejected_<run_id>.csv` | `stg_production.parquet` | `FactProduction` |
| `raw_labour_hours.csv` | Dedup `(ShiftDate, CasaCode, PositionID, EmploymentType)`; derive `DateKey` | `raw_labour_hours_rejected_<run_id>.csv` | `stg_labour_hours.parquet` | `FactLabourHours` |
| `raw_pnl.csv` | Quarantine `IsBalanced = False` (`DQ_UNBALANCED_PNL`); dedup PK; FK `GLAccountID` | `raw_pnl_rejected_<run_id>.csv` | `stg_pnl.parquet` | `FactPNL` |
| `raw_customer_feedback.csv` | Dedup `FeedbackID`; bounds `NPS [0,10]`, `Rating [1,5]` | `raw_customer_feedback_rejected_<run_id>.csv` | `stg_customer_feedback.parquet` | `FactCustomerFeedback` |
| `raw_campaign_targets.csv` | Dedup `(TargetDate, CasaCode, CampaignID)` | `raw_campaign_targets_rejected_<run_id>.csv` | `stg_campaign_targets.parquet` | `FactCampaignTargets` |
| `raw_sales_targets.csv` | Dedup `(TargetDate, SlotTime, CasaCode, ChannelRaw)`; channel standardization | `raw_sales_targets_rejected_<run_id>.csv` | `stg_sales_targets.parquet` | `FactSalesTarget` |
| `raw_manager_forecast_overrides.csv` | Dedup `(ForecastDate, CasaCode)`; enriched by `manager_override_simulator.py` | `raw_manager_forecast_overrides_rejected_<run_id>.csv` | `stg_manager_forecast_overrides.parquet` | `FactSalesForecast` |

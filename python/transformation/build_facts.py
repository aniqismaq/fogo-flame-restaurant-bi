"""Load all 14 Fact tables from staging Parquet into DuckDB and refresh SQL views."""
from __future__ import annotations

from pathlib import Path
from typing import Dict

import pandas as pd

from python.utils.config_loader import load_settings, resolve_path
from python.utils.db_connector import execute_sql_file, execute_sql_files, get_connection
from python.utils.logger import get_logger


def load_facts_and_views(run_id: str | None = None, mode: str = "full") -> Dict[str, int]:
    """Load staged Parquet tables into DuckDB facts and recreate all 12 views."""
    settings = load_settings()
    logger = get_logger("build_facts", run_id=run_id)
    staging_dir = resolve_path(settings["paths"]["staging_dir"])
    ref_dir = resolve_path(settings["paths"]["reference_dir"])
    ddl_path = resolve_path(settings["paths"]["schema_dir"]) / "02_create_facts.sql"
    views_dir = resolve_path(settings["paths"]["views_dir"])

    counts: Dict[str, int] = {}

    with get_connection(read_only=False) as conn:
        if mode == "full":
            execute_sql_file(conn, ddl_path)

        # Helper to insert/upsert Parquet or DataFrame
        def _load_df(table: str, df: pd.DataFrame, pk_cols: list[str] | None = None) -> None:
            conn.register("_tmp_fact", df)
            cols = ", ".join(df.columns)
            if mode == "incremental" and pk_cols:
                conn.execute(f"INSERT OR REPLACE INTO {table} ({cols}) SELECT {cols} FROM _tmp_fact")
            else:
                conn.execute(f"INSERT INTO {table} ({cols}) SELECT {cols} FROM _tmp_fact")
            conn.unregister("_tmp_fact")
            counts[table] = int(conn.execute(f"SELECT COUNT(*) FROM {table}").fetchall()[0][0])
            logger.info("Loaded %-28s : %s rows", table, f"{counts[table]:,}")

        # 1. FactItemUnitCost (from reference)
        if mode == "full" or not conn.execute("SELECT COUNT(*) FROM FactItemUnitCost").fetchall()[0][0]:
            uc_df = pd.read_csv(ref_dir / "fact_item_unit_cost.csv")
            _load_df("FactItemUnitCost", uc_df)

        # 2. FactSales
        p = staging_dir / "stg_pos_sales.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "OrderID", "DateKey", "TimeSlotKey", "CasaID", "ChannelID", "CustomerID",
                "EmployeeID", "CampaignID", "PaymentMethod", "GrossSalesRM", "DiscountRM",
                "CompDelightRM", "RefundRM", "NetSalesRM", "ServiceChargeRM", "SST_RM",
                "GuestCovers", "IsVoided", "IsValidOrder",
            ]
            _load_df("FactSales", df[cols], ["OrderID"])

        # 3. FactSalesLineItems (keep only valid FK OrderIDs from FactSales so zero orphan lines remain)
        p = staging_dir / "stg_pos_line_items.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            valid_orders = conn.execute("SELECT OrderID FROM FactSales").df()
            df = df.merge(valid_orders, on="OrderID", how="inner")
            cols = [
                "OrderLineID", "OrderID", "DateKey", "CasaID", "ChannelID", "MenuItemID",
                "CampaignID", "Quantity", "UnitPriceRM", "LineDiscountRM", "LineNetSalesRM",
                "TheoreticalFoodCostRM",
            ]
            _load_df("FactSalesLineItems", df[cols], ["OrderLineID"])

        # 4. FactPurchases
        p = staging_dir / "stg_purchases.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "PO_LineID", "PO_Number", "PO_DateKey", "ExpectedDateKey", "CasaID",
                "SupplierID", "SKU_ID", "OrderedQty", "PurchaseUOM", "ContractUnitCostRM",
                "OrderedAmountRM", "POStatus",
            ]
            _load_df("FactPurchases", df[cols], ["PO_LineID"])

        # 5. FactGoodsReceived
        p = staging_dir / "stg_goods_received.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "GRN_LineID", "GRN_Number", "GRN_DateKey", "PO_LineID", "CasaID",
                "SupplierID", "SKU_ID", "ReceivedQty", "RecipeUOM", "ActualUnitCostRM",
                "ReceivedAmountRM", "DeliveryLeadTimeDays", "IsOnTime", "IsInFull", "PPV_AmountRM",
            ]
            _load_df("FactGoodsReceived", df[cols], ["GRN_LineID"])

        # 6. FactInventoryMovements
        p = staging_dir / "stg_inventory_movements.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "MovementID", "DateKey", "CasaID", "SKU_ID", "MovementType",
                "QuantityRecipeUOM", "UnitCostRM", "AmountRM", "ReferenceDocID", "WasteReason",
            ]
            _load_df("FactInventoryMovements", df[cols], ["MovementID"])

        # 7. FactInventoryDailySnapshot
        p = staging_dir / "stg_inventory_daily_snapshot.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "DateKey", "CasaID", "SKU_ID", "OpeningQty", "ReceiveQty", "ReturnQty",
                "NetTransferQty", "TheoreticalUsageQty", "WasteQty", "SysClosingQty",
                "ActualClosingQty", "UnitCostRM", "OpeningCostRM", "ActualClosingCostRM",
                "SysClosingCostRM", "ClosingVarianceQty", "ClosingVarianceCostRM",
                "TotalVarianceQty", "TotalVarianceCostRM", "DaysUntilExpiry",
            ]
            _load_df("FactInventoryDailySnapshot", df[cols], ["DateKey", "CasaID", "SKU_ID"])

        # 8. FactProduction
        p = staging_dir / "stg_production.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "DateKey", "CasaID", "PrepItemID", "Daypart", "PlannedQty",
                "ActualPreppedQty", "ConsumedQty", "CarryOverQty", "ProductionWasteQty",
                "ProductionVarianceQty",
            ]
            _load_df("FactProduction", df[cols], ["DateKey", "CasaID", "PrepItemID", "Daypart"])

        # 9. FactLabourHours
        p = staging_dir / "stg_labour_hours.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "DateKey", "CasaID", "PositionID", "EmploymentType", "StaffHC",
                "PlannedRegularHrs", "PlannedOTHrs", "ActualRegularHrs", "ActualOTHrs",
                "ActualLabourCostRM",
            ]
            _load_df("FactLabourHours", df[cols], ["DateKey", "CasaID", "PositionID", "EmploymentType"])

        # 10. FactCustomerFeedback
        p = staging_dir / "stg_customer_feedback.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "FeedbackID", "DateKey", "TimeSlotKey", "CasaID", "FeedbackCategoryID",
                "Source", "NPS_Score", "NPS_Bucket", "ServiceRating", "FoodRating",
                "FeedbackSentiment", "CommentText", "ImprovementText",
            ]
            _load_df("FactCustomerFeedback", df[cols], ["FeedbackID"])

        # 11. FactSalesTarget
        p = staging_dir / "stg_sales_targets.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "DateKey", "TimeSlotKey", "CasaID", "ChannelID",
                "TargetSalesRM", "TargetTC", "HistoricalAvgSalesRM",
            ]
            _load_df("FactSalesTarget", df[cols], ["DateKey", "TimeSlotKey", "CasaID", "ChannelID"])

        # 12. FactSalesForecast
        p = staging_dir / "stg_manager_forecast_overrides.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            df["FinalForecastRM"] = df["ManagerForecastRM"]
            df["ModelName"] = "PendingMLSelection"
            cols = [
                "DateKey", "CasaID", "OriginalForecastRM", "ManagerForecastRM",
                "FinalForecastRM", "TargetSalesRM", "AdjReason", "Remarks",
                "SubmittedBy", "SubmittedTimestamp", "IsOnTimeTuesdaySubmission", "ModelName",
            ]
            _load_df("FactSalesForecast", df[cols], ["DateKey", "CasaID"])

        # 13. FactPNL
        p = staging_dir / "stg_pnl.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "FiscalYear", "FiscalPeriod", "CasaID", "GLAccountID",
                "ActualRM", "BudgetRM", "PriorYearRM", "FullYearBudgetRM",
            ]
            _load_df("FactPNL", df[cols], ["FiscalYear", "FiscalPeriod", "CasaID", "GLAccountID"])

        # 14. FactCampaignTargets
        p = staging_dir / "stg_campaign_targets.parquet"
        if p.exists():
            df = pd.read_parquet(p)
            cols = [
                "DateKey", "CasaID", "CampaignID", "TargetQty", "TargetUPT",
                "ActualQty", "ActualAmtRM", "IsLiveToday",
            ]
            _load_df("FactCampaignTargets", df[cols], ["DateKey", "CasaID", "CampaignID"])

        # Refresh all 12 SQL views
        view_files = sorted(views_dir.glob("*.sql"))
        execute_sql_files(conn, view_files)
        logger.info("Refreshed %d SQL analytical views.", len(view_files))

    return counts

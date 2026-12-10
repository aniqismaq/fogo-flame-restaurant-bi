"""Export all 15 Dimensions + 14 Facts to data/processed/powerbi_export/."""
from __future__ import annotations

from pathlib import Path
from typing import Dict

from python.utils.config_loader import load_settings, resolve_path
from python.utils.db_connector import get_connection
from python.utils.logger import get_logger

ALL_TABLES = [
    "DimDate", "DimTimeSlot", "DimCasa", "DimChannel", "DimMenuItem",
    "DimInventoryItem", "DimPrepItem", "DimRecipeBOM", "DimGLAccount",
    "DimSupplier", "DimEmployeePosition", "DimEmployee", "DimCampaign",
    "DimCustomer", "DimFeedbackTaxonomy",
    "FactSales", "FactSalesLineItems", "FactPurchases", "FactGoodsReceived",
    "FactInventoryMovements", "FactInventoryDailySnapshot", "FactItemUnitCost",
    "FactProduction", "FactLabourHours", "FactCustomerFeedback",
    "FactSalesTarget", "FactSalesForecast", "FactPNL", "FactCampaignTargets",
]


def export_all_for_powerbi(run_id: str | None = None) -> Dict[str, int]:
    """Write clean CSV & Parquet serving tables directly from DuckDB."""
    settings = load_settings()
    logger = get_logger("export_powerbi", run_id=run_id)
    out_dir = resolve_path(settings["paths"]["powerbi_export_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    counts: Dict[str, int] = {}
    with get_connection(read_only=True) as conn:
        for tbl in ALL_TABLES:
            csv_path = (out_dir / f"{tbl}.csv").as_posix()
            pq_path = (out_dir / f"{tbl}.parquet").as_posix()
            conn.execute(f"COPY {tbl} TO '{csv_path}' (HEADER, DELIMITER ',')")
            conn.execute(f"COPY {tbl} TO '{pq_path}' (FORMAT PARQUET)")
            cnt = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchall()[0][0]
            counts[tbl] = int(cnt)
        logger.info("Exported %d Star Schema tables (CSV + Parquet) to %s", len(ALL_TABLES), out_dir)
    return counts

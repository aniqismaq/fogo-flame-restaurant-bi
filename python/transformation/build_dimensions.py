"""Load all 15 conformed Dimension tables into DuckDB."""
from __future__ import annotations

from pathlib import Path
import pandas as pd

from python.utils.config_loader import load_settings, resolve_path
from python.utils.db_connector import execute_sql_file, get_connection
from python.utils.logger import get_logger


DIM_FILE_MAP = [
    ("DimDate", "dim_date.csv"),
    ("DimTimeSlot", "dim_time_slot.csv"),
    ("DimCasa", "dim_casa.csv"),
    ("DimChannel", "dim_channel.csv"),
    ("DimMenuItem", "dim_menu_item.csv"),
    ("DimInventoryItem", "dim_inventory_item.csv"),
    ("DimPrepItem", "dim_prep_item.csv"),
    ("DimRecipeBOM", "dim_recipe_bom.csv"),
    ("DimGLAccount", "dim_gl_account.csv"),
    ("DimSupplier", "dim_supplier.csv"),
    ("DimEmployeePosition", "dim_employee_position.csv"),
    ("DimEmployee", "dim_employee.csv"),
    ("DimCampaign", "dim_campaign.csv"),
    ("DimCustomer", "dim_customer.csv"),
    ("DimFeedbackTaxonomy", "dim_feedback_taxonomy.csv"),
]


def load_dimensions(run_id: str | None = None) -> dict:
    """Create Dimension DDL and populate all 15 Dimension tables in DuckDB."""
    settings = load_settings()
    logger = get_logger("build_dimensions", run_id=run_id)
    ref_dir = resolve_path(settings["paths"]["reference_dir"])
    ddl_path = resolve_path(settings["paths"]["schema_dir"]) / "01_create_dimensions.sql"

    counts = {}
    with get_connection(read_only=False) as conn:
        execute_sql_file(conn, ddl_path)
        for table_name, csv_name in DIM_FILE_MAP:
            csv_path = ref_dir / csv_name
            df = pd.read_csv(csv_path, keep_default_na=False, na_values=[""])
            conn.register("_tmp_dim_df", df)
            cols = ", ".join(df.columns)
            conn.execute(f"INSERT INTO {table_name} ({cols}) SELECT {cols} FROM _tmp_dim_df")
            conn.unregister("_tmp_dim_df")
            cnt = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchall()[0][0]
            counts[table_name] = int(cnt)
            logger.info("Loaded %-22s : %s rows", table_name, f"{cnt:,}")
    return counts

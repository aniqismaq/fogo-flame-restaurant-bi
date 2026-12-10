"""End-to-End Automated Refresh & Pipeline Orchestrator (15 Steps)."""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# Ensure project root is on sys.path when invoked directly via python automation/run_pipeline.py
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from python.analytics.labour_analytics import get_tplh_tier_benchmark
from python.analytics.pnl_commentary_engine import generate_pnl_commentaries
from python.analytics.production_planner import calculate_prep_station_sheet, calculate_whole_chicken_schedule
from python.analytics.recipe_costing import compute_menu_engineering
from python.analytics.reconciliation_audit import run_reconciliation_and_governance
from python.analytics.voc_analytics import get_voc_casa_summary
from python.cleaning.data_cleaner import DataCleaner
from python.cleaning.schema_validator import validate_all_schemas
from python.forecasting.manager_override_simulator import run_forecasting_and_fva
from python.ingestion.file_watcher import discover_raw_files, list_missing_domains
from python.ingestion.generate_synthetic_data import generate_all_datasets
from python.reporting.excel_report_builder import build_all_excel_workbooks
from python.reporting.pdf_report_generator import generate_all_pdfs
from python.transformation.build_dimensions import load_dimensions
from python.transformation.build_facts import load_facts_and_views
from python.transformation.export_powerbi_layer import export_all_for_powerbi
from python.utils.config_loader import load_settings, resolve_path
from python.utils.logger import get_logger


def run_pipeline(mode: str = "full", drop_dir: str | None = None, skip_generate: bool = False) -> int:
    """Execute the 15-step analytics pipeline and return OS exit code."""
    t0 = time.time()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    settings = load_settings()
    logger = get_logger("run_pipeline", run_id=run_id)
    logger.info("=== Starting Fogo & Flame BI Pipeline | mode=%s | run_id=%s ===", mode, run_id)

    try:
        # Step 0 (full mode): Generate deterministic 2-year dataset + 120-SKU catalog + controlled defects
        if mode == "full" and not skip_generate:
            logger.info("[Step 0/15] Generating 2-year reconciled synthetic dataset + raw defects...")
            generate_all_datasets(inject_defects=True)

        # Step 1: Discover & inventory incoming source files
        logger.info("[Step 1/15] Discovering incoming raw files...")
        target_dir = Path(drop_dir) if drop_dir else None
        discovered = discover_raw_files(target_dir)
        if not discovered:
            raise FileNotFoundError("No matching raw CSV files discovered.")
        if mode == "full":
            missing = list_missing_domains(discovered)
            if missing:
                raise FileNotFoundError(f"Missing required raw domains for full refresh: {missing}")

        # Step 2 & 3: Schema validation (fail fast on missing/unexpected schema errors)
        logger.info("[Step 2-3/15] Validating file schemas against validation_rules.yaml...")
        validate_all_schemas(discovered)

        # Step 4-7: Standardize, Deduplicate, Quarantine, Clean & Transform to Parquet staging
        logger.info("[Step 4-7/15] Running standardization, deduplication, and quarantine...")
        cleaner = DataCleaner(run_id=run_id)
        cleaner.clean_all(discovered)

        # Step 8-9: Load Star Schema into DuckDB & refresh 12 SQL views
        logger.info("[Step 8-9/15] Loading DuckDB Star Schema & refreshing SQL views...")
        if mode == "full":
            load_dimensions(run_id=run_id)
        load_facts_and_views(run_id=run_id, mode=mode)

        # Step 10: Run analytical engines
        logger.info("[Step 10/15] Running recipe costing, production, labour, VoC & P&L commentary engines...")
        menu_eng = compute_menu_engineering("FY2027")
        pnl_comments = generate_pnl_commentaries("FY2027", "P10")
        _ = calculate_whole_chicken_schedule(12400.0)
        _ = calculate_prep_station_sheet(12400.0)
        _ = get_tplh_tier_benchmark("FY2027", "P10")
        _ = get_voc_casa_summary("FY2027")
        logger.info("Menu Engineering items scored: %d | P&L commentary cards: %d", len(menu_eng), len(pnl_comments))

        # Step 11: Run forecasting pipeline & FVA evaluation
        logger.info("[Step 11/15] Running leakage-free forecasting backtest & FVA simulation...")
        fc_metrics = run_forecasting_and_fva(run_id=run_id)

        # Step 12: Cross-module reconciliation audit, DQ Scorecard & Exception Register
        logger.info("[Step 12/15] Executing cross-module reconciliation audits...")
        recon_res = run_reconciliation_and_governance(run_id=run_id)
        if not recon_res["reconciliation_pass"]:
            raise RuntimeError("Cross-module reconciliation failed! Inspect outputs/reports/reconciliation_report.md")

        # Step 13: Export clean Power BI serving layer (after forecasting updates!)
        logger.info("[Step 13/15] Exporting Power BI Star Schema layer (CSV + Parquet)...")
        export_counts = export_all_for_powerbi(run_id=run_id)

        # Step 14: Regenerate all 4 formula-driven Excel workbooks
        logger.info("[Step 14/15] Building 4 formula-driven Excel management workbooks...")
        excel_paths = build_all_excel_workbooks(run_id=run_id)

        # Step 15: Generate PDF reports & append immutable refresh_history.jsonl
        logger.info("[Step 15/15] Generating branded PDF packs & logging refresh history...")
        pdf_paths = generate_all_pdfs(run_id=run_id)

        elapsed = round(time.time() - t0, 2)
        history_entry = {
            "run_id": run_id,
            "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "mode": mode,
            "status": "SUCCESS",
            "elapsed_sec": elapsed,
            "cleaning_summary": cleaner.audit.get("summary", {}),
            "dq_score_avg": recon_res["avg_dq_score"],
            "reconciliation_pass": recon_res["reconciliation_pass"],
            "winner_forecast_model": fc_metrics["winner_model"],
            "best_wape_pct": fc_metrics["best_wape_pct"],
            "fva_pp": fc_metrics["fva_pp"],
            "exported_tables": len(export_counts),
            "excel_workbooks": list(excel_paths.keys()),
            "pdfs_generated": list(pdf_paths.keys()),
        }
        hist_path = resolve_path(settings["paths"]["outputs_logs_dir"]) / "refresh_history.jsonl"
        hist_path.parent.mkdir(parents=True, exist_ok=True)
        with hist_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(history_entry) + "\n")

        logger.info("=== Pipeline SUCCEEDED in %.2fs | Winner=%s (WAPE=%.2f%%) ===", elapsed, fc_metrics["winner_model"], fc_metrics["best_wape_pct"])
        return 0

    except Exception as exc:
        logger.exception("Pipeline FAILED: %s", exc)
        return 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Fogo & Flame Kitchen BI Automated Pipeline")
    parser.add_argument("--mode", choices=["full", "incremental"], default="full", help="Pipeline execution mode")
    parser.add_argument("--drop-dir", default=None, help="Optional incoming CSV directory for incremental drops")
    parser.add_argument("--skip-generate", action="store_true", help="Skip synthetic data regeneration in full mode")
    args = parser.parse_args()
    sys.exit(run_pipeline(mode=args.mode, drop_dir=args.drop_dir, skip_generate=args.skip_generate))


if __name__ == "__main__":
    main()

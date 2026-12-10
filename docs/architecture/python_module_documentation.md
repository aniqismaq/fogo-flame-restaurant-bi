# Python Module Architecture Documentation

| Package | Module | Responsibility |
| :--- | :--- | :--- |
| `python/utils/` | `config_loader.py`, `logger.py`, `db_connector.py`, `fiscal_calendar.py` | YAML config loading, run-scoped logging, DuckDB connection/DDL helpers, 728-day 13-period Malaysian fiscal calendar. |
| `python/ingestion/` | `master_catalog.py`, `generate_synthetic_data.py`, `defect_injector.py`, `file_watcher.py` | Deterministic (`seed=42`) 2-year dataset, 120-SKU catalog across 10 categories, controlled defect injection, raw/incoming file discovery. |
| `python/cleaning/` | `schema_validator.py`, `quarantine_manager.py`, `data_cleaner.py` | Fail-fast column validation, `data/rejected/` quarantine CSV writer, alias/date/UOM standardization, Parquet staging + JSON audit. |
| `python/transformation/` | `build_dimensions.py`, `build_facts.py`, `export_powerbi_layer.py` | Loads 15 Dims + 14 Facts into DuckDB, refreshes 12 SQL views, exports 29 CSV+Parquet files to `data/processed/powerbi_export/`. |
| `python/analytics/` | `recipe_costing.py`, `inventory_reconciliation.py`, `pnl_commentary_engine.py`, `production_planner.py`, `labour_analytics.py`, `voc_analytics.py`, `reconciliation_audit.py` | Menu engineering, food cost variance, negative-stock detection, 5-card P&L commentaries, hourly chicken & prep guide, TPLH tier benchmarks, NPS tracker, DQ scorecard & reconciliation report. |
| `python/forecasting/` | `feature_engineering.py`, `model_training.py`, `backtest_evaluator.py`, `manager_override_simulator.py` | Causal lag features, 4-model rolling-origin CV (`SeasonalNaive4W`, `HoltWintersETS`, `RidgeCalendar`, `HistGradientBoosting`), FVA simulation, charts & evaluation report. |
| `python/reporting/` | `excel_report_builder.py`, `pdf_report_generator.py` | Generates 4 formula-driven `openpyxl` Excel workbooks and 4 corporate-styled `fpdf2` PDF reports. |
| `automation/` | `run_pipeline.py` | Single CLI orchestrator supporting `--mode full` and `--mode incremental --drop-dir <path>`. |

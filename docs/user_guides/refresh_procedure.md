# Automated Refresh & Rollback Procedure

## 1. Full Refresh (End-to-End Regeneration & Load)
```powershell
cd C:\Users\USER\.gemini\antigravity\scratch\fogo-flame-restaurant-bi
.venv\Scripts\python.exe automation\run_pipeline.py --mode full
```
Use `--skip-generate` to re-run validation, cleaning, DuckDB load, forecasting, exports, Excel, and PDFs over existing `data/raw/` files without regenerating synthetic drops.

## 2. Incremental Refresh (New Source Drop)
Drop updated CSV files matching `config/validation_rules.yaml` schemas into a folder (e.g., `data/raw/incoming/`) and run:
```powershell
.venv\Scripts\python.exe automation\run_pipeline.py --mode incremental --drop-dir data\raw\incoming
```
DuckDB executes `INSERT OR REPLACE` on composite primary keys, refreshes all 12 views, re-runs reconciliation, and updates Power BI exports and Excel workbooks.

## 3. Failure Handling & Rollback
- **Schema Error (`SchemaValidationError`)**: Pipeline halts immediately before touching DuckDB (`exit code 1`). Inspect the missing column error in `outputs/logs/pipeline_<run_id>.log`.
- **Row-Level Defects**: Invalid rows never halt valid data; they are quarantined to `data/rejected/<domain>_rejected_<run_id>.csv`.
- **Reconciliation Failure**: If any tie-out exceeds `< RM 1.00`, `run_pipeline.py` exits with code `1`. Inspect `outputs/reports/reconciliation_report.md`.
- **Rollback**: Re-run `--mode full --skip-generate` or restore the prior `database/fogo_flame_bi.duckdb` backup before re-ingesting corrected files.

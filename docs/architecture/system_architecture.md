# System Architecture — Fogo & Flame Kitchen BI Platform

## 1. End-to-End Architecture & Data Flow

```mermaid
flowchart LR
    RAW["Raw Drops (data/raw/*.csv)<br/>POS, Inventory, PO/GRN, Labour, P&L, VoC"] --> WATCH["File Watcher & Schema Validator<br/>(validation_rules.yaml)"]
    WATCH --> CLEAN["Standardizer & Cleaner<br/>(source_mapping.yaml)"]
    CLEAN -->|Valid Rows| STG["Parquet Staging<br/>(data/staging/*.parquet)"]
    CLEAN -->|Defects| QUAR["Quarantine Logs<br/>(data/rejected/*.csv)"]
    STG --> DUCK["DuckDB Star Schema<br/>(15 Dims + 14 Facts + 12 Views)"]
    DUCK --> ANA["Analytics & Forecasting<br/>(Costing, P&L Commentary, CV + FVA)"]
    ANA --> EXP["Power BI Export Layer<br/>(CSV + Parquet + .pq + .dax + Theme)"]
    ANA --> XLS["4 Formula-Driven Excel Packs"]
    DUCK --> ST["Companion Streamlit Web App<br/>(10 Interactive Modules)"]
    ANA --> GOV["Governance & Audit<br/>(Reconciliation, DQ Scorecard, PDFs)"]
```

## 2. Technology Stack & Design Rationale
- **Warehouse**: **DuckDB** (`database/fogo_flame_bi.duckdb`) provides zero-server columnar SQL performance over 3M+ rows with native Parquet/CSV export.
- **ETL & Validation**: Python `3.13` + `pandas` + `PyYAML` with fail-fast schema validation and zero silent discards (`QuarantineManager`).
- **Forecasting**: `statsmodels` (`ExponentialSmoothing`), `scikit-learn` (`Ridge`, `HistGradientBoostingRegressor`), strictly validated via rolling-origin expanding-window CV.
- **Serving**: Modular Power BI pack (`powerbi/`), `openpyxl` dynamic formula workbooks (`excel/reports/`), `fpdf2` branded PDFs (`outputs/reports/`), and `Streamlit` + `Plotly` interactive companion app (`dashboards/web_dashboard/app.py`).

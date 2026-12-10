# Power Query M Architecture Documentation

## 1. Parameterization (`pDataFolder.pq`)
Both `powerbi/power_query/pDataFolder.pq` and `excel/power_query/pDataFolder.pq` centralize the serving layer folder path (`data/processed/powerbi_export`), allowing instantaneous switching between local dev, shared network drives, or SharePoint/OneLake folders without editing individual table queries.

## 2. Reusable Loader Function (`fnLoadExportTable.pq`)
Encapsulates UTF-8 CSV ingestion (`Encoding=65001`, `QuoteStyle=QuoteStyle.Csv`) and header promotion so all 29 Star Schema tables load uniformly.

## 3. Explicit Typing & Sort Keys (`LoadDimensions.pq`, `LoadFacts.pq`, `LoadWorkbookModel.pq`)
- Assigns strict Power Query data types (`Int64.Type`, `Currency.Type`, `type date`, `type logical`, `type text`) to eliminate locale-dependent auto-detection failures (e.g., `DD/MM/YYYY` vs `MM/DD/YYYY`).
- Computes `FiscalPeriodNum` (`1..13`) on `FactPNL` and `DimDate` so Power BI matrices sort `P1`..`P13` chronologically rather than alphabetically (`P1, P10, P11, P2`).

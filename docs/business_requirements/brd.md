# Business Requirements Document (BRD)

## 1. Executive Problem Statement
Multi-outlet casual-dining groups face fragmented spreadsheets, disconnected POS/inventory/labour systems, inconsistent channel and cost-center definitions, and unguarded division/sign errors in executive dashboards. Management needs a single reconciled BI platform connecting intraday sales, kitchen prep planning, 120-SKU stock movements, supplier purchasing, workforce productivity (`TPLH`), customer VoC (`HWI4Y`), and full Management P&L down to Restaurant-Level EBITDA.

## 2. Core Business Objectives
1. **Unified Multi-Domain Reporting**: Replicate and enhance all 9 reference Power BI report suites (20+ pages) plus 3 extension modules (Recipe Costing, Purchasing/Suppliers, Data Quality Control Tower).
2. **Eliminate Reference Defects (`IMP-01`–`IMP-09`)**: Fix inverted Gross Profit variance signs, `-Infinity` variance errors, partial-period target distortions, raw `(Blank)` empty states, multi-branch SKU grain ambiguity, duplicate prep names, channel/HC naming collisions, and missing non-food/supplier/BOM depth.
3. **100% Mathematical Reconciliation**: Enforce `< RM 1.00` tie-outs between POS Net Sales, Service Charge, Inventory Continuity, GRNs, Recipe BOM Usage, Labour Cost, and Management P&L.
4. **Automated & Leakage-Free Refresh**: Support single-command full or incremental refreshes with fail-fast schema validation and zero silent discards.

## 3. Stakeholders & Personas
- **Patrao (Store General Manager)**: Daily `Casa Snapshot`, `Live Insights` pacing, `Manager Forecast` overrides, `Production Planning Guide`, and `Inventory Count`.
- **Business Manager (BM) & Regional Sales Manager (RSM)**: Tier peer benchmarking (`Tier 1`/`Tier 2`/`Tier 3`), `HWI4Y` VoC coaching, `TPLH` labour efficiency, `Campaign Tracker`.
- **Finance & Procurement**: `Management P&L` (`Periodic`, `YTD`, `P1–P13`, `Casas View`), `Balance to Go`, automated variance commentaries, `PPV`, and `OTIF`.
- **Analytics / BI Engineering**: `Data Quality Scorecard`, `Exception Register`, `Reconciliation Report`, and `Forecasting FVA`.

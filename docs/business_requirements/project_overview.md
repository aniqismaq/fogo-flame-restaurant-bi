# Project Overview — Fogo & Flame Kitchen BI Platform

**Organization**: Fogo & Flame Kitchen Sdn. Bhd. (Malaysian flame-grilled peri-peri chicken casual-dining group)  
**Footprint**: 6 Casas (`SWP`, `MVG`, `BTG`, `CIC`, `CLF`, `SBJ`) across Klang Valley & Selangor, overseen by 3 Business Managers (`BM`) and 2 Regional Sales Managers (`RSM`), each outlet led by a Store General Manager (**Patrao**).  
**Fiscal Scope**: 13-Period Retail Calendar (`P1`–`P13`, 4 weeks per period = 52 weeks/year) across `FY2026` (`2025-03-03` to `2026-03-01`) and `FY2027` (`2026-03-02` to `2027-02-28`, elapsed through `2026-12-10 16:00` in `P11 WK41`).

## Platform Scope & Lifecycle
This platform delivers an end-to-end, traceable restaurant analytics lifecycle:
`Raw Drops (with controlled defects) -> Schema Validation -> Quarantine (data/rejected/) -> Cleaning -> DuckDB Star Schema (15 Dimensions, 14 Facts) -> 12 SQL Analytical Views -> Costing, Production, P&L Commentary & Forecasting Engines -> Power BI Semantic Layer (.pq, .dax, Theme, Assembly Guide) -> Formula-Driven Excel Workbooks -> Companion Streamlit App -> Automated Pytest & PDF Governance Packs`.

> **Disclosure**: All operational and financial datasets in this repository are synthetic demonstration records generated deterministically (`seed=42`) to model multi-branch restaurant operations cleanly without exposing proprietary data.

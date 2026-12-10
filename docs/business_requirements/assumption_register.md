# Assumption Register

| ID | Assumption | Business Impact | Operational Definition | Confirmation Status |
| :--- | :--- | :--- | :--- | :--- |
| **ASM-01** | **Fiscal Year Start Date** | Sets exact `DimDate` mapping for `P1`–`P13` (28 days/period, 52 weeks/FY). | `FY2026`: `2025-03-03`–`2026-03-01`; `FY2027`: `2026-03-02`–`2027-02-28` (`728` days total). Strict 28-day arithmetic places `2026-12-10` in `FY2027 P11 WK41` (`P11` = `2026-12-07`–`2027-01-03`). | Yes (if connecting real ERP) |
| **ASM-02** | **Net Sales & Tax/SC Exclusion** | Governs Gross Margin %, COGS %, and POS-to-P&L tie-out. | `Net Sales = Gross Sales - Discounts - Promo Comps - Refunds - Voids` (excl. 6% SST liability and 10% Dine-In Service Charge; Service Charge posts to `Other Income` `GL-3010`). | Yes |
| **ASM-03** | **Shrinkage% Formula** | Defines inventory accountability KPI. | `Closing Variance = Actual Closing - Sys Closing`; `Total Variance = Closing Variance - Recorded Waste`; `Shrinkage% = Total Variance Cost / Net Sales × 100`. | Yes |
| **ASM-04** | **HWI4Y `HC` Denominator** | Normalizes complaint rate per guest traffic. | Renamed explicitly to `Guest Covers` (~`1.8 × TC` Eat In, `1.0 × TC` Take Away/Delivery), isolating `Staff HC` strictly for Labour. | Yes |
| **ASM-05** | **TPLH Scope** | Floor crew productivity excluding salaried managers. | `TPLH = Total Valid Transactions (TC) / Actual Core Team Total Hours (Regular + OT)`. | Confirmed by footnote (`*Core Team only`) |
| **ASM-06** | **Prep Calculation & MOQ** | Kitchen prep batch sizing and waste avoidance. | `Raw Qty = (Daypart Forecast / 1000) × Item UPT × Prep Multiplier`, bounded by `MOQ`, displaying `"Sml"` when `< 0.5` batch/tray. | Yes |
| **ASM-07** | **EBITDA Scope** | Bottom-line restaurant profitability boundary. | Reports up to `Restaurant-Level EBITDA (Before LTIP & FOREX)` without fabricating corporate D&A, interest, tax, or FX. | Confirmed by reference screenshots |
| **ASM-08** | **Synthetic Data Scope** | Enables full E2E demonstration without proprietary POS dumps. | Deterministic (`seed=42`) 2-year reconciled dataset (`FY2026` + `FY2027` through `2026-12-10 16:00`) + documented injected raw defects. | Confirmed |

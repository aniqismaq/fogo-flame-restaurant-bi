# Fogo & Flame Kitchen — Cross-Module Reconciliation Report

- **Run ID**: `20261210_121913`
- **Overall Reconciliation Status**: **PASS**
- **Missing Production Shifts Flagged**: `2`
- **Negative Stock / Inventory Exceptions Flagged**: `63`

## Automated SQL Reconciliation Checks

| check_name | expected_val | actual_val | abs_diff | status |
| --- | --- | --- | --- | --- |
| POS_TO_PNL_NET_SALES | 29015634.49 | 29015634.49 | 0.0 | PASS |
| POS_TO_PNL_SERVICE_CHARGE | 1681223.22 | 1681223.22 | 0.0 | PASS |
| INVENTORY_CONTINUITY_EQ | 0.0 | 0.0 | 0.0 | PASS |
| GRN_TO_INVENTORY_RECEIVE | 324058435.12 | 324058435.12 | 0.0 | PASS |
| LABOUR_TO_PNL_COST | 8154036.68 | 8154036.68 | 0.0 | PASS |
| PNL_COGS_SANITY_PCT | 9865315.73 | 10365201.9 | 0.0 | PASS |

## Operational Exceptions Detected

| ExceptionCategory | Date | FiscalPeriod | CasaID | EntityID | Description | Severity |
| --- | --- | --- | --- | --- | --- | --- |
| NEGATIVE_SYSTEM_STOCK | 2026-11-21 00:00:00 | FY2027 P10 | BTG | SKU-005 | Chicken Livers Fresh Chilled SysClosing=-1076.57, ActualClosing=-1099.66, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-11-19 00:00:00 | FY2027 P10 | BTG | SKU-004 | Chicken Winglets & Drumettes SysClosing=-215.54, ActualClosing=-216.05, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-11-18 00:00:00 | FY2027 P10 | BTG | SKU-004 | Chicken Winglets & Drumettes SysClosing=-103.91, ActualClosing=-104.17, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-11-15 00:00:00 | FY2027 P10 | BTG | SKU-042 | Shredded Cabbage & Carrot Coleslaw Mix SysClosing=-598.40, ActualClosing=-612.47, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-09-27 00:00:00 | FY2027 P8 | SWP | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-1975.43, ActualClosing=-2003.78, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-09-25 00:00:00 | FY2027 P8 | BTG | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-111.85, ActualClosing=-117.68, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-09-06 00:00:00 | FY2027 P7 | CLF | SKU-087 | Wooden Cutlery Sets (Fork/Knife/Spoon) SysClosing=-24.41, ActualClosing=-25.37, DaysExpiry=366 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-09-06 00:00:00 | FY2027 P7 | SWP | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-4073.66, ActualClosing=-4080.95, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-09-01 00:00:00 | FY2027 P7 | SBJ | SKU-017 | Regular Skin-On Fries 2.5kg SysClosing=-1734.44, ActualClosing=-1743.81, DaysExpiry=61 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-08-31 00:00:00 | FY2027 P7 | CLF | SKU-018 | Corn-on-the-Cob Frozen Half-Ear SysClosing=-9.50, ActualClosing=-9.62, DaysExpiry=61 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-08-23 00:00:00 | FY2027 P7 | BTG | SKU-023 | Garlic Bread Baguettes Frozen SysClosing=-2.19, ActualClosing=-2.39, DaysExpiry=31 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-08-09 00:00:00 | FY2027 P6 | SBJ | SKU-023 | Garlic Bread Baguettes Frozen SysClosing=-2.72, ActualClosing=-2.88, DaysExpiry=31 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-07-18 00:00:00 | FY2027 P5 | CLF | SKU-004 | Chicken Winglets & Drumettes SysClosing=-79.47, ActualClosing=-79.70, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-07-13 00:00:00 | FY2027 P5 | BTG | SKU-023 | Garlic Bread Baguettes Frozen SysClosing=-5.31, ActualClosing=-5.35, DaysExpiry=31 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-06-28 00:00:00 | FY2027 P5 | SWP | SKU-023 | Garlic Bread Baguettes Frozen SysClosing=-0.74, ActualClosing=-0.89, DaysExpiry=31 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-06-21 00:00:00 | FY2027 P4 | SBJ | SKU-005 | Chicken Livers Fresh Chilled SysClosing=-8.99, ActualClosing=-18.39, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-06-02 00:00:00 | FY2027 P4 | MVG | SKU-110 | Commercial Cling Film Roll 600m SysClosing=-0.03, ActualClosing=-0.03, DaysExpiry=366 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-05-31 00:00:00 | FY2027 P4 | BTG | SKU-016 | Sweet Potato Fries 2.5kg SysClosing=-3501.16, ActualClosing=-3512.46, DaysExpiry=61 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-05-17 00:00:00 | FY2027 P3 | CLF | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-334.70, ActualClosing=-344.10, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-04-25 00:00:00 | FY2027 P2 | BTG | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-346.88, ActualClosing=-358.40, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-04-25 00:00:00 | FY2027 P2 | SBJ | SKU-010 | Halloumi Grilling Cheese Block SysClosing=-521.83, ActualClosing=-528.67, DaysExpiry=8 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-29 00:00:00 | FY2027 P1 | CLF | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-1643.87, ActualClosing=-1663.08, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-23 00:00:00 | FY2027 P1 | SWP | SKU-089 | Greaseproof Tray Liners SysClosing=-297.84, ActualClosing=-297.84, DaysExpiry=366 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-22 00:00:00 | FY2027 P1 | CLF | SKU-016 | Sweet Potato Fries 2.5kg SysClosing=-262.99, ActualClosing=-274.20, DaysExpiry=61 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-22 00:00:00 | FY2027 P1 | MVG | SKU-082 | Tamper-Evident Delivery Seals SysClosing=-134.96, ActualClosing=-137.60, DaysExpiry=366 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-22 00:00:00 | FY2027 P1 | MVG | SKU-089 | Greaseproof Tray Liners SysClosing=-173.22, ActualClosing=-174.98, DaysExpiry=366 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-22 00:00:00 | FY2027 P1 | SBJ | SKU-044 | Basmati Spicy Rice Base Mix SysClosing=-2068.87, ActualClosing=-2115.58, DaysExpiry=91 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-22 00:00:00 | FY2027 P1 | SBJ | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-1350.76, ActualClosing=-1358.28, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-22 00:00:00 | FY2027 P1 | SBJ | SKU-081 | Branded Paper Carry Bag Small SysClosing=-56.05, ActualClosing=-56.81, DaysExpiry=366 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-22 00:00:00 | FY2027 P1 | SBJ | SKU-082 | Tamper-Evident Delivery Seals SysClosing=-57.27, ActualClosing=-59.63, DaysExpiry=366 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-22 00:00:00 | FY2027 P1 | SWP | SKU-016 | Sweet Potato Fries 2.5kg SysClosing=-1776.31, ActualClosing=-1807.94, DaysExpiry=61 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-21 00:00:00 | FY2027 P1 | MVG | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-645.27, ActualClosing=-675.50, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-21 00:00:00 | FY2027 P1 | SBJ | SKU-018 | Corn-on-the-Cob Frozen Half-Ear SysClosing=-19.12, ActualClosing=-19.22, DaysExpiry=61 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-09 00:00:00 | FY2027 P1 | CIC | SKU-087 | Wooden Cutlery Sets (Fork/Knife/Spoon) SysClosing=-15.18, ActualClosing=-15.18, DaysExpiry=366 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-08 00:00:00 | FY2027 P1 | BTG | SKU-016 | Sweet Potato Fries 2.5kg SysClosing=-565.52, ActualClosing=-572.94, DaysExpiry=61 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-08 00:00:00 | FY2027 P1 | BTG | SKU-042 | Shredded Cabbage & Carrot Coleslaw Mix SysClosing=-681.11, ActualClosing=-698.96, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-08 00:00:00 | FY2027 P1 | CIC | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-1046.44, ActualClosing=-1064.45, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-08 00:00:00 | FY2027 P1 | SBJ | SKU-005 | Chicken Livers Fresh Chilled SysClosing=-518.88, ActualClosing=-523.01, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-03-08 00:00:00 | FY2027 P1 | SWP | SKU-021 | Portuguese Rolls Frozen (Pack 12) SysClosing=-22.55, ActualClosing=-22.82, DaysExpiry=31 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-02-28 00:00:00 | FY2026 P13 | SWP | SKU-022 | Tortilla Wraps 10-inch (Pack 12) SysClosing=-3.26, ActualClosing=-3.47, DaysExpiry=31 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-02-21 00:00:00 | FY2026 P13 | SWP | SKU-016 | Sweet Potato Fries 2.5kg SysClosing=-372.30, ActualClosing=-388.23, DaysExpiry=61 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-02-01 00:00:00 | FY2026 P12 | SBJ | SKU-021 | Portuguese Rolls Frozen (Pack 12) SysClosing=-0.74, ActualClosing=-1.00, DaysExpiry=31 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-01-24 00:00:00 | FY2026 P12 | CIC | SKU-004 | Chicken Winglets & Drumettes SysClosing=-52.23, ActualClosing=-52.60, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-01-06 00:00:00 | FY2026 P12 | CLF | SKU-023 | Garlic Bread Baguettes Frozen SysClosing=-1.66, ActualClosing=-1.75, DaysExpiry=31 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-01-05 00:00:00 | FY2026 P12 | SBJ | SKU-022 | Tortilla Wraps 10-inch (Pack 12) SysClosing=-1.09, ActualClosing=-1.10, DaysExpiry=31 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2026-01-04 00:00:00 | FY2026 P11 | BTG | SKU-048 | Peri-Peri Basting Sauce Mild 5L SysClosing=-467.67, ActualClosing=-478.40, DaysExpiry=91 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-12-28 00:00:00 | FY2026 P11 | CLF | SKU-032 | Red Bell Peppers (Capsicum) SysClosing=-20.73, ActualClosing=-30.14, DaysExpiry=3 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-12-28 00:00:00 | FY2026 P11 | SBJ | SKU-005 | Chicken Livers Fresh Chilled SysClosing=-1410.65, ActualClosing=-1422.28, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-12-28 00:00:00 | FY2026 P11 | SBJ | SKU-047 | Peri-Peri Basting Sauce Hot 5L SysClosing=-402.05, ActualClosing=-408.11, DaysExpiry=91 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-12-23 00:00:00 | FY2026 P11 | MVG | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-4615.54, ActualClosing=-4643.73, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-12-22 00:00:00 | FY2026 P11 | MVG | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-447.11, ActualClosing=-476.51, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-11-07 00:00:00 | FY2026 P9 | BTG | SKU-005 | Chicken Livers Fresh Chilled SysClosing=-394.40, ActualClosing=-418.56, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-09-21 00:00:00 | FY2026 P8 | SBJ | SKU-006 | Chicken Tenderloins Chilled SysClosing=-70.82, ActualClosing=-98.62, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-08-24 00:00:00 | FY2026 P7 | CIC | SKU-010 | Halloumi Grilling Cheese Block SysClosing=-765.76, ActualClosing=-767.88, DaysExpiry=8 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-07-27 00:00:00 | FY2026 P6 | SBJ | SKU-018 | Corn-on-the-Cob Frozen Half-Ear SysClosing=-0.19, ActualClosing=-0.29, DaysExpiry=61 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-07-27 00:00:00 | FY2026 P6 | SWP | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-326.65, ActualClosing=-368.91, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-07-26 00:00:00 | FY2026 P6 | SWP | SKU-023 | Garlic Bread Baguettes Frozen SysClosing=-1.06, ActualClosing=-1.30, DaysExpiry=31 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-06-22 00:00:00 | FY2026 P4 | CLF | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-1156.83, ActualClosing=-1169.29, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-05-31 00:00:00 | FY2026 P4 | SWP | SKU-001 | Whole Chicken Fresh 1.3kg (Halal) SysClosing=-16.41, ActualClosing=-16.68, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-05-31 00:00:00 | FY2026 P4 | SWP | SKU-016 | Sweet Potato Fries 2.5kg SysClosing=-1162.58, ActualClosing=-1170.54, DaysExpiry=61 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-05-24 00:00:00 | FY2026 P3 | CIC | SKU-004 | Chicken Winglets & Drumettes SysClosing=-32.55, ActualClosing=-33.44, DaysExpiry=2 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-04-28 00:00:00 | FY2026 P3 | BTG | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-94.37, ActualClosing=-98.75, DaysExpiry=4 | HIGH |
| NEGATIVE_SYSTEM_STOCK | 2025-03-16 00:00:00 | FY2026 P1 | MVG | SKU-070 | Fresh Pressed Orange Juice 2L SysClosing=-531.37, ActualClosing=-575.01, DaysExpiry=4 | HIGH |
| MISSING_PRODUCTION_SHIFT | 2026-11-14 00:00:00 | FY2027 P10 | CLF | FactProduction | No daily prep log recorded for elapsed operating date | MEDIUM |
| MISSING_PRODUCTION_SHIFT | 2026-11-22 00:00:00 | FY2027 P10 | SBJ | FactProduction | No daily prep log recorded for elapsed operating date | MEDIUM |
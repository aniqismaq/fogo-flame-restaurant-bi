# Injected Controlled Defects Manifest

To prove end-to-end validation, quarantine, and operational exception detection, `python/ingestion/defect_injector.py` injects documented defects into `data/raw/` (recorded programmatically in `data/reference/injected_defects_expected.json`):

| Domain | Defect Type | Rule ID | Count | Expected Action |
| :--- | :--- | :--- | :---: | :--- |
| `raw_pos_sales` | Dirty branch aliases (`AEON BKT TINGGI`, ` bukit tinggi `, `SUNWAY PYRAMID`) | `STD_CASA` | 90 | Auto-Repair |
| `raw_pos_sales` | Inconsistent channel aliases (`Take Out`, `Partner Sales / Delivery`) | `STD_CHANNEL` | 100 | Auto-Repair |
| `raw_pos_sales` | Mixed valid dates (`DD/MM/YYYY`, `DD-Mon-YY`) | `STD_DATE` | 80 | Auto-Repair |
| `raw_pos_sales` | Blank `CustomerID` | `IMPUTE_WALKIN` | 25 | Auto-Repair |
| `raw_pos_sales` | Duplicate POS `OrderID` rows | `DQ_DUP_PK` | 120 | **Quarantine** |
| `raw_pos_sales` | Invalid calendar date (`2026-02-30`) | `DQ_INVALID_DATE` | 12 | **Quarantine** |
| `raw_pos_sales` | Extreme POS outlier (`RM 99,999.00`) | `DQ_OUTLIER_BOUNDS` | 5 | **Quarantine** |
| `raw_pos_sales` | Negative `NetSalesRM` (`-45.00`) | `DQ_OUTLIER_BOUNDS` | 6 | **Quarantine** |
| `raw_pos_sales` | Orphan `EmployeeID` (`EMP-9999`) | `DQ_FK_EMPLOYEE` | 4 | **Quarantine** |
| `raw_pos_line_items` | Negative `UnitPriceRM` (`-12.50`) | `DQ_OUTLIER_BOUNDS` | 8 | **Quarantine** |
| `raw_pos_line_items` | Orphan `MenuItemID` (`MNU-999`) | `DQ_FK_MENU` | 5 | **Quarantine** |
| `raw_purchases` | Duplicate `PO_LineID` | `DQ_DUP_PK` | 15 | **Quarantine** |
| `raw_purchases` | Blank `SupplierID` | `DQ_FK_SUPPLIER` | 5 | **Quarantine** |
| `raw_inventory_movements` | UOM aliases (`gm`, `Gram`) | `STD_UOM` | 40 | Auto-Repair |
| `raw_inventory_movements` | Orphan `SKU_ID` (`SKU-9999`) | `DQ_FK_SKU` | 6 | **Quarantine** |
| `raw_inventory_movements` | Invalid `RecipeUOM` (`UNKNOWN_UOM`) | `DQ_INVALID_UOM` | 4 | **Quarantine** |
| `raw_inventory_movements` | Negative qty on `RECEIVE` movement | `DQ_NEG_NON_RETURN` | 5 | **Quarantine** |
| `raw_pnl` | Unbalanced GL journal batch (`JRN-UNBAL-999`) | `DQ_UNBALANCED_PNL` | 3 | **Quarantine** |
| `raw_inventory_daily_snapshot` | Unlogged transfer causing negative `SysClosingQty` (`BTG`, `SKU-004`, `2026-11-18`) | `OP_NEG_STOCK` | 1 | **Exception Register** |
| `raw_production` | 2 missing production shifts (`CLF 2026-11-14`, `SBJ 2026-11-22`) | `OP_MISSING_SHIFT` | 2 | **Exception Register** |

**Total Quarantined Defect Rows Expected**: `198` (`147 + 13 + 20 + 15 + 3`) + `335` auto-repaired fields + `3` operational exceptions flagged.

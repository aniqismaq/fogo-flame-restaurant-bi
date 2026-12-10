# Data Cleaning & Quarantine Methodology

## 1. Zero-Silent-Discard Policy
Every raw input row (`data/raw/*.csv`) is either:
1. **Validated & Loaded** into Parquet staging (`data/staging/`)
2. **Auto-Repaired** via deterministic rules in `config/source_mapping.yaml` (counted in `cleaning_audit_<run_id>.json`)
3. **Quarantined** into `data/rejected/<domain>_rejected_<run_id>.csv` with `rule_id`, `rejection_reason`, `raw_row_number`, `batch_id`, and `rejected_at`.

## 2. Auto-Repaired vs. Hard-Rejected Rules

| Category | Rule / Condition | Action | Code / Config |
| :--- | :--- | :--- | :--- |
| **Branch Aliases** | `AEON BKT TINGGI`, ` bukit tinggi `, `SUNWAY PYRAMID` | Auto-Repair → `BTG`, `SWP` | `source_mapping.yaml` |
| **Channel Aliases** | `Take Out`, `Partner Sales / Delivery`, `Partners` | Auto-Repair → `TAKE_AWAY`, `DELIVERY` | `source_mapping.yaml` (`IMP-07`) |
| **UOM Standardization** | `gm`, `Gram` → `g`; `Kg` → `kg`; `Ltr` → `L` | Auto-Repair | `source_mapping.yaml` |
| **Valid Mixed Dates** | `DD/MM/YYYY`, `DD-Mon-YY` | Auto-Repair → ISO `YYYY-MM-DD` | `data_cleaner.py` |
| **Blank `CustomerID`** | Empty/null on walk-in POS checks | Auto-Repair → `WALKIN` | `data_cleaner.py` |
| **Duplicate PKs** | Duplicate `OrderID`, `PO_LineID`, etc. | Hard Reject (`DQ_DUP_PK`) | `validation_rules.yaml` |
| **Invalid Dates** | Unparseable dates (`2026-02-30`) or out of FY calendar | Hard Reject (`DQ_INVALID_DATE`) | `data_cleaner.py` |
| **Bounds / Outliers** | Fat-finger POS > RM 5,000 (`RM 99,999`) or negative prices | Hard Reject (`DQ_OUTLIER_BOUNDS`) | `validation_rules.yaml` |
| **Orphan FKs** | Unknown `SKU_ID`, `MenuItemID`, `EmployeeID`, blank `SupplierID` | Hard Reject (`DQ_FK_*`) | `data_cleaner.py` |
| **Invalid UOM / Neg Qty** | `UNKNOWN_UOM` or negative `RECEIVE` qty | Hard Reject (`DQ_INVALID_UOM`, `DQ_NEG_NON_RETURN`) | `data_cleaner.py` |
| **Unbalanced GL Batch** | `IsBalanced = False` on `raw_pnl.csv` | Hard Reject (`DQ_UNBALANCED_PNL`) | `data_cleaner.py` |

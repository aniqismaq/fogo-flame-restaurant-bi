# Data Dictionary — Fogo & Flame Kitchen BI Warehouse

Comprehensive column-level specification for all 15 Dimensions and 14 Facts stored in `database/fogo_flame_bi.duckdb` and exported to `data/processed/powerbi_export/`.

## 1. Dimension Tables

### `DimDate` (728 rows | PK: `DateKey`)
- `DateKey` (`INT`, PK, NOT NULL): `YYYYMMDD` surrogate key.
- `FullDate` (`DATE`, UNIQUE): ISO calendar date (`2025-03-03`..`2027-02-28`).
- `FiscalYear` (`VARCHAR`): `FY2026` or `FY2027`.
- `FiscalPeriod` (`VARCHAR`) / `FiscalPeriodNum` (`INT`): `P1`–`P13` (`1..13`), 28 days each.
- `FiscalWeek` (`VARCHAR`) / `FiscalWeekNum` (`INT`): `WK01`–`WK52` (`1..52`).
- `WeekOfPeriod` (`INT`): `1..4`.
- `DayOfWeekNum` (`INT`) / `DayName` (`VARCHAR`): `1=Monday`..`7=Sunday`.
- `IsWeekend`, `IsSchoolHoliday`, `IsPublicHoliday`, `IsStateHolidaySelangor`, `IsGovPayday`, `IsPromotionDay`, `IsSpecialDay`, `IsElapsedDate` (`BOOLEAN`): Malaysian calendar & cutoff flags (`IsElapsedDate = FullDate <= 2026-12-10`).
- `PublicHolidayName`, `PublicHolidaySeason`, `FestivalName` (`VARCHAR`).

### `DimTimeSlot` (26 rows | PK: `TimeSlotKey`)
- `TimeSlotKey` (`INT`), `StartTime`, `EndTime`, `HourLabel`, `HourNum` (`9..21`), `Daypart2` (`Lunch`/`Dinner`), `Daypart3` (`AM`/`Noon`/`PM`), `FeedbackDaypart` (`10am-3pm`/`3pm-6pm`/`6pm-10pm`).

### `DimCasa` (6 rows | PK: `CasaID`)
- `CasaID` (`SWP`, `MVG`, `BTG`, `CIC`, `CLF`, `SBJ`), `CasaName`, `Region`, `RSMName`, `BMName`, `OutletTier` (`Tier 1`/`Tier 2`/`Tier 3`), `LocationType`, `State`, `PatraoName`, `PatraoTenureYears`, `SeatingCapacity`, `OpenDate`, `WeeklyIncentiveTargetRM`, `IsActive`.

### `DimChannel` (3 rows | PK: `ChannelID`)
- `ChannelID` (`1`, `2`, `3`), `ChannelCode` (`EAT_IN`, `TAKE_AWAY`, `DELIVERY`), `ChannelName` (`Eat In`, `Take Away`, `Partner Delivery`), `ServiceChargeEligible` (`BOOLEAN`), `CommissionRatePct` (`DECIMAL`).

### `DimMenuItem` (45 rows | PK: `MenuItemID`)
- `MenuItemID`, `MenuItemName`, `MenuCategory`, `SubCategory`, `SellingPriceRM`, `StandardFoodCostRM`, `StandardMarginRM`, `IsCoreChicken`, `IsActive`.

### `DimInventoryItem` (120 rows | PK: `SKU_ID`)
- `SKU_ID` (`SKU-001`..`SKU-120`), `SKU_Name`, `H1_Category` (`Food`/`Beverage`/`Packaging`/`Non-Food Ops`), `H2_GroupName` (10 operational categories), `H3_ConsolidatedName`, `PurchaseUOM`, `RecipeUOM`, `PackToRecipeFactor`, `StandardCostPerRecipeUOM`, `CountType` (`DAILY`/`WEEKLY`/`MONTHLY`), `ExcludeOrdering`, `AllowWastage`, `GL_Code`, `DefaultGLAccountID`, `ShelfLifeDays`, `ReorderPointQty`, `ParLevelQty`, `MOQ`, `HalalCertified`, `PrimarySupplierID`, `Status`.

### `DimPrepItem` (35 rows | PK: `PrepItemID`)
- `PrepItemID`, `PrepCode` (UNIQUE), `DisplayName` (UNIQUE, `IMP-06`), `PrepStation` (`Combi`/`Core`/`Other`/`Thaw`), `PrepUOM`, `ShelfLifeLabel`, `CanCarryOver`, `MOQ`, `PrepMultiplier`, `PrepMultiplierRemarks`, `LinkedSKU_ID`.

### `DimRecipeBOM`, `DimGLAccount` (42 rows), `DimSupplier` (18 rows), `DimEmployeePosition` (8 rows), `DimEmployee` (~130 rows), `DimCampaign` (12 rows), `DimCustomer` (12,001 rows incl. `WALKIN`), `DimFeedbackTaxonomy` (42 rows)
- See [data_contract.md](file:///C:/Users/USER/.gemini/antigravity/scratch/fogo-flame-restaurant-bi/docs/architecture/data_contract.md) and `database/schema/01_create_dimensions.sql` for exact field types and constraints.

---

## 2. Fact Tables (14 Tables)
- **Transactional Facts**: `FactSales`, `FactSalesLineItems`, `FactPurchases`, `FactGoodsReceived`, `FactInventoryMovements`, `FactProduction`, `FactLabourHours`, `FactCustomerFeedback`.
- **Periodic Snapshot & Planning Facts**: `FactInventoryDailySnapshot` (semi-additive Opening/Closing), `FactItemUnitCost` (`IMP-05` `FY×Period×Casa×SKU`), `FactSalesTarget`, `FactSalesForecast`, `FactPNL` (`FY×Period×Casa×GLAccountID`), `FactCampaignTargets`.

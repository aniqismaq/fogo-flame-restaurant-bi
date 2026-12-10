# Fogo & Flame Kitchen BI Platform — Canonical Data Contract

**Version**: 1.0  
**Fiscal Horizon**: `FY2026` (`2025-03-03` to `2026-03-01`) + `FY2027` (`2026-03-02` to `2027-02-28`), `as_of_date = 2026-12-10 16:00` (`FY2027 P11 WK42`).  
**Warehouse Engine**: DuckDB (`database/fogo_flame_bi.duckdb`) + Parquet/CSV Power BI Export (`data/processed/powerbi_export/`).

---

## 1. Anti-Double-Counting & Modeling Invariants

1. **No Fact-to-Fact Direct Joins**: All cross-domain queries join only through conformed dimensions (`DimDate`, `DimCasa`, `DimChannel`, `DimInventoryItem`, `DimGLAccount`).
2. **Semi-Additive Inventory Snapshots**: `FactInventoryDailySnapshot` (`OpeningQty`, `OpeningCostRM`, `SysClosingQty`, `SysClosingCostRM`, `ActualClosingQty`, `ActualClosingCostRM`) MUST NOT be summed across dates. Aggregate Opening using `MIN(DateKey)` and Closing using `MAX(DateKey)`, while summing flow columns (`ReceiveQty`, `ReturnQty`, `NetTransferQty`, `TheoreticalUsageQty`, `WasteQty`).
3. **SKU Cost Isolation (`IMP-05`)**: `DimInventoryItem` stores exactly 1 row per unique `SKU_ID` (120 rows). Branch-period cost and GL mappings live in `FactItemUnitCost` (`FiscalYear × FiscalPeriod × CasaID × SKU_ID`).
4. **Unique Kitchen Display Names (`IMP-06`)**: `DimPrepItem.DisplayName` is unique across all 35 prep items.
5. **Channel Standardization (`IMP-07`)**: Canonical `DimChannel` rows are `1: EAT_IN ("Eat In")`, `2: TAKE_AWAY ("Take Away")`, `3: DELIVERY ("Partner Delivery")`.
6. **Sign-Aware P&L (`IMP-01`)**: `DimGLAccount.NormalSign` (`+1` Revenue/Other Income/Profit, `-1` COGS/Labour/OPEX) and `VarianceFavorableDirection` (`HIGHER_IS_BETTER` / `LOWER_IS_BETTER`) govern all variance math so higher Gross Profit vs. Budget is always positive/favorable.
7. **Terminology Isolation (`IMP-08`)**: Labour uses `StaffHC`; HWI4Y Customer VoC uses `GuestCovers`.
8. **Zero Division-by-Zero (`IMP-02`)**: Every SQL view uses `NULLIF(..., 0)` and every DAX measure uses `DIVIDE(..., ..., BLANK())`.

---

## 2. Dimension Tables (15 Tables)

| Table | PK | Grain | Key Columns |
| :--- | :--- | :--- | :--- |
| `DimDate` | `DateKey` (`INT`) | 1 calendar day (728 rows) | `FullDate`, `FiscalYear`, `FiscalPeriod`, `FiscalPeriodNum`, `FiscalWeek`, `FiscalWeekNum`, `WeekOfPeriod`, `DayOfWeekNum`, `DayName`, `IsWeekend`, `IsSchoolHoliday`, `IsPublicHoliday`, `PublicHolidayName`, `IsStateHolidaySelangor`, `PublicHolidaySeason`, `FestivalName`, `IsGovPayday`, `IsPromotionDay`, `IsSpecialDay`, `IsElapsedDate` |
| `DimTimeSlot` | `TimeSlotKey` (`INT`) | 1 × 30-min slot (26 rows, 09:00–22:00) | `StartTime`, `EndTime`, `HourLabel`, `HourNum`, `Daypart2`, `Daypart3`, `FeedbackDaypart` |
| `DimCasa` | `CasaID` (`VARCHAR`) | 1 outlet (6 rows: `BTG`,`CIC`,`CLF`,`SWP`,`MVG`,`SBJ`) | `CasaName`, `Region`, `RSMName`, `BMName`, `OutletTier`, `LocationType`, `State`, `PatraoName`, `PatraoTenureYears`, `SeatingCapacity`, `OpenDate`, `WeeklyIncentiveTargetRM`, `IsActive` |
| `DimChannel` | `ChannelID` (`INT`) | 1 channel (3 rows) | `ChannelCode`, `ChannelName`, `ServiceChargeEligible`, `CommissionRatePct` |
| `DimMenuItem` | `MenuItemID` (`VARCHAR`) | 1 sellable POS SKU (~45 rows) | `MenuItemName`, `MenuCategory`, `SubCategory`, `SellingPriceRM`, `StandardFoodCostRM`, `StandardMarginRM`, `IsCoreChicken`, `IsActive` |
| `DimInventoryItem` | `SKU_ID` (`VARCHAR`) | 1 inventory SKU (120 rows, 10 categories) | `SKU_Name`, `H1_Category`, `H2_GroupName`, `H3_ConsolidatedName`, `PurchaseUOM`, `RecipeUOM`, `PackToRecipeFactor`, `StandardCostPerRecipeUOM`, `CountType`, `ExcludeOrdering`, `AllowWastage`, `GL_Code`, `DefaultGLAccountID`, `ShelfLifeDays`, `ReorderPointQty`, `ParLevelQty`, `MOQ`, `HalalCertified`, `PrimarySupplierID`, `Status` |
| `DimPrepItem` | `PrepItemID` (`VARCHAR`) | 1 prep item (~35 rows) | `PrepCode`, `DisplayName` (UNIQUE), `PrepStation`, `PrepUOM`, `ShelfLifeLabel`, `CanCarryOver`, `MOQ`, `PrepMultiplier`, `PrepMultiplierRemarks`, `LinkedSKU_ID` |
| `DimRecipeBOM` | `RecipeLineID` (`VARCHAR`) | 1 BOM ingredient line | `MenuItemID`, `PrepItemID`, `SKU_ID`, `QtyPerServingRecipeUOM`, `YieldPct`, `EffectiveQtyPerServing` |
| `DimGLAccount` | `GLAccountID` (`VARCHAR`) | 1 leaf GL account (~42 rows) | `GLAccountCode`, `Level1Section`, `Level2Group`, `Level3LineItem`, `NormalSign`, `VarianceFavorableDirection`, `DisplayOrder` |
| `DimSupplier` | `SupplierID` (`VARCHAR`) | 1 approved vendor (~18 rows) | `SupplierName`, `SupplierCategory`, `ContractLeadTimeDays`, `PaymentTermsDays`, `HalalCertExpiry`, `State`, `IsActive` |
| `DimEmployeePosition` | `PositionID` (`VARCHAR`) | 1 job role (8 rows) | `PositionCode`, `PositionName`, `LabourGroup`, `EmploymentTypeDefault`, `StandardHourlyRateRM`, `OTMultiplier`, `Tier1IdealFT`, `Tier2IdealFT`, `Tier3IdealFT` |
| `DimEmployee` | `EmployeeID` (`VARCHAR`) | 1 staff member (~130 rows) | `CasaID`, `PositionID`, `EmployeeName`, `EmploymentType`, `HireDate`, `TenureYears`, `HourlyRateRM`, `Status` |
| `DimCampaign` | `CampaignID` (`VARCHAR`) | 1 campaign/sub-campaign (~12 rows) | `CampaignName`, `SubCampaignName`, `StartDate`, `EndDate`, `IsSpecificCasa`, `TargetCasaList`, `TargetDailyQtyPerCasa`, `TargetUPT`, `PromoDiscountPct` |
| `DimCustomer` | `CustomerID` (`VARCHAR`) | 1 loyalty member + `WALKIN` | `IsLoyaltyMember`, `JoinDate`, `HomeCasaID`, `LoyaltyTier`, `Segment` |
| `DimFeedbackTaxonomy` | `FeedbackCategoryID` (`VARCHAR`) | 1 category × food-type | `ComplaintCategory`, `FoodType`, `SeverityWeight` |

---

## 3. Fact Tables (14 Tables)

| Table | Type | Grain & Keys | Core Measures |
| :--- | :--- | :--- | :--- |
| `FactSales` | Transactional | `OrderID` (`DateKey`, `TimeSlotKey`, `CasaID`, `ChannelID`, `CustomerID`, `EmployeeID`, `CampaignID`) | `GrossSalesRM`, `DiscountRM`, `CompDelightRM`, `RefundRM`, `NetSalesRM`, `ServiceChargeRM`, `SST_RM`, `GuestCovers`, `IsVoided`, `IsValidOrder` |
| `FactSalesLineItems` | Transactional | `OrderLineID` (`OrderID`, `DateKey`, `CasaID`, `ChannelID`, `MenuItemID`, `CampaignID`) | `Quantity`, `UnitPriceRM`, `LineDiscountRM`, `LineNetSalesRM`, `TheoreticalFoodCostRM` |
| `FactPurchases` | Transactional | `PO_LineID` (`PO_DateKey`, `ExpectedDateKey`, `CasaID`, `SupplierID`, `SKU_ID`) | `PO_Number`, `OrderedQty`, `PurchaseUOM`, `ContractUnitCostRM`, `OrderedAmountRM`, `POStatus` |
| `FactGoodsReceived` | Transactional | `GRN_LineID` (`GRN_DateKey`, `PO_LineID`, `CasaID`, `SupplierID`, `SKU_ID`) | `GRN_Number`, `ReceivedQty`, `ActualUnitCostRM`, `ReceivedAmountRM`, `DeliveryLeadTimeDays`, `IsOnTime`, `IsInFull`, `PPV_AmountRM` |
| `FactInventoryMovements` | Transactional | `MovementID` (`DateKey`, `CasaID`, `SKU_ID`) | `MovementType`, `QuantityRecipeUOM`, `UnitCostRM`, `AmountRM`, `ReferenceDocID`, `WasteReason` |
| `FactProduction` | Transactional | `DateKey × CasaID × PrepItemID × Daypart` | `PlannedQty`, `ActualPreppedQty`, `ConsumedQty`, `CarryOverQty`, `ProductionWasteQty`, `ProductionVarianceQty` |
| `FactLabourHours` | Transactional | `DateKey × CasaID × PositionID × EmploymentType` | `StaffHC`, `PlannedRegularHrs`, `PlannedOTHrs`, `ActualRegularHrs`, `ActualOTHrs`, `ActualLabourCostRM` |
| `FactCustomerFeedback` | Transactional | `FeedbackID` (`DateKey`, `TimeSlotKey`, `CasaID`, `FeedbackCategoryID`) | `Source`, `NPS_Score`, `NPS_Bucket`, `ServiceRating`, `FoodRating`, `FeedbackSentiment`, `CommentText`, `ImprovementText` |
| `FactInventoryDailySnapshot` | Periodic Snapshot | `DateKey × CasaID × SKU_ID` | `OpeningQty`, `ReceiveQty`, `ReturnQty`, `NetTransferQty`, `TheoreticalUsageQty`, `WasteQty`, `SysClosingQty`, `ActualClosingQty`, `UnitCostRM`, `OpeningCostRM`, `ActualClosingCostRM`, `SysClosingCostRM`, `ClosingVarianceQty`, `ClosingVarianceCostRM`, `TotalVarianceQty`, `TotalVarianceCostRM`, `DaysUntilExpiry` |
| `FactItemUnitCost` | Periodic Cost | `FiscalYear × FiscalPeriod × CasaID × SKU_ID` | `GLAccountID`, `CostPerRecipeUOM` |
| `FactSalesTarget` | Plan/Target | `DateKey × TimeSlotKey × CasaID × ChannelID` | `TargetSalesRM`, `TargetTC`, `HistoricalAvgSalesRM` |
| `FactSalesForecast` | Forecast | `DateKey × CasaID` | `OriginalForecastRM`, `ManagerForecastRM`, `FinalForecastRM`, `TargetSalesRM`, `AdjReason`, `Remarks`, `SubmittedBy`, `SubmittedTimestamp`, `IsOnTimeTuesdaySubmission`, `ModelName` |
| `FactPNL` | Periodic Financial | `FiscalYear × FiscalPeriod × CasaID × GLAccountID` | `ActualRM`, `BudgetRM`, `PriorYearRM`, `FullYearBudgetRM` |
| `FactCampaignTargets` | Plan/Actual | `DateKey × CasaID × CampaignID` | `TargetQty`, `TargetUPT`, `ActualQty`, `ActualAmtRM`, `IsLiveToday` |

---

## 4. Canonical Financial & Operational Reconciliation Rules

1. **POS Net Sales = P&L Net Sales**: `SUM(FactSales.NetSalesRM) == SUM(FactPNL[Net Sales].ActualRM)` (tolerance `< RM 1.00` per Casa × Period).
2. **Service Charge Tie-Out**: `SUM(FactSales.ServiceChargeRM) == SUM(FactPNL[Other Income - Service Charge].ActualRM)` (`< RM 1.00`).
3. **Inventory Continuity**: For every `DateKey × CasaID × SKU_ID`, `OpeningQty + ReceiveQty - ReturnQty + NetTransferQty - TheoreticalUsageQty - WasteQty == SysClosingQty` (`< 0.001`).
4. **GRN = Inventory Receive**: Period GRN `ReceivedQty` matches `FactInventoryMovements[RECEIVE]` (`< 0.01`).
5. **Recipe BOM = Theoretical Usage**: Food/Bev/Pkg `FactSalesLineItems` exploded via `DimRecipeBOM` equals `TheoreticalUsageQty` (`< 0.01`).
6. **Labour Cost Tie-Out**: `SUM(FactLabourHours.ActualLabourCostRM) == SUM(FactPNL[Restaurant Labour].ActualRM)` (`< RM 1.00`).

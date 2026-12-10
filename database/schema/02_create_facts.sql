-- ============================================================================
-- Fogo & Flame Kitchen BI Platform - Fact Tables DDL (DuckDB)
-- ============================================================================

CREATE OR REPLACE TABLE FactSales (
    OrderID VARCHAR PRIMARY KEY,
    DateKey INTEGER NOT NULL,
    TimeSlotKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    ChannelID INTEGER NOT NULL,
    CustomerID VARCHAR NOT NULL,
    EmployeeID VARCHAR NOT NULL,
    CampaignID VARCHAR,
    PaymentMethod VARCHAR NOT NULL,
    GrossSalesRM DECIMAL(12,2) NOT NULL CHECK (GrossSalesRM >= 0),
    DiscountRM DECIMAL(12,2) NOT NULL CHECK (DiscountRM >= 0),
    CompDelightRM DECIMAL(12,2) NOT NULL CHECK (CompDelightRM >= 0),
    RefundRM DECIMAL(12,2) NOT NULL CHECK (RefundRM >= 0),
    NetSalesRM DECIMAL(12,2) NOT NULL CHECK (NetSalesRM >= 0),
    ServiceChargeRM DECIMAL(12,2) NOT NULL CHECK (ServiceChargeRM >= 0),
    SST_RM DECIMAL(12,2) NOT NULL CHECK (SST_RM >= 0),
    GuestCovers INTEGER NOT NULL CHECK (GuestCovers >= 1),
    IsVoided BOOLEAN NOT NULL,
    IsValidOrder BOOLEAN NOT NULL
);

CREATE OR REPLACE TABLE FactSalesLineItems (
    OrderLineID VARCHAR PRIMARY KEY,
    OrderID VARCHAR NOT NULL,
    DateKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    ChannelID INTEGER NOT NULL,
    MenuItemID VARCHAR NOT NULL,
    CampaignID VARCHAR,
    Quantity INTEGER NOT NULL CHECK (Quantity >= 1),
    UnitPriceRM DECIMAL(10,2) NOT NULL CHECK (UnitPriceRM > 0),
    LineDiscountRM DECIMAL(10,2) NOT NULL CHECK (LineDiscountRM >= 0),
    LineNetSalesRM DECIMAL(12,2) NOT NULL CHECK (LineNetSalesRM >= 0),
    TheoreticalFoodCostRM DECIMAL(12,4) NOT NULL CHECK (TheoreticalFoodCostRM >= 0)
);

CREATE OR REPLACE TABLE FactPurchases (
    PO_LineID VARCHAR PRIMARY KEY,
    PO_Number VARCHAR NOT NULL,
    PO_DateKey INTEGER NOT NULL,
    ExpectedDateKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    SupplierID VARCHAR NOT NULL,
    SKU_ID VARCHAR NOT NULL,
    OrderedQty DECIMAL(12,4) NOT NULL CHECK (OrderedQty > 0),
    PurchaseUOM VARCHAR NOT NULL,
    ContractUnitCostRM DECIMAL(12,4) NOT NULL CHECK (ContractUnitCostRM > 0),
    OrderedAmountRM DECIMAL(14,2) NOT NULL CHECK (OrderedAmountRM >= 0),
    POStatus VARCHAR NOT NULL
);

CREATE OR REPLACE TABLE FactGoodsReceived (
    GRN_LineID VARCHAR PRIMARY KEY,
    GRN_Number VARCHAR NOT NULL,
    GRN_DateKey INTEGER NOT NULL,
    PO_LineID VARCHAR NOT NULL,
    CasaID VARCHAR NOT NULL,
    SupplierID VARCHAR NOT NULL,
    SKU_ID VARCHAR NOT NULL,
    ReceivedQty DECIMAL(12,4) NOT NULL CHECK (ReceivedQty > 0),
    RecipeUOM VARCHAR NOT NULL,
    ActualUnitCostRM DECIMAL(12,4) NOT NULL CHECK (ActualUnitCostRM > 0),
    ReceivedAmountRM DECIMAL(14,2) NOT NULL CHECK (ReceivedAmountRM >= 0),
    DeliveryLeadTimeDays INTEGER NOT NULL CHECK (DeliveryLeadTimeDays >= 0),
    IsOnTime BOOLEAN NOT NULL,
    IsInFull BOOLEAN NOT NULL,
    PPV_AmountRM DECIMAL(14,4) NOT NULL
);

CREATE OR REPLACE TABLE FactInventoryMovements (
    MovementID VARCHAR PRIMARY KEY,
    DateKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    SKU_ID VARCHAR NOT NULL,
    MovementType VARCHAR NOT NULL CHECK (MovementType IN ('RECEIVE', 'RETURN', 'TRANSFER_IN', 'TRANSFER_OUT', 'USAGE_THEORETICAL', 'WASTE', 'ADJUSTMENT')),
    QuantityRecipeUOM DECIMAL(14,4) NOT NULL,
    UnitCostRM DECIMAL(12,4) NOT NULL CHECK (UnitCostRM >= 0),
    AmountRM DECIMAL(14,4) NOT NULL,
    ReferenceDocID VARCHAR,
    WasteReason VARCHAR
);

CREATE OR REPLACE TABLE FactInventoryDailySnapshot (
    DateKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    SKU_ID VARCHAR NOT NULL,
    OpeningQty DECIMAL(14,4) NOT NULL,
    ReceiveQty DECIMAL(14,4) NOT NULL,
    ReturnQty DECIMAL(14,4) NOT NULL,
    NetTransferQty DECIMAL(14,4) NOT NULL,
    TheoreticalUsageQty DECIMAL(14,4) NOT NULL,
    WasteQty DECIMAL(14,4) NOT NULL,
    SysClosingQty DECIMAL(14,4) NOT NULL,
    ActualClosingQty DECIMAL(14,4) NOT NULL,
    UnitCostRM DECIMAL(12,4) NOT NULL,
    OpeningCostRM DECIMAL(14,4) NOT NULL,
    ActualClosingCostRM DECIMAL(14,4) NOT NULL,
    SysClosingCostRM DECIMAL(14,4) NOT NULL,
    ClosingVarianceQty DECIMAL(14,4) NOT NULL,
    ClosingVarianceCostRM DECIMAL(14,4) NOT NULL,
    TotalVarianceQty DECIMAL(14,4) NOT NULL,
    TotalVarianceCostRM DECIMAL(14,4) NOT NULL,
    DaysUntilExpiry INTEGER NOT NULL,
    PRIMARY KEY (DateKey, CasaID, SKU_ID)
);

CREATE OR REPLACE TABLE FactItemUnitCost (
    FiscalYear VARCHAR NOT NULL,
    FiscalPeriod VARCHAR NOT NULL,
    CasaID VARCHAR NOT NULL,
    SKU_ID VARCHAR NOT NULL,
    GLAccountID VARCHAR NOT NULL,
    CostPerRecipeUOM DECIMAL(12,4) NOT NULL CHECK (CostPerRecipeUOM >= 0),
    PRIMARY KEY (FiscalYear, FiscalPeriod, CasaID, SKU_ID)
);

CREATE OR REPLACE TABLE FactProduction (
    DateKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    PrepItemID VARCHAR NOT NULL,
    Daypart VARCHAR NOT NULL,
    PlannedQty DECIMAL(12,4) NOT NULL CHECK (PlannedQty >= 0),
    ActualPreppedQty DECIMAL(12,4) NOT NULL CHECK (ActualPreppedQty >= 0),
    ConsumedQty DECIMAL(12,4) NOT NULL CHECK (ConsumedQty >= 0),
    CarryOverQty DECIMAL(12,4) NOT NULL CHECK (CarryOverQty >= 0),
    ProductionWasteQty DECIMAL(12,4) NOT NULL CHECK (ProductionWasteQty >= 0),
    ProductionVarianceQty DECIMAL(12,4) NOT NULL,
    PRIMARY KEY (DateKey, CasaID, PrepItemID, Daypart)
);

CREATE OR REPLACE TABLE FactLabourHours (
    DateKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    PositionID VARCHAR NOT NULL,
    EmploymentType VARCHAR NOT NULL CHECK (EmploymentType IN ('FT', 'PT')),
    StaffHC INTEGER NOT NULL CHECK (StaffHC >= 0),
    PlannedRegularHrs DECIMAL(10,2) NOT NULL CHECK (PlannedRegularHrs >= 0),
    PlannedOTHrs DECIMAL(10,2) NOT NULL CHECK (PlannedOTHrs >= 0),
    ActualRegularHrs DECIMAL(10,2) NOT NULL CHECK (ActualRegularHrs >= 0),
    ActualOTHrs DECIMAL(10,2) NOT NULL CHECK (ActualOTHrs >= 0),
    ActualLabourCostRM DECIMAL(12,2) NOT NULL CHECK (ActualLabourCostRM >= 0),
    PRIMARY KEY (DateKey, CasaID, PositionID, EmploymentType)
);

CREATE OR REPLACE TABLE FactCustomerFeedback (
    FeedbackID VARCHAR PRIMARY KEY,
    DateKey INTEGER NOT NULL,
    TimeSlotKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    FeedbackCategoryID VARCHAR NOT NULL,
    Source VARCHAR NOT NULL,
    NPS_Score INTEGER NOT NULL CHECK (NPS_Score BETWEEN 0 AND 10),
    NPS_Bucket VARCHAR NOT NULL CHECK (NPS_Bucket IN ('Promoter', 'Passive', 'Detractor')),
    ServiceRating INTEGER NOT NULL CHECK (ServiceRating BETWEEN 1 AND 5),
    FoodRating INTEGER NOT NULL CHECK (FoodRating BETWEEN 1 AND 5),
    FeedbackSentiment VARCHAR NOT NULL CHECK (FeedbackSentiment IN ('Compliment', 'Complaint', 'Suggestion')),
    CommentText VARCHAR,
    ImprovementText VARCHAR
);

CREATE OR REPLACE TABLE FactSalesTarget (
    DateKey INTEGER NOT NULL,
    TimeSlotKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    ChannelID INTEGER NOT NULL,
    TargetSalesRM DECIMAL(12,2) NOT NULL CHECK (TargetSalesRM >= 0),
    TargetTC DECIMAL(10,2) NOT NULL CHECK (TargetTC >= 0),
    HistoricalAvgSalesRM DECIMAL(12,2) NOT NULL CHECK (HistoricalAvgSalesRM >= 0),
    PRIMARY KEY (DateKey, TimeSlotKey, CasaID, ChannelID)
);

CREATE OR REPLACE TABLE FactSalesForecast (
    DateKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    OriginalForecastRM DECIMAL(12,2) NOT NULL CHECK (OriginalForecastRM >= 0),
    ManagerForecastRM DECIMAL(12,2) NOT NULL CHECK (ManagerForecastRM >= 0),
    FinalForecastRM DECIMAL(12,2) NOT NULL CHECK (FinalForecastRM >= 0),
    TargetSalesRM DECIMAL(12,2) NOT NULL CHECK (TargetSalesRM >= 0),
    AdjReason VARCHAR,
    Remarks VARCHAR,
    SubmittedBy VARCHAR,
    SubmittedTimestamp VARCHAR,
    IsOnTimeTuesdaySubmission BOOLEAN NOT NULL,
    ModelName VARCHAR NOT NULL,
    PRIMARY KEY (DateKey, CasaID)
);

CREATE OR REPLACE TABLE FactPNL (
    FiscalYear VARCHAR NOT NULL,
    FiscalPeriod VARCHAR NOT NULL,
    CasaID VARCHAR NOT NULL,
    GLAccountID VARCHAR NOT NULL,
    ActualRM DECIMAL(14,2) NOT NULL,
    BudgetRM DECIMAL(14,2) NOT NULL,
    PriorYearRM DECIMAL(14,2) NOT NULL,
    FullYearBudgetRM DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (FiscalYear, FiscalPeriod, CasaID, GLAccountID)
);

CREATE OR REPLACE TABLE FactCampaignTargets (
    DateKey INTEGER NOT NULL,
    CasaID VARCHAR NOT NULL,
    CampaignID VARCHAR NOT NULL,
    TargetQty DECIMAL(10,2) NOT NULL CHECK (TargetQty >= 0),
    TargetUPT DECIMAL(10,3) NOT NULL CHECK (TargetUPT >= 0),
    ActualQty DECIMAL(10,2) NOT NULL CHECK (ActualQty >= 0),
    ActualAmtRM DECIMAL(12,2) NOT NULL CHECK (ActualAmtRM >= 0),
    IsLiveToday BOOLEAN NOT NULL,
    PRIMARY KEY (DateKey, CasaID, CampaignID)
);

-- ============================================================================
-- Fogo & Flame Kitchen BI Platform - Dimension Tables DDL (DuckDB)
-- ============================================================================

CREATE OR REPLACE TABLE DimDate (
    DateKey INTEGER PRIMARY KEY,
    FullDate DATE NOT NULL UNIQUE,
    FiscalYear VARCHAR NOT NULL,
    FiscalPeriod VARCHAR NOT NULL,
    FiscalPeriodNum INTEGER NOT NULL CHECK (FiscalPeriodNum BETWEEN 1 AND 13),
    FiscalWeek VARCHAR NOT NULL,
    FiscalWeekNum INTEGER NOT NULL CHECK (FiscalWeekNum BETWEEN 1 AND 52),
    WeekOfPeriod INTEGER NOT NULL CHECK (WeekOfPeriod BETWEEN 1 AND 4),
    DayOfWeekNum INTEGER NOT NULL CHECK (DayOfWeekNum BETWEEN 1 AND 7),
    DayName VARCHAR NOT NULL,
    IsWeekend BOOLEAN NOT NULL,
    IsSchoolHoliday BOOLEAN NOT NULL,
    IsPublicHoliday BOOLEAN NOT NULL,
    PublicHolidayName VARCHAR NOT NULL,
    IsStateHolidaySelangor BOOLEAN NOT NULL,
    PublicHolidaySeason VARCHAR NOT NULL,
    FestivalName VARCHAR NOT NULL,
    IsGovPayday BOOLEAN NOT NULL,
    IsPromotionDay BOOLEAN NOT NULL,
    IsSpecialDay BOOLEAN NOT NULL,
    IsElapsedDate BOOLEAN NOT NULL
);

CREATE OR REPLACE TABLE DimTimeSlot (
    TimeSlotKey INTEGER PRIMARY KEY,
    StartTime VARCHAR NOT NULL,
    EndTime VARCHAR NOT NULL,
    HourLabel VARCHAR NOT NULL,
    HourNum INTEGER NOT NULL CHECK (HourNum BETWEEN 9 AND 22),
    Daypart2 VARCHAR NOT NULL,
    Daypart3 VARCHAR NOT NULL,
    FeedbackDaypart VARCHAR NOT NULL
);

CREATE OR REPLACE TABLE DimCasa (
    CasaID VARCHAR PRIMARY KEY,
    CasaName VARCHAR NOT NULL,
    Region VARCHAR NOT NULL,
    RSMName VARCHAR NOT NULL,
    BMName VARCHAR NOT NULL,
    OutletTier VARCHAR NOT NULL CHECK (OutletTier IN ('Tier 1', 'Tier 2', 'Tier 3')),
    LocationType VARCHAR NOT NULL,
    State VARCHAR NOT NULL,
    PatraoName VARCHAR NOT NULL,
    PatraoTenureYears DECIMAL(5,2) NOT NULL CHECK (PatraoTenureYears >= 0),
    SeatingCapacity INTEGER NOT NULL CHECK (SeatingCapacity > 0),
    OpenDate DATE NOT NULL,
    WeeklyIncentiveTargetRM DECIMAL(12,2) NOT NULL CHECK (WeeklyIncentiveTargetRM > 0),
    IsActive BOOLEAN NOT NULL
);

CREATE OR REPLACE TABLE DimChannel (
    ChannelID INTEGER PRIMARY KEY,
    ChannelCode VARCHAR NOT NULL UNIQUE,
    ChannelName VARCHAR NOT NULL UNIQUE,
    ServiceChargeEligible BOOLEAN NOT NULL,
    CommissionRatePct DECIMAL(5,2) NOT NULL CHECK (CommissionRatePct >= 0)
);

CREATE OR REPLACE TABLE DimMenuItem (
    MenuItemID VARCHAR PRIMARY KEY,
    MenuItemName VARCHAR NOT NULL,
    MenuCategory VARCHAR NOT NULL,
    SubCategory VARCHAR NOT NULL,
    SellingPriceRM DECIMAL(10,2) NOT NULL CHECK (SellingPriceRM > 0),
    StandardFoodCostRM DECIMAL(10,4) NOT NULL CHECK (StandardFoodCostRM >= 0),
    StandardMarginRM DECIMAL(10,4) NOT NULL,
    IsCoreChicken BOOLEAN NOT NULL,
    IsActive BOOLEAN NOT NULL
);

CREATE OR REPLACE TABLE DimInventoryItem (
    SKU_ID VARCHAR PRIMARY KEY,
    SKU_Name VARCHAR NOT NULL,
    H1_Category VARCHAR NOT NULL,
    H2_GroupName VARCHAR NOT NULL,
    H3_ConsolidatedName VARCHAR NOT NULL,
    PurchaseUOM VARCHAR NOT NULL,
    RecipeUOM VARCHAR NOT NULL,
    PackToRecipeFactor DECIMAL(12,4) NOT NULL CHECK (PackToRecipeFactor > 0),
    StandardCostPerRecipeUOM DECIMAL(12,4) NOT NULL CHECK (StandardCostPerRecipeUOM >= 0),
    CountType VARCHAR NOT NULL CHECK (CountType IN ('DAILY', 'WEEKLY', 'MONTHLY')),
    ExcludeOrdering BOOLEAN NOT NULL,
    AllowWastage BOOLEAN NOT NULL,
    GL_Code VARCHAR NOT NULL,
    DefaultGLAccountID VARCHAR NOT NULL,
    ShelfLifeDays INTEGER NOT NULL CHECK (ShelfLifeDays > 0),
    ReorderPointQty DECIMAL(12,2) NOT NULL CHECK (ReorderPointQty >= 0),
    ParLevelQty DECIMAL(12,2) NOT NULL CHECK (ParLevelQty >= 0),
    MOQ DECIMAL(12,2) NOT NULL CHECK (MOQ >= 0),
    HalalCertified BOOLEAN NOT NULL,
    PrimarySupplierID VARCHAR NOT NULL,
    Status VARCHAR NOT NULL CHECK (Status IN ('A', 'I'))
);

CREATE OR REPLACE TABLE DimPrepItem (
    PrepItemID VARCHAR PRIMARY KEY,
    PrepCode VARCHAR NOT NULL UNIQUE,
    DisplayName VARCHAR NOT NULL UNIQUE,
    PrepStation VARCHAR NOT NULL CHECK (PrepStation IN ('Combi', 'Core', 'Other', 'Thaw')),
    PrepUOM VARCHAR NOT NULL,
    ShelfLifeLabel VARCHAR NOT NULL,
    CanCarryOver BOOLEAN NOT NULL,
    MOQ DECIMAL(10,2) NOT NULL CHECK (MOQ >= 0),
    PrepMultiplier DECIMAL(10,4) NOT NULL CHECK (PrepMultiplier > 0),
    PrepMultiplierRemarks VARCHAR NOT NULL,
    LinkedSKU_ID VARCHAR NOT NULL
);

CREATE OR REPLACE TABLE DimRecipeBOM (
    RecipeLineID VARCHAR PRIMARY KEY,
    MenuItemID VARCHAR NOT NULL,
    PrepItemID VARCHAR,
    SKU_ID VARCHAR NOT NULL,
    QtyPerServingRecipeUOM DECIMAL(12,4) NOT NULL CHECK (QtyPerServingRecipeUOM > 0),
    YieldPct DECIMAL(5,4) NOT NULL CHECK (YieldPct > 0 AND YieldPct <= 1.0),
    EffectiveQtyPerServing DECIMAL(12,4) NOT NULL CHECK (EffectiveQtyPerServing > 0)
);

CREATE OR REPLACE TABLE DimGLAccount (
    GLAccountID VARCHAR PRIMARY KEY,
    GLAccountCode VARCHAR NOT NULL UNIQUE,
    Level1Section VARCHAR NOT NULL,
    Level2Group VARCHAR NOT NULL,
    Level3LineItem VARCHAR NOT NULL,
    NormalSign INTEGER NOT NULL CHECK (NormalSign IN (1, -1)),
    VarianceFavorableDirection VARCHAR NOT NULL CHECK (VarianceFavorableDirection IN ('HIGHER_IS_BETTER', 'LOWER_IS_BETTER')),
    DisplayOrder INTEGER NOT NULL
);

CREATE OR REPLACE TABLE DimSupplier (
    SupplierID VARCHAR PRIMARY KEY,
    SupplierName VARCHAR NOT NULL,
    SupplierCategory VARCHAR NOT NULL,
    ContractLeadTimeDays INTEGER NOT NULL CHECK (ContractLeadTimeDays >= 1),
    PaymentTermsDays INTEGER NOT NULL CHECK (PaymentTermsDays >= 0),
    HalalCertExpiry DATE NOT NULL,
    State VARCHAR NOT NULL,
    IsActive BOOLEAN NOT NULL
);

CREATE OR REPLACE TABLE DimEmployeePosition (
    PositionID VARCHAR PRIMARY KEY,
    PositionCode VARCHAR NOT NULL UNIQUE,
    PositionName VARCHAR NOT NULL,
    LabourGroup VARCHAR NOT NULL CHECK (LabourGroup IN ('Casa Mgmt', 'Core Team')),
    EmploymentTypeDefault VARCHAR NOT NULL CHECK (EmploymentTypeDefault IN ('FT', 'PT')),
    StandardHourlyRateRM DECIMAL(10,2) NOT NULL CHECK (StandardHourlyRateRM > 0),
    OTMultiplier DECIMAL(4,2) NOT NULL CHECK (OTMultiplier >= 1.0),
    Tier1IdealFT INTEGER NOT NULL,
    Tier2IdealFT INTEGER NOT NULL,
    Tier3IdealFT INTEGER NOT NULL
);

CREATE OR REPLACE TABLE DimEmployee (
    EmployeeID VARCHAR PRIMARY KEY,
    CasaID VARCHAR NOT NULL,
    PositionID VARCHAR NOT NULL,
    EmployeeName VARCHAR NOT NULL,
    EmploymentType VARCHAR NOT NULL CHECK (EmploymentType IN ('FT', 'PT')),
    HireDate DATE NOT NULL,
    TenureYears DECIMAL(5,2) NOT NULL CHECK (TenureYears >= 0),
    HourlyRateRM DECIMAL(10,2) NOT NULL CHECK (HourlyRateRM > 0),
    Status VARCHAR NOT NULL CHECK (Status IN ('Active', 'Inactive'))
);

CREATE OR REPLACE TABLE DimCampaign (
    CampaignID VARCHAR PRIMARY KEY,
    CampaignName VARCHAR NOT NULL,
    SubCampaignName VARCHAR NOT NULL,
    StartDate DATE NOT NULL,
    EndDate DATE NOT NULL,
    IsSpecificCasa BOOLEAN NOT NULL,
    TargetCasaList VARCHAR NOT NULL,
    TargetDailyQtyPerCasa DECIMAL(10,2) NOT NULL,
    TargetUPT DECIMAL(10,3) NOT NULL,
    PromoDiscountPct DECIMAL(5,2) NOT NULL
);

CREATE OR REPLACE TABLE DimCustomer (
    CustomerID VARCHAR PRIMARY KEY,
    IsLoyaltyMember BOOLEAN NOT NULL,
    JoinDate DATE,
    HomeCasaID VARCHAR,
    LoyaltyTier VARCHAR NOT NULL,
    Segment VARCHAR NOT NULL
);

CREATE OR REPLACE TABLE DimFeedbackTaxonomy (
    FeedbackCategoryID VARCHAR PRIMARY KEY,
    ComplaintCategory VARCHAR NOT NULL,
    FoodType VARCHAR NOT NULL,
    SeverityWeight DECIMAL(5,2) NOT NULL
);

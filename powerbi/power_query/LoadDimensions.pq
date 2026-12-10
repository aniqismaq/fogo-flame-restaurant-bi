// Power Query M Scripts — Dimension Tables
let
    DimDate = let
        Src = fnLoadExportTable("DimDate"),
        Typed = Table.TransformColumnTypes(Src, {
            {"DateKey", Int64.Type}, {"FullDate", type date}, {"FiscalYear", type text},
            {"FiscalPeriod", type text}, {"FiscalPeriodNum", Int64.Type},
            {"FiscalWeek", type text}, {"FiscalWeekNum", Int64.Type},
            {"WeekOfPeriod", Int64.Type}, {"DayOfWeekNum", Int64.Type}, {"DayName", type text},
            {"IsWeekend", type logical}, {"IsSchoolHoliday", type logical},
            {"IsPublicHoliday", type logical}, {"PublicHolidayName", type text},
            {"IsStateHolidaySelangor", type logical}, {"PublicHolidaySeason", type text},
            {"FestivalName", type text}, {"IsGovPayday", type logical},
            {"IsPromotionDay", type logical}, {"IsSpecialDay", type logical},
            {"IsElapsedDate", type logical}
        })
    in Typed,

    DimCasa = let
        Src = fnLoadExportTable("DimCasa"),
        Typed = Table.TransformColumnTypes(Src, {
            {"CasaID", type text}, {"CasaName", type text}, {"Region", type text},
            {"RSMName", type text}, {"BMName", type text}, {"OutletTier", type text},
            {"LocationType", type text}, {"State", type text}, {"PatraoName", type text},
            {"PatraoTenureYears", type number}, {"SeatingCapacity", Int64.Type},
            {"OpenDate", type date}, {"WeeklyIncentiveTargetRM", Currency.Type}, {"IsActive", type logical}
        })
    in Typed,

    DimInventoryItem = let
        Src = fnLoadExportTable("DimInventoryItem"),
        Typed = Table.TransformColumnTypes(Src, {
            {"SKU_ID", type text}, {"SKU_Name", type text}, {"H1_Category", type text},
            {"H2_GroupName", type text}, {"H3_ConsolidatedName", type text},
            {"PurchaseUOM", type text}, {"RecipeUOM", type text},
            {"PackToRecipeFactor", type number}, {"StandardCostPerRecipeUOM", type number},
            {"CountType", type text}, {"ExcludeOrdering", type logical},
            {"AllowWastage", type logical}, {"GL_Code", type text},
            {"DefaultGLAccountID", type text}, {"ShelfLifeDays", Int64.Type},
            {"ReorderPointQty", type number}, {"ParLevelQty", type number},
            {"MOQ", type number}, {"HalalCertified", type logical},
            {"PrimarySupplierID", type text}, {"Status", type text}
        })
    in Typed,

    DimGLAccount = let
        Src = fnLoadExportTable("DimGLAccount"),
        Typed = Table.TransformColumnTypes(Src, {
            {"GLAccountID", type text}, {"GLAccountCode", type text},
            {"Level1Section", type text}, {"Level2Group", type text},
            {"Level3LineItem", type text}, {"NormalSign", Int64.Type},
            {"VarianceFavorableDirection", type text}, {"DisplayOrder", Int64.Type}
        })
    in Typed
in
    [DimDate = DimDate, DimCasa = DimCasa, DimInventoryItem = DimInventoryItem, DimGLAccount = DimGLAccount]

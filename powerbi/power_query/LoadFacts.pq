// Power Query M Scripts — Core Fact Tables (Explicit Types & Fiscal Period Sort Keys)
let
    FactSales = let
        Src = fnLoadExportTable("FactSales"),
        Typed = Table.TransformColumnTypes(Src, {
            {"OrderID", type text}, {"DateKey", Int64.Type}, {"TimeSlotKey", Int64.Type},
            {"CasaID", type text}, {"ChannelID", Int64.Type}, {"CustomerID", type text},
            {"EmployeeID", type text}, {"CampaignID", type text}, {"PaymentMethod", type text},
            {"GrossSalesRM", Currency.Type}, {"DiscountRM", Currency.Type},
            {"CompDelightRM", Currency.Type}, {"RefundRM", Currency.Type},
            {"NetSalesRM", Currency.Type}, {"ServiceChargeRM", Currency.Type},
            {"SST_RM", Currency.Type}, {"GuestCovers", Int64.Type},
            {"IsVoided", type logical}, {"IsValidOrder", type logical}
        })
    in Typed,

    FactPNL = let
        Src = fnLoadExportTable("FactPNL"),
        Typed = Table.TransformColumnTypes(Src, {
            {"FiscalYear", type text}, {"FiscalPeriod", type text}, {"CasaID", type text},
            {"GLAccountID", type text}, {"ActualRM", Currency.Type},
            {"BudgetRM", Currency.Type}, {"PriorYearRM", Currency.Type},
            {"FullYearBudgetRM", Currency.Type}
        }),
        WithSort = Table.AddColumn(Typed, "FiscalPeriodNum", each Int64.From(Text.Replace([FiscalPeriod], "P", "")), Int64.Type)
    in WithSort,

    FactInventoryDailySnapshot = let
        Src = fnLoadExportTable("FactInventoryDailySnapshot"),
        Typed = Table.TransformColumnTypes(Src, {
            {"DateKey", Int64.Type}, {"CasaID", type text}, {"SKU_ID", type text},
            {"OpeningQty", type number}, {"ReceiveQty", type number}, {"ReturnQty", type number},
            {"NetTransferQty", type number}, {"TheoreticalUsageQty", type number},
            {"WasteQty", type number}, {"SysClosingQty", type number},
            {"ActualClosingQty", type number}, {"UnitCostRM", type number},
            {"OpeningCostRM", Currency.Type}, {"ActualClosingCostRM", Currency.Type},
            {"SysClosingCostRM", Currency.Type}, {"ClosingVarianceQty", type number},
            {"ClosingVarianceCostRM", Currency.Type}, {"TotalVarianceQty", type number},
            {"TotalVarianceCostRM", Currency.Type}, {"DaysUntilExpiry", Int64.Type}
        })
    in Typed
in
    [FactSales = FactSales, FactPNL = FactPNL, FactInventoryDailySnapshot = FactInventoryDailySnapshot]

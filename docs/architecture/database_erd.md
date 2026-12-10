# Database Entity-Relationship Diagram (DuckDB Star Schema)

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "DateKey"
    DimTimeSlot ||--o{ FactSales : "TimeSlotKey"
    DimCasa ||--o{ FactSales : "CasaID"
    DimChannel ||--o{ FactSales : "ChannelID"
    DimCustomer ||--o{ FactSales : "CustomerID"
    DimEmployee ||--o{ FactSales : "EmployeeID"
    DimCampaign ||--o{ FactSales : "CampaignID"

    DimDate ||--o{ FactSalesLineItems : "DateKey"
    DimMenuItem ||--o{ FactSalesLineItems : "MenuItemID"
    DimMenuItem ||--o{ DimRecipeBOM : "MenuItemID"
    DimInventoryItem ||--o{ DimRecipeBOM : "SKU_ID"
    DimPrepItem ||--o{ DimRecipeBOM : "PrepItemID"

    DimInventoryItem ||--o{ FactInventoryDailySnapshot : "SKU_ID"
    DimInventoryItem ||--o{ FactItemUnitCost : "SKU_ID"
    DimSupplier ||--o{ FactPurchases : "SupplierID"
    DimSupplier ||--o{ FactGoodsReceived : "SupplierID"
    DimGLAccount ||--o{ FactPNL : "GLAccountID"
    DimEmployeePosition ||--o{ FactLabourHours : "PositionID"
    DimFeedbackTaxonomy ||--o{ FactCustomerFeedback : "FeedbackCategoryID"
```

See [data_contract.md](file:///C:/Users/USER/.gemini/antigravity/scratch/fogo-flame-restaurant-bi/docs/architecture/data_contract.md) for full primary key, foreign key, and grain definitions across all 15 Dimensions and 14 Facts.

# Power BI Star Schema ERD & Relationship Matrix

## 1. Conformed Star Schema Diagram

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "DateKey"
    DimDate ||--o{ FactSalesLineItems : "DateKey"
    DimDate ||--o{ FactInventoryDailySnapshot : "DateKey"
    DimDate ||--o{ FactLabourHours : "DateKey"
    DimDate ||--o{ FactCustomerFeedback : "DateKey"
    DimDate ||--o{ FactSalesTarget : "DateKey"
    DimDate ||--o{ FactSalesForecast : "DateKey"
    DimDate ||--o{ FactProduction : "DateKey"
    DimDate ||--o{ FactCampaignTargets : "DateKey"

    DimCasa ||--o{ FactSales : "CasaID"
    DimCasa ||--o{ FactInventoryDailySnapshot : "CasaID"
    DimCasa ||--o{ FactPNL : "CasaID"
    DimCasa ||--o{ FactLabourHours : "CasaID"
    DimCasa ||--o{ FactCustomerFeedback : "CasaID"
    DimCasa ||--o{ FactSalesForecast : "CasaID"
    DimCasa ||--o{ FactProduction : "CasaID"
    DimCasa ||--o{ FactGoodsReceived : "CasaID"

    DimChannel ||--o{ FactSales : "ChannelID"
    DimChannel ||--o{ FactSalesTarget : "ChannelID"
    DimTimeSlot ||--o{ FactSales : "TimeSlotKey"
    DimTimeSlot ||--o{ FactSalesTarget : "TimeSlotKey"
    DimMenuItem ||--o{ FactSalesLineItems : "MenuItemID"
    DimInventoryItem ||--o{ FactInventoryDailySnapshot : "SKU_ID"
    DimInventoryItem ||--o{ FactGoodsReceived : "SKU_ID"
    DimInventoryItem ||--o{ FactItemUnitCost : "SKU_ID"
    DimGLAccount ||--o{ FactPNL : "GLAccountID"
    DimSupplier ||--o{ FactGoodsReceived : "SupplierID"
    DimEmployeePosition ||--o{ FactLabourHours : "PositionID"
    DimCampaign ||--o{ FactCampaignTargets : "CampaignID"
    DimCustomer ||--o{ FactSales : "CustomerID"
    DimFeedbackTaxonomy ||--o{ FactCustomerFeedback : "FeedbackCategoryID"
```

## 2. Relationship Matrix (Single-Direction `1:*` Only)

| From (1-Side Dimension) | To (*-Side Fact) | Key Column | Cardinality | Cross-Filter | Active |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DimDate` | `FactSales`, `FactSalesLineItems`, `FactInventoryDailySnapshot`, `FactLabourHours`, `FactCustomerFeedback`, `FactSalesTarget`, `FactSalesForecast`, `FactProduction`, `FactCampaignTargets` | `DateKey` | `1:*` | Single | Yes |
| `DimCasa` | All 14 Fact Tables | `CasaID` | `1:*` | Single | Yes |
| `DimChannel` | `FactSales`, `FactSalesLineItems`, `FactSalesTarget` | `ChannelID` | `1:*` | Single | Yes |
| `DimTimeSlot` | `FactSales`, `FactSalesTarget`, `FactCustomerFeedback` | `TimeSlotKey` | `1:*` | Single | Yes |
| `DimInventoryItem` | `FactInventoryDailySnapshot`, `FactInventoryMovements`, `FactPurchases`, `FactGoodsReceived`, `FactItemUnitCost`, `DimRecipeBOM` | `SKU_ID` | `1:*` | Single | Yes |
| `DimGLAccount` | `FactPNL`, `FactItemUnitCost` | `GLAccountID` | `1:*` | Single | Yes |
| `DimEmployeePosition` | `FactLabourHours`, `DimEmployee` | `PositionID` | `1:*` | Single | Yes |
| `DimCampaign` | `FactCampaignTargets`, `FactSales` | `CampaignID` | `1:*` | Single | Yes |
| `DimCustomer` | `FactSales` | `CustomerID` | `1:*` | Single | Yes |
| `DimFeedbackTaxonomy` | `FactCustomerFeedback` | `FeedbackCategoryID` | `1:*` | Single | Yes |

> **Anti-Double-Counting Rule**: Zero direct Fact-to-Fact relationships exist. Cross-domain metrics (e.g., `Shrinkage % of Net Sales`, `TPLH`, `Food Cost %`) evaluate independent measures via shared conformed Dimensions.

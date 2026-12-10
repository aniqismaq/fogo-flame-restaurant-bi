# DAX Reference Guide

All Power BI measures live under `powerbi/dax/` organized into 8 modular Display Folders:

1. `01_Sales_Measures.dax`: `Net Sales (RM)`, `TC`, `AC`, `Member TC %`, `PTD Target (RM)` vs `Full Period Target (RM)` (`IMP-03`), `Balance to Go Sales Target (RM)`, `FP_Sales_Metric` Field Parameter.
2. `02_PNL_Measures.dax`: Hierarchical P&L roll-ups (`GP without Service Charge`, `GP with Service Charge`, `EBITDA (Before LTIP & FOREX)`), `IMP-01` sign-aware `PNL Favorable Variance vs Budget (RM)`, `PNL Balance to Go (RM)`.
3. `03_Inventory_FoodCost_Measures.dax`: Semi-additive `Inventory Opening` (`MIN(DateKey)`) and `Inventory Closing` (`MAX(DateKey)`), `Shrinkage % of Net Sales`, `DOH (Days)`, `Theoretical Food Cost %` vs `Actual Food Cost %`, `PPV`, `OTIF %`, `FP_Inventory_Unit_Toggle`.
4. `04_Production_Forecast_Measures.dax`: `Original Forecast WAPE %`, `Manager Forecast WAPE %`, `Forecast Value Added (FVA pp)`, `Planned/Actual/Waste Prep Qty`.
5. `05_Labour_Workforce_Measures.dax`: `Hours Diff`, `TPLH (*Core Team only)`, `SPLH`, `Tier Peer Avg TPLH`, `Labour Cost % of Net Sales`.
6. `06_Campaign_Loyalty_Measures.dax`: Empty-state safe (`COALESCE`) campaign KPIs (`IMP-04`).
7. `07_Customer_VoC_Measures.dax`: `NPS %`, `Service/Food Quality % (**Rating 5 only)`, `Promoters Needed for 60% Target`, `Complaints per 1000 Guest Covers` (`IMP-08`), `FP_HWI4Y_Denominator`.
8. `08_Dynamic_Narratives_UX.dax`: `Live Sales Coaching Narrative`, `NPS Target Tracker Narrative`, 5 dynamic P&L variance commentary measures (`TOPN` + `CONCATENATEX`), and `Safe Sales Variance % Display` (`IMP-02`).

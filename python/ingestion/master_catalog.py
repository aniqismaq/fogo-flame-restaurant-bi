"""Master dimensions and 120-SKU full-restaurant catalog definitions."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Tuple

import numpy as np
import pandas as pd


def build_dim_time_slot() -> pd.DataFrame:
    """26 x 30-minute intraday slots from 09:00 to 22:00."""
    rows = []
    slot_id = 1
    for hour in range(9, 22):
        for minute in (0, 30):
            start = f"{hour:02d}:{minute:02d}"
            end_h = hour + (1 if minute == 30 else 0)
            end_m = 0 if minute == 30 else 30
            end = f"{end_h:02d}:{end_m:02d}"
            ampm = "AM" if hour < 12 else "PM"
            h12 = hour if hour <= 12 else hour - 12
            hour_label = f"{h12:02d}:00 {ampm}"
            daypart2 = "Lunch" if hour < 16 else "Dinner"
            daypart3 = "AM" if hour < 12 else ("Noon" if hour < 17 else "PM")
            fb_daypart = "10am-3pm" if hour < 15 else ("3pm-6pm" if hour < 18 else "6pm-10pm")
            rows.append(
                {
                    "TimeSlotKey": slot_id,
                    "StartTime": start,
                    "EndTime": end,
                    "HourLabel": hour_label,
                    "HourNum": hour,
                    "Daypart2": daypart2,
                    "Daypart3": daypart3,
                    "FeedbackDaypart": fb_daypart,
                }
            )
            slot_id += 1
    return pd.DataFrame(rows)


def build_dim_casa() -> pd.DataFrame:
    """6 Klang Valley / Selangor Casas."""
    return pd.DataFrame(
        [
            {
                "CasaID": "SWP",
                "CasaName": "Sunway Pyramid",
                "Region": "Central South",
                "RSMName": "Faridzul Hakim",
                "BMName": "Mei Ling Tan",
                "OutletTier": "Tier 1",
                "LocationType": "High-Traffic Destination Mall",
                "State": "Selangor",
                "PatraoName": "Hafizuddin Razak",
                "PatraoTenureYears": 4.2,
                "SeatingCapacity": 148,
                "OpenDate": date(2020, 6, 15),
                "WeeklyIncentiveTargetRM": 78000.0,
                "IsActive": True,
            },
            {
                "CasaID": "MVG",
                "CasaName": "Mid Valley Gardens",
                "Region": "Central South",
                "RSMName": "Faridzul Hakim",
                "BMName": "Mei Ling Tan",
                "OutletTier": "Tier 1",
                "LocationType": "Premier City Mall",
                "State": "Kuala Lumpur",
                "PatraoName": "Kavitha Subramaniam",
                "PatraoTenureYears": 5.1,
                "SeatingCapacity": 156,
                "OpenDate": date(2019, 11, 1),
                "WeeklyIncentiveTargetRM": 82000.0,
                "IsActive": True,
            },
            {
                "CasaID": "BTG",
                "CasaName": "Bukit Tinggi",
                "Region": "Central North",
                "RSMName": "Nadia Sofea",
                "BMName": "Arvind Kumar",
                "OutletTier": "Tier 2",
                "LocationType": "Mall Anchor",
                "State": "Selangor",
                "PatraoName": "Daniel Wong",
                "PatraoTenureYears": 2.8,
                "SeatingCapacity": 118,
                "OpenDate": date(2021, 8, 20),
                "WeeklyIncentiveTargetRM": 56000.0,
                "IsActive": True,
            },
            {
                "CasaID": "CIC",
                "CasaName": "Central i-City",
                "Region": "Central North",
                "RSMName": "Nadia Sofea",
                "BMName": "Arvind Kumar",
                "OutletTier": "Tier 2",
                "LocationType": "Mall Flagship",
                "State": "Selangor",
                "PatraoName": "Siti Nurhaliza Aziz",
                "PatraoTenureYears": 3.4,
                "SeatingCapacity": 124,
                "OpenDate": date(2021, 3, 10),
                "WeeklyIncentiveTargetRM": 59000.0,
                "IsActive": True,
            },
            {
                "CasaID": "CLF",
                "CasaName": "Coalfields",
                "Region": "Central North",
                "RSMName": "Nadia Sofea",
                "BMName": "Jason Lim",
                "OutletTier": "Tier 3",
                "LocationType": "Suburban Retail Park",
                "State": "Selangor",
                "PatraoName": "Amirul Mukminin",
                "PatraoTenureYears": 1.4,
                "SeatingCapacity": 92,
                "OpenDate": date(2024, 1, 12),
                "WeeklyIncentiveTargetRM": 38000.0,
                "IsActive": True,
            },
            {
                "CasaID": "SBJ",
                "CasaName": "Subang Jaya SS15",
                "Region": "Central South",
                "RSMName": "Faridzul Hakim",
                "BMName": "Jason Lim",
                "OutletTier": "Tier 3",
                "LocationType": "High-Street / University Hub",
                "State": "Selangor",
                "PatraoName": "Priya Nair",
                "PatraoTenureYears": 2.1,
                "SeatingCapacity": 96,
                "OpenDate": date(2023, 5, 5),
                "WeeklyIncentiveTargetRM": 42000.0,
                "IsActive": True,
            },
        ]
    )


def build_dim_channel() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"ChannelID": 1, "ChannelCode": "EAT_IN", "ChannelName": "Eat In", "ServiceChargeEligible": True, "CommissionRatePct": 0.0},
            {"ChannelID": 2, "ChannelCode": "TAKE_AWAY", "ChannelName": "Take Away", "ServiceChargeEligible": False, "CommissionRatePct": 0.0},
            {"ChannelID": 3, "ChannelCode": "DELIVERY", "ChannelName": "Partner Delivery", "ServiceChargeEligible": False, "CommissionRatePct": 22.0},
        ]
    )


def build_dim_gl_account() -> pd.DataFrame:
    """42 leaf GL accounts with explicit NormalSign and VarianceFavorableDirection (IMP-01)."""
    rows = [
        # Net Sales (+1, HIGHER_IS_BETTER)
        ("GL-1010", "4010", "Net Sales", "Eat In", "Eat In Food & Beverage Sales", 1, "HIGHER_IS_BETTER", 10),
        ("GL-1020", "4020", "Net Sales", "Take Away", "Take Away Food & Beverage Sales", 1, "HIGHER_IS_BETTER", 20),
        ("GL-1030", "4030", "Net Sales", "Partner Delivery", "Partner Delivery Sales (Grab/Foodpanda)", 1, "HIGHER_IS_BETTER", 30),
        # COGS (-1, LOWER_IS_BETTER)
        ("GL-2010", "5010", "COGS", "COS - Restaurant", "COS - Fresh Poultry & Proteins", -1, "LOWER_IS_BETTER", 40),
        ("GL-2020", "5020", "COGS", "COS - Restaurant", "COS - Frozen Sides & Bakery", -1, "LOWER_IS_BETTER", 50),
        ("GL-2030", "5030", "COGS", "COS - Restaurant", "COS - Fresh Produce & Herbs", -1, "LOWER_IS_BETTER", 60),
        ("GL-2040", "5040", "COGS", "COS - Restaurant", "COS - Ambient, Dry Goods & Sauces", -1, "LOWER_IS_BETTER", 70),
        ("GL-2050", "5050", "COGS", "COS - Restaurant", "COS - Beverages & Bar", -1, "LOWER_IS_BETTER", 80),
        ("GL-2060", "5060", "COGS", "Distribution costs (COS)", "Cold-Chain & Warehouse Distribution", -1, "LOWER_IS_BETTER", 90),
        ("GL-2070", "5070", "COGS", "Rebates (COS)", "Supplier Volume Rebates (Credit)", 1, "HIGHER_IS_BETTER", 100),
        ("GL-2080", "5080", "COGS", "Condiments, Packaging and Wastage", "Takeaway & Delivery Packaging", -1, "LOWER_IS_BETTER", 110),
        ("GL-2090", "5090", "COGS", "Condiments, Packaging and Wastage", "Recorded Food & Drink Wastage", -1, "LOWER_IS_BETTER", 120),
        ("GL-2100", "5095", "COGS", "Condiments, Packaging and Wastage", "Stocktake Shrinkage & Variance", -1, "LOWER_IS_BETTER", 130),
        # Other Income (+1, HIGHER_IS_BETTER)
        ("GL-3010", "4510", "Other Income", "Other Income", "10% Dine-In Service Charge", 1, "HIGHER_IS_BETTER", 140),
        ("GL-3020", "4520", "Other Income", "Other Income", "Bottled Sauce & Retail Merchandise", 1, "HIGHER_IS_BETTER", 150),
        # Restaurant Labour (-1, LOWER_IS_BETTER)
        ("GL-4010", "6010", "Restaurant Labour", "Management Labour", "Patrao & Assistant Patrao Salaries", -1, "LOWER_IS_BETTER", 160),
        ("GL-4020", "6020", "Restaurant Labour", "Management Labour", "Manager Trainee (MT) Salaries", -1, "LOWER_IS_BETTER", 170),
        ("GL-4030", "6030", "Restaurant Labour", "Core Team Labour", "Full-Time Core Team Regular Wages", -1, "LOWER_IS_BETTER", 180),
        ("GL-4040", "6040", "Restaurant Labour", "Core Team Labour", "Part-Time Core Team Regular Wages", -1, "LOWER_IS_BETTER", 190),
        ("GL-4050", "6050", "Restaurant Labour", "Core Team Labour", "Core Team Overtime (1.5x)", -1, "LOWER_IS_BETTER", 200),
        ("GL-4060", "6060", "Restaurant Labour", "Core Team Labour", "EPF, SOCSO & EIS Statutory Contributions", -1, "LOWER_IS_BETTER", 210),
        # Other OPEX - Controllable (-1, LOWER_IS_BETTER)
        ("GL-5010", "7010", "Other OPEX", "Controllable OPEX", "Cleaning Chemicals & Sanitisers", -1, "LOWER_IS_BETTER", 220),
        ("GL-5020", "7020", "Other OPEX", "Controllable OPEX", "Cleaning Equipment & Sanitation Tools", -1, "LOWER_IS_BETTER", 230),
        ("GL-5030", "7030", "Other OPEX", "Controllable OPEX", "Kitchen Consumables & Charcoal", -1, "LOWER_IS_BETTER", 240),
        ("GL-5040", "7040", "Other OPEX", "Controllable OPEX", "Staff Uniforms & Safety PPE", -1, "LOWER_IS_BETTER", 250),
        ("GL-5050", "7050", "Other OPEX", "Controllable OPEX", "Electricity & Chiller Power", -1, "LOWER_IS_BETTER", 260),
        ("GL-5060", "7060", "Other OPEX", "Controllable OPEX", "LPG Cooking Gas & Water", -1, "LOWER_IS_BETTER", 270),
        ("GL-5070", "7070", "Other OPEX", "Controllable OPEX", "Repairs & Preventive Maintenance", -1, "LOWER_IS_BETTER", 280),
        ("GL-5080", "7080", "Other OPEX", "Controllable OPEX", "Local Store Marketing & Promos", -1, "LOWER_IS_BETTER", 290),
        ("GL-5090", "7090", "Other OPEX", "Controllable OPEX", "Partner Delivery Platform Commissions", -1, "LOWER_IS_BETTER", 300),
        ("GL-5100", "7100", "Other OPEX", "Controllable OPEX", "POS, Wi-Fi & KDS Telecoms", -1, "LOWER_IS_BETTER", 310),
        ("GL-5110", "7110", "Other OPEX", "Controllable OPEX", "Laundry, Pest Control & Grease Trap", -1, "LOWER_IS_BETTER", 320),
        ("GL-5120", "7120", "Other OPEX", "Controllable OPEX", "Bank & DuitNow QR Merchant Fees", -1, "LOWER_IS_BETTER", 330),
        ("GL-5130", "7130", "Other OPEX", "Controllable OPEX", "Guest Delight & Service Recovery", -1, "LOWER_IS_BETTER", 340),
        ("GL-5140", "7140", "Other OPEX", "Controllable OPEX", "Staff Meals & Welfare", -1, "LOWER_IS_BETTER", 350),
        # Other OPEX - Non-Controllable (-1, LOWER_IS_BETTER)
        ("GL-6010", "7510", "Other OPEX", "Non-Controllable OPEX", "Fixed Shop Base Rental", -1, "LOWER_IS_BETTER", 360),
        ("GL-6020", "7520", "Other OPEX", "Non-Controllable OPEX", "Gross Turnover (GTO) & Mall Service Charge", -1, "LOWER_IS_BETTER", 370),
        ("GL-6030", "7530", "Other OPEX", "Non-Controllable OPEX", "Property & Public Liability Insurance", -1, "LOWER_IS_BETTER", 380),
        ("GL-6040", "7540", "Other OPEX", "Non-Controllable OPEX", "JAKIM Halal & Municipal Licenses", -1, "LOWER_IS_BETTER", 390),
        ("GL-6050", "7550", "Other OPEX", "Non-Controllable OPEX", "Music Rights & Franchise Tech Fee", -1, "LOWER_IS_BETTER", 400),
        ("GL-6060", "7560", "Other OPEX", "Non-Controllable OPEX", "Security & Cash-in-Transit", -1, "LOWER_IS_BETTER", 410),
        ("GL-6070", "7570", "Other OPEX", "Non-Controllable OPEX", "Outlet Depreciation Charge (Memo)", -1, "LOWER_IS_BETTER", 420),
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "GLAccountID",
            "GLAccountCode",
            "Level1Section",
            "Level2Group",
            "Level3LineItem",
            "NormalSign",
            "VarianceFavorableDirection",
            "DisplayOrder",
        ],
    )


def build_dim_supplier() -> pd.DataFrame:
    rows = [
        ("SUP-01", "Ayam Prima Halal Sdn Bhd", "Fresh Proteins", 1, 14, date(2027, 8, 31), "Selangor", True),
        ("SUP-02", "Dindings Poultry Supply", "Fresh Proteins", 1, 21, date(2027, 6, 30), "Perak", True),
        ("SUP-03", "Klang Valley Dairy & Cheese", "Dairy & Chilled", 2, 30, date(2027, 9, 15), "Selangor", True),
        ("SUP-04", "Golden Frost Foodservice", "Frozen Products", 2, 30, date(2027, 10, 1), "Selangor", True),
        ("SUP-05", "Artisan Bakehouse MY", "Frozen Bakery", 2, 30, date(2027, 7, 20), "Kuala Lumpur", True),
        ("SUP-06", "Cameron Highlands Fresh Farms", "Fresh Produce", 1, 14, date(2027, 12, 31), "Pahang", True),
        ("SUP-07", "Selangor Agro Greens", "Fresh Produce", 1, 14, date(2027, 11, 30), "Selangor", True),
        ("SUP-08", "Peri-Peri Spice & Sauce Mfg", "Sauces & Spices", 3, 45, date(2028, 1, 15), "Selangor", True),
        ("SUP-09", "Nusantara Dry Goods Trading", "Ambient & Dry", 3, 30, date(2027, 10, 31), "Selangor", True),
        ("SUP-10", "F&N Beverages Marketing", "Beverages", 2, 30, date(2028, 3, 1), "Selangor", True),
        ("SUP-11", "Kopi & Citrus Roasters MY", "Coffee & Juice", 3, 30, date(2027, 9, 30), "Kuala Lumpur", True),
        ("SUP-12", "EcoPack Malaysia Sdn Bhd", "Packaging", 3, 30, date(2027, 12, 31), "Selangor", True),
        ("SUP-13", "SwiftPrint POS Supplies", "Paper & Rolls", 4, 30, date(2027, 12, 31), "Selangor", True),
        ("SUP-14", "Ecolab Hygiene MY", "Cleaning Chemicals", 3, 45, date(2027, 11, 15), "Selangor", True),
        ("SUP-15", "CleanPro Sanitation Tools", "Cleaning Equipment", 4, 30, date(2027, 12, 31), "Selangor", True),
        ("SUP-16", "ChefMaster Kitchen Essentials", "Kitchen Consumables", 3, 30, date(2027, 12, 31), "Kuala Lumpur", True),
        ("SUP-17", "Bara Charcoal & Grill Fuel", "Fuel & Charcoal", 2, 30, date(2027, 12, 31), "Selangor", True),
        ("SUP-18", "Vanguard Hospitality Apparel", "Uniforms & PPE", 5, 45, date(2027, 12, 31), "Selangor", True),
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "SupplierID",
            "SupplierName",
            "SupplierCategory",
            "ContractLeadTimeDays",
            "PaymentTermsDays",
            "HalalCertExpiry",
            "State",
            "IsActive",
        ],
    )


def build_dim_inventory_item() -> pd.DataFrame:
    """Exactly 120 unique SKUs across all 10 full-restaurant categories."""
    # tuple: (SKU_ID, SKU_Name, H1, H2, H3, PurUOM, RecUOM, Factor, StdCostRec, CountType, ExclOrd, AllowWaste, GLCode, GLID, Shelf, ROP, Par, MOQ, SupID)
    raw_items = [
        # 1. Fresh Proteins (14)
        ("SKU-001", "Whole Chicken Fresh 1.3kg (Halal)", "Food", "Fresh Proteins", "Whole Chicken", "ctn", "pc", 10.0, 14.50, "DAILY", False, True, "5010", "GL-2010", 3, 45, 95, 20, "SUP-01"),
        ("SKU-002", "Chicken Thigh Skin-On Espetada Cut", "Food", "Fresh Proteins", "Chicken Cuts", "kg", "g", 1000.0, 0.022, "DAILY", False, True, "5010", "GL-2010", 3, 12000, 28000, 5000, "SUP-01"),
        ("SKU-003", "Boneless Chicken Breast Fillet", "Food", "Fresh Proteins", "Chicken Cuts", "kg", "g", 1000.0, 0.021, "DAILY", False, True, "5010", "GL-2010", 3, 15000, 35000, 5000, "SUP-01"),
        ("SKU-004", "Chicken Winglets & Drumettes", "Food", "Fresh Proteins", "Chicken Wings", "kg", "pc", 22.0, 0.92, "DAILY", False, True, "5010", "GL-2010", 3, 220, 520, 110, "SUP-02"),
        ("SKU-005", "Chicken Livers Fresh Chilled", "Food", "Fresh Proteins", "Chicken Offal", "kg", "g", 1000.0, 0.011, "DAILY", False, True, "5010", "GL-2010", 2, 3000, 7000, 2000, "SUP-02"),
        ("SKU-006", "Chicken Tenderloins Chilled", "Food", "Fresh Proteins", "Chicken Cuts", "kg", "g", 1000.0, 0.023, "DAILY", False, True, "5010", "GL-2010", 3, 9000, 20000, 5000, "SUP-01"),
        ("SKU-007", "Fresh Halal Beef Patties 150g", "Food", "Fresh Proteins", "Beef Proteins", "box", "pc", 24.0, 4.20, "DAILY", False, True, "5010", "GL-2010", 4, 48, 120, 24, "SUP-01"),
        ("SKU-008", "Smoked Chicken Slices", "Food", "Fresh Proteins", "Deli Poultry", "pkt", "g", 1000.0, 0.028, "DAILY", False, True, "5010", "GL-2010", 7, 2000, 5000, 1000, "SUP-02"),
        ("SKU-009", "Fresh Eggs Grade A (Tray 30s)", "Food", "Fresh Proteins", "Eggs & Dairy", "ctn", "pc", 30.0, 0.48, "DAILY", False, True, "5010", "GL-2010", 14, 60, 150, 30, "SUP-03"),
        ("SKU-010", "Halloumi Grilling Cheese Block", "Food", "Fresh Proteins", "Specialty Cheese", "pkt", "g", 250.0, 0.055, "DAILY", False, True, "5010", "GL-2010", 14, 1500, 4000, 500, "SUP-03"),
        ("SKU-011", "Cheddar Cheese Slices", "Food", "Fresh Proteins", "Sliced Cheese", "pkt", "pc", 84.0, 0.52, "DAILY", False, True, "5010", "GL-2010", 21, 168, 420, 84, "SUP-03"),
        ("SKU-012", "Cream Cheese Block 1kg", "Food", "Fresh Proteins", "Dairy & Cream", "pkt", "g", 1000.0, 0.036, "DAILY", False, True, "5010", "GL-2010", 14, 2000, 5000, 1000, "SUP-03"),
        ("SKU-013", "Unsalted Butter Block 250g", "Food", "Fresh Proteins", "Dairy & Cream", "pkt", "g", 250.0, 0.042, "DAILY", False, True, "5010", "GL-2010", 30, 1500, 4000, 500, "SUP-03"),
        ("SKU-014", "Whipping Cream UHT 1L", "Food", "Fresh Proteins", "Dairy & Cream", "ctn", "mL", 1000.0, 0.018, "DAILY", False, True, "5010", "GL-2010", 21, 2000, 6000, 1000, "SUP-03"),

        # 2. Frozen Products (12)
        ("SKU-015", "Frozen Whole Chicken Backup 1.3kg", "Food", "Frozen", "Whole Chicken Backup", "ctn", "pc", 10.0, 13.80, "WEEKLY", False, True, "5020", "GL-2020", 90, 20, 50, 10, "SUP-04"),
        ("SKU-016", "Sweet Potato Fries 2.5kg", "Food", "Frozen", "Potato Sides", "bag", "g", 2500.0, 0.014, "DAILY", False, True, "5020", "GL-2020", 120, 10000, 25000, 2500, "SUP-04"),
        ("SKU-017", "Regular Skin-On Fries 2.5kg", "Food", "Frozen", "Potato Sides", "bag", "g", 2500.0, 0.0085, "DAILY", False, True, "5020", "GL-2020", 120, 20000, 50000, 5000, "SUP-04"),
        ("SKU-018", "Corn-on-the-Cob Frozen Half-Ear", "Food", "Frozen", "Frozen Veg Sides", "ctn", "pc", 48.0, 1.35, "DAILY", False, True, "5020", "GL-2020", 120, 96, 240, 48, "SUP-04"),
        ("SKU-019", "Mixed Vegetables Frozen 2kg", "Food", "Frozen", "Frozen Veg Sides", "bag", "g", 2000.0, 0.009, "DAILY", False, True, "5020", "GL-2020", 120, 8000, 20000, 2000, "SUP-04"),
        ("SKU-020", "Pita Bread Frozen (Pack 10)", "Food", "Frozen", "Bread & Wraps", "pkt", "pc", 10.0, 1.15, "DAILY", False, True, "5020", "GL-2020", 60, 60, 180, 20, "SUP-05"),
        ("SKU-021", "Portuguese Rolls Frozen (Pack 12)", "Food", "Frozen", "Bread & Wraps", "pkt", "pc", 12.0, 1.30, "DAILY", False, True, "5020", "GL-2020", 60, 84, 240, 24, "SUP-05"),
        ("SKU-022", "Tortilla Wraps 10-inch (Pack 12)", "Food", "Frozen", "Bread & Wraps", "pkt", "pc", 12.0, 1.10, "DAILY", False, True, "5020", "GL-2020", 60, 60, 168, 24, "SUP-05"),
        ("SKU-023", "Garlic Bread Baguettes Frozen", "Food", "Frozen", "Bread & Wraps", "ctn", "pc", 24.0, 1.65, "DAILY", False, True, "5020", "GL-2020", 60, 48, 120, 24, "SUP-05"),
        ("SKU-024", "Caramel Cheesecake Portions", "Food", "Frozen", "Frozen Desserts", "box", "pc", 12.0, 5.80, "WEEKLY", False, True, "5020", "GL-2020", 90, 24, 60, 12, "SUP-05"),
        ("SKU-025", "Chocolate Lava Muffins", "Food", "Frozen", "Frozen Desserts", "box", "pc", 12.0, 4.90, "WEEKLY", False, True, "5020", "GL-2020", 90, 24, 60, 12, "SUP-05"),
        ("SKU-026", "Vanilla Gelato Tub 2L", "Food", "Frozen", "Frozen Desserts", "tub", "g", 1500.0, 0.025, "WEEKLY", False, True, "5020", "GL-2020", 90, 3000, 7500, 1500, "SUP-04"),

        # 3. Fresh Produce (16)
        ("SKU-027", "Romaine Caesar Lettuce", "Food", "Fresh Produce", "Leafy Greens", "kg", "g", 1000.0, 0.015, "DAILY", False, True, "5030", "GL-2030", 4, 4000, 9000, 1000, "SUP-06"),
        ("SKU-028", "Iceberg Burger Lettuce", "Food", "Fresh Produce", "Leafy Greens", "kg", "g", 1000.0, 0.011, "DAILY", False, True, "5030", "GL-2030", 4, 5000, 11000, 1000, "SUP-06"),
        ("SKU-029", "Baby Spinach Fresh", "Food", "Fresh Produce", "Leafy Greens", "kg", "g", 1000.0, 0.024, "DAILY", False, True, "5030", "GL-2030", 3, 2000, 4500, 500, "SUP-06"),
        ("SKU-030", "Vine Tomatoes Fresh", "Food", "Fresh Produce", "Tomatoes & Peppers", "kg", "g", 1000.0, 0.009, "DAILY", False, True, "5030", "GL-2030", 5, 5000, 12000, 1000, "SUP-06"),
        ("SKU-031", "Cherry Tomatoes Punnet", "Food", "Fresh Produce", "Tomatoes & Peppers", "kg", "g", 1000.0, 0.018, "DAILY", False, True, "5030", "GL-2030", 5, 3000, 7000, 500, "SUP-06"),
        ("SKU-032", "Red Bell Peppers (Capsicum)", "Food", "Fresh Produce", "Tomatoes & Peppers", "kg", "g", 1000.0, 0.017, "DAILY", False, True, "5030", "GL-2030", 5, 3500, 8000, 1000, "SUP-06"),
        ("SKU-033", "Green Bell Peppers", "Food", "Fresh Produce", "Tomatoes & Peppers", "kg", "g", 1000.0, 0.014, "DAILY", False, True, "5030", "GL-2030", 5, 2500, 6000, 1000, "SUP-06"),
        ("SKU-034", "Red Onions Fresh", "Food", "Fresh Produce", "Aromatics", "kg", "g", 1000.0, 0.007, "DAILY", False, True, "5030", "GL-2030", 14, 5000, 12000, 2000, "SUP-07"),
        ("SKU-035", "Yellow Holland Onions", "Food", "Fresh Produce", "Aromatics", "kg", "g", 1000.0, 0.006, "DAILY", False, True, "5030", "GL-2030", 14, 5000, 12000, 2000, "SUP-07"),
        ("SKU-036", "Fresh Garlic Peeled", "Food", "Fresh Produce", "Aromatics", "kg", "g", 1000.0, 0.014, "DAILY", False, True, "5030", "GL-2030", 10, 3000, 7000, 1000, "SUP-07"),
        ("SKU-037", "Fresh Imported Lemons", "Food", "Fresh Produce", "Citrus", "ctn", "pc", 100.0, 1.15, "DAILY", False, True, "5030", "GL-2030", 10, 80, 200, 25, "SUP-07"),
        ("SKU-038", "Fresh Local Limes", "Food", "Fresh Produce", "Citrus", "kg", "pc", 25.0, 0.32, "DAILY", False, True, "5030", "GL-2030", 7, 50, 150, 25, "SUP-07"),
        ("SKU-039", "Fresh Coriander Leaves", "Food", "Fresh Produce", "Fresh Herbs", "kg", "g", 1000.0, 0.022, "DAILY", False, True, "5030", "GL-2030", 3, 1000, 2500, 500, "SUP-07"),
        ("SKU-040", "Fresh Flat-Leaf Parsley", "Food", "Fresh Produce", "Fresh Herbs", "kg", "g", 1000.0, 0.025, "DAILY", False, True, "5030", "GL-2030", 3, 1000, 2500, 500, "SUP-07"),
        ("SKU-041", "Button Mushrooms Fresh", "Food", "Fresh Produce", "Mushrooms", "kg", "g", 1000.0, 0.020, "DAILY", False, True, "5030", "GL-2030", 4, 2500, 6000, 1000, "SUP-06"),
        ("SKU-042", "Shredded Cabbage & Carrot Coleslaw Mix", "Food", "Fresh Produce", "Prepared Veg", "pkt", "g", 1000.0, 0.010, "DAILY", False, True, "5030", "GL-2030", 3, 8000, 18000, 2000, "SUP-07"),

        # 4. Ambient & Dry (20)
        ("SKU-043", "Fragrant White Jasmine Rice 10kg", "Food", "Ambient & Dry", "Grains & Pasta", "bag", "g", 10000.0, 0.0045, "WEEKLY", False, True, "5040", "GL-2040", 180, 20000, 50000, 10000, "SUP-09"),
        ("SKU-044", "Basmati Spicy Rice Base Mix", "Food", "Ambient & Dry", "Grains & Pasta", "bag", "g", 5000.0, 0.0085, "WEEKLY", False, True, "5040", "GL-2040", 180, 25000, 60000, 5000, "SUP-09"),
        ("SKU-045", "Penne & Macaroni Pasta 5kg", "Food", "Ambient & Dry", "Grains & Pasta", "bag", "g", 5000.0, 0.008, "WEEKLY", False, True, "5040", "GL-2040", 365, 10000, 25000, 5000, "SUP-09"),
        ("SKU-046", "Peri-Peri Basting Sauce Extra Hot 5L", "Food", "Ambient & Dry", "Basting Sauces", "btl", "mL", 5000.0, 0.026, "WEEKLY", False, True, "5040", "GL-2040", 180, 5000, 15000, 5000, "SUP-08"),
        ("SKU-047", "Peri-Peri Basting Sauce Hot 5L", "Food", "Ambient & Dry", "Basting Sauces", "btl", "mL", 5000.0, 0.025, "WEEKLY", False, True, "5040", "GL-2040", 180, 10000, 25000, 5000, "SUP-08"),
        ("SKU-048", "Peri-Peri Basting Sauce Mild 5L", "Food", "Ambient & Dry", "Basting Sauces", "btl", "mL", 5000.0, 0.025, "WEEKLY", False, True, "5040", "GL-2040", 180, 15000, 35000, 5000, "SUP-08"),
        ("SKU-049", "Peri-Peri Basting Lemon & Herb 5L", "Food", "Ambient & Dry", "Basting Sauces", "btl", "mL", 5000.0, 0.024, "WEEKLY", False, True, "5040", "GL-2040", 180, 12000, 30000, 5000, "SUP-08"),
        ("SKU-050", "Peri-Peri Basting BBQ 5L", "Food", "Ambient & Dry", "Basting Sauces", "btl", "mL", 5000.0, 0.024, "WEEKLY", False, True, "5040", "GL-2040", 180, 10000, 25000, 5000, "SUP-08"),
        ("SKU-051", "Garlic Peri-Peri Marinade 5L", "Food", "Ambient & Dry", "Marinades", "btl", "mL", 5000.0, 0.028, "WEEKLY", False, True, "5040", "GL-2040", 180, 15000, 40000, 5000, "SUP-08"),
        ("SKU-052", "Table Sauce Bottles Hot/Mild/Garlic", "Food", "Ambient & Dry", "Condiments", "ctn", "btl", 12.0, 9.50, "WEEKLY", False, True, "5080", "GL-2080", 180, 36, 96, 12, "SUP-08"),
        ("SKU-053", "Extra Virgin Olive Oil 5L", "Food", "Ambient & Dry", "Oils & Fats", "tin", "mL", 5000.0, 0.042, "WEEKLY", False, True, "5040", "GL-2040", 365, 5000, 15000, 5000, "SUP-09"),
        ("SKU-054", "Cooking Oil Palm Olein 17kg", "Food", "Ambient & Dry", "Oils & Fats", "tin", "mL", 18000.0, 0.0055, "WEEKLY", False, True, "5040", "GL-2040", 365, 36000, 90000, 18000, "SUP-09"),
        ("SKU-055", "Real Mayonnaise Catering Tub 3L", "Food", "Ambient & Dry", "Dressings", "tub", "mL", 3000.0, 0.016, "WEEKLY", False, True, "5040", "GL-2040", 120, 6000, 15000, 3000, "SUP-09"),
        ("SKU-056", "Balsamic Vinaigrette Dressing 2L", "Food", "Ambient & Dry", "Dressings", "btl", "mL", 2000.0, 0.022, "WEEKLY", False, True, "5040", "GL-2040", 180, 4000, 10000, 2000, "SUP-09"),
        ("SKU-057", "Creamy Mushroom Soup Base 1kg", "Food", "Ambient & Dry", "Dry Mixes", "pkt", "g", 1000.0, 0.028, "WEEKLY", False, True, "5040", "GL-2040", 365, 3000, 8000, 1000, "SUP-09"),
        ("SKU-058", "Halal Chicken Stock Powder 1kg", "Food", "Ambient & Dry", "Spices & Seasoning", "tin", "g", 1000.0, 0.022, "WEEKLY", False, True, "5040", "GL-2040", 365, 2000, 6000, 1000, "SUP-08"),
        ("SKU-059", "Smoked Paprika & Chili Flakes 1kg", "Food", "Ambient & Dry", "Spices & Seasoning", "pkt", "g", 1000.0, 0.038, "WEEKLY", False, True, "5040", "GL-2040", 365, 1500, 4000, 1000, "SUP-08"),
        ("SKU-060", "Dried Oregano, Sea Salt & Pepper Mix", "Food", "Ambient & Dry", "Spices & Seasoning", "pkt", "g", 1000.0, 0.024, "WEEKLY", False, True, "5040", "GL-2040", 365, 2000, 5000, 1000, "SUP-08"),
        ("SKU-061", "Garlic Herb Croutons 1kg", "Food", "Ambient & Dry", "Garnishes", "pkt", "g", 1000.0, 0.020, "WEEKLY", False, True, "5040", "GL-2040", 120, 2000, 5000, 1000, "SUP-09"),
        ("SKU-062", "Canned Sweet Corn Kernels 2.5kg", "Food", "Ambient & Dry", "Canned Goods", "tin", "g", 2500.0, 0.008, "WEEKLY", False, True, "5040", "GL-2040", 365, 5000, 15000, 2500, "SUP-09"),

        # 5. Beverages & Bar (14)
        ("SKU-063", "Cola Post-Mix / Cans 320ml", "Beverage", "Drinks & Coffee", "Carbonated", "ctn", "can", 24.0, 1.45, "WEEKLY", False, True, "5050", "GL-2050", 270, 144, 360, 48, "SUP-10"),
        ("SKU-064", "Lemon-Lime Soda 320ml", "Beverage", "Drinks & Coffee", "Carbonated", "ctn", "can", 24.0, 1.45, "WEEKLY", False, True, "5050", "GL-2050", 270, 96, 240, 24, "SUP-10"),
        ("SKU-065", "Iced Lemon Tea Concentrate 5L", "Beverage", "Drinks & Coffee", "Tea & Coolers", "btl", "mL", 5000.0, 0.014, "WEEKLY", False, True, "5050", "GL-2050", 180, 10000, 25000, 5000, "SUP-10"),
        ("SKU-066", "Thai Iced Tea Signature Can 300ml", "Beverage", "Drinks & Coffee", "Tea & Coolers", "ctn", "can", 24.0, 2.20, "WEEKLY", False, True, "5050", "GL-2050", 240, 72, 168, 24, "SUP-10"),
        ("SKU-067", "Apple Aloe Vera Juice 350ml", "Beverage", "Drinks & Coffee", "Designer Drinks", "ctn", "btl", 24.0, 2.60, "WEEKLY", False, True, "5050", "GL-2050", 240, 48, 120, 24, "SUP-10"),
        ("SKU-068", "Mineral Water 500ml", "Beverage", "Drinks & Coffee", "Bottled Water", "ctn", "btl", 24.0, 0.75, "WEEKLY", False, True, "5050", "GL-2050", 365, 144, 360, 48, "SUP-10"),
        ("SKU-069", "Sparkling Mineral Water 330ml", "Beverage", "Drinks & Coffee", "Bottled Water", "ctn", "btl", 24.0, 1.85, "WEEKLY", False, True, "5050", "GL-2050", 365, 48, 120, 24, "SUP-10"),
        ("SKU-070", "Fresh Pressed Orange Juice 2L", "Beverage", "Drinks & Coffee", "Juices", "btl", "mL", 2000.0, 0.015, "DAILY", False, True, "5050", "GL-2050", 7, 4000, 10000, 2000, "SUP-11"),
        ("SKU-071", "Mango Puree Base 1L", "Beverage", "Drinks & Coffee", "Mocktail Syrups", "btl", "mL", 1000.0, 0.022, "WEEKLY", False, True, "5050", "GL-2050", 120, 3000, 8000, 1000, "SUP-11"),
        ("SKU-072", "Passionfruit Syrup 1L", "Beverage", "Drinks & Coffee", "Mocktail Syrups", "btl", "mL", 1000.0, 0.024, "WEEKLY", False, True, "5050", "GL-2050", 180, 3000, 8000, 1000, "SUP-11"),
        ("SKU-073", "Arabica Espresso Beans 1kg", "Beverage", "Drinks & Coffee", "Coffee & Tea", "bag", "g", 1000.0, 0.068, "WEEKLY", False, True, "5050", "GL-2050", 120, 3000, 8000, 1000, "SUP-11"),
        ("SKU-074", "Teh Tarik Black Tea Dust 1kg", "Beverage", "Drinks & Coffee", "Coffee & Tea", "pkt", "g", 1000.0, 0.024, "WEEKLY", False, True, "5050", "GL-2050", 240, 2000, 5000, 1000, "SUP-11"),
        ("SKU-075", "UHT Full Cream Milk 1L", "Beverage", "Drinks & Coffee", "Milk", "ctn", "mL", 12000.0, 0.007, "WEEKLY", False, True, "5050", "GL-2050", 120, 12000, 36000, 12000, "SUP-03"),
        ("SKU-076", "Barista Oat Milk 1L", "Beverage", "Drinks & Coffee", "Milk", "ctn", "mL", 12000.0, 0.014, "WEEKLY", False, True, "5050", "GL-2050", 120, 6000, 18000, 6000, "SUP-11"),

        # 6. Packaging & Disposables (14)
        ("SKU-077", "Clamshell Kraft Food Box Large", "Packaging", "Customer Packaging", "Meal Boxes", "ctn", "pc", 200.0, 0.65, "WEEKLY", False, True, "5080", "GL-2080", 730, 400, 1200, 200, "SUP-12"),
        ("SKU-078", "Clamshell Kraft Food Box Medium", "Packaging", "Customer Packaging", "Meal Boxes", "ctn", "pc", 200.0, 0.48, "WEEKLY", False, True, "5080", "GL-2080", 730, 400, 1200, 200, "SUP-12"),
        ("SKU-079", "Quarter/Half Chicken Foil Wraps", "Packaging", "Customer Packaging", "Wraps & Pouches", "box", "pc", 500.0, 0.22, "WEEKLY", False, True, "5080", "GL-2080", 730, 500, 1500, 500, "SUP-12"),
        ("SKU-080", "Branded Paper Carry Bag Large", "Packaging", "Customer Packaging", "Carry Bags", "ctn", "pc", 250.0, 0.45, "WEEKLY", False, True, "5080", "GL-2080", 730, 500, 1250, 250, "SUP-12"),
        ("SKU-081", "Branded Paper Carry Bag Small", "Packaging", "Customer Packaging", "Carry Bags", "ctn", "pc", 250.0, 0.32, "WEEKLY", False, True, "5080", "GL-2080", 730, 500, 1250, 250, "SUP-12"),
        ("SKU-082", "Tamper-Evident Delivery Seals", "Packaging", "Customer Packaging", "Delivery Security", "roll", "pc", 1000.0, 0.06, "WEEKLY", False, True, "5080", "GL-2080", 730, 1000, 3000, 1000, "SUP-12"),
        ("SKU-083", "Soup Cups & Lids 12oz", "Packaging", "Customer Packaging", "Cups & Lids", "ctn", "pc", 500.0, 0.35, "WEEKLY", False, True, "5080", "GL-2080", 730, 500, 1500, 500, "SUP-12"),
        ("SKU-084", "Sauce Portion Cups & Lids 2oz", "Packaging", "Customer Packaging", "Cups & Lids", "ctn", "pc", 1000.0, 0.09, "WEEKLY", False, True, "5080", "GL-2080", 730, 2000, 5000, 1000, "SUP-12"),
        ("SKU-085", "Cold Drink Cups & Dome Lids 16oz", "Packaging", "Customer Packaging", "Cups & Lids", "ctn", "pc", 500.0, 0.38, "WEEKLY", False, True, "5080", "GL-2080", 730, 500, 1500, 500, "SUP-12"),
        ("SKU-086", "Biodegradable Paper Straws", "Packaging", "Customer Packaging", "Cutlery & Straws", "box", "pc", 500.0, 0.05, "WEEKLY", False, True, "5080", "GL-2080", 730, 500, 1500, 500, "SUP-12"),
        ("SKU-087", "Wooden Cutlery Sets (Fork/Knife/Spoon)", "Packaging", "Customer Packaging", "Cutlery & Straws", "ctn", "set", 500.0, 0.30, "WEEKLY", False, True, "5080", "GL-2080", 730, 500, 1500, 500, "SUP-12"),
        ("SKU-088", "Branded Serviettes & Wet Wipes", "Packaging", "Customer Packaging", "Napkins & Wipes", "ctn", "pc", 1000.0, 0.07, "WEEKLY", False, True, "5080", "GL-2080", 730, 2000, 6000, 1000, "SUP-12"),
        ("SKU-089", "Greaseproof Tray Liners", "Packaging", "Customer Packaging", "Tray Liners", "box", "sheet", 1000.0, 0.08, "WEEKLY", False, True, "5080", "GL-2080", 730, 1000, 3000, 1000, "SUP-13"),
        ("SKU-090", "Thermal POS & KDS Chit Paper Rolls", "Packaging", "Customer Packaging", "POS Paper", "box", "roll", 50.0, 2.40, "WEEKLY", False, False, "5080", "GL-2080", 730, 25, 75, 25, "SUP-13"),

        # 7. Cleaning Chemicals (10)
        ("SKU-091", "Heavy-Duty Grill & Oven Degreaser 5L", "Non-Food Ops", "Chemicals", "Kitchen Chemicals", "btl", "mL", 5000.0, 0.018, "WEEKLY", False, False, "7010", "GL-5010", 365, 5000, 15000, 5000, "SUP-14"),
        ("SKU-092", "Food-Safe Surface Sanitiser 5L", "Non-Food Ops", "Chemicals", "Kitchen Chemicals", "btl", "mL", 5000.0, 0.014, "WEEKLY", False, False, "7010", "GL-5010", 365, 5000, 15000, 5000, "SUP-14"),
        ("SKU-093", "Dishwashing Liquid Concentrate 10L", "Non-Food Ops", "Chemicals", "Dishwashing", "btl", "mL", 10000.0, 0.008, "WEEKLY", False, False, "7010", "GL-5010", 365, 10000, 30000, 10000, "SUP-14"),
        ("SKU-094", "Auto-Dishwasher Rinse Aid 5L", "Non-Food Ops", "Chemicals", "Dishwashing", "btl", "mL", 5000.0, 0.020, "WEEKLY", False, False, "7010", "GL-5010", 365, 5000, 15000, 5000, "SUP-14"),
        ("SKU-095", "Floor Degreaser & Disinfectant 5L", "Non-Food Ops", "Chemicals", "Floor & FOH", "btl", "mL", 5000.0, 0.010, "WEEKLY", False, False, "7010", "GL-5010", 365, 10000, 25000, 5000, "SUP-14"),
        ("SKU-096", "Glass & Mirror Spray Cleaner 5L", "Non-Food Ops", "Chemicals", "Floor & FOH", "btl", "mL", 5000.0, 0.009, "WEEKLY", False, False, "7010", "GL-5010", 365, 5000, 10000, 5000, "SUP-14"),
        ("SKU-097", "Anti-Bacterial Hand Soap 5L", "Non-Food Ops", "Chemicals", "Hygiene", "btl", "mL", 5000.0, 0.011, "WEEKLY", False, False, "7010", "GL-5010", 365, 5000, 15000, 5000, "SUP-14"),
        ("SKU-098", "Alcohol Hand Sanitiser Refill 5L", "Non-Food Ops", "Chemicals", "Hygiene", "btl", "mL", 5000.0, 0.016, "WEEKLY", False, False, "7010", "GL-5010", 365, 5000, 15000, 5000, "SUP-14"),
        ("SKU-099", "Restroom Descaler & Pine Disinfectant 5L", "Non-Food Ops", "Chemicals", "Restroom", "btl", "mL", 5000.0, 0.012, "WEEKLY", False, False, "7010", "GL-5010", 365, 5000, 15000, 5000, "SUP-14"),
        ("SKU-100", "Chlorine Drain & Grease Trap Cleaner 5L", "Non-Food Ops", "Chemicals", "Drain Care", "btl", "mL", 5000.0, 0.015, "WEEKLY", False, False, "7010", "GL-5010", 365, 5000, 10000, 5000, "SUP-14"),

        # 8. Cleaning Equipment (8)
        ("SKU-101", "Colour-Coded Microfibre Cloths (Pack 10)", "Non-Food Ops", "Cleaning Equipment", "Cloths & Pads", "pkt", "pc", 10.0, 2.50, "MONTHLY", False, False, "7020", "GL-5020", 730, 20, 60, 10, "SUP-15"),
        ("SKU-102", "Heavy-Duty Green Scouring Pads (Pack 20)", "Non-Food Ops", "Cleaning Equipment", "Cloths & Pads", "pkt", "pc", 20.0, 1.40, "MONTHLY", False, False, "7020", "GL-5020", 730, 20, 60, 20, "SUP-15"),
        ("SKU-103", "Stainless Steel Grill Wire Brushes", "Non-Food Ops", "Cleaning Equipment", "Brushes", "box", "pc", 6.0, 14.50, "MONTHLY", False, False, "7020", "GL-5020", 730, 6, 18, 6, "SUP-15"),
        ("SKU-104", "Colour-Coded Mop Heads & Handles", "Non-Food Ops", "Cleaning Equipment", "Mops & Brooms", "set", "pc", 1.0, 22.00, "MONTHLY", False, False, "7020", "GL-5020", 730, 4, 10, 2, "SUP-15"),
        ("SKU-105", "Heavy-Duty Trash Bags Black 36x48 (Roll 50)", "Non-Food Ops", "Cleaning Equipment", "Waste Bags", "ctn", "pc", 200.0, 0.42, "WEEKLY", False, False, "7020", "GL-5020", 730, 200, 600, 200, "SUP-15"),
        ("SKU-106", "Disposable Nitrile Prep Gloves (Box 100)", "Non-Food Ops", "Cleaning Equipment", "Gloves", "box", "pair", 50.0, 0.38, "WEEKLY", False, False, "7020", "GL-5020", 730, 150, 400, 50, "SUP-15"),
        ("SKU-107", "Heavy-Duty Rubber Dishwashing Gloves", "Non-Food Ops", "Cleaning Equipment", "Gloves", "pkt", "pair", 10.0, 5.50, "MONTHLY", False, False, "7020", "GL-5020", 730, 10, 30, 10, "SUP-15"),
        ("SKU-108", "Commercial Broom & Dustpan Set", "Non-Food Ops", "Cleaning Equipment", "Mops & Brooms", "set", "set", 1.0, 28.00, "MONTHLY", False, False, "7020", "GL-5020", 730, 2, 6, 2, "SUP-15"),

        # 9. Kitchen Consumables & Smallwares (6)
        ("SKU-109", "Heavy-Duty Aluminium Foil Roll 300m", "Non-Food Ops", "Kitchen Consumables", "Foil & Wrap", "roll", "roll", 1.0, 42.00, "MONTHLY", False, False, "7030", "GL-5030", 730, 3, 8, 2, "SUP-16"),
        ("SKU-110", "Commercial Cling Film Roll 600m", "Non-Food Ops", "Kitchen Consumables", "Foil & Wrap", "roll", "roll", 1.0, 34.00, "MONTHLY", False, False, "7030", "GL-5030", 730, 3, 8, 2, "SUP-16"),
        ("SKU-111", "Baking & Parchment Paper Roll 100m", "Non-Food Ops", "Kitchen Consumables", "Foil & Wrap", "roll", "roll", 1.0, 29.00, "MONTHLY", False, False, "7030", "GL-5030", 730, 2, 6, 2, "SUP-16"),
        ("SKU-112", "Day-Dot Shelf-Life Rotation Labels (Roll 1000)", "Non-Food Ops", "Kitchen Consumables", "Food Safety Labels", "roll", "roll", 1.0, 18.00, "MONTHLY", False, False, "7030", "GL-5030", 730, 4, 10, 2, "SUP-16"),
        ("SKU-113", "Digital Probe Thermometer Sanitising Wipes", "Non-Food Ops", "Kitchen Consumables", "Food Safety Labels", "box", "pkt", 10.0, 9.50, "MONTHLY", False, False, "7030", "GL-5030", 365, 10, 25, 5, "SUP-16"),
        ("SKU-114", "Hardwood Charcoal & Grill Briquettes 10kg", "Non-Food Ops", "Kitchen Consumables", "Grill Fuel", "bag", "kg", 10.0, 3.20, "WEEKLY", False, False, "7030", "GL-5030", 730, 60, 160, 20, "SUP-17"),

        # 10. Staff Uniforms & PPE (6)
        ("SKU-115", "Branded Crew Polo Shirts (S/M/L/XL)", "Non-Food Ops", "Uniforms & PPE", "Uniform Tops", "pkt", "pc", 5.0, 32.00, "MONTHLY", False, False, "7040", "GL-5040", 1095, 5, 15, 5, "SUP-18"),
        ("SKU-116", "Manager Button-Down Flame Shirts", "Non-Food Ops", "Uniforms & PPE", "Uniform Tops", "pc", "pc", 1.0, 65.00, "MONTHLY", True, False, "7040", "GL-5040", 1095, 2, 6, 1, "SUP-18"),
        ("SKU-117", "Full-Length Flame Kitchen Aprons", "Non-Food Ops", "Uniforms & PPE", "Kitchen Aprons", "pkt", "pc", 5.0, 24.00, "MONTHLY", False, False, "7040", "GL-5040", 1095, 5, 15, 5, "SUP-18"),
        ("SKU-118", "Branded Kitchen Caps & Hairnets", "Non-Food Ops", "Uniforms & PPE", "Headgear", "pkt", "pc", 10.0, 12.00, "MONTHLY", False, False, "7040", "GL-5040", 1095, 10, 25, 10, "SUP-18"),
        ("SKU-119", "Anti-Slip Kitchen Safety Shoes", "Non-Food Ops", "Uniforms & PPE", "Footwear", "pair", "pair", 1.0, 95.00, "MONTHLY", True, False, "7040", "GL-5040", 1095, 2, 6, 1, "SUP-18"),
        ("SKU-120", "Heat-Resistant Flame Grill Oven Mitts", "Non-Food Ops", "Uniforms & PPE", "Safety PPE", "pair", "pair", 1.0, 38.00, "MONTHLY", False, False, "7040", "GL-5040", 1095, 2, 6, 2, "SUP-18"),
    ]
    cols = [
        "SKU_ID", "SKU_Name", "H1_Category", "H2_GroupName", "H3_ConsolidatedName",
        "PurchaseUOM", "RecipeUOM", "PackToRecipeFactor", "StandardCostPerRecipeUOM",
        "CountType", "ExcludeOrdering", "AllowWastage", "GL_Code", "DefaultGLAccountID",
        "ShelfLifeDays", "ReorderPointQty", "ParLevelQty", "MOQ", "PrimarySupplierID",
    ]
    df = pd.DataFrame(raw_items, columns=cols)
    df["HalalCertified"] = True
    df["Status"] = "A"
    assert len(df) == 120, f"Expected 120 SKUs, got {len(df)}"
    assert df["SKU_ID"].is_unique
    return df


def build_dim_prep_item() -> pd.DataFrame:
    """35 unique-name Prep Items (IMP-06: strictly unique DisplayName)."""
    rows = [
        ("PREP-01", "WC-MAR", "Whole Chicken Marinated (Birds)", "Core", "pc", "Cold Hold - 48 hrs", True, 10.0, 1.05, "5% grill trim buffer", "SKU-001"),
        ("PREP-02", "CH-QTR", "Quarter Chicken Portion (Tray)", "Combi", "tray", "Warmer - 4 hours", False, 2.0, 1.00, "1 tray = 8 qtrs", "SKU-001"),
        ("PREP-03", "CH-ESP", "Chicken Espetada Skewers (Portion)", "Core", "pc", "Cold Hold - EOD*", False, 6.0, 1.02, "Skewer threading yield", "SKU-002"),
        ("PREP-04", "CH-FIL", "Grilled Breast Fillet Portions", "Core", "pc", "Cold Hold - EOD*", False, 8.0, 1.02, "Butterflied 160g cuts", "SKU-003"),
        ("PREP-05", "CH-WNG", "Peri-Peri Wing Roulette Batches", "Combi", "batch", "Warmer - 3 hours", False, 1.0, 1.00, "1 batch = 20 wings", "SKU-004"),
        ("PREP-06", "CH-LVR", "Chicken Livers Cleaned (Batch)", "Core", "batch", "Cold Hold - EOD*", False, 0.5, 1.10, "10% trim loss", "SKU-005"),
        ("PREP-07", "CH-TND", "Chicken Tenderloins Skewered", "Core", "pc", "Cold Hold - EOD*", False, 10.0, 1.02, "3 strips per serving", "SKU-006"),
        ("PREP-08", "BF-PAT", "Halal Beef Patty Pressed", "Core", "pc", "Cold Hold - 24 hrs", True, 6.0, 1.00, "1 patty per burger", "SKU-007"),
        ("PREP-09", "CH-HLU", "Halloumi Sliced Portions", "Other", "pc", "Cold Hold - 48 hrs", True, 6.0, 1.00, "2 slices per portion", "SKU-010"),
        ("PREP-10", "SR-BCH", "Spicy Rice (Combi Batch)", "Combi", "batch", "Warmer - 4 hours", False, 1.0, 1.05, "1 batch = 20 portions", "SKU-044"),
        ("PREP-11", "SR-POR", "Spicy Rice (Individual Portion)", "Core", "portion", "Warmer - 2 hours", False, 6.0, 1.00, "Pre-portioned 180g bowls", "SKU-044"),
        ("PREP-12", "WR-BCH", "Fragrant White Rice (Combi Batch)", "Combi", "batch", "Warmer - 4 hours", False, 1.0, 1.02, "1 batch = 20 portions", "SKU-043"),
        ("PREP-13", "MV-BCH", "Mixed Vegetables (Combi Batch)", "Combi", "batch", "Warmer - 4 hours", False, 1.0, 1.04, "1 batch = 15 sides", "SKU-019"),
        ("PREP-14", "MV-POR", "Mixed Vegetables (Side Portion)", "Other", "portion", "Warmer - 2 hours", False, 4.0, 1.00, "Pre-portioned 120g", "SKU-019"),
        ("PREP-15", "CR-COB", "Corn-on-the-Cob Buttered", "Combi", "pc", "Warmer - 4 hours", False, 6.0, 1.00, "Half-ear charred finish", "SKU-018"),
        ("PREP-16", "FR-SWP", "Sweet Potato Fries Blanched", "Other", "portion", "Cold Hold - EOD*", False, 5.0, 1.03, "150g portion basket", "SKU-016"),
        ("PREP-17", "FR-REG", "Regular Skin-On Fries Portion", "Other", "portion", "Cold Hold - EOD*", False, 8.0, 1.03, "160g portion basket", "SKU-017"),
        ("PREP-18", "BR-BOL", "Bolo (Portuguese Roll) Proofed", "Other", "pc", "Room - 24 hrs", True, 6.0, 1.00, "Burger & Dip roll", "SKU-021"),
        ("PREP-19", "BR-PIT", "Pita Bread Grilled Prep", "Other", "pc", "Room - 24 hrs", True, 6.0, 1.00, "Pita pocket base", "SKU-020"),
        ("PREP-20", "BR-WRP", "Tortilla Wrap Tempered", "Other", "pc", "Room - 24 hrs", True, 6.0, 1.00, "10-inch wrap", "SKU-022"),
        ("PREP-21", "BR-GAR", "Garlic Bread Buttered Half", "Combi", "pc", "Warmer - 2 hours", False, 4.0, 1.00, "Toasted per order", "SKU-023"),
        ("PREP-22", "CS-MIX", "Coleslaw Dressed (Batch)", "Core", "batch", "Cold Hold - EOD*", False, 1.0, 1.05, "1 batch = 18 sides", "SKU-042"),
        ("PREP-23", "SL-ROM", "Caesar Romaine Washed (Batch)", "Core", "batch", "Cold Hold - EOD*", False, 1.0, 1.08, "8% outer leaf trim", "SKU-027"),
        ("PREP-24", "SL-ICE", "Burger Iceberg Shredded", "Core", "batch", "Cold Hold - EOD*", False, 1.0, 1.06, "6% core trim", "SKU-028"),
        ("PREP-25", "VG-TOM", "Vine Tomato Sliced", "Core", "batch", "Cold Hold - EOD*", False, 1.0, 1.04, "Burger & Salad slice", "SKU-030"),
        ("PREP-26", "VG-PEP", "Grilled Peppers & Onions Mix", "Core", "batch", "Cold Hold - EOD*", False, 1.0, 1.08, "Espetada & Bowl garnish", "SKU-032"),
        ("PREP-27", "SC-HOT", "Peri-Peri Hot Basting Decant", "Core", "btl", "Ambient - 7 days", True, 2.0, 1.00, "Squeeze bottle fill", "SKU-047"),
        ("PREP-28", "SC-MLD", "Peri-Peri Mild Basting Decant", "Core", "btl", "Ambient - 7 days", True, 2.0, 1.00, "Squeeze bottle fill", "SKU-048"),
        ("PREP-29", "SC-LMH", "Lemon & Herb Basting Decant", "Core", "btl", "Ambient - 7 days", True, 2.0, 1.00, "Squeeze bottle fill", "SKU-049"),
        ("PREP-30", "SP-MSH", "Creamy Mushroom Soup Pot", "Other", "batch", "Warmer - 4 hours", False, 1.0, 1.00, "1 pot = 12 bowls", "SKU-057"),
        ("PREP-31", "DS-CHK", "Caramel Cheesecake Plated", "Other", "pc", "Cold Hold - 48 hrs", True, 4.0, 1.00, "Thawed slice ready", "SKU-024"),
        ("PREP-32", "TH-CHK", "Thawing Whole Chicken Backup", "Thaw", "pc", "Chiller Thaw - 24h", True, 10.0, 1.00, "Next-day safety stock", "SKU-015"),
        ("PREP-33", "TH-FRZ", "Thawing Portuguese Rolls & Pita", "Thaw", "pkt", "Chiller Thaw - 12h", True, 4.0, 1.00, "Next-day bakery thaw", "SKU-021"),
        ("PREP-34", "TH-BRW", "Thawing Beef Patties & Desserts", "Thaw", "pc", "Chiller Thaw - 12h", True, 6.0, 1.00, "Next-day protein/dessert thaw", "SKU-007"),
        ("PREP-35", "BV-CIT", "Citrus Wedges & Iced Tea Pitcher", "Other", "batch", "Cold Hold - EOD*", False, 1.0, 1.02, "Bar prep pitcher", "SKU-065"),
    ]
    df = pd.DataFrame(
        rows,
        columns=[
            "PrepItemID", "PrepCode", "DisplayName", "PrepStation", "PrepUOM",
            "ShelfLifeLabel", "CanCarryOver", "MOQ", "PrepMultiplier",
            "PrepMultiplierRemarks", "LinkedSKU_ID",
        ],
    )
    assert df["DisplayName"].is_unique, "IMP-06 violation: duplicate DisplayName"
    return df


def build_dim_menu_and_bom(inv_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Build 45 realistic Menu Items and their multi-level BOM ingredients."""
    # Each menu item: (MenuItemID, Name, Category, SubCat, Price, IsCoreChicken, [(SKU_ID, PrepItemID, Qty, Yield), ...])
    specs = [
        ("MNU-01", "1/4 Peri-Peri Chicken (Leg/Breast)", "Peri-Peri Chicken", "On the Bone", 21.90, True,
         [("SKU-001", "PREP-02", 0.25, 0.96), ("SKU-048", "PREP-28", 35.0, 0.95), ("SKU-051", "PREP-01", 25.0, 0.95), ("SKU-077", None, 0.35, 1.0)]),
        ("MNU-02", "1/2 Peri-Peri Chicken", "Peri-Peri Chicken", "On the Bone", 36.90, True,
         [("SKU-001", "PREP-02", 0.50, 0.96), ("SKU-047", "PREP-27", 65.0, 0.95), ("SKU-051", "PREP-01", 45.0, 0.95), ("SKU-077", None, 0.50, 1.0)]),
        ("MNU-03", "Full Peri-Peri Flame Chicken", "Peri-Peri Chicken", "Sharing Chicken", 66.90, True,
         [("SKU-001", "PREP-01", 1.00, 0.96), ("SKU-048", "PREP-28", 120.0, 0.95), ("SKU-051", "PREP-01", 90.0, 0.95), ("SKU-077", None, 0.80, 1.0)]),
        ("MNU-04", "1/4 Chicken + 1 Regular Side", "Peri-Peri Chicken", "Combos", 27.90, True,
         [("SKU-001", "PREP-02", 0.25, 0.96), ("SKU-048", "PREP-28", 35.0, 0.95), ("SKU-017", "PREP-17", 150.0, 0.95), ("SKU-077", None, 0.60, 1.0)]),
        ("MNU-05", "1/4 Chicken + 2 Regular Sides", "Peri-Peri Chicken", "Combos", 32.90, True,
         [("SKU-001", "PREP-02", 0.25, 0.96), ("SKU-047", "PREP-27", 35.0, 0.95), ("SKU-044", "PREP-11", 180.0, 0.97), ("SKU-042", "PREP-22", 110.0, 0.95), ("SKU-077", None, 0.70, 1.0)]),
        ("MNU-06", "1/2 Chicken + 2 Regular Sides", "Peri-Peri Chicken", "Combos", 47.90, True,
         [("SKU-001", "PREP-02", 0.50, 0.96), ("SKU-049", "PREP-29", 65.0, 0.95), ("SKU-017", "PREP-17", 160.0, 0.95), ("SKU-018", "PREP-15", 1.0, 1.0), ("SKU-077", None, 0.80, 1.0)]),
        ("MNU-07", "Flame Chicken Espetada", "Peri-Peri Chicken", "Specialties", 38.90, True,
         [("SKU-002", "PREP-03", 240.0, 0.92), ("SKU-032", "PREP-26", 60.0, 0.90), ("SKU-034", "PREP-26", 45.0, 0.90), ("SKU-048", "PREP-28", 40.0, 0.95), ("SKU-044", "PREP-10", 180.0, 0.97)]),
        ("MNU-08", "Butterfly Chicken Breast + 2 Sides", "Peri-Peri Chicken", "Specialties", 35.90, True,
         [("SKU-003", "PREP-04", 210.0, 0.94), ("SKU-049", "PREP-29", 45.0, 0.95), ("SKU-016", "PREP-16", 150.0, 0.95), ("SKU-019", "PREP-14", 120.0, 0.96)]),
        ("MNU-09", "Chicken Cataplana Rice Bowl", "Peri-Peri Chicken", "Specialties", 31.90, True,
         [("SKU-002", "PREP-03", 170.0, 0.93), ("SKU-044", "PREP-10", 200.0, 0.97), ("SKU-032", "PREP-26", 55.0, 0.90), ("SKU-050", None, 35.0, 0.95)]),
        ("MNU-10", "Peri-Peri Boneless Thighs (2pcs)", "Peri-Peri Chicken", "Boneless", 28.90, True,
         [("SKU-002", "PREP-03", 200.0, 0.94), ("SKU-047", "PREP-27", 40.0, 0.95), ("SKU-044", "PREP-11", 160.0, 0.97)]),

        # Burgers & Wraps (8)
        ("MNU-11", "Classic Flame Chicken Burger", "Burgers & Wraps", "Burgers", 22.90, False,
         [("SKU-003", "PREP-04", 145.0, 0.95), ("SKU-021", "PREP-18", 1.0, 1.0), ("SKU-028", "PREP-24", 35.0, 0.92), ("SKU-030", "PREP-25", 40.0, 0.92), ("SKU-055", None, 20.0, 0.95), ("SKU-078", None, 0.50, 1.0)]),
        ("MNU-12", "Double Cheese Peri Chicken Burger", "Burgers & Wraps", "Burgers", 27.90, False,
         [("SKU-003", "PREP-04", 160.0, 0.95), ("SKU-011", None, 2.0, 1.0), ("SKU-021", "PREP-18", 1.0, 1.0), ("SKU-028", "PREP-24", 30.0, 0.92), ("SKU-048", "PREP-28", 25.0, 0.95)]),
        ("MNU-13", "Smoky Halal Beef & Halloumi Burger", "Burgers & Wraps", "Burgers", 31.90, False,
         [("SKU-007", "PREP-08", 1.0, 1.0), ("SKU-010", "PREP-09", 45.0, 0.95), ("SKU-021", "PREP-18", 1.0, 1.0), ("SKU-030", "PREP-25", 40.0, 0.92), ("SKU-050", None, 25.0, 0.95)]),
        ("MNU-14", "Grilled Chicken Pita Pocket", "Burgers & Wraps", "Pitas", 23.90, False,
         [("SKU-006", "PREP-07", 140.0, 0.95), ("SKU-020", "PREP-19", 1.0, 1.0), ("SKU-028", "PREP-24", 35.0, 0.92), ("SKU-030", "PREP-25", 35.0, 0.92), ("SKU-055", None, 20.0, 0.95)]),
        ("MNU-15", "Peri-Peri Chicken Tortilla Wrap", "Burgers & Wraps", "Wraps", 23.90, False,
         [("SKU-006", "PREP-07", 140.0, 0.95), ("SKU-022", "PREP-20", 1.0, 1.0), ("SKU-028", "PREP-24", 40.0, 0.92), ("SKU-048", "PREP-28", 25.0, 0.95), ("SKU-055", None, 20.0, 0.95)]),
        ("MNU-16", "Halloumi & Grilled Veg Wrap", "Burgers & Wraps", "Vegetarian", 24.90, False,
         [("SKU-010", "PREP-09", 80.0, 0.95), ("SKU-022", "PREP-20", 1.0, 1.0), ("SKU-032", "PREP-26", 50.0, 0.90), ("SKU-029", None, 30.0, 0.92), ("SKU-056", None, 20.0, 0.95)]),
        ("MNU-17", "Chicken Tenderloin Burger + Fries", "Burgers & Wraps", "Combos", 27.90, False,
         [("SKU-006", "PREP-07", 145.0, 0.95), ("SKU-021", "PREP-18", 1.0, 1.0), ("SKU-017", "PREP-17", 140.0, 0.95), ("SKU-078", None, 0.65, 1.0)]),
        ("MNU-18", "Chicken Caesar Wrap + Drink", "Burgers & Wraps", "Combos", 26.90, False,
         [("SKU-003", "PREP-04", 130.0, 0.95), ("SKU-022", "PREP-20", 1.0, 1.0), ("SKU-027", "PREP-23", 45.0, 0.90), ("SKU-063", None, 1.0, 1.0)]),

        # Sharing Platters (4)
        ("MNU-19", "Full Platter (1 Whole Chicken + 2 Large Sides)", "Sharing Platters", "Platters", 84.90, True,
         [("SKU-001", "PREP-01", 1.0, 0.96), ("SKU-044", "PREP-10", 360.0, 0.97), ("SKU-017", "PREP-17", 300.0, 0.95), ("SKU-048", "PREP-28", 120.0, 0.95), ("SKU-080", None, 0.60, 1.0)]),
        ("MNU-20", "Family Feast Platter (2 Whole Chickens + 4 Sides)", "Sharing Platters", "Platters", 159.90, True,
         [("SKU-001", "PREP-01", 2.0, 0.96), ("SKU-044", "PREP-10", 540.0, 0.97), ("SKU-017", "PREP-17", 450.0, 0.95), ("SKU-042", "PREP-22", 320.0, 0.95), ("SKU-018", "PREP-15", 4.0, 1.0), ("SKU-080", None, 1.0, 1.0)]),
        ("MNU-21", "Jumbo Wings & Tenders Platter", "Sharing Platters", "Platters", 74.90, False,
         [("SKU-004", "PREP-05", 16.0, 0.96), ("SKU-006", "PREP-07", 240.0, 0.95), ("SKU-016", "PREP-16", 260.0, 0.95), ("SKU-047", "PREP-27", 90.0, 0.95)]),
        ("MNU-22", "Ramadan Iftar Sharing Platter", "Sharing Platters", "Seasonal", 128.90, True,
         [("SKU-001", "PREP-01", 1.5, 0.96), ("SKU-044", "PREP-10", 480.0, 0.97), ("SKU-018", "PREP-15", 4.0, 1.0), ("SKU-042", "PREP-22", 240.0, 0.95), ("SKU-065", "PREP-35", 100.0, 0.95)]),

        # Sides & Shareables (9)
        ("MNU-23", "Peri-Peri Chicken Wings (5 pcs)", "Sides & Shareables", "Appetizers", 18.90, False,
         [("SKU-004", "PREP-05", 5.0, 0.96), ("SKU-047", "PREP-27", 35.0, 0.95), ("SKU-084", None, 0.50, 1.0)]),
        ("MNU-24", "Wing Roulette (10 pcs Mixed Spice)", "Sides & Shareables", "Appetizers", 33.90, False,
         [("SKU-004", "PREP-05", 10.0, 0.96), ("SKU-046", None, 30.0, 0.95), ("SKU-048", "PREP-28", 40.0, 0.95), ("SKU-078", None, 0.50, 1.0)]),
        ("MNU-25", "Peri-Peri Chicken Livers & Roll", "Sides & Shareables", "Appetizers", 17.90, False,
         [("SKU-005", "PREP-06", 180.0, 0.88), ("SKU-021", "PREP-18", 1.0, 1.0), ("SKU-047", "PREP-27", 35.0, 0.95)]),
        ("MNU-26", "Spicy Rice Regular", "Sides & Shareables", "Sides", 8.90, False,
         [("SKU-044", "PREP-11", 180.0, 0.97), ("SKU-058", None, 5.0, 0.98)]),
        ("MNU-27", "Peri-Peri Skin-On Fries Regular", "Sides & Shareables", "Sides", 9.90, False,
         [("SKU-017", "PREP-17", 170.0, 0.95), ("SKU-054", None, 25.0, 0.95), ("SKU-059", None, 4.0, 0.98)]),
        ("MNU-28", "Sweet Potato Fries Regular", "Sides & Shareables", "Sides", 12.90, False,
         [("SKU-016", "PREP-16", 160.0, 0.95), ("SKU-054", None, 25.0, 0.95)]),
        ("MNU-29", "Chargrilled Corn-on-the-Cob", "Sides & Shareables", "Sides", 9.90, False,
         [("SKU-018", "PREP-15", 2.0, 1.0), ("SKU-013", None, 15.0, 0.95)]),
        ("MNU-30", "Creamy Coleslaw Regular", "Sides & Shareables", "Sides", 8.90, False,
         [("SKU-042", "PREP-22", 140.0, 0.95), ("SKU-055", None, 35.0, 0.95)]),
        ("MNU-31", "Garlic Bread & Mushroom Soup", "Sides & Shareables", "Sides", 14.90, False,
         [("SKU-023", "PREP-21", 2.0, 1.0), ("SKU-057", "PREP-30", 35.0, 0.95), ("SKU-014", None, 25.0, 0.95), ("SKU-083", None, 0.40, 1.0)]),

        # Salads & Bowls (4)
        ("MNU-32", "Mediterranean Grilled Chicken Salad", "Salads & Bowls", "Salads", 24.90, False,
         [("SKU-003", "PREP-04", 120.0, 0.95), ("SKU-027", "PREP-23", 90.0, 0.90), ("SKU-031", None, 45.0, 0.95), ("SKU-056", None, 30.0, 0.95), ("SKU-061", None, 15.0, 0.98)]),
        ("MNU-33", "Peri Chicken & Spinach Power Bowl", "Salads & Bowls", "Bowls", 27.90, False,
         [("SKU-002", "PREP-03", 130.0, 0.94), ("SKU-044", "PREP-11", 150.0, 0.97), ("SKU-029", None, 45.0, 0.92), ("SKU-062", None, 40.0, 0.96), ("SKU-032", "PREP-26", 35.0, 0.90)]),
        ("MNU-34", "Grilled Halloumi & Caesar Salad", "Salads & Bowls", "Salads", 23.90, False,
         [("SKU-010", "PREP-09", 75.0, 0.95), ("SKU-027", "PREP-23", 100.0, 0.90), ("SKU-031", None, 40.0, 0.95), ("SKU-061", None, 15.0, 0.98)]),
        ("MNU-35", "Creamy Peri Pasta Bowl", "Salads & Bowls", "Bowls", 25.90, False,
         [("SKU-045", None, 140.0, 0.98), ("SKU-003", "PREP-04", 110.0, 0.95), ("SKU-014", None, 65.0, 0.95), ("SKU-041", None, 45.0, 0.92)]),

        # Beverages (6)
        ("MNU-36", "Bottomless Iced Lemon Tea", "Beverages", "Cold Drinks", 9.90, False,
         [("SKU-065", "PREP-35", 55.0, 0.95), ("SKU-037", None, 0.25, 0.95), ("SKU-085", None, 0.40, 1.0), ("SKU-086", None, 0.50, 1.0)]),
        ("MNU-37", "Cola / Lemon-Lime Chilled Can", "Beverages", "Cold Drinks", 6.90, False,
         [("SKU-063", None, 0.65, 1.0), ("SKU-064", None, 0.35, 1.0)]),
        ("MNU-38", "Citrus Mango Flame Cooler", "Beverages", "Mocktails", 12.90, False,
         [("SKU-071", None, 45.0, 0.95), ("SKU-072", None, 25.0, 0.95), ("SKU-038", None, 0.50, 0.95), ("SKU-085", None, 0.50, 1.0)]),
        ("MNU-39", "Flat White / Iced Latte", "Beverages", "Hot & Iced Coffee", 11.90, False,
         [("SKU-073", None, 18.0, 0.96), ("SKU-075", None, 180.0, 0.95), ("SKU-085", None, 0.30, 1.0)]),
        ("MNU-40", "Freshly Pressed Orange Juice", "Beverages", "Juices", 11.90, False,
         [("SKU-070", None, 260.0, 0.96), ("SKU-085", None, 0.40, 1.0)]),
        ("MNU-41", "Mineral / Sparkling Water", "Beverages", "Water", 5.90, False,
         [("SKU-068", None, 0.80, 1.0), ("SKU-069", None, 0.20, 1.0)]),

        # Desserts (2)
        ("MNU-42", "Caramel Cheesecake Slice", "Desserts", "Cakes", 15.90, False,
         [("SKU-024", "PREP-31", 1.0, 1.0), ("SKU-078", None, 0.30, 1.0)]),
        ("MNU-43", "Chocolate Lava Muffin & Gelato", "Desserts", "Cakes", 16.90, False,
         [("SKU-025", None, 1.0, 1.0), ("SKU-026", None, 65.0, 0.95)]),

        # Kids Meals (2)
        ("MNU-44", "Junior Burger + Fries + Juice", "Kids Meals", "Kids", 18.90, False,
         [("SKU-006", "PREP-07", 95.0, 0.95), ("SKU-021", "PREP-18", 1.0, 1.0), ("SKU-017", "PREP-17", 100.0, 0.95), ("SKU-067", None, 1.0, 1.0)]),
        ("MNU-45", "Junior Tenderloins + Rice + Water", "Kids Meals", "Kids", 18.90, False,
         [("SKU-006", "PREP-07", 105.0, 0.95), ("SKU-043", "PREP-12", 130.0, 0.97), ("SKU-068", None, 1.0, 1.0)]),
    ]

    cost_map = inv_df.set_index("SKU_ID")["StandardCostPerRecipeUOM"].to_dict()
    menu_rows = []
    bom_rows = []
    line_idx = 1
    for m_id, name, cat, sub, price, is_core, ingredients in specs:
        std_cost = 0.0
        for sku_id, prep_id, qty, yld in ingredients:
            eff = round(qty / yld, 4)
            std_cost += eff * cost_map[sku_id]
            bom_rows.append(
                {
                    "RecipeLineID": f"BOM-{line_idx:04d}",
                    "MenuItemID": m_id,
                    "PrepItemID": prep_id,
                    "SKU_ID": sku_id,
                    "QtyPerServingRecipeUOM": qty,
                    "YieldPct": yld,
                    "EffectiveQtyPerServing": eff,
                }
            )
            line_idx += 1
        std_cost = round(std_cost, 4)
        menu_rows.append(
            {
                "MenuItemID": m_id,
                "MenuItemName": name,
                "MenuCategory": cat,
                "SubCategory": sub,
                "SellingPriceRM": price,
                "StandardFoodCostRM": std_cost,
                "StandardMarginRM": round(price - std_cost, 4),
                "IsCoreChicken": is_core,
                "IsActive": True,
            }
        )

    return pd.DataFrame(menu_rows), pd.DataFrame(bom_rows)


def build_dim_employee_position() -> pd.DataFrame:
    rows = [
        ("POS-PAT", "PATRAO", "Patrao (Store General Manager)", "Casa Mgmt", "FT", 38.50, 1.0, 1, 1, 1),
        ("POS-AP", "AP", "Assistant Patrao", "Casa Mgmt", "FT", 26.00, 1.0, 2, 1, 1),
        ("POS-MT", "MT", "Management Trainee", "Casa Mgmt", "FT", 18.50, 1.0, 1, 1, 0),
        ("POS-SV", "SV", "Shift Supervisor", "Core Team", "FT", 14.50, 1.5, 3, 2, 2),
        ("POS-BT", "BT", "Bar & Beverage Specialist", "Core Team", "FT", 11.50, 1.5, 2, 1, 1),
        ("POS-GRL", "GRILLER", "Flame Griller", "Core Team", "FT", 12.50, 1.5, 4, 3, 2),
        ("POS-HST", "HOST", "Guest Host / Cashier", "Core Team", "FT", 10.50, 1.5, 3, 2, 2),
        ("POS-CRW", "CREW", "Kitchen & Floor Crew", "Core Team", "PT", 9.50, 1.5, 5, 4, 2),
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "PositionID", "PositionCode", "PositionName", "LabourGroup",
            "EmploymentTypeDefault", "StandardHourlyRateRM", "OTMultiplier",
            "Tier1IdealFT", "Tier2IdealFT", "Tier3IdealFT",
        ],
    )


def build_dim_employee(casas_df: pd.DataFrame, pos_df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    first_names = ["Aiman", "Nurul", "Wei Jie", "Siti", "Kavitha", "Arjun", "Hafiz", "Mei", "Farah", "Zul", "Priya", "Daniel", "Syafiq", "Xin Yi", "Imran", "Alya", "Rohan", "Jason", "Nadia", "Firdaus"]
    last_names = ["Hakim", "Aziz", "Tan", "Rahman", "Nair", "Subramaniam", "Razak", "Lim", "Ismail", "Wong", "Lee", "Kumar", "Hashim", "Chong", "Roslan", "Yusof", "Menon", "Ng", "Ahmad", "Zain"]
    pos_map = pos_df.set_index("PositionID").to_dict("index")
    rows = []
    emp_idx = 1
    for _, casa in casas_df.iterrows():
        tier = casa["OutletTier"]
        counts = {
            "POS-PAT": (1, 0),
            "POS-AP": (2 if tier == "Tier 1" else 1, 0),
            "POS-MT": (1 if tier != "Tier 3" else 0, 0),
            "POS-SV": (3 if tier == "Tier 1" else 2, 0),
            "POS-BT": (2 if tier == "Tier 1" else 1, 1 if tier != "Tier 3" else 0),
            "POS-GRL": (4 if tier == "Tier 1" else (3 if tier == "Tier 2" else 2), 1),
            "POS-HST": (3 if tier == "Tier 1" else 2, 2 if tier == "Tier 1" else 1),
            "POS-CRW": (4 if tier == "Tier 1" else (3 if tier == "Tier 2" else 2), 5 if tier == "Tier 1" else 3),
        }
        for pos_id, (ft_n, pt_n) in counts.items():
            for emp_type, n in (("FT", ft_n), ("PT", pt_n)):
                for i in range(n):
                    if pos_id == "POS-PAT" and i == 0:
                        name = casa["PatraoName"]
                        tenure = float(casa["PatraoTenureYears"])
                    else:
                        name = f"{rng.choice(first_names)} {rng.choice(last_names)}"
                        tenure = round(float(rng.uniform(0.3, 5.5)), 2)
                    hire_dt = date(2026, 12, 10) - timedelta(days=int(tenure * 365))
                    rate = round(pos_map[pos_id]["StandardHourlyRateRM"] * float(rng.uniform(0.97, 1.06)), 2)
                    rows.append(
                        {
                            "EmployeeID": f"EMP-{emp_idx:04d}",
                            "CasaID": casa["CasaID"],
                            "PositionID": pos_id,
                            "EmployeeName": name,
                            "EmploymentType": emp_type,
                            "HireDate": hire_dt,
                            "TenureYears": tenure,
                            "HourlyRateRM": rate,
                            "Status": "Active",
                        }
                    )
                    emp_idx += 1
    return pd.DataFrame(rows)


def build_dim_campaign() -> pd.DataFrame:
    rows = [
        ("CMP-01", "Quick Lunch Meal", "1/4 Chicken Quick Lunch Combo", date(2025, 3, 3), date(2027, 2, 28), False, "ALL", 28.0, 2.40, 12.0),
        ("CMP-02", "New User App Reward", "FOC 4pcs Wings - New User Reward", date(2025, 6, 1), date(2027, 2, 28), False, "ALL", 16.0, 1.35, 100.0),
        ("CMP-03", "Payday Buddy Deal", "Gov Payday 2-Pax Flame Deal", date(2025, 3, 3), date(2027, 2, 28), False, "ALL", 22.0, 1.85, 15.0),
        ("CMP-04", "Ramadan Platter Feast", "Iftar Sharing Platter Promo", date(2025, 3, 3), date(2026, 3, 29), False, "ALL", 18.0, 1.50, 10.0),
        ("CMP-05", "Merdeka Flame Combo", "Merdeka 69th/68th Combo", date(2025, 8, 15), date(2026, 9, 20), False, "ALL", 24.0, 2.05, 14.0),
        ("CMP-06", "Student SS15 Value", "University Meal Flash Deal", date(2025, 3, 3), date(2027, 2, 28), True, "SBJ,SWP", 32.0, 3.10, 18.0),
        ("CMP-07", "Mall VIP Weekends", "Flagship Mall Platter Upgrade", date(2025, 4, 1), date(2027, 2, 28), True, "SWP,MVG,CIC", 20.0, 1.65, 10.0),
        ("CMP-08", "GrabFood Flame Fest", "Delivery Partner Free Side", date(2025, 5, 1), date(2027, 2, 28), False, "ALL", 25.0, 2.15, 15.0),
        ("CMP-09", "Deepavali Spice Box", "Festive Wing Roulette Box", date(2025, 10, 10), date(2026, 11, 15), False, "ALL", 15.0, 1.30, 12.0),
        ("CMP-10", "Year-End Fiesta", "Holiday Sharing Feast", date(2025, 12, 1), date(2026, 12, 31), False, "ALL", 26.0, 2.10, 12.0),
        ("CMP-11", "Loyalty Double Points", "Gold Member Lunch Bonus", date(2026, 3, 2), date(2027, 2, 28), False, "ALL", 19.0, 1.60, 8.0),
        ("CMP-12", "Selangor Holiday Flash", "Selangor Day Family Bundle", date(2026, 12, 1), date(2026, 12, 15), True, "SWP,BTG,CIC,CLF,SBJ", 30.0, 2.50, 15.0),
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "CampaignID", "CampaignName", "SubCampaignName", "StartDate", "EndDate",
            "IsSpecificCasa", "TargetCasaList", "TargetDailyQtyPerCasa", "TargetUPT", "PromoDiscountPct",
        ],
    )


def build_dim_customer(casas_df: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """12,000 loyalty members + WALKIN anonymous record."""
    n = 12000
    casa_ids = casas_df["CasaID"].tolist()
    p_casa = [0.24, 0.24, 0.16, 0.16, 0.10, 0.10]
    tiers = rng.choice(["Bronze", "Silver", "Gold"], size=n, p=[0.58, 0.29, 0.13])
    segments = rng.choice(["Young Professionals", "Families", "University Students", "Corporate Lunch"], size=n, p=[0.35, 0.30, 0.20, 0.15])
    home_casas = rng.choice(casa_ids, size=n, p=p_casa)
    days_ago = rng.integers(5, 1100, size=n)
    base_d = date(2026, 12, 10)
    join_dates = [base_d - timedelta(days=int(x)) for x in days_ago]

    df = pd.DataFrame(
        {
            "CustomerID": [f"CUST-{i:05d}" for i in range(1, n + 1)],
            "IsLoyaltyMember": True,
            "JoinDate": join_dates,
            "HomeCasaID": home_casas,
            "LoyaltyTier": tiers,
            "Segment": segments,
        }
    )
    walkin = pd.DataFrame(
        [
            {
                "CustomerID": "WALKIN",
                "IsLoyaltyMember": False,
                "JoinDate": None,
                "HomeCasaID": None,
                "LoyaltyTier": "Non-Member",
                "Segment": "Walk-In Guest",
            }
        ]
    )
    return pd.concat([walkin, df], ignore_index=True)


def build_dim_feedback_taxonomy() -> pd.DataFrame:
    cats = ["Food", "SOS", "Cleanliness", "Comfort", "Ordering", "People", "Others"]
    foods = ["PERI-PERI Chicken", "Sides & Shareables", "Burgers & Wraps", "Soft Drinks", "Desserts", "Others"]
    weights = {"Food": 1.4, "SOS": 1.3, "Cleanliness": 1.3, "Comfort": 1.0, "Ordering": 1.1, "People": 1.2, "Others": 0.9}
    rows = []
    idx = 1
    for c in cats:
        for f in foods:
            rows.append(
                {
                    "FeedbackCategoryID": f"FBC-{idx:02d}",
                    "ComplaintCategory": c,
                    "FoodType": f,
                    "SeverityWeight": weights[c],
                }
            )
            idx += 1
    return pd.DataFrame(rows)

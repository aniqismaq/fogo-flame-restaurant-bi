"""Programmatic formula-driven Excel workbook builder (4 management workbooks)."""
from __future__ import annotations

from pathlib import Path
from typing import Dict

import openpyxl
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
import pandas as pd

from python.analytics.pnl_commentary_engine import generate_pnl_commentaries
from python.utils.config_loader import load_settings, resolve_path
from python.utils.db_connector import query_df
from python.utils.logger import get_logger

# Section 22 Corporate BI Styling
TEAL_FILL = PatternFill("solid", fgColor="0F766E")
SLATE_FILL = PatternFill("solid", fgColor="1E293B")
SUBHDR_FILL = PatternFill("solid", fgColor="F1F5F9")
INPUT_FILL = PatternFill("solid", fgColor="FEF3C7")
GREEN_FILL = PatternFill("solid", fgColor="DCFCE7")
RED_FILL = PatternFill("solid", fgColor="FEE2E2")
WHITE_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1E293B")
BOLD_FONT = Font(name="Calibri", size=11, bold=True, color="1E293B")
REG_FONT = Font(name="Calibri", size=10, color="1E293B")
THIN_BORDER = Border(
    left=Side(style="thin", color="E2E8F0"),
    right=Side(style="thin", color="E2E8F0"),
    top=Side(style="thin", color="E2E8F0"),
    bottom=Side(style="thin", color="E2E8F0"),
)


def _auto_fit(ws, max_width: int = 42) -> None:
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val = str(cell.value or "")
            if val.startswith("="):
                val = "123,456.00"
            max_len = max(max_len, len(val))
        ws.column_dimensions[col_letter].width = min(max_width, max(11, max_len + 3))


def _style_header_row(ws, row_idx: int, max_col: int, fill=SLATE_FILL) -> None:
    for c in range(1, max_col + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = WHITE_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER


def _add_excel_table(ws, name: str, ref: str) -> None:
    tab = Table(displayName=name, ref=ref)
    tab.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2", showFirstColumn=False, showLastColumn=False,
        showRowStripes=True, showColumnStripes=False
    )
    ws.add_table(tab)


def _build_pnl_workbook(out_path: Path) -> None:
    wb = openpyxl.Workbook()
    ws_data = wb.active
    ws_data.title = "PNL_Data"

    pnl_df = query_df(
        """
        SELECT
            p.FiscalYear, p.FiscalPeriod, p.CasaID, c.CasaName, c.OutletTier,
            g.GLAccountID, g.GLAccountCode, g.Level1Section, g.Level2Group,
            g.Level3LineItem, g.VarianceFavorableDirection, g.DisplayOrder,
            p.ActualRM, p.BudgetRM, p.PriorYearRM, p.FullYearBudgetRM
        FROM FactPNL p
        JOIN DimCasa c ON p.CasaID = c.CasaID
        JOIN DimGLAccount g ON p.GLAccountID = g.GLAccountID
        ORDER BY p.FiscalYear, p.FiscalPeriod, p.CasaID, g.DisplayOrder
        """
    )
    headers = list(pnl_df.columns)
    ws_data.append(headers)
    _style_header_row(ws_data, 1, len(headers), SLATE_FILL)
    for row in pnl_df.itertuples(index=False, name=None):
        ws_data.append(list(row))
    last_row = len(pnl_df) + 1
    _add_excel_table(ws_data, "tblFactPNL", f"A1:{get_column_letter(len(headers))}{last_row}")
    ws_data.sheet_state = "hidden"

    # Sheet 1: Executive P&L Periodic Summary (FY2027 P10 Group)
    ws_sum = wb.create_sheet("Periodic_PNL_Summary", 0)
    ws_sum["A1"] = "Fogo & Flame Kitchen Sdn. Bhd. — Management P&L (Units in RM)"
    ws_sum["A1"].font = TITLE_FONT
    ws_sum["A2"] = "Fiscal Year:"
    ws_sum["B2"] = "FY2027"
    ws_sum["B2"].fill = INPUT_FILL
    ws_sum["C2"] = "Period:"
    ws_sum["D2"] = "P10"
    ws_sum["D2"].fill = INPUT_FILL
    ws_sum["E2"] = "Sign Rule: Favorable Variance >= 0 (IMP-01)"
    ws_sum["E2"].font = Font(italic=True, size=10, color="0F766E")

    dv_fy = DataValidation(type="list", formula1='"FY2026,FY2027"', allow_blank=False)
    dv_fp = DataValidation(type="list", formula1='"P1,P2,P3,P4,P5,P6,P7,P8,P9,P10,P11,P12,P13"', allow_blank=False)
    ws_sum.add_data_validation(dv_fy)
    ws_sum.add_data_validation(dv_fp)
    dv_fy.add(ws_sum["B2"])
    dv_fp.add(ws_sum["D2"])

    gl_df = query_df("SELECT * FROM DimGLAccount ORDER BY DisplayOrder")
    cols_hdr = ["GL Code", "Section", "Group", "Line Item", "Direction", "Actual (RM)", "% Net Sales", "Budget (RM)", "Fav Var vs Bud (RM)", "vs Bud %", "Prior Year (RM)", "vs LY (RM)"]
    hdr_row = 4
    for idx, h in enumerate(cols_hdr, start=1):
        ws_sum.cell(row=hdr_row, column=idx, value=h)
    _style_header_row(ws_sum, hdr_row, len(cols_hdr), TEAL_FILL)

    r_idx = 5
    # Track section rows for dynamic Excel waterfall formulas
    section_rows: Dict[str, list[int]] = {}
    for _, g in gl_df.iterrows():
        ws_sum.cell(r_idx, 1, g["GLAccountCode"])
        ws_sum.cell(r_idx, 2, g["Level1Section"])
        ws_sum.cell(r_idx, 3, g["Level2Group"])
        ws_sum.cell(r_idx, 4, g["Level3LineItem"])
        ws_sum.cell(r_idx, 5, g["VarianceFavorableDirection"])
        ws_sum.cell(r_idx, 6, f'=SUMIFS(PNL_Data!$M$2:$M${last_row},PNL_Data!$A$2:$A${last_row},$B$2,PNL_Data!$B$2:$B${last_row},$D$2,PNL_Data!$F$2:$F${last_row},"{g["GLAccountID"]}")')
        ws_sum.cell(r_idx, 8, f'=SUMIFS(PNL_Data!$N$2:$N${last_row},PNL_Data!$A$2:$A${last_row},$B$2,PNL_Data!$B$2:$B${last_row},$D$2,PNL_Data!$F$2:$F${last_row},"{g["GLAccountID"]}")')
        ws_sum.cell(r_idx, 11, f'=SUMIFS(PNL_Data!$O$2:$O${last_row},PNL_Data!$A$2:$A${last_row},$B$2,PNL_Data!$B$2:$B${last_row},$D$2,PNL_Data!$F$2:$F${last_row},"{g["GLAccountID"]}")')
        # % of Net Sales (dynamic SUMIF on Section='Net Sales')
        ws_sum.cell(r_idx, 7, f'=IFERROR(F{r_idx}/SUMIF($B$5:$B$46,"Net Sales",$F$5:$F$46),0)')
        # IMP-01 Sign-aware Favorable Variance
        ws_sum.cell(r_idx, 9, f'=IF(E{r_idx}="HIGHER_IS_BETTER",F{r_idx}-H{r_idx},H{r_idx}-F{r_idx})')
        ws_sum.cell(r_idx, 10, f'=IFERROR(I{r_idx}/ABS(H{r_idx}),0)')
        ws_sum.cell(r_idx, 12, f'=IF(E{r_idx}="HIGHER_IS_BETTER",F{r_idx}-K{r_idx},K{r_idx}-F{r_idx})')

        for c in (6, 8, 9, 11, 12):
            ws_sum.cell(r_idx, c).number_format = "#,##0;(#,##0);\"-\""
        for c in (7, 10):
            ws_sum.cell(r_idx, c).number_format = "0.0%"
        for c in range(1, 13):
            ws_sum.cell(r_idx, c).border = THIN_BORDER
            ws_sum.cell(r_idx, c).font = REG_FONT

        sec_key = g["Level2Group"] if g["Level1Section"] == "Other OPEX" else g["Level1Section"]
        section_rows.setdefault(sec_key, []).append(r_idx)
        r_idx += 1

    # Waterfall Totals (100% Excel formula driven!)
    r_idx += 1
    waterfall_specs = [
        ("TOTAL NET SALES", '=SUMIF($B$5:$B$46,"Net Sales",F5:F46)', '=SUMIF($B$5:$B$46,"Net Sales",H5:H46)', '=SUMIF($B$5:$B$46,"Net Sales",K5:K46)', "HIGHER"),
        ("TOTAL COGS", '=SUMIF($B$5:$B$46,"COGS",F5:F46)', '=SUMIF($B$5:$B$46,"COGS",H5:H46)', '=SUMIF($B$5:$B$46,"COGS",K5:K46)', "LOWER"),
    ]
    base_tot_row = r_idx
    for lbl, f_act, f_bud, f_py, direction in waterfall_specs:
        ws_sum.cell(r_idx, 4, lbl).font = BOLD_FONT
        ws_sum.cell(r_idx, 6, f_act)
        ws_sum.cell(r_idx, 8, f_bud)
        ws_sum.cell(r_idx, 11, f_py)
        ws_sum.cell(r_idx, 7, f'=IFERROR(F{r_idx}/F{base_tot_row},0)')
        ws_sum.cell(r_idx, 9, f'=F{r_idx}-H{r_idx}' if direction == "HIGHER" else f'=H{r_idx}-F{r_idx}')
        ws_sum.cell(r_idx, 10, f'=IFERROR(I{r_idx}/ABS(H{r_idx}),0)')
        ws_sum.cell(r_idx, 12, f'=F{r_idx}-K{r_idx}' if direction == "HIGHER" else f'=K{r_idx}-F{r_idx}')
        for c in range(1, 13):
            ws_sum.cell(r_idx, c).fill = SUBHDR_FILL
            ws_sum.cell(r_idx, c).font = BOLD_FONT
            ws_sum.cell(r_idx, c).border = THIN_BORDER
        for c in (6, 8, 9, 11, 12):
            ws_sum.cell(r_idx, c).number_format = "#,##0;(#,##0);\"-\""
        for c in (7, 10):
            ws_sum.cell(r_idx, c).number_format = "0.0%"
        r_idx += 1

    r_ns = base_tot_row
    r_cogs = base_tot_row + 1
    r_gp_wo = r_idx
    r_oi = r_idx + 1
    r_gp_w = r_idx + 2
    r_lab = r_idx + 3
    r_cop = r_idx + 4
    r_ncop = r_idx + 5
    r_ebitda = r_idx + 6

    derived_rows = [
        (r_gp_wo, "GROSS PROFIT (WITHOUT SERVICE CHARGE)", f"=F{r_ns}-F{r_cogs}", f"=H{r_ns}-H{r_cogs}", f"=K{r_ns}-K{r_cogs}", "HIGHER"),
        (r_oi, "OTHER INCOME (INCL. 10% SERVICE CHARGE)", '=SUMIF($B$5:$B$46,"Other Income",F5:F46)', '=SUMIF($B$5:$B$46,"Other Income",H5:H46)', '=SUMIF($B$5:$B$46,"Other Income",K5:K46)', "HIGHER"),
        (r_gp_w, "GROSS PROFIT (WITH SERVICE CHARGE)", f"=F{r_gp_wo}+F{r_oi}", f"=H{r_gp_wo}+H{r_oi}", f"=K{r_gp_wo}+K{r_oi}", "HIGHER"),
        (r_lab, "RESTAURANT LABOUR", '=SUMIF($B$5:$B$46,"Restaurant Labour",F5:F46)', '=SUMIF($B$5:$B$46,"Restaurant Labour",H5:H46)', '=SUMIF($B$5:$B$46,"Restaurant Labour",K5:K46)', "LOWER"),
        (r_cop, "CONTROLLABLE OPEX", '=SUMIF($C$5:$C$46,"Controllable OPEX",F5:F46)', '=SUMIF($C$5:$C$46,"Controllable OPEX",H5:H46)', '=SUMIF($C$5:$C$46,"Controllable OPEX",K5:K46)', "LOWER"),
        (r_ncop, "NON-CONTROLLABLE OPEX", '=SUMIF($C$5:$C$46,"Non-Controllable OPEX",F5:F46)', '=SUMIF($C$5:$C$46,"Non-Controllable OPEX",H5:H46)', '=SUMIF($C$5:$C$46,"Non-Controllable OPEX",K5:K46)', "LOWER"),
        (r_ebitda, "RESTAURANT EBITDA (BEFORE LTIP & FOREX)", f"=F{r_gp_w}-F{r_lab}-F{r_cop}-F{r_ncop}", f"=H{r_gp_w}-H{r_lab}-H{r_cop}-H{r_ncop}", f"=K{r_gp_w}-K{r_lab}-K{r_cop}-K{r_ncop}", "HIGHER"),
    ]
    for rr, lbl, f_act, f_bud, f_py, direction in derived_rows:
        ws_sum.cell(rr, 4, lbl)
        ws_sum.cell(rr, 6, f_act)
        ws_sum.cell(rr, 8, f_bud)
        ws_sum.cell(rr, 11, f_py)
        ws_sum.cell(rr, 7, f"=IFERROR(F{rr}/F{r_ns},0)")
        ws_sum.cell(rr, 9, f"=F{rr}-H{rr}" if direction == "HIGHER" else f"=H{rr}-F{rr}")
        ws_sum.cell(rr, 10, f"=IFERROR(I{rr}/ABS(H{rr}),0)")
        ws_sum.cell(rr, 12, f"=F{rr}-K{rr}" if direction == "HIGHER" else f"=K{rr}-F{rr}")
        is_eb = rr == r_ebitda
        for c in range(1, 13):
            ws_sum.cell(rr, c).fill = TEAL_FILL if is_eb else SUBHDR_FILL
            ws_sum.cell(rr, c).font = WHITE_FONT if is_eb else BOLD_FONT
            ws_sum.cell(rr, c).border = THIN_BORDER
        for c in (6, 8, 9, 11, 12):
            ws_sum.cell(rr, c).number_format = "#,##0;(#,##0);\"-\""
        for c in (7, 10):
            ws_sum.cell(rr, c).number_format = "0.0%"

    # Conditional formatting on Favorable Variance column (Col I)
    ws_sum.conditional_formatting.add(f"I5:I{r_ebitda}", CellIsRule(operator="greaterThanOrEqual", formula=["0"], fill=GREEN_FILL))
    ws_sum.conditional_formatting.add(f"I5:I{r_ebitda}", CellIsRule(operator="lessThan", formula=["0"], fill=RED_FILL))

    # Sheet 2: YTD Summary & Balance to Go
    ws_ytd = wb.create_sheet("YTD_and_Balance_To_Go")
    ws_ytd["A1"] = "FY2027 Year-to-Date P&L & Balance to Go (RM)"
    ws_ytd["A1"].font = TITLE_FONT
    ytd_hdr = ["GL Code", "Section", "Line Item", "YTD Actual (RM)", "YTD Budget (RM)", "Full Year Budget (RM)", "Balance to Go (RM)"]
    for idx, h in enumerate(ytd_hdr, 1):
        ws_ytd.cell(3, idx, h)
    _style_header_row(ws_ytd, 3, len(ytd_hdr), TEAL_FILL)
    for i, (_, g) in enumerate(gl_df.iterrows(), start=4):
        ws_ytd.cell(i, 1, g["GLAccountCode"])
        ws_ytd.cell(i, 2, g["Level1Section"])
        ws_ytd.cell(i, 3, g["Level3LineItem"])
        ws_ytd.cell(i, 4, f'=SUMIFS(PNL_Data!$M$2:$M${last_row},PNL_Data!$A$2:$A${last_row},"FY2027",PNL_Data!$F$2:$F${last_row},"{g["GLAccountID"]}")')
        ws_ytd.cell(i, 5, f'=SUMIFS(PNL_Data!$N$2:$N${last_row},PNL_Data!$A$2:$A${last_row},"FY2027",PNL_Data!$F$2:$F${last_row},"{g["GLAccountID"]}")')
        ws_ytd.cell(i, 6, f'=SUMIFS(PNL_Data!$P$2:$P${last_row},PNL_Data!$A$2:$A${last_row},"FY2027",PNL_Data!$B$2:$B${last_row},"P1",PNL_Data!$F$2:$F${last_row},"{g["GLAccountID"]}")')
        ws_ytd.cell(i, 7, f"=F{i}-D{i}")
        for c in (4, 5, 6, 7):
            ws_ytd.cell(i, c).number_format = "#,##0;(#,##0);\"-\""

    # Sheet 3: P1-P13 Matrix & Variance Commentaries
    ws_p = wb.create_sheet("P1_to_P13_Trend_&_Comments")
    ws_p["A1"] = "FY2027 Period-by-Period Net Sales & Automated Variance Commentaries (P10)"
    ws_p["A1"].font = TITLE_FONT
    casas = query_df("SELECT CasaID, CasaName FROM DimCasa ORDER BY CasaID")
    periods = [f"P{i}" for i in range(1, 14)]
    ws_p.cell(3, 1, "CasaID")
    ws_p.cell(3, 2, "CasaName")
    for p_i, p_lbl in enumerate(periods, start=3):
        ws_p.cell(3, p_i, p_lbl)
    ws_p.cell(3, 16, "YTD Total (RM)")
    _style_header_row(ws_p, 3, 16, SLATE_FILL)
    for r_i, (_, c_row) in enumerate(casas.iterrows(), start=4):
        ws_p.cell(r_i, 1, c_row["CasaID"])
        ws_p.cell(r_i, 2, c_row["CasaName"])
        for p_i, p_lbl in enumerate(periods, start=3):
            ws_p.cell(r_i, p_i, f'=SUMIFS(PNL_Data!$M$2:$M${last_row},PNL_Data!$A$2:$A${last_row},"FY2027",PNL_Data!$B$2:$B${last_row},"{p_lbl}",PNL_Data!$C$2:$C${last_row},"{c_row["CasaID"]}",PNL_Data!$H$2:$H${last_row},"Net Sales")')
            ws_p.cell(r_i, p_i).number_format = "#,##0"
        ws_p.cell(r_i, 16, f"=SUM(C{r_i}:O{r_i})")
        ws_p.cell(r_i, 16).number_format = "#,##0"
        ws_p.cell(r_i, 16).font = BOLD_FONT

    comments = generate_pnl_commentaries("FY2027", "P10")
    ws_p.cell(12, 1, "Automated 5-Card vs. Budget Variance Commentaries (FY2027 P10)").font = BOLD_FONT
    for idx, (k, txt) in enumerate(comments.items(), start=13):
        ws_p.cell(idx, 1, k).font = BOLD_FONT
        ws_p.cell(idx, 2, txt)

    for ws in (ws_sum, ws_ytd, ws_p):
        _auto_fit(ws)
        ws.views.sheetView[0].showGridLines = True
    wb.save(out_path)


def _build_inventory_workbook(out_path: Path) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Inventory_Count_&_Recon"
    ws["A1"] = "Fogo & Flame Kitchen — 120-SKU Full-Restaurant Inventory Count & Reconciliation (FY2027 P10)"
    ws["A1"].font = TITLE_FONT
    ws["A2"] = "Instructions: Enter Physical Count Qty in yellow column (O) to automatically compute Closing Variance, Total Variance, and Shrinkage%."
    ws["A2"].font = Font(italic=True, size=10, color="0F766E")

    inv_df = query_df(
        """
        SELECT
            SKU_ID, SKU_Name, H1_Category, H2_GroupName, H3_ConsolidatedName,
            RecipeUOM, CountType,
            SUM(OpeningQty) AS OpeningQty,
            SUM(ReceiveQty) AS ReceiveQty,
            SUM(ReturnQty) AS ReturnQty,
            SUM(NetTransferQty) AS NetTransferQty,
            SUM(TheoreticalUsageQty) AS UsageQty,
            SUM(WasteQty) AS WasteQty,
            SUM(ActualClosingQty) AS PhysicalCountQty,
            AVG(AvgUnitCostRM) AS UnitCostRM,
            SUM(PeriodNetSalesRM) AS GroupNetSalesRM
        FROM vw_inventory_period_reconciliation
        WHERE FiscalYear = 'FY2027' AND FiscalPeriod = 'P10'
        GROUP BY 1, 2, 3, 4, 5, 6, 7
        ORDER BY SKU_ID
        """
    )

    headers = [
        "SKU_ID", "SKU_Name", "H1_Category", "H2_GroupName", "H3_ConsolidatedName",
        "UOM", "CountType", "OpeningQty", "ReceiveQty", "ReturnQty", "NetTransferQty",
        "UsageQty", "WasteQty", "SysClosingQty (Formula)", "ActualCountQty (Input)",
        "UnitCostRM", "ClosingVarQty", "TotalVarQty", "TotalVarCost (RM)", "Shrinkage % of Sales"
    ]
    for c_i, h in enumerate(headers, 1):
        ws.cell(4, c_i, h)
    _style_header_row(ws, 4, len(headers), TEAL_FILL)

    for idx, r in enumerate(inv_df.itertuples(index=False), start=5):
        ws.cell(idx, 1, r.SKU_ID)
        ws.cell(idx, 2, r.SKU_Name)
        ws.cell(idx, 3, r.H1_Category)
        ws.cell(idx, 4, r.H2_GroupName)
        ws.cell(idx, 5, r.H3_ConsolidatedName)
        ws.cell(idx, 6, r.RecipeUOM)
        ws.cell(idx, 7, r.CountType)
        ws.cell(idx, 8, round(float(r.OpeningQty), 2))
        ws.cell(idx, 9, round(float(r.ReceiveQty), 2))
        ws.cell(idx, 10, round(float(r.ReturnQty), 2))
        ws.cell(idx, 11, round(float(r.NetTransferQty), 2))
        ws.cell(idx, 12, round(float(r.UsageQty), 2))
        ws.cell(idx, 13, round(float(r.WasteQty), 2))
        ws.cell(idx, 14, f"=H{idx}+I{idx}-J{idx}+K{idx}-L{idx}-M{idx}")
        c_inp = ws.cell(idx, 15, round(float(r.PhysicalCountQty), 2))
        c_inp.fill = INPUT_FILL
        ws.cell(idx, 16, round(float(r.UnitCostRM), 4))
        ws.cell(idx, 17, f"=O{idx}-N{idx}")
        ws.cell(idx, 18, f"=Q{idx}-M{idx}")
        ws.cell(idx, 19, f"=R{idx}*P{idx}")
        net_sales = max(1.0, float(r.GroupNetSalesRM))
        ws.cell(idx, 20, f"=IFERROR(S{idx}/{net_sales:.2f},0)")

        for c in (8, 9, 10, 11, 12, 13, 14, 15, 17, 18):
            ws.cell(idx, c).number_format = "#,##0.00"
        ws.cell(idx, 16).number_format = "0.0000"
        ws.cell(idx, 19).number_format = "#,##0.00"
        ws.cell(idx, 20).number_format = "0.00%"

    last_r = len(inv_df) + 4
    tot_r = last_r + 1
    ws.cell(tot_r, 1, "TOTAL").font = BOLD_FONT
    ws.cell(tot_r, 19, f"=SUM(S5:S{last_r})")
    ws.cell(tot_r, 19).font = BOLD_FONT
    ws.cell(tot_r, 19).number_format = "#,##0.00"
    ws.cell(tot_r, 20, f"=SUM(T5:T{last_r})")
    ws.cell(tot_r, 20).font = BOLD_FONT
    ws.cell(tot_r, 20).number_format = "0.00%"

    dv_pos = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=False)
    ws.add_data_validation(dv_pos)
    dv_pos.add(f"O5:O{last_r}")
    ws.conditional_formatting.add(f"S5:S{last_r}", CellIsRule(operator="lessThan", formula=["-500"], fill=RED_FILL))

    _auto_fit(ws)
    wb.save(out_path)


def _build_production_workbook(out_path: Path) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Production_Planning_Guide"
    ws["A1"] = "Fogo & Flame Kitchen — Dynamic Daily Production Planning Calculator"
    ws["A1"].font = TITLE_FONT

    ws["A3"] = "Casa Code:"
    ws["B3"] = "SWP"
    ws["B3"].fill = INPUT_FILL
    ws["A4"] = "Lunch Sales Forecast (RM):"
    ws["B4"] = 5800.0
    ws["B4"].fill = INPUT_FILL
    ws["B4"].number_format = "#,##0"
    ws["A5"] = "Dinner Sales Forecast (RM):"
    ws["B5"] = 6600.0
    ws["B5"].fill = INPUT_FILL
    ws["B5"].number_format = "#,##0"
    ws["A6"] = "Total Day Forecast (RM):"
    ws["B6"] = "=B4+B5"
    ws["B6"].font = BOLD_FONT
    ws["B6"].number_format = "#,##0"
    ws["D4"] = "Whole Chicken UPT:"
    ws["E4"] = 11.5
    ws["E4"].fill = INPUT_FILL

    # Hourly Whole Chicken Cook Schedule (1 hour cook lead time: Time In = Demand Hour - 1 hr)
    ws["A8"] = "1. Hourly Whole Chicken Cook Schedule (1-Hour Lead Time)"
    ws["A8"].font = BOLD_FONT
    wc_hdr = ["Time In", "Demand Hour", "Hourly Sales %", "Hourly Forecast (RM)", "Whole Chicken UPT", "Birds to Cook"]
    for c_i, h in enumerate(wc_hdr, 1):
        ws.cell(9, c_i, h)
    _style_header_row(ws, 9, len(wc_hdr), SLATE_FILL)

    shares = [
        ("09:00", "10:00", 0.03), ("10:00", "11:00", 0.07), ("11:00", "12:00", 0.14),
        ("12:00", "13:00", 0.13), ("13:00", "14:00", 0.08), ("14:00", "15:00", 0.05),
        ("15:00", "16:00", 0.05), ("16:00", "17:00", 0.07), ("17:00", "18:00", 0.12),
        ("18:00", "19:00", 0.13), ("19:00", "20:00", 0.09), ("20:00", "21:00", 0.04),
    ]
    for i, (t_in, d_hr, sh) in enumerate(shares, start=10):
        ws.cell(i, 1, t_in)
        ws.cell(i, 2, d_hr)
        ws.cell(i, 3, sh).number_format = "0.0%"
        ws.cell(i, 4, f"=$B$6*C{i}").number_format = "#,##0"
        ws.cell(i, 5, "=$E$4").number_format = "0.0"
        ws.cell(i, 6, f"=ROUND((D{i}/1000)*E{i},0)").number_format = "#,##0"

    # 4 Prep Stations Matrix (Combi, Core, Other, Thawing)
    ws["A24"] = "2. Kitchen Station Prep Matrix (Combi / Core / Other / Thawing)"
    ws["A24"].font = BOLD_FONT
    prep_hdr = [
        "PrepCode", "DisplayName", "Station", "UOM", "Shelf-Life", "MOQ",
        "UPT", "PrepMultiplier", "AM / Lunch Qty", "Noon Qty", "PM / Dinner Qty", "Total Prep"
    ]
    for c_i, h in enumerate(prep_hdr, 1):
        ws.cell(25, c_i, h)
    _style_header_row(ws, 25, len(prep_hdr), TEAL_FILL)

    prep_df = query_df("SELECT * FROM DimPrepItem ORDER BY PrepStation, PrepItemID")
    for idx, r in enumerate(prep_df.itertuples(index=False), start=26):
        upt = 1.4 if r.PrepUOM in ("batch", "tray") else 3.2
        ws.cell(idx, 1, r.PrepCode)
        ws.cell(idx, 2, r.DisplayName)
        ws.cell(idx, 3, r.PrepStation)
        ws.cell(idx, 4, r.PrepUOM)
        ws.cell(idx, 5, r.ShelfLifeLabel)
        ws.cell(idx, 6, float(r.MOQ))
        ws.cell(idx, 7, upt)
        ws.cell(idx, 8, float(r.PrepMultiplier))
        # Dynamic Excel formulas driven by $B$4 (Lunch) and $B$5 (Dinner)
        ws.cell(idx, 9, f'=IF(OR(D{idx}="batch",D{idx}="tray"),IF((($B$4/1000)*G{idx}*H{idx})<0.5,"Sml",ROUND(MAX(F{idx}*0.5,($B$4/1000)*G{idx}*H{idx}),2)),ROUND(MAX(F{idx}*0.5,($B$4/1000)*G{idx}*H{idx}),1))')
        ws.cell(idx, 10, f'=IF(C{idx}="Core",ROUND(MAX(F{idx}*0.3,($B$6*0.32/1000)*G{idx}*H{idx}),1),0)')
        ws.cell(idx, 11, f'=IF(OR(D{idx}="batch",D{idx}="tray"),IF((($B$5/1000)*G{idx}*H{idx})<0.5,"Sml",ROUND(MAX(F{idx}*0.5,($B$5/1000)*G{idx}*H{idx}),2)),ROUND(MAX(F{idx}*0.5,($B$5/1000)*G{idx}*H{idx}),1))')
        ws.cell(idx, 12, f'=SUM(I{idx}:K{idx})')

    _auto_fit(ws)
    wb.save(out_path)


def _build_forecast_workbook(out_path: Path) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Manager_Forecast_Submission"
    ws["A1"] = "Fogo & Flame Kitchen — SmartOps Manager Forecast Override Template (FY2027 P11)"
    ws["A1"].font = TITLE_FONT
    ws["A2"] = "Submission Rule: All weekly manager overrides must be submitted on or before Tuesday 17:00."
    ws["A2"].font = Font(italic=True, size=10, color="D9480F")

    fc_df = query_df(
        """
        SELECT
            d.FullDate AS ForecastDate,
            d.DayName,
            d.IsSpecialDay,
            d.PublicHolidayName,
            f.CasaID,
            f.OriginalForecastRM,
            f.ManagerForecastRM,
            f.TargetSalesRM,
            f.AdjReason,
            f.Remarks,
            f.SubmittedBy
        FROM FactSalesForecast f
        JOIN DimDate d ON f.DateKey = d.DateKey
        WHERE d.FiscalYear = 'FY2027' AND d.FiscalPeriod = 'P11'
        ORDER BY f.CasaID, d.FullDate
        LIMIT 120
        """
    )

    hdrs = [
        "ForecastDate", "DayName", "IsSpecialDay", "HolidayName", "CasaID",
        "OriginalForecastRM", "ManagerForecastRM (Input)", "TargetSalesRM",
        "Variance vs Target (RM)", "Variance %", "AdjReason (Dropdown)",
        "Remarks", "SubmittedBy", "SubmissionDate (Input)", "Cutoff Status"
    ]
    for c_i, h in enumerate(hdrs, 1):
        ws.cell(4, c_i, h)
    _style_header_row(ws, 4, len(hdrs), TEAL_FILL)

    for idx, r in enumerate(fc_df.itertuples(index=False), start=5):
        ws.cell(idx, 1, str(r.ForecastDate))
        ws.cell(idx, 2, r.DayName)
        ws.cell(idx, 3, bool(r.IsSpecialDay))
        ws.cell(idx, 4, r.PublicHolidayName)
        ws.cell(idx, 5, r.CasaID)
        ws.cell(idx, 6, float(r.OriginalForecastRM)).number_format = "#,##0.00"
        c_mgr = ws.cell(idx, 7, float(r.ManagerForecastRM))
        c_mgr.fill = INPUT_FILL
        c_mgr.number_format = "#,##0.00"
        ws.cell(idx, 8, float(r.TargetSalesRM)).number_format = "#,##0.00"
        ws.cell(idx, 9, f"=G{idx}-H{idx}").number_format = "#,##0.00"
        ws.cell(idx, 10, f"=IFERROR((G{idx}-H{idx})/H{idx},0)").number_format = "0.0%"
        c_rsn = ws.cell(idx, 11, r.AdjReason)
        c_rsn.fill = INPUT_FILL
        ws.cell(idx, 12, r.Remarks)
        ws.cell(idx, 13, r.SubmittedBy)
        c_sub = ws.cell(idx, 14, "2026-12-08")
        c_sub.fill = INPUT_FILL
        ws.cell(idx, 15, f'=IF(WEEKDAY(DATEVALUE(N{idx}),2)<=2,"ON TIME","LATE - CUTOFF TUE")')

    last_r = len(fc_df) + 4
    dv_rsn = DataValidation(
        type="list",
        formula1='"No Override,Special Day / Local Event Intel,Public Holiday Uplift,School Holiday Uplift,Weather Adjustment,Mall Promo / Event"',
        allow_blank=False,
    )
    ws.add_data_validation(dv_rsn)
    dv_rsn.add(f"K5:K{last_r}")

    _auto_fit(ws)
    wb.save(out_path)


def build_all_excel_workbooks(run_id: str | None = None) -> Dict[str, str]:
    """Generate all 4 formula-driven Excel workbooks in excel/reports/."""
    settings = load_settings()
    logger = get_logger("excel_builder", run_id=run_id)
    out_dir = resolve_path(settings["paths"]["excel_reports_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    outputs = {
        "pnl": out_dir / "FogoFlame_Executive_PNL_Pack.xlsx",
        "inventory": out_dir / "FogoFlame_Inventory_Count_and_Reconciliation.xlsx",
        "production": out_dir / "FogoFlame_Daily_Production_Planning_Guide.xlsx",
        "forecast": out_dir / "FogoFlame_Manager_Forecast_Submission_Template.xlsx",
    }
    _build_pnl_workbook(outputs["pnl"])
    _build_inventory_workbook(outputs["inventory"])
    _build_production_workbook(outputs["production"])
    _build_forecast_workbook(outputs["forecast"])
    logger.info("Generated 4 formula-driven Excel workbooks in %s", out_dir)
    return {k: str(v) for k, v in outputs.items()}

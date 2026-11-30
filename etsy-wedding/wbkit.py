"""Shared design system + sheet helpers (copied from build_workbook.py) for NexaGlobe wedding-line workbooks."""
import sys
from datetime import date, time

from openpyxl import Workbook
from openpyxl.chart import BarChart, DoughnutChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import DataPoint
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation


# ------------------------------------------------------------------ design tokens ("Ivory, Sage & Dusty Rose")
BG, CARD, BLUSH, ROSE, SAGE, DEEP = "FBF8F4", "FFFFFF", "F4E6E2", "C48E86", "8FA48F", "4B3F46"
GOLD, INK, MUTED, LINE, INPUT, INPUT_BD, CALC = "C7A465", "2F2A2C", "8D8487", "EFE6DF", "FFF9EE", "E9D7B4", "5E585A"
SAGE_LT, ROSE_LT, GOLD_LT = "E7EEE6", "F8E9E6", "F7EEDB"
HEAD, BODY = "Georgia", "Calibri"
BADGES = {  # status text -> (fill, font)
    "PAID": ("E2ECE1", "3F6B45"), "PAID IN FULL": ("E2ECE1", "3F6B45"), "DONE": ("E2ECE1", "3F6B45"),
    "PARTLY PAID": ("F7EEDB", "8A6A1F"), "SCHEDULED": ("E6ECF3", "3D5A80"), "UPCOMING": ("E6ECF3", "3D5A80"),
    "LATER": ("F1EFEF", "8D8487"), "DUE SOON": ("FBEBC8", "8A5A00"), "OVERDUE": ("F5D7D1", "A23B2A"),
    "NOT SCHEDULED": ("F1EFEF", "8D8487"), "NO DATE": ("F1EFEF", "8D8487"),
    "OPEN": ("E6ECF3", "3D5A80"), "FULL": ("E2ECE1", "3F6B45"), "OVER CAPACITY": ("F5D7D1", "A23B2A"), "EMPTY": ("F1EFEF", "8D8487"),
    "BOOKED": ("E2ECE1", "3F6B45"), "CHEAPEST": ("E2ECE1", "3F6B45"),
}

def fill(c):
    return PatternFill("solid", start_color=c, end_color=c)


def side(c, style="thin"):
    return Side(style=style, color=c)


def font(size=10, bold=False, color=INK, name=BODY, italic=False, underline=None):
    return Font(name=name, size=size, bold=bold, color=color, italic=italic, underline=underline)


BOX_IN = Border(left=side(INPUT_BD), right=side(INPUT_BD), top=side(INPUT_BD), bottom=side(INPUT_BD))
UNDER = Border(bottom=side(LINE))
UNLOCK = Protection(locked=False)
FMT = {"money": '#,##0;-#,##0;"–"', "money2": '#,##0.00;-#,##0.00;"–"', "int": '#,##0;-#,##0;"–"',
       "pct": '0%;-0%;"–"', "pct1": '0.0%;-0.0%;"–"', "date": "mmm d, yyyy", "sdate": "ddd mmm d", "month": "mmm yyyy",
       "time": "h:mm AM/PM", "text": "@", "gen": "General", "days": '#,##0;"-"#,##0;"0"'}


def q(n):
    return "'" + n.replace("'", "''") + "'" if any(ch in n for ch in " '&-") else n


def rng(sheet, col, r0, r1):
    return f"{q(sheet)}!${col}${r0}:${col}${r1}"


def name(wb, nm, ref):
    wb.defined_names[nm] = DefinedName(nm, attr_text=ref)


def page_bg(ws, ncols, nrows):
    """Paint an ivory canvas so the sheet looks designed rather than gridded."""
    for r in range(1, nrows + 1):
        for c in range(1, ncols + 1):
            ws.cell(r, c).fill = fill(BG)


def title(ws, text, sub, width_to="H"):
    ws.row_dimensions[1].height = 10
    ws.row_dimensions[2].height = 34
    ws.row_dimensions[3].height = 20
    ws.column_dimensions["A"].width = 2.5
    ws["B2"] = text
    ws["B2"].font = font(22, name=HEAD, color=DEEP)
    ws["B2"].alignment = Alignment(vertical="center")
    ws["B3"] = sub
    ws["B3"].font = font(10, italic=True, color=MUTED)


def legend(ws, cell):
    ws[cell] = "■ cream = type here    ■ white = automatic"
    ws[cell].font = font(9, color=MUTED)


def set_input(c, fmt=None, wrap=False, align="left"):
    c.fill = fill(INPUT)
    c.border = BOX_IN
    c.protection = UNLOCK
    c.font = font(10, color=INK)
    c.alignment = Alignment(vertical="center", horizontal=align, wrap_text=wrap)
    if fmt:
        c.number_format = FMT[fmt]


def set_calc(c, fmt=None, bold=False, align="left"):
    c.fill = fill(CARD)
    c.border = UNDER
    c.font = font(10, bold=bold, color=CALC)
    c.alignment = Alignment(vertical="center", horizontal=align)
    if fmt:
        c.number_format = FMT[fmt]


def dv_list(ws, source, ref, allow_other=False):
    dv = DataValidation(type="list", formula1=source, allow_blank=True, showDropDown=False)
    if allow_other:
        dv.showErrorMessage = False
    else:
        dv.error, dv.errorTitle, dv.showErrorMessage = "Please pick a value from the list.", "Pick from list", True
    ws.add_data_validation(dv)
    dv.add(ref)


def dv_num(ws, ref, kind="decimal"):
    dv = DataValidation(type=kind, operator="greaterThanOrEqual", formula1="0", allow_blank=True)
    dv.error, dv.errorTitle, dv.showErrorMessage = "Enter a number (0 or more).", "Number", True
    ws.add_data_validation(dv)
    dv.add(ref)


def dv_date(ws, ref):
    dv = DataValidation(type="date", operator="greaterThan", formula1="36526", allow_blank=True)
    dv.error, dv.errorTitle, dv.showErrorMessage = "Enter a date, e.g. 6/5/2027.", "Date", True
    ws.add_data_validation(dv)
    dv.add(ref)


def badges(ws, ref, col_letter, first_row):
    for text, (bg, fg) in BADGES.items():
        ws.conditional_formatting.add(ref, FormulaRule(formula=[f'${col_letter}{first_row}="{text}"'],
                                                        fill=fill(bg), font=Font(color=fg, bold=True)))


def table(ws, cols, r0, r1, rows=(), header_row=5, autofilter=True):
    """cols: list of dict(h, w, kind=input|calc|helper, fmt, f, dv=(source, allow_other), num, date, align, wrap).
    rows: list of lists (values for INPUT columns only, in order)."""
    ws.row_dimensions[header_row].height = 32
    for i, c in enumerate(cols):
        col = CL(i + 2)
        ws.column_dimensions[col].width = c.get("w", 14)
        h = ws.cell(header_row, i + 2, c["h"])
        h.font = font(9.5, bold=True, color="FFFFFF" if c.get("kind") != "helper" else MUTED)
        h.fill = fill(DEEP if c.get("kind", "input") == "input" else (SAGE if c.get("kind") == "calc" else BG))
        h.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        if c.get("kind") == "helper":
            ws.column_dimensions[col].hidden = True
    inputs = [i for i, c in enumerate(cols) if c.get("kind", "input") == "input"]
    for r in range(r0, r1 + 1):
        ws.row_dimensions[r].height = 18
        vals = rows[r - r0] if r - r0 < len(rows) else None
        for i, c in enumerate(cols):
            cell = ws.cell(r, i + 2)
            kind = c.get("kind", "input")
            if kind == "input":
                set_input(cell, c.get("fmt"), c.get("wrap", False), c.get("align", "left"))
                if vals is not None:
                    v = vals[inputs.index(i)]
                    if v is not None and v != "":
                        cell.value = v
            else:
                set_calc(cell, c.get("fmt"), c.get("bold", False), c.get("align", "left"))
                cell.value = c["f"].format(r=r)
                if kind == "helper":
                    cell.font = font(8, color=MUTED)
    for i, c in enumerate(cols):
        col = CL(i + 2)
        ref = f"{col}{r0}:{col}{r1}"
        if c.get("dv"):
            dv_list(ws, c["dv"][0], ref, c["dv"][1])
        if c.get("num"):
            dv_num(ws, ref, c["num"])
        if c.get("date"):
            dv_date(ws, ref)
    ws.freeze_panes = ws.cell(header_row + 1, 3)
    if autofilter:
        ws.auto_filter.ref = f"B{header_row}:{CL(len(cols) + 1)}{r1}"


def cur_h(label):
    return f'="{label} ("&CUR_SYM&")"'


def money_txt(expr):
    """KPI text like $12,340 (works in Excel + Sheets)."""
    return f'CUR_SYM&TEXT({expr},"#,##0")'



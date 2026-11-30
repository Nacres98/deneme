"""Build the NexaGlobe Honeymoon Planner Spreadsheet (.xlsx), the companion to the Wedding Planner.

    python3 build_honeymoon.py sample  -> output/NexaGlobe_Honeymoon_Planner_SAMPLE_DATA.xlsx
    python3 build_honeymoon.py blank   -> output/NexaGlobe_Honeymoon_Planner_BLANK.xlsx

Same design system and compatibility rules as the Wedding Planner (Excel 2016+ / Google Sheets).
"""
import os
import sys

from wbkit import *  # noqa: F401,F403  (design tokens + helpers)
from wbkit import (Alignment, BarChart, Border, DataPoint, DoughnutChart, Font, FormulaRule, Reference, Workbook,
                   badges, cur_h, dv_date, dv_list, dv_num, fill, font, legend, money_txt, name, page_bg, rng,
                   set_calc, set_input, side, table, title)
import honeymoon_data as hd

VARIANT = (sys.argv[1] if len(sys.argv) > 1 else "sample").lower()
assert VARIANT in ("sample", "blank")
BLANK = VARIANT == "blank"
OUT = f"output/NexaGlobe_Honeymoon_Planner_{'BLANK' if BLANK else 'SAMPLE_DATA'}.xlsx"

CURRENCIES = [("USD", "$"), ("EUR", "€"), ("GBP", "£"), ("CAD", "CA$"), ("AUD", "AU$"), ("NZD", "NZ$"), ("CHF", "CHF "),
              ("MXN", "MX$"), ("JPY", "¥"), ("THB", "฿"), ("IDR", "Rp "), ("INR", "₹"), ("ZAR", "R "), ("SGD", "S$"),
              ("AED", "AED "), ("TRY", "₺"), ("DKK", "kr "), ("SEK", "kr "), ("NOK", "kr "), ("ISK", "kr "), ("CRC", "₡"),
              ("FJD", "FJ$"), ("MVR", "Rf "), ("XPF", "F ")]
TIMEFRAMES = [("3+ months", 90), ("2 months", 60), ("1 month", 30), ("2 weeks", 14), ("1 week", 7), ("2 days", 2), ("Day of", 0)]
NCAT = len(hd.CATEGORIES)
K0, K1 = 6, 105    # Bookings
X0, X1 = 6, 405    # Expenses
I0, I1 = 6, 35     # Itinerary (30 days)
PK0, PK1 = 6, 155  # Packing
PR0, PR1 = 6, 55   # Travel Prep
F0, F1 = 6, 105    # Honeymoon Fund
CAT0 = 7

wb = Workbook()
wb.remove(wb.active)
SHEETS = ["Start Here", "Dashboard", "Trip Budget", "Bookings", "Itinerary", "Expenses", "Packing List", "Travel Prep",
          "Honeymoon Fund", "Lists"]
TABS = [DEEP, ROSE, GOLD, GOLD, SAGE, GOLD, SAGE, SAGE, ROSE, MUTED]
W = {}
for n, c in zip(SHEETS, TABS):
    ws = wb.create_sheet(n)
    ws.sheet_properties.tabColor = c
    ws.sheet_view.showGridLines = False
    W[n] = ws
START, DASH, TB, BK, ITN, EXP, PACK, PREP, FUND, LST = (W[n] for n in SHEETS)

# ------------------------------------------------------------------ Lists
LST.sheet_state = "hidden"
LST["A1"], LST["B1"] = "Currency", "Symbol"
for i, (c, s) in enumerate(CURRENCIES, start=2):
    LST.cell(i, 1, c)
    LST.cell(i, 2, s)
NCUR = len(CURRENCIES) + 1
LST["D1"], LST["E1"] = "When", "Days before"
for i, (t, d) in enumerate(TIMEFRAMES, start=2):
    LST.cell(i, 4, t)
    LST.cell(i, 5, d)
simple = {
    "G": ("Yes / No", ["Yes", "No"]),
    "H": ("Paid", ["Yes", "Partly", "No"]),
    "I": ("Booking type", ["Flight", "Hotel", "Train", "Car / transfer", "Ferry", "Tour", "Restaurant", "Spa", "Insurance", "Other"]),
    "K": ("Packing category", ["Documents", "Clothes", "Toiletries", "Electronics", "Beach", "Health", "Other"]),
    "M": ("Method", ["Card", "Cash", "Transfer", "Honeymoon fund"]),
    "N": ("Gift via", ["Honeymoon fund", "Cash", "Check", "Transfer", "Other"]),
}
for col, (h, vals) in simple.items():
    LST[f"{col}1"] = h
    for i, v in enumerate(vals, start=2):
        LST[f"{col}{i}"] = v
LST["L1"] = "Who"
LST["L2"] = "=IF('Start Here'!$C$6=\"\",\"Partner 1\",'Start Here'!$C$6)"
LST["L3"] = "=IF('Start Here'!$C$7=\"\",\"Partner 2\",'Start Here'!$C$7)"
LST["L4"], LST["L5"] = "Both", "Shared"
LST["P1"] = "Pay currencies"
LST["P2"] = "='Start Here'!$C$12&\"\""
for i in range(4):
    LST[f"P{3 + i}"] = f"=IF('Start Here'!$C${16 + i}=\"\",\"\",'Start Here'!$C${16 + i})"
LST["T1"], LST["T2"] = "Home symbol", f'=IFERROR(INDEX($B$2:$B${NCUR},MATCH(\'Start Here\'!$C$12,$A$2:$A${NCUR},0)),"$")'
LST["T3"], LST["T4"] = "Report date", "=IF('Start Here'!$C$13=\"\",TODAY(),'Start Here'!$C$13)"
LST["T4"].number_format = FMT["date"]
name(wb, "CUR_SYM", "Lists!$T$2")
name(wb, "TODAY_D", "Lists!$T$4")
name(wb, "DEP", "'Start Here'!$C$9")
name(wb, "RET", "'Start Here'!$C$10")
name(wb, "TBUDGET", "'Start Here'!$C$11")
name(wb, "HOME", "'Start Here'!$C$12")
L_CUR, L_YN, L_PAID, L_BTYPE = f"Lists!$A$2:$A${NCUR}", "Lists!$G$2:$G$3", "Lists!$H$2:$H$4", "Lists!$I$2:$I$11"
L_PCAT, L_WHO, L_METH, L_VIA = "Lists!$K$2:$K$8", "Lists!$L$2:$L$5", "Lists!$M$2:$M$5", "Lists!$N$2:$N$6"
L_PAYCUR, L_TF, L_TFD = "Lists!$P$2:$P$6", f"Lists!$D$2:$D${len(TIMEFRAMES) + 1}", f"Lists!$E$2:$E${len(TIMEFRAMES) + 1}"
L_CAT = f"'Trip Budget'!$B${CAT0}:$B${CAT0 + NCAT - 1}"
RATE_CODES, RATE_VALS = "'Start Here'!$C$16:$C$19", "'Start Here'!$D$16:$D$19"


def to_home(amt, cur):
    """Formula text converting amount in `cur` to the home currency (1 home = rate local)."""
    return (f'IF({amt}="","",IF(OR({cur}="",{cur}=HOME),{amt},'
            f'IFERROR({amt}/INDEX({RATE_VALS},MATCH({cur},{RATE_CODES},0)),"rate?")))')


# ------------------------------------------------------------------ Start Here
ws = START
page_bg(ws, 9, 40)
title(ws, "Honeymoon Planner", "Start here: fill in the cream cells. Everything else updates automatically.")
for col, w in zip("ABCDEFG", [2.5, 30, 30, 18, 4, 24, 62]):
    ws.column_dimensions[col].width = w


def section(ws, cell, text, color=ROSE):
    ws[cell] = text.upper()
    ws[cell].font = font(10, bold=True, color=color)


section(ws, "B5", "Your trip")
settings = [(6, "Partner 1 first name", hd.P1, None), (7, "Partner 2 first name", hd.P2, None),
            (8, "Destination(s)", hd.DESTINATION, None), (9, "Departure date", hd.DEPART, "date"),
            (10, "Return date", hd.RETURN, "date"), (11, "Trip budget (home currency)", hd.BUDGET, "money"),
            (12, "Home currency", hd.HOME, None), (13, "Report date (leave blank = today)", hd.REPORT, "date")]
for r, label, val, fmt in settings:
    ws.row_dimensions[r].height = 22
    ws[f"B{r}"] = label
    ws[f"B{r}"].font = font(10)
    set_input(ws[f"C{r}"], fmt)
    if not BLANK:
        ws[f"C{r}"] = val
    elif r == 12:
        ws[f"C{r}"] = "USD"
dv_list(ws, L_CUR, "C12")
for ref in ("C9", "C10", "C13"):
    dv_date(ws, ref)
dv_num(ws, "C11")
ws["D9"] = '=IF(C9="","",TEXT(C9,"dddd"))'
ws["D10"] = '=IF(OR(C9="",C10=""),"",IF(C10<C9,"⚠ before departure",(C10-C9)&" nights"))'
ws["D13"] = '=IF(C13="","using today\'s date","sample/preview date")'
for c in ("D9", "D10", "D13"):
    ws[c].font = font(9, italic=True, color=MUTED)
section(ws, "B15", "Exchange rates (1 home = ? local)")
ws["C15"], ws["D15"] = "Currency", "Rate"
for c in ("C15", "D15"):
    ws[c].font = font(9, bold=True, color=MUTED)
for i in range(4):
    r = 16 + i
    ws.row_dimensions[r].height = 22
    ws[f"B{r}"] = f"Local currency {i + 1}"
    set_input(ws[f"C{r}"])
    set_input(ws[f"D{r}"], None, align="right")
    ws[f"D{r}"].number_format = "0.0000"
    if not BLANK and i < len(hd.RATES):
        ws[f"C{r}"], ws[f"D{r}"] = hd.RATES[i]
dv_list(ws, L_CUR, "C16:C19")
dv_num(ws, "D16:D19")
ws["B21"] = ("Example: home USD, 1 USD = 0.92 EUR → type EUR and 0.92. Bookings and expenses in EUR are converted to USD. "
             "Check your bank's rate before you go.")
ws["B21"].font = font(9, italic=True, color=MUTED)
ws["B21"].alignment = Alignment(wrap_text=True, vertical="top")
ws.merge_cells("B21:D23")
section(ws, "F5", "How this planner works", SAGE)
guide = [("Dashboard", "Countdown, budget, paid vs still to pay, next payments, prep tasks, packing progress."),
         ("Trip Budget", "Plan per category; compare with what's booked and spent."),
         ("Bookings", "Flights, hotels, tours… with confirmation numbers, balance due dates and free-cancellation dates."),
         ("Itinerary", "Day-by-day plan; dates fill in from your departure date."),
         ("Expenses", "Spending before and during the trip, in any of your currencies."),
         ("Packing List", "Starter list for two; tick items off as you pack."),
         ("Travel Prep", "Passports, entry rules, insurance… dated back from departure."),
         ("Honeymoon Fund", "Gifts from guests toward the trip, and thank-you cards.")]
for i, (tab, desc) in enumerate(guide):
    r = 6 + i
    ws[f"F{r}"] = f'=HYPERLINK("#\'{tab}\'!A1","{tab}  →")'
    ws[f"F{r}"].font = font(10, bold=True, color=DEEP, underline="single")
    ws[f"G{r}"] = desc
    ws[f"G{r}"].font = font(9.5, color=CALC)
    ws[f"G{r}"].alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[r].height = 26
ws["F16"] = "■ cream = type here"
ws["F16"].fill = fill(INPUT)
ws["G16"] = "■ white = automatic (formulas)"
ws["G16"].font = font(9, color=MUTED)
ws["F18"] = "Works in Excel 2016+, Excel for Mac and Google Sheets. Pairs with the NexaGlobe Wedding Planner."
ws["F18"].font = font(9, italic=True, color=MUTED)
ws["B25"] = "NexaGlobe · Honeymoon Planner · personal use"
ws["B25"].font = font(8, italic=True, color=MUTED)

# ------------------------------------------------------------------ Trip Budget
ws = TB
page_bg(ws, 10, 30)
title(ws, "Trip Budget", "Plan an amount per category (home currency). Booked comes from Bookings, spent from Expenses.")
ws["B4"] = ('="Budget: "&' + money_txt("N(TBUDGET)") + '&"   ·   Planned here: "&' + money_txt(f"SUM(C{CAT0}:C{CAT0 + NCAT - 1})")
            + '&"   ·   Gifts in Honeymoon Fund: "&' + money_txt(f"SUM({rng('Honeymoon Fund', 'C', F0, F1)})"))
ws["B4"].font = font(11, bold=True, color=DEEP)
hdr = ["Category", cur_h("Planned"), cur_h("Booked"), cur_h("Spent"), cur_h("Total"), cur_h("Left"), "Used"]
for i, (h, w) in enumerate(zip(hdr, [24, 14, 14, 14, 14, 14, 10])):
    c = ws.cell(6, i + 2, h)
    c.font = font(9.5, bold=True, color="FFFFFF")
    c.fill = fill(DEEP if i < 2 else SAGE)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.column_dimensions[CL(i + 2)].width = w
ws.row_dimensions[6].height = 30
BK_CAT, BK_HOME = rng("Bookings", "C", K0, K1), rng("Bookings", "K", K0, K1)
EX_CAT, EX_HOME = rng("Expenses", "C", X0, X1), rng("Expenses", "G", X0, X1)
for i, cat in enumerate(hd.CATEGORIES):
    r = CAT0 + i
    ws.row_dimensions[r].height = 19
    ws[f"B{r}"] = cat
    set_input(ws[f"B{r}"])
    set_input(ws[f"C{r}"], "money", align="right")
    if not BLANK:
        ws[f"C{r}"] = hd.PLANNED[i]
    for col, f, fmt in [("D", f"=SUMIFS({BK_HOME},{BK_CAT},B{r})", "money"), ("E", f"=SUMIFS({EX_HOME},{EX_CAT},B{r})", "money"),
                        ("F", f"=D{r}+E{r}", "money"), ("G", f"=N(C{r})-F{r}", "money"),
                        ("H", f'=IF(N(C{r})=0,"",F{r}/C{r})', "pct")]:
        ws[f"{col}{r}"] = f
        set_calc(ws[f"{col}{r}"], fmt, align="right")
TR = CAT0 + NCAT
ws[f"B{TR}"] = "Total"
for col in "CDEFG":
    ws[f"{col}{TR}"] = f"=SUM({col}{CAT0}:{col}{TR - 1})"
ws[f"H{TR}"] = f'=IF(C{TR}=0,"",F{TR}/C{TR})'
for col in "BCDEFGH":
    c = ws[f"{col}{TR}"]
    c.font = font(10.5, bold=True, color=DEEP)
    c.fill = fill(BLUSH)
    c.border = Border(top=side(ROSE, "medium"))
    c.number_format = FMT["pct" if col == "H" else "money"]
    c.alignment = Alignment(horizontal="left" if col == "B" else "right")
ws[f"B{TR + 1}"] = f'=IF(N(TBUDGET)=0,"",IF(C{TR}>TBUDGET,"⚠ Planned is more than your trip budget",IF(C{TR}<TBUDGET,"Unplanned: "&{money_txt(f"TBUDGET-C{TR}")},"✓ Planned = trip budget")))'
ws[f"B{TR + 1}"].font = font(9.5, bold=True, color=SAGE)
ws.conditional_formatting.add(f"G{CAT0}:G{TR}", FormulaRule(formula=[f"G{CAT0}<0"], font=Font(color="A23B2A", bold=True)))
dv_num(ws, f"C{CAT0}:C{TR - 1}")
ws.freeze_panes = "C7"

# ------------------------------------------------------------------ Bookings
ws = BK
page_bg(ws, 21, 8)
title(ws, "Bookings", "Every flight, stay, transfer and tour. Costs in any of your currencies are converted to home currency.")
legend(ws, "B4")
bk_cols = [
    dict(h="Type", w=13, dv=(L_BTYPE, True)),
    dict(h="Budget category", w=18, dv=(L_CAT, False)),
    dict(h="What / provider", w=32),
    dict(h="Confirmation #", w=14),
    dict(h="Start", w=12, fmt="date", date=True, align="center"),
    dict(h="End", w=12, fmt="date", date=True, align="center"),
    dict(h="Where", w=18),
    dict(h="Cost", w=10, fmt="money", num="decimal", align="right"),
    dict(h="Currency", w=9, dv=(L_PAYCUR, False), align="center"),
    dict(h=cur_h("Cost in home"), w=12, kind="calc", fmt="money", align="right", f="=" + to_home("I{r}", "J{r}")),
    dict(h="Paid?", w=8, dv=(L_PAID, False), align="center"),
    dict(h="Amount paid (if partly)", w=11, fmt="money", num="decimal", align="right"),
    dict(h=cur_h("Paid in home"), w=12, kind="calc", fmt="money", align="right",
         f='=IF(D{r}="","",IF(L{r}="Yes",N(K{r}),IF(L{r}="Partly",N(' + to_home("M{r}", "J{r}") + '),0)))'),
    dict(h="Balance due", w=12, fmt="date", date=True, align="center"),
    dict(h="Free cancel until", w=12, fmt="date", date=True, align="center"),
    dict(h="Status", w=12, kind="calc", align="center",
         f='=IF(D{r}="","",IF(L{r}="Yes","PAID",IF(O{r}="","BOOKED",IF(O{r}<TODAY_D,"OVERDUE",IF(O{r}-TODAY_D<=30,"DUE SOON","BOOKED")))))'),
    dict(h="Notes", w=24),
    dict(h="key", w=4, kind="helper", f='=IF(AND(D{r}<>"",L{r}<>"Yes",O{r}<>""),O{r}+ROW()/100000,"")'),
]
rows = [] if BLANK else [list(b) for b in hd.BOOKINGS]
table(ws, bk_cols, K0, K1, rows)
badges(ws, f"Q{K0}:Q{K1}", "Q", K0)
ws.conditional_formatting.add(f"P{K0}:P{K1}", FormulaRule(formula=[f'AND(P{K0}<>"",P{K0}>=TODAY_D,P{K0}-TODAY_D<=14)'],
                                                         fill=fill("FBEBC8"), font=Font(color="8A5A00", bold=True)))
ws.conditional_formatting.add(f"K{K0}:K{K1}", FormulaRule(formula=[f'K{K0}="rate?"'], font=Font(color="A23B2A", bold=True)))
ws["F4"] = (f'="Booked: "&{money_txt(f"SUM(K{K0}:K{K1})")}&"   ·   Paid: "&{money_txt(f"SUM(N{K0}:N{K1})")}'
            f'&"   ·   Still to pay: "&{money_txt(f"SUM(K{K0}:K{K1})-SUM(N{K0}:N{K1})")}&"   ·   Overdue: "&COUNTIF(Q{K0}:Q{K1},"OVERDUE")')
ws["F4"].font = font(10.5, bold=True, color=DEEP)

# ------------------------------------------------------------------ Itinerary
ws = ITN
page_bg(ws, 11, 8)
title(ws, "Itinerary", "Day by day. Dates fill in from your departure date; days after your return date stay grey.")
legend(ws, "B4")
it_cols = [
    dict(h="Day", w=6, kind="calc", align="center", f="={r}-5"),
    dict(h="Date", w=13, kind="calc", fmt="sdate", align="center", f='=IF(OR(N(DEP)=0,B{r}>N(RET)-N(DEP)+1),"",DEP+B{r}-1)'),
    dict(h="City / area", w=16),
    dict(h="Morning", w=26, wrap=True),
    dict(h="Afternoon", w=26, wrap=True),
    dict(h="Evening", w=26, wrap=True),
    dict(h="Where we sleep", w=20),
    dict(h="Notes / booking refs", w=24, wrap=True),
]
rows = [] if BLANK else [list(x) + [None] for x in hd.ITINERARY]
table(ws, it_cols, I0, I1, rows, autofilter=False)
for r in range(I0, I1 + 1):
    ws.row_dimensions[r].height = 30
ws.conditional_formatting.add(f"B{I0}:I{I1}", FormulaRule(formula=[f'$C{I0}=""'], font=Font(color="C9C2C4")))

# ------------------------------------------------------------------ Expenses
ws = EXP
page_bg(ws, 12, 8)
title(ws, "Expenses", "Log spending before and during the trip in any currency; it's converted to your home currency.")
legend(ws, "B4")
ex_cols = [
    dict(h="Date", w=12, fmt="date", date=True, align="center"),
    dict(h="Category", w=20, dv=(L_CAT, False)),
    dict(h="What", w=32),
    dict(h="Amount", w=10, fmt="money2", num="decimal", align="right"),
    dict(h="Currency", w=9, dv=(L_PAYCUR, False), align="center"),
    dict(h=cur_h("In home currency"), w=13, kind="calc", fmt="money2", align="right", f="=" + to_home("E{r}", "F{r}")),
    dict(h="Paid by", w=12, dv=(L_WHO, True)),
    dict(h="Method", w=12, dv=(L_METH, True)),
    dict(h="Notes", w=26),
]
rows = [] if BLANK else [list(e) + [None] for e in hd.EXPENSES]
table(ws, ex_cols, X0, X1, rows)
ws["F4"] = (f'="Spent: "&{money_txt(f"SUM(G{X0}:G{X1})")}&"   ·   Entries: "&COUNT(G{X0}:G{X1})')
ws["F4"].font = font(10.5, bold=True, color=DEEP)

# ------------------------------------------------------------------ Packing List
ws = PACK
page_bg(ws, 9, 8)
title(ws, "Packing List", "Starter list for two. Delete what you don't need, add your own, mark Packed = Yes.")
legend(ws, "B4")
pk_cols = [
    dict(h="Item", w=36),
    dict(h="Category", w=14, dv=(L_PCAT, True)),
    dict(h="For", w=12, dv=(L_WHO, True)),
    dict(h="Qty", w=6, fmt="int", num="whole", align="center"),
    dict(h="Packed?", w=9, dv=(L_YN, False), align="center"),
    dict(h="", w=6, kind="calc", align="center", f='=IF(B{r}="","",IF(F{r}="Yes","✓",""))'),
]
rows = []
for i, (item, cat, who) in enumerate(hd.PACKING):
    packed = None if BLANK else ("Yes" if cat in ("Documents", "Electronics") and i % 2 == 0 or cat == "Beach" else None)
    rows.append([item, cat, who, None, packed])
table(ws, pk_cols, PK0, PK1, rows)
ws.conditional_formatting.add(f"B{PK0}:B{PK1}", FormulaRule(formula=[f'$F{PK0}="Yes"'], font=Font(color=MUTED, strike=True)))
ws.conditional_formatting.add(f"G{PK0}:G{PK1}", FormulaRule(formula=[f'G{PK0}="✓"'], font=Font(color="3F6B45", bold=True)))
ws["E4"] = f'="Packed: "&COUNTIFS(F{PK0}:F{PK1},"Yes",B{PK0}:B{PK1},"<>")&" of "&COUNTA(B{PK0}:B{PK1})'
ws["E4"].font = font(10.5, bold=True, color=DEEP)

# ------------------------------------------------------------------ Travel Prep
ws = PREP
page_bg(ws, 10, 8)
title(ws, "Travel Prep", "Before you go. Due dates count back from your departure date. Mark Done = Yes.")
legend(ws, "B4")
pr_cols = [
    dict(h="Task", w=52),
    dict(h="When", w=12, dv=(L_TF, False)),
    dict(h="Due date", w=13, kind="calc", fmt="date", align="center",
         f=f'=IF(OR(B{{r}}="",C{{r}}="",N(DEP)=0),"",DEP-IFERROR(INDEX({L_TFD},MATCH(C{{r}},{L_TF},0)),0))'),
    dict(h="Who", w=11, dv=(L_WHO, True)),
    dict(h="Done?", w=8, dv=(L_YN, False), align="center"),
    dict(h="Status", w=12, kind="calc", align="center",
         f='=IF(B{r}="","",IF(F{r}="Yes","DONE",IF(D{r}="","NO DATE",IF(D{r}<TODAY_D,"OVERDUE",IF(D{r}-TODAY_D<=14,"DUE SOON","LATER")))))'),
    dict(h="Notes", w=26),
    dict(h="key", w=4, kind="helper", f='=IF(AND(B{r}<>"",F{r}<>"Yes",D{r}<>""),D{r}+ROW()/100000,"")'),
]
days = dict(TIMEFRAMES)
rows = []
for task, when, who in hd.PREP:
    done = None
    if not BLANK and hd.DEPART.toordinal() - days[when] < hd.REPORT.toordinal() - 3:
        done = "Yes"
    rows.append([task, when, who, done, None])
table(ws, pr_cols, PR0, PR1, rows)
badges(ws, f"G{PR0}:G{PR1}", "G", PR0)
ws.conditional_formatting.add(f"B{PR0}:B{PR1}", FormulaRule(formula=[f'$F{PR0}="Yes"'], font=Font(color=MUTED, strike=True)))

# ------------------------------------------------------------------ Honeymoon Fund
ws = FUND
page_bg(ws, 10, 8)
title(ws, "Honeymoon Fund", "Gifts from guests toward your trip (registry fund, cash, checks). Earmark them and track thank-you cards.")
legend(ws, "B4")
fd_cols = [
    dict(h="From", w=24),
    dict(h=cur_h("Amount"), w=12, fmt="money", num="decimal", align="right"),
    dict(h="Received", w=12, fmt="date", date=True, align="center"),
    dict(h="Via", w=15, dv=(L_VIA, True)),
    dict(h="Earmarked for", w=26),
    dict(h="Thank-you sent", w=10, dv=(L_YN, False), align="center"),
    dict(h="Notes", w=26),
]
rows = [] if BLANK else [list(f) + [None] for f in hd.FUND]
table(ws, fd_cols, F0, F1, rows)
ws.conditional_formatting.add(f"G{F0}:G{F1}", FormulaRule(formula=[f'AND(B{F0}<>"",G{F0}<>"Yes")'], fill=fill("F5D7D1")))
ws["E4"] = (f'="Gifts: "&{money_txt(f"SUM(C{F0}:C{F1})")}&"   ·   From "&COUNTA(B{F0}:B{F1})&" people   ·   Thank-yous to send: "'
            f'&COUNTIFS(B{F0}:B{F1},"<>",G{F0}:G{F1},"<>Yes")')
ws["E4"].font = font(10.5, bold=True, color=DEEP)

# ------------------------------------------------------------------ Dashboard
ws = DASH
page_bg(ws, 17, 50)
ws.column_dimensions["A"].width = 2.5
for col in "BCDEFGHIJKLMNOP":
    ws.column_dimensions[col].width = 11.5
ws.column_dimensions["H"].width = 3
ws.row_dimensions[2].height = 40
ws["B2"] = ('=IF(AND(\'Start Here\'!C6="",\'Start Here\'!C7=""),"Our Honeymoon",\'Start Here\'!C6&" & "&\'Start Here\'!C7&"\'s Honeymoon")')
ws["B2"].font = font(26, name=HEAD, color=DEEP)
ws["B3"] = ('=IF(\'Start Here\'!C8="","Add your destination on Start Here",\'Start Here\'!C8)&IF(N(DEP)=0,"","  ·  "&TEXT(DEP,"mmm d")'
            '&IF(N(RET)=0,""," – "&TEXT(RET,"mmm d, yyyy")))')
ws["B3"].font = font(11, italic=True, color=ROSE)
ws["L3"] = '="Updated "&TEXT(TODAY_D,"mmm d, yyyy")'
ws["L3"].font = font(9, color=MUTED)
ws["L3"].alignment = Alignment(horizontal="right")
ws.merge_cells("L3:P3")
BOOKED = f"SUM({BK_HOME})"
PAIDB = f"SUM({rng('Bookings', 'N', K0, K1)})"
SPENT = f"SUM({EX_HOME})"
GIFTS = f"SUM({rng('Honeymoon Fund', 'C', F0, F1)})"
PK_B, PK_F = rng("Packing List", "B", PK0, PK1), rng("Packing List", "F", PK0, PK1)
BK_STAT = rng("Bookings", "Q", K0, K1)
tiles = [
    ("DAYS TO GO", '=IF(N(DEP)=0,"–",MAX(0,DEP-TODAY_D))', '=IF(N(DEP)=0,"set a date",IF(DEP<=TODAY_D,"bon voyage! ✈","until departure"))', ROSE),
    ("TRIP", '=IF(OR(N(DEP)=0,N(RET)=0),"–",(RET-DEP)&" nights")', '=COUNTA(' + rng("Itinerary", "D", I0, I1) + ')&" days planned"', ROSE),
    ("BUDGET", "=" + money_txt("N(TBUDGET)"), f'=IF(N(TBUDGET)=0,"set it on Start Here",IF({BOOKED}+{SPENT}>TBUDGET,"over by "&{money_txt(f"{BOOKED}+{SPENT}-TBUDGET")},{money_txt(f"TBUDGET-{BOOKED}-{SPENT}")}&" left"))', GOLD),
    ("BOOKED + SPENT", "=" + money_txt(f"{BOOKED}+{SPENT}"), f'=IF(N(TBUDGET)=0,"",TEXT(({BOOKED}+{SPENT})/TBUDGET,"0%")&" of budget")', GOLD),
    ("STILL TO PAY", "=" + money_txt(f"{BOOKED}-{PAIDB}"), f'=COUNTIF({BK_STAT},"OVERDUE")&" overdue · "&COUNTIF({BK_STAT},"DUE SOON")&" due in 30 days"', SAGE),
    ("GIFTS RECEIVED", "=" + money_txt(GIFTS), f'=COUNTA({rng("Honeymoon Fund", "B", F0, F1)})&" gifts toward the trip"', SAGE),
    ("PACKED", f'=COUNTIFS({PK_F},"Yes",{PK_B},"<>")&" / "&COUNTA({PK_B})', '="items packed"', ROSE),
]
spans = [("B", "C"), ("D", "E"), ("F", "G"), ("I", "J"), ("K", "L"), ("M", "N"), ("O", "P")]
ws.row_dimensions[5].height = 20
ws.row_dimensions[6].height = 36
ws.row_dimensions[7].height = 30
for (a, b), (lbl, val, sub, colr) in zip(spans, tiles):
    for rr in (5, 6, 7):
        ws.merge_cells(f"{a}{rr}:{b}{rr}")
        for col in (a, b):
            ws[f"{col}{rr}"].fill = fill(CARD)
    ws[f"{a}5"].border = ws[f"{b}5"].border = Border(top=side(colr, "thick"))
    ws[f"{a}5"], ws[f"{a}6"], ws[f"{a}7"] = lbl, val, sub
    ws[f"{a}5"].font = font(8.5, bold=True, color=MUTED)
    ws[f"{a}6"].font = font(19, name=HEAD, color=DEEP)
    ws[f"{a}7"].font = font(8.5, color=colr)
    for rr in (5, 6, 7):
        ws[f"{a}{rr}"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=rr == 7)


def dsec(cell, text):
    ws[cell] = text
    ws[cell].font = font(13, name=HEAD, color=DEEP)


dsec("B9", "Payments due & overdue")
dsec("I9", "Travel prep: next up")
for col, h in zip("BCDEFG", ["Due", "Booking", "", "", cur_h("Left to pay"), "Status"]):
    ws[f"{col}10"] = h
for col, h in zip("IJKLMNOP", ["Due", "Task", "", "", "", "", "", "Status"]):
    ws[f"{col}10"] = h
for col in "BCDEFGIJKLMNOP":
    c = ws[f"{col}10"]
    c.font = font(9, bold=True, color="FFFFFF")
    c.fill = fill(SAGE)
    c.alignment = Alignment(horizontal="center", vertical="center")
ws.merge_cells("C10:E10")
ws.merge_cells("J10:O10")
BK_KEY, BK_DUE, BK_WHAT, BK_PAID = (rng("Bookings", c, K0, K1) for c in "SODN")
PR_KEY, PR_DUE, PR_TASK, PR_STAT = (rng("Travel Prep", c, PR0, PR1) for c in "IDBG")
for k in range(1, 7):
    r = 10 + k
    ws.row_dimensions[r].height = 19
    m = f"MATCH(SMALL({BK_KEY},{k}),{BK_KEY},0)"
    ws[f"B{r}"] = f'=IFERROR(INDEX({BK_DUE},{m}),"")'
    ws[f"C{r}"] = f'=IFERROR(INDEX({BK_WHAT},{m}),"")'
    ws[f"F{r}"] = f'=IFERROR(INDEX({BK_HOME},{m})-INDEX({BK_PAID},{m}),"")'
    ws[f"G{r}"] = f'=IFERROR(INDEX({BK_STAT},{m}),"")'
    ws.merge_cells(f"C{r}:E{r}")
    mc = f"MATCH(SMALL({PR_KEY},{k}),{PR_KEY},0)"
    ws[f"I{r}"] = f'=IFERROR(INDEX({PR_DUE},{mc}),"")'
    ws[f"J{r}"] = f'=IFERROR(INDEX({PR_TASK},{mc}),"")'
    ws[f"P{r}"] = f'=IFERROR(INDEX({PR_STAT},{mc}),"")'
    ws.merge_cells(f"J{r}:O{r}")
    for col in "BCDEFGIJKLMNOP":
        c = ws[f"{col}{r}"]
        c.fill = fill(CARD)
        c.border = UNDER
        c.font = font(9.5, color=INK)
        c.alignment = Alignment(vertical="center", horizontal="center" if col in "BGIP" else ("right" if col == "F" else "left"))
    ws[f"B{r}"].number_format = ws[f"I{r}"].number_format = FMT["sdate"]
    ws[f"F{r}"].number_format = FMT["money"]
badges(ws, "G11:G16", "G", 11)
badges(ws, "P11:P16", "P", 11)
ws["B17"] = '=IF(B11="","No unpaid bookings with a due date.","")'
ws["I17"] = '=IF(I11="",IF(N(DEP)=0,"Add your departure date to date the prep list.","All prep tasks done. ✈"),"")'
for c in ("B17", "I17"):
    ws[c].font = font(9, italic=True, color=MUTED)

R0 = 19
dsec(f"B{R0}", "Budget by category")
for col, h in zip("BCDEFG", ["Category", "", cur_h("Planned"), cur_h("Booked + spent"), cur_h("Left"), "Used"]):
    ws[f"{col}{R0 + 1}"] = h
    ws[f"{col}{R0 + 1}"].font = font(9, bold=True, color="FFFFFF")
    ws[f"{col}{R0 + 1}"].fill = fill(SAGE)
    ws[f"{col}{R0 + 1}"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws.row_dimensions[R0 + 1].height = 28
ws.merge_cells(f"B{R0 + 1}:C{R0 + 1}")
for i in range(NCAT):
    r, s = R0 + 2 + i, CAT0 + i
    ws[f"B{r}"] = f"='Trip Budget'!B{s}"
    ws[f"D{r}"] = f"='Trip Budget'!C{s}"
    ws[f"E{r}"] = f"='Trip Budget'!F{s}"
    ws[f"F{r}"] = f"='Trip Budget'!G{s}"
    ws[f"G{r}"] = f"='Trip Budget'!H{s}"
    ws.merge_cells(f"B{r}:C{r}")
    for col in "BCDEFG":
        c = ws[f"{col}{r}"]
        c.fill = fill(CARD)
        c.border = UNDER
        c.font = font(9.5, color=INK)
        if col in "DEF":
            c.number_format = FMT["money"]
            c.alignment = Alignment(horizontal="right")
    ws[f"G{r}"].number_format = FMT["pct"]
    ws[f"G{r}"].alignment = Alignment(horizontal="right")
ws.conditional_formatting.add(f"F{R0 + 2}:F{R0 + 1 + NCAT}", FormulaRule(formula=[f"F{R0 + 2}<0"], font=Font(color="A23B2A", bold=True)))
dn = DoughnutChart()
dn.title = "Booked + spent by category"
dn.add_data(Reference(ws, min_col=5, min_row=R0 + 1, max_row=R0 + 1 + NCAT), titles_from_data=True)
dn.set_categories(Reference(ws, min_col=2, min_row=R0 + 2, max_row=R0 + 1 + NCAT))
palette = [ROSE, SAGE, GOLD, DEEP, "E0B8B1", "B9C8B8", "E3CF9E", "8C7A84", "D9A39B"]
for i, colr in enumerate(palette[:NCAT]):
    pt = DataPoint(idx=i)
    pt.graphicalProperties.solidFill = colr
    pt.graphicalProperties.line.solidFill = "FFFFFF"
    dn.series[0].dPt.append(pt)
dn.holeSize = 55
dn.legend.position = "r"
dn.legend.overlay = False
dn.height, dn.width = 7.8, 16.5
dn.roundedCorners = False
ws.add_chart(dn, f"I{R0}")
ws.freeze_panes = "A4"
ws.protection.sheet = True
ws.protection.formatColumns = False
ws.protection.formatRows = False

for n in SHEETS[:-1]:
    w = W[n]
    w.page_setup.orientation = "landscape"
    w.page_setup.fitToWidth, w.page_setup.fitToHeight = 1, 0
    w.sheet_properties.pageSetUpPr.fitToPage = True
ACTIVE = 0 if BLANK else 1
wb.active = ACTIVE
for i, n in enumerate(SHEETS):
    W[n].sheet_view.tabSelected = (i == ACTIVE)
wb.properties.title = "Honeymoon Planner"
wb.properties.creator = "NexaGlobe"
os.makedirs("output", exist_ok=True)
wb.save(OUT)
print("saved", OUT)

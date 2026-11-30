"""QA for the Honeymoon Planner: LibreOffice recalculation under scenarios + a few reconciliations."""
import json, shutil, subprocess, sys, tempfile, warnings
from datetime import date
from glob import glob
from pathlib import Path
from openpyxl import load_workbook
warnings.filterwarnings("ignore")
RECALC = glob("/root/.claude/skills/synced/*/xlsx/scripts/recalc.py")[0]
SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "output/NexaGlobe_Honeymoon_Planner_SAMPLE_DATA.xlsx")
TMP = Path(tempfile.mkdtemp(prefix="hm_audit_"))
S = "Start Here"


def run(label, edits=None):
    p = TMP / (label.replace(" ", "_") + ".xlsx")
    shutil.copy(SRC, p)
    if edits:
        wb = load_workbook(p)
        for (sh, ref), v in edits.items():
            wb[sh][ref] = v
        wb.save(p)
    res = json.loads(subprocess.run([sys.executable, RECALC, str(p), "120"], capture_output=True, text=True).stdout)
    print(f"  {label:<32} formulas={res.get('total_formulas')} errors={res.get('total_errors')}")
    return res.get("total_errors") == 0, p


ok, base = run("Baseline")
for label, e in [("Home EUR (rate table USD missing)", {(S, "C12"): "EUR"}), ("No dates", {(S, "C9"): None, (S, "C10"): None}),
                 ("Report date blank", {(S, "C13"): None}), ("Budget blank", {(S, "C11"): None}),
                 ("Trip in the past", {(S, "C9"): date(2025, 1, 1), (S, "C10"): date(2025, 1, 8)})]:
    ok &= run(label, e)[0]
wb = load_workbook(base, data_only=True)
B, T, X, D = wb["Bookings"], wb["Trip Budget"], wb["Expenses"], wb["Dashboard"]
s = lambda ws, col, a, b: sum(v for r in range(a, b + 1) if isinstance(v := ws[f"{col}{r}"].value, (int, float)))
checks = [("Trip Budget booked = Bookings cost(home)", T["D16"].value, s(B, "K", 6, 105)),
          ("Trip Budget spent = Expenses(home)", T["E16"].value, s(X, "G", 6, 405)),
          ("Dashboard still-to-pay tile", D["K6"].value, f"${s(B, 'K', 6, 105) - s(B, 'N', 6, 105):,.0f}")]
for label, a, b in checks:
    good = abs(a - b) < 0.01 if isinstance(a, (int, float)) else a == b
    ok &= good
    print(f"  {'OK ' if good else 'FAIL'} {label:<45} {a} | {b}")
print("RESULT:", "PASS" if ok else "FAIL")

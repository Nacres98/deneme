#!/usr/bin/env python3
"""Runway Logic 03 in the illustrated style: same narration/timing, every scene redrawn as an "illo" shot with Juno.
Run: python3 channels/runway-logic/videos/03-airfare-fuel/illo.py  (rewrites edit.json visuals; narration untouched)"""
import json
from pathlib import Path

P = Path(__file__).with_name("edit.json")
spec = json.loads(P.read_text())

J = "juno"
GREY, GREEN, RED_, BLUE_, GOLD = [196, 196, 204], [100, 190, 110], [230, 80, 80], [70, 120, 200], [240, 180, 60]


def guy(x, look, pose="idle", expr="happy", h=0.5, base=0.97, **kw):
    return dict(x=x, look=look, pose=pose, expr=expr, h=h, base=base, **kw)


def lab(text, x, y, style="tag", size=40, at=None, **kw):
    return dict(text=text, x=x, y=y, style=style, size=size, at=at, **kw)


def wb(board, pose="point", expr="happy", labels=None, **kw):
    v = dict(type="illo", set="whiteboard", people=[guy(0.14, J, pose, expr, 0.6, 0.98)], board=board, **kw)
    if labels:
        v["labels"] = labels
    return v


def apron(labels, pose="point", expr="happy", props=None):
    return dict(type="illo", set="apron", props=props if props is not None else [dict(kind="fueltruck", x=0.84, y=0.99, s=1.8)],
                people=[guy(0.12, J, pose, expr, 0.5, 0.99)], labels=labels)


def cabin(labels, expr="worried", juno=None):
    people = [guy(x, lk, expr=expr, h=0.48, base=0.95, behind=True) for x, lk in zip((0.2, 0.36, 0.52, 0.68), ("fan2", "fan", "fan3", "suit"))]
    if juno:
        people.append(juno)
    return dict(type="illo", set="cabin", people=people, labels=labels)


def sky(props, labels):
    return dict(type="illo", set="sky", props=props, labels=labels, cam={"zoom": 1.04})


FARES = [["N", "$89", "", "open"], ["L", "$139", "", "open"], ["K", "$219", "", "open"], ["Y", "$412", "", "open"]]


def fares(states):
    return [[a, b, c, s] for (a, b, c, _), s in zip(FARES, states)]


GATE_PAX = [guy(0.14, "fan2", "hold", "shock", 0.44, 0.93, hold="phone")]

V = {
    "h1": dict(type="illo", set="gate", people=GATE_PAX + [guy(0.86, J, "pointl", "smirk", 0.56, 0.99)], labels=[lab("SHOCKINGLY\nEXPENSIVE?", 0.4, 0.68, "burst", 40, 0)]),
    "h2": wb(dict(kind="big", value="+22%", sub="US AIRFARES IN SEPTEMBER VS. A YEAR EARLIER", color=RED_), expr="surprised"),
    "h3": apron([lab("THE CAUSE: FUEL", 0.2, 0.12, "sign", 40, 0), lab("FUEL GOT CHEAPER…\nFARES DIDN'T", 0.8, 0.13, "red", 34, 1)]),
    "h4": apron([lab("FROM A BARREL…", 0.2, 0.12, "sign", 36, 0), lab("…TO YOUR BOARDING PASS", 0.78, 0.12, "tag", 32)],
                props=[dict(kind="barrel", x=0.4, y=0.98, s=2.2, label="JET FUEL"), dict(kind="pass", x=0.82, y=0.96, s=2.8)]),
    "h5": apron([lab("FOLLOW THE FUEL", 0.5, 0.14, "dark", 40)], pose="wave"),
    "s02": apron([lab("MOST FUEL RIDES\nINSIDE THE WINGS", 0.66, 0.5, "sign", 36, 0, arrow=[0.48, 0.8])], props=[]),
    "s03": sky([dict(kind="jet", x=0.5, y=0.62, s=1.4)], [lab("SINGLE-AISLE JET", 0.5, 0.14, "dark", 34), lab("≈ 800 GALLONS\nPER HOUR AT CRUISE", 0.5, 0.8, "burst", 36, 0)]),
    "s04": sky([dict(kind="jet", x=0.5, y=0.55, s=1.2)], [lab("COAST TO COAST ≈ 5 HOURS", 0.5, 0.14, "sign", 36, 0), lab("≈ 4,000 GALLONS", 0.5, 0.8, "burst", 40, 0)]),
    "s05": wb(dict(kind="bars", title="FUEL'S SHARE OF AIRLINE COSTS", items=[["BEFORE", 25, GREY, "~1/4"], ["THIS YEAR (IATA)", 33, RED_, "~1/3"]], at=[0, 1])),
    "s06": wb(dict(kind="big", value="OIL SUPPLY\nDISRUPTED", sub="CONFLICT INVOLVING IRAN · EARLY 2026", color=RED_, at=[0]), expr="worried"),
    "s07": wb(dict(kind="bars", title="JET FUEL, $ PER BARREL · 2026", items=[["FEBRUARY", 99, GREY, "~$99"], ["APRIL", 200, RED_, "$200+"]], at=[0, 1]), expr="surprised"),
    "s08": wb(dict(kind="bars", title="WHAT US AIRLINES PAID PER GALLON", items=[["SEPT 2025", 2.30, GREY, "$2.30"], ["SEPT 2026", 3.86, RED_, "$3.86"]], at=[0, 1]),
              labels=[lab("+68%", 0.62, 0.76, "burst", 40, 1)]),
    "s09": wb(dict(kind="list", title="ONE CROSS-COUNTRY FLIGHT", items=["≈ $6,000 more fuel, every trip", "÷ 160 seats", "≈ $40 per passenger"], at=[1, 2, 3]), pose="present"),
    "s10": cabin([lab("+$40 HURTS…", 0.3, 0.26, "tag", 40, 0), lab("…BUT FARES ROSE\nEVEN MORE. WHY?", 0.66, 0.26, "red", 34)]),
    "s11": dict(type="illo", set="gate", people=GATE_PAX + [guy(0.86, J, "pointl", "talk", 0.56, 0.99)], labels=[lab("AIRLINES FLEW LESS", 0.4, 0.68, "burst", 40, 1)]),
    "s12": wb(dict(kind="list", title="WHO CUT FLYING", items=["United: ~5% less flying", "Delta: ~3.5 points less", "Southwest: planned growth cut in half"], at=[0, 1, 2]), pose="present"),
    "s13": dict(type="illo", set="gate", people=[guy(0.86, J, "pointl", "talk", 0.56, 0.99)],
                labels=[lab("FIRST TO GO:", 0.36, 0.64, "dark", 32, 0), lab("OFF-PEAK TIMES", 0.2, 0.8, "red", 32, 1), lab("THIN ROUTES", 0.52, 0.8, "red", 32, 2)]),
    "s14": wb(dict(kind="boxes", title="FEWER SEATS: CHEAP BOXES SELL OUT FIRST", items=fares(["closed", "closed", "next", "open"])), expr="worried"),
    "s15": wb(dict(kind="bars", title="JET FUEL, $ PER GALLON · 2026", items=[["APRIL", 4.88, RED_, "~$4.88"], ["JUNE", 2.70, GREEN, "~$2.70"]], at=[None, 1])),
    "s16": cabin([lab("FARES: BARELY MOVED", 0.5, 0.26, "red", 44)], expr="angry"),
    "s17": wb(dict(kind="big", value="SUPPLY &\nDEMAND", sub="FUEL SETS THE FLOOR · THE NUMBER OF SEATS SETS THE PRICE", color=BLUE_, at=[0]),
              labels=[lab("— DELTA'S CEO", 0.62, 0.76, "dark", 28)]),
    "s18": wb(dict(kind="list", title="WHY CUT FLIGHTS DON'T COME BACK FAST", items=["Schedules are planned months ahead", "Airlines are short of spare planes"], at=[2, 2]), expr="worried", pose="present"),
    "s19": wb(dict(kind="big", value="RECORD", sub="MONTHLY AVERAGE JET FUEL PRICE · SEPTEMBER", color=RED_, at=[0]), expr="shock"),
    "s20": dict(type="illo", set="boardroom", people=[guy(0.16, "exec", "shrug", "worried", 0.62, 0.95)],
                board=dict(kind="big", value="SWIMMING\nIN MONEY?", color=GREEN), labels=[lab("NOT REALLY", 0.64, 0.66, "red", 40, 0)]),
    "s21": wb(dict(kind="big", value="+$6 BILLION", sub="DELTA'S EXPECTED EXTRA FUEL COST THIS YEAR", color=RED_),
              labels=[lab("RECORD REVENUE, LOWER PROFIT FORECASTS", 0.6, 0.76, "dark", 26, 0)]),
    "s22": apron([lab("THE EXTRA YOU PAY\n→ STRAIGHT INTO THE TANK", 0.5, 0.14, "sign", 34, 0)]),
    "s23": dict(type="illo", set="office", people=[guy(0.18, J, "hold", "happy", 0.56, 0.96, hold="phone")], labels=[lab("HOW TO FLY\nFOR LESS?", 0.62, 0.55, "burst", 40)]),
    "s24": wb(dict(kind="boxes", title="BOOK EARLY: CHEAP BOXES STILL OPEN", items=fares(["next", "open", "open", "open"]))),
    "s25": dict(type="illo", set="office", people=[guy(0.18, J, "hold", "happy", 0.56, 0.96, hold="phone")],
                labels=[lab("1. NEARBY AIRPORTS", 0.62, 0.2, "sign", 34), lab("2. SHIFT ONE DAY", 0.62, 0.36, "sign", 34, 0), lab("3. LAND IN A CHEAPER BOX", 0.62, 0.52, "sign", 34, 1)]),
    "s26": wb(dict(kind="list", title="THE PATTERN", items=["Fares follow fuel UP fast…", "…and DOWN slowly"], at=[None, 1])),
    "s27": cabin([lab("SPLITTING A 4,000-GALLON\nFUEL BILL WITH EVERYONE", 0.44, 0.24, "sign", 32, 0)], expr="happy", juno=guy(0.88, J, "pointl", "smirk", 0.6, 1.0)),
    "s28": apron([lab("FOLLOW\nRUNWAY LOGIC", 0.5, 0.16, "red", 40)], pose="wave", props=[]),
}

for s in spec["scenes"]:
    v = dict(V[s["id"]])
    old = s["visual"]
    if old.get("at"):
        v["at"] = old["at"]
    v["zoom"] = 1.0
    v.setdefault("cam", {"zoom": 1.06})
    s["visual"] = v
spec["mascot"] = {"on": False}
spec["callouts"] = False
spec["callouts_numeric"] = False
spec["brand_mark"] = False
P.write_text(json.dumps(spec, indent=1, ensure_ascii=False))
print("ok", len(spec["scenes"]))

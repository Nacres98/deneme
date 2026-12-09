#!/usr/bin/env python3
"""Behind The Price 05 in the illustrated style: same narration/timing, every scene redrawn as an "illo" shot with Max.
Generic burger restaurant only: no real logos, mascots or trade dress.
Run: python3 channels/behind-the-price/videos/05-fast-food-landlord/illo.py  (rewrites edit.json visuals; narration untouched)"""
import json
from pathlib import Path

P = Path(__file__).with_name("edit.json")
spec = json.loads(P.read_text())

M = "host"  # Max, the channel narrator
GREY, GREEN, RED_, BLUE_, GOLD = [196, 196, 204], [100, 190, 110], [230, 80, 80], [70, 120, 200], [240, 180, 60]


def guy(x, look, pose="idle", expr="happy", h=0.5, base=0.97, **kw):
    return dict(x=x, look=look, pose=pose, expr=expr, h=h, base=base, **kw)


def lab(text, x, y, style="tag", size=40, at=None, **kw):
    return dict(text=text, x=x, y=y, style=style, size=size, at=at, **kw)


def wb(board, pose="point", expr="happy", labels=None, **kw):
    v = dict(type="illo", set="whiteboard", people=[guy(0.14, M, pose, expr, 0.6, 0.98)], board=board, **kw)
    if labels:
        v["labels"] = labels
    return v


def lot(labels, pose="point", expr="talk", extra=None):
    return dict(type="illo", set="burgerlot", people=[guy(0.12, M, pose, expr, 0.5, 0.99)] + (extra or []), labels=labels, cam={"zoom": 1.04})


def bar(labels, pose="pointl", expr="talk", worker=True, props=None, extra=None, hold=None):
    people = [guy(0.86, M, pose, expr, 0.54, 0.99, **({"hold": hold} if hold else {}))] + (extra or [])
    if worker:
        people.insert(0, guy(0.5, "worker", "present", "happy", 0.42, 0.66, behind=True))
    return dict(type="illo", set="burgerbar", people=people, labels=labels, props=props if props is not None else [dict(kind="burger", x=0.32, y=0.52, s=1.4)])


def board_room(board, labels=None, who=("suit2", "point", "talk")):
    v = dict(type="illo", set="boardroom", people=[guy(0.16, who[0], who[1], who[2], 0.62, 0.95)], board=board)
    if labels:
        v["labels"] = labels
    return v


V = {
    "h1": lot([lab("IT'S NOT ABOUT THE BURGER…", 0.5, 0.1, "sign", 34), lab("IT'S THE GROUND UNDER IT", 0.5, 0.74, "burst", 34, 1)]),
    "h2": wb(dict(kind="big", value="$10.4 BILLION", sub="RENT McDONALD'S COLLECTED LAST YEAR (2025) · ITS BIGGEST LINE", color=GREEN), expr="surprised"),
    "h3": bar([lab("WHO GETS YOUR BURGER MONEY?", 0.36, 0.76, "sign", 30, 1), lab("WHY SO PRICEY NOW?", 0.36, 0.88, "red", 28, 2)]),
    "h4": lot([lab("FROM THE COUNTER…", 0.5, 0.1, "sign", 34), lab("…TO THE LANDLORD", 0.5, 0.74, "tag", 32)], pose="wave", expr="happy"),
    "s01": lot([lab("~95% RUN BY FRANCHISEES", 0.5, 0.1, "burst", 34, 0), lab("LOCAL BUSINESS OWNERS", 0.5, 0.74, "tag", 30, 1)],
               extra=[guy(0.62, "fan2", "wave", "happy", 0.36, 0.86)]),
    "s02": lot([lab("FRANCHISEE: CREW, GRILLS, MENU PRICES", 0.5, 0.1, "tag", 28, 0), lab("THE LAND & BUILDING: USUALLY McDONALD'S", 0.5, 0.74, "sign", 28, 1)],
               extra=[guy(0.62, "fan2", "idle", "happy", 0.36, 0.86)]),
    "s03": board_room(dict(kind="list", title="EVERY MONTH THE FRANCHISEE PAYS…", items=["Rent (often a % of sales)", "+ a royalty on every dollar sold"], at=[None, 1]), who=("fan2", "point", "worried")),
    "s04": wb(dict(kind="list", title="THE CUT", items=["Royalty: 5% (new restaurants)", "Rent: depends on location", "UK: most new franchises 8–18% of sales"], at=[0, 1, 1]), pose="present"),
    "s05": wb(dict(kind="bars", title="McDONALD'S REVENUE · 2025", items=[["RENT", 10442, GREEN, "$10.4B"], ["OWN RESTAURANTS", 9690, GREY, "$9.7B"], ["ROYALTIES", 6018, BLUE_, "$6.0B"]])),
    "s06": wb(dict(kind="big", value="RENT > BURGERS", sub="RENT BEAT EVERY MEAL SOLD IN THE RESTAURANTS IT RUNS ITSELF", color=GREEN, at=[1]), expr="smirk"),
    "s07": bar([lab("BEEF · WAGES · PACKAGING ↑", 0.36, 0.76, "red", 28, 0), lab("THE RENT KEEPS FLOWING", 0.36, 0.88, "tag", 28, 1)],
               worker=False, extra=[guy(0.5, "fan2", "shrug", "worried", 0.42, 0.66, behind=True)]),
    "s08": wb(dict(kind="big", value="+40%", sub="AVERAGE US MENU PRICE, 2019 → 2024 · McDONALD'S OWN FIGURE", color=RED_), expr="surprised"),
    "s09": wb(dict(kind="bars", title="NATIONAL AVERAGE BIG MAC (McDONALD'S EXAMPLE)", items=[["2019", 4.39, GREY, "$4.39"], ["2024", 5.29, RED_, "$5.29"]], at=[None, 1])),
    "s10": wb(dict(kind="list", title="THE COMPANY'S REASON: COSTS UP ~40%", items=["Labor", "Packaging", "Food"], at=[None, 1, 2]), pose="present"),
    "s11": wb(dict(kind="bars", title="US PRICES SINCE JANUARY 2019", items=[["RESTAURANTS", 43, RED_, "+43%"], ["EVERYTHING", 34, GREY, "+34%"]], at=[None, 1])),
    "s12": bar([lab("CALIFORNIA, SINCE APRIL 2024", 0.36, 0.76, "dark", 28, 0), lab("FAST-FOOD MINIMUM WAGE: $20/HR", 0.36, 0.88, "tag", 28, 0)]),
    "s13": board_room(dict(kind="list", title="THE LANDLORD TWIST", items=["Rent = a % of sales", "Menu prices rise → rent rises too"], at=[None, 1]),
                      labels=[lab("WITHOUT FLIPPING A BURGER", 0.65, 0.66, "burst", 28, 1)], who=("exec", "cheer", "laugh")),
    "s14": lot([lab("SAME BURGER…", 0.5, 0.1, "tag", 34, 0), lab("…DIFFERENT PRICE NEXT TOWN", 0.5, 0.74, "red", 30, 1)], pose="shrug", expr="surprised"),
    "s15": wb(dict(kind="list", title="EACH FRANCHISEE SETS ITS OWN PRICES, BASED ON…", items=["Its rent", "Its wages", "How many customers walk in"], at=[0, 1, 2]), pose="present"),
    "s16": dict(type="illo", set="street", people=[guy(0.16, M, "point", "talk", 0.52, 0.98)],
                labels=[lab("BIG CITY: PRICIER SPACE & CREW", 0.6, 0.16, "tag", 30, 0), lab("HIGHWAY STOP, NO RIVALS: PRICIER TOO", 0.6, 0.3, "tag", 28, 1)]),
    "s17": bar([lab("CUSTOMERS SKIP MEALS", 0.36, 0.76, "red", 30, 1), lab("CHAINS FIGHT BACK", 0.36, 0.88, "sign", 30, 2)], expr="worried"),
    "s18": wb(dict(kind="big", value="~15% CHEAPER", sub="EXTRA VALUE MEALS (2025) VS. BUYING EACH ITEM ON ITS OWN", color=GREEN)),
    "s19": bar([lab("1. CHECK THE APP DEALS", 0.36, 0.56, "sign", 26, 0), lab("2. COMPARE NEARBY LOCATIONS", 0.36, 0.66, "sign", 26, 1), lab("3. A LOCAL OWNER SET THAT PRICE", 0.36, 0.76, "sign", 26, 2)],
               pose="hold", expr="happy", worker=False, props=[], hold="phone"),
    "s20": lot([lab("SELLS BURGERS. OWNS THE GROUND.", 0.5, 0.1, "burst", 32)], pose="point", expr="smirk"),
    "s21": lot([lab("SUBSCRIBE\nBEHIND THE PRICE", 0.5, 0.12, "red", 36)], pose="wave", expr="happy"),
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

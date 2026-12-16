#!/usr/bin/env python3
"""Behind The Price 02 in the illustrated style: same narration/timing, every scene redrawn as an "illo" shot with Max.
Run: python3 channels/behind-the-price/videos/02-movie-popcorn/illo.py  (rewrites edit.json visuals; narration untouched)"""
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


def counter_worker(x=0.86, expr="smirk", pose="present"):
    return guy(x, "worker", pose, expr, 0.44, 0.66, behind=True)


def window_clerk():
    return guy(0.4, "worker2", "idle", "happy", 0.17, 0.635, behind=True)


V = {
    "h1": dict(type="illo", set="concession", people=[guy(0.2, M, "hold", "smirk", 0.5, hold="popcorn"), counter_worker()],
               props=[dict(kind="soda", x=0.45, y=0.51, s=1.0), dict(kind="popcorn", x=0.53, y=0.51, s=0.8)],
               labels=[lab("THE MOVIE ISN'T\nTHE PRODUCT", 0.42, 0.74, "burst", 40, 1)]),
    "h2": dict(type="illo", set="boardroom", people=[guy(0.16, M, "point", "talk", 0.62, 0.95)],
               board=dict(kind="split", title="EVERY $1 OF POPCORN & SODA AT AMC", parts=[["FOOD & DRINK COST", 19, GOLD], ["EVERYTHING ELSE", 81, GREEN]], at=[1, 1])),
    "h3": dict(type="illo", set="boxoffice", people=[window_clerk(), guy(0.17, "fan", "hold", "happy", 0.46, hold="ticket"), guy(0.86, M, "pointl", "surprised", 0.5)],
               labels=[lab("~HALF LEAVES\nTHE BUILDING", 0.18, 0.4, "red", 36, 0)]),
    "h4": dict(type="illo", set="lobby", people=[guy(0.2, "fan2", "shrug", "worried", 0.46), guy(0.5, M, "think", "worried", 0.44), guy(0.8, "fan3", "idle", "surprised", 0.46)],
               labels=[lab("WHO GETS\nYOUR MONEY?", 0.3, 0.72, "sign", 36, 2), lab("PACKED SNACK BAR…\nSTILL LOSING MONEY?", 0.7, 0.72, "red", 32, 3)]),
    "h5": dict(type="illo", set="boxoffice", people=[window_clerk(), guy(0.17, M, "wave", "happy", 0.5)],
               props=[dict(kind="ticket", x=0.83, y=0.62, s=1.4), dict(kind="popcorn", x=0.92, y=0.66, s=1.2)],
               labels=[lab("FOLLOW THE MONEY", 0.84, 0.4, "dark", 34)]),
    "s02": dict(type="illo", set="boxoffice", people=[window_clerk(), guy(0.17, M, "wave", "happy", 0.5)],
                labels=[lab("STOP 1:\nTHE BOX OFFICE", 0.83, 0.42, "sign", 36)]),
    "s03": dict(type="illo", set="boxoffice", people=[window_clerk(), guy(0.17, "fan", "hold", "happy", 0.46, hold="ticket"), guy(0.86, M, "pointl", "talk", 0.5)],
                labels=[lab("AVERAGE TICKET\n$11.56", 0.18, 0.4, "tag", 38), lab("AMC · LATE 2024", 0.62, 0.86, "dark", 26)]),
    "s04": dict(type="illo", set="boxoffice", people=[window_clerk(), guy(0.17, "fan", "hold", "worried", 0.46, hold="ticket"),
                                                      guy(0.86, "suit2", "hold", "smirk", 0.5, hold="money", at=0)],
                labels=[lab("FILM RENT", 0.83, 0.42, "red", 40, 0), lab("THE STUDIO'S CUT", 0.18, 0.4, "tag", 32, 0)]),
    "s05": wb(dict(kind="bars", title="STUDIO'S SHARE OF TICKET MONEY", items=[["AMC · JAN–SEP 2024", 49, BLUE_, "49%"], ["CINEMARK US · 2025", 58, RED_, "58%"]], at=[None, 1])),
    "s06": wb(dict(kind="bars", title="STUDIO'S SHARE OVER A FILM'S RUN", items=[["OPENING", 100, RED_, "HIGHEST"], ["WEEK 2", 82, GOLD, ""], ["WEEK 3", 68, GOLD, ""], ["LATER", 55, GREEN, "LOWER"]]),
              labels=[lab("ILLUSTRATIVE · TERMS VARY", 0.6, 0.76, "dark", 24)]),
    "s07": dict(type="illo", set="auditorium", people=[guy(0.13, M, "pointl" if False else "point", "smirk", 0.56, 1.02)],
                labels=[lab("SOLD OUT!", 0.5, 0.28, "burst", 50), lab("A BIG CUT → HOLLYWOOD", 0.62, 0.64, "red", 36, 2)]),
    "t1": wb(dict(kind="big", value="$2.47", sub="AVERAGE US MOVIE TICKET · 1979", color=BLUE_)),
    "t2": wb(dict(kind="line", title="AVERAGE US MOVIE TICKET", points=[[1979, 2.47], [2001, 5.66], [2010, 7.89], [2023, 10.78]], fmt="${:.2f}", lo=0, hi=12.5, color=RED_)),
    "t3": wb(dict(kind="bars", title="ADJUSTED FOR INFLATION (2023 DOLLARS)", items=[["1979 PRICE", 2.47, GREY, "$2.47"], ["1979 IN 2023 $", 10.37, BLUE_, "$10.37"], ["2023 PRICE", 10.78, RED_, "$10.78"]], at=[None, 4, 4]),
             expr="surprised"),
    "t4": dict(type="illo", set="concession", people=[guy(0.2, M, "point", "smirk", 0.5), counter_worker()],
               labels=[lab("TICKETS: ONLY A LITTLE MORE", 0.42, 0.74, "dark", 30), lab("THE REAL MONEY\nIS HERE", 0.6, 0.55, "burst", 36, 1)]),
    "s08": dict(type="illo", set="concession", people=[guy(0.2, M, "point", "happy", 0.5), counter_worker()],
                labels=[lab("STOP 2:\nTHE SNACK BAR", 0.42, 0.74, "sign", 36), lab("THE MATH FLIPS", 0.6, 0.55, "burst", 34, 1)]),
    "s09": dict(type="illo", set="concession", people=[guy(0.2, "suit2", "shrug", "sad", 0.5), counter_worker(expr="laugh")],
                props=[dict(kind="popcorn", x=0.53, y=0.51, s=0.8)],
                labels=[lab("NO STUDIO CUT", 0.42, 0.74, "red", 40, 0), lab("100% THE THEATER'S", 0.62, 0.56, "tag", 30, 0)]),
    "s10": wb(dict(kind="bars", title="AMC FOOD & DRINK · JAN–SEP 2024", items=[["SALES", 1179, GREEN, "$1.18B"], ["INGREDIENT COSTS", 223, GOLD, "$223M"]], at=[None, 1])),
    "s11": dict(type="illo", set="boardroom", people=[guy(0.16, M, "point", "happy", 0.62, 0.95)],
                board=dict(kind="split", title="EVERY $1 OF POPCORN, SODA & CANDY", parts=[["INGREDIENTS", 19, GOLD], ["THE OTHER 81¢", 81, GREEN]], at=[1, 1])),
    "s12": wb(dict(kind="list", title="THE OTHER 81¢ STILL PAYS FOR…", items=["Staff", "Rent", "Electricity"], at=[0, 1, 2]), pose="present"),
    "s13": dict(type="illo", set="concession", people=[guy(0.2, "fan", "hold", "happy", 0.48, hold="popcorn"), counter_worker(), guy(0.68, M, "pointl", "talk", 0.5)],
                props=[dict(kind="soda", x=0.45, y=0.51, s=1.0)],
                labels=[lab("$7.15 ON SNACKS", 0.36, 0.74, "tag", 36), lab("PER CUSTOMER · AMC · LATE 2024", 0.6, 0.9, "dark", 24)]),
    "s14": wb(dict(kind="bars", title="WHAT THE THEATER KEEPS, PER CUSTOMER (ROUGH)", items=[["$11.56 TICKET − FILM RENT", 5.94, BLUE_, "≈$5.94"], ["$7.15 SNACKS − INGREDIENTS", 5.80, GREEN, "≈$5.80"]], at=[0, 1])),
    "s15": dict(type="illo", set="lobby", people=[guy(0.25, "fan2", "hold", "normal", 0.48, hold="ticket"), guy(0.68, "fan", "hold", "happy", 0.48, hold="popcorn"), guy(0.9, M, "pointl", "smirk", 0.44)],
                labels=[lab("TICKET ONLY", 0.25, 0.72, "tag", 34), lab("TICKET + SNACKS\n≈ 2× THE VALUE", 0.6, 0.72, "burst", 32, 1)]),
    "s16": dict(type="illo", set="oldstreet", tint="sepia", people=[guy(0.25, "old", "idle", "angry", 0.5, 0.97), guy(0.75, "oldlady", "idle", "worried", 0.48, 0.97)],
                labels=[lab("THE EARLY DAYS", 0.12, 0.1, "note", 40, rot=6), lab("NO POPCORN!", 0.5, 0.4, "sign", 40)]),
    "s17": dict(type="illo", set="oldstreet", tint="sepia", people=[guy(0.5, "seller", "hold", "happy", 0.48, 0.97, hold="popcorn"), guy(0.22, "old", "idle", "angry", 0.5, 0.97),
                                                                    guy(0.7, "oldlady", "idle", "happy", 0.48, 0.97)],
                labels=[lab("CRUMBS ON\nTHE CARPET?", 0.15, 0.33, "red", 32), lab("SOLD OUTSIDE", 0.5, 0.36, "sign", 34)]),
    "s18": dict(type="illo", set="oldstreet", tint="sepia", people=[guy(0.5, "seller", "hold", "happy", 0.48, 0.97, hold="popcorn"), guy(0.22, "old", "idle", "sad", 0.5, 0.97),
                                                                    guy(0.7, "oldlady", "idle", "worried", 0.48, 0.97)],
                labels=[lab("THE GREAT DEPRESSION", 0.5, 0.06 + 0.04, "dark", 32, 0), lab("THOUSANDS OF\nTHEATERS CLOSE", 0.15, 0.33, "red", 30, 2), lab("5–10¢ A BAG", 0.5, 0.36, "sign", 34)]),
    "s19": dict(type="illo", set="concession", tint="sepia", people=[guy(0.86, "seller", "present", "happy", 0.44, 0.66, behind=True), guy(0.22, "old", "hold", "happy", 0.46, hold="popcorn")],
                labels=[lab("POPCORN MOVES INSIDE", 0.45, 0.74, "sign", 34, 3), lab("FOOD HISTORIAN ANDREW F. SMITH", 0.5, 0.92, "dark", 24)]),
    "s20": dict(type="illo", set="auditorium", people=[guy(0.13, M, "hold", "happy", 0.56, 1.02, hold="popcorn")],
                labels=[lab("THE MOVIE BRINGS YOU IN", 0.5, 0.2, "dark", 36), lab("THE POPCORN PAYS THE BILLS", 0.6, 0.64, "burst", 32, 1)]),
    "s21": wb(dict(kind="list", title="WHY IS IT SO EXPENSIVE?", items=["1. You're a captive customer", "2. Sizes built to upsell", "3. Two prices, two kinds of fans"]), pose="present"),
    "s22": dict(type="illo", set="concession", people=[guy(0.2, "fan3", "shrug", "worried", 0.48), counter_worker(expr="smirk")],
                labels=[lab("PLEASE: NO OUTSIDE FOOD", 0.42, 0.74, "sign", 30), lab("CAPTIVE\nCUSTOMER", 0.6, 0.55, "red", 34, 1)]),
    "s23": wb(dict(kind="bars", title="EXAMPLE PRICES (NOT REAL)", items=[["SMALL", 7.50, GREY, "$7.50"], ["MEDIUM", 8.75, GOLD, "$8.75"], ["LARGE", 9.25, GREEN, "$9.25"]], at=[None, 1, 2]),
              labels=[lab("THE DECOY", 0.6, 0.76, "burst", 34, 3)]),
    "s24": dict(type="illo", set="lobby", people=[guy(0.28, "fan2", "idle", "normal", 0.5), guy(0.64, "fan", "hold", "happy", 0.5, hold="popcorn")],
                labels=[lab("SKIPS\nSNACKS", 0.43, 0.7, "tag", 30), lab("PAYS FOR\nCONVENIENCE", 0.81, 0.7, "tag", 30)]),
    "s25": dict(type="illo", set="boardroom", people=[guy(0.16, "exec", "cheer", "laugh", 0.62, 0.95)],
                board=dict(kind="big", value="A FORTUNE?", color=GREEN)),
    "s26": wb(dict(kind="bars", title="AMC 2024 · ~224 MILLION MOVIEGOERS", items=[["REVENUE", 4637, BLUE_, "$4.64B"], ["NET RESULT", 353, RED_, "−$353M LOSS"]], at=[None, None]), expr="shock"),
    "s27": wb(dict(kind="list", title="WHERE THE MONEY GOES", items=["Rent for giant buildings", "Thousands of staff", "Running all those screens"], at=[0, 1, 2]), pose="present", expr="worried"),
    "s28": dict(type="illo", set="auditorium", people=[guy(0.13, M, "hold", "smirk", 0.56, 1.02, hold="popcorn")],
                labels=[lab("KEEPING THE\nLIGHTS ON", 0.6, 0.64, "sign", 36)]),
    "s29": dict(type="illo", set="auditorium", people=[guy(0.13, M, "hold", "happy", 0.56, 1.02, hold="popcorn")],
                labels=[lab("NOT THE CORN", 0.5, 0.22, "red", 44), lab("THE SCREEN · THE SEATS · THE LIGHTS", 0.6, 0.64, "dark", 30)]),
    "s30": dict(type="illo", set="boxoffice", people=[window_clerk(), guy(0.17, M, "wave", "happy", 0.5)],
                labels=[lab("SUBSCRIBE\nBEHIND THE PRICE", 0.83, 0.42, "red", 36)]),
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

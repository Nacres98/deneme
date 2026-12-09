#!/usr/bin/env python3
"""Runway Logic 01 in the illustrated style: same narration/timing, every scene redrawn as an "illo" shot with Juno.
Run: python3 channels/runway-logic/videos/01-ticket-prices/illo.py  (rewrites edit.json visuals; narration untouched)"""
import json
from pathlib import Path

P = Path(__file__).with_name("edit.json")
spec = json.loads(P.read_text())

J = "juno"


def guy(x, look, pose="idle", expr="happy", h=0.5, base=0.95, **kw):
    return dict(x=x, look=look, pose=pose, expr=expr, h=h, base=base, **kw)


def lab(text, x, y, style="tag", size=40, at=None, **kw):
    return dict(text=text, x=x, y=y, style=style, size=size, at=at, **kw)


FARES = [["N", "$89", "6 SEATS", "open"], ["L", "$139", "10 SEATS", "open"], ["K", "$219", "14 SEATS", "open"], ["Y", "$412", "20 SEATS", "open"]]


def fares(states):
    return [[a, b, c, s] for (a, b, c, _), s in zip(FARES, states)]


def cabin(left="fan", right="fan3", lab_l="$89", lab_r="$412", at_l=None, at_r=None, extra=None, juno=None):
    people = [guy(0.36, left, expr="happy", h=0.5, base=0.95, behind=True), guy(0.52, right, expr="worried", h=0.5, base=0.95, behind=True)]
    if juno:
        people.append(juno)
    v = dict(type="illo", set="cabin", people=people,
             labels=[lab(lab_l, 0.3, 0.3, "tag", 50 if len(lab_l) < 8 else 34, at_l, color=[200, 245, 200]), lab(lab_r, 0.58, 0.3, "tag", 50 if len(lab_r) < 8 else 34, at_r, color=[255, 210, 200])])
    if extra:
        v["labels"] += extra
    return v


V = {
    "h1": cabin(at_l=0, at_r=1, extra=[lab("SAME FLIGHT · SAME ROW", 0.5, 0.2, "dark", 34)]),
    "h2": dict(type="illo", set="cabin", people=[guy(0.36, "fan", expr="happy", h=0.5, base=0.95, behind=True), guy(0.52, "fan3", expr="worried", h=0.5, base=0.95, behind=True),
                                                 guy(0.86, J, "pointl", "smirk", 0.62, 1.0)],
               labels=[lab("NOT A MISTAKE.\nDESIGNED.", 0.2, 0.25, "burst", 40, 3)]),
    "h3": dict(type="illo", set="servers", people=[guy(0.5, J, "present", "surprised", 0.56, 0.98)],
               labels=[lab("PRICES CHANGE\nMILLIONS OF TIMES\nA DAY", 0.5, 0.2, "red", 40)]),
    "h4": dict(type="illo", set="gate", people=[guy(0.14, "fan2", "shrug", "worried", 0.44, 0.93), guy(0.3, "fan3", "idle", "surprised", 0.44, 0.93),
                                                guy(0.6, J, "shrug", "surprised", 0.58, 0.99)],
               labels=[lab("OVERSOLD!", 0.85, 0.63, "burst", 44, 1)]),
    "h5": dict(type="illo", set="whiteboard", people=[guy(0.14, J, "point", "happy", 0.6, 0.98)],
               board=dict(kind="list", title="HOW THE SYSTEM THINKS", items=["Fare boxes", "Forecasts", "Overbooking", "When to buy"], at=[None, None, None, 1])),
    "s02": dict(type="illo", set="apron", people=[guy(0.18, J, "wave", "happy", 0.5, 0.99)],
                labels=[lab("THE MACHINE BEHIND\nYOUR PLANE TICKET", 0.7, 0.18, "sign", 38)]),
    "s03": dict(type="illo", set="cabin", people=[guy(0.86, J, "pointl", "talk", 0.62, 1.0)],
                labels=[lab("AN AIRLINE SEAT?", 0.44, 0.3, "burst", 44)]),
    "s04": dict(type="illo", set="cabin", people=[guy(0.2, "fan2", expr="happy", h=0.48, base=0.95, behind=True), guy(0.36, "fan", expr="happy", h=0.48, base=0.95, behind=True),
                                                  guy(0.52, "fan3", expr="happy", h=0.48, base=0.95, behind=True), guy(0.68, "suit", expr="normal", h=0.48, base=0.95, behind=True)],
                labels=[lab("83–85% FULL", 0.84, 0.32, "burst", 40), lab("US DOMESTIC · 2024", 0.84, 0.5, "dark", 26)]),
    "s05": dict(type="illo", set="whiteboard", people=[guy(0.14, J, "think", "worried", 0.6, 0.98)],
                board=dict(kind="big", value="FULL ≠ CHEAP", sub="Fill the plane without selling every seat at the lowest price", color=[40, 90, 170])),
    "s06": dict(type="illo", set="office", tint="sepia", people=[guy(0.25, "suit", "point", "talk", 0.55, 0.96), guy(0.86, "exec", "hold", "happy", 0.5, 0.96, hold="clipboard")],
                props=[dict(kind="laptop", x=0.5, y=0.75, s=1.2, screen=[60, 90, 60])],
                labels=[lab("1980s", 0.1, 0.1, "note", 44, rot=6), lab("SEATS PER PRICE", 0.49, 0.27, "tag", 30, 2)]),
    "s07": dict(type="illo", set="boardroom", people=[guy(0.17, J, "point", "happy", 0.66, 0.95, behind=True)],
                board=dict(kind="big", value="$1.4 BILLION", sub="in 3 years (American Airlines, 1992 paper)", color=[50, 150, 80])),
    "s08": dict(type="illo", set="whiteboard", people=[guy(0.14, J, "point", "talk", 0.6, 0.98)],
                board=dict(kind="boxes", title="ONE FLIGHT, SPLIT INTO FARE BOXES", items=fares(["open"] * 4), at=[1, 2, 2, 2])),
    "s09": dict(type="illo", set="whiteboard", people=[guy(0.14, J, "point", "surprised", 0.6, 0.98)],
                board=dict(kind="boxes", title="CHEAPEST BOX SELLS OUT", items=fares(["closed", "next", "open", "open"]))),
    "s10": dict(type="illo", set="gate", people=[guy(0.5, "fan", "hold", "shock", 0.52, 0.97, hold="phone")],
                labels=[lab("YESTERDAY $89", 0.2, 0.3, "tag", 36), lab("TODAY $139", 0.83, 0.62, "red", 40),
                        lab("THE CHEAP BOX\nRAN OUT", 0.25, 0.65, "note", 32, rot=-4)]),
    "s11": cabin(lab_l="BOX N", lab_r="BOX Y", at_r=2, juno=guy(0.88, J, "pointl", "happy", 0.6, 1.0)),
    "s12": dict(type="illo", set="whiteboard", people=[guy(0.14, J, "think", "smirk", 0.6, 0.98)],
                board=dict(kind="big", value="WHO SETS\nTHE BOX SIZE?", color=[40, 90, 170])),
    "s13": dict(type="illo", set="servers", people=[guy(0.15, J, "think", "happy", 0.56, 0.98)],
                labels=[lab("HOW MANY?", 0.55, 0.2, "sign", 44, 0), lab("WHEN?", 0.55, 0.38, "sign", 44, 1), lab("HOW MUCH?", 0.55, 0.56, "sign", 44, 2)]),
    "s14": dict(type="illo", set="street", people=[guy(0.25, "fan3", "hold", "happy", 0.5, 0.97, hold="calendar"), guy(0.75, "suit", "hold", "worried", 0.5, 0.97, hold="phone")],
                labels=[lab("BOOKS MONTHS AHEAD\nHUNTS DEALS", 0.25, 0.3, "tag", 30, 0), lab("NEEDS THIS FLIGHT\nPAYS MORE", 0.75, 0.3, "red", 30, 1)]),
    "s15": dict(type="illo", set="checkin", people=[guy(0.35, "worker2", "present", "happy", 0.42, 0.62, behind=True), guy(0.15, J, "point", "talk", 0.58, 0.98)],
                labels=[lab("NO CHANGES", 0.78, 0.6, "red", 32, 0), lab("NO REFUNDS", 0.78, 0.72, "red", 32, 1), lab("FEWER PERKS", 0.78, 0.84, "red", 32, 2)]),
    "s16": dict(type="illo", set="boardroom", people=[guy(0.17, J, "point", "talk", 0.66, 0.95, behind=True)],
                board=dict(kind="list", title="THE LOGIC", items=["Airlines don't publish their models", "Nobody outside can show the exact math"])),
    "s17": dict(type="illo", set="servers", people=[guy(0.5, J, "shrug", "happy", 0.56, 0.98)], labels=[lab("NEVER STOPS", 0.5, 0.2, "burst", 44)]),
    "s18": dict(type="illo", set="servers", people=[guy(0.15, J, "point", "surprised", 0.56, 0.98)],
                labels=[lab("ATPCO", 0.56, 0.3, "sign", 70, 2), lab("FARE DATA HUB", 0.56, 0.47, "dark", 30, 2)]),
    "s19": dict(type="illo", set="boardroom", people=[guy(0.17, J, "point", "surprised", 0.66, 0.95, behind=True)],
                board=dict(kind="big", value="17.6 MILLION", sub="fare & rule changes per day (ATPCO)", color=[200, 60, 60])),
    "s20": dict(type="illo", set="whiteboard", people=[guy(0.14, J, "point", "smirk", 0.6, 0.98)],
                board=dict(kind="boxes", title="CLOSE ONE BOX = NEW PRICE", items=fares(["closed", "closed", "next", "open"]), at=[None, 0, 0, 0])),
    "s21": dict(type="illo", set="gate", people=[guy(0.6, J, "think", "smirk", 0.58, 0.99)], labels=[lab("BEST TIME\nTO BUY?", 0.2, 0.3, "burst", 44, 1)]),
    "s22": dict(type="illo", set="gate", people=[guy(0.14, "fan2", "idle", "surprised", 0.44, 0.93), guy(0.3, "fan", "idle", "surprised", 0.44, 0.93), guy(0.6, J, "shrug", "surprised", 0.58, 0.99)],
                labels=[lab("TICKETS 180\nSEATS 176", 0.84, 0.66, "red", 36, 1)]),
    "s23": dict(type="illo", set="cabin", people=[guy(0.2, "fan2", expr="happy", h=0.48, base=0.95, behind=True), guy(0.68, "fan", expr="happy", h=0.48, base=0.95, behind=True),
                                                   guy(0.9, J, "pointl", "talk", 0.6, 1.0)],
                labels=[lab("NO-SHOW", 0.36, 0.4, "dark", 34, 0), lab("NO-SHOW", 0.52, 0.4, "dark", 34, 0), lab("EXTRA TICKETS\nFILL THEM", 0.44, 0.17, "tag", 32, 1)]),
    "s24": dict(type="illo", set="boardroom", people=[guy(0.17, J, "point", "happy", 0.66, 0.95, behind=True)],
                board=dict(kind="big", value="0.25 per 10,000", sub="passengers bumped involuntarily (US, Q4 2024)", color=[50, 150, 80])),
    "s25": dict(type="illo", set="gate", people=[guy(0.3, "worker2", "present", "happy", 0.5, 0.95), guy(0.6, "fan3", "cheer", "happy", 0.46, 0.95)],
                props=[dict(kind="voucher", x=0.45, y=0.68, at=1, label="VOUCHER")], labels=[lab("ANY VOLUNTEERS?", 0.84, 0.66, "sign", 34, 1)]),
    "s26": dict(type="illo", set="checkin", people=[guy(0.63, "worker", "idle", "worried", 0.42, 0.62, behind=True), guy(0.18, "fan", "shrug", "angry", 0.55, 0.98)],
                labels=[lab("BUMPED, 2+ HOURS LATE", 0.42, 0.88, "dark", 30, 0), lab("4× FARE\nUP TO $2,150", 0.84, 0.66, "burst", 34, 1)]),
    "s27": dict(type="illo", set="apron", people=[guy(0.18, J, "shrug", "smirk", 0.5, 0.99)], labels=[lab("EVERY OVERSOLD\nFLIGHT = A BET", 0.78, 0.18, "sign", 38, 1)]),
    "s28": dict(type="illo", set="office", people=[guy(0.2, J, "think", "smirk", 0.56, 0.96)],
                props=[dict(kind="calendar", x=0.5, y=0.4, s=1.6, month="WEEK", label="TUE?")], labels=[lab("MAGIC DAY?", 0.83, 0.1, "burst", 34, 1)]),
    "s29": dict(type="illo", set="boardroom", people=[guy(0.17, J, "point", "happy", 0.66, 0.95, behind=True)],
                board=dict(kind="bars", title="BOOKING DAY (DOMESTIC, EXPEDIA 2025)", fmt="{}", items=[["MONDAY", 100, [200, 200, 206], "BASE"], ["FRIDAY", 100, [200, 200, 206], "BASE"], ["SUNDAY", 94, [100, 190, 110], "−6%"]], at=[None, None, None]),
                labels=[lab("~6% LESS", 0.8, 0.66, "burst", 34)]),
    "s30": dict(type="illo", set="boardroom", people=[guy(0.17, J, "point", "surprised", 0.66, 0.95, behind=True)],
                board=dict(kind="bars", title="WHEN YOU BOOK (DOMESTIC)", fmt="{}", items=[["LAST MINUTE", 100, [230, 80, 80], "BASE"], ["1–3 MONTHS AHEAD", 75, [100, 190, 110], "−25%"]], at=[None, None]),
                labels=[lab("~25% LESS", 0.8, 0.66, "burst", 34)]),
    "s31": dict(type="illo", set="whiteboard", people=[guy(0.14, J, "point", "happy", 0.6, 0.98)],
                board=dict(kind="boxes", title="BOOK EARLY: CHEAP BOXES STILL OPEN", items=fares(["next", "open", "open", "open"]))),
    "s32": dict(type="illo", set="office", people=[guy(0.18, J, "hold", "happy", 0.56, 0.96, hold="phone")],
                labels=[lab("1. SET A PRICE ALERT", 0.62, 0.2, "sign", 34, 0), lab("2. BOOK 1–3 MONTHS AHEAD", 0.62, 0.36, "sign", 34, 1), lab("3. A JUMP = A BOX CLOSED", 0.62, 0.52, "sign", 34, 2)]),
    "s33": cabin(lab_l="BOUGHT EARLY", lab_r="BOUGHT LATE", at_r=2, juno=guy(0.88, J, "pointl", "smirk", 0.6, 1.0)),
    "s34": dict(type="illo", set="apron", people=[guy(0.18, J, "wave", "happy", 0.5, 0.99)], labels=[lab("SUBSCRIBE\nRUNWAY LOGIC", 0.78, 0.18, "red", 40, 1)]),
}

WB = lambda board, pose="point", expr="happy", **kw: dict(type="illo", set="whiteboard", people=[guy(0.14, J, pose, expr, 0.6, 0.98)], board=board, **kw)
BEATS = {  # scenes with a second beat: new illustrated visual for each beat (same anchor word)
    "s02": [WB(dict(kind="big", value="WHAT'S THE WORST THING\nA BUSINESS CAN SELL?", color=[200, 60, 60]), "think", "smirk")],
    "s03": [WB(dict(kind="list", title="EXAMPLE", items=["Sweater: still sells next week", "Empty seat: $0 once the doors close"], at=[0, 1]), at=["sweater", "moment"])],
    "s07": [WB(dict(kind="big", value="REVENUE\nMANAGEMENT", sub="NOW STANDARD ACROSS AIRLINES", color=[40, 90, 170]))],
    "s16": [WB(dict(kind="list", title="THE LOGIC", items=["Sell cheap early, only as needed", "Keep room for late bookers"], at=[0, 1]), at=["cheap", "room"])],
    "s19": [dict(type="illo", set="servers", people=[guy(0.5, J, "present", "happy", 0.56, 0.98)], labels=[lab("NEW US FARES ARRIVE IN BATCHES", 0.5, 0.14, "sign", 36), lab("SEVERAL TIMES EACH WEEKDAY", 0.5, 0.28, "red", 34, 0)], at=["several"])],
    "s21": [dict(type="illo", set="gate", people=[guy(0.6, J, "think", "smirk", 0.58, 0.99)], labels=[lab("HOLD THAT\nTHOUGHT", 0.2, 0.3, "burst", 44), lab("FIRST: THE STRANGEST PART", 0.36, 0.68, "dark", 30, 0)], at=["strangest"])],
    "s24": [dict(type="illo", set="cabin", people=[guy(x, lk, expr="happy", h=0.48, base=0.95, behind=True) for x, lk in zip((0.2, 0.36, 0.52, 0.68, 0.84), ("fan2", "fan", "fan3", "suit", "kid"))],
                 labels=[lab("≈ 1 IN 40,000", 0.5, 0.24, "burst", 46), lab("OUR MATH · DOT, US Q4 2024", 0.5, 0.1, "dark", 26)])],
    "s31": [WB(dict(kind="boxes", title="WAIT TOO LONG: ONLY PRICEY BOXES LEFT", items=fares(["closed", "closed", "closed", "next"])), expr="worried")],
}

for s in spec["scenes"]:
    v = V[s["id"]]
    old = s["visual"]
    v = dict(v)
    if old.get("at"):
        v["at"] = old["at"]
    v["zoom"] = 1.0
    v.setdefault("cam", {"zoom": 1.06})
    s["visual"] = v
    for b, nv in zip(s.get("beats", []), BEATS.get(s["id"], [])):
        nv = dict(nv, zoom=1.0); nv.setdefault("cam", {"zoom": 1.06})
        b["visual"] = nv
spec.setdefault("sub_fix", {})["re -prices"] = "re-prices"
spec["mascot"] = {"on": False}
spec["callouts"] = False
spec["callouts_numeric"] = False
spec["brand_mark"] = False
P.write_text(json.dumps(spec, indent=1, ensure_ascii=False))
print("ok", len(spec["scenes"]))

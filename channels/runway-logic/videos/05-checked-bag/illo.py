#!/usr/bin/env python3
"""Runway Logic 05 in the illustrated style: same narration/timing, every scene redrawn as an "illo" shot with Juno.
Run: python3 channels/runway-logic/videos/05-checked-bag/illo.py  (rewrites edit.json visuals; narration untouched)"""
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


def hall(labels, juno=True, pose="pointl", expr="talk", extra=None):
    people = [guy(0.88, J, pose, expr, 0.42, 0.99)] if juno else []
    return dict(type="illo", set="baghall", people=people + (extra or []), labels=labels, cam={"zoom": 1.04})


def counter(labels, tag=False, pose="pointl", expr="talk"):
    props = [dict(kind="bagtag", x=0.5, y=0.9, s=1.3)] if tag else [dict(kind="suitcase", x=0.48, y=0.95, s=1.4)]
    return dict(type="illo", set="checkin", people=[guy(0.18, "worker2", "present", "happy", 0.48, 0.95), guy(0.84, J, pose, expr, 0.52, 0.99)], props=props, labels=labels)


def tagshot(labels, pose="pointl", expr="talk"):
    return dict(type="illo", set="studio", props=[dict(kind="bagtag", x=0.4, y=0.92, s=2.4)], people=[guy(0.84, J, pose, expr, 0.56, 0.99)], labels=labels)


def ramp(labels, pose="point", expr="happy"):
    props = [dict(kind="bag", x=0.56 + i * 0.07, y=0.86, s=1.0, color=c) for i, c in enumerate([[60, 110, 190], [220, 70, 70], [60, 160, 90]])]
    return dict(type="illo", set="apron", people=[guy(0.12, J, pose, expr, 0.5, 0.99), guy(0.36, "worker", "hold", "happy", 0.42, 0.99, hold="suitcase")], props=props, labels=labels)


V = {
    "h1": counter([lab("45 MINUTES LATER…", 0.5, 0.48, "sign", 36), lab("…IN THE RIGHT PLANE. USUALLY.", 0.5, 0.6, "tag", 30)]),
    "h2": wb(dict(kind="big", value="~140,000", sub="BAGS MISHANDLED BY US AIRLINES · SEPTEMBER 2026", color=RED_), expr="surprised"),
    "h3": hall([lab("WHAT HAPPENS DOWN HERE?", 0.4, 0.08 + 0.02, "sign", 34), lab("WHY THE WRONG CITY?", 0.4, 0.88, "red", 32, 2)]),
    "h4": counter([lab("FOLLOW ONE BAG", 0.5, 0.48, "dark", 36)], pose="wave", expr="happy"),
    "s01": tagshot([lab("THE STICKER", 0.12, 0.2, "tag", 36, 0), lab("YOUR BAG'S PASSPORT", 0.14, 0.62, "burst", 30, 1)]),
    "s02": tagshot([lab("BARCODE", 0.13, 0.5, "tag", 32, 0, arrow=[0.3, 0.6]), lab("10-DIGIT NUMBER →\nNAME · FLIGHTS · FINAL AIRPORT", 0.66, 0.16, "sign", 26, 1)]),
    "s04": wb(dict(kind="list", title="TRACK AT LEAST 4 POINTS (INDUSTRY RULE, 2018)", items=["Check-in", "Loading", "Transfer", "Arrival"], at=[None, 1, 2, 3]), pose="present"),
    "s03": tagshot([lab("BIG LETTERS: FOR PEOPLE", 0.66, 0.16, "tag", 28), lab("BARCODE: FOR MACHINES", 0.66, 0.3, "sign", 28, 1)]),
    "s05": hall([lab("BEHIND THE WALL: THE BELT MAZE", 0.4, 0.1, "sign", 32, 0)]),
    "s06": hall([lab("SECURITY SCAN", 0.48, 0.09, "dark", 30), lab("TSA: ~1.3 MILLION\nCHECKED BAGS A DAY", 0.3, 0.88, "burst", 30)]),
    "s07": hall([lab("FLAGGED? OPENED BY HAND", 0.4, 0.1, "red", 30, 1), lab("+ A NOTICE INSIDE", 0.4, 0.88, "tag", 30, 2)], extra=[guy(0.7, "suit2", "idle", "normal", 0.4, 0.99)]),
    "s08": hall([lab("THE SORTER READS EVERY TAG", 0.4, 0.1, "sign", 30, 0), lab("→ THE BELT FOR YOUR FLIGHT", 0.4, 0.88, "tag", 30, 1)]),
    "s09": ramp([lab("CARTS → PLANE → BELT LOADER", 0.62, 0.14, "sign", 32, 1)]),
    "s10": wb(dict(kind="list", title="EACH STEP ADDS A SCAN", items=["Check-in: scan", "Loading: scan", "Transfer: scan", "Arrival: scan"]), labels=[lab("EXACTLY WHERE IT IS", 0.6, 0.76, "burst", 30, 1)]),
    "s11": hall([lab("LOST? MOSTLY NOT.", 0.4, 0.1, "sign", 34, 1), lab("THEY GET LATE", 0.4, 0.88, "red", 34, 2)], pose="shrug", expr="smirk"),
    "s12": wb(dict(kind="bars", title="MISHANDLED BAGS WORLDWIDE · 2024", items=[["DELAYED", 74, GOLD, "~3 IN 4"], ["DAMAGED", 18, BLUE_, "18%"], ["LOST / STOLEN", 8, RED_, "8%"]], at=[0, 1, 2])),
    "s13": dict(type="illo", set="apron", people=[guy(0.12, J, "point", "worried", 0.5, 0.99)], props=[dict(kind="bag", x=0.84, y=0.98, s=1.6, color=[220, 70, 70])],
                labels=[lab("THE RISKIEST MOMENT:\nTHE CONNECTION", 0.6, 0.14, "red", 32, 0), lab("< 1 HOUR TO CROSS THE AIRPORT", 0.6, 0.42, "tag", 26)]),
    "s14": dict(type="illo", set="apron", people=[guy(0.12, J, "shrug", "worried", 0.5, 0.99)], props=[dict(kind="bag", x=0.84, y=0.98, s=1.6, color=[220, 70, 70])],
                labels=[lab("FIRST FLIGHT LATE…", 0.6, 0.14, "tag", 32), lab("SECOND PLANE LEAVES WITHOUT IT", 0.6, 0.42, "red", 28, 1)]),
    "s15": wb(dict(kind="big", value="39%", sub="OF MISHANDLED BAGS INVOLVED A TRANSFER · WORLDWIDE 2025", color=RED_)),
    "s16": wb(dict(kind="list", title="THE OTHER USUAL SUSPECTS", items=["A tag the scanner can't read", "Checked in too late", "Never loaded"], at=[None, 1, 2]), pose="present"),
    "s17": wb(dict(kind="big", value="~1 IN 250", sub="US BAGS MISHANDLED · SEPTEMBER 2026 (ABOUT 4 PER 1,000)", color=GREEN), expr="happy"),
    "s18": wb(dict(kind="big", value="−23%", sub="WORLDWIDE MISHANDLING RATE · 2025", color=GREEN, at=[1])),
    "s19": wb(dict(kind="big", value="~$6 BILLION", sub="WHAT MISHANDLED BAGS COST AIRLINES A YEAR · WORLDWIDE", color=BLUE_)),
    "s20": counter([lab("YOUR RIGHTS (US, SINCE LATE 2024)", 0.5, 0.48, "dark", 30), lab("BADLY DELAYED → BAG FEE BACK", 0.5, 0.6, "burst", 30, 1)]),
    "s21": wb(dict(kind="list", title="\"BADLY DELAYED\" MEANS NOT DELIVERED WITHIN…", items=["12 hours (domestic)", "15 or 30 hours (international, by flight length)"], at=[None, 1])),
    "s22": counter([lab("THE CATCH: REPORT IT", 0.5, 0.48, "red", 34, 1), lab("BEFORE YOU LEAVE THE AIRPORT", 0.5, 0.6, "tag", 30, 2)]),
    "s23": wb(dict(kind="list", title="BEFORE YOU FLY", items=["Peel off old tags", "Photo of your bag + tag receipt"], at=[0, 1]), pose="present"),
    "s24": wb(dict(kind="list", title="BEFORE YOU FLY", items=["Peel off old tags", "Photo of your bag + tag receipt", "Name & phone INSIDE the bag", "Tight connection? Carry on"], at=[None, None, 0, 1]), pose="present"),
    "s25": hall([lab("A STICKER · A MAZE · A CLOCK", 0.4, 0.1, "sign", 34)], pose="wave", expr="happy"),
    "s26": dict(type="illo", set="apron", people=[guy(0.16, J, "wave", "happy", 0.5, 0.99)], labels=[lab("SUBSCRIBE\nRUNWAY LOGIC", 0.6, 0.16, "red", 40)]),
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

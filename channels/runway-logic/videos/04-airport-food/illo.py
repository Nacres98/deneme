#!/usr/bin/env python3
"""Runway Logic 04 in the illustrated style: same narration/timing, every scene redrawn as an "illo" shot with Juno.
Run: python3 channels/runway-logic/videos/04-airport-food/illo.py  (rewrites edit.json visuals; narration untouched)"""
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


def security(labels, people=None, props=None):
    return dict(type="illo", set="security", people=people if people is not None else [guy(0.86, J, "pointl", "talk", 0.56, 0.99)], labels=labels, props=props or [])


def food(labels, juno_pose="pointl", juno_expr="talk", worker=True, props=None):
    people = [guy(0.86, J, juno_pose, juno_expr, 0.56, 0.99)]
    if worker:
        people.insert(0, guy(0.5, "worker2", "present", "happy", 0.42, 0.66, behind=True))
    return dict(type="illo", set="airfood", people=people, labels=labels, props=props if props is not None else [dict(kind="sandwich", x=0.3, y=0.52, s=1.8)])


V = {
    "h1": security([lab("BEFORE SECURITY: $8", 0.2, 0.26, "tag", 34, 0, color=[200, 245, 200]), lab("AFTER: $14", 0.8, 0.4, "tag", 40, 1, color=[255, 210, 200]),
                    lab("EXAMPLE", 0.2, 0.36, "dark", 22, 0)],
                   people=[guy(0.55, "fan", "hold", "surprised", 0.44, 0.97)], props=[dict(kind="sandwich", x=0.2, y=0.5, s=1.1)]),
    "h2": security([lab("ONE SHORT WALK", 0.55, 0.32, "burst", 40, 2)], people=[guy(0.55, "fan", "idle", "happy", 0.44, 0.97), guy(0.86, J, "pointl", "smirk", 0.56, 0.99)]),
    "h3": food([lab("NOT AN ACCIDENT:\nIT'S HOW AIRPORTS WORK", 0.36, 0.78, "sign", 32, 1)]),
    "h4": food([lab("FOLLOW YOUR SANDWICH", 0.36, 0.78, "dark", 34)], juno_pose="wave", juno_expr="happy"),
    "s01": security([lab("EVERYTHING IT SELLS LIVES\nBEHIND THE CHECKPOINT TOO", 0.5, 0.82, "sign", 30, 1)]),
    "s02": security([lab("EVERY DELIVERY GETS SCREENED", 0.42, 0.82, "sign", 32, 0), lab("OFTEN AT NIGHT", 0.8, 0.4, "dark", 30, 1)],
                    people=[guy(0.86, "worker", "hold", "normal", 0.5, 0.99, hold="box")], props=[dict(kind="box", x=0.2, y=0.5, s=1.0, label="")]),
    "s03": food([lab("LITTLE STORAGE BEHIND SECURITY", 0.36, 0.78, "sign", 30, 0), lab("SMALL, FREQUENT DELIVERIES", 0.36, 0.9, "tag", 28, 1)],
                props=[dict(kind="box", x=0.22, y=0.52, s=1.3, label=""), dict(kind="box", x=0.36, y=0.52, s=1.3, label="")]),
    "s04": food([lab("SPECIAL BADGE", 0.36, 0.78, "tag", 34, 0), lab("FINGERPRINT BACKGROUND CHECK", 0.36, 0.9, "red", 28, 1)]),
    "s05": food([lab("JFK · LGA · EWR, 2026", 0.36, 0.78, "dark", 28), lab("AIRPORT MINIMUM WAGE: $21.25/HR", 0.36, 0.9, "tag", 28, 0)]),
    "s05b": security([lab("CAN'T WALK TO THE NEXT BLOCK", 0.42, 0.82, "sign", 30, 1), lab("A CAPTIVE MARKET", 0.3, 0.26, "red", 32, 2)],
                     people=[guy(0.86, J, "shrug", "smirk", 0.56, 0.99)]),
    "s06": dict(type="illo", set="boardroom", people=[guy(0.16, J, "point", "talk", 0.62, 0.95)],
                board=dict(kind="split", title="EVERY $1 OF SALES · EXAMPLE", parts=[["TO THE AIRPORT", 14, BLUE_], ["TO THE RESTAURANT", 86, GOLD]], at=[0, 0]),
                labels=[lab("OFTEN ~10–18%", 0.65, 0.66, "burst", 32, 0)]),
    "s07": wb(dict(kind="list", title="THE AIRPORT COLLECTS WHICHEVER IS BIGGER", items=["A slice of every sale", "A minimum yearly payment"], at=[None, 1]),
              labels=[lab("WHICHEVER IS BIGGER", 0.6, 0.76, "burst", 30, 2)]),
    "s07b": dict(type="illo", set="boardroom", people=[guy(0.16, "suit", "point", "talk", 0.62, 0.95)],
                 board=dict(kind="list", title="WINNING A SPOT", items=["Competitive bids", "Contracts that run for years"], at=[None, 1])),
    "s08": food([lab("IS YOUR SANDWICH PAYING\nFOR THE WHOLE AIRPORT?", 0.36, 0.78, "sign", 30), lab("NOT REALLY", 0.36, 0.62, "red", 36)], juno_pose="shrug", juno_expr="smirk"),
    "s09": wb(dict(kind="big", value="$13 BILLION", sub="US AIRPORTS' NON-AIRLINE REVENUE · 2023", color=BLUE_)),
    "s10": wb(dict(kind="bars", title="WHERE THAT $13B CAME FROM (2023)", items=[["PARKING & GROUND", 46, BLUE_, "~46%"], ["FOOD & DRINK", 7, GOLD, "~7%"]], at=[None, 2])),
    "s11": wb(dict(kind="list", title="WHY YOUR SANDWICH COSTS MORE", items=["The restaurant is expensive to run", "The building takes a cut of every sale"], at=[1, 2]), pose="present"),
    "s12": food([lab("A RULE MOST TRAVELERS\nNEVER HEAR ABOUT", 0.36, 0.78, "sign", 30), lab("STREET PRICING", 0.36, 0.62, "burst", 36)]),
    "s13": wb(dict(kind="bars", title="STREET PRICING · EXAMPLE", items=[["IN TOWN", 10, GREY, "$10.00"], ["+15% MARKUP CAP", 11.5, GREEN, "$11.50 MAX"]], at=[None, 2])),
    "s14": wb(dict(kind="big", value="3 IN 4", sub="AIRPORTS USE STREET PRICING + A MARKUP · 2025 INDUSTRY SURVEY", color=GREEN)),
    "s15": wb(dict(kind="bars", title="ALLOWED MARKUP OVER STREET PRICE", items=[["ATLANTA", 15, BLUE_, "+15%"], ["DETROIT", 15, BLUE_, "+15%"], ["SAN FRANCISCO", 10, GOLD, "+10%"], ["PORTLAND", 0.4, GREEN, "0%"], ["PITTSBURGH", 0.4, GREEN, "0%"]],
                   at=[0, 0, 1, 2, 2])),
    "s16": food([lab("LAGUARDIA, 2021", 0.36, 0.78, "dark", 28), lab("$27 FOR ONE BEER", 0.36, 0.62, "burst", 38)], worker=False, props=[], juno_expr="shock"),
    "s17": wb(dict(kind="list", title="WHAT HAPPENED NEXT", items=["25 customers got refunds", "Port Authority: report prices that look wrong"], at=[None, 2])),
    "s18": food([lab("PRICE LOOKS WILD? ASK.", 0.36, 0.78, "sign", 32, 0), lab("MOST BIG AIRPORTS PUBLISH\nA RULE + A WAY TO COMPLAIN", 0.36, 0.62, "tag", 26, 1)], juno_pose="pointl", juno_expr="happy"),
    "s19": security([lab("EMPTY BOTTLE: ALLOWED", 0.24, 0.26, "tag", 32, 0), lab("FOUNTAIN ON THE OTHER SIDE: FREE", 0.5, 0.82, "sign", 30, 1)],
                    people=[guy(0.86, J, "hold", "happy", 0.56, 0.99, hold="phone")], props=[dict(kind="bottle", x=0.24, y=0.5, s=1.2)]),
    "s20": security([lab("SOLID FOOD: ALLOWED", 0.24, 0.26, "tag", 32, 0), lab("LIQUIDS: 3-1-1 RULE", 0.5, 0.82, "red", 32, 1)],
                    props=[dict(kind="sandwich", x=0.24, y=0.5, s=1.1)]),
    "s21": wb(dict(kind="list", title="NOT RANDOM: A SYSTEM", items=["Security", "Rent", "Rules you can check"])),
    "s22": dict(type="illo", set="apron", people=[guy(0.16, J, "wave", "happy", 0.5, 0.99)], labels=[lab("SUBSCRIBE\nRUNWAY LOGIC", 0.6, 0.16, "red", 40)]),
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

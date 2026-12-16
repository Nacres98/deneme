#!/usr/bin/env python3
"""Behind The Price 03 in the illustrated style: same narration/timing, every scene redrawn as an "illo" shot with Max.
Run: python3 channels/behind-the-price/videos/03-gas-prices/illo.py  (rewrites edit.json visuals; narration untouched)"""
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


def station(labels, max_pose="pointl", max_expr="talk", driver_expr="worried", driver=True):
    people = [guy(0.84, M, max_pose, max_expr, 0.52, 0.98)]
    if driver:
        people.append(guy(0.56, "fan2", "idle", driver_expr, 0.46, 0.97))
    return dict(type="illo", set="station", people=people, labels=labels)


def strait(labels, ships=None, juno=False, **kw):
    ships = ships if ships is not None else [dict(kind="tankertop", x=x, y=0.5 + dy, s=2.2) for x, dy in ((0.12, 0.0), (0.3, 0.04), (0.72, -0.02), (0.9, 0.03))]
    return dict(type="illo", set="strait", props=ships, labels=labels, cam={"zoom": 1.03}, **kw)


def ocean(labels, n=2):
    props = [dict(kind="tanker", x=0.3, y=0.76, s=2.4, label="CRUDE"), dict(kind="tanker", x=0.78, y=0.9, s=1.8)][:n]
    return dict(type="illo", set="ocean", props=props, labels=labels, cam={"zoom": 1.04})


V = {
    "h1": station([lab("REGULAR · FEBRUARY", 0.3, 0.3, "dark", 30), lab("$2.98", 0.3, 0.44, "tag", 56, 0, color=[200, 245, 200])], driver_expr="happy"),
    "h2": station([lab("REGULAR · MAY", 0.3, 0.3, "dark", 30), lab("$4.56", 0.3, 0.44, "tag", 56, 1, color=[255, 210, 200]), lab("+50% IN ~3 MONTHS", 0.62, 0.24, "burst", 34, 1)], driver_expr="shock"),
    "h3": ocean([lab("THE US PUMPS MORE CRUDE\nTHAN ANY COUNTRY IN HISTORY", 0.5, 0.22, "sign", 34, 0)]),
    "h4": station([lab("A WAR FAR AWAY…", 0.3, 0.3, "red", 34), lab("OIL FELL. WHY DID\nGAS TAKE SO LONG?", 0.62, 0.24, "sign", 30, 1)], max_pose="think", max_expr="worried", driver_expr="angry"),
    "h5": station([lab("FOLLOW THE GALLON", 0.3, 0.3, "dark", 36)], max_pose="wave", max_expr="happy", driver=False),
    "s02": wb(dict(kind="list", title="ONE GALLON = FOUR BILLS", items=["Crude oil", "Refining", "Shipping & the station", "Taxes"]), pose="present"),
    "s03": dict(type="illo", set="boardroom", people=[guy(0.16, M, "point", "talk", 0.62, 0.95)],
                board=dict(kind="split", title="EVERY $1 AT THE PUMP · 2025", parts=[["CRUDE OIL", 51, [60, 60, 70]], ["EVERYTHING ELSE", 49, GOLD]])),
    "s04": dict(type="illo", set="boardroom", people=[guy(0.16, M, "point", "talk", 0.62, 0.95)],
                board=dict(kind="bars", title="EVERY $1 AT THE PUMP · 2025", items=[["CRUDE", 51, [60, 60, 70], "51¢"], ["REFINING", 14, BLUE_, "14¢"], ["SHIP & SELL", 18, GOLD, "18¢"]], at=[None, 1, 2])),
    "s05": dict(type="illo", set="boardroom", people=[guy(0.16, M, "point", "talk", 0.62, 0.95)],
                board=dict(kind="bars", title="EVERY $1 AT THE PUMP · 2025", items=[["CRUDE", 51, [60, 60, 70], "51¢"], ["REFINING", 14, BLUE_, "14¢"], ["SHIP & SELL", 18, GOLD, "18¢"], ["TAXES", 17, RED_, "17¢"]], at=[None, None, None, 3]),
                labels=[lab("FEDERAL TAX: 18.4¢/GAL\nUNCHANGED SINCE 1993", 0.65, 0.66, "sign", 28, 4)]),
    "s06": dict(type="illo", set="boardroom", people=[guy(0.16, M, "point", "smirk", 0.62, 0.95)],
                board=dict(kind="split", title="WHEN GAS JUMPS, LOOK HERE FIRST", parts=[["THE OIL", 51, [60, 60, 70]], ["THE REST", 49, GREY]]),
                labels=[lab("THE BIGGEST SLICE", 0.65, 0.66, "burst", 32, 4)]),
    "s07": strait([lab("A STRIP OF WATER\nMOST AMERICANS NEVER HEARD OF", 0.5, 0.86, "sign", 30, 0)]),
    "s08": strait([lab("THE STRAIT OF HORMUZ", 0.5, 0.06 + 0.02, "dark", 36), lab("~21 MILES WIDE", 0.5, 0.68, "burst", 34, 0)]),
    "s09": strait([lab("~20 MILLION BARRELS A DAY (2024)", 0.5, 0.86, "sign", 32, 0), lab("≈ 1 IN 5 OF THE WORLD'S BARRELS", 0.5, 0.94 - 0.0, "tag", 26, 1)]),
    "s10": strait([lab("2026: A DANGER ZONE", 0.5, 0.86, "red", 36, 0), lab("TANKER TRAFFIC COLLAPSES", 0.66, 0.48, "dark", 28, 0)],
                  ships=[dict(kind="tankertop", x=0.1, y=0.5, s=2.2)]),
    "s11": wb(dict(kind="big", value="LARGEST SUPPLY\nDISRUPTION", sub="IN THE HISTORY OF OIL MARKETS · INTERNATIONAL ENERGY AGENCY", color=RED_, at=[1]), expr="shock"),
    "s12": wb(dict(kind="bars", title="CRUDE OIL, $ PER BARREL · 2026", items=[["JANUARY", 60, GREY, "~$60"], ["SPRING", 100, RED_, "$100+"]], at=[1, 2])),
    "s13": ocean([lab("TOP PRODUCER…", 0.3, 0.22, "tag", 38), lab("SO WHY DOES A STRAIT\nNEAR IRAN MATTER?", 0.7, 0.22, "red", 32, 1)]),
    "s14": ocean([lab("ONE GIANT WORLD MARKET", 0.5, 0.18, "sign", 38, 0), lab("A TEXAS BARREL CAN SELL ANYWHERE", 0.5, 0.32, "tag", 30)]),
    "s15": dict(type="illo", set="office", people=[guy(0.25, "suit", "point", "talk", 0.55, 0.96), guy(0.5, "suit2", "cheer", "laugh", 0.55, 0.96), guy(0.82, "exec", "hold", "smirk", 0.5, 0.96, hold="money")],
                props=[dict(kind="barrel", x=0.66, y=0.97, s=1.6, label="TEXAS")], labels=[lab("BUYERS BID UP\nEVERY BARREL", 0.48, 0.2, "burst", 36, 0)]),
    "s16": wb(dict(kind="list", title="WHY AMERICANS PAY THE WORLD PRICE", items=["A producer won't sell at home for less…", "…than a buyer overseas will pay"], at=[0, 1]), pose="present"),
    "s17": strait([lab("BY FALL: SHIPS MOVING AGAIN", 0.5, 0.86, "sign", 34, 0)]),
    "s18": station([lab("OCTOBER 1", 0.3, 0.3, "dark", 30), lab("$4.41", 0.3, 0.44, "tag", 56, 1, color=[255, 230, 180]), lab("DOWN… SLOWLY", 0.62, 0.24, "sign", 34, 0)], driver_expr="angry"),
    "s19": wb(dict(kind="list", title="ROCKETS AND FEATHERS", items=["Up like a rocket", "Down like a feather"], at=[None, 1])),
    "s20": wb(dict(kind="big", value="4× FASTER", sub="PUMP PRICES RISE MORE THAN 4× AS FAST AS THEY FALL · FTC STUDY", color=RED_, at=[1])),
    "s21": station([lab("PRICES UP: DRIVERS HUNT\nFOR THE CHEAPEST STATION", 0.3, 0.3, "tag", 26), lab("PRICES DOWN: THEY STOP\nSHOPPING AROUND", 0.62, 0.24, "red", 26, 0)], driver_expr="normal"),
    "s22": wb(dict(kind="big", value="~6 MONTHS", sub="TO SETTLE BACK AFTER AN OIL PRICE DROP · ST. LOUIS FED MODEL", color=BLUE_, at=[1])),
    "s23": dict(type="illo", set="street", people=[guy(0.18, M, "point", "smirk", 0.52, 0.98)], labels=[lab("GAS IS ONLY\nTHE BEGINNING", 0.62, 0.3, "burst", 40, 0)]),
    "s24": dict(type="illo", set="street", props=[dict(kind="truck", x=0.6, y=0.95, s=2.0, label="GROCERIES")], people=[guy(0.14, M, "pointl" if False else "point", "talk", 0.52, 0.98)],
                labels=[lab("FUEL JUMPS → SO DOES THE\nCOST OF GETTING FOOD TO THE SHELF", 0.6, 0.18, "sign", 28, 0)]),
    "s25": wb(dict(kind="bars", title="SEPTEMBER VS. A YEAR EARLIER", items=[["GASOLINE", 34, RED_, "+34%"], ["AIRFARES", 22, GOLD, "+22%"], ["HEATING OIL", 74, [150, 60, 60], "+74%"]], at=[0, 1, 2]), expr="surprised"),
    "s26": wb(dict(kind="big", value="INFLATION\nPICKED UP", sub="THIS FALL", color=RED_, at=[0]), expr="worried"),
    "s27": station([lab("EARLY DECEMBER", 0.3, 0.3, "dark", 30), lab("~$3.50", 0.3, 0.44, "tag", 56, 0, color=[255, 230, 180]), lab("LAST DECEMBER: UNDER $3", 0.62, 0.24, "tag", 28, 1)], driver_expr="normal"),
    "s28": strait([lab("STILL NOT CALM", 0.5, 0.86, "red", 38, 0), lab("PRICES CAN JUMP AGAIN", 0.66, 0.48, "dark", 28)], ships=[dict(kind="tankertop", x=0.2, y=0.5, s=2.2), dict(kind="tankertop", x=0.8, y=0.52, s=2.2)]),
    "s29": station([lab("YOU'RE PAYING FOR A\nSHORTCUT 21 MILES WIDE", 0.36, 0.3, "burst", 30, 5)], max_pose="pointl", max_expr="smirk", driver_expr="happy"),
    "s30": station([lab("SUBSCRIBE\nBEHIND THE PRICE", 0.3, 0.32, "red", 36)], max_pose="wave", max_expr="happy", driver=False),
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

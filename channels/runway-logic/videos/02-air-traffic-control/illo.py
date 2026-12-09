#!/usr/bin/env python3
"""Runway Logic 02 in the illustrated style: same narration/timing, every scene redrawn as an "illo" shot with Juno.
Run: python3 channels/runway-logic/videos/02-air-traffic-control/illo.py  (rewrites edit.json visuals; narration untouched)"""
import json
import math
import random
from pathlib import Path

P = Path(__file__).with_name("edit.json")
spec = json.loads(P.read_text())

J = "juno"
GREY, GREEN, RED_, BLUE_, GOLD = [196, 196, 204], [100, 190, 110], [230, 80, 80], [70, 120, 200], [240, 180, 60]


def guy(x, look, pose="idle", expr="happy", h=0.5, base=0.97, **kw):
    return dict(x=x, look=look, pose=pose, expr=expr, h=h, base=base, **kw)


def lab(text, x, y, style="tag", size=40, at=None, **kw):
    return dict(text=text, x=x, y=y, style=style, size=size, at=at, **kw)


def jet(x, y, s=1.0, flip=False, at=None):
    d = dict(kind="jet", x=x, y=y, s=s)
    if flip:
        d["flip"] = True
    if at is not None:
        d["at"] = at
    return d


def bubble(x, y, r=0.12, at=None, color=None):
    d = dict(kind="bubble", x=x, y=y, r=r)
    if at is not None:
        d["at"] = at
    if color:
        d["color"] = color
    return d


def floors(ys, names=None):
    return [dict(kind="dash", x=0.5, y=y, w=1.0, text=(names[i] if names else "")) for i, y in enumerate(ys)]


def blips(n=11, seed=4, tags=False):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a = rnd.random() * 2 * math.pi; r = 0.04 + rnd.random() * 0.2
        x = 0.62 + math.cos(a) * r * 1080 / 1920; y = 0.34 + math.sin(a) * r + 0.012
        d = dict(kind="blip", x=round(x, 3), y=round(y, 3), s=0.9)
        if tags and i % 3 == 0:
            d["text"] = ["UA21", "DL40", "AA9", "WN77"][i // 3 % 4]
        out.append(d)
    return out


def radar(people=None, labels=None, n=11, tags=False):
    return dict(type="illo", set="radar", props=blips(n, tags=tags), people=people or [guy(0.14, J, "point", "happy", 0.6, 0.98)], labels=labels or [])


def wb(board, pose="point", expr="happy", labels=None, **kw):
    v = dict(type="illo", set="whiteboard", people=[guy(0.14, J, pose, expr, 0.6, 0.98)], board=board, **kw)
    if labels:
        v["labels"] = labels
    return v


def sky(props, labels=None, setname="sky", **kw):
    return dict(type="illo", set=setname, props=props, labels=labels or [], cam={"zoom": 1.04}, **kw)


FL = [0.28, 0.5, 0.72]
FLN = ["36,000 FT", "35,000 FT", "34,000 FT"]
CONSOLE = [guy(0.42, "atc", "idle", "talk", 0.36, 0.86, behind=True), guy(0.82, "atc2", "idle", "normal", 0.36, 0.86, behind=True)]

V = {
    "h1": radar(labels=[lab("~5,500 PLANES\nOVER THE US RIGHT NOW", 0.62, 0.72, "sign", 34)], n=16),
    "h2": sky([jet(0.3, 0.45, 1.1), jet(0.72, 0.7, 1.0, flip=True)],
              [lab("NO LANES", 0.2, 0.2, "red", 40, 0), lab("NO TRAFFIC LIGHTS", 0.5, 0.2, "red", 40, 1), lab("NO BRAKES", 0.8, 0.2, "red", 40, 2)]),
    "h3": wb(dict(kind="big", value="44,000+", sub="FLIGHTS ON AN AVERAGE DAY · FAA", color=BLUE_), expr="surprised"),
    "h4": wb(dict(kind="list", title="THE INVISIBLE SYSTEM", items=["Lanes you can't see", "A bubble around every plane", "A relay between control rooms"], at=[0, 1, 2])),
    "h5": dict(type="illo", set="tower", people=[guy(0.16, J, "wave", "happy", 0.56, 0.99)] + [guy(0.62, "atc", "idle", "happy", 0.36, 0.82, behind=True)],
               labels=[lab("HOW IT ACTUALLY WORKS", 0.6, 0.18, "dark", 36)]),
    "s02": sky(floors([0.22, 0.4, 0.58, 0.76], ["FLOOR 4", "FLOOR 3", "FLOOR 2", "FLOOR 1"]) + [jet(0.6, 0.4, 0.8), jet(0.3, 0.76, 0.8)],
               [lab("THE SKY = A STACK OF FLOORS", 0.5, 0.1, "sign", 38)]),
    "s03": sky(floors(FL, FLN) + [jet(0.35, FL[0], 0.9), jet(0.7, FL[1], 0.9)],
               [lab("≥ 1,000 FT APART", 0.5, 0.88, "burst", 40, 0)]),
    "s04": sky(floors(FL, FLN) + [jet(0.35, FL[0], 0.9), jet(0.65, FL[1], 0.9, flip=True)],
               [lab("OPPOSITE DIRECTION = DIFFERENT FLOOR", 0.5, 0.88, "sign", 34, 1)]),
    "s05": sky([jet(0.5, 0.6, 1.2), bubble(0.5, 0.52, 0.3, at=0)], [lab("AN INVISIBLE BUBBLE", 0.5, 0.12, "sign", 40, 0)]),
    "s06": sky([bubble(0.27, 0.56, 0.2), jet(0.27, 0.62, 0.8), jet(0.73, 0.62, 0.8, flip=True), bubble(0.73, 0.56, 0.3, color=[60, 110, 220], at=1)],
               [lab("NEAR AIRPORTS ≈ 3 MILES", 0.27, 0.16, "tag", 34), lab("AT CRUISE ≈ 5 MILES", 0.73, 0.16, "tag", 34, 1)]),
    "s07": sky([bubble(0.28, 0.54, 0.2), bubble(0.72, 0.54, 0.2), jet(0.28, 0.6, 0.8), jet(0.72, 0.6, 0.8, flip=True)],
               [lab("NEVER LET TWO\nBUBBLES TOUCH", 0.5, 0.18, "burst", 40, 0)]),
    "s08": dict(type="illo", set="radar", props=blips(9), people=[guy(0.14, J, "point", "happy", 0.6, 0.98)] + CONSOLE,
                labels=[lab("PASSED ALONG\nLIKE A BATON", 0.62, 0.72, "sign", 34)]),
    "s09": dict(type="illo", set="apron", props=[dict(kind="tower", x=0.84, y=0.6, s=1.2)], people=[guy(0.16, J, "pointl" if False else "point", "happy", 0.5, 0.99)],
                labels=[lab("1. THE TOWER", 0.42, 0.1, "dark", 38), lab("527 FAA TOWERS", 0.8, 0.1, "burst", 36, 0)]),
    "s10": dict(type="illo", set="radar", props=blips(12, 7), people=[guy(0.14, J, "point", "talk", 0.6, 0.98)] + CONSOLE,
                labels=[lab("2. APPROACH & DEPARTURE", 0.62, 0.72, "sign", 32)]),
    "s11": wb(dict(kind="big", value="21 CENTERS", sub="3. AT CRUISE: BIG REGIONAL CENTERS, EACH SLICED INTO SECTORS", color=BLUE_)),
    "s12": dict(type="illo", set="radar", props=blips(8), people=[guy(0.14, J, "point", "happy", 0.6, 0.98)] + CONSOLE,
                labels=[lab("\"CONTACT THE NEXT CONTROLLER\nON THIS FREQUENCY\"", 0.62, 0.72, "note", 28, 0), lab("PILOT READS IT BACK", 0.62, 0.9, "tag", 28, 1)]),
    "s13": radar(labels=[lab("A DOZEN+ HANDOFFS\nON ONE FLIGHT", 0.62, 0.72, "sign", 34)], n=14),
    "s14": wb(dict(kind="big", value="1956", sub="IT WASN'T ALWAYS LIKE THIS", color=[130, 90, 60]), pose="think", tint="sepia"),
    "s15": wb(dict(kind="list", title="JUNE 30, 1956", items=["Two airliners leave Los Angeles", "Minutes apart"]), tint="sepia"),
    "s16": wb(dict(kind="list", title="THE SKY IN 1956", items=["Much of it uncontrolled", "Pilots could fly \"off airways\"", "\"See and be seen\""], at=[None, 0, 0]), tint="sepia", pose="present"),
    "s17": wb(dict(kind="big", value="128 LIVES LOST", sub="GRAND CANYON MID-AIR COLLISION · 1956", color=[150, 50, 40], at=[1]), pose="idle", expr="sad", tint="sepia"),
    "s18": wb(dict(kind="list", title="WHAT CHANGED", items=["1958: Congress creates the Federal Aviation Agency", "Today's FAA"], at=[0, 0]), tint="sepia", pose="present"),
    "s19": wb(dict(kind="big", value="RULES FROM\nTHAT DAY", color=[130, 90, 60]), pose="idle", expr="normal"),
    "s20": sky([jet(0.2, 0.3, 0.6), jet(0.45, 0.42, 0.6), jet(0.7, 0.32, 0.6), jet(0.35, 0.6, 0.6), jet(0.62, 0.66, 0.6), jet(0.85, 0.55, 0.6)],
               [lab("TOO MANY PLANES AT ONCE?", 0.5, 0.86, "red", 38)]),
    "s21": sky([dict(kind="track", x=0.5, y=0.5, w=0.6, h=0.32), jet(0.45, 0.37, 0.7)], [lab("A HOLDING PATTERN", 0.5, 0.12, "sign", 40, 0), lab("RACETRACK IN THE SKY", 0.5, 0.86, "tag", 34)]),
    "s22": sky([dict(kind="track", x=0.5, y=0.5, w=0.6, h=0.32), jet(0.45, 0.37, 0.7)], [lab("EACH STRAIGHT LEG ≈ 1 MIN", 0.5, 0.86, "burst", 36, 0), lab("LOWER DOWN", 0.5, 0.12, "dark", 32)]),
    "s23": sky([dict(kind="track", x=0.5, y=y, w=0.5, h=0.14) for y in (0.22, 0.44, 0.66)] + [jet(0.45, 0.17, 0.5), jet(0.55, 0.39, 0.5, flip=True), jet(0.45, 0.61, 0.5)],
               [lab("+1,000 FT", 0.88, 0.33, "tag", 30, 0), lab("+1,000 FT", 0.88, 0.55, "tag", 30, 0), lab("FIRST OUT: THE BOTTOM ONE", 0.5, 0.87, "sign", 32, 1)]),
    "s24": dict(type="illo", set="gate", people=[guy(0.86, J, "pointl", "smirk", 0.56, 0.99)],
                labels=[lab("WAIT AT THE GATE\n= NO FUEL BURNED IN THE AIR", 0.36, 0.68, "sign", 30)]),
    "b1": wb(dict(kind="big", value="17 MILLION+", sub="FLIGHTS IN 2025 · FAA'S BUSIEST YEAR IN 15+ YEARS", color=BLUE_, at=[1])),
    "b2": wb(dict(kind="big", value="56,676", sub="FLIGHTS ON THURSDAY, JULY 17, 2025 · BUSIEST DAY", color=RED_, at=[1]), expr="surprised"),
    "b3": wb(dict(kind="bars", title="FLIGHTS IN ONE DAY", items=[["AVERAGE DAY", 44000, GREY, "~44,000"], ["JULY 17, 2025", 56676, RED_, "56,676"]], at=[None, None]),
             labels=[lab("~30% MORE", 0.62, 0.76, "burst", 34)]),
    "b4": sky([dict(kind="storm", x=0.5, y=0.55, s=1.6), jet(0.18, 0.4, 0.6), jet(0.84, 0.72, 0.6, flip=True)],
              [lab("SUMMER THUNDERSTORMS\nCLOSE CHUNKS OF SKY", 0.5, 0.86, "red", 32, 0)]),
    "b5": dict(type="illo", set="checkin", people=[guy(0.12 + i * 0.13, lk, "idle", ex, 0.38, 0.95) for i, (lk, ex) in enumerate(
        [("fan", "happy"), ("fan2", "normal"), ("suit", "worried"), ("fan3", "surprised"), ("old", "normal"), ("kid", "happy")])] + [guy(0.9, J, "pointl", "surprised", 0.5, 0.99)],
                labels=[lab("RECORD: 3.13M SCREENED\nSUNDAY AFTER THANKSGIVING 2025", 0.5, 0.47, "burst", 30, 0)]),
    "c1": dict(type="illo", set="radar", props=blips(14), people=CONSOLE + [guy(0.14, J, "think", "happy", 0.6, 0.98)],
               labels=[lab("WHO'S WATCHING?", 0.62, 0.72, "sign", 38)]),
    "c2": wb(dict(kind="bars", title="FAA CERTIFIED CONTROLLERS · SPRING 2026", items=[["ON THE JOB", 11000, BLUE_, "~11,000"], ["FAA'S OWN TARGET", 12500, GREEN, "12,500+"]], at=[0, 1])),
    "c3": wb(dict(kind="list", title="YEARS TO TRAIN ONE CONTROLLER", items=["Classes", "Simulators", "Supervised work on live traffic"], at=[0, 1, 2]), pose="present"),
    "c4": wb(dict(kind="list", title="WHY THE GAP IS HARD TO CLOSE", items=["Many trainees never finish", "By law, controllers retire at 56"], at=[None, 3]), expr="worried"),
    "c5": wb(dict(kind="big", value="2,000+", sub="TRAINEES HIRED IN 2025 · MOST SINCE 2008", color=GREEN)),
    "c6": dict(type="illo", set="gate", people=[guy(0.86, J, "shrug", "worried", 0.56, 0.99), guy(0.14, "fan2", "idle", "sad", 0.44, 0.93)],
               labels=[lab("SHORT-STAFFED\n= FEWER PLANES LET THROUGH", 0.4, 0.68, "red", 30), lab("DELAYED · SUNNY DAY", 0.4, 0.86, "dark", 28)]),
    "s25": sky([jet(0.5, 0.42, 1.0)], [lab("OVER THE ATLANTIC: NO RADAR", 0.5, 0.12, "red", 38)], setname="ocean"),
    "s26": sky([jet(0.5, 0.42, 1.0)], [lab("POSITION REPORT\n≈ EVERY 14 MIN", 0.5, 0.82, "sign", 36)], setname="ocean"),
    "s27": sky(floors([0.2, 0.32, 0.44], ["TRACK A", "TRACK B", "TRACK C"]) + [jet(0.3, 0.32, 0.6), jet(0.7, 0.44, 0.6)],
               [lab("NEW TRACKS DRAWN EVERY DAY\nAROUND THE WINDS", 0.5, 0.82, "sign", 32)], setname="ocean"),
    "s28": sky([dict(kind="satellite", x=0.78, y=0.2, s=1.4), jet(0.4, 0.46, 0.9)],
               [lab("SINCE 2019: POSITION\n≈ EVERY 8 SECONDS", 0.5, 0.82, "burst", 34, 0)], setname="ocean"),
    "s29": sky([jet(0.28, 0.45, 0.8), jet(0.72, 0.55, 0.8, flip=True)], [lab("PLANES TALK\nTO EACH OTHER", 0.5, 0.82, "sign", 36)]),
    "s30": sky([jet(0.28, 0.45, 0.8), jet(0.72, 0.55, 0.8, flip=True)],
               [lab("TCAS", 0.5, 0.12, "dark", 40), lab("CLIMB! ↑", 0.28, 0.24, "tag", 40, 0, color=[200, 245, 200]), lab("DESCEND! ↓", 0.72, 0.8, "tag", 40, 0, color=[255, 210, 200])]),
    "s31": sky([jet(0.3, 0.45, 0.8), jet(0.72, 0.62, 0.8, flip=True)], [lab("TCAS: REQUIRED ON US AIRLINERS\nSINCE THE EARLY 1990s", 0.5, 0.86, "sign", 32, 0)]),
    "s32": wb(dict(kind="list", title="WHY A BUSY SKY STAYS SAFE", items=["Floors", "Bubbles", "A relay of controllers", "A computer safety net"], at=[0, 1, 2, 3])),
    "s33": sky([jet(0.3, 0.35, 0.7), jet(0.7, 0.55, 0.7, flip=True)],
               [lab("~1,000 FT APART", 0.3, 0.5, "burst", 36, 0), lab("SOMEONE'S WATCHING BOTH", 0.5, 0.86, "dark", 32)]),
    "s34": dict(type="illo", set="apron", props=[dict(kind="tower", x=0.84, y=0.6, s=1.2)], people=[guy(0.16, J, "wave", "happy", 0.5, 0.99)],
                labels=[lab("FOLLOW\nRUNWAY LOGIC", 0.5, 0.16, "red", 40)]),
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
spec.setdefault("sub_fix", {})["tsas"] = "TCAS"
P.write_text(json.dumps(spec, indent=1, ensure_ascii=False))
print("ok", len(spec["scenes"]))

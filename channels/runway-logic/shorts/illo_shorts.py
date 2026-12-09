#!/usr/bin/env python3
"""Runway Logic Shorts in the illustrated style: same narration, every scene redrawn as an "illo" shot with Juno.
Shorts draw the content on a 1280x1080 canvas, so people and labels stay away from the left/right edges.
No real airline liveries or logos. Prices marked EXAMPLE stay example prices.
Run: python3 channels/runway-logic/shorts/illo_shorts.py  (rewrites each Short's edit.json visuals; narration untouched)"""
import json, math, random
from pathlib import Path

HERE = Path(__file__).parent
J = "juno"  # Juno, the channel narrator
GREY, GREEN, RED_, BLUE_, GOLD = [196, 196, 204], [100, 190, 110], [230, 80, 80], [70, 120, 200], [240, 180, 60]
PALE_G, PALE_R = [200, 245, 200], [255, 210, 200]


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


def blips(n=11, seed=4):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a = rnd.random() * 2 * math.pi; r = 0.04 + rnd.random() * 0.2
        out.append(dict(kind="blip", x=round(0.62 + math.cos(a) * r * 1080 / 1280, 3), y=round(0.34 + math.sin(a) * r + 0.012, 3), s=0.9))
    return out


def wb(board, pose="point", expr="happy", labels=None, at=None):
    v = dict(type="illo", set="whiteboard", people=[guy(0.17, J, pose, expr, 0.56, 0.98)], board=board)
    if labels:
        v["labels"] = labels
    if at:
        v["at"] = at
    return v


def sky(props, labels=None, setname="sky", at=None, **kw):
    v = dict(type="illo", set=setname, props=props, labels=labels or [], cam={"zoom": 1.04}, **kw)
    if at:
        v["at"] = at
    return v


def scene(setname, people, labels=None, props=None, at=None, **kw):
    v = dict(type="illo", set=setname, people=people, labels=labels or [], props=props or [], **kw)
    if at:
        v["at"] = at
    return v


FARES = [["Q", "$89"], ["M", "$149"], ["H", "$219"], ["B", "$309"], ["Y", "$412"]]


def boxes(title, states, at=None, labels=None, pose="point", expr="happy", vat=None):
    b = dict(kind="boxes", title=title, items=[[a, p, "", s] for (a, p), s in zip(FARES, states)])
    if at:
        b["at"] = at
    lbs = [lab("EXAMPLE PRICES", 0.6, 0.72, "dark", 24)] + (labels or [])
    return wb(b, pose, expr, lbs, vat)


def days(title, row, marks, at=None, juno=None):
    """A row of calendar pages: row = [(DAY, DATE)], marks = {index: (TEXT, "busy"|"quiet", anchor index or None)}."""
    xs = [0.14 + i * 0.18 for i in range(len(row))]
    props, labels = [], [lab(title, 0.5, 0.1, "sign", 30)]
    for i, (d, n) in enumerate(row):
        mk = marks.get(i)
        props.append(dict(kind="calendar", x=xs[i], y=0.5, s=1.25, month=d, label=n))
        if mk:
            txt, kind, a = mk
            labels.append(lab(txt, xs[i], 0.565 + 0.07 * (i % 2), "red" if kind == "busy" else "tag", 22, a, **({} if kind == "busy" else {"color": PALE_G})))
    people = juno or [guy(0.3, "fan", "hold", "happy", 0.28, 0.98, hold="suitcase"), guy(0.5, J, "point", "talk", 0.3, 0.98), guy(0.72, "fan3", "idle", "happy", 0.28, 0.98)]
    v = dict(type="illo", set="studio", props=props, people=people, labels=labels)
    if at:
        v["at"] = at
    return v


WEEK = [["WED", "23"], ["THU", "24"], ["FRI", "25"], ["SAT", "26"], ["SUN", "27"]]

V = {
    "01-box-closed": {
        "a1": scene("gate", [guy(0.5, "fan", "hold", "shock", 0.52, 0.97, hold="phone")],
                    [lab("MONDAY $89", 0.24, 0.3, "tag", 36), lab("TUESDAY $149", 0.76, 0.3, "red", 38, 0), lab("EXAMPLE PRICES", 0.5, 0.9, "dark", 24)], at=["Tuesday"]),
        "a2": scene("checkin", [guy(0.2, J, "shrug", "surprised", 0.56, 0.98)],
                    [lab("DID THE AIRLINE\nRAISE THE PRICE?", 0.62, 0.62, "sign", 32), lab("USUALLY, NO.", 0.62, 0.84, "burst", 36, 0)], at=["Usually"]),
        "a3": boxes("EVERY FLIGHT, SPLIT INTO FARE BOXES", ["open"] * 5, at=[None, 0, 0, 1, 1], vat=["price", "letter"]),
        "a4": boxes("THE CHEAPEST BOX SELLS OUT", ["closed", "next", "open", "open", "open"], expr="surprised"),
        "a5": wb(dict(kind="big", value="NOT A PRICE HIKE.\nA BOX CLOSED.", color=RED_), expr="smirk"),
        "a6": boxes("BOOK BEFORE THE BOX CLOSES", ["next", "open", "open", "open", "open"], pose="wave",
                    labels=[lab("FULL BREAKDOWN ON THE CHANNEL", 0.6, 0.86, "dark", 24, 0)], vat=["Full"]),
    },
    "02-oversold": {
        "b1": scene("cabin", [guy(0.36, "fan", expr="happy", h=0.5, base=0.95, behind=True), guy(0.52, "fan3", expr="happy", h=0.5, base=0.95, behind=True),
                              guy(0.86, J, "pointl", "smirk", 0.58, 1.0)],
                    [lab("180 SEATS", 0.44, 0.12, "sign", 34), lab("181 TICKETS", 0.44, 0.28, "red", 36, 0), lab("ON PURPOSE.", 0.44, 0.46, "burst", 34, 1),
                     lab("EXAMPLE", 0.44, 0.9, "dark", 22)], at=["sold", "purpose"]),
        "b2": wb(dict(kind="list", title="WHY SELL EXTRA TICKETS?", items=["Some passengers never show up", "An empty seat earns $0"], at=[0, 1]), pose="present",
                 at=["never", "empty"]),
        "b3": wb(dict(kind="big", value="0.25", sub="BUMPED PER 10,000 · Q4 2024 · US AIRLINES · INVOLUNTARY", color=GREEN), expr="surprised"),
        "b4": wb(dict(kind="big", value="≈ 1 IN\n40,000", sub="OUR MATH FROM THE RATE", color=BLUE_), expr="smirk"),
        "b5": scene("checkin", [guy(0.62, "worker", "idle", "worried", 0.42, 0.62, behind=True), guy(0.2, "fan", "shrug", "angry", 0.55, 0.98)],
                    [lab("BUMPED, 2+ HOURS LATE", 0.5, 0.9, "dark", 28, 0), lab("4× ONE-WAY FARE\nUP TO $2,150", 0.76, 0.72, "burst", 30, 1)], at=["against", "four"]),
        "b6": scene("checkin", [guy(0.62, "worker2", "present", "happy", 0.42, 0.62, behind=True), guy(0.2, J, "wave", "happy", 0.56, 0.98)],
                    [lab("OVERSOLD?\nVOLUNTEERS FIRST.", 0.76, 0.72, "sign", 30), lab("FULL BREAKDOWN ON THE CHANNEL", 0.5, 0.9, "dark", 24, 0)], at=["Full"]),
    },
    "03-best-time": {
        "c1": scene("street", [guy(0.2, J, "think", "surprised", 0.56, 0.98)],
                    [lab("TUESDAY?", 0.62, 0.22, "sign", 40), lab("2025 DATA:\nNOT TUESDAY.", 0.62, 0.46, "burst", 32, 0)],
                    props=[dict(kind="calendar", x=0.66, y=0.88, s=1.4, month="WEEK", label="TUE?")], at=["report"]),
        "c2": wb(dict(kind="big", value="SUNDAY: −6%", sub="DOMESTIC · VS. MONDAY OR FRIDAY · EXPEDIA 2025", color=GOLD)),
        "c3": wb(dict(kind="bars", title="WHEN YOU BOOK (DOMESTIC)", items=[["LAST MINUTE", 100, RED_, "BASE"], ["1–3 MONTHS AHEAD", 75, GREEN, "≈ −25%"]], at=[None, 0]),
                 at=["ahead"]),
        "c4": boxes("EARLY: CHEAP BOXES STILL OPEN", ["next", "open", "open", "open", "open"]),
        "c5": boxes("LATE: ONLY THE TOP BOX LEFT", ["closed", "closed", "closed", "closed", "next"], expr="worried"),
        "c6": scene("gate", [guy(0.5, J, "hold", "happy", 0.52, 0.97, hold="phone")],
                    [lab("PRICE ALERT ON", 0.24, 0.3, "tag", 34), lab("1–3 MONTHS OUT", 0.76, 0.3, "burst", 34), lab("FULL BREAKDOWN ON THE CHANNEL", 0.5, 0.9, "dark", 24, 0)],
                    at=["Full"]),
    },
    "04-invisible-bubble": {
        "a1": sky([jet(0.5, 0.6, 1.1), bubble(0.5, 0.52, 0.3, at=0)], [lab("AN INVISIBLE BUBBLE", 0.5, 0.12, "sign", 38, 0)], at=["bubble"]),
        "a2": sky([bubble(0.27, 0.56, 0.18), jet(0.27, 0.62, 0.7), jet(0.73, 0.62, 0.7, flip=True), bubble(0.73, 0.56, 0.27, color=[60, 110, 220], at=0)],
                  [lab("AIRPORT ≈ 3 MI", 0.27, 0.16, "tag", 32), lab("CRUISE ≈ 5 MI", 0.73, 0.16, "tag", 32, 0)], at=["cruising"]),
        "a3": sky(floors([0.3, 0.5, 0.7], ["36,000 FT", "35,000 FT", "34,000 FT"]) + [jet(0.38, 0.3, 0.8), jet(0.66, 0.5, 0.8, flip=True)],
                  [lab("≥ 1,000 FT APART", 0.5, 0.86, "burst", 36, 0), lab("OPPOSITE WAYS = DIFFERENT FLOORS", 0.5, 0.12, "sign", 28, 1), lab("SIMPLIFIED", 0.86, 0.95, "dark", 20)],
                  at=["thousand", "opposite"]),
        "a4": sky([bubble(0.28, 0.54, 0.18), bubble(0.72, 0.54, 0.18), jet(0.28, 0.6, 0.7), jet(0.72, 0.6, 0.7, flip=True)],
                  [lab("NEVER LET TWO\nBUBBLES TOUCH", 0.5, 0.18, "burst", 38, 0)], at=["never"]),
        "a5": scene("radar", [guy(0.17, J, "point", "happy", 0.56, 0.98)], [lab("44,000+ FLIGHTS A DAY (FAA)", 0.6, 0.74, "sign", 30), lab("FOLLOW RUNWAY LOGIC", 0.6, 0.88, "dark", 24)],
                    props=blips(14)),
    },
    "05-crash-created-faa": {
        "a1": sky([jet(0.3, 0.4, 0.7), jet(0.7, 0.62, 0.7, flip=True)], [lab("1956", 0.5, 0.12, "burst", 44), lab("MUCH OF THE SKY:\nNO AIR TRAFFIC CONTROL", 0.5, 0.84, "sign", 28)],
                  tint="sepia"),
        "a2": scene("apron", [guy(0.82, "pilot", "wave", "happy", 0.4, 0.99)], [lab("JUNE 30, 1956 · LOS ANGELES", 0.5, 0.1, "sign", 30), lab("TWO AIRLINERS,\nMINUTES APART", 0.3, 0.48, "tag", 30)],
                    props=[jet(0.36, 0.72, 0.8)], tint="sepia"),
        "a3": sky([jet(0.28, 0.36, 0.7), jet(0.62, 0.58, 0.7)], [lab("OFF THE AIRWAYS", 0.5, 0.12, "sign", 34, 0), lab("PILOTS: LOOK OUT\nFOR EACH OTHER", 0.5, 0.84, "tag", 30)],
                  tint="sepia", at=["airways"]),
        "a4": sky([jet(0.42, 0.48, 0.7), jet(0.6, 0.56, 0.7, flip=True)], [lab("OVER THE GRAND CANYON", 0.5, 0.12, "sign", 32, 0), lab("128 PEOPLE KILLED", 0.5, 0.84, "red", 34, 1)],
                  tint="sepia", at=["collided", "All"]),
        "a5": dict(type="illo", set="boardroom", people=[guy(0.17, J, "point", "talk", 0.6, 0.95)],
                   board=dict(kind="big", value="1958: THE FAA", sub="FEDERAL AVIATION AGENCY · CREATED BY CONGRESS", color=BLUE_, at=[0]),
                   labels=[lab("FOLLOW RUNWAY LOGIC", 0.6, 0.88, "dark", 24)], at=["Congress"]),
    },
    "06-climb-descend": {
        "a1": sky([bubble(0.36, 0.54, 0.18), bubble(0.62, 0.54, 0.18), jet(0.36, 0.6, 0.7), jet(0.62, 0.6, 0.7, flip=True)],
                  [lab("TOO CLOSE?", 0.5, 0.16, "burst", 40)]),
        "a2": scene("radar", [guy(0.17, J, "point", "happy", 0.56, 0.98), guy(0.5, "atc", "idle", "talk", 0.34, 0.86, behind=True)],
                    [lab("LAYER 1: A CONTROLLER", 0.6, 0.84, "sign", 26), lab("LAYER 2: PLANES TALK TO EACH OTHER", 0.6, 0.95, "burst", 22, 0)],
                    props=blips(8), at=["layer"]),
        "a3": sky([jet(0.28, 0.42, 0.7), jet(0.72, 0.6, 0.7, flip=True)],
                  [lab("TCAS", 0.5, 0.12, "dark", 38), lab("CLIMB! ↑", 0.28, 0.24, "tag", 38, 0, color=PALE_G), lab("DESCEND! ↓", 0.72, 0.82, "tag", 38, 0, color=PALE_R)],
                  at=["climb"]),
        "a4": sky([jet(0.28, 0.36, 0.7), jet(0.72, 0.66, 0.7, flip=True)],
                  [lab("COORDINATED:\nNEVER THE SAME WAY", 0.5, 0.14, "sign", 30), lab("CLIMB ↑", 0.28, 0.24, "tag", 36, color=PALE_G), lab("DESCEND ↓", 0.72, 0.84, "tag", 36, color=PALE_R)]),
        "a5": sky([jet(0.3, 0.45, 0.7), jet(0.72, 0.62, 0.7, flip=True)],
                  [lab("REQUIRED ON US AIRLINERS\nSINCE THE EARLY 1990s", 0.5, 0.16, "burst", 28, 0), lab("FOLLOW RUNWAY LOGIC", 0.5, 0.88, "dark", 24)], at=["required"]),
    },
    "07-busiest-christmas-day": {
        "a1": days("CHRISTMAS 2026", WEEK, {2: ("CHRISTMAS", "quiet", 0), 4: ("SUNDAY AFTER", "busy", 1)}, at=["Christmas", "Sunday"]),
        "a2": scene("gate", [guy(0.14 + i * 0.145, lk, "idle", ex, 0.36, 0.97) for i, (lk, ex) in enumerate(
                        [("fan", "worried"), ("fan2", "normal"), ("fan3", "surprised"), (J, "talk"), ("suit", "worried"), ("kid", "happy")])],
                    [lab("SUN, DEC 28", 0.5, 0.1, "sign", 34, 0), lab("2.86M TRAVELERS", 0.5, 0.26, "burst", 36, 1), lab("TSA FORECAST · 2025 HOLIDAY SEASON", 0.5, 0.42, "dark", 22)],
                    at=["Sunday", "million"]),
        "a3": scene("gate", [guy(0.1 + i * 0.1, lk, "idle", "worried" if i % 2 else "normal", 0.32, 0.97) for i, lk in enumerate(
                        ["fan", "fan2", "fan3", "suit", "kid", "fan", "fan3", "suit2", "fan2"])],
                    [lab("EVERYONE HEADS HOME\nTHE SAME WEEKEND", 0.5, 0.18, "burst", 30, 0)], at=["Millions"]),
        "a4": days("CHRISTMAS 2026 · OUR ESTIMATE", WEEK, {2: ("CHRISTMAS", "quiet", 0), 4: ("LIKELY BUSIEST", "busy", 1)}, at=["Friday", "wave"]),
        "a5": days("THE WEEKEND BEFORE", [["FRI", "18"], ["SAT", "19"], ["SUN", "20"], ["MON", "21"], ["TUE", "22"]], {0: ("BUSY", "busy", 1), 2: ("BUSY", "busy", 1)},
                   at=["weekend", "busiest"]),
        "a6": scene("gate", [guy(0.5, J, "wave", "happy", 0.52, 0.97)], [lab("QUIETEST DAY?\nNEXT SHORT", 0.24, 0.3, "sign", 30), lab("FOLLOW RUNWAY LOGIC", 0.76, 0.3, "burst", 30)]),
    },
    "08-quietest-christmas-day": {
        "a1": days("CHRISTMAS 2026", WEEK, {2: ("CHRISTMAS DAY", "quiet", 0)}, at=["Christmas"],
                   juno=[guy(0.5, J, "point", "happy", 0.3, 0.98)]),
        "a2": days("TSA DATA 2021–2025 (NERDWALLET)", WEEK, {2: ("LEAST CROWDED", "quiet", 0)}, at=["least"], juno=[guy(0.5, J, "point", "talk", 0.3, 0.98)]),
        "a3": days("TSA DATA 2021–2025 (NERDWALLET)", WEEK, {2: ("QUIETEST", "quiet", None), 1: ("2ND QUIETEST", "quiet", 0)}, at=["Eve"],
                   juno=[guy(0.5, J, "idle", "happy", 0.3, 0.98)]),
        "a4": days("THE RUSH HOME", WEEK, {2: ("QUIET", "quiet", None), 3: ("BUSY", "busy", 0), 4: ("BUSIEST", "busy", 1)}, at=["after", "Sunday"]),
        "a5": days("THE WAY BACK", [["MON", "28"], ["TUE", "29"], ["WED", "30"], ["THU", "31"], ["FRI", "1"]],
                   {3: ("NEW YEAR'S EVE", "quiet", 0), 4: ("NEW YEAR'S DAY", "quiet", 1)}, at=["Eve", "Day"], juno=[guy(0.5, J, "wave", "happy", 0.3, 0.98)]),
    },
}


def big_labels(v, k=1.25):
    """Shorts are watched on a phone: labels a size up."""
    v = dict(v)
    if v.get("labels"):
        v["labels"] = [dict(lb, size=round(lb.get("size", 40) * k)) for lb in v["labels"]]
    return v


def main():
    for sid, scenes in V.items():
        p = HERE / sid / "edit.json"
        spec = json.loads(p.read_text())
        for s in spec["scenes"]:
            v = big_labels(scenes[s["id"]])
            v.setdefault("cam", {"zoom": 1.04})
            v["zoom"] = 1.0
            s["visual"] = v
            s.pop("beats", None)
        spec["mascot"] = {"on": False}
        spec["callouts"] = False
        spec["callouts_numeric"] = False
        spec["brand_mark"] = False
        p.write_text(json.dumps(spec, indent=1, ensure_ascii=False))
        print("ok", sid, len(spec["scenes"]))


if __name__ == "__main__":
    main()

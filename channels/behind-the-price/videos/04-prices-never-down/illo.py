#!/usr/bin/env python3
"""Behind The Price 04 in the illustrated style: same narration/timing, every scene redrawn as an "illo" shot with Max.
Run: python3 channels/behind-the-price/videos/04-prices-never-down/illo.py  (rewrites edit.json visuals; narration untouched)"""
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


def grocery(labels, expr="worried", max_pose="pointl", max_expr="talk", shopper=True):
    people = [guy(0.84, M, max_pose, max_expr, 0.52, 0.98)]
    props = []
    if shopper:
        people.append(guy(0.3, "fan3", "idle", expr, 0.46, 0.97))
        props.append(dict(kind="cart", x=0.5, y=0.97, s=1.6))
    return dict(type="illo", set="grocery", people=people, props=props, labels=labels)


# staircase on the studio floor: one step per year, drawn to show the idea (step heights are illustrative, not data)
STEPS = [["2020", 3], ["2021", 4], ["2022", 6], ["2023", 7.2], ["2024", 8], ["2025", 8.8], ["2026", 9.6]]
SX, SY, SW, SH = 0.3, 0.93, 0.62, 0.5


def stairs(labels, max_step=6, expr="happy", pose="idle", steps=STEPS, tint=None, hi=None):
    top = SY - SH * steps[max_step][1] / max(b for _, b in steps)
    x = SX + SW / len(steps) * (max_step + 0.5)
    pr = dict(kind="stairs", x=SX, y=SY, w=SW, h=SH, steps=steps)
    if hi:
        pr["hi"] = hi
    v = dict(type="illo", set="studio", props=[pr], people=[guy(x, M, pose, expr, 0.3, top + 0.005)], labels=labels, cam={"zoom": 1.03})
    if tint:
        v["tint"] = tint
    return v


V = {
    "h1": grocery([lab("INFLATION: DOWN FROM ITS PEAK", 0.36, 0.2, "dark", 30), lab("GROCERIES: MORE THAN EVER?", 0.4, 0.34, "red", 32, 1)]),
    "h2": wb(dict(kind="big", value="+31%", sub="US PRICES SINCE JANUARY 2020 · CPI", color=RED_), expr="surprised"),
    "h3": wb(dict(kind="bars", title="THE SAME CART", items=[["JAN 2020", 100, GREY, "$100"], ["TODAY", 131, RED_, "~$131"]], at=[None, 1])),
    "h4": wb(dict(kind="list", title="WHAT NOBODY SAYS OUT LOUD", items=["Inflation going down…", "…never meant prices going back"], at=[None, 1]), expr="smirk"),
    "h5": stairs([lab("CLIMB THE PRICE STAIRCASE", 0.32, 0.16, "sign", 36)], 0, pose="wave"),
    "s01": wb(dict(kind="list", title="THE TRICK IN THE WORD", items=["Inflation is a SPEED, not a price", "How fast prices are climbing"]), pose="present"),
    "s02": wb(dict(kind="big", value="~9% A YEAR", sub="JUNE 2022 · FASTEST IN FOUR DECADES", color=RED_, at=[1]), expr="shock"),
    "s03": wb(dict(kind="bars", title="INFLATION: HOW FAST PRICES CLIMB (PER YEAR)", items=[["JUNE 2022", 9.0, RED_, "~9%"], ["SEPT 2026", 3.7, GOLD, "~3.7%"]], at=[None, 1])),
    "s04": stairs([lab("EVERY YEAR ADDS A STEP", 0.32, 0.16, "sign", 36, 2)], 3, pose="point"),
    "s05": stairs([lab("LOWER INFLATION = A SHORTER STEP", 0.32, 0.12, "tag", 30, 1), lab("NEVER A STEP DOWN", 0.32, 0.24, "red", 34, 2)], 5, pose="idle", expr="smirk"),
    "s06": grocery([lab("+31% IS AN AVERAGE", 0.36, 0.2, "dark", 30), lab("YOU DON'T BUY EVERYTHING\nEVERY WEEK", 0.4, 0.36, "sign", 28, 1)], expr="normal"),
    "s07": wb(dict(kind="bars", title="THINGS YOU BUY OFTEN · SINCE JAN 2020", items=[["ELECTRICITY", 45, RED_, "+45%"], ["RESTAURANTS", 39, RED_, "+39%"]], at=[None, 1])),
    "s08": wb(dict(kind="bars", title="THINGS YOU BUY OFTEN · SINCE JAN 2020", items=[["ELECTRICITY", 45, RED_, "+45%"], ["RESTAURANTS", 39, RED_, "+39%"], ["BREAD", 38, GOLD, "+38%"],
                                                                               ["RENT", 34, GOLD, "+34%"], ["GROCERIES", 33, GOLD, "+33%"]], at=[None, None, 0, 1, 2])),
    "s09": wb(dict(kind="bars", title="THINGS YOU BUY RARELY · SINCE JAN 2020", items=[["CLOTHES", 15, BLUE_, "+15%"], ["NEW CARS", 22, BLUE_, "+22%"], ["COMPUTERS", 3, GREEN, "~+3%"]], at=[None, 1, 2])),
    "s10": grocery([lab("BREAD: EVERY WEEK", 0.36, 0.2, "tag", 32), lab("LAPTOP: EVERY FEW YEARS", 0.4, 0.34, "tag", 30, 1)], expr="normal"),
    "s11": grocery([lab("SURPRISE: SOME PRICES\nDID COME BACK DOWN", 0.4, 0.28, "burst", 32)], expr="surprised"),
    "s12": wb(dict(kind="bars", title="A DOZEN EGGS (US AVERAGE)", items=[["MARCH 2025 RECORD", 6.23, RED_, "$6.23"], ["OCTOBER 2026", 2.32, GREEN, "$2.32"]], at=[1, 2]),
              labels=[lab("BIRD FLU", 0.6, 0.76, "dark", 28)]),
    "s13": wb(dict(kind="bars", title="USED CARS · CPI", items=[["2022 PEAK", 100, RED_, "PEAK"], ["NOW", 85, GREEN, "~−15%"]], at=[1, 2]),
              labels=[lab("CHIP SHORTAGE", 0.6, 0.76, "dark", 28)]),
    "s14": wb(dict(kind="bars", title="GAS, $ PER GALLON", items=[["JUNE 2022", 5.0, RED_, "~$5"], ["OCT 2025", 3.24, GREEN, "$3.24"]], at=[1, 2]),
              labels=[lab("THEN 2026'S OIL SHOCK PUSHED IT BACK UP", 0.6, 0.76, "red", 24, 3)]),
    "s15": wb(dict(kind="list", title="THE PATTERN", items=["One shock → one price jumps", "Shock fades → that price falls", "Bird flu fades. Chips come back."], at=[None, 1, 1]), pose="present"),
    "s16": wb(dict(kind="list", title="THE OVERALL PRICE LEVEL SITS ON…", items=["Wages", "Rent"], at=[None, 1]), pose="present"),
    "s17": dict(type="illo", set="office", people=[guy(0.25, "suit", "shrug", "smirk", 0.55, 0.96), guy(0.82, "exec", "idle", "smirk", 0.5, 0.96)],
                labels=[lab("PAY RARELY GETS CUT", 0.25, 0.2, "tag", 30), lab("RENT RARELY GETS CUT", 0.62, 0.52, "tag", 30, 1), lab("LIKE A RATCHET", 0.48, 0.72, "burst", 36, 2)]),
    "s18": wb(dict(kind="list", title="YEARLY PRICES FELL SINCE 1950 ONLY…", items=["1955 (barely)", "2009 (barely)"], at=[None, 1])),
    "s19": stairs([lab("1929–1933", 0.32, 0.12, "dark", 30), lab("PRICES FELL ~27%", 0.32, 0.24, "red", 34, 2)], 4, expr="worried", pose="shrug",
                  steps=[["1929", 9], ["1930", 8.5], ["1931", 7], ["1932", 5.5], ["1933", 5]], tint="sepia"),
    "s20": dict(type="illo", set="oldstreet", tint="sepia", people=[guy(0.22, "old", "idle", "sad", 0.5), guy(0.5, "seller", "idle", "sad", 0.48), guy(0.78, "oldlady", "idle", "worried", 0.48)],
                labels=[lab("~1 IN 4 WORKERS HAD NO JOB", 0.5, 0.36, "sign", 32)]),
    "s21": wb(dict(kind="big", value="~2% A YEAR", sub="THE FEDERAL RESERVE'S TARGET · SMALL, STEADY STEPS", color=BLUE_, at=[1])),
    "s22": grocery([lab("SO ARE WE ALL\nJUST POORER?", 0.4, 0.28, "burst", 34)], expr="worried"),
    "s23": wb(dict(kind="bars", title="SINCE JANUARY 2020", items=[["PRICES", 31, RED_, "+31%"], ["AVERAGE HOURLY PAY", 34, GREEN, "+34%"]], at=[None, 1])),
    "s24": wb(dict(kind="list", title="BUT THAT'S AN AVERAGE", items=["Smaller raise? You fell behind.", "The biggest jumps: costs you can't skip"], at=[2, 3]), expr="worried"),
    "s25": stairs([lab("WILL YOUR PAY KEEP CLIMBING TOO?", 0.32, 0.16, "sign", 32, 1)], 6, pose="think"),
    "s26": stairs([lab("INFLATION DOWN =\nSMALLER STEPS, STILL UP", 0.32, 0.18, "burst", 30)], 6, pose="point", expr="smirk"),
    "s27": grocery([lab("SUBSCRIBE\nBEHIND THE PRICE", 0.4, 0.3, "red", 36)], max_pose="wave", max_expr="happy", shopper=False),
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

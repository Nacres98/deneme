#!/usr/bin/env python3
"""Behind The Price Shorts in the illustrated style: same narration, every scene redrawn as an "illo" shot with Max.
Shorts draw the content on a 1280x1080 canvas, so people and labels stay away from the left/right edges.
Generic stores only (WAREHOUSE CLUB, a plain cinema): no real logos, mascots or trade dress.
Run: python3 channels/behind-the-price/shorts/illo_shorts.py  (rewrites each Short's edit.json visuals; narration untouched)"""
import json
from pathlib import Path

HERE = Path(__file__).parent
M = "host"  # Max, the channel narrator
GREY, GREEN, RED_, BLUE_, GOLD = [196, 196, 204], [100, 190, 110], [230, 80, 80], [70, 120, 200], [240, 180, 60]


def guy(x, look, pose="idle", expr="happy", h=0.5, base=0.97, **kw):
    return dict(x=x, look=look, pose=pose, expr=expr, h=h, base=base, **kw)


def lab(text, x, y, style="tag", size=40, at=None, **kw):
    return dict(text=text, x=x, y=y, style=style, size=size, at=at, **kw)


def wb(board, pose="point", expr="happy", labels=None, at=None):
    v = dict(type="illo", set="whiteboard", people=[guy(0.17, M, pose, expr, 0.56, 0.98)], board=board)
    if labels:
        v["labels"] = labels
    if at:
        v["at"] = at
    return v


def store(labels, pose="point", expr="talk", props=None, extra=None, at=None, x=0.2):
    v = dict(type="illo", set="warehouse", people=[guy(x, M, pose, expr, 0.52, 0.99)] + (extra or []), labels=labels, props=props or [])
    if at:
        v["at"] = at
    return v


def card(x=0.64, y=0.66, s=1.6, big="MEMBER", label="MEMBERSHIP", **kw):
    return dict(kind="card", x=x, y=y, s=s, big=big, label=label, **kw)


def counter_worker(x=0.86, expr="smirk", pose="present"):
    return guy(x, "worker", pose, expr, 0.44, 0.66, behind=True)


def old_street(labels, people, at=None):
    v = dict(type="illo", set="oldstreet", tint="sepia", people=people, labels=labels)
    if at:
        v["at"] = at
    return v


CART = dict(kind="cart", x=0.66, y=0.95, s=1.5)

V = {
    "01-three-cents": {
        "a1": store([lab("$297.2B", 0.62, 0.14, "burst", 56), lab("SOLD IN ONE YEAR", 0.62, 0.32, "sign", 32)], props=[CART]),
        "a2": wb(dict(kind="split", title="FROM EVERY $1 YOU SPEND THERE", parts=[["EVERYTHING ELSE", 97, GREY], ["KEPT ≈ 3¢", 3, GREEN]], at=[0, 0]),
                 at=["kept"]),
        "a3": wb(dict(kind="bars", title="FISCAL 2026", items=[["NET SALES", 297.2, GREY, "$297.2B"], ["NET INCOME", 9.226, GREEN, "$9.2B"]], at=[None, 0]),
                 at=["Net"]),
        "a4": store([lab("SO WHERE DOES\nTHE PROFIT COME FROM?", 0.62, 0.3, "burst", 34, 0)], pose="shrug", expr="surprised", props=[CART], at=["profit"]),
        "a5": store([lab("THE REAL PRODUCT", 0.64, 0.24, "sign", 36)], props=[card()], pose="point", expr="smirk"),
        "a6": wb(dict(kind="big", value="~51%", sub="OF OPERATING INCOME · FEES $5.9B ÷ $11.7B (OUR MATH)", color=GREEN)),
        "a7": store([lab("THE CARD IS\nTHE PRODUCT.", 0.64, 0.22, "burst", 38, 0), lab("FULL BREAKDOWN ON THE CHANNEL", 0.62, 0.86, "dark", 26, 1)],
                    props=[card(y=0.7, s=1.3)], pose="wave", expr="happy", at=["product", "full"]),
        "_beats": {
            "a5": [("Members", wb(dict(kind="big", value="$5.9B", sub="MEMBERSHIP FEES · ONE YEAR", color=GREEN), expr="surprised"))],
            "a6": [("groceries", store([lab("THE GROCERIES\nGET YOU IN", 0.62, 0.26, "burst", 38, 0)], props=[CART], pose="point", expr="smirk", at=["door"]))],
        },
    },
    "02-half-profit-card": {
        "b1": store([lab("≈ HALF THE PROFIT", 0.64, 0.22, "burst", 40)], props=[card()], pose="point", expr="surprised"),
        "b2": dict(type="illo", set="studio", people=[guy(0.17, M, "present", "talk", 0.56, 0.98)],
                   props=[card(0.48, 0.5, 1.15, "$65", "GOLD STAR", at=0), card(0.8, 0.5, 1.15, "$130", "EXECUTIVE", color=[170, 176, 190], at=1)],
                   labels=[lab("PER YEAR", 0.48, 0.6, "tag", 28, 0), lab("PER YEAR · 2% BACK", 0.8, 0.6, "tag", 26, 1),
                           lab("US & CANADA · SINCE SEP 1, 2024", 0.64, 0.86, "dark", 24)], at=["Gold", "Executive"]),
        "b3": wb(dict(kind="big", value="84.1M", sub="PAID MEMBERS", color=BLUE_)),
        "b4": wb(dict(kind="big", value="$5.9B", sub="MEMBERSHIP FEES · FISCAL 2026", color=GREEN),
                 labels=[lab("JUST TO GET IN THE DOOR", 0.6, 0.74, "burst", 30, 0)], at=["right"]),
        "b5": wb(dict(kind="big", value="$11.7B", sub="OPERATING INCOME · FISCAL 2026", color=BLUE_)),
        "b6": wb(dict(kind="big", value="92.3%", sub="RENEW EVERY YEAR · US & CANADA", color=GREEN), expr="surprised"),
        "b7": store([lab("THE GROCERIES BRING YOU IN.", 0.62, 0.14, "sign", 30, 0), lab("THE CARD PAYS THE BILLS.", 0.62, 0.3, "burst", 32, 1),
                     lab("FULL BREAKDOWN ON THE CHANNEL", 0.62, 0.86, "dark", 26, 2)],
                    props=[card(y=0.7, s=1.2)], pose="wave", expr="happy", at=["groceries", "card", "Full"]),
        "_beats": {
            "b5": [("So", wb(dict(kind="bars", title="OPERATING INCOME · $11.7B", items=[["FEES", 5.907, GREEN, "$5.9B"], ["EVERYTHING ELSE", 5.778, GREY, "$5.8B"]], at=[None, 0]),
                             labels=[lab("≈ HALF", 0.6, 0.74, "burst", 34, 0)], at=["half"]))],
        },
    },
    "03-hot-dog": {
        "c1": store([lab("$1.50", 0.64, 0.14, "burst", 60), lab("HOT DOG + SODA", 0.64, 0.32, "sign", 32), lab("REPORTED PRICE SINCE THE 1980s", 0.62, 0.86, "dark", 24, 0)],
                    props=[dict(kind="hotdog", x=0.58, y=0.66, s=1.5), dict(kind="soda", x=0.76, y=0.66, s=1.4)], at=["since"]),
        "c2": wb(dict(kind="bars", title="THE COMBO VS. INFLATION", items=[["1985 PRICE", 1.5, GREY, "$1.50"], ["2024 PRICE", 1.5, GREEN, "$1.50"], ["1985 + INFLATION", 4.37, RED_, "$4.37"]],
                      at=[None, 0, 1]), at=["1985", "buying"]),
        "c3": dict(type="illo", set="boardroom", people=[guy(0.17, "exec", "point", "talk", 0.6, 0.95)],
                   board=dict(kind="big", value="THE PRICE STAYS", sub="CFO · 2024 EARNINGS CALL", color=GREEN, at=[0]), at=["price"]),
        "c4": store([lab("DOES IT MAKE MONEY?", 0.62, 0.14, "sign", 32), lab("WE DON'T KNOW.", 0.62, 0.3, "burst", 36, 0), lab("NOT REPORTED SEPARATELY", 0.62, 0.86, "dark", 26, 1)],
                    props=[dict(kind="hotdog", x=0.62, y=0.66, s=1.5)], pose="shrug", expr="worried", at=["know", "break"]),
        "c5": store([lab("A PRICE THAT NEVER MOVES\nIS A STORY PEOPLE REPEAT", 0.6, 0.16, "sign", 28, 0), lab("FREE ADVERTISING", 0.6, 0.36, "burst", 36, 1)],
                    extra=[guy(0.56, "fan", "point", "talk", 0.46, 0.99), guy(0.82, "fan2", "idle", "laugh", 0.46, 0.99)], pose="idle", expr="smirk",
                    at=["story", "advertising"]),
        "c6": store([lab("THE REAL PRODUCT", 0.64, 0.24, "sign", 36), lab("THE HOT DOG\nSELLS THE CARD.", 0.62, 0.44, "burst", 32, 0),
                     lab("FULL BREAKDOWN ON THE CHANNEL", 0.62, 0.9, "dark", 24, 0)], props=[card(y=0.74, s=1.3)], pose="point", expr="smirk", at=["Full"]),
    },
    "04-popcorn-19-cents": {
        "a1": dict(type="illo", set="boardroom", people=[guy(0.17, M, "point", "talk", 0.6, 0.95)],
                   board=dict(kind="split", title="EVERY $1 OF POPCORN & SODA AT AMC", parts=[["FOOD COST ≈ 19¢", 19, GOLD], ["EVERYTHING ELSE", 81, GREEN]], at=[0, 0]),
                   at=["food"]),
        "a2": dict(type="illo", set="boxoffice", people=[guy(0.4, "worker2", "idle", "happy", 0.17, 0.635, behind=True), guy(0.2, "fan", "hold", "worried", 0.46, hold="ticket"),
                                                         guy(0.84, "suit2", "hold", "smirk", 0.5, hold="money", at=0)],
                   labels=[lab("~51¢ STAYS", 0.38, 0.86, "tag", 30), lab("~49¢ TO THE STUDIO", 0.7, 0.42, "red", 30, 0)], at=["half"]),
        "a3": dict(type="illo", set="auditorium", people=[guy(0.17, M, "hold", "happy", 0.56, 1.02, hold="popcorn")],
                   labels=[lab("THE MOVIE BRINGS YOU IN", 0.56, 0.2, "dark", 32), lab("THE POPCORN\nPAYS THE BILLS", 0.6, 0.62, "burst", 32, 0)], at=["popcorn"]),
        "a4": old_street([lab("THE GREAT DEPRESSION", 0.5, 0.1, "dark", 30, 0), lab("5–10¢ A BAG", 0.5, 0.36, "sign", 32)],
                         [guy(0.5, "seller", "hold", "happy", 0.48, 0.97, hold="popcorn"), guy(0.24, "old", "idle", "sad", 0.5, 0.97), guy(0.76, "oldlady", "idle", "happy", 0.48, 0.97)],
                         at=["Depression"]),
        "a5": dict(type="illo", set="concession", people=[guy(0.2, M, "wave", "happy", 0.5), counter_worker(0.84)],
                   props=[dict(kind="popcorn", x=0.53, y=0.51, s=0.8)], labels=[lab("FOLLOW\nBEHIND THE PRICE", 0.5, 0.76, "red", 32)]),
    },
    "05-medium-trap": {
        "a1": dict(type="illo", set="concession", people=[guy(0.2, M, "think", "surprised", 0.5), counter_worker(0.84)],
                   labels=[lab("MEDIUM ≈ LARGE?", 0.5, 0.74, "sign", 34), lab("NOT AN ACCIDENT.", 0.56, 0.56, "burst", 32, 0)], at=["accident"]),
        "a2": wb(dict(kind="bars", title="EXAMPLE PRICES (NOT REAL)", items=[["SMALL", 7.50, GREY, "$7.50"], ["MEDIUM", 8.75, GOLD, "$8.75"], ["LARGE", 9.25, GREEN, "$9.25"]],
                      at=[0, 1, 2]), at=["small", "medium", "large"]),
        "a3": wb(dict(kind="bars", title="EXAMPLE PRICES (NOT REAL)", items=[["SMALL", 7.50, GREY, "$7.50"], ["MEDIUM", 8.75, GOLD, "$8.75"], ["LARGE", 9.25, GREEN, "$9.25"]]),
                 labels=[lab("JUST 50¢ MORE!", 0.62, 0.74, "burst", 32, 0)], expr="smirk", at=["bargain"]),
        "a4": wb(dict(kind="big", value="THE DECOY\nEFFECT", sub="HUBER, PAYNE & PUTO (1982)", color=RED_, at=[0]), pose="present", at=["decoy"]),
        "a5": dict(type="illo", set="concession", people=[guy(0.2, M, "wave", "happy", 0.5), counter_worker(0.84, "laugh")],
                   props=[dict(kind="popcorn", x=0.53, y=0.51, s=0.8)],
                   labels=[lab("MOST PROFITABLE\nTHING IN THE BUILDING", 0.5, 0.74, "sign", 28), lab("FOLLOW BEHIND THE PRICE", 0.56, 0.9, "dark", 24)]),
    },
    "06-popcorn-saved-movies": {
        "a1": old_street([lab("NO POPCORN INSIDE", 0.5, 0.36, "sign", 34)], [guy(0.28, "old", "idle", "angry", 0.5, 0.97), guy(0.72, "oldlady", "idle", "worried", 0.48, 0.97)]),
        "a2": old_street([lab("CRUMBS ON\nTHE CARPET?", 0.24, 0.33, "red", 30), lab("SOLD OUTSIDE", 0.5, 0.36, "sign", 32)],
                         [guy(0.5, "seller", "hold", "happy", 0.48, 0.97, hold="popcorn"), guy(0.24, "old", "idle", "angry", 0.5, 0.97), guy(0.76, "oldlady", "idle", "happy", 0.48, 0.97)]),
        "a3": old_street([lab("THE GREAT DEPRESSION", 0.5, 0.1, "dark", 30, 0), lab("5–10¢ A BAG", 0.5, 0.36, "sign", 32)],
                         [guy(0.5, "seller", "hold", "happy", 0.48, 0.97, hold="popcorn"), guy(0.24, "old", "idle", "sad", 0.5, 0.97), guy(0.76, "oldlady", "hold", "happy", 0.48, 0.97, hold="popcorn")],
                         at=["Depression"]),
        "a4": dict(type="illo", set="concession", tint="sepia", people=[guy(0.84, "seller", "present", "happy", 0.44, 0.66, behind=True), guy(0.22, "old", "hold", "happy", 0.46, hold="popcorn")],
                   labels=[lab("POPCORN MOVES INSIDE", 0.5, 0.74, "sign", 32, 0), lab("NEW MONEY", 0.56, 0.56, "burst", 30, 0)], at=["popcorn"]),
        "a5": dict(type="illo", set="auditorium", people=[guy(0.17, M, "hold", "happy", 0.56, 1.02, hold="popcorn")],
                   labels=[lab("~100 YEARS LATER…", 0.56, 0.2, "dark", 32), lab("THE POPCORN STILL\nPAYS THE BILLS", 0.6, 0.62, "burst", 30), lab("FOLLOW BEHIND THE PRICE", 0.6, 0.86, "dark", 24)]),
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
        beats = scenes.get("_beats", {})
        for s in spec["scenes"]:
            v = big_labels(scenes[s["id"]])
            v.setdefault("cam", {"zoom": 1.04})
            v["zoom"] = 1.0
            s["visual"] = v
            if s["id"] in beats:
                s["beats"] = [{"at": w, "visual": dict(big_labels(bv), zoom=1.0, cam=bv.get("cam", {"zoom": 1.04}))} for w, bv in beats[s["id"]]]
            else:
                s.pop("beats", None)
        spec["mascot"] = {"on": False}
        spec["callouts"] = False
        spec["callouts_numeric"] = False
        spec["brand_mark"] = False
        p.write_text(json.dumps(spec, indent=1, ensure_ascii=False))
        print("ok", sid, len(spec["scenes"]))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Behind The Price 06: What "Free" Games Actually Cost You. Writes edit.json (narration + illo visuals).
Facts: ../../facts.md section "Free games (video 06)". The game "Sky Castle" and its store are made up (no real game footage or art).
Run: python3 channels/behind-the-price/videos/06-free-games/make.py"""
import json
from pathlib import Path

HERE = Path(__file__).parent
M = "host"  # Max
GREY, GREEN, RED_, BLUE_, GOLD, PURP = [196, 196, 204], [100, 190, 110], [230, 80, 80], [70, 120, 200], [240, 180, 60], [130, 100, 210]
SCREEN = [30, 26, 50]


def guy(x, look, pose="idle", expr="happy", h=0.5, base=0.97, **kw):
    return dict(x=x, look=look, pose=pose, expr=expr, h=h, base=base, **kw)


def lab(text, x, y, style="tag", size=40, at=None, **kw):
    return dict(text=text, x=x, y=y, style=style, size=size, at=at, **kw)


def wb(board, pose="point", expr="happy", labels=None, **kw):
    v = dict(type="illo", set="whiteboard", people=[guy(0.14, M, pose, expr, 0.6, 0.98)], board=board, **kw)
    if labels:
        v["labels"] = labels
    return v


def tv(board=None, pose="point", expr="talk", labels=None, extra=None, hold=None, **kw):
    """Living room with the big TV; a board (shop, big number...) is drawn on the TV screen."""
    me = guy(0.13, M, pose, expr, 0.6, 0.99, **({"hold": hold} if hold else {}))
    v = dict(type="illo", set="gameroom", people=[me] + (extra or []), cam={"zoom": 1.04}, **kw)
    if board:
        b = dict(board); b.setdefault("bg", SCREEN); v["board"] = b
    if labels:
        v["labels"] = labels
    return v


def room(labels, *args, **kw):
    """room(labels, people) or room(labels, board, people)"""
    board, people = (args[0], args[1]) if len(args) == 2 else (None, args[0])
    v = dict(type="illo", set="boardroom", people=people, labels=labels, **kw)
    if board:
        v["board"] = board
    return v


S = [  # id, narration, anchors, visual, source
    ("h1", "This game costs zero dollars to download. Yet phone games made about a hundred and thirteen billion dollars last year.",
     [None, "Yet"], tv(None, "point", "talk", [lab("$0 TO DOWNLOAD", 0.61, 0.69, "burst", 40), lab("PHONE GAMES 2025: $113 BILLION", 0.61, 0.83, "red", 34, 1)]),
     "Newzoo 2025 (via PocketGamer.biz)"),
    ("h2", "That's more than PC and console games combined.",
     [None, "console"], wb(dict(kind="bars", title="GAMES REVENUE 2025 (NEWZOO)", items=[["PHONES", 113.3, PURP, "$113B"], ["CONSOLE", 44.7, GREY, "$45B"], ["PC", 43.6, GREY, "$44B"]], at=[None, 1, 1]), expr="surprised"),
     "Newzoo 2025"),
    ("h3", "So if the game is free, who's paying? And why do you always end up with coins left over?",
     [None, "coins"], tv(dict(kind="shop", bundles=[["1,000", "$10"]], item=["HERO CAPE", "1,200"], wallet="800", at=[None, None, 1]), "shrug", "worried")),
    ("h4", "Let's follow one ten-dollar purchase, and find the price tag you never see.",
     [None, "price"], tv(None, "hold", "smirk", [lab("ONE $10 PURCHASE", 0.61, 0.69, "sign", 38), lab("THE PRICE TAG YOU NEVER SEE", 0.61, 0.83, "tag", 32, 1)], hold="phone")),
    ("s01", "Here's the first surprise. Most players never spend a cent. In one 2024 report, fewer than two in every hundred mobile players bought anything.",
     [None, "report"], wb(dict(kind="big", value="< 2 IN 100", sub="MOBILE PLAYERS WHO BUY ANYTHING (UNITY, 2024 · REPORTED)", color=RED_, at=[1]), expr="surprised",
                          chapter="WHO ACTUALLY PAYS?"), "Unity 2024 report (reported)"),
    ("s02", "So a free game isn't really selling to you. It's selling to a small group of players who spend a lot.",
     [None, "small"], room([], dict(kind="big", value="98 FREE · 2 PAY", color=PURP),
                           [guy(0.08, "fan", "idle", "happy", 0.42, 0.97), guy(0.17, "fan3", "idle", "happy", 0.42, 0.97), guy(0.26, "kid", "wave", "happy", 0.36, 0.97),
                            guy(0.35, "fan2", "idle", "happy", 0.42, 0.97), guy(0.44, M, "point", "talk", 0.46, 0.98), guy(0.78, "exec", "hold", "laugh", 0.46, 0.97, hold="money")])),
    ("s03", "An older study found that the biggest spenders, about one player in five hundred, brought in nearly half of all the money.",
     [None, "player", "brought"], wb(dict(kind="split", parts=[["1 IN 500 PLAYERS", 48, GOLD], ["EVERYONE ELSE", 52, GREY]], fmt="{}%", at=[1, 2]), labels=[lab("SWRVE STUDY (2016 DATA) · REPORTED", 0.59, 0.71, "dark", 24)]),
     "Swrve 2016 (reported)"),
    ("s03b", "Put another way: in a game with a million players, about nineteen hundred of them could be bringing in half the money.",
     [None, "million", "half"], wb(dict(kind="big", value="1,000,000 → 1,900", sub="PLAYERS → THE ONES BRINGING IN ~HALF THE MONEY (OUR MATH)", color=GOLD, at=[1]), expr="surprised"),
     "Our math from Swrve"),
    ("s04", "The industry even has a nickname for them: whales. Everyone else fills the game, so it never feels empty.",
     [None, "nickname", "Everyone"], tv(None, "point", "smirk", [lab("THE INDUSTRY NICKNAME: \"WHALES\"", 0.61, 0.69, "burst", 34, 1), lab("FREE PLAYERS FILL THE GAME", 0.61, 0.83, "tag", 30, 2)])),
    ("s05", "Now let's walk into the shop. This is our own made-up store, but you'll probably recognize the setup.",
     [None, "made"], tv(dict(kind="shop", bundles=[["500", "$5"], ["1,000", "$10"], ["2,800", "$25"]], at=[None, None, None]), "point", "happy",
                        [lab("OUR MADE-UP STORE · EXAMPLE PRICES", 0.61, 0.69, "dark", 26, 1)], chapter="THE LEFTOVER COIN TRICK")),
    ("s06", "You can't pay dollars for the outfit. First, you buy coins. A bundle of one thousand coins costs ten dollars.",
     [None, "bundle"], tv(dict(kind="shop", bundles=[["1,000", "$10"]], hi=0, item=["HERO CAPE", "???"], at=[1, None]), "point", "talk",
                          [lab("STEP 1: DOLLARS → COINS", 0.61, 0.69, "sign", 32)])),
    ("s07", "But the cape you want costs twelve hundred coins. So one bundle isn't enough.",
     [None, "bundle"], tv(dict(kind="shop", bundles=[["1,000", "$10"]], item=["HERO CAPE", "1,200"], wallet="1,000", at=[None, None, None]), "shrug", "surprised",
                          [lab("200 COINS SHORT", 0.61, 0.69, "red", 36, 1)])),
    ("s08", "So you buy a second bundle. Now you've spent twenty dollars, and eight hundred coins are left sitting in your account.",
     [None, "spent", "coins"], tv(dict(kind="shop", bundles=[["1,000", "$10"], ["1,000", "$10"]], hi=1, item=["HERO CAPE", "1,200"], wallet="800", at=[None, None, None, 2]),
                                   "point", "worried", [lab("SPENT: $20", 0.61, 0.69, "red", 36, 1)])),
    ("s09", "Those leftovers pull you back. The next item costs twelve hundred coins too, and you're only four hundred away. So you buy again.",
     [None, "away", "buy"], tv(dict(kind="shop", bundles=[["1,000", "$10"]], item=["GOLD SWORD", "1,200"], wallet="800", at=[None, None, None]), "think", "smirk",
                               [lab("ONLY 400 AWAY…", 0.61, 0.69, "tag", 34, 1), lab("+$10 AGAIN", 0.61, 0.83, "red", 34, 2)])),
    ("s10", "And coins hide the price. Quick: is twelve hundred coins a lot? You'd have to stop and do the math.",
     [None, "Quick", "stop"], wb(dict(kind="list", title="1,200 COINS = ?", items=["1,000 coins = $10", "1,200 coins ≈ $12", "…but you paid $20"], at=[None, 1, 2]), pose="present", expr="talk")),
    ("s10b", "In our example, you paid twenty dollars for a cape worth about twelve. The other eight dollars sit in your account as coins, waiting for your next purchase.",
     [None, "cape", "account"], tv(dict(kind="big", value="$20 FOR A $12 CAPE", sub="$8 LEFT AS COINS · OUR EXAMPLE", color=RED_, bg=[250, 246, 236], at=[1]), "shrug", "surprised")),
    ("s11", "Now let's follow your ten dollars. First stop: the app store.",
     [None, "app"], tv(None, "hold", "talk", [lab("YOUR $10", 0.61, 0.69, "burst", 40), lab("STOP 1: THE APP STORE", 0.61, 0.83, "sign", 32, 1)], hold="phone",
                      chapter="WHERE YOUR $10 GOES")),
    ("s12", "On Apple's App Store, the standard cut on in-app purchases is thirty percent. That's three dollars of your ten, gone before the game maker sees a cent.",
     [None, "standard", "That's"], wb(dict(kind="split", parts=[["APP STORE: $3", 30, RED_], ["GAME STUDIO: $7", 70, GREEN]], fmt="{}%", at=[1, 2]), labels=[lab("STANDARD RATE · APPLE", 0.59, 0.71, "dark", 24)]),
     "Apple App Store terms"),
    ("s13", "Smaller developers, earning under a million dollars a year, pay fifteen percent instead.",
     [None, "pay"], wb(dict(kind="bars", title="APP STORE CUT", items=[["STANDARD", 30, RED_, "30%"], ["SMALL STUDIOS (<$1M/YR)", 15, GOLD, "15%"]], at=[None, 1]), pose="present"),
     "Apple Small Business Program"),
    ("s14", "The other seven dollars go to the studio. That pays the artists, the coders, and the servers that keep the game running.",
     [None, "artists", "servers"], dict(type="illo", set="servers", people=[guy(0.5, M, "point", "talk", 0.58, 0.98)],
                                         labels=[lab("$7 → THE STUDIO", 0.25, 0.14, "burst", 36), lab("ARTISTS · CODERS", 0.75, 0.14, "tag", 30, 1), lab("SERVERS, 24/7", 0.75, 0.3, "tag", 30, 2)])),
    ("s15", "And those servers run for everyone, including the ninety-eight percent who never pay. The spenders cover them all.",
     [None, "including", "spenders"], dict(type="illo", set="servers", people=[guy(0.5, M, "shrug", "surprised", 0.58, 0.98)],
                                         labels=[lab("98% PLAY FREE", 0.25, 0.14, "tag", 34, 1), lab("2% PAY THE BILL", 0.75, 0.14, "red", 34, 2)])),
    ("s16", "Sometimes the design crosses a line. In 2022, the US Federal Trade Commission went after Epic Games, the maker of Fortnite.",
     [None, "Federal", "Epic"], room([lab("THE US CONSUMER WATCHDOG", 0.65, 0.62, "dark", 26, 1)], [guy(0.16, "suit", "point", "talk", 0.62, 0.95)],
                                     board=dict(kind="big", value="FTC vs. EPIC", sub="FORTNITE'S MAKER · DECEMBER 2022", color=RED_, at=[2]), chapter="WHEN IT GOES TOO FAR"), "FTC press release, 19 Dec 2022"),
    ("s17", "The FTC said the game's buttons made it too easy to buy things by accident, with one wrong press.",
     [None, "accident"], tv(None, "hold", "scared", [lab("ONE WRONG PRESS = A PURCHASE", 0.61, 0.69, "red", 34, 1), lab("THE FTC'S ALLEGATION", 0.61, 0.83, "dark", 26)], hold="controller"),
     "FTC complaint (as reported)"),
    ("s18", "Epic agreed to pay five hundred twenty million dollars, without admitting wrongdoing. Two hundred forty-five million of that was for refunds to players.",
     [None, "agreed", "without"], wb(dict(kind="bars", title="EPIC'S FTC SETTLEMENTS (2022)", items=[["TOTAL", 520, GREY, "$520M"], ["REFUNDS", 245, GREEN, "$245M"]], at=[1, 2]), expr="surprised"),
     "FTC press release, 19 Dec 2022"),
    ("s18b", "The other two hundred seventy-five million was a separate penalty over children's privacy, the biggest ever for breaking an FTC rule.",
     [None, "separate", "biggest"], room([lab("A SEPARATE CASE", 0.65, 0.62, "dark", 26, 1)], dict(kind="big", value="$275M", sub="CHILDREN'S PRIVACY PENALTY · RECORD FOR AN FTC RULE", color=RED_, at=[2]),
                                         [guy(0.16, "suit", "point", "talk", 0.62, 0.95)]), "FTC press release, 19 Dec 2022"),
    ("s19", "In December 2024, the first refunds went out. More than six hundred thousand players got about a hundred fourteen dollars each, on average.",
     [None, "refunds", "players"], wb(dict(kind="big", value="~$114", sub="AVERAGE REFUND · 629,344 PLAYERS · DEC 2024 (FTC)", color=GREEN, at=[1]), pose="cheer", expr="happy"),
     "FTC, Dec 2024"),
    ("s20", "So what does a free game cost? For most players, nothing but time. For a few, a lot.",
     [None, "most", "few"], room([lab("MOST PLAYERS: $0", 0.3, 0.62, "tag", 32, 1), lab("A FEW: A LOT", 0.72, 0.62, "red", 34, 2)], dict(kind="big", value="FREE?", sub="IT DEPENDS WHO YOU ARE", color=PURP),
                                 [guy(0.1, "fan", "idle", "happy", 0.42, 0.97), guy(0.2, "fan3", "idle", "happy", 0.42, 0.97), guy(0.3, "kid", "wave", "happy", 0.36, 0.97),
                                  guy(0.45, M, "shrug", "talk", 0.46, 0.98), guy(0.78, "fan2", "hold", "worried", 0.46, 0.97, hold="phone")], chapter="SO WHAT DOES FREE COST?")),
    ("s21", "Before you buy, check the real price in dollars, and how many coins will be left over. If the bundle doesn't match the item, that gap is part of the price.",
     [None, "dollars", "left"], tv(dict(kind="shop", bundles=[["1,000", "$10"]], item=["HERO CAPE", "1,200"], wallet="?", at=[None, None, 2]), "point", "happy",
                                  [lab("1. THE REAL PRICE IN $", 0.61, 0.69, "sign", 30, 1), lab("2. THE LEFTOVER COINS", 0.61, 0.83, "sign", 30, 2)])),
    ("s22", "The game is free. The store is the business. Subscribe to Behind The Price for the money behind what you pay.",
     [None, "store", "Subscribe"], tv(None, "wave", "happy", [lab("THE GAME IS FREE. THE STORE IS THE BUSINESS.", 0.61, 0.69, "burst", 28, 1), lab("SUBSCRIBE · BEHIND THE PRICE", 0.61, 0.83, "red", 32, 2)])),
]

base = json.loads((HERE.parent / "05-fast-food-landlord" / "edit.json").read_text())
spec = {k: base[k] for k in ("theme", "brand", "width", "height", "fps", "voice_draft", "music", "pad", "subtitles", "ambient", "max_still")}
spec.update(title='What "Free" Games Actually Cost You', mascot={"on": False}, callouts=False, callouts_numeric=False, brand_mark=False,
            pad_overrides={"h1": 0.15, "h2": 0.2, "h3": 0.25, "h4": 0.4, "s07": 0.6, "s17": 0.6},
            sub_fix={"swerve": "Swrve", "epic's": "Epic's", "fortnight": "Fortnite", "wales": "whales", "ascent": "a cent"})
spec["scenes"] = []
for sid, text, at, v, *src in S:
    v = dict(v); v["at"] = at; v["zoom"] = 1.0; v.setdefault("cam", {"zoom": 1.06})
    sc = {"id": sid, "text": text, "visual": v}
    if src:
        sc["source"] = src[0]
    spec["scenes"].append(sc)

shop_thumb = dict(type="illo", set="gameroom", people=[guy(0.13, M, "point", "surprised", 0.62, 1.0)],
                  board=dict(kind="shop", bundles=[["1,000", "$10"]], item=["HERO CAPE", "1,200"], bg=SCREEN))
spec["thumbnail"] = {"variants": [
    {"layout": "illo", "scene": dict(type="illo", set="gameroom", people=[guy(0.13, M, "point", "smirk", 0.62, 1.0)]),
     "words": [["\"FREE\"", "y"], ["GAMES", "w"], ["COST $", "w"]], "small": "THE PRICE TAG YOU NEVER SEE", "pill": "y"},
    {"layout": "illo", "scene": shop_thumb, "words": [["1,000 COINS", "w"], ["FOR A", "w"], ["1,200 ITEM?", "r"]], "small": "THE LEFTOVER COIN TRICK", "pill": "y"},
    {"layout": "illo", "scene": dict(type="illo", set="gameroom", people=[guy(0.13, M, "shrug", "surprised", 0.62, 1.0)]),
     "words": [["THE $0 GAME", "w"], ["THAT MADE", "w"], ["$113B", "y"]], "small": "WHO ACTUALLY PAYS?", "pill": "y"},
]}
(HERE / "edit.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
print("ok", len(spec["scenes"]), "scenes,", sum(len(s["text"].split()) for s in spec["scenes"]), "words")

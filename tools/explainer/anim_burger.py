"""Animated scenes for Behind The Price 05 (McDonald's the landlord / why fast food costs more). Drawn in code, no logos.

    storegrid  20 small burger restaurants; most turn orange "FRANCHISEE", one stays blue "COMPANY-RUN" (label, sub)
    lot        a burger restaurant on a plot of land. mode "own": the building/land is stamped LANDLORD (owner),
               the inside crew/grill/prices are FRANCHISEE; mode "compare": two identical restaurants, different price tags
               (prices, labels, chip "EXAMPLE")
    paysplit   a register prints sales; coins flow from it to two buckets RENT (% of sales) and ROYALTY (pct labels)
    pressure   a franchisee's store squeezed by cost arrows (BEEF, WAGES, PACKAGING); above it, a steady stream of
               rent flows up to the landlord tower, untouched
    pctrent    a sales bar grows (menu prices up); the rent slice (a fixed % of it) grows with it, counter in dollars
Common keys: "at" (anchor words -> element times), "title", "tag" (mascot expression).
Keep the bottom-right corner clear for the mascot.
"""
import math

from PIL import ImageDraw

from tools.explainer.anim import F, clamp, ease, appear, ET, c, mix, text, card, paste_card, bg
from tools.explainer.anim_airport import tag, title

GRN = (46, 204, 113)
RD = (231, 76, 60)
YEL = (255, 206, 84)
OR = (255, 150, 50)
BLU = (90, 160, 240)
WH = (245, 248, 252)
DIM = (160, 172, 188)
INK = (10, 14, 24)
BRICK = (196, 80, 60)


def restaurant(s, x, base, w, a=1.0, col=BRICK, sign="BURGERS", roof=YEL):
    h = w * 0.62
    s.rectangle((x - w / 2, base - h, x + w / 2, base), fill=c(col, a))
    s.polygon([(x - w / 2 - w * 0.06, base - h), (x + w / 2 + w * 0.06, base - h), (x + w / 2, base - h - w * 0.16), (x - w / 2, base - h - w * 0.16)], fill=c(roof, a))
    s.rectangle((x - w * 0.36, base - h * 0.62, x + w * 0.08, base - h * 0.18), fill=c((150, 200, 240), 0.85 * a))
    s.rectangle((x + w * 0.16, base - h * 0.62, x + w * 0.38, base), fill=c((90, 50, 40), a))
    if sign and w > 120:
        text(s, (x, base - h - w * 0.08), sign, w * 0.09, c(INK, a), "Black")


def burger(s, x, y, w, a=1.0):
    s.chord((x - w / 2, y - w * 0.55, x + w / 2, y + w * 0.1), 180, 360, fill=c((222, 160, 80), a))
    s.rounded_rectangle((x - w * 0.52, y - w * 0.12, x + w * 0.52, y - w * 0.02), 6, fill=c((120, 200, 90), a))
    s.rounded_rectangle((x - w * 0.5, y - w * 0.04, x + w * 0.5, y + w * 0.1), 8, fill=c((110, 60, 40), a))
    s.rounded_rectangle((x - w * 0.5, y + w * 0.1, x + w * 0.5, y + w * 0.24), 10, fill=c((222, 160, 80), a))


def coin(s, x, y, r, a=1.0):
    s.ellipse((x - r, y - r, x + r, y + r), fill=c(YEL, a), outline=c((200, 150, 40), a), width=3)
    text(s, (x, y), "$", r * 1.2, c((150, 100, 20), a), "Black")


def tower(s, x, base, w, h, label, a=1.0):
    s.rectangle((x - w / 2, base - h, x + w / 2, base), fill=c((70, 86, 120), a))
    for r in range(int(h / 60)):
        for q in range(3):
            s.rectangle((x - w / 2 + 18 + q * (w - 36) / 3, base - h + 20 + r * 60, x - w / 2 + 18 + q * (w - 36) / 3 + (w - 36) / 3 - 14, base - h + 52 + r * 60), fill=c((150, 190, 230), 0.55 * a))
    text(s, (x, base - h - 34), label, 34, c(WH, a), "Black")


# ================================================================ storegrid
def v_storegrid(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (14, 30, 52), (8, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    n, cols = 20, 10; sp = cw * 0.075
    x0 = cw / 2 - (cols - 1) * sp / 2
    hi = v.get("hi", 13)
    kf = appear(t, ET(v, 0, 0.6), 0.8)
    for j in range(n):
        r, q = divmod(j, cols)
        x, base = x0 + q * sp, ch * (0.36 + 0.3 * r)
        ka = appear(t, 0.05 * j, 0.3)
        col = BLU if j == hi else mix(BRICK, OR, kf)
        restaurant(s, x, base, sp * 0.8, ka, col=col, sign=None)
    kl = appear(t, ET(v, 1, dur * 0.45), 0.4)
    s.rounded_rectangle((cw * 0.08, ch * 0.78, cw * 0.08 + 46, ch * 0.78 + 46), 8, fill=c(OR, kf))
    text(s, (cw * 0.08 + 66, ch * 0.78 + 23), v.get("label", "≈ 95% FRANCHISEE-RUN"), 44, c(WH, kf), "Black", anchor="lm")
    s.rounded_rectangle((cw * 0.08, ch * 0.88, cw * 0.08 + 46, ch * 0.88 + 46), 8, fill=c(BLU, kl))
    text(s, (cw * 0.08 + 66, ch * 0.88 + 23), v.get("label2", "≈ 5% RUN BY THE COMPANY"), 38, c(DIM, kl), "Black", anchor="lm")
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ lot
def v_lot(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (20, 40, 70), (10, 18, 34)); s = ImageDraw.Draw(sc, "RGBA")
    base = ch * 0.8
    if v.get("mode") == "compare":
        s.rectangle((0, base, cw, ch), fill=c((48, 60, 70)))
        p0, p1 = v.get("prices", ["$5.29", "$6.49"])
        l0, l1 = v.get("labels", ["SMALL TOWN", "BIG CITY"])
        for i, (x, p, l, col) in enumerate(((cw * 0.25, p0, l0, GRN), (cw * 0.62, p1, l1, RD))):
            k = appear(t, ET(v, i, 0.3 + i * dur * 0.35), 0.4)
            restaurant(s, x, base, 380)
            text(s, (x, ch * 0.1), l, 38, c(DIM), "Black")
            burger(s, x - 120, ch * 0.3, 90)
            if k > 0:
                tag(s, x + 60, ch * 0.3, 240 * (1 + 0.25 * (1 - k)), p, k, col=col, txt=INK if col == GRN else WH)
        title(s, cw, t, v)
        paste_card(img, sc, box, 1.0)
        return
    # own: land plot + building = landlord; inside = franchisee
    kl = appear(t, ET(v, 1, dur * 0.5), 0.5)
    s.polygon([(cw * 0.05, base + 40), (cw * 0.6, base + 40), (cw * 0.66, ch * 0.97), (cw * 0.0, ch * 0.97)], fill=c(mix((60, 110, 60), YEL, 0.35 * kl)))
    restaurant(s, cw * 0.32, base + 40, 520)
    k0 = appear(t, ET(v, 0, 0.3), 0.4)
    labels = v.get("inside", ["CREW", "GRILLS", "MENU PRICES"])
    for i, lab in enumerate(labels):
        k = appear(t, ET(v, 0, 0.3) + i * 0.35, 0.35)
        y = ch * (0.18 + 0.12 * i)
        s.rounded_rectangle((cw * 0.66, y - 34, cw * 0.92, y + 34), 18, fill=c(OR, k))
        text(s, (cw * 0.79, y), lab, 34, c(INK, k), "Black")
    text(s, (cw * 0.79, ch * 0.07), "FRANCHISEE RUNS", 34, c(OR, k0), "Black")
    if kl > 0:
        s.rounded_rectangle((cw * 0.06, ch * 0.08, cw * 0.06 + 640, ch * 0.08 + 70), 16, outline=c(YEL, kl), width=6)
        text(s, (cw * 0.06 + 320, ch * 0.08 + 35), v.get("owner", "LANDLORD: LAND + BUILDING"), 34, c(YEL, kl), "Black")
        s.line((cw * 0.2, ch * 0.08 + 70, cw * 0.25, ch * 0.32), fill=c(YEL, kl), width=5)
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ paysplit
def v_paysplit(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (16, 34, 56), (8, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    rx, ry = cw * 0.2, ch * 0.55
    s.rounded_rectangle((rx - 150, ry - 90, rx + 150, ry + 150), 20, fill=c((90, 100, 124)))
    s.rounded_rectangle((rx - 120, ry - 60, rx + 120, ry + 10), 10, fill=c((20, 40, 30)))
    text(s, (rx, ry - 25), "SALES", 34, c(GRN), "Black")
    text(s, (rx, ry + 210), v.get("src", "EVERY DOLLAR SOLD"), 32, c(DIM), "Black")
    buckets = v.get("buckets", [["RENT", "% OF SALES"], ["ROYALTY", "5% (NEW)"]])
    bx = cw * 0.72
    for i, (lab, sub) in enumerate(buckets):
        k = appear(t, ET(v, i, 0.4 + i * dur * 0.35), 0.4)
        y = ch * (0.3 + 0.4 * i)
        s.polygon([(bx - 160, y - 70), (bx + 160, y - 70), (bx + 125, y + 70), (bx - 125, y + 70)], fill=c((60, 74, 100), max(0.3, k)), outline=c(YEL, k), width=5)
        text(s, (bx, y - 10), lab, 40, c(WH, max(0.3, k)), "Black")
        text(s, (bx, y + 40), sub, 28, c(YEL, k), "Black")
        if k > 0:
            for j in range(5):
                u = ((t - ET(v, i, 0.4 + i * dur * 0.35)) * 0.7 + j / 5.0) % 1.0
                x = rx + 150 + (bx - 170 - rx - 150) * u
                yy = ry - 30 + (y - ry + 30) * u - math.sin(u * math.pi) * 80
                coin(s, x, yy, 20, k)
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ pressure
def v_pressure(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (16, 34, 56), (8, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    base = ch * 0.86
    sq = 0.04 * math.sin(t * 6) * appear(t, ET(v, 0, 0.4), 0.4)
    restaurant(s, cw * 0.42, base, 460 * (1 - sq))
    text(s, (cw * 0.42, base + 50), "FRANCHISEE", 32, c(OR), "Black")
    costs = v.get("costs", ["BEEF", "WAGES", "PACKAGING"])
    for i, lab in enumerate(costs):
        k = appear(t, ET(v, 0, 0.4) + i * 0.3, 0.4)
        y = ch * (0.48 + 0.12 * i)
        x1 = cw * 0.06 + 30 * math.sin(t * 6 + i)
        s.polygon([(x1, y - 22), (x1 + 70, y - 22), (x1 + 70, y - 40), (x1 + 110, y), (x1 + 70, y + 40), (x1 + 70, y + 22), (x1, y + 22)], fill=c(RD, k))
        text(s, (x1 + 130, y), lab, 30, c(RD, k), "Black", anchor="lm")
    kt = appear(t, ET(v, 1, dur * 0.4), 0.5)
    tx = cw * 0.8
    tower(s, tx, base, 230, 480, v.get("owner", "LANDLORD"), max(0.35, kt))
    if kt > 0:
        for j in range(6):
            u = (t * 0.5 + j / 6.0) % 1.0
            x = cw * 0.5 + (tx - 130 - cw * 0.5) * u
            y = base - 300 - math.sin(u * math.pi) * 140
            coin(s, x, y, 18, kt)
        text(s, (cw * 0.6, ch * 0.18), v.get("flow", "RENT: % OF SALES"), 38, c(YEL, kt), "Black")
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ pctrent
def v_pctrent(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (16, 34, 56), (8, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    s0, s1 = v.get("sales", [100, 140]); pct = v.get("pct", 10)
    k0 = appear(t, ET(v, 0, 0.3), 0.5)
    u = ease(clamp((t - ET(v, 1, dur * 0.35)) / 1.6))
    sales = s0 + (s1 - s0) * u
    x0, x1 = cw * 0.08, cw * 0.84
    y = ch * 0.42; hb = 120
    wid = (x1 - x0) * sales / (s1 * 1.05) * ease(k0)
    s.rounded_rectangle((x0, y - hb / 2, x0 + wid, y + hb / 2), 18, fill=c(GRN, k0))
    rw = wid * pct / 100
    s.rounded_rectangle((x0 + wid - rw, y - hb / 2, x0 + wid, y + hb / 2), 18, fill=c(YEL, k0))
    text(s, (x0, y - hb / 2 - 40), f"SALES: ${sales:,.0f}", 42, c(WH, k0), "Black", anchor="lm")
    text(s, (x0 + wid - rw / 2, y + hb / 2 + 44), f"RENT ({pct}%): ${sales * pct / 100:,.0f}", 40, c(YEL, k0), "Black")
    if u > 0:
        text(s, (cw * 0.46, ch * 0.8), v.get("note", "PRICES UP → RENT UP"), 50, c(YEL, appear(t, ET(v, 1, dur * 0.35) + 0.8, 0.4)), "Black", stroke=3)
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


VISUALS = {k[2:]: f for k, f in dict(globals()).items() if k.startswith("v_")}

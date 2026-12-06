"""Animated scenes for Runway Logic 04 (why airport food costs so much). Drawn in code, no footage.

    checkpoint  side view: landside shop | security arch | airside shop; the same item's price tag jumps after security
                (prices, labels, chip "EXAMPLE"); mode "walk" sends a traveler through the arch
    delivery    night: a truck unloads boxes into an x-ray tunnel one by one (caption); mode "small": a tiny storeroom
                fills up and a second small truck arrives instead of one big one
    badge       a worker silhouette gets an ID badge stamped with a fingerprint check; mode "wage": a big hourly wage tag
    salesplit   a sale receipt; a slice of every sale flies to the AIRPORT building (pct range label);
                mode "mag": two bars "% OF SALES" vs "MINIMUM PER YEAR", the bigger one wins
    streetcap   two storefronts: STREET price vs AIRPORT price; a ceiling line at street + markup the airport price can't pass
    bottle      an empty bottle rides through the scanner (OK), then fills at a water fountain
Common keys: "at" (anchor words -> element times), "title", "tag" (mascot expression).
"""
import math

from PIL import Image, ImageDraw

from tools.explainer.anim import F, clamp, ease, appear, ET, c, mix, text, card, paste_card, bg
from tools.explainer.anim_avi import person_icon, dashed

CY = (79, 195, 247)
OR = (255, 140, 40)
RD = (255, 90, 90)
WH = (245, 248, 252)
DIM = (160, 172, 188)
GRN = (110, 230, 160)
YEL = (255, 206, 84)
INK = (10, 14, 24)
FLOOR = (52, 60, 78)


def title(s, cw, t, v, y=52):
    if v.get("title"):
        text(s, (cw / 2, y), v["title"], 40, c(WH, appear(t, 0.1, 0.4)), "Black", stroke=4)


def chip(s, x, y, label, a=1.0, col=YEL):
    f = F(26, "Black"); w = f.getlength(label)
    s.rounded_rectangle((x - w / 2 - 16, y - 20, x + w / 2 + 16, y + 20), 12, fill=c(col, a))
    text(s, (x, y), label, 26, c(INK, a), "Black")


def check(s, x, y, sz, a=1.0, col=GRN):
    s.line((x - sz * 0.45, y, x - sz * 0.12, y + sz * 0.32, x + sz * 0.5, y - sz * 0.38), fill=c(col, a), width=max(4, int(sz * 0.16)), joint="curve")


def tag(s, x, y, w, label, a=1.0, col=YEL, txt=INK, size=None):
    h = w * 0.5
    size = size or min(h * 0.55, (w - h * 0.5) / max(1, F(100, "Black").getlength(label) / 100) * 0.9)
    s.polygon([(x - w / 2, y), (x - w / 2 + h * 0.4, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2 + h * 0.4, y + h / 2)], fill=c(col, a))
    s.ellipse((x - w / 2 + h * 0.2, y - h * 0.1, x - w / 2 + h * 0.4, y + h * 0.1), fill=c(INK, a))
    text(s, (x + h * 0.2, y), label, size, c(txt, a), "Black")


def sandwich(s, x, y, w, a=1.0):
    s.polygon([(x - w / 2, y), (x + w / 2, y), (x, y - w * 0.62)], fill=c((232, 196, 130), a))
    s.polygon([(x - w * 0.42, y - w * 0.08), (x + w * 0.42, y - w * 0.08), (x, y - w * 0.5)], fill=c((120, 200, 110), a))
    s.polygon([(x - w * 0.36, y - w * 0.14), (x + w * 0.36, y - w * 0.14), (x, y - w * 0.44)], fill=c((236, 120, 100), a))
    s.line((x - w / 2, y, x + w / 2, y), fill=c((180, 140, 80), a), width=4)


def shop(s, x, base, w, h, label, col, a=1.0):
    s.rectangle((x - w / 2, base - h, x + w / 2, base), fill=c(mix(col, (20, 26, 40), 0.55), a))
    for i in range(6):  # awning
        s.polygon([(x - w / 2 + i * w / 6, base - h), (x - w / 2 + (i + 1) * w / 6, base - h),
                   (x - w / 2 + (i + 0.5) * w / 6, base - h + 34)], fill=c(col if i % 2 == 0 else WH, a))
    s.rectangle((x - w / 2, base - h - 50, x + w / 2, base - h), fill=c(col, a))
    text(s, (x, base - h - 25), label, 30, c(INK, a), "Black")
    s.rectangle((x - w * 0.4, base - h * 0.42, x + w * 0.4, base - h * 0.36), fill=c((120, 90, 60), a))  # counter


def arch(s, x, base, h, a=1.0, glow=0.0):
    s.rounded_rectangle((x - 70, base - h, x - 40, base), 8, fill=c((150, 160, 180), a))
    s.rounded_rectangle((x + 40, base - h, x + 70, base), 8, fill=c((150, 160, 180), a))
    s.rounded_rectangle((x - 70, base - h - 30, x + 70, base - h + 10), 10, fill=c((110, 120, 140), a))
    if glow > 0:
        s.rectangle((x - 40, base - h + 10, x + 40, base), fill=c(GRN, 0.25 * glow * a))
    text(s, (x, base - h - 60), "SECURITY", 28, c(WH, a * 0.9), "Black")


def truck(s, x, base, w, col=(230, 234, 242), a=1.0, lights=True):
    s.rounded_rectangle((x - w * 0.5, base - w * 0.42, x + w * 0.18, base - w * 0.06), 8, fill=c(col, a))
    s.rounded_rectangle((x + w * 0.2, base - w * 0.3, x + w * 0.5, base - w * 0.06), 8, fill=c(mix(col, (60, 80, 120), 0.4), a))
    s.rectangle((x + w * 0.3, base - w * 0.26, x + w * 0.46, base - w * 0.17), fill=c((150, 200, 240), a))
    for wx in (-0.3, 0.32):
        s.ellipse((x + w * wx - w * 0.08, base - w * 0.14, x + w * wx + w * 0.08, base + w * 0.02), fill=c(INK, a))
    if lights:
        s.polygon([(x + w * 0.5, base - w * 0.14), (x + w * 0.95, base - w * 0.3), (x + w * 0.95, base + w * 0.02)], fill=c(YEL, 0.18 * a))


def box_(s, x, y, sz, a=1.0, col=(196, 150, 96)):
    s.rectangle((x - sz / 2, y - sz, x + sz / 2, y), fill=c(col, a), outline=c(mix(col, INK, 0.4), a), width=3)
    s.line((x - sz / 2, y - sz * 0.6, x + sz / 2, y - sz * 0.6), fill=c(mix(col, INK, 0.3), a), width=3)


# ================================================================ checkpoint
def v_checkpoint(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (24, 32, 52), (12, 16, 28)); s = ImageDraw.Draw(sc, "RGBA")
    base = ch * 0.8
    s.rectangle((0, base, cw, ch), fill=c(FLOOR))
    for i in range(14):
        s.line((i * cw / 14, base, i * cw / 14 - 60, ch), fill=c((70, 80, 100)), width=2)
    p0, p1 = v.get("prices", ["$2.50", "$5.00"])
    l0, l1 = v.get("labels", ["BEFORE SECURITY", "AFTER SECURITY"])
    shop(s, cw * 0.2, base, 330, 260, "SHOP", CY)
    shop(s, cw * 0.8, base, 330, 260, "SHOP", OR)
    k1 = appear(t, ET(v, 1, dur * 0.5), 0.35)
    arch(s, cw * 0.5, base, 300, glow=k1)
    text(s, (cw * 0.2, ch * 0.12), l0, 34, c(DIM), "Black")
    text(s, (cw * 0.8, ch * 0.12), l1, 34, c(DIM), "Black")
    item = v.get("item", "sandwich")
    for xx in (cw * 0.2, cw * 0.8):
        if item == "sandwich":
            sandwich(s, xx, base - 120, 110)
        else:
            s.rounded_rectangle((xx - 22, base - 220, xx + 22, base - 110), 12, fill=c((150, 210, 250), 0.9))
            s.rectangle((xx - 12, base - 236, xx + 12, base - 220), fill=c((40, 120, 220)))
    k0 = appear(t, ET(v, 0, 0.3), 0.35)
    if p0:
        tag(s, cw * 0.2, ch * 0.28, 210, p0, k0, col=GRN)
    if k1 > 0 and p1:
        sz = 1 + 0.3 * (1 - k1)
        tag(s, cw * 0.8, ch * 0.28, 230 * sz, p1, k1, col=RD, txt=WH)
    if v.get("mode") == "walk":
        u = (t * 0.22) % 1.0
        person_icon(s, cw * (0.08 + 0.84 * u), base - 2, 120, (200, 206, 220), 0.9)
    if v.get("diff"):
        kd = appear(t, ET(v, 2, dur * 0.75), 0.4)
        dashed(s, (cw * 0.3, ch * 0.42), (cw * 0.7, ch * 0.42), YEL, kd, w=6)
        text(s, (cw * 0.5, ch * 0.36), v["diff"], 40, c(YEL, kd), "Black", stroke=3)
    paste_card(img, sc, box, 1.0)


# ================================================================ delivery
def v_delivery(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (10, 14, 34), (22, 28, 52)); s = ImageDraw.Draw(sc, "RGBA")
    for i in range(40):  # stars
        x = (i * 397) % cw; y = (i * 151) % int(ch * 0.45)
        s.ellipse((x, y, x + 3, y + 3), fill=c(WH, 0.3 + 0.3 * math.sin(t * 2 + i)))
    s.ellipse((cw * 0.86, ch * 0.08, cw * 0.86 + 70, ch * 0.08 + 70), fill=c((240, 236, 210)))
    base = ch * 0.82
    s.rectangle((0, base, cw, ch), fill=c((36, 40, 54)))
    mode = v.get("mode", "screen")
    if mode == "screen":
        tx = cw * 0.18 - cw * 0.4 * (1 - appear(t, 0.0, 1.0))
        truck(s, tx, base, 300)
        # x-ray tunnel
        x0, x1 = cw * 0.45, cw * 0.68
        s.rectangle((x0 - 80, base - 30, x1 + 160, base - 10), fill=c((90, 96, 110)))  # belt
        s.rounded_rectangle((x0, base - 220, x1, base - 10), 20, fill=c((120, 130, 150)))
        s.rectangle((x0 + 20, base - 190, x1 - 20, base - 30), fill=c((30, 40, 60)))
        text(s, ((x0 + x1) / 2, base - 250), "X-RAY", 34, c(WH), "Black")
        n = 5
        start = ET(v, 0, 0.6)
        for i in range(n):
            u = clamp((t - start - i * 0.7) / 2.4)
            if u <= 0:
                continue
            bx = x0 - 60 + (x1 + 120 - (x0 - 60)) * u
            inside = x0 < bx < x1
            box_(s, bx, base - 30, 70, 1.0, (120, 220, 255) if inside else (196, 150, 96))
            if u >= 1:
                check(s, x1 + 120, base - 140, 60, appear(t, start + i * 0.7 + 2.4, 0.2))
        cap = v.get("caption", "EVERY BOX IS SCREENED")
        text(s, (cw * 0.5, ch * 0.18), cap, 54, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
        text(s, (cw * 0.5, ch * 0.18 + 60), v.get("sub", "OFTEN AT NIGHT, WHEN TERMINALS ARE QUIET"), 30, c(YEL, appear(t, ET(v, 1, dur * 0.5), 0.4)), "Black")
    else:
        # tiny storeroom filling up; small trucks arrive again and again
        rx, ry, rw, rh = cw * 0.1, ch * 0.3, 380, 360
        s.rectangle((rx, ry, rx + rw, ry + rh), outline=c(WH), width=6)
        text(s, (rx + rw / 2, ry - 34), "STOREROOM BEHIND SECURITY", 30, c(WH), "Black")
        k = clamp((t - ET(v, 0, 0.3)) / max(1.0, dur * 0.4))
        nb = int(12 * k)
        for i in range(nb):
            box_(s, rx + 50 + (i % 4) * 90, ry + rh - 10 - (i // 4) * 100, 80)
        if nb >= 12:
            chip(s, rx + rw / 2, ry + rh / 2, "FULL", 1.0, RD)
        for j in range(3):
            u = ((t - ET(v, 1, dur * 0.45)) * 0.35 - j / 3) % 1.0 if t > ET(v, 1, dur * 0.45) else -1
            if u >= 0:
                truck(s, cw * (1.1 - 0.7 * u), base, 160, lights=False)
        text(s, (cw * 0.7, ch * 0.2), v.get("caption", "SMALL, FREQUENT DELIVERIES"), 48, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
        text(s, (cw * 0.7, ch * 0.2 + 56), v.get("sub", "INSTEAD OF CHEAP BULK ORDERS"), 30, c(YEL, appear(t, 0.6, 0.4)), "Black")
    paste_card(img, sc, box, 1.0)


# ================================================================ badge
def v_badge(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (20, 28, 46), (10, 12, 24)); s = ImageDraw.Draw(sc, "RGBA")
    if v.get("mode") == "wage":
        k = appear(t, ET(v, 0, 0.3), 0.6)
        val = v.get("value", 21.25) * ease(clamp((t - ET(v, 0, 0.3)) / 1.2))
        tag(s, cw * 0.42, ch * 0.48, 760, f"${val:.2f}", k, col=GRN, size=170)
        text(s, (cw * 0.42 + 60, ch * 0.48 + 250), "PER HOUR · MINIMUM", 40, c(WH, k), "Black")
        text(s, (cw * 0.4, ch * 0.13), v.get("label", "AIRPORT MINIMUM WAGE · JFK · LGA · EWR · 2026"), 36, c(DIM, appear(t, 0.1, 0.4)), "Black")
        paste_card(img, sc, box, 1.0)
        return
    person_icon(s, cw * 0.3, ch * 0.86, 420, (170, 180, 200))
    kb = appear(t, ET(v, 0, 0.4), 0.5)
    bx, by = cw * 0.3, ch * 0.62 + (1 - kb) * 120
    s.rounded_rectangle((bx - 90, by - 120, bx + 90, by + 120), 18, fill=c(WH, kb), outline=c(CY, kb), width=6)
    s.rectangle((bx - 90, by - 120, bx + 90, by - 70), fill=c(CY, kb))
    text(s, (bx, by - 95), "AIRSIDE", 26, c(INK, kb), "Black")
    s.ellipse((bx - 40, by - 55, bx + 40, by + 25), fill=c((150, 160, 180), kb))
    s.rectangle((bx - 60, by + 45, bx + 60, by + 60), fill=c((200, 206, 220), kb))
    s.rectangle((bx - 60, by + 75, bx + 30, by + 90), fill=c((200, 206, 220), kb))
    kf = appear(t, ET(v, 1, dur * 0.5), 0.5)
    fx, fy = cw * 0.68, ch * 0.45
    for r in range(8):
        s.arc((fx - 30 - r * 16, fy - 40 - r * 20, fx + 30 + r * 16, fy + 40 + r * 20), 200, 520, fill=c(CY, kf * (0.9 - r * 0.07)), width=6)
    text(s, (fx, fy + 230), v.get("caption", "FINGERPRINT BACKGROUND CHECK"), 40, c(WH, kf), "Black")
    if kf >= 1:
        check(s, fx + 220, fy - 150, 100, appear(t, ET(v, 1, dur * 0.5) + 0.6, 0.2))
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ salesplit
def v_salesplit(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (22, 30, 48), (10, 12, 24)); s = ImageDraw.Draw(sc, "RGBA")
    if v.get("mode") == "mag":
        labs = v.get("labels", ["% OF SALES", "MINIMUM PER YEAR"])
        vals = v.get("values", [0.7, 1.0])
        for i, (lab, val) in enumerate(zip(labs, vals)):
            k = ease(clamp((t - ET(v, i, 0.3 + i * 0.8)) / 0.9))
            x = cw * (0.32 + i * 0.3); hh = ch * 0.55 * val * k
            win = i == vals.index(max(vals))
            s.rounded_rectangle((x - 110, ch * 0.82 - hh, x + 110, ch * 0.82), 16, fill=c(OR if win else (100, 110, 130)))
            text(s, (x, ch * 0.9), lab, 34, c(WH), "Black")
        text(s, (cw * 0.5, ch * 0.12), v.get("head", "TWO WAYS TO PAY THE AIRPORT"), 46, c(WH, appear(t, 0.0, 0.3)), "Black", stroke=3)
        kw = appear(t, ET(v, 2, dur * 0.7), 0.4)
        text(s, (cw * 0.5, ch * 0.22), v.get("caption", "THE AIRPORT GETS WHICHEVER IS BIGGER"), 40, c(YEL, kw), "Black", stroke=3)
        paste_card(img, sc, box, 1.0)
        return
    # receipt on the left
    rx, ry = cw * 0.22, ch * 0.16
    s.rectangle((rx - 160, ry, rx + 160, ry + 470), fill=c(WH))
    for i in range(10):
        s.polygon([(rx - 160 + i * 32, ry + 470), (rx - 144 + i * 32, ry + 490), (rx - 128 + i * 32, ry + 470)], fill=c(WH))
    text(s, (rx, ry + 50), "RECEIPT", 36, c(INK), "Black")
    for i in range(4):
        s.rectangle((rx - 120, ry + 110 + i * 50, rx + 40 - (i % 2) * 50, ry + 126 + i * 50), fill=c((200, 204, 214)))
    text(s, (rx, ry + 400), v.get("total", "$16.00"), 64, c(INK), "Black")
    # airport building on the right
    bxx, base = cw * 0.76, ch * 0.78
    s.rectangle((bxx - 200, base - 200, bxx + 200, base), fill=c((60, 74, 104)))
    s.polygon([(bxx - 230, base - 200), (bxx, base - 300), (bxx + 230, base - 200)], fill=c((80, 96, 130)))
    for i in range(5):
        s.rectangle((bxx - 170 + i * 70, base - 150, bxx - 130 + i * 70, base - 60), fill=c((150, 200, 240), 0.7))
    text(s, (bxx, base + 40), "AIRPORT", 38, c(WH), "Black")
    st = ET(v, 0, 0.6)
    for q in range(6):
        u = clamp((t - st - q * 0.35) / 1.1)
        if 0 < u < 1:
            x = rx + 170 + (bxx - 200 - rx - 170) * u; y = ry + 300 - math.sin(u * math.pi) * 180
            s.ellipse((x - 26, y - 26, x + 26, y + 26), fill=c(YEL), outline=c((180, 130, 20)), width=4)
            text(s, (x, y), "$", 30, c((120, 80, 10)), "Black")
    k = appear(t, st + 0.4, 0.4)
    text(s, (cw * 0.5, ch * 0.1), v.get("pct", "≈ 10–18% OF EVERY SALE"), 54, c(YEL, k), "Black", stroke=4)
    if v.get("sub"):
        text(s, (cw * 0.5, ch * 0.1 + 60), v["sub"], 30, c(DIM, k), "Black")
    paste_card(img, sc, box, 1.0)


# ================================================================ streetcap
def v_streetcap(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (22, 30, 50), (10, 12, 24)); s = ImageDraw.Draw(sc, "RGBA")
    street, mark = v.get("street", 10.0), v.get("markup", 15)
    cap = street * (1 + mark / 100)
    base = ch * 0.86
    yv = lambda val: base - (base - ch * 0.2) * val / (cap * 1.5)
    ks = appear(t, ET(v, 0, 0.3), 0.6)
    hs = (base - yv(street)) * ease(ks)
    s.rounded_rectangle((cw * 0.18, base - hs, cw * 0.36, base), 14, fill=c(CY))
    text(s, (cw * 0.27, base - hs + 50), f"${street:.2f}", 48, c(INK, ks), "Black")
    text(s, (cw * 0.27, base + 34), "SAME ITEM IN TOWN", 28, c(DIM), "Black")
    kc = appear(t, ET(v, 1, dur * 0.4), 0.5)
    yc = yv(cap)
    if kc > 0:
        dashed(s, (cw * 0.1, yc), (cw * 0.1 + cw * 0.75 * kc, yc), RD, 1.0, w=8)
        text(s, (cw * 0.9, yc - 34), f"LIMIT: STREET + {mark}%", 36, c(RD, kc), "Black", anchor="rm")
    ka = appear(t, ET(v, 2, dur * 0.6), 0.6)
    try_v = cap * 1.35
    if ka > 0:
        u = ease(clamp((t - ET(v, 2, dur * 0.6)) / 1.0))
        top = base - (base - yv(try_v)) * u
        top = max(top, yc) if u > 0.6 else top
        bounce = math.sin(clamp((t - ET(v, 2, dur * 0.6) - 1.0) / 0.5) * math.pi) * 14
        hh = base - max(top, yc) + (bounce if top <= yc else 0)
        s.rounded_rectangle((cw * 0.5, base - hh, cw * 0.68, base), 14, fill=c(OR))
        text(s, (cw * 0.59, base - hh + 50), f"MAX ${cap:.2f}", 44, c(INK, ka), "Black")
        text(s, (cw * 0.59, base + 34), "AIRPORT SHOP", 28, c(DIM), "Black")
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ bottle
def v_bottle(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (22, 32, 52), (10, 14, 26)); s = ImageDraw.Draw(sc, "RGBA")
    base = ch * 0.78
    s.rectangle((0, base, cw, ch), fill=c(FLOOR))
    x0, x1 = cw * 0.18, cw * 0.4
    s.rectangle((x0 - 120, base - 30, x1 + 120, base - 10), fill=c((90, 96, 110)))
    s.rounded_rectangle((x0, base - 200, x1, base - 10), 20, fill=c((120, 130, 150)))
    s.rectangle((x0 + 20, base - 170, x1 - 20, base - 30), fill=c((30, 40, 60)))
    text(s, ((x0 + x1) / 2, base - 230), "SCANNER", 30, c(WH), "Black")
    # fountain
    fx = cw * 0.78
    s.rounded_rectangle((fx - 80, base - 260, fx + 80, base), 14, fill=c((170, 180, 196)))
    s.rounded_rectangle((fx - 100, base - 300, fx + 100, base - 250), 14, fill=c((140, 150, 170)))
    text(s, (fx, base + 40), "WATER FOUNTAIN", 28, c(DIM), "Black")
    st = ET(v, 0, 0.3)
    u = ease(clamp((t - st) / 2.0))
    bx = x0 - 160 + (fx - 40 - x0 + 160) * u
    by = base - 30 if bx < x1 + 120 else base - 30 - (bx - x1 - 120) / (fx - x1 - 160) * 230
    by = max(by, base - 260)
    fill = clamp((t - ET(v, 1, st + 2.4)) / 1.5)
    s.rounded_rectangle((bx - 26, by - 130, bx + 26, by), 14, outline=c(WH), width=5, fill=c((40, 50, 70), 0.3))
    if fill > 0:
        s.rounded_rectangle((bx - 21, min(by - 125 * fill, by - 30), bx + 21, by - 5), 12, fill=c((80, 170, 250), 0.9))
        s.line((fx + 40, base - 250, bx, by - 130), fill=c((80, 170, 250), 0.8 * (fill < 1)), width=6)
    s.rectangle((bx - 14, by - 148, bx + 14, by - 130), fill=c((40, 120, 220)))
    if u > 0.45:
        ka = appear(t, st + 0.9, 0.3)
        text(s, ((x0 + x1) / 2 - 30, ch * 0.24), "EMPTY = OK", 44, c(GRN, ka), "Black", stroke=3)
        check(s, (x0 + x1) / 2 + 150, ch * 0.24, 50, ka)
    if fill > 0:
        text(s, (fx, ch * 0.18), v.get("caption", "REFILL FOR FREE"), 48, c(CY, fill), "Black", stroke=3)
    paste_card(img, sc, box, 1.0)


VISUALS = {k[2:]: f for k, f in dict(globals()).items() if k.startswith("v_")}

"""Animated scenes for Runway Logic 05 (where your checked bag goes). Drawn in code, no footage.

    bagtag       suitcase + bag tag. mode "wrap": a tag loops round the handle, big airport code (code);
                 mode "zoom": the tag card close up, barcode + 10-digit number, linked to NAME / FLIGHTS / FINAL AIRPORT;
                 mode "scan": the bag rides a belt through a laser scanner ring, the barcode is read (green check)
    trackpoints  four tracking points on a line (labels); a bag hops from point to point; mode "located": all lit + phone card
    beltmaze     top-down baggage system: CHECK-IN -> SCANNER -> SORTER -> CARTS -> PLANE on a winding belt.
                 focus (station index) highlights one station; mode "trip" one bag + running clock (minutes);
                 mode "inspect": a bag is pulled to INSPECTION; mode "sort": many bags split onto flight belts;
                 mode "wrong": one bag goes down a red branch
    ramp         side view: a cart train drives to the plane, a belt loader carries bags into the hold (counter)
    transfer     top view: plane A at one gate, plane B far away; a bag races a connection clock; mode "miss": B leaves
    onein        250 small bags in a grid, one red: "about 1 in 250" (label, sub)
    refund       mode default: a clock runs to the limit, the BAG FEE tag flies back to a wallet with a REFUND stamp;
                 mode "limits": three timeline bars 12 h / 15 h / 30 h
Common keys: "at" (anchor words -> element times), "title", "tag" (mascot expression).
Keep the bottom-right corner clear for the mascot.
"""
import math

from PIL import ImageDraw

from tools.explainer.anim import F, clamp, ease, appear, ET, c, mix, text, card, paste_card, bg
from tools.explainer.anim_avi import plane_top, plane_side, dashed
from tools.explainer.anim_airport import check, tag, title

CY = (79, 195, 247)
OR = (255, 140, 40)
RD = (255, 90, 90)
WH = (245, 248, 252)
DIM = (160, 172, 188)
GRN = (110, 230, 160)
YEL = (255, 206, 84)
INK = (10, 14, 24)
BELT = (58, 66, 86)
BAGC = [(70, 140, 220), (230, 110, 70), (120, 200, 140), (200, 120, 210), (240, 200, 80)]


def suitcase(s, x, y, w, col=(70, 140, 220), a=1.0, handle=True):
    """Upright suitcase, bottom centre at (x, y)."""
    h = w * 1.25
    if handle:
        s.rounded_rectangle((x - w * 0.18, y - h - w * 0.2, x + w * 0.18, y - h + 4), int(w * 0.08), outline=c((40, 44, 56), a), width=max(3, int(w * 0.06)))
    s.rounded_rectangle((x - w / 2, y - h, x + w / 2, y), int(w * 0.14), fill=c(col, a))
    for k in (-0.22, 0.22):
        s.line((x + w * k, y - h + w * 0.1, x + w * k, y - w * 0.1), fill=c(mix(col, (0, 0, 0), 0.3), a), width=max(2, int(w * 0.05)))
    for k in (-0.32, 0.32):
        s.ellipse((x + w * k - w * 0.07, y - w * 0.04, x + w * k + w * 0.07, y + w * 0.1), fill=c((30, 34, 44), a))


def bag_top(s, x, y, sz, col, a=1.0):
    s.rounded_rectangle((x - sz * 0.6, y - sz * 0.4, x + sz * 0.6, y + sz * 0.4), int(sz * 0.15), fill=c(col, a))
    s.line((x - sz * 0.2, y - sz * 0.4, x + sz * 0.2, y - sz * 0.4), fill=c((30, 34, 44), a), width=max(2, int(sz * 0.12)))


def barcode(s, x0, y0, w, h, a=1.0, seed=7):
    xx = x0; i = 0
    while xx < x0 + w:
        bw = 3 + ((seed * (i + 3) * 37) % 5) * 2
        if i % 2 == 0:
            s.rectangle((xx, y0, min(xx + bw, x0 + w), y0 + h), fill=c(INK, a))
        xx += bw; i += 1


def clock(s, x, y, r, frac, label=None, a=1.0, col=YEL):
    s.ellipse((x - r, y - r, x + r, y + r), fill=c((20, 26, 40), a), outline=c(WH, a), width=5)
    if frac > 0:
        s.pieslice((x - r + 8, y - r + 8, x + r - 8, y + r - 8), -90, -90 + 360 * clamp(frac), fill=c(col, 0.45 * a))
    ang = -math.pi / 2 + 2 * math.pi * frac
    s.line((x, y, x + math.cos(ang) * r * 0.8, y + math.sin(ang) * r * 0.8), fill=c(WH, a), width=6)
    s.ellipse((x - 8, y - 8, x + 8, y + 8), fill=c(WH, a))
    if label:
        text(s, (x, y + r + 40), label, 38, c(col, a), "Black", stroke=3)


def glow_ring(s, x, y, r, t, a, col=YEL):
    pr = r + 8 * math.sin(t * 5)
    s.ellipse((x - pr, y - pr, x + pr, y + pr), outline=c(col, a), width=6)


# ================================================================ bagtag
def tag_card(s, x, y, w, code, a=1.0, num=True):
    h = w * 0.62
    s.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 18, fill=c((250, 250, 244), a))
    s.rectangle((x - w / 2, y - h / 2, x - w / 2 + w * 0.06, y + h / 2), fill=c(OR, a))
    text(s, (x, y - h * 0.22), code, w * 0.2, c(INK, a), "Black")
    barcode(s, x - w * 0.36, y + h * 0.02, w * 0.72, h * 0.24, a)
    if num:
        text(s, (x, y + h * 0.38), "0 016 482913", w * 0.065, c(INK, a), "Bold")


def v_bagtag(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (26, 34, 56), (12, 16, 28)); s = ImageDraw.Draw(sc, "RGBA")
    mode = v.get("mode", "wrap"); code = v.get("code", "ORD")
    if mode == "wrap":
        base = ch * 0.88
        s.rectangle((0, base, cw, ch), fill=c((46, 54, 72)))
        suitcase(s, cw * 0.32, base, 300, BAGC[0])
        k0 = appear(t, ET(v, 0, 0.3), 0.6)
        hx, hy = cw * 0.32, base - 375 - 60
        if k0 > 0:  # strap from handle to the tag
            tx, ty = cw * 0.32 + (cw * 0.62 - cw * 0.32) * ease(k0), ch * 0.4
            s.line((hx, hy, tx - 130, ty), fill=c(OR), width=12)
            s.ellipse((hx - 22, hy - 22, hx + 22, hy + 22), outline=c(OR), width=10)
            tag_card(s, tx, ty, 360 * (0.6 + 0.4 * k0), code, k0)
        k1 = appear(t, ET(v, 1, dur * 0.5), 0.5)
        if k1 > 0:
            text(s, (cw * 0.62, ch * 0.72), v.get("caption", "YOUR BAG'S PASSPORT"), 46, c(YEL, k1), "Black", stroke=3)
    elif mode == "zoom":
        tag_card(s, cw * 0.32, ch * 0.5, 620, code)
        k0 = appear(t, ET(v, 0, 0.3), 0.4)
        s.rounded_rectangle((cw * 0.32 - 215, ch * 0.5 + 118, cw * 0.32 + 215, ch * 0.5 + 176), 10, outline=c(YEL, k0), width=6)
        items = v.get("items", ["YOUR NAME", "YOUR FLIGHTS", "FINAL AIRPORT"])
        for i, lab in enumerate(items):
            k = appear(t, ET(v, i + 1, 0.8 + i * dur * 0.2), 0.4)
            if k <= 0:
                continue
            yy = ch * (0.26 + 0.24 * i)
            dashed(s, (cw * 0.32 + 220, ch * 0.5 + 147), (cw * 0.62, yy), YEL, k, w=4)
            s.rounded_rectangle((cw * 0.62, yy - 40, cw * 0.9, yy + 40), 20, fill=c((34, 44, 68), k), outline=c(CY, k), width=4)
            text(s, (cw * 0.76, yy), lab, 36, c(WH, k), "Black")
    else:  # scan
        base = ch * 0.78
        s.rectangle((0, base, cw, base + 40), fill=c(BELT))
        for i in range(24):
            xx = (i * 90 + t * 160) % (cw + 90) - 45
            s.line((xx, base + 8, xx + 20, base + 20, xx, base + 32), fill=c((90, 100, 124)), width=4)
        ax = cw * 0.5
        s.rounded_rectangle((ax - 150, base - 420, ax + 150, base), 40, outline=c((150, 160, 180)), width=26)
        u = clamp(t / max(1.0, dur * 0.85))
        bx = cw * 0.1 + cw * 0.72 * ease(u)
        suitcase(s, bx, base, 170, BAGC[1])
        tag_card(s, bx + 120, base - 120, 150, code, num=False)
        kr = appear(t, ET(v, 0, dur * 0.35), 0.3)
        read = abs(bx - ax) < 220 and kr > 0
        for k in range(5):
            y = base - 380 + k * 80
            s.line((ax - 124, y, ax + 124, y + 30 * math.sin(t * 9 + k)), fill=c(RD, 0.55 if read else 0.25), width=4)
        kd = appear(t, ET(v, 1, dur * 0.6), 0.35)
        if kd > 0:
            s.rounded_rectangle((cw * 0.64, ch * 0.08, cw * 0.94, ch * 0.24), 24, fill=c((30, 60, 46), kd), outline=c(GRN, kd), width=5)
            check(s, cw * 0.68, ch * 0.16, 56, kd)
            text(s, (cw * 0.81, ch * 0.16), v.get("result", "TAG READ"), 42, c(GRN, kd), "Black")
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ trackpoints
def v_trackpoints(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (22, 30, 52), (10, 12, 24)); s = ImageDraw.Draw(sc, "RGBA")
    labs = v.get("labels", ["CHECK-IN", "LOADING", "TRANSFER", "ARRIVAL"]); n = len(labs)
    y = ch * 0.48; x0, x1 = cw * 0.1, cw * 0.9
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    s.line((x0, y, x1, y), fill=c(BELT), width=14)
    located = v.get("mode") == "located"
    times = [0.0 if located else ET(v, i, 0.4 + i * dur * 0.75 / n) for i in range(n)]
    lit = 0
    for i, (xx, lab) in enumerate(zip(xs, labs)):
        k = appear(t, times[i], 0.35)
        if k > 0.5:
            lit = i
        s.ellipse((xx - 42, y - 42, xx + 42, y + 42), fill=c(mix((40, 48, 66), GRN, k)), outline=c(WH, 0.6), width=4)
        if k > 0:
            check(s, xx, y, 40, k, col=INK)
        text(s, (xx, y + 90), lab, 36, c(mix(DIM, WH, k)), "Black")
        text(s, (xx, y - 90), "SCAN", 26, c(GRN, k), "Black")
    if not located:
        k_prev = [appear(t, tt, 0.35) for tt in times]
        pos = xs[0]
        for i in range(1, n):
            pos = xs[i - 1] + (xs[i] - xs[i - 1]) * ease(clamp((t - (times[i] - 0.6)) / 0.6)) if t > times[i] - 0.6 else pos
            if t <= times[i] - 0.6:
                break
        if k_prev[0] > 0:
            suitcase(s, pos, y - 140, 70, BAGC[0], k_prev[0])
    else:
        k = appear(t, ET(v, 1, dur * 0.4), 0.4)
        s.rounded_rectangle((cw * 0.36, ch * 0.66, cw * 0.64, ch * 0.92), 30, fill=c((30, 40, 62), k), outline=c(CY, k), width=5)
        check(s, cw * 0.41, ch * 0.79, 50, k)
        text(s, (cw * 0.53, ch * 0.79), v.get("result", "BAG LOCATED"), 40, c(WH, k), "Black")
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ beltmaze
STATIONS = [("CHECK-IN", (0.12, 0.3)), ("SCANNER", (0.36, 0.3)), ("SORTER", (0.36, 0.68)), ("CARTS", (0.62, 0.68)), ("PLANE", (0.62, 0.3))]


def _path(cw, ch):
    pts = [(0.12, 0.3), (0.36, 0.3), (0.36, 0.68), (0.62, 0.68), (0.62, 0.3), (0.80, 0.3)]
    return [(x * cw, y * ch) for x, y in pts]


def _along(pts, u):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(L); dd = clamp(u) * tot
    for i, l in enumerate(L):
        if dd <= l:
            k = dd / l
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
        dd -= l
    return pts[-1]


def belt(s, pts, t, w=46, col=BELT, chev=(92, 102, 128), a=1.0):
    for i in range(len(pts) - 1):
        s.line((pts[i], pts[i + 1]), fill=c(col, a), width=w)
    for p in pts:
        s.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=c(col, a))
    L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    n = int(L / 70)
    for j in range(n):
        u = ((j * 70 + t * 120) % L) / L
        x, y = _along(pts, u)
        s.ellipse((x - 4, y - 4, x + 4, y + 4), fill=c(chev, a))


def station(s, kind, x, y, label, a=1.0, hi=0.0, t=0.0):
    col = mix((90, 104, 134), YEL, hi)
    if kind == "CHECK-IN":
        s.rounded_rectangle((x - 80, y - 95, x + 80, y - 40), 12, fill=c(col, a))
    elif kind == "SCANNER":
        s.rounded_rectangle((x - 90, y - 70, x + 90, y + 70), 24, fill=c(col, a))
        s.rounded_rectangle((x - 52, y - 30, x + 52, y + 30), 14, fill=c((20, 24, 36), a))
    elif kind == "SORTER":
        s.polygon([(x, y - 90), (x + 90, y), (x, y + 90), (x - 90, y)], fill=c(col, a))
        for k in (-24, 0, 24):
            s.line((x - 34, y + k, x + 34, y + k), fill=c(INK, a), width=8)
    elif kind == "CARTS":
        for k in range(3):
            s.rounded_rectangle((x - 120 + k * 82, y + 40, x - 50 + k * 82, y + 96), 8, fill=c(col, a))
    elif kind == "PLANE":
        plane_top(s, x + 150, y, 0, 120, mix((200, 208, 224), YEL, hi), a)
    if hi > 0:
        glow_ring(s, x, y, 120, t, hi * a)
    lx = x + (150 if kind == "PLANE" else 0)
    ly = y - 140 if kind in ("CHECK-IN", "SCANNER", "PLANE") else y + 150
    if kind == "SORTER":
        lx, ly = x + 190, y + 95
    text(s, (lx, ly), label, 34, c(mix(DIM, YEL, hi), a), "Black")


def v_beltmaze(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (24, 32, 52), (12, 16, 28)); s = ImageDraw.Draw(sc, "RGBA")
    mode = v.get("mode", "trip"); pts = _path(cw, ch)
    belt(s, pts, t)
    focus = v.get("focus")
    kf = appear(t, ET(v, 0, 0.3), 0.5)
    for i, (lab, (x, y)) in enumerate(STATIONS):
        station(s, lab, x * cw, y * ch, lab, hi=kf if focus == i else 0.0, t=t)
    if mode == "trip":
        u = clamp((t - 0.3) / max(1.0, dur * 0.85))
        x, y = _along(pts, u)
        bag_top(s, x, y, 54, BAGC[1])
        if v.get("minutes"):
            mins = int(round(v["minutes"] * ease(u)))
            clock(s, cw * 0.88, ch * 0.62, 90, ease(u) * 0.75, f"{mins} MIN")
    elif mode == "inspect":
        sx, sy = STATIONS[1][1][0] * cw, STATIONS[1][1][1] * ch
        side = [(sx, sy), (sx + cw * 0.14, sy), (sx + cw * 0.14, sy + ch * 0.2)]
        s.line((side[0], side[1]), fill=c(BELT), width=40); s.line((side[1], side[2]), fill=c(BELT), width=40)
        ki = appear(t, ET(v, 1, dur * 0.35), 0.4)
        for j in range(4):
            u = ((t * 0.12 + j * 0.25) % 1.0)
            x, y = _along(pts, u)
            if not (j == 0 and ki > 0):
                bag_top(s, x, y, 46, BAGC[(j + 2) % 5], 0.9)
        if ki > 0:
            x, y = _along(side, ease(clamp((t - ET(v, 1, dur * 0.35)) / 1.2)))
            bag_top(s, x, y, 54, RD)
            s.rounded_rectangle((side[2][0] - 140, side[2][1] + 40, side[2][0] + 140, side[2][1] + 110), 14, fill=c(RD, ki))
            text(s, (side[2][0], side[2][1] + 75), "INSPECTION", 32, c(WH, ki), "Black")
        kn = appear(t, ET(v, 2, dur * 0.7), 0.4)
        if kn > 0:
            nx, ny = cw * 0.86, ch * 0.62
            s.rounded_rectangle((nx - 150, ny - 110, nx + 150, ny + 110), 16, fill=c((250, 250, 244), kn))
            text(s, (nx, ny - 60), "NOTICE OF", 30, c(INK, kn), "Black")
            text(s, (nx, ny - 20), "BAGGAGE", 30, c(INK, kn), "Black")
            text(s, (nx, ny + 20), "INSPECTION", 30, c(INK, kn), "Black")
            for k in range(2):
                s.line((nx - 110, ny + 60 + k * 22, nx + 110, ny + 60 + k * 22), fill=c(DIM, kn), width=4)
    elif mode in ("sort", "wrong"):
        sx, sy = STATIONS[2][1][0] * cw, STATIONS[2][1][1] * ch
        outs = [[(sx, sy), (sx, sy + ch * 0.13)], [(sx, sy), (sx - cw * 0.2, sy)]]
        for o in outs:
            s.line((o[0], o[1]), fill=c(BELT), width=40)
        names = v.get("flights", ["FLT 123", "FLT 456", "FLT 789"])
        text(s, (pts[3][0] + 40, pts[3][1] + 210), names[0], 30, c(CY), "Black")
        text(s, (outs[0][1][0] - 150, outs[0][1][1]), names[1], 30, c(OR), "Black")
        text(s, (outs[1][1][0], outs[1][1][1] - 70), names[2], 30, c(GRN), "Black")
        ks = appear(t, ET(v, 1, dur * 0.3), 0.4)
        for j in range(6):
            ph = (t * 0.16 + j / 6.0) % 1.0
            route = j % 3
            pre = pts[:3]
            if ph < 0.5:
                x, y = _along(pre, ph / 0.5)
            else:
                post = [pts[2], pts[3], pts[4], pts[5]] if route == 0 or ks <= 0 else outs[route - 1]
                if mode == "wrong" and j == 0:
                    post = outs[0]
                x, y = _along(post, (ph - 0.5) / 0.5)
            colr = [CY, OR, GRN][route]
            if mode == "wrong" and j == 0:
                colr = RD
            bag_top(s, x, y, 46, colr)
        if mode == "wrong":
            kw = appear(t, ET(v, 2, dur * 0.55), 0.4)
            if kw > 0:
                ex, ey = outs[0][1]
                s.rounded_rectangle((ex - 170, ey + 40, ex + 170, ey + 110), 14, fill=c(RD, kw))
                text(s, (ex, ey + 75), v.get("wrong", "WRONG FLIGHT"), 32, c(WH, kw), "Black")
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ ramp
def v_ramp(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (40, 60, 96), (18, 24, 40)); s = ImageDraw.Draw(sc, "RGBA")
    base = ch * 0.84
    s.rectangle((0, base, cw, ch), fill=c((60, 66, 78)))
    for i in range(12):
        s.rectangle((i * cw / 12, base + 30, i * cw / 12 + 60, base + 38), fill=c(YEL, 0.6))
    plane_side(s, cw * 0.62, base - 250, 560, (226, 232, 242))
    hx, hy = cw * 0.62 + 250, base - 205  # hold door, ahead of the wing
    s.rectangle((hx - 50, hy - 40, hx + 50, hy + 30), fill=c((30, 36, 50)))
    lx0, ly0 = cw * 0.46, base - 40  # belt loader foot
    s.polygon([(lx0, ly0), (hx - 40, hy + 20), (hx - 40, hy + 48), (lx0, ly0 + 28)], fill=c(BELT))
    s.rectangle((lx0 - 40, base - 40, lx0 + 120, base - 6), fill=c(YEL))
    ka = appear(t, ET(v, 0, 0.2), 0.3)
    u = ease(clamp(t / max(1.0, dur * 0.35)))
    cx = -cw * 0.25 + (cw * 0.2 + cw * 0.25) * u  # cart train arrives
    for k in range(3):
        x = cx - k * 200
        s.rectangle((x - 80, base - 70, x + 80, base - 20), fill=c((120, 130, 150)))
        for j in range(3):
            if k * 3 + j >= int(12 * clamp((t - dur * 0.35) / (dur * 0.55))):
                s.rounded_rectangle((x - 70 + j * 48, base - 120, x - 30 + j * 48, base - 72), 6, fill=c(BAGC[(k + j) % 5]))
        s.ellipse((x - 70, base - 26, x - 40, base + 4), fill=c(INK)); s.ellipse((x + 40, base - 26, x + 70, base + 4), fill=c(INK))
    loaded = 0
    if t > dur * 0.35:
        per = (dur * 0.55) / 9
        loaded = min(9, int((t - dur * 0.35) / per))
        ph = ((t - dur * 0.35) % per) / per
        if loaded < 9:
            x = lx0 + (hx - 40 - lx0) * ph; y = ly0 + (hy + 10 - ly0) * ph
            s.rounded_rectangle((x - 22, y - 46, x + 22, y - 6), 6, fill=c(BAGC[loaded % 5]))
    k1 = appear(t, ET(v, 1, dur * 0.4), 0.4)
    if k1 > 0:
        s.rounded_rectangle((cw * 0.06, ch * 0.08, cw * 0.4, ch * 0.24), 24, fill=c((20, 26, 40), 0.85 * k1), outline=c(CY, k1), width=4)
        text(s, (cw * 0.23, ch * 0.16), f"{v.get('label', 'BAGS IN THE HOLD')}: {loaded}", 38, c(WH, k1), "Black")
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ transfer
def v_transfer(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (30, 38, 56), (16, 20, 32)); s = ImageDraw.Draw(sc, "RGBA")
    s.rounded_rectangle((cw * 0.04, ch * 0.4, cw * 0.96, ch * 0.56), 30, fill=c((70, 78, 96)))  # terminal
    text(s, (cw * 0.5, ch * 0.48), "TERMINAL", 40, c(DIM), "Black")
    ax, bx = cw * 0.14, cw * 0.72
    text(s, (ax + 100, ch * 0.2), "GATE A2", 32, c(CY), "Black", anchor="lm")
    text(s, (bx - 100, ch * 0.2), "GATE D40", 32, c(OR), "Black", anchor="rm")
    plane_top(s, ax, ch * 0.16, -math.pi / 2, 105, (220, 226, 238))
    miss = v.get("mode") == "miss"
    kl = appear(t, ET(v, 1, dur * 0.6), 1.2) if miss else 0.0
    plane_top(s, bx + cw * 0.3 * ease(kl), ch * 0.16 - ch * 0.05 * ease(kl), 0 if kl > 0 else -math.pi / 2, 105, (220, 226, 238))
    route = [(ax, ch * 0.3), (ax, ch * 0.7), (bx, ch * 0.7), (bx, ch * 0.3)]
    k0 = appear(t, ET(v, 0, 0.3), 0.4)
    for i in range(3):
        dashed(s, route[i], route[i + 1], YEL, 0.7 * k0, w=6)
    speed = 0.82 if miss else 1.0
    u = clamp((t - 0.4) / max(1.0, dur * 0.8)) * speed
    x, y = _along(route, u)
    bag_top(s, x, y, 56, RD if (miss and kl > 0.5) else BAGC[0])
    total = v.get("minutes", 45)
    left = max(0, int(round(total * (1 - clamp((t - 0.4) / max(1.0, dur * 0.8))))))
    clock(s, cw * 0.36, ch * 0.78, 60, 1 - left / total, None, col=RD if left < 10 else YEL)
    text(s, (cw * 0.36 + 90, ch * 0.78), f"{left} MIN TO GO", 40, c(RD if left < 10 else WH), "Black", anchor="lm")
    if miss and kl > 0.5:
        k = appear(t, ET(v, 1, dur * 0.6) + 0.6, 0.4)
        s.rounded_rectangle((cw * 0.6, ch * 0.62, cw * 0.84, ch * 0.74), 18, fill=c(RD, k))
        text(s, (cw * 0.72, ch * 0.68), "MISSED IT", 38, c(WH, k), "Black")
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


# ================================================================ onein
def v_onein(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (22, 30, 50), (10, 12, 24)); s = ImageDraw.Draw(sc, "RGBA")
    n = v.get("n", 250); cols = 25; rows = math.ceil(n / cols)
    sp = 52; x0 = cw / 2 - cols * sp / 2 + sp / 2; y0 = ch * 0.1
    shown = int(n * ease(clamp((t - 0.1) / 1.2)))
    hi = v.get("hi", 163)
    for j in range(shown):
        r, q = divmod(j, cols)
        x, y = x0 + q * sp, y0 + r * sp + 26
        if j == hi:
            continue
        s.rounded_rectangle((x - 14, y - 18, x + 14, y + 16), 5, fill=c(DIM, 0.55))
    ka = appear(t, ET(v, 0, 1.4), 0.3)
    if ka > 0:
        r, q = divmod(hi, cols)
        x, y = x0 + q * sp, y0 + r * sp + 26
        glow_ring(s, x, y, 32, t, ka, RD)
        s.rounded_rectangle((x - 16, y - 20, x + 16, y + 18), 5, fill=c(RD, ka))
    yb = y0 + rows * sp + 80
    text(s, (cw / 2, yb), v.get("label", "≈ 1 IN 250 BAGS"), 66, c(WH, appear(t, 0.8, 0.4)), "Black", stroke=3)
    if v.get("sub"):
        text(s, (cw / 2, yb + 70), v["sub"], 30, c(DIM, appear(t, 1.2, 0.4)), "Bold")
    paste_card(img, sc, box, 1.0)


# ================================================================ refund
def v_refund(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    sc = bg(cw, ch, (22, 32, 54), (10, 14, 26)); s = ImageDraw.Draw(sc, "RGBA")
    if v.get("mode") == "limits":
        rows = v.get("rows", [[12, "DOMESTIC FLIGHT", "y"], [15, "INTERNATIONAL · FLIGHT UP TO 12 H", "c"], [30, "INTERNATIONAL · FLIGHT OVER 12 H", "o"]])
        cols = {"y": YEL, "c": CY, "o": OR}
        x0, x1 = cw * 0.08, cw * 0.86
        mx = max(r[0] for r in rows)
        for i, (hrs, lab, cl) in enumerate(rows):
            k = appear(t, ET(v, i, 0.3 + i * dur * 0.25), 0.7)
            y = ch * (0.24 + 0.25 * i)
            text(s, (x0, y - 50), lab, 32, c(DIM, appear(t, ET(v, i, 0.3 + i * dur * 0.25), 0.3)), "Black", anchor="lm")
            s.rounded_rectangle((x0, y - 20, x1, y + 20), 20, fill=c((40, 48, 66)))
            xe = x0 + (x1 - x0) * hrs / mx * ease(k)
            if k > 0:
                s.rounded_rectangle((x0, y - 20, max(x0 + 40, xe), y + 20), 20, fill=c(cols[cl]))
                text(s, (xe + 20, y), f"{hrs} H", 44, c(cols[cl], k), "Black", anchor="lm")
        title(s, cw, t, v)
        paste_card(img, sc, box, 1.0)
        return
    lim = v.get("hours", 12)
    k0 = clamp((t - 0.2) / max(1.0, dur * 0.45))
    clock(s, cw * 0.22, ch * 0.42, 150, ease(k0), f"{int(round(lim * ease(k0)))} H", col=YEL if k0 < 1 else RD)
    kr = appear(t, ET(v, 0, dur * 0.5), 0.4)
    # airline -> wallet
    s.rounded_rectangle((cw * 0.44, ch * 0.2, cw * 0.62, ch * 0.62), 14, fill=c((70, 80, 104)))
    text(s, (cw * 0.53, ch * 0.16), "AIRLINE", 32, c(DIM), "Black")
    for k in range(3):
        for j in range(2):
            s.rectangle((cw * 0.465 + j * cw * 0.08, ch * (0.26 + k * 0.11), cw * 0.505 + j * cw * 0.08, ch * (0.32 + k * 0.11)), fill=c((140, 180, 220), 0.6))
    wx, wy = cw * 0.8, ch * 0.5
    s.rounded_rectangle((wx - 110, wy - 70, wx + 110, wy + 70), 18, fill=c((150, 100, 60)))
    s.rounded_rectangle((wx + 30, wy - 28, wx + 110, wy + 28), 12, fill=c((120, 76, 44)))
    text(s, (wx, wy + 110), "YOU", 32, c(DIM), "Black")
    u = ease(clamp((t - ET(v, 0, dur * 0.5)) / 1.0)) if kr > 0 else 0.0
    tx = cw * 0.53 + (wx - cw * 0.53) * u; ty = ch * 0.42 - math.sin(u * math.pi) * 120 + (wy - 120 - ch * 0.42) * u
    tag(s, tx, ty, 240, v.get("fee", "BAG FEE"), 1.0, col=GRN)
    ks = appear(t, ET(v, 1, dur * 0.75), 0.3)
    if ks > 0:
        sz = 1 + 0.4 * (1 - ks)
        s.rounded_rectangle((cw * 0.6 - 140 * sz, ch * 0.8 - 44 * sz, cw * 0.6 + 140 * sz, ch * 0.8 + 44 * sz), 12, outline=c(GRN, ks), width=8)
        text(s, (cw * 0.6, ch * 0.8), "REFUND", 58 * sz, c(GRN, ks), "Black")
    title(s, cw, t, v)
    paste_card(img, sc, box, 1.0)


VISUALS = {k[2:]: f for k, f in dict(globals()).items() if k.startswith("v_")}

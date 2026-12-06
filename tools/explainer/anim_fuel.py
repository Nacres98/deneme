"""Animated scenes for the oil-shock videos (Behind The Price 03 gas prices, Runway Logic 03 airfares). Drawn in code.

    pump        gas pump whose display rolls between prices (values/at, labels, chips, ghost)
    gallon      a gallon jug fills with labelled layers (slices), optional pulse on one layer and a stamp
    strait      stylised map of the Strait of Hormuz with tankers; modes zoom / ruler / flow / danger / calm
    barrels     modes fifth (1 in 5 barrels) / market (barrels sail from a derrick to the world) / tags (all prices climb)
                / equal (home price = world price) / derricks (pumpjacks + counter)
    rocket      rocket shoots up, feather drifts down; mode "bars": UP 4x vs DOWN 1x
    stations    street grid with gas stations; a car hunts for the cheapest, then parks (margins stay)
    truck       diesel truck drives to a grocery store, price tags climb
    domino      labelled dominoes fall one after another
    thermo      thermometer rises with a label
    fueltank    top-view airliner: wings fill with fuel / counter (gallons + clock) / route (coast to coast) / coins / split
    costpie     cost pie where the fuel slice grows (from -> to)
    board       departure board; rows flip to CANCELLED at their anchor, cheapest fares first
    seesaw      seats vs travelers on a seesaw; the fare rises as seats shrink
    moneybag    a money bag drains into a fuel nozzle
Common keys: "at" (anchor words -> element times), "chip" (handled by render), "title".
"""
import math

import numpy as np
from PIL import Image, ImageDraw

from tools.explainer.anim import F, clamp, ease, appear, ET, c, mix, text, card, paste_card, bg
from tools.explainer.anim_avi import plane_top, plane_side, person_icon, dashed

INK = (10, 14, 24)
SEA_T, SEA_B = (22, 54, 92), (14, 36, 66)
LAND = (196, 170, 120)
LAND_D = (150, 126, 86)


def pal(T):
    return T["g"], T["y"], T["r"], T["w"], T["dim"]


def title(s, cw, t, v, T, y=52):
    if v.get("title"):
        text(s, (cw / 2, y), v["title"], 40, c(T["w"], appear(t, 0.1, 0.4)), "Black", stroke=4)


def fit(s_, size, maxw, weight="Black"):
    while size > 18 and F(size, weight).getlength(s_) > maxw:
        size -= 2
    return size


def keyval(t, vals, times, dur_each=1.2, start=None):
    """Value rolling through keyframes: before times[0] it counts up from `start` (or sits at vals[0])."""
    k = -1
    for i, tm in enumerate(times):
        if t >= tm:
            k = i
    if k < 0:
        return start if start is not None else vals[0], -1
    prev = (start if start is not None else vals[0]) if k == 0 else vals[k - 1]
    return prev + (vals[k] - prev) * ease((t - times[k]) / dur_each), k


# ================================================================ BTP 03: gas
def gas_pump(s, x, y, w, h, a, accent):
    """Pump body; returns the display box."""
    s.rounded_rectangle((x, y, x + w, y + h), 28, fill=c((44, 54, 72), a), outline=c((90, 104, 128), a), width=4)
    s.rounded_rectangle((x + w * 0.1, y - 30, x + w * 0.9, y + 12), 14, fill=c(accent, a))
    s.rectangle((x - 20, y + h - 10, x + w + 20, y + h + 18), fill=c((30, 36, 48), a))
    disp = (x + w * 0.12, y + h * 0.1, x + w * 0.88, y + h * 0.42)
    s.rounded_rectangle(disp, 16, fill=c((8, 12, 10), a), outline=c((70, 84, 100), a), width=3)
    for i in range(3):  # grade buttons
        bx = x + w * (0.2 + i * 0.25)
        s.rounded_rectangle((bx, y + h * 0.52, bx + w * 0.18, y + h * 0.6), 8, fill=c((70, 84, 104), a))
    # hose + nozzle on the right side
    hx = x + w
    s.line((hx, y + h * 0.3, hx + 50, y + h * 0.36, hx + 60, y + h * 0.8, hx + 30, y + h * 0.95), fill=c((24, 28, 36), a), width=12, joint="curve")
    s.rounded_rectangle((hx - 6, y + h * 0.22, hx + 26, y + h * 0.36), 8, fill=c((24, 28, 36), a))
    return disp


def v_pump(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (18, 28, 48), (8, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    vals = v["values"]; n = len(vals)
    times = [ET(v, i, 0.4 + i * dur * 0.5 / max(n, 1)) for i in range(n)]
    val, k = keyval(t, vals, times, 1.3, v.get("start"))
    pw, ph = cw * 0.3, ch * 0.78
    px, py = cw * 0.08, ch * 0.16
    disp = gas_pump(s, px, py, pw, ph, 1.0, Y)
    up = k > 0 and vals[k] > vals[k - 1]; down = k > 0 and vals[k] < vals[k - 1]
    col = R if up else (G if down else Y)
    fl = 0.85 + 0.15 * math.sin(t * 40) if 0 <= k and t - times[max(k, 0)] < 1.3 else 1.0  # digits flicker while rolling
    dx = (disp[0] + disp[2]) / 2; dy = (disp[1] + disp[3]) / 2
    txt = v.get("fmt", "${:.2f}").format(val) if k >= 0 or v.get("start") is not None else "$ -.--"
    fs = fit(txt, 130, (disp[2] - disp[0]) * 0.9)
    text(s, (dx, dy - 8), txt, fs, c(mix((40, 40, 40), col, fl)), "Black")
    text(s, (dx, disp[3] - 22), v.get("unit", "PER GALLON · REGULAR"), 22, c(DIM), "Bold")
    # right side: label for the current keyframe + chips history
    rx = cw * 0.66
    labs = v.get("labels", [])
    for i in range(n):
        ka = appear(t, times[i], 0.4)
        if ka <= 0:
            continue
        yy = ch * 0.24 + i * 150
        lab = labs[i] if i < len(labs) else ""
        on = i == k
        text(s, (rx, yy), v.get("fmt", "${:.2f}").format(vals[i]), 86 if on else 60, c(WH if on else DIM, ka), "Black")
        if lab:
            text(s, (rx, yy + 58), lab, 28, c(DIM, ka), "ExtraBold")
    chips = v.get("chips", [])
    for i in range(n):
        if i < len(chips) and chips[i] and t >= times[i] + 0.9:
            kc = appear(t, times[i] + 0.9, 0.35)
            txt2 = chips[i]; f = F(52, "Black"); tw = f.getlength(txt2)
            cx, cy = rx, ch * 0.24 + n * 150 + 30
            pop = 1 + 0.12 * math.sin(clamp((t - times[i] - 0.9) / 0.35) * math.pi)
            s.rounded_rectangle((cx - tw / 2 - 30 * pop, cy - 44 * pop, cx + tw / 2 + 30 * pop, cy + 44 * pop), 22,
                                fill=c(R if txt2.startswith("+") else G, kc))
            text(s, (cx, cy), txt2, 52, c(INK, kc), "Black")
    if v.get("ghost"):
        kg = appear(t, ET(v, n, dur * 0.6), 0.4)
        text(s, (rx, ch * 0.86), v["ghost"], 32, c(DIM, kg), "ExtraBold")
    title(s, cw, t, v, T)
    paste_card(img, sc, box, a0)


def jug_path(x, y, w, h):
    """Gallon jug outline (polygon) with a handle notch; (x, y) = top-left."""
    return [(x + w * 0.62, y), (x + w * 0.86, y), (x + w * 0.86, y + h * 0.08), (x + w, y + h * 0.2), (x + w, y + h),
            (x, y + h), (x, y + h * 0.2), (x + w * 0.3, y + h * 0.08), (x + w * 0.62, y + h * 0.08)]


def v_gallon(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (18, 28, 48), (8, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    slices = v["slices"]  # [label, pct, colorkey]
    n = len(slices)
    times = [ET(v, i, 0.4 + i * dur * 0.6 / n) for i in range(n)]
    jx, jy, jw, jh = cw * 0.1, ch * 0.14, cw * 0.32, ch * 0.76
    poly = jug_path(jx, jy, jw, jh)
    s.polygon(poly, fill=c((30, 40, 58)))
    # layers, bottom = first slice
    layer = Image.new("RGBA", sc.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    body_top, body_bot = jy + jh * 0.2, jy + jh
    yb = body_bot
    tot = sum(p[1] for p in slices)
    hl = v.get("highlight")
    khl = appear(t, ET(v, n, dur * 0.7), 0.4) if hl is not None else 0
    for i, (lab, pct, ck) in enumerate(slices):
        k = appear(t, times[i], 0.6)
        if k <= 0:
            break
        hh = (body_bot - body_top) * pct / tot * k
        colr = {"y": Y, "g": G, "r": R, "w": WH, "dim": DIM, "o": (255, 150, 60), "b": (90, 160, 255)}.get(ck, Y)
        if hl == i and khl > 0:
            colr = mix(colr, WH, 0.25 * (0.5 + 0.5 * math.sin(t * 8)) * khl)
        wob = math.sin(t * 3 + i) * 4 * (1 - k * 0.6)
        ld.polygon([(jx - 5, yb), (jx + jw + 5, yb), (jx + jw + 5, yb - hh + wob), (jx - 5, yb - hh - wob)], fill=c(colr, 0.95))
        yb -= hh
    m = Image.new("L", sc.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    sc.paste(layer, (0, 0), Image.fromarray(np.minimum(np.array(m), np.array(layer.getchannel("A")))))
    s.polygon(poly, outline=c((200, 214, 232)), width=5)
    s.rounded_rectangle((jx + jw * 0.6, jy - 30, jx + jw * 0.88, jy + 6), 8, fill=c((200, 214, 232)))
    # legend (top = last slice so it lines up with the jug)
    lx = cw * 0.5
    for i, (lab, pct, ck) in enumerate(slices):
        k = appear(t, times[i], 0.4)
        if k <= 0:
            continue
        colr = {"y": Y, "g": G, "r": R, "w": WH, "dim": DIM, "o": (255, 150, 60), "b": (90, 160, 255)}.get(ck, Y)
        yy = ch * 0.78 - i * 120
        big = hl == i and khl > 0
        s.rounded_rectangle((lx, yy - 30, lx + 60, yy + 30), 12, fill=c(colr, k))
        text(s, (lx + 90, yy - 2), f"{pct:.0f}%" if isinstance(pct, (int, float)) else str(pct), 64 if big else 54, c(WH, k), "Black", "lm")
        text(s, (lx + 250, yy), lab, fit(lab, 40 if big else 34, cw - lx - 280, "ExtraBold"), c(colr if big else WH, k), "ExtraBold", "lm")
    if v.get("stamp"):
        ks = appear(t, ET(v, n + (1 if hl is not None else 0), dur * 0.8), 0.3)
        if ks > 0:
            big_, sub = v["stamp"]
            st = Image.new("RGBA", (520, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle((6, 6, 514, 194), 22, outline=c(R, ks), width=8)
            text(sd, (260, 82), big_, 76, c(R, ks), "Black"); text(sd, (260, 150), sub, 32, c(R, ks), "Black")
            sc2 = 1.5 - 0.5 * ease(clamp((t - ET(v, n + (1 if hl is not None else 0), dur * 0.8)) / 0.25))
            st = st.resize((int(520 * sc2), int(200 * sc2))).rotate(-8, expand=True, resample=Image.BICUBIC)
            sc.paste(st, (int(cw * 0.72 - st.width / 2), int(ch * 0.2 - st.height / 2)), st)
    title(s, cw, t, v, T)
    paste_card(img, sc, box, a0)


# ---------------------------------------------------------------- strait map
TOP_LAND = [(0, 0), (1, 0), (1, 0.30), (0.86, 0.33), (0.72, 0.36), (0.62, 0.37), (0.56, 0.33), (0.46, 0.27), (0.3, 0.24), (0.14, 0.23), (0, 0.22)]
BOT_LAND = [(0, 1), (0, 0.64), (0.18, 0.67), (0.34, 0.73), (0.46, 0.68), (0.53, 0.56), (0.59, 0.47), (0.62, 0.5), (0.64, 0.6),
            (0.7, 0.68), (0.84, 0.72), (1, 0.74), (1, 1)]
LANE = [(-0.05, 0.47), (0.25, 0.47), (0.45, 0.45), (0.6, 0.42), (0.7, 0.47), (0.82, 0.55), (1.05, 0.6)]


def lane_pt(u):
    u = clamp(u) * (len(LANE) - 1)
    i = min(int(u), len(LANE) - 2); f = u - i
    (x0, y0), (x1, y1) = LANE[i], LANE[i + 1]
    return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, math.atan2(y1 - y0, x1 - x0)


def tanker(s, x, y, ang, L, col, a=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda px, py: (x + (px * ca - py * sa) * L, y + (px * sa + py * ca) * L)
    s.polygon([P(0.5, 0), P(0.38, -0.12), P(-0.5, -0.12), P(-0.5, 0.12), P(0.38, 0.12)], fill=c(col, a))
    s.polygon([P(-0.42, -0.1), P(-0.28, -0.1), P(-0.28, 0.1), P(-0.42, 0.1)], fill=c((240, 240, 240), a))


def v_strait(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    mode = v.get("mode", "flow")
    sc = bg(cw, ch, SEA_T, SEA_B); s = ImageDraw.Draw(sc, "RGBA")
    mw = cw if mode not in ("flow",) else cw * 0.66
    zk = 1.0
    if mode == "zoom":  # globe first, then the map grows in from the strait
        zk = appear(t, ET(v, 0, 0.8), 1.2)
    M = lambda p: (p[0] * mw, p[1] * ch)
    if zk < 1:
        gx, gy, gr = cw / 2, ch / 2, ch * 0.4
        ga = 1 - zk
        s.ellipse((gx - gr, gy - gr, gx + gr, gy + gr), fill=c((30, 80, 130), ga), outline=c(WH, 0.4 * ga), width=3)
        for blob in ((-0.35, -0.2, 0.3, 0.25), (0.1, -0.1, 0.35, 0.3), (-0.1, 0.25, 0.25, 0.18)):
            bx, by, bw, bh = blob
            s.ellipse((gx + bx * gr * 2 - bw * gr, gy + by * gr * 2 - bh * gr, gx + bx * gr * 2 + bw * gr, gy + by * gr * 2 + bh * gr), fill=c(LAND, 0.8 * ga))
        px_, py_ = gx + 0.22 * gr, gy - 0.05 * gr
        rr = 18 + 10 * math.sin(t * 6)
        s.ellipse((px_ - rr, py_ - rr, px_ + rr, py_ + rr), outline=c(R, ga), width=4)
    if zk > 0:
        lay = Image.new("RGBA", sc.size, (0, 0, 0, 0)); l = ImageDraw.Draw(lay)
        l.polygon([M(p) for p in TOP_LAND], fill=c(LAND)); l.polygon([M(p) for p in BOT_LAND], fill=c(LAND))
        l.line([M(p) for p in TOP_LAND[2:]], fill=c(LAND_D), width=5); l.line([M(p) for p in BOT_LAND[1:-1]], fill=c(LAND_D), width=5)
        dashed(l, M(LANE[0]), M(LANE[1]), WH, 0.18, 2, 12, 12)
        for i in range(1, len(LANE) - 1):
            dashed(l, M(LANE[i]), M(LANE[i + 1]), WH, 0.18, 2, 12, 12)
        text(l, M((0.16, 0.36)), "PERSIAN GULF", 26, c((170, 210, 240), 0.8), "ExtraBold")
        text(l, M((0.88, 0.47)), "GULF OF OMAN", 26, c((170, 210, 240), 0.8), "ExtraBold")
        text(l, M((0.3, 0.13)), "IRAN", 30, c(LAND_D), "Black")
        text(l, M((0.2, 0.85)), "ARABIAN PENINSULA", 26, c(LAND_D), "Black")
        # tankers along the lane
        speed = {"danger": 0.0, "calm": 0.025}.get(mode, 0.05)
        stop = appear(t, ET(v, 0, dur * 0.4), 1.2) if mode == "danger" else 0
        nship = 9 if mode != "zoom" else 6
        for i in range(nship):
            base = i / nship
            u = (base + t * speed * (1 - stop)) % 1.0
            if mode == "danger":
                u = (base + min(t, ET(v, 0, dur * 0.4) + 1.2) * 0.05) % 1.0
            x, y, ang = lane_pt(u)
            off = (0.012 if i % 2 else -0.012)
            tanker(l, x * mw, (y + off) * ch, ang, 120, (190, 60, 50) if i % 3 == 0 else (60, 70, 90))
        if mode in ("danger", "calm"):
            kw = stop if mode == "danger" else (0.5 + 0.5 * math.sin(t * 3)) * appear(t, ET(v, 0, 0.5), 0.5)
            wx, wy = M((0.58, 0.42))
            for r in (60, 100):
                rr = r + 20 * ((t * 1.5) % 1)
                l.ellipse((wx - rr, wy - rr, wx + rr, wy + rr), outline=c(R, 0.6 * kw * (1 - ((t * 1.5) % 1))), width=5)
            l.polygon([(wx, wy - 46), (wx + 42, wy + 30), (wx - 42, wy + 30)], fill=c(Y, kw))
            text(l, (wx, wy + 6), "!", 44, c(INK, kw), "Black")
            lab = v.get("warn", "SHIPPING DISRUPTED" if mode == "danger" else "ATTACKS ON SHIPS STILL REPORTED")
            fs_ = fit(lab, 40, mw - 120); tw_ = F(fs_, "Black").getlength(lab)
            l.rounded_rectangle((mw / 2 - tw_ / 2 - 24, ch - 50 - fs_ * 0.75, mw / 2 + tw_ / 2 + 24, ch - 50 + fs_ * 0.75), 16, fill=c((14, 20, 32), 0.85 * max(kw, 0.6 * (mode == "calm"))))
            text(l, (mw / 2, ch - 50), lab, fs_, c(R if mode == "danger" else Y, max(kw, 0.7 * (mode == "calm"))), "Black", stroke=4)
        if mode in ("ruler", "zoom"):
            kr = appear(t, ET(v, 1 if mode == "zoom" else 0, dur * 0.4), 0.6)
            a_, b_ = M((0.6, 0.37)), M((0.6, 0.47))
            l.line((a_[0], a_[1] + (b_[1] - a_[1]) * (1 - kr) / 2, b_[0], b_[1] - (b_[1] - a_[1]) * (1 - kr) / 2), fill=c(Y, kr), width=6)
            for p in (a_, b_):
                l.line((p[0] - 22, p[1], p[0] + 22, p[1]), fill=c(Y, kr), width=6)
            text(l, (a_[0] + 150, (a_[1] + b_[1]) / 2), v.get("ruler", "≈ 21 MILES"), 46, c(Y, kr), "Black", stroke=5)
            kn = appear(t, ET(v, 0, 0.4), 0.5)
            text(l, M((0.6, 0.62)) if mode == "zoom" else (mw / 2, 56), "STRAIT OF HORMUZ", 44, c(WH, kn), "Black", stroke=5)
        if mode == "zoom":
            s2 = 2.2 - 1.2 * zk
            lw, lh = int(cw * s2), int(ch * s2)
            big = lay.resize((lw, lh))
            fx, fy = 0.6 * mw * s2 - 0.6 * mw, 0.42 * ch * s2 - 0.42 * ch
            big = big.crop((int(fx), int(fy), int(fx) + cw, int(fy) + ch))
            m = big.getchannel("A").point(lambda q: int(q * zk))
            sc.paste(big, (0, 0), m)
        else:
            sc.paste(lay, (0, 0), lay)
    if mode == "flow":  # right panel: 1 in 5 barrels
        kp = appear(t, ET(v, 0, 0.5), 0.5)
        x0 = mw + 20
        s.rounded_rectangle((x0, 30, cw - 30, ch - 30), 24, fill=c((10, 18, 32), 0.92 * kp))
        val = 20 * ease((t - ET(v, 0, 0.5)) / 1.4)
        text(s, ((x0 + cw - 30) / 2, 110), f"≈ {val:.0f}M", 72, c(Y, kp), "Black")
        text(s, ((x0 + cw - 30) / 2, 168), "BARRELS A DAY · 2024", 24, c(WH, kp), "ExtraBold")
        k5 = appear(t, ET(v, 1, dur * 0.55), 0.5)
        bw = (cw - 30 - x0 - 60) / 5
        for i in range(5):
            bx = x0 + 30 + i * bw; by = ch * 0.62
            lit = i == 2
            colr = mix((90, 100, 120), Y, k5) if lit else (90, 100, 120)
            barrel(s, bx + bw / 2, by, bw * 0.8, bw * 1.15, colr, kp)
        text(s, ((x0 + cw - 30) / 2, ch * 0.62 + bw * 0.95), "1 IN 5 BARRELS", 34, c(Y, k5), "Black")
        text(s, ((x0 + cw - 30) / 2, ch * 0.62 + bw * 0.95 + 44), "THE WORLD USES", 24, c(WH, k5), "ExtraBold")
    paste_card(img, sc, box, a0)


def barrel(s, x, y, w, h, col, a=1.0, label=None):
    s.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), int(w * 0.18), fill=c(col, a))
    for f in (0.28, 0.72):
        s.line((x - w / 2, y - h / 2 + h * f, x + w / 2, y - h / 2 + h * f), fill=c(mix(col, (0, 0, 0), 0.35), a), width=max(3, int(w * 0.06)))
    s.ellipse((x - w * 0.42, y - h / 2 - w * 0.1, x + w * 0.42, y - h / 2 + w * 0.1), fill=c(mix(col, (255, 255, 255), 0.25), a))
    if label:
        text(s, (x, y), label, max(14, int(w * 0.22)), c(INK, a), "Black")


def pumpjack(s, x, base, size, t, col, a=1.0, phase=0.0):
    ang = math.sin(t * 2.4 + phase) * 0.28
    s.polygon([(x - size * 0.3, base), (x + size * 0.3, base), (x + size * 0.05, base - size * 0.75), (x - size * 0.05, base - size * 0.75)], fill=c(mix(col, (0, 0, 0), 0.3), a))
    px, py = x, base - size * 0.78
    ca, sa = math.cos(ang), math.sin(ang)
    L = size * 0.8
    e1 = (px - ca * L * 0.55, py - sa * L * 0.55); e2 = (px + ca * L * 0.6, py + sa * L * 0.6)
    s.line((e1, e2), fill=c(col, a), width=int(size * 0.1))
    s.polygon([(e2[0], e2[1] - size * 0.08), (e2[0] + size * 0.14, e2[1] + size * 0.02), (e2[0], e2[1] + size * 0.14)], fill=c(col, a))
    s.line((e2[0] + size * 0.07, e2[1] + size * 0.1, e2[0] + size * 0.07, base), fill=c((40, 44, 52), a), width=4)
    s.ellipse((e1[0] - size * 0.1, e1[1] - size * 0.1, e1[0] + size * 0.1, e1[1] + size * 0.1), fill=c((60, 66, 80), a))
    s.rectangle((x - size * 0.4, base, x + size * 0.4, base + size * 0.05), fill=c((40, 44, 52), a))


DEST = [("EUROPE", 0.62, 0.22), ("ASIA", 0.88, 0.36), ("LATIN AMERICA", 0.42, 0.78), ("CANADA", 0.3, 0.14)]


def v_barrels(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (18, 28, 48), (8, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    mode = v.get("mode", "fifth")
    if mode == "derricks":
        s.rectangle((0, ch * 0.78, cw, ch), fill=c((60, 48, 34)))
        for i in range(4):
            pumpjack(s, cw * (0.1 + i * 0.14), ch * 0.78, 230 + 30 * (i % 2), t, (210, 160, 60), appear(t, 0.1 + i * 0.12, 0.4), i * 1.3)
        kc = appear(t, ET(v, 0, 0.6), 0.4)
        val = v.get("value", 13.6) * ease((t - ET(v, 0, 0.6)) / 1.6)
        text(s, (cw * 0.78, ch * 0.38), f"{val:.1f}M", 140, c(Y, kc), "Black")
        text(s, (cw * 0.78, ch * 0.38 + 96), v.get("label", "BARRELS OF CRUDE A DAY"), 34, c(WH, kc), "ExtraBold")
        text(s, (cw * 0.78, ch * 0.38 + 146), v.get("sub", "US · 2025 · ALL-TIME RECORD"), 28, c(DIM, kc), "Bold")
    elif mode == "fifth":
        bw = cw * 0.13
        for i in range(5):
            k = appear(t, 0.1 + i * 0.12, 0.4)
            lit = i == 2 and t >= ET(v, 0, dur * 0.4)
            kl = appear(t, ET(v, 0, dur * 0.4), 0.4)
            bx = cw * 0.14 + i * bw * 1.25; by = ch * 0.55 + (1 - k) * 40 - (20 * kl if i == 2 else 0)
            barrel(s, bx, by, bw, bw * 1.4, mix((90, 100, 120), R, kl) if i == 2 else (90, 100, 120), k)
            if lit:
                s.ellipse((bx - bw, by - bw * 1.1, bx + bw, by + bw * 1.1), outline=c(R, 0.5 * kl), width=4)
        text(s, (cw / 2, ch * 0.18), v.get("label", "1 IN 5 BARRELS · AT RISK"), 56, c(R, appear(t, ET(v, 0, dur * 0.4), 0.4)), "Black", stroke=5)
    elif mode == "market":
        s.ellipse((cw * 0.18, ch * 0.08, cw * 0.82, ch * 0.98), fill=c((22, 40, 70)), outline=c(WH, 0.15), width=3)
        sx, sy = cw * 0.24, ch * 0.5
        pumpjack(s, sx, sy + 40, 120, t, (210, 160, 60), 1.0)
        text(s, (sx, sy + 80), "TEXAS", 30, c(WH), "Black")
        km = appear(t, ET(v, 0, 0.6), 0.4)
        for j, (name, dx, dy) in enumerate(DEST):
            tx, ty = cw * dx, ch * dy
            kd = appear(t, ET(v, 0, 0.6) + j * 0.35, 0.4)
            s.ellipse((tx - 12, ty - 12, tx + 12, ty + 12), fill=c(Y, kd))
            text(s, (tx, ty - 36), name, 26, c(WH, kd), "Black", stroke=3)
            for q in range(2):
                u = ((t - ET(v, 0, 0.6) - j * 0.35) * 0.35 + q * 0.5) % 1.0
                if t < ET(v, 0, 0.6) + j * 0.35:
                    continue
                mx, my = (sx + tx) / 2, min(sy, ty) - 80
                bx = (1 - u) ** 2 * sx + 2 * (1 - u) * u * mx + u * u * tx
                by = (1 - u) ** 2 * sy + 2 * (1 - u) * u * my + u * u * ty
                barrel(s, bx, by, 30, 42, (200, 150, 60), kd * (1 - abs(u - 0.5) * 0.6))
        text(s, (cw / 2, ch - 50), v.get("label", "ONE WORLD MARKET FOR OIL"), 44, c(Y, km), "Black", stroke=5)
    elif mode == "tags":
        p0, p1 = v.get("prices", [60, 100])
        kt = appear(t, ET(v, 0, dur * 0.35), 1.6)
        price = p0 + (p1 - p0) * kt
        names = v.get("names", ["TEXAS", "NORTH SEA", "GULF", "BRAZIL", "AFRICA"])
        bw = cw * 0.11
        for i, nm in enumerate(names):
            k = appear(t, 0.1 + i * 0.1, 0.4)
            bx = cw * 0.14 + i * bw * 1.55; by = ch * 0.66
            barrel(s, bx, by, bw, bw * 1.4, (200, 150, 60) if nm == "TEXAS" else (110, 120, 140), k)
            text(s, (bx, by + bw * 0.95), nm, 24, c(WH, k), "Black")
            ty = by - bw * 1.15 - 30 * kt
            s.line((bx, by - bw * 0.7, bx, ty + 30), fill=c(DIM, k), width=3)
            s.rounded_rectangle((bx - 70, ty - 30, bx + 70, ty + 30), 12, fill=c(mix(WH, R, kt * 0.8), k))
            text(s, (bx, ty), f"${price:.0f}", 40, c(INK, k), "Black")
        text(s, (cw / 2, 60), v.get("label", "EVERY BARREL GETS PRICIER"), 46, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
    elif mode == "equal":
        ke = appear(t, ET(v, 0, 0.5), 0.4); kq = appear(t, ET(v, 1, dur * 0.5), 0.4)
        for i, (lab, x) in enumerate((("SELL AT HOME", 0.26), ("SELL OVERSEAS", 0.74))):
            barrel(s, cw * x, ch * 0.62, 150, 210, (200, 150, 60), appear(t, 0.1 + i * 0.2, 0.4))
            k = ke if i == 0 else appear(t, ET(v, 0, 0.5) + 0.4, 0.4)
            s.rounded_rectangle((cw * x - 120, ch * 0.22, cw * x + 120, ch * 0.36), 18, fill=c(WH, k))
            text(s, (cw * x, ch * 0.29), v.get("price", "$100"), 70, c(INK, k), "Black")
            text(s, (cw * x, ch * 0.88), lab, 34, c(WH, appear(t, 0.1 + i * 0.2, 0.4)), "Black")
        text(s, (cw / 2, ch * 0.29), "=", 120, c(Y, kq), "Black")
        text(s, (cw / 2, ch * 0.45), v.get("label", "THE WORLD PRICE"), 40, c(Y, kq), "Black")
    title(s, cw, t, v, T)
    paste_card(img, sc, box, a0)


def rocket_shape(s, x, y, size, a, ang=-math.pi / 2):
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda px, py: (x + (px * ca - py * sa) * size, y + (px * sa + py * ca) * size)
    s.polygon([P(1, 0), P(0.5, -0.28), P(-0.6, -0.28), P(-0.6, 0.28), P(0.5, 0.28)], fill=c((235, 238, 245), a))
    s.polygon([P(-0.3, -0.28), P(-0.75, -0.6), P(-0.6, -0.28)], fill=c((231, 76, 60), a))
    s.polygon([P(-0.3, 0.28), P(-0.75, 0.6), P(-0.6, 0.28)], fill=c((231, 76, 60), a))
    s.ellipse((P(0.25, 0)[0] - size * 0.12, P(0.25, 0)[1] - size * 0.12, P(0.25, 0)[0] + size * 0.12, P(0.25, 0)[1] + size * 0.12), fill=c((80, 160, 255), a))
    fl = 0.8 + 0.2 * math.sin(time_hash(x) * 50)
    s.polygon([P(-0.6, -0.2), P(-1.2 * fl, 0), P(-0.6, 0.2)], fill=c((255, 180, 40), a))


def time_hash(x):
    return (x * 12.9898) % 6.28


def feather(s, x, y, size, ang, a, col=(240, 240, 250)):
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda px, py: (x + (px * ca - py * sa) * size, y + (px * sa + py * ca) * size)
    pts = [P(-1, 0)] + [P(u, -0.32 * math.sin((u + 1) / 2 * math.pi)) for u in np.linspace(-1, 1, 12)] + \
          [P(u, 0.32 * math.sin((u + 1) / 2 * math.pi)) for u in np.linspace(1, -1, 12)]
    s.polygon(pts, fill=c(col, a))
    s.line((P(-1.25, 0), P(1, 0)), fill=c((150, 150, 165), a), width=4)


def v_rocket(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (18, 28, 48), (8, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    if v.get("mode") == "bars":
        ku = appear(t, ET(v, 0, 0.4), 1.0); kd = appear(t, ET(v, 1, dur * 0.4), 1.6)
        base = ch * 0.84; full = ch * 0.56
        for i, (lab, k, colr, mult) in enumerate((("PRICES GOING UP", ku, R, 1.0), ("PRICES GOING DOWN", kd, G, 0.24))):
            x = cw * (0.3 + 0.4 * i)
            hh = full * mult * k
            s.rounded_rectangle((x - 110, base - hh, x + 110, base), 18, fill=c(colr, 0.9))
            text(s, (x, base - hh - 50), ("4×" if i == 0 else "1×") if k > 0.05 else "", 80, c(WH), "Black")
            text(s, (x, base + 40), lab, 30, c(WH, appear(t, 0.2 + i * 0.2, 0.4)), "Black")
        text(s, (cw / 2, 60), v.get("label", "HOW FAST PUMP PRICES MOVE (FTC)"), 40, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
        paste_card(img, sc, box, a0)
        return
    kr = appear(t, ET(v, 0, 0.3), 0.3); kf = appear(t, ET(v, 1, dur * 0.45), 0.3)
    ks = appear(t, 0.0, 0.3)  # the stage (both paths, both labels, rocket on the pad) is on from the first frame
    x0, y0 = cw * 0.1, ch * 0.86
    dashed(s, (x0, y0), (x0 + cw * 0.22, y0 - ch * 0.66), R, 0.3 * ks, 4, 18, 14)
    dashed(s, (cw * 0.58, ch * 0.18), (cw * 0.88, ch * 0.78), G, 0.3 * ks, 4, 18, 14)
    if kr <= 0:
        rocket_shape(s, x0, y0, 70, 0.6 * ks, -math.pi / 2 + 0.32)
        text(s, (cw * 0.22, ch * 0.92), "UP LIKE A ROCKET", 36, c(R, 0.4 * ks), "Black")
    if kf <= 0:
        feather(s, cw * 0.58, ch * 0.18, 70, 0.3, 0.45 * ks)
        text(s, (cw * 0.74, ch * 0.92), "DOWN LIKE A FEATHER", 36, c(G, 0.4 * ks), "Black")
    ur = ease(clamp((t - ET(v, 0, 0.3)) / 1.0))
    rx, ry = x0 + cw * 0.22 * ur, y0 - ch * 0.66 * ur
    s.line((x0, y0, rx, ry), fill=c(R, kr), width=10)
    if kr > 0:
        rocket_shape(s, rx, ry, 70, kr, math.atan2(ry - y0, rx - x0) if ur > 0.01 else -math.pi / 2)
        text(s, (cw * 0.22, ch * 0.92), "UP LIKE A ROCKET", 36, c(R, kr), "Black")
    # feather: slow drift down on the right, swaying
    uf = clamp((t - ET(v, 1, dur * 0.45)) / max(dur - ET(v, 1, dur * 0.45), 2.5))
    fx0, fy0 = cw * 0.58, ch * 0.18
    pts = []
    for q in np.linspace(0, uf, 40):
        pts.append((fx0 + cw * 0.3 * q + math.sin(q * 14) * 30, fy0 + ch * 0.6 * q))
    if len(pts) > 1 and kf > 0:
        s.line(pts, fill=c(G, kf), width=8)
    if kf > 0:
        fx, fy = pts[-1] if pts else (fx0, fy0)
        feather(s, fx, fy, 70, math.sin(t * 2.2) * 0.6 + 0.3, kf)
        text(s, (cw * 0.74, ch * 0.92), "DOWN LIKE A FEATHER", 36, c(G, kf), "Black")
    title(s, cw, t, v, T)
    paste_card(img, sc, box, a0)


def station(s, x, y, price, a, hl=0.0, G=(46, 204, 113)):
    s.rectangle((x - 60, y - 10, x + 60, y + 40), fill=c((60, 70, 90), a))
    s.rectangle((x - 70, y - 26, x + 70, y - 10), fill=c((231, 76, 60), a))
    s.rounded_rectangle((x + 74, y - 70, x + 168, y - 20), 10, fill=c(mix((20, 26, 36), G, hl * 0.7), a), outline=c(mix((120, 130, 150), G, hl), a), width=3)
    text(s, (x + 121, y - 45), f"${price:.2f}", 26, c((255, 230, 120), a), "Black")


def car_top(s, x, y, ang, a, col=(80, 160, 255)):
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda px, py: (x + (px * ca - py * sa), y + (px * sa + py * ca))
    s.polygon([P(28, -14), P(28, 14), P(-28, 14), P(-28, -14)], fill=c(col, a))
    s.polygon([P(12, -11), P(12, 11), P(-10, 11), P(-10, -11)], fill=c((20, 30, 50), a))


STATIONS = [(0.18, 0.3), (0.5, 0.26), (0.82, 0.32), (0.22, 0.72), (0.54, 0.76), (0.84, 0.7)]


def v_stations(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (26, 32, 40), (18, 22, 30)); s = ImageDraw.Draw(sc, "RGBA")
    for yy in (0.5,):
        s.rectangle((0, ch * yy - 34, cw, ch * yy + 34), fill=c((44, 48, 58)))
        dashed(s, (0, ch * yy), (cw, ch * yy), (220, 200, 120), 0.6, 4, 30, 24)
    for xx in (0.36, 0.68):
        s.rectangle((cw * xx - 30, 0, cw * xx + 30, ch), fill=c((44, 48, 58)))
    t_idle = ET(v, 0, dur * 0.45)
    idle = appear(t, t_idle, 0.6)
    base = [3.49, 3.29, 3.59, 3.39, 3.19, 3.55]
    cheapest = int(np.argmin(base))
    for i, (sx, sy) in enumerate(STATIONS):
        drop = 0.25 * idle * (0.3 if i != cheapest else 0.2)  # prices only creep down once nobody is shopping around
        station(s, cw * sx, ch * sy, base[i] - drop, appear(t, 0.1 + i * 0.08, 0.3), (1 - idle) if i == cheapest else 0, G)
    # car path: visits stations in order while searching
    order = [0, 1, 2, 5, 4, 3]
    if idle < 1:
        u = (t * 0.22) % 1.0 * len(order)
        i = int(u); f = ease(u - i)
        a_ = STATIONS[order[i]]; b_ = STATIONS[order[(i + 1) % len(order)]]
        x = cw * (a_[0] + (b_[0] - a_[0]) * f); y = ch * (0.5 + (1 if i % 2 else -1) * 0.0)
        y = ch * 0.5
        car_top(s, x, y, 0 if b_[0] >= a_[0] else math.pi, 1 - idle)
        text(s, (x, y - 50), "?", 44, c(Y, (1 - idle) * (0.6 + 0.4 * math.sin(t * 8))), "Black")
    if idle > 0:
        car_top(s, cw * 0.1, ch * 0.5, 0, idle, (120, 130, 150))
        text(s, (cw * 0.1 + 40, ch * 0.5 - 50), "z z", 34, c(DIM, idle), "Black")
        text(s, (cw / 2, ch - 40), v.get("idle_label", "NOBODY SHOPS AROUND → MARGINS STAY HIGH"), 34, c(Y, idle), "Black", stroke=4)
    else:
        text(s, (cw / 2, ch - 40), v.get("search_label", "PRICES SPIKE → DRIVERS HUNT FOR THE CHEAPEST"), 34, c(WH, appear(t, 0.3, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0)


def truck(s, x, y, size, a, t):
    s.rounded_rectangle((x - size * 1.6, y - size * 0.9, x + size * 0.2, y), 10, fill=c((230, 232, 240), a))
    s.rounded_rectangle((x + size * 0.25, y - size * 0.7, x + size * 0.95, y), 10, fill=c((231, 76, 60), a))
    s.rectangle((x + size * 0.55, y - size * 0.6, x + size * 0.85, y - size * 0.35), fill=c((120, 180, 230), a))
    for wx in (x - size * 1.3, x - size * 0.8, x + size * 0.65):
        s.ellipse((wx - size * 0.18, y - size * 0.18, wx + size * 0.18, y + size * 0.18), fill=c((30, 32, 40), a))
    text(s, (x - size * 0.7, y - size * 0.45), "DIESEL", int(size * 0.28), c((200, 60, 50), a), "Black")
    for k in range(3):  # exhaust puffs
        u = (t * 1.2 + k / 3) % 1
        s.ellipse((x - size * 1.7 - u * 60 - 10 - u * 14, y - size * 0.95 - u * 40 - 10 - u * 14, x - size * 1.7 - u * 60 + 10 + u * 14,
                   y - size * 0.95 - u * 40 + 10 + u * 14), fill=c((160, 160, 170), 0.5 * a * (1 - u)))


def v_truck(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (30, 50, 80), (14, 22, 36)); s = ImageDraw.Draw(sc, "RGBA")
    gy = ch * 0.74
    s.rectangle((0, gy, cw, ch), fill=c((40, 44, 52)))
    dashed(s, (0, gy + 50), (cw, gy + 50), (220, 200, 120), 0.6, 4, 30, 24)
    # store on the right
    sx = cw * 0.72
    s.rectangle((sx, gy - ch * 0.4, cw - 30, gy), fill=c((60, 120, 90)))
    s.rectangle((sx, gy - ch * 0.4, cw - 30, gy - ch * 0.32), fill=c((240, 240, 240)))
    text(s, ((sx + cw - 30) / 2, gy - ch * 0.36), "GROCERY", 34, c((40, 90, 60)), "Black")
    s.rectangle((sx + 40, gy - ch * 0.22, cw - 70, gy), fill=c((150, 200, 230), 0.6))
    u = ease(clamp(t / max(ET(v, 0, dur * 0.5), 1.0)))
    truck(s, cw * 0.05 + (sx - cw * 0.12) * u, gy + 10, 90, 1.0, t)
    kp = appear(t, ET(v, 0, dur * 0.5), 1.0)
    items = v.get("items", [["BREAD", 3.20], ["EGGS", 4.10], ["MILK", 4.00]])
    for i, (nm, p) in enumerate(items):
        x = sx + 40 + i * ((cw - 70 - sx - 40) / len(items)) + 40
        y = gy - ch * 0.5 - (i % 2) * 40 - 30 * kp
        s.rounded_rectangle((x - 60, y - 34, x + 60, y + 34), 12, fill=c(mix(WH, R, kp * 0.6)))
        text(s, (x, y - 10), nm, 20, c(INK), "Black")
        text(s, (x, y + 14), "▲" if False else ("↑" if kp > 0.3 else ""), 22, c(R, kp), "Black")
    text(s, (cw / 2, 56), v.get("label", "FUEL COSTS RIDE INTO EVERY PRICE"), 40, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0)


def v_domino(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (18, 28, 48), (8, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    labels = v.get("labels", ["OIL", "GAS", "DIESEL", "FOOD", "FLIGHTS"])
    n = len(labels); gy = ch * 0.78
    t0 = ET(v, 0, 0.6)
    gap = cw * 0.8 / n
    for i, lab in enumerate(labels):
        x = cw * 0.14 + i * gap
        fall = ease(clamp((t - t0 - i * 0.35) / 0.4))
        ang = fall * 1.05  # tips to the right, pivoting on its bottom-right corner
        w, h = 46, ch * 0.42
        ca, sa = math.cos(ang), math.sin(ang)
        P = lambda px, py: (x + w + px * ca - py * sa, gy + px * sa + py * ca)
        col = mix((120, 134, 160), R if i else Y, fall)
        s.polygon([P(-w, 0), P(0, 0), P(0, -h), P(-w, -h)], fill=c(col))
        lx, ly = P(w / 2, -h * 0.5)
        text(s, (x + w / 2 + 10, gy + 50), lab, fit(lab, 34, gap - 8), c(WH, appear(t, 0.1 + i * 0.1, 0.3)), "Black")
    s.rectangle((0, gy, cw, gy + 6), fill=c((90, 100, 120)))
    title(s, cw, t, v, T)
    paste_card(img, sc, box, a0)


def v_thermo(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (18, 28, 48), (8, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    x, top, bot = cw * 0.3, ch * 0.12, ch * 0.74
    s.rounded_rectangle((x - 40, top, x + 40, bot), 40, fill=c((230, 234, 242)))
    s.ellipse((x - 80, bot - 50, x + 80, bot + 110), fill=c((230, 234, 242)))
    k = appear(t, ET(v, 0, 0.4), 2.0)
    lvl = bot - (bot - top - 40) * (0.35 + 0.5 * k)
    s.rounded_rectangle((x - 22, lvl, x + 22, bot + 20), 22, fill=c(R))
    s.ellipse((x - 62, bot - 32, x + 62, bot + 92), fill=c(R))
    for i in range(6):
        yy = top + 40 + i * (bot - top - 60) / 6
        s.line((x + 50, yy, x + 80, yy), fill=c(DIM), width=4)
    text(s, (cw * 0.66, ch * 0.4), v.get("big", "INFLATION"), 90, c(WH, appear(t, 0.3, 0.4)), "Black")
    text(s, (cw * 0.66, ch * 0.4 + 80), v.get("label", "PICKED UP AGAIN THIS FALL"), 38, c(R, appear(t, ET(v, 0, 0.4), 0.5)), "Black")
    if v.get("sub"):
        text(s, (cw * 0.66, ch * 0.4 + 130), v["sub"], 28, c(DIM, appear(t, ET(v, 0, 0.4), 0.5)), "Bold")
    paste_card(img, sc, box, a0)


# ================================================================ RL 03: airfares
def wing_fill_plane(sc, cx, cy, size, fill_k, t, col_body=(230, 234, 242), fuel=(255, 150, 40)):
    """Big top-view airliner whose wing tanks fill from the root outwards (fill_k 0..1)."""
    s = ImageDraw.Draw(sc, "RGBA")
    plane_top(s, cx, cy, -math.pi / 2, size, col_body)
    lay = Image.new("RGBA", sc.size, (0, 0, 0, 0)); l = ImageDraw.Draw(lay)
    ang = -math.pi / 2; ca, sa = math.cos(ang), math.sin(ang)
    P = lambda px, py: (cx + (px * ca - py * sa) * size, cy + (px * sa + py * ca) * size)
    wing = [P(0.2, -0.1), P(-0.22, -0.88), P(-0.36, -0.88), P(-0.16, -0.1), P(-0.16, 0.1), P(-0.36, 0.88), P(-0.22, 0.88), P(0.2, 0.1)]
    l.polygon(wing, fill=c(fuel, 0.95))
    span = size * 0.9 * fill_k
    m = Image.new("L", sc.size, 0)
    wob = math.sin(t * 5) * 6
    half = max(0.0, span + wob * (fill_k > 0.05))
    ImageDraw.Draw(m).rectangle((cx - half, 0, cx + half, sc.size[1]), fill=255)
    a = np.minimum(np.array(m), np.array(lay.getchannel("A")))
    sc.paste(lay, (0, 0), Image.fromarray(a))
    return s


def v_fueltank(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (24, 30, 40), (12, 15, 20)); s = ImageDraw.Draw(sc, "RGBA")
    mode = v.get("mode", "fill")
    if mode == "fill":
        k = appear(t, ET(v, 0, 0.6), 2.2)
        wing_fill_plane(sc, cw * 0.42, ch * 0.56, ch * 0.44, k, t)
        s = ImageDraw.Draw(sc, "RGBA")
        text(s, (cw * 0.8, ch * 0.4), "FUEL", 80, c(G, appear(t, ET(v, 0, 0.6), 0.4)), "Black")
        text(s, (cw * 0.8, ch * 0.4 + 70), v.get("label", "RIDES INSIDE THE WINGS"), 32, c(WH, appear(t, ET(v, 0, 0.6), 0.4)), "Black")
    elif mode in ("counter", "route"):
        rate = v.get("rate", 800); hours = v.get("hours", 5)
        t0 = ET(v, 0, 0.5); span = v.get("span", max(dur - t0 - 0.8, 2.5))
        u = clamp((t - t0) / span)
        if mode == "route":
            # simplified lower-48 silhouette
            us = [(0.08, 0.32), (0.2, 0.22), (0.45, 0.24), (0.62, 0.22), (0.78, 0.2), (0.92, 0.26), (0.9, 0.42), (0.84, 0.56),
                  (0.86, 0.7), (0.76, 0.66), (0.64, 0.74), (0.5, 0.8), (0.38, 0.72), (0.24, 0.7), (0.12, 0.6), (0.06, 0.46)]
            s.polygon([(cw * x * 0.62, ch * (0.1 + y * 0.9)) for x, y in us], fill=c((40, 52, 70)), outline=c((90, 104, 128)), width=3)
            a_, b_ = (cw * 0.62 * 0.1, ch * (0.1 + 0.5 * 0.9)), (cw * 0.62 * 0.88, ch * (0.1 + 0.35 * 0.9))
            mx, my = (a_[0] + b_[0]) / 2, min(a_[1], b_[1]) - 120
            pts = [((1 - q) ** 2 * a_[0] + 2 * (1 - q) * q * mx + q * q * b_[0], (1 - q) ** 2 * a_[1] + 2 * (1 - q) * q * my + q * q * b_[1]) for q in np.linspace(0, 1, 40)]
            dashed(s, pts[0], pts[-1], WH, 0.0, 1, 1, 1)
            for i in range(1, len(pts)):
                if i / len(pts) <= u:
                    s.line((pts[i - 1], pts[i]), fill=c(G), width=6)
            pi_ = min(int(u * (len(pts) - 1)), len(pts) - 2)
            ang = math.atan2(pts[pi_ + 1][1] - pts[pi_][1], pts[pi_ + 1][0] - pts[pi_][0])
            plane_top(s, pts[pi_][0], pts[pi_][1], ang, 36, WH)
            for p, lab in ((a_, "LOS ANGELES"), (b_, "NEW YORK")):
                s.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=c(Y))
                text(s, (p[0], p[1] + 32), lab, 22, c(WH), "Black")
            cx = cw * 0.82
        else:
            for i in range(3):
                plane_side(s, (t * 120 + i * cw / 3) % (cw * 0.6) + 40, ch * 0.3 + i * 40, 60 - i * 10, (90, 100, 120), 0.4)
            plane_side(s, cw * 0.3, ch * 0.5 + math.sin(t * 1.5) * 8, 150, WH)
            cx = cw * 0.76
        hrs = hours * u if mode == "route" else min(1.0, u * 1.0)
        gal = rate * hrs
        text(s, (cx, ch * 0.3), f"{hrs:.1f} H" if mode == "route" else f"{hrs * 60:.0f} MIN", 54, c(DIM), "Black")
        text(s, (cx, ch * 0.48), f"{gal:,.0f}", 110, c(G), "Black")
        text(s, (cx, ch * 0.48 + 76), "GALLONS OF JET FUEL", 28, c(WH), "Black")
        if v.get("sub"):
            text(s, (cx, ch * 0.48 + 120), v["sub"], 24, c(DIM), "Bold")
    elif mode == "coins":
        s = wing_fill_plane(sc, cw * 0.62, ch * 0.56, ch * 0.42, 0.35 + 0.5 * appear(t, ET(v, 0, 0.5), 3.0), t)
        tx, ty = cw * 0.16, ch * 0.3
        s.rounded_rectangle((tx - 110, ty - 60, tx + 110, ty + 60), 16, fill=c(WH))
        text(s, (tx, ty - 14), "TICKET", 34, c(INK), "Black"); text(s, (tx, ty + 24), "$$$", 30, c(R), "Black")
        for q in range(7):
            u = ((t - ET(v, 0, 0.5)) * 0.6 + q / 7) % 1
            if t < ET(v, 0, 0.5):
                continue
            x = tx + (cw * 0.5 - tx) * u; y = ty + 60 + math.sin(u * math.pi) * -120 + u * ch * 0.25
            s.ellipse((x - 18, y - 18, x + 18, y + 18), fill=c((255, 196, 40), 1 - u * 0.3), outline=c((196, 136, 20)), width=3)
        text(s, (cw / 2, ch - 40), v.get("label", "THE EXTRA GOES STRAIGHT INTO THE TANK"), 34, c(Y, appear(t, ET(v, 0, 0.5), 0.4)), "Black", stroke=4)
    elif mode == "split":
        plane_top(s, cw * 0.5, ch * 0.5, 0, cw * 0.36, (220, 226, 236))
        rows, cols = 6, 14
        k = appear(t, ET(v, 0, 0.6), 2.0)
        for r_ in range(rows):
            for q in range(cols):
                x = cw * 0.24 + q * cw * 0.034; y = ch * 0.5 + (r_ - 2.5) * 16
                kk = clamp(k * 1.4 - (q + r_ * cols) / (rows * cols))
                s.rounded_rectangle((x - 6, y - 6, x + 6, y + 6), 3, fill=c(mix((90, 100, 120), G, kk)))
        text(s, (cw / 2, ch * 0.16), v.get("label", "≈ 4,000 GALLONS ÷ EVERY SEAT"), 44, c(G, k), "Black", stroke=4)
    paste_card(img, sc, box, a0)


def v_costpie(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (24, 30, 40), (12, 15, 20)); s = ImageDraw.Draw(sc, "RGBA")
    f0, f1 = v.get("from", 25), v.get("to", 33)
    k = appear(t, ET(v, 1, dur * 0.55), 1.2)
    ki = appear(t, ET(v, 0, 0.3), 0.8)
    pct = f0 + (f1 - f0) * k
    cx, cy, r = cw * 0.32, ch * 0.52, ch * 0.36
    s.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c((70, 80, 100)))
    others = [("LABOR", 0.3, (110, 130, 170)), ("PLANES & UPKEEP", 0.2, (90, 110, 150)), ("EVERYTHING ELSE", 0.5, (80, 94, 120))]
    start = -90 + 360 * pct / 100 * ki
    rest = 360 - 360 * pct / 100 * ki
    for nm, share, col in others:
        s.pieslice((cx - r, cy - r, cx + r, cy + r), start, start + rest * share, fill=c(col), outline=c((24, 30, 40)), width=4)
        start += rest * share
    s.pieslice((cx - r - 14 * k, cy - r - 14 * k, cx + r + 14 * k, cy + r + 14 * k), -90, -90 + 360 * pct / 100 * ki, fill=c(G))
    text(s, (cw * 0.74, ch * 0.36), f"≈ {pct:.0f}%", 120, c(G, ki), "Black")
    text(s, (cw * 0.74, ch * 0.36 + 86), "OF AIRLINE COSTS = FUEL", 32, c(WH, ki), "Black")
    text(s, (cw * 0.74, ch * 0.36 + 136), v.get("sub0", "2025: ABOUT A QUARTER") if k < 0.5 else v.get("sub1", "2026: NEARLY A THIRD (IATA)"), 28, c(DIM, ki), "Bold")
    paste_card(img, sc, box, a0)


def v_board(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (16, 18, 22), (8, 9, 12)); s = ImageDraw.Draw(sc, "RGBA")
    rows = v.get("rows", [["06:10", "DENVER", "$89"], ["09:45", "CHICAGO", "$212"], ["13:20", "ATLANTA", "$98"],
                          ["16:05", "BOSTON", "$264"], ["21:50", "PHOENIX", "$79"], ["23:15", "SEATTLE", "$94"]])
    cut = v.get("cut", [4, 0, 2, 5])
    text(s, (60, 60), "DEPARTURES", 40, c(Y), "Black", "lm")
    for j, hdr in enumerate(("TIME", "TO", "FARE", "STATUS")):
        text(s, (60 + j * cw * 0.23, 120), hdr, 24, c(DIM), "Black", "lm")
    for i, (tm, dst, fare) in enumerate(rows):
        y = 180 + i * (ch - 240) / len(rows)
        ka = appear(t, 0.1 + i * 0.08, 0.3)
        ci = cut.index(i) if i in cut else None
        kc = appear(t, ET(v, ci, 0.6 + ci * 0.7), 0.25) if ci is not None else 0
        s.rectangle((40, y - 28, cw - 40, y + 28), fill=c((30, 32, 40) if i % 2 else (24, 26, 32), ka))
        for j, val in enumerate((tm, dst, fare)):
            text(s, (60 + j * cw * 0.23, y), val, 34, c(mix(WH, DIM, kc), ka), "Black", "lm")
        if kc > 0:
            fx = 60 + 2 * cw * 0.23
            s.line((fx - 6, y, fx + F(34, "Black").getlength(fare) + 6, y), fill=c(R, kc), width=5)
        flip = kc
        st = "CANCELLED" if flip > 0.5 else "ON TIME"
        sq = abs(math.cos(flip * math.pi))
        text(s, (60 + 3 * cw * 0.23, y), st, int(32 * max(sq, 0.2)), c(R if flip > 0.5 else G, ka), "Black", "lm")
    if v.get("label"):
        text(s, (cw / 2, ch - 34), v["label"], 30, c(Y, appear(t, ET(v, len(cut) - 1, dur * 0.7), 0.4)), "Black", stroke=3)
    paste_card(img, sc, box, a0)


def v_seesaw(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (24, 30, 40), (12, 15, 20)); s = ImageDraw.Draw(sc, "RGBA")
    k = appear(t, ET(v, 0, dur * 0.35), 1.4)
    px, py = cw * 0.45, ch * 0.72
    s.polygon([(px - 60, py + 110), (px + 60, py + 110), (px, py)], fill=c((90, 100, 120)))
    ang = -0.18 * k
    L = cw * 0.36
    ca, sa = math.cos(ang), math.sin(ang)
    l_end = (px - L * ca, py - L * sa); r_end = (px + L * ca, py + L * sa)
    s.line((l_end, r_end), fill=c((200, 206, 216)), width=16)
    # left: seats (shrinking)
    nseat = int(round(9 - 4 * k))
    for i in range(nseat):
        x = l_end[0] + 30 + (i % 3) * 52; y = l_end[1] - 40 - (i // 3) * 54
        s.rounded_rectangle((x - 20, y - 22, x + 20, y + 22), 8, fill=c(Y))
    text(s, (l_end[0] + 80, l_end[1] + 60), "SEATS", 32, c(Y), "Black")
    # right: travelers (same)
    for i in range(12):
        x = r_end[0] - 170 + (i % 4) * 48; y = r_end[1] - 18 - (i // 4) * 54
        person_icon(s, x, y, 40, WH)
    text(s, (r_end[0] - 100, r_end[1] + 60), "TRAVELERS", 32, c(WH), "Black")
    fare = v.get("fare0", 180) + (v.get("fare1", 260) - v.get("fare0", 180)) * k
    s.rounded_rectangle((cw * 0.78, ch * 0.12, cw * 0.97, ch * 0.3), 18, fill=c(mix(WH, R, k * 0.7)))
    text(s, (cw * 0.875, ch * 0.21), f"${fare:.0f}", 64, c(INK), "Black")
    text(s, (cw * 0.875, ch * 0.36), "TYPICAL FARE", 24, c(DIM), "Black")
    if v.get("chip_note"):
        text(s, (cw * 0.875, ch * 0.41), v["chip_note"], 20, c(DIM), "Bold")
    title(s, cw, t, v, T)
    paste_card(img, sc, box, a0)


def v_moneybag(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (24, 30, 40), (12, 15, 20)); s = ImageDraw.Draw(sc, "RGBA")
    k = appear(t, ET(v, 0, 0.6), 2.4)
    bx, by = cw * 0.3, ch * 0.6
    r = ch * 0.26 * (1 - 0.45 * k)
    s.ellipse((bx - r, by - r * 0.9, bx + r, by + r), fill=c((120, 170, 90)))
    s.polygon([(bx - r * 0.35, by - r * 0.85), (bx + r * 0.35, by - r * 0.85), (bx + r * 0.2, by - r * 1.25), (bx - r * 0.2, by - r * 1.25)], fill=c((100, 150, 76)))
    text(s, (bx, by + r * 0.05), "$", int(r * 1.1), c((240, 250, 230)), "Black")
    nx, ny = cw * 0.72, ch * 0.5
    s.rounded_rectangle((nx - 40, ny - 120, nx + 40, ny + 140), 16, fill=c((60, 66, 80)))
    s.polygon([(nx - 40, ny - 120), (nx - 140, ny - 160), (nx - 140, ny - 120), (nx - 40, ny - 90)], fill=c((40, 44, 54)))
    text(s, (nx, ny + 190), "FUEL", 34, c(G), "Black")
    for q in range(6):
        u = (t * 0.7 + q / 6) % 1
        if t < ET(v, 0, 0.6):
            continue
        x = bx + r + (nx - 140 - bx - r) * u; y = by - r * 0.4 - math.sin(u * math.pi) * 110
        s.ellipse((x - 16, y - 16, x + 16, y + 16), fill=c((255, 196, 40), 1 - u * 0.4), outline=c((196, 136, 20)), width=3)
    text(s, (cw / 2, 56), v.get("label", "RECORD REVENUE · LOWER PROFIT FORECASTS"), 36, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0)


VISUALS = {k[2:]: f for k, f in dict(globals()).items() if k.startswith("v_")}

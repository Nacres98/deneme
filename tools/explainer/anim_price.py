"""Animated scenes for Behind The Price 04 (prices never come back down). Drawn in code, BLS numbers passed in edit.json.

    staircase   price staircase: a $100 cart tag climbs year steps. modes: climb / ghost (dashed "back to 2020?" crossed out)
                / slow (step heights shown as % labels, the last one highlighted) / fall (a staircase going DOWN, red)
    speedo      speedometer: inflation is a speed. needle rolls through values at anchors (vals, at), labels
    peakdrop    one item's price rides a mountain: start -> peak (RECORD flag) -> now, with a big change stamp. icon egg|car|pump
    ratchet     a ratchet wheel with a pawl: labels click up one tooth at a time; a push down is blocked (red X)
    frequency   how often you see a price: a year of weekly boxes lighting up vs one box every few years
    race        two climbers on a staircase: PAY vs PRICES with % counters; mode "you" adds a third climber who falls behind
    target      a target board: bullseye 2%, a dart lands; 0% and 9% rings marked
Common keys: "at" (anchor words -> element times), "title", "tag" (mascot expression).
"""
import math

from PIL import Image, ImageDraw

from tools.explainer.anim import F, clamp, ease, appear, ET, c, mix, text, card, paste_card, bg
from tools.explainer.anim_avi import dashed

INK = (10, 14, 24)
PAPER = (236, 238, 244)
TAGC = (255, 214, 92)


def pal(T):
    return T["g"], T["y"], T["r"], T["w"], T["dim"]


def title(s, cw, t, v, T, y=52):
    if v.get("title"):
        text(s, (cw / 2, y), v["title"], 40, c(T["w"], appear(t, 0.1, 0.4)), "Black", stroke=4)


def price_tag(s, x, y, w, label, a=1.0, col=TAGC, ang=0.0, size=None):
    """Hanging price tag centred on (x, y)."""
    h = w * 0.52
    lay = Image.new("RGBA", (int(w * 1.4), int(w * 1.4)), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    ox, oy = lay.width / 2 - w / 2, lay.height / 2 - h / 2
    g.polygon([(ox, oy + h * 0.5), (ox + h * 0.42, oy), (ox + w, oy), (ox + w, oy + h), (ox + h * 0.42, oy + h)], fill=c(col, 1))
    g.ellipse((ox + h * 0.22, oy + h * 0.38, ox + h * 0.46, oy + h * 0.62), fill=c(INK, 1))
    text(g, (ox + w * 0.6, oy + h / 2), label, size or h * 0.55, c(INK, 1), "Black")
    if ang:
        lay = lay.rotate(ang, resample=Image.BICUBIC)
    if a < 1:
        lay.putalpha(lay.getchannel("A").point(lambda q: int(q * a)))
    s._image.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)


def cart(s, x, y, sz, col, a=1.0):
    """Shopping cart standing on y (wheels), centred on x."""
    w = sz
    s.line((x - w * 0.62, y - w * 0.78, x - w * 0.46, y - w * 0.78, x - w * 0.34, y - w * 0.18, x + w * 0.42, y - w * 0.18),
           fill=c(col, a), width=max(3, int(sz * 0.07)), joint="curve")
    s.polygon([(x - w * 0.42, y - w * 0.66), (x + w * 0.55, y - w * 0.66), (x + w * 0.45, y - w * 0.3), (x - w * 0.32, y - w * 0.3)],
              fill=c(col, 0.35 * a), outline=c(col, a))
    for wx in (-0.25, 0.32):
        s.ellipse((x + w * wx - w * 0.08, y - w * 0.12, x + w * wx + w * 0.08, y + w * 0.04), fill=c(col, a))


def egg(s, x, y, r, a=1.0):
    s.ellipse((x - r * 0.78, y - r, x + r * 0.78, y + r * 0.86), fill=c((250, 244, 230), a), outline=c((200, 186, 160), a), width=3)


def car_icon(s, x, y, w, col, a=1.0):
    s.rounded_rectangle((x - w / 2, y - w * 0.26, x + w / 2, y), int(w * 0.08), fill=c(col, a))
    s.polygon([(x - w * 0.3, y - w * 0.26), (x - w * 0.16, y - w * 0.46), (x + w * 0.2, y - w * 0.46), (x + w * 0.32, y - w * 0.26)], fill=c(col, a))
    s.polygon([(x - w * 0.22, y - w * 0.27), (x - w * 0.13, y - w * 0.41), (x + w * 0.02, y - w * 0.41), (x + w * 0.02, y - w * 0.27)], fill=c((170, 210, 240), a))
    s.polygon([(x + w * 0.06, y - w * 0.27), (x + w * 0.06, y - w * 0.41), (x + w * 0.18, y - w * 0.41), (x + w * 0.25, y - w * 0.27)], fill=c((170, 210, 240), a))
    for wx in (-0.3, 0.3):
        s.ellipse((x + w * wx - w * 0.1, y - w * 0.1, x + w * wx + w * 0.1, y + w * 0.1), fill=c(INK, a))
        s.ellipse((x + w * wx - w * 0.045, y - w * 0.045, x + w * wx + w * 0.045, y + w * 0.045), fill=c((190, 194, 204), a))


def pump_icon(s, x, y, w, col, a=1.0):
    s.rounded_rectangle((x - w * 0.3, y - w, x + w * 0.3, y), int(w * 0.06), fill=c(col, a))
    s.rounded_rectangle((x - w * 0.2, y - w * 0.88, x + w * 0.2, y - w * 0.62), int(w * 0.04), fill=c((30, 40, 60), a))
    s.line((x + w * 0.3, y - w * 0.7, x + w * 0.48, y - w * 0.6, x + w * 0.48, y - w * 0.25), fill=c(col, a), width=max(3, int(w * 0.06)))


def stamp(sc, cx, cy, label, col, k, size=96, rot=-8):
    if k <= 0:
        return
    f = F(size, "Black"); tw = f.getlength(label)
    st = Image.new("RGBA", (int(tw + 80), int(size * 1.6)), (0, 0, 0, 0)); g = ImageDraw.Draw(st)
    g.rounded_rectangle((6, 6, st.width - 6, st.height - 6), 22, outline=c(col, k), width=10)
    text(g, (st.width / 2, st.height / 2 + 4), label, size, c(col, k), "Black")
    sz = 1 + 0.6 * (1 - k)
    st = st.resize((max(1, int(st.width * sz)), max(1, int(st.height * sz)))).rotate(rot, expand=True, resample=Image.BICUBIC)
    sc.paste(st, (int(cx - st.width / 2), int(cy - st.height / 2)), st)


# ================================================================ staircase
def v_staircase(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    sc = bg(cw, ch, (20, 30, 52), (8, 12, 26)); s = ImageDraw.Draw(sc, "RGBA")
    mode = v.get("mode", "climb")
    steps = v.get("steps") or [["2020", 100], ["2021", 105], ["2022", 113], ["2023", 118], ["2024", 121], ["2025", 125], ["2026", 131]]
    n = len(steps)
    vals = [x[1] for x in steps]
    lo, hi = v.get("ymin", min(vals) * 0.9), v.get("ymax", max(vals) * 1.04)
    x0, x1 = cw * 0.1, cw * 0.8
    yb, yt = ch * 0.86, ch * 0.2
    sw = (x1 - x0) / n
    Y_ = lambda val: yb - (yb - yt) * (val - lo) / (hi - lo)
    # time each step appears: anchors spread over the steps, else even spread over 70% of the scene
    t_start = ET(v, 0, 0.0)
    t_end = ET(v, 1, dur * 0.7) if len(v.get("at") or []) > 1 else dur * 0.7
    t_end = max(t_end, t_start + 0.6)
    per = (t_end - t_start) / max(1, n - 1)
    col = R if mode == "fall" else G
    tagx = tagy = None
    shown = 0
    for i, (lab, val) in enumerate(steps):
        st = t_start + i * per - 0.3 if i else -1.0
        k = ease((t - st) / 0.45)
        if k <= 0:
            continue
        shown = i
        top = Y_(val)
        h = (yb - top) * k
        x = x0 + i * sw
        hl = (i == n - 1 and mode in ("slow", "climb"))
        if mode == "slow" and str(steps[-1][0]).upper() == "NOW":
            hl = i == n - 2
        fill = mix(col, (255, 255, 255), 0.25) if hl else mix(col, (20, 30, 52), 0.25 + 0.35 * (1 - i / max(1, n - 1)))
        s.rectangle((x, yb - h, x + sw + 1, yb), fill=c(fill, 0.95))
        s.line((x, yb - h, x + sw, yb - h), fill=c(WH, 0.9), width=5)
        text(s, (x + sw / 2, yb + 34), str(lab), 30, c(DIM if not hl else WH, k), "Black")
        if mode == "slow" and i > 0 and not (i == n - 1 and str(lab).upper() == "NOW"):
            pct = (val / steps[i - 1][1] - 1) * 100
            text(s, (x + sw / 2, yb - h - 40), f"{'+' if pct >= 0 else ''}{pct:.1f}%" if abs(pct) < 9.95 else f"{pct:+.0f}%", 34,
                 c(Y if hl else WH, k * (1.0 if hl else 0.8)), "Black", stroke=3)
        if mode in ("climb", "ghost", "fall") and v.get("show_vals", True):
            fmt = v.get("fmt", "${:.0f}")
            if i in (0, n - 1):
                text(s, (x + sw / 2, yb - h + 40), fmt.format(val), 34, c(INK, k * 0.9), "Black")
        tagx, tagy = x + sw / 2, yb - h
    # the cart rides the top of the newest step
    if tagx is not None and v.get("cart", True):
        bob = math.sin(t * 3) * 3
        cart(s, tagx - 4, tagy - 6 + bob, 90, WH)
        if v.get("cart_label", True):
            val = steps[shown][1]
            price_tag(s, tagx + 70, tagy - 110 + bob, 150, v.get("fmt", "${:.0f}").format(val), ang=8)
    if mode == "ghost":
        k = appear(t, ET(v, 2, dur * 0.72), 0.6)
        if k > 0:
            p0 = (x0 + (n - 1) * sw + sw / 2, Y_(vals[-1]) - 20)
            p1 = (x0 + sw / 2 + (p0[0] - x0 - sw / 2) * (1 - k), p0[1] + (Y_(vals[0]) - 20 - p0[1]) * (1 - (1 - k)))
            dashed(s, p0, p1, Y, 0.9, w=6)
            text(s, (cw * 0.3, ch * 0.12), v.get("ghost_label", "BACK TO 2020 PRICES?"), 50, c(Y, k), "Black", stroke=4)
            kx = appear(t, ET(v, 2, dur * 0.72) + 0.8, 0.3)
            if kx > 0:
                cx, cy = cw * 0.3, ch * 0.12
                s.line((cx - 330, cy - 24, cx + 330, cy + 24), fill=c(R, kx), width=12)
                stamp(sc, cx, cy + 130, v.get("stamp", "NOT HAPPENING"), R, kx, size=56)
    if mode == "slow":
        k = appear(t, ET(v, 2, dur * 0.75), 0.5)
        if k > 0:
            text(s, (cw * 0.32, ch * 0.14), v.get("note", "SMALLER STEP. STILL UP."), 56, c(Y, k), "Black", stroke=4)
    if mode == "fall":
        k = appear(t, ET(v, 2, dur * 0.8), 0.5)
        if k > 0 and v.get("note"):
            text(s, (cw * 0.62, ch * 0.24), v["note"], 54, c(R, k), "Black", stroke=4)
    title(s, cw, t, v, T)
    paste_card(img, sc, box, 1.0)


# ================================================================ speedo
def v_speedo(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    sc = bg(cw, ch, (22, 26, 44), (8, 10, 22)); s = ImageDraw.Draw(sc, "RGBA")
    cx, cy, rad = cw * 0.38, ch * 0.68, ch * 0.5
    mx = v.get("max", 10)
    a0, a1 = math.radians(200), math.radians(-20)
    ang = lambda val: a0 + (a1 - a0) * clamp(val / mx)
    # dial bands: green (0-3), yellow (3-6), red (6+)
    for lo_, hi_, colr in ((0, 3, G), (3, 6, Y), (6, mx, R)):
        st, en = ang(lo_), ang(hi_)
        pts_o = [(cx + rad * math.cos(st + (en - st) * q / 30), cy - rad * math.sin(st + (en - st) * q / 30)) for q in range(31)]
        pts_i = [(cx + rad * 0.82 * math.cos(st + (en - st) * q / 30), cy - rad * 0.82 * math.sin(st + (en - st) * q / 30)) for q in range(31)]
        s.polygon(pts_o + pts_i[::-1], fill=c(colr, 0.85))
    for val in range(0, mx + 1):
        a = ang(val)
        s.line((cx + rad * 0.74 * math.cos(a), cy - rad * 0.74 * math.sin(a), cx + rad * 0.8 * math.cos(a), cy - rad * 0.8 * math.sin(a)),
               fill=c(WH, 0.8), width=4)
        if val % 2 == 0:
            text(s, (cx + rad * 0.64 * math.cos(a), cy - rad * 0.64 * math.sin(a)), f"{val}%", 30, c(WH, 0.85), "Black")
    vals = v.get("vals", [2, 9.1]); labels = v.get("labels", [""] * len(vals))
    times = [ET(v, i, 0.3 + i * dur * 0.35) for i in range(len(vals))]
    cur, k = 0.0, -1
    for i, tm in enumerate(times):
        if t >= tm:
            k = i
    if k >= 0:
        prev = 0.0 if k == 0 else vals[k - 1]
        u = ease((t - times[k]) / 1.1)
        cur = prev + (vals[k] - prev) * u
        cur += math.sin(t * 9) * 0.06 * u
    a = ang(cur)
    s.line((cx, cy, cx + rad * 0.86 * math.cos(a), cy - rad * 0.86 * math.sin(a)), fill=c(WH), width=12)
    s.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=c(WH)); s.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=c(INK))
    text(s, (cx, cy + 80), f"{cur:.1f}% A YEAR", 54, c(WH, appear(t, 0.2, 0.4)), "Black")
    text(s, (cw * 0.78, ch * 0.3), v.get("big", "INFLATION"), 64, c(WH, appear(t, 0.1, 0.4)), "Black")
    text(s, (cw * 0.78, ch * 0.3 + 64), v.get("sub", "= SPEED, NOT PRICE"), 38, c(Y, appear(t, 0.4, 0.4)), "Black")
    if k >= 0 and labels[k]:
        text(s, (cw * 0.78, ch * 0.56), labels[k], 44, c(R if vals[k] > 6 else G, appear(t, times[k] + 0.4, 0.4)), "Black", stroke=3)
    title(s, cw, t, v, T)
    paste_card(img, sc, box, 1.0)


# ================================================================ peakdrop
def v_peakdrop(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    sc = bg(cw, ch, (20, 30, 50), (8, 12, 24)); s = ImageDraw.Draw(sc, "RGBA")
    pts = v["points"]  # [[label, value, text], ...] start, peak, now
    fmt = v.get("fmt", "${:.2f}")
    vals = [p[1] for p in pts]
    hi = max(vals) * 1.18
    x0, x1, yb, yt = cw * 0.12, cw * 0.74, ch * 0.82, ch * 0.18
    X = lambda i: x0 + (x1 - x0) * i / (len(pts) - 1)
    Yv = lambda val: yb - (yb - yt) * val / hi
    s.line((x0, yb, x1 + 40, yb), fill=c(DIM, 0.6), width=3)
    times = [ET(v, i, 0.2 + i * dur * 0.3) for i in range(len(pts))]
    # mountain path between points, drawn progressively
    path = []
    for i in range(len(pts) - 1):
        u = clamp((t - times[i + 1] + 0.9) / 0.9) if t >= times[i] else 0
        for q in range(0, 21):
            f = q / 20
            if f > u:
                break
            e = (1 - math.cos(math.pi * f)) / 2
            path.append((X(i) + (X(i + 1) - X(i)) * f, Yv(vals[i] + (vals[i + 1] - vals[i]) * e)))
    if len(path) > 1:
        s.polygon(path + [(path[-1][0], yb), (path[0][0], yb)], fill=c(mix(Y, (20, 30, 50), 0.6), 0.6))
        s.line(path, fill=c(Y), width=8, joint="curve")
    ico = v.get("icon", "egg")
    for i, (lab, val, txt) in enumerate(pts):
        k = appear(t, times[i], 0.4)
        if k <= 0:
            continue
        x, y = X(i), Yv(val)
        colr = R if i == vals.index(max(vals)) else (G if i == len(pts) - 1 else WH)
        s.ellipse((x - 14, y - 14, x + 14, y + 14), fill=c(colr, k))
        text(s, (x, y - 58), fmt.format(val), 54, c(colr, k), "Black", stroke=4)
        text(s, (x, yb + 36), lab, 30, c(DIM, k), "Black")
        if txt:
            text(s, (x, y - 108), txt, 30, c(colr, k * 0.9), "Black", stroke=3)
    # the icon rides the newest point
    kk = max([i for i, tm in enumerate(times) if t >= tm] or [0])
    ix, iy = (path[-1] if path else (X(0), Yv(vals[0])))
    bob = math.sin(t * 3.4) * 4
    if ico == "egg":
        egg(s, ix, iy + 70 + bob, 30)
    elif ico == "car":
        car_icon(s, ix, iy + 90 + bob, 110, (90, 150, 230))
    else:
        pump_icon(s, ix, iy + 120 + bob, 80, (220, 70, 70))
    ks = appear(t, ET(v, len(pts), times[-1] + 1.0), 0.35)
    if v.get("stamp"):
        stamp(sc, cw * 0.86, ch * 0.32, v["stamp"], G, ks, size=88)
    if v.get("why"):
        text(s, (cw * 0.86, ch * 0.32 + 110), v["why"], 30, c(WH, ks * 0.9), "Black")
    title(s, cw, t, v, T)
    paste_card(img, sc, box, 1.0)


# ================================================================ ratchet
def v_ratchet(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    sc = bg(cw, ch, (24, 28, 46), (10, 12, 24)); s = ImageDraw.Draw(sc, "RGBA")
    cx, cy, rad = cw * 0.36, ch * 0.54, ch * 0.3
    labels = v.get("labels", ["WAGES", "RENT"])
    times = [ET(v, i, 0.4 + i * dur * 0.3) for i in range(len(labels))]
    clicks = sum(ease((t - tm) / 0.35) for tm in times)
    tooth = 2 * math.pi / 16
    push = ET(v, len(labels), dur * 0.72)
    kp = clamp((t - push) / 0.6)
    wob = math.sin(kp * math.pi * 3) * 0.05 * (1 - kp) if kp > 0 else 0
    rot = -clicks * tooth * 1.0 + math.sin(t * 1.2) * 0.01 + wob
    pts = []
    for i in range(16):
        a = rot + i * tooth
        pts += [(cx + rad * math.cos(a), cy + rad * math.sin(a)),
                (cx + rad * 1.18 * math.cos(a + tooth * 0.15), cy + rad * 1.18 * math.sin(a + tooth * 0.15)),
                (cx + rad * math.cos(a + tooth * 0.99), cy + rad * math.sin(a + tooth * 0.99))]
    s.polygon(pts, fill=c((150, 160, 184)), outline=c((90, 98, 120)))
    s.ellipse((cx - rad * 0.7, cy - rad * 0.7, cx + rad * 0.7, cy + rad * 0.7), fill=c((112, 122, 146)))
    s.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=c(INK))
    # pawl resting on the top teeth
    px, py = cx + rad * 0.2, cy - rad * 1.55
    s.line((px + 160, py - 20, px + 6, cy - rad * 1.08), fill=c(Y), width=22)
    s.ellipse((px + 140, py - 40, px + 180, py), fill=c(Y))
    # up arrow
    ka = appear(t, times[0] - 0.2 if times else 0, 0.4)
    ax = cx + rad * 1.65
    s.line((ax, cy + rad * 0.5, ax, cy - rad * 0.6), fill=c(G, ka), width=14)
    s.polygon([(ax - 34, cy - rad * 0.5), (ax + 34, cy - rad * 0.5), (ax, cy - rad * 0.9)], fill=c(G, ka))
    text(s, (ax, cy + rad * 0.5 + 44), "CLICK UP", 34, c(G, ka), "Black")
    for i, lab in enumerate(labels):
        k = appear(t, times[i], 0.4)
        size = 64 if len(lab) < 10 else 50
        text(s, (cw * 0.64, ch * 0.3 + i * 100), lab, size, c(WH, k), "Black", anchor="lm", stroke=3)
        if k > 0:
            text(s, (cw * 0.64 + F(size, "Black").getlength(lab) + 40, ch * 0.3 + i * 100), "▲", 44, c(G, k), "Black")
    if kp > 0:
        lab = v.get("down", "GO DOWN?")
        text(s, (cw * 0.64, ch * 0.3 + len(labels) * 100 + 20), lab, 56, c(R, appear(t, push, 0.3)), "Black", anchor="lm", stroke=3)
        kx = appear(t, push + 0.5, 0.3)
        if kx > 0:
            bx, by, bw = cw * 0.64, ch * 0.3 + len(labels) * 100 + 20, F(56, "Black").getlength(lab)
            s.line((bx - 10, by - 30, bx + bw + 10, by + 30), fill=c(R, kx), width=12)
            stamp(sc, cx, cy, v.get("stamp", "LOCKED"), R, kx, size=80)
    title(s, cw, t, v, T)
    paste_card(img, sc, box, 1.0)


# ================================================================ frequency
def v_frequency(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    sc = bg(cw, ch, (20, 28, 48), (8, 12, 24)); s = ImageDraw.Draw(sc, "RGBA")
    rows = v.get("rows", [["EGGS · BREAD · GROCERIES", "EVERY WEEK", 52], ["A NEW LAPTOP", "EVERY FEW YEARS", 1]])
    times = [ET(v, i, 0.3 + i * dur * 0.4) for i in range(len(rows))]
    x0, x1 = cw * 0.08, cw * 0.92
    for r, (lab, sub, n) in enumerate(rows):
        y = ch * (0.3 + r * 0.38)
        k = appear(t, times[r], 0.4)
        text(s, (x0, y - 70), lab, 44, c(WH, k), "Black", anchor="lm")
        text(s, (x1, y - 70), sub, 40, c(Y if n > 1 else DIM, k), "Black", anchor="rm")
        cols_, size = 26, (x1 - x0) / 26
        for i in range(52):
            cx = x0 + (i % cols_) * size; cy = y + (i // cols_) * size * 0.9
            lit = (i % max(1, 52 // n) == 0) and i // max(1, 52 // n) < n
            on = clamp((t - times[r] - i * 0.03) / 0.2) if lit else 0
            base = c((40, 50, 74), k)
            s.rounded_rectangle((cx + 4, cy + 4, cx + size - 4, cy + size * 0.9 - 4), 8, fill=base)
            if on > 0:
                s.rounded_rectangle((cx + 4, cy + 4, cx + size - 4, cy + size * 0.9 - 4), 8, fill=c(Y if n > 1 else G, on))
                text(s, (cx + size / 2, cy + size * 0.45), "$", size * 0.5, c(INK, on), "Black")
    if v.get("note"):
        text(s, (cw / 2, ch * 0.93), v["note"], 40, c(WH, appear(t, ET(v, len(rows), dur * 0.75), 0.4)), "Black")
    title(s, cw, t, v, T, y=46)
    paste_card(img, sc, box, 1.0)


# ================================================================ race
def climber(s, x, y, col, sz, ph, a=1.0):
    """Tiny stick climber standing on (x, y)."""
    lg = math.sin(ph) * sz * 0.22
    s.line((x, y - sz * 0.5, x - lg, y), fill=c(col, a), width=max(3, int(sz * 0.1)))
    s.line((x, y - sz * 0.5, x + lg, y), fill=c(col, a), width=max(3, int(sz * 0.1)))
    s.line((x, y - sz * 0.5, x, y - sz * 1.0), fill=c(col, a), width=max(4, int(sz * 0.14)))
    s.line((x, y - sz * 0.85, x + sz * 0.3, y - sz * 0.7 - lg * 0.5), fill=c(col, a), width=max(3, int(sz * 0.09)))
    s.ellipse((x - sz * 0.16, y - sz * 1.32, x + sz * 0.16, y - sz * 1.0), fill=c(col, a))


def v_race(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    sc = bg(cw, ch, (20, 30, 50), (8, 12, 24)); s = ImageDraw.Draw(sc, "RGBA")
    racers = v.get("racers", [["PAY", 33.7, "g"], ["PRICES", 30.8, "r"]])
    mx = v.get("max", 40)
    x0, x1, yb, yt = cw * 0.1, cw * 0.72, ch * 0.86, ch * 0.18
    n = 7
    sw = (x1 - x0) / n
    for i in range(n):  # background staircase
        top = yb - (yb - yt) * (i + 1) / n
        s.rectangle((x0 + i * sw, top, x0 + (i + 1) * sw, yb), fill=c((58, 76, 116), 0.95))
        s.line((x0 + i * sw, top, x0 + (i + 1) * sw, top), fill=c(WH, 0.85), width=5)
    text(s, (x0, yb + 32), v.get("from", "JAN 2020"), 30, c(DIM), "Black", anchor="lm")
    text(s, (x1, yb + 32), v.get("to", "OCT 2026"), 30, c(DIM), "Black", anchor="rm")
    for j, (lab, val, ck) in enumerate(racers):
        st = ET(v, j, 0.3 + j * 0.4)
        u = ease((t - st) / max(1.5, dur * 0.45))
        prog = clamp(val / mx) * u
        xx = x0 + (x1 - x0) * prog
        step = min(n - 1, int((xx - x0) / sw))
        yy = yb - (yb - yt) * (step + 1) / n
        colr = T[ck]
        off = (j - (len(racers) - 1) / 2) * 34
        climber(s, xx + off, yy, colr, 70, t * 9 * (u < 1), appear(t, st - 0.2, 0.3))
        rowy = ch * 0.2 + j * 78
        text(s, (cw * 0.08, rowy), lab, 44, c(colr, appear(t, st, 0.3)), "Black", anchor="lm")
        text(s, (cw * 0.08 + 470, rowy), f"+{val * u:.0f}%", 52, c(WH, appear(t, st, 0.3)), "Black", anchor="lm")
    if v.get("note"):
        text(s, (cw * 0.5, ch * 0.07), v["note"], 44, c(Y, appear(t, ET(v, len(racers), dur * 0.7), 0.4)), "Black", stroke=3)
    paste_card(img, sc, box, 1.0)


# ================================================================ target
def v_target(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    sc = bg(cw, ch, (22, 28, 48), (8, 12, 24)); s = ImageDraw.Draw(sc, "RGBA")
    cx, cy, rad = cw * 0.36, ch * 0.52, ch * 0.38
    rings = [(1.0, (210, 60, 60)), (0.8, PAPER), (0.6, (210, 60, 60)), (0.4, PAPER), (0.2, G)]
    for f, colr in rings:
        s.ellipse((cx - rad * f, cy - rad * f, cx + rad * f, cy + rad * f), fill=c(colr))
    text(s, (cx, cy), v.get("bull", "2%"), 64, c(INK), "Black")
    kd = ease((t - ET(v, 0, 0.6)) / 0.5)
    dx = cx + 18 + (cw * 0.6) * (1 - kd); dy = cy - 18 - 300 * (1 - kd)
    if t > ET(v, 0, 0.6) - 0.5:
        s.line((dx, dy, dx + 160, dy - 70), fill=c((60, 64, 80)), width=12)
        s.polygon([(dx + 150, dy - 66), (dx + 200, dy - 110), (dx + 196, dy - 60)], fill=c(Y))
        s.polygon([(dx + 150, dy - 66), (dx + 196, dy - 40), (dx + 168, dy - 84)], fill=c(Y))
    k1 = appear(t, ET(v, 1, dur * 0.45), 0.4)
    text(s, (cw * 0.78, ch * 0.3), v.get("big", "THE FED AIMS"), 56, c(WH, appear(t, 0.1, 0.4)), "Black")
    text(s, (cw * 0.78, ch * 0.3 + 70), v.get("sub", "FOR ~2% A YEAR"), 56, c(G, appear(t, 0.3, 0.4)), "Black")
    text(s, (cw * 0.78, ch * 0.53), "NOT", 36, c(DIM, k1), "Black")
    text(s, (cw * 0.78, ch * 0.62), v.get("not", "0%"), 72, c(R, k1), "Black", stroke=3)
    if k1 > 0:
        w_ = F(72, "Black").getlength(v.get("not", "0%")) / 2 + 20
        s.line((cw * 0.78 - w_, ch * 0.62, cw * 0.78 + w_, ch * 0.62), fill=c(R, appear(t, ET(v, 1, dur * 0.45) + 0.6, 0.3)), width=8)
    if v.get("note"):
        text(s, (cw * 0.78, ch * 0.75), v["note"], 34, c(DIM, k1), "Black")
    title(s, cw, t, v, T)
    paste_card(img, sc, box, 1.0)


VISUALS = {k[2:]: f for k, f in dict(globals()).items() if k.startswith("v_")}


# ================================================================ people (one in N)
def v_people(img, d, T, W, H, t, dur, v):
    from tools.explainer.anim_avi import person_icon
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    G, Y, R, WH, DIM = pal(T)
    sc = bg(cw, ch, (24, 26, 40), (10, 10, 20)); s = ImageDraw.Draw(sc, "RGBA")
    n, every = v.get("count", 24), v.get("every", 4)
    cols_ = 8
    kh = appear(t, ET(v, 0, dur * 0.35), 0.5)
    for i in range(n):
        x = cw * 0.12 + (i % cols_) * 110; y = ch * 0.34 + (i // cols_) * 170
        ka = appear(t, 0.1 + i * 0.03, 0.25)
        hit = i % every == every - 1
        colr = mix((150, 160, 184), R, kh) if hit else (150, 160, 184)
        person_icon(s, x, y, 120, colr, ka * (1 - 0.35 * kh * hit + 0.35 * kh * hit * math.sin(t * 5) * 0))
    text(s, (cw * 0.8, ch * 0.4), v.get("big", "1 IN 4"), 130, c(R, kh), "Black")
    text(s, (cw * 0.8, ch * 0.4 + 96), v.get("label", "WORKERS JOBLESS"), 40, c(WH, kh), "Black")
    if v.get("sub"):
        text(s, (cw * 0.8, ch * 0.4 + 150), v["sub"], 30, c(DIM, kh), "Bold")
    title(s, cw, t, v, T)
    paste_card(img, sc, box, 1.0)


VISUALS = {k[2:]: f for k, f in dict(globals()).items() if k.startswith("v_")}

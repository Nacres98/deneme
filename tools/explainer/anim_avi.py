"""Aviation animated scenes (drawn in code, no footage). Registered into render.VISUALS next to anim.py.

    radar       round radar scope, rotating sweep, blips light up as the beam passes; optional counter
    skyroad     open sky with planes crossing in every direction; "NO LANES / NO TRAFFIC LIGHTS / NO BRAKES" chips get crossed out
    threeideas  three mini animations side by side: FLOORS (layers), BUBBLES (separation ring), RELAY (baton handoff)
    layers      side view of the sky as stacked floors; planes cruise on their floor; optional 1,000 FT gap marker and directions
    bubble      top view; every plane carries a glowing ring; ring size 3 MI -> 5 MI; "nudge" mode turns one plane away
Common keys: "at" (anchor words -> element times), "caption", "chip".
"""
import math

import numpy as np
from PIL import Image, ImageDraw

from tools.explainer.anim import F, clamp, ease, appear, ET, c, mix, text, card, paste_card, bg

CY = (79, 195, 247)       # cockpit cyan
OR = (255, 140, 40)       # accent orange
RD = (255, 90, 90)
WH = (245, 248, 252)
DIM = (160, 172, 188)
GRN = (110, 230, 160)     # radar phosphor
SKY_T, SKY_B = (18, 30, 48), (44, 66, 92)


# ---------------------------------------------------------------- props
def plane_top(s, x, y, ang, size, col, a=1.0):
    """Top-view airliner centred on (x, y), pointing at angle `ang` (radians, 0 = right)."""
    ca, sa = math.cos(ang), math.sin(ang)
    def P(px, py):
        return (x + (px * ca - py * sa) * size, y + (px * sa + py * ca) * size)
    body = [P(1.0, 0), P(0.8, -0.09), P(-0.85, -0.08), P(-1.0, 0), P(-0.85, 0.08), P(0.8, 0.09)]
    wing = [P(0.25, -0.08), P(-0.25, -0.95), P(-0.42, -0.95), P(-0.2, -0.08), P(-0.2, 0.08), P(-0.42, 0.95), P(-0.25, 0.95), P(0.25, 0.08)]
    tail = [P(-0.7, -0.06), P(-0.92, -0.38), P(-1.0, -0.38), P(-0.9, 0), P(-1.0, 0.38), P(-0.92, 0.38), P(-0.7, 0.06)]
    for poly in (wing, tail, body):
        s.polygon(poly, fill=c(col, a))


def plane_side(s, x, y, size, col, a=1.0, facing=1):
    """Side-view airliner, nose towards `facing` (1 = right)."""
    f = facing
    def P(px, py):
        return (x + px * size * f, y + py * size)
    s.rounded_rectangle((min(P(-1, -0.12)[0], P(0.95, 0.12)[0]), y - 0.12 * size, max(P(-1, -0.12)[0], P(0.95, 0.12)[0]), y + 0.12 * size),
                        int(0.12 * size), fill=c(col, a))
    s.polygon([P(0.9, -0.1), P(1.08, 0.02), P(0.9, 0.12)], fill=c(col, a))                       # nose
    s.polygon([P(-0.72, -0.1), P(-1.0, -0.62), P(-1.12, -0.62), P(-1.0, -0.05)], fill=c(col, a))  # fin
    s.polygon([P(0.15, 0.04), P(-0.35, 0.42), P(-0.5, 0.42), P(-0.2, 0.04)], fill=c(mix(col, (0, 0, 0), 0.25), a))  # wing
    for k in range(7):  # windows
        wx = P(0.65 - k * 0.2, 0)[0]
        s.ellipse((wx - 0.025 * size, y - 0.055 * size, wx + 0.025 * size, y - 0.005 * size), fill=c((30, 40, 56), a))


def cloud(s, x, y, w, a=0.25):
    for dx, dy, r in ((0, 0, 0.32), (0.28, -0.1, 0.26), (-0.3, 0.02, 0.24), (0.5, 0.05, 0.2), (-0.52, 0.06, 0.18)):
        rr = r * w
        s.ellipse((x + dx * w - rr, y + dy * w - rr * 0.6, x + dx * w + rr, y + dy * w + rr * 0.6), fill=c(WH, a))


def dashed(s, p0, p1, col, a, w=4, dash=18, gap=12):
    L = math.dist(p0, p1)
    if L < 1:
        return
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    u = 0
    while u < L:
        e = min(L, u + dash)
        s.line((p0[0] + ux * u, p0[1] + uy * u, p0[0] + ux * e, p0[1] + uy * e), fill=c(col, a), width=w)
        u = e + gap


def chip(s, x, y, label, col, a, slash=0.0, size=34):
    f = F(size, "Black"); tw = f.getlength(label)
    x0, x1 = x - tw / 2 - 28, x + tw / 2 + 28
    hh = size * 1.0
    s.rounded_rectangle((x0, y - hh, x1, y + hh), 18, fill=c((14, 18, 26), 0.85 * a), outline=c(col, a), width=3)
    text(s, (x, y + 1), label, size, c(col, a), "Black")
    if slash > 0:
        k = ease(slash)
        s.line((x0 - 6, y + hh * 0.75, x0 - 6 + (x1 - x0 + 12) * k, y + hh * 0.75 - hh * 1.5 * k), fill=c(RD, a), width=10)


def sky(cw, ch, t, clouds=True):
    sc = bg(cw, ch, SKY_T, SKY_B)
    s = ImageDraw.Draw(sc, "RGBA")
    rng = np.random.default_rng(5)
    for k in range(60):  # faint stars at the top
        sx, sy = rng.random() * cw, rng.random() * ch * 0.4
        s.point((sx, sy), fill=c(WH, 0.25 + 0.2 * math.sin(t * 2 + k)))
    if clouds:
        for k in range(5):
            x = (rng.random() * cw + t * (12 + 6 * k)) % (cw + 600) - 300
            cloud(s, x, ch * (0.25 + 0.14 * k), 240 + 60 * k, 0.06 + 0.02 * k)
    return sc, s


# ---------------------------------------------------------------- visuals
def v_radar(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (8, 14, 14), (4, 8, 10)); s = ImageDraw.Draw(sc, "RGBA")
    cx, cy = cw * 0.5 if not v.get("counter") else cw * 0.36, ch * 0.52
    R = ch * 0.44
    for k in range(1, 5):  # range rings
        r = R * k / 4
        s.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c(GRN, 0.22), width=2)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        s.line((cx, cy, cx + math.cos(a) * R, cy + math.sin(a) * R), fill=c(GRN, 0.10), width=1)
    sweep = (t * 1.6) % (2 * math.pi)
    for k in range(28):  # sweep fan (trailing glow)
        a1 = sweep - k * 0.03
        s.polygon([(cx, cy), (cx + math.cos(a1) * R, cy + math.sin(a1) * R), (cx + math.cos(a1 - 0.03) * R, cy + math.sin(a1 - 0.03) * R)],
                  fill=c(GRN, 0.22 * (1 - k / 28)))
    s.line((cx, cy, cx + math.cos(sweep) * R, cy + math.sin(sweep) * R), fill=c(GRN, 0.9), width=3)
    rng = np.random.default_rng(11)
    n = v.get("blips", 70)
    grow = appear(t, ET(v, 0, 0.2), max(0.5, v.get("grow", 2.5)))
    conflict = v.get("conflict")
    for i in range(n):
        if i / n > grow:
            continue
        rr = R * math.sqrt(rng.uniform(0.02, 0.92)); a = rng.uniform(0, 2 * math.pi)
        hd = rng.uniform(0, 2 * math.pi); spd = rng.uniform(4, 10)
        bx = cx + math.cos(a) * rr + math.cos(hd) * spd * t; by = cy + math.sin(a) * rr + math.sin(hd) * spd * t
        if math.dist((bx, by), (cx, cy)) > R - 6:
            continue
        ba = math.atan2(by - cy, bx - cx) % (2 * math.pi)
        since = (sweep - ba) % (2 * math.pi)
        glow = max(0.25, 1 - since / (2 * math.pi) * 1.3)
        s.ellipse((bx - 5, by - 5, bx + 5, by + 5), fill=c(GRN, glow))
        s.line((bx, by, bx - math.cos(hd) * 16, by - math.sin(hd) * 16), fill=c(GRN, glow * 0.5), width=2)
    if conflict:  # two blips on a collision line
        kq = appear(t, ET(v, 1, 1.0), 0.5)
        u = clamp((t - ET(v, 1, 1.0)) / 4)
        p1 = (cx - R * 0.6 + R * 0.45 * u, cy - R * 0.2 + R * 0.1 * u); p2 = (cx + R * 0.6 - R * 0.45 * u, cy - R * 0.2 + R * 0.1 * u)
        dashed(s, p1, p2, RD, 0.8 * kq)
        for p in (p1, p2):
            s.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=c(OR, kq))
        text(s, ((p1[0] + p2[0]) / 2, p1[1] - 50), "?", 80, c(RD, kq), "Black", stroke=5)
    if v.get("counter"):
        kc = appear(t, ET(v, 0, 0.2), 0.4)
        val = v["counter"] * ease((t - ET(v, 0, 0.2)) / v.get("count", 2.2))
        num = v.get("prefix", "≈ ") + f"{val:,.0f}"
        fs = 130
        while fs > 60 and F(fs, "Black").getlength(v.get("prefix", "≈ ") + f"{v['counter']:,.0f}") > cw * 0.42:
            fs -= 6
        text(s, (cw * 0.77, ch * 0.44), num, fs, c(OR, kc), "Black")
        text(s, (cw * 0.77, ch * 0.44 + 100), v.get("label", "PLANES IN THE SKY"), 40, c(WH, kc), "ExtraBold")
        if v.get("sub"):
            text(s, (cw * 0.77, ch * 0.44 + 152), v["sub"], 30, c(DIM, kc), "Bold")
    if v.get("caption"):
        text(s, (cw / 2, 52), v["caption"], 40, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0, border=(60, 90, 80))


def v_skyroad(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc, s = sky(cw, ch, t)
    paths = [(-0.1, 0.30, 1.1, 0.22, 1), (1.1, 0.45, -0.1, 0.38, -1), (-0.1, 0.62, 1.1, 0.70, 1), (1.1, 0.18, -0.1, 0.30, -1)]
    for i, (x0, y0, x1, y1, f) in enumerate(paths):
        u = ((t * 0.07) + i * 0.27) % 1.0
        x = cw * (x0 + (x1 - x0) * u); y = ch * (y0 + (y1 - y0) * u)
        for k in range(30):  # contrail
            uu = u - k * 0.006
            if uu < 0:
                break
            tx = cw * (x0 + (x1 - x0) * uu) - 60 * f; ty = ch * (y0 + (y1 - y0) * uu)
            s.ellipse((tx - 5, ty - 3, tx + 5, ty + 3), fill=c(WH, 0.20 * (1 - k / 30)))
        plane_side(s, x, y, 70 - i * 6, mix(WH, DIM, i * 0.2), 0.95, f)
    labels = v.get("chips", ["NO LANES", "NO TRAFFIC LIGHTS", "NO BRAKES"])
    for i, lab in enumerate(labels):
        st = ET(v, i, 0.5 + i * dur * 0.22)
        x = cw * (0.22 + 0.28 * i)
        s.rounded_rectangle((x - 230, ch * 0.80 - 10, x + 230, ch * 0.80 + 120), 24, fill=c((10, 16, 26), 0.55 * appear(t, st - 0.2, 0.3)))
        chip(s, x, ch * 0.80 + 55, lab.replace("NO ", ""), WH, appear(t, st - 0.2, 0.3), slash=clamp((t - st) / 0.35), size=50)
    paste_card(img, sc, box, a0)


def _mini_layers(s, x0, y0, w, h, t, a):
    for k in range(4):
        y = y0 + h * (0.2 + 0.2 * k)
        dashed(s, (x0 + 20, y), (x0 + w - 20, y), DIM, 0.35 * a, 2, 10, 8)
        f = 1 if k % 2 == 0 else -1
        u = ((t * 0.12 + k * 0.3) % 1.0)
        px = x0 + 40 + (w - 80) * (u if f == 1 else 1 - u)
        plane_side(s, px, y - 10, 30, CY if f == 1 else OR, a, f)


def _mini_bubble(s, x0, y0, w, h, t, a):
    cx, cy = x0 + w / 2, y0 + h / 2
    r = h * 0.32 * (1 + 0.04 * math.sin(t * 3))
    for k in range(4, 0, -1):
        s.ellipse((cx - r - k * 6, cy - r - k * 6, cx + r + k * 6, cy + r + k * 6), outline=c(CY, 0.06 * a * k), width=3)
    s.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c(CY, 0.08 * a), outline=c(CY, 0.8 * a), width=4)
    plane_top(s, cx, cy, -math.pi / 2 + 0.1 * math.sin(t), h * 0.12, WH, a)


def _tower(s, x, base, hgt, col, a):
    s.rectangle((x - 14, base - hgt, x + 14, base), fill=c(col, a))
    s.polygon([(x - 46, base - hgt - 44), (x + 46, base - hgt - 44), (x + 30, base - hgt), (x - 30, base - hgt)], fill=c(mix(col, CY, 0.5), a))
    s.rectangle((x - 50, base - hgt - 54, x + 50, base - hgt - 44), fill=c(col, a))


def _mini_relay(s, x0, y0, w, h, t, a):
    base = y0 + h * 0.85
    xa, xb = x0 + w * 0.22, x0 + w * 0.78
    _tower(s, xa, base, h * 0.32, (70, 82, 100), a); _tower(s, xb, base, h * 0.32, (70, 82, 100), a)
    u = (t * 0.35) % 1.0
    k = ease(u * 1.6) if u < 0.62 else 1.0
    bx = xa + (xb - xa) * k; by = base - h * 0.55 - math.sin(k * math.pi) * h * 0.18
    s.rounded_rectangle((bx - 30, by - 9, bx + 30, by + 9), 9, fill=c(OR, a))
    for q in range(3):  # radio arcs from the receiving tower
        r = 20 + q * 16 + (t * 30) % 16
        s.arc((xb - r, base - h * 0.32 - 70 - r, xb + r, base - h * 0.32 - 70 + r), 220, 320, fill=c(CY, a * 0.5), width=3)


def v_threeideas(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (16, 20, 28), (10, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    labels = v.get("labels", ["INVISIBLE LANES", "A BUBBLE PER PLANE", "A RELAY RACE"])
    fns = [_mini_layers, _mini_bubble, _mini_relay, _mini_tcas][:len(labels)]
    n = len(labels)
    pw = (cw - 40 * (n + 1)) / n
    for i in range(n):
        st = ET(v, i, 0.3 + i * dur * 0.25)
        a = appear(t, st, 0.45)
        g = appear(t, 0.15 + i * 0.15, 0.4) * (1 - a)  # numbered placeholder until its word is spoken: no empty card
        if g > 0:
            gx = 40 + i * (pw + 40)
            s.rounded_rectangle((gx, 90, gx + pw, 90 + ch * 0.62), 26, fill=c((22, 27, 37), g), outline=c(DIM, 0.35 * g), width=3)
            text(s, (gx + pw / 2, 90 + ch * 0.31), "?", 120, c(DIM, 0.55 * g), "Black")
            text(s, (gx + pw / 2, 90 - 38), str(i + 1), 44, c(OR, 0.6 * g), "Black")
        if a <= 0:
            continue
        x0 = 40 + i * (pw + 40); y0 = 90 + (1 - a) * 40
        s.rounded_rectangle((x0, y0, x0 + pw, y0 + ch * 0.62), 26, fill=c((26, 32, 44), a), outline=c(OR if i == 1 else CY, 0.5 * a), width=3)
        fns[i](s, x0, y0, pw, ch * 0.62, t, a)
        text(s, (x0 + pw / 2, y0 + ch * 0.62 + 56), labels[i], 40 if n == 3 else 32, c(WH, a), "Black")
        text(s, (x0 + pw / 2, y0 - 38), str(i + 1), 44, c(OR, a), "Black")
    paste_card(img, sc, box, a0)


def v_layers(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc, s = sky(cw, ch, t, clouds=False)
    floors = v.get("floors", ["37,000 FT", "36,000 FT", "35,000 FT", "34,000 FT", "33,000 FT"])
    n = len(floors); top, bot = ch * 0.14, ch * 0.88
    ys = [top + (bot - top) * (k + 0.5) / n for k in range(n)]
    dirs_at = ET(v, 1, 1e9)
    kd = appear(t, dirs_at, 0.5)
    for k, (y, lab) in enumerate(zip(ys, floors)):
        ka = appear(t, 0.1 + k * 0.12, 0.4)
        f = 1 if k % 2 == 0 else -1
        col = mix(DIM, CY if f == 1 else OR, kd)
        s.rectangle((0, y - (bot - top) / n / 2 + 2, cw, y + (bot - top) / n / 2 - 2), fill=c(col, 0.035 * ka + 0.03 * kd))
        dashed(s, (210, y + 34), (cw - 30, y + 34), col, 0.35 * ka, 2, 14, 10)
        text(s, (30, y + 4), lab, 30, c(WH, ka), "ExtraBold", "lm")
        for q in range(2):
            u = (t * (0.035 + 0.006 * k) + q * 0.5 + k * 0.17) % 1.0
            x = 260 + (cw - 560) * (u if f == 1 else 1 - u)
            plane_side(s, x, y + 6, 54, mix(WH, CY if f == 1 else OR, 0.6 * kd), ka, f)
        if kd > 0:
            text(s, (cw - 40, y - 26), "EASTBOUND →" if f == 1 else "← WESTBOUND", 26, c(CY if f == 1 else OR, kd), "Black", "rm")
    gk = appear(t, ET(v, 0, 1e9), 0.5)
    if gk > 0:  # 1,000 FT gap marker between two floors
        g0, g1 = v.get("gap", [1, 2])
        x = cw * 0.55; y0, y1 = ys[g0] + 6, ys[g1] + 6
        s.line((x, y0, x, y1), fill=c(OR, gk), width=6)
        for yy in (y0, y1):
            s.line((x - 24, yy, x + 24, yy), fill=c(OR, gk), width=6)
        f_ = F(46, "Black"); lab = v.get("gap_label", "1,000 FT"); tw = f_.getlength(lab)
        s.rounded_rectangle((x + 30, (y0 + y1) / 2 - 36, x + 70 + tw, (y0 + y1) / 2 + 36), 16, fill=c(OR, gk))
        text(s, (x + 50 + tw / 2, (y0 + y1) / 2 + 1), lab, 46, c((16, 18, 24), gk), "Black")
    if v.get("caption"):
        text(s, (cw / 2, 46), v["caption"], 38, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0)


def _ring(s, x, y, r, col, a, fill=0.07):
    for k in range(3, 0, -1):
        s.ellipse((x - r - k * 7, y - r - k * 7, x + r + k * 7, y + r + k * 7), outline=c(col, 0.07 * a * k), width=3)
    s.ellipse((x - r, y - r, x + r, y + r), fill=c(col, fill * a), outline=c(col, 0.85 * a), width=4)


def v_bubble(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (14, 22, 30), (8, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    for gx in range(0, int(cw), 80):  # map grid
        s.line((gx, 0, gx, ch), fill=c(CY, 0.05), width=1)
    for gy in range(0, int(ch), 80):
        s.line((0, gy, cw, gy), fill=c(CY, 0.05), width=1)
    mode = v.get("mode", "grow")
    if mode == "grow":  # one plane; ring grows from 3 MI to 5 MI
        cx, cy = cw * 0.5 + math.sin(t * 0.4) * 30, ch * 0.52
        k1 = appear(t, ET(v, 0, 0.3), 0.6)
        kg = appear(t, ET(v, 1, 1e9), 0.9)
        r = (ch * 0.2) * (1 + 0.66 * kg) * k1
        if r > 2:
            _ring(s, cx, cy, r, OR if kg > 0.5 else CY, 1.0)
            lab = "5 MILES · CRUISE" if kg > 0.5 else "3 MILES · NEAR AIRPORTS"
            s.line((cx + 60, cy, cx + r, cy), fill=c(WH, 0.7 * k1), width=3)
            text(s, (cx + 60 + (r - 60) / 2, cy - 34), lab.split(" · ")[0], 40, c(WH, k1), "Black", stroke=4)
            text(s, (cw / 2, ch - 60), lab.split(" · ")[1], 36, c(OR if kg > 0.5 else CY, k1), "Black")
        plane_top(s, cx, cy, -math.pi / 2, 46, WH)
        for q in range(4):  # distant traffic with their own rings
            ang = q * 1.7 + 0.3
            px = (cw * (0.08 + 0.29 * q) + t * 22 * (1 if q % 2 else -1)) % cw; py = ch * (0.16 if q % 2 else 0.80)
            if abs(px - cw / 2) < ch * 0.4:
                continue
            _ring(s, px, py, 44, DIM, 0.45, 0.04)
            plane_top(s, px, py, 0 if q % 2 else math.pi, 18, DIM, 0.8)
    else:  # "nudge": two converging planes, the controller turns one away before the rings touch
        T0 = ET(v, 0, dur * 0.45)
        r = ch * 0.16
        sp = cw * 0.30 / max(T0, 0.5)              # both close in so the rings almost touch at T0
        ax, ay = cw * 0.18 + sp * 0.5 * t, ch * 0.58
        bt = min(t, T0)
        bx, by = cw * 0.82 - sp * 0.5 * bt, ch * 0.58
        turn = ease(clamp((t - T0) / 0.9))
        bang = math.pi + turn * 1.25              # heading west, turning right = nose swings north
        if t > T0:
            q = t - T0
            bx += sp * 0.9 * q * math.cos(bang); by += sp * 0.9 * q * math.sin(bang)
        gap = math.dist((ax, ay), (bx, by)) - 2 * r
        warn = gap < 60 and turn < 0.4
        dashed(s, (ax + r, ay), (bx - r, by), RD if warn else DIM, 0.6, 3)
        _ring(s, ax, ay, r, CY, 1.0); plane_top(s, ax, ay, 0, 40, WH)
        _ring(s, bx, by, r, RD if warn else OR, 1.0); plane_top(s, bx, by, bang, 40, WH)
        if t > T0:
            text(s, (bx, by - r - 40), v.get("call", "TURN RIGHT"), 34, c(OR, appear(t, T0, 0.3)), "Black", stroke=4)
    if v.get("caption"):
        text(s, (cw / 2, 52), v["caption"], 40, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0, border=(40, 70, 90))



# ================================================================ part 2: the relay race
STAGES = ["TOWER", "DEPARTURE", "CENTER", "CENTER", "CENTER", "APPROACH", "TOWER"]


def _node(s, x, y, label, active, done, a):
    col = OR if active else (CY if done else DIM)
    r = 46 if active else 36
    if active:
        for k in range(4, 0, -1):
            s.ellipse((x - r - k * 8, y - r - k * 8, x + r + k * 8, y + r + k * 8), outline=c(OR, 0.08 * k * a), width=3)
    s.ellipse((x - r, y - r, x + r, y + r), fill=c((24, 30, 42), a), outline=c(col, a), width=5)
    # headset glyph
    s.arc((x - r * 0.5, y - r * 0.55, x + r * 0.5, y + r * 0.35), 180, 360, fill=c(col, a), width=5)
    s.rounded_rectangle((x - r * 0.6, y - r * 0.12, x - r * 0.36, y + r * 0.3), 5, fill=c(col, a))
    s.rounded_rectangle((x + r * 0.36, y - r * 0.12, x + r * 0.6, y + r * 0.3), 5, fill=c(col, a))
    text(s, (x, y + r + 34), label, 26 if not active else 30, c(WH if active else DIM, a), "Black")


def v_relay(img, d, T, W, H, t, dur, v):
    """A chain of control positions; the plane flies along, the active one glows, a baton jumps between them."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (16, 22, 32), (8, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    st = v.get("stages", STAGES); n = len(st)
    xs = [120 + (cw - 240) * i / (n - 1) for i in range(n)]
    y = ch * 0.58
    focus = v.get("focus")
    if focus is None:  # run through all stages over the scene
        prog = clamp((t - 0.3) / max(dur - 0.8, 1)) * (n - 1)
    else:
        prog = focus + min(0.0, 0)
    for i in range(n - 1):
        s.line((xs[i] + 40, y, xs[i + 1] - 40, y), fill=c(CY if i < prog else DIM, 0.6), width=4)
    for i, lab in enumerate(st):
        _node(s, xs[i], y, lab, int(round(prog)) == i if focus is None else i == focus, i < prog, appear(t, 0.1 + i * 0.06, 0.3))
    # plane on an arc above the chain
    px = xs[0] + (xs[-1] - xs[0]) * prog / (n - 1)
    py = y - 150 - math.sin(clamp(prog / (n - 1)) * math.pi) * 120
    plane_side(s, px, py, 62, WH, 1.0, 1)
    if focus is None:  # baton hop between neighbours
        fr = prog % 1.0
        i0 = int(prog)
        if i0 < n - 1 and fr > 0.55:
            k = ease((fr - 0.55) / 0.45)
            bx = xs[i0] + (xs[i0 + 1] - xs[i0]) * k; by = y - 70 - math.sin(k * math.pi) * 60
            s.rounded_rectangle((bx - 28, by - 9, bx + 28, by + 9), 9, fill=c(OR))
        hand = min(n - 1, int(prog))
        text(s, (cw / 2, 60), f"HANDOFFS: {hand}" + ("+" if hand >= n - 1 and v.get("plus") else ""), 44, c(OR, a0), "Black")
    if v.get("counter"):
        kc = appear(t, ET(v, 0, 0.6), 0.4)
        val = v["counter"] * ease((t - ET(v, 0, 0.6)) / 1.4)
        text(s, (cw / 2, 92), f"{val:,.0f}", 110, c(OR, kc), "Black")
        text(s, (cw / 2, 172), v.get("label", ""), 36, c(WH, kc), "ExtraBold")
    if v.get("caption"):
        text(s, (cw / 2, 60), v["caption"], 40, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0)


US = [(0.06, 0.18), (0.13, 0.08), (0.30, 0.10), (0.48, 0.13), (0.62, 0.12), (0.72, 0.2), (0.80, 0.14), (0.90, 0.10), (0.95, 0.2),
      (0.88, 0.34), (0.86, 0.48), (0.80, 0.62), (0.84, 0.86), (0.78, 0.9), (0.72, 0.72), (0.60, 0.74), (0.50, 0.88), (0.42, 0.80),
      (0.30, 0.74), (0.18, 0.66), (0.08, 0.52), (0.04, 0.34)]
_MAP = {}


def _centers_map(w, h):
    if (w, h) in _MAP:
        return _MAP[(w, h)]
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon([(x * w, y * h) for x, y in US], fill=255)
    mask = np.array(m) > 0
    rng = np.random.default_rng(21)
    pts = []
    while len(pts) < 21:
        x, y = rng.random() * w, rng.random() * h
        if mask[int(y), int(x)] and all(math.dist((x, y), q) > w * 0.09 for q in pts):
            pts.append((x, y))
    yy, xx = np.mgrid[0:h, 0:w]
    dd = np.stack([(xx - px) ** 2 + (yy - py) ** 2 for px, py in pts])
    lab = dd.argmin(0)
    lab[~mask] = -1
    edge = np.zeros_like(mask)
    edge[:, 1:] |= lab[:, 1:] != lab[:, :-1]; edge[1:, :] |= lab[1:, :] != lab[:-1, :]
    edge &= mask | np.roll(mask, 1, 0) | np.roll(mask, 1, 1)
    _MAP[(w, h)] = (lab, edge, pts)
    return _MAP[(w, h)]


def v_usmap(img, d, T, W, H, t, dur, v):
    """Simplified map split into 21 en-route centers; a flight crosses and lights up each center (and its sectors)."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (14, 20, 30), (8, 12, 18))
    mw, mh = int(cw * 0.78), int(ch * 0.78)
    lab, edge, pts = _centers_map(mw // 2, mh // 2)
    path0, path1 = (0.10, 0.30), (0.88, 0.36)
    u = clamp((t - 0.4) / max(dur - 0.8, 1))
    px, py = path0[0] + (path1[0] - path0[0]) * u, path0[1] + (path1[1] - path0[1]) * u - math.sin(u * math.pi) * 0.08
    cur = lab[min(lab.shape[0] - 1, int(py * lab.shape[0])), min(lab.shape[1] - 1, int(px * lab.shape[1]))]
    visited = set()
    for k in range(40):
        uu = u * k / 39
        qx, qy = path0[0] + (path1[0] - path0[0]) * uu, path0[1] + (path1[1] - path0[1]) * uu - math.sin(uu * math.pi) * 0.08
        visited.add(int(lab[int(qy * lab.shape[0]), int(qx * lab.shape[1])]))
    rgb = np.zeros(lab.shape + (3,), np.float32); al = np.zeros(lab.shape, np.float32)
    inside = lab >= 0
    rgb[inside] = (34, 44, 60); al[inside] = 1
    for vv in visited:
        if vv >= 0:
            rgb[lab == vv] = (30, 70, 96)
    if cur >= 0:
        rgb[lab == cur] = (120, 70, 30)
    rgb[edge] = (79, 195, 247); al[edge] = 1
    layer = Image.fromarray(rgb.astype(np.uint8)).resize((mw, mh), Image.NEAREST)
    mask = Image.fromarray((al * 255 * appear(t, 0.1, 0.5)).astype(np.uint8)).resize((mw, mh), Image.NEAREST)
    ox, oy = int((cw - mw) / 2), int(ch * 0.14)
    sc.paste(layer, (ox, oy), mask)
    s = ImageDraw.Draw(sc, "RGBA")
    if cur >= 0 and v.get("sectors", True):  # dashed sector lines inside the active center
        cx, cy = pts[cur][0] * 2 + ox, pts[cur][1] * 2 + oy
        for k in range(3):
            ang = t * 0.2 + k * 2.1
            dashed(s, (cx, cy), (cx + math.cos(ang) * 90, cy + math.sin(ang) * 90), OR, 0.7, 2, 8, 6)
    pts_path = []
    for k in range(int(40 * u) + 1):
        uu = k / 39
        pts_path.append((ox + mw * (path0[0] + (path1[0] - path0[0]) * uu), oy + mh * (path0[1] + (path1[1] - path0[1]) * uu - math.sin(uu * math.pi) * 0.08)))
    if len(pts_path) > 1:
        s.line(pts_path, fill=c(WH, 0.8), width=4)
    plane_top(s, ox + mw * px, oy + mh * py, math.atan2((path1[1] - path0[1]) - math.cos(u * math.pi) * math.pi * 0.08, path1[0] - path0[0]), 26, WH)
    text(s, (cw / 2, 52), v.get("caption", "21 EN-ROUTE CENTERS"), 42, c(WH, a0), "Black", stroke=4)
    text(s, (cw - 30, 30), "SIMPLIFIED MAP", 24, c(DIM, a0), "Bold", "rt")
    paste_card(img, sc, box, a0)


def _bubble_box(s, x, y, w, h, txt, col, a, tail="left", size=36):
    s.rounded_rectangle((x, y, x + w, y + h), 26, fill=c((24, 30, 42), 0.95 * a), outline=c(col, a), width=4)
    tx = x + 60 if tail == "left" else x + w - 60
    s.polygon([(tx - 20, y + h - 2), (tx + 20, y + h - 2), (tx + (-30 if tail == "left" else 30), y + h + 40)], fill=c(col, a))
    for i, line in enumerate(txt.split("\n")):
        text(s, (x + 36, y + 46 + i * (size + 14)), line, size, c(WH, a), "ExtraBold", "lm")


def v_readback(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (16, 22, 32), (8, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    # controller headset (left) and cockpit (right)
    _node(s, cw * 0.14, ch * 0.72, "CONTROLLER", True, False, 1.0)
    plane_side(s, cw * 0.84, ch * 0.74, 110, WH, 1.0, -1)
    for q in range(5):  # radio waves travelling
        u = (t * 0.5 + q / 5) % 1.0
        x = cw * 0.22 + (cw * 0.52) * u
        s.arc((x - 30, ch * 0.72 - 50, x + 30, ch * 0.72 + 50), -50, 50, fill=c(CY, 0.6 * (1 - u)), width=4)
    k1 = appear(t, ET(v, 0, 0.3), 0.4); k2 = appear(t, ET(v, 1, dur * 0.55), 0.4)
    _bubble_box(s, cw * 0.06, ch * 0.10, cw * 0.5, 150, v.get("call", "RUNWAY 42, CONTACT CENTER\nON 132.45."), OR, k1, "left")
    _bubble_box(s, cw * 0.44, ch * 0.36, cw * 0.5, 150, v.get("reply", "132.45,\nRUNWAY 42."), CY, k2, "right")
    if k2 > 0:
        text(s, (cw * 0.69, ch * 0.36 - 30), "READ BACK, WORD FOR WORD", 28, c(CY, k2), "Black")
    text(s, (cw - 30, 30), "EXAMPLE CALL", 24, c(DIM, a0), "Bold", "rt")
    paste_card(img, sc, box, a0)


def v_tower(img, d, T, W, H, t, dur, v):
    """Airport at dusk: control tower, runway lights, a plane rolling and lifting off."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc, s = sky(cw, ch, t)
    gy = ch * 0.78
    s.rectangle((0, gy, cw, ch), fill=c((22, 26, 32)))
    s.rectangle((0, gy + 40, cw, gy + 90), fill=c((40, 44, 52)))
    for k in range(0, int(cw), 60):  # runway centre line + edge lights
        s.rectangle((k, gy + 63, k + 30, gy + 67), fill=c(WH, 0.6))
        s.ellipse((k - 3, gy + 37, k + 3, gy + 43), fill=c(OR, 0.5 + 0.5 * math.sin(t * 4 + k)))
    tx = cw * 0.2
    s.rectangle((tx - 22, gy - 300, tx + 22, gy), fill=c((60, 70, 86)))
    s.polygon([(tx - 90, gy - 380), (tx + 90, gy - 380), (tx + 60, gy - 300), (tx - 60, gy - 300)], fill=c((40, 90, 120)))
    s.polygon([(tx - 84, gy - 374), (tx + 84, gy - 374), (tx + 58, gy - 308), (tx - 58, gy - 308)], fill=c(CY, 0.35 + 0.1 * math.sin(t * 2)))
    s.rectangle((tx - 100, gy - 396, tx + 100, gy - 380), fill=c((60, 70, 86)))
    s.ellipse((tx - 8, gy - 420, tx + 8, gy - 404), fill=c(RD, 0.5 + 0.5 * (math.sin(t * 5) > 0)))
    u = clamp((t - 0.5) / max(dur - 0.5, 1))
    px = cw * 0.35 + cw * 0.6 * ease(u); lift = max(0, ease(u) - 0.45) * 2
    py = gy + 30 - lift * 240
    plane_side(s, px, py, 90, WH, 1.0, 1)
    if v.get("counter"):
        kc = appear(t, ET(v, 0, 0.6), 0.4)
        val = v["counter"] * ease((t - ET(v, 0, 0.6)) / 1.4)
        text(s, (cw * 0.66, ch * 0.3), f"{val:,.0f}", 140, c(OR, kc), "Black")
        text(s, (cw * 0.66, ch * 0.3 + 100), v.get("label", "FAA CONTROL TOWERS"), 40, c(WH, kc), "ExtraBold")
    if v.get("caption"):
        text(s, (cw / 2, 52), v["caption"], 40, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0)


def v_terminal(img, d, T, W, H, t, dur, v):
    """Top view of an airport with the approach/departure radar rings; planes climb out and line up."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (14, 22, 30), (8, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    cx, cy = cw * 0.5, ch * 0.55
    for k in range(1, 5):
        r = k * ch * 0.11
        s.ellipse((cx - r * 1.6, cy - r, cx + r * 1.6, cy + r), outline=c(CY, 0.18), width=2)
    s.rounded_rectangle((cx - 90, cy - 12, cx + 90, cy + 12), 6, fill=c((70, 76, 88)))
    s.rounded_rectangle((cx - 30, cy - 70, cx + 30, cy + 70), 6, fill=c((60, 66, 78)))
    for q in range(6):  # traffic around the airport
        ang = t * 0.25 * (1 if q % 2 else -1) + q * 1.05
        rr = ch * (0.18 + 0.05 * (q % 3))
        x = cx + math.cos(ang) * rr * 1.6; y = cy + math.sin(ang) * rr
        hd = ang + (math.pi / 2 if q % 2 else -math.pi / 2)
        plane_top(s, x, y, hd, 22, OR if q == 0 else WH)
    text(s, (cw / 2, 52), v.get("caption", "APPROACH & DEPARTURE"), 42, c(WH, a0), "Black", stroke=4)
    paste_card(img, sc, box, a0, border=(40, 70, 90))


# ================================================================ part 3: 1956 (sepia, respectful)
SEP_T, SEP_B = (70, 56, 40), (34, 26, 18)
SEP = (232, 214, 180)


def propliner(s, x, y, size, col, a=1.0, facing=1):
    plane_side(s, x, y, size, col, a, facing)
    for k in (0.15, -0.05):  # propeller discs
        px = x + k * size * facing
        s.ellipse((px - 4, y + 0.12 * size, px + 4, y + 0.45 * size), fill=c(col, 0.6 * a))


def v_history(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.5)
    sc = bg(cw, ch, SEP_T, SEP_B); s = ImageDraw.Draw(sc, "RGBA")
    mode = v.get("mode", "intro")
    gy = ch * 0.8
    # canyon silhouette
    rng = np.random.default_rng(56)
    ridge = [(0, ch)]
    for k in range(0, 21):
        ridge.append((cw * k / 20, gy - rng.uniform(0, 90) - (60 if 6 < k < 14 else 0)))
    ridge.append((cw, ch))
    s.polygon(ridge, fill=c((60, 42, 28)))
    s.polygon([(cw * 0.35, ch), (cw * 0.42, gy - 20), (cw * 0.58, gy - 10), (cw * 0.66, ch)], fill=c((40, 28, 20)))
    if mode == "intro":
        text(s, (cw / 2, ch * 0.38), "1956", 200, c(SEP, appear(t, 0.2, 0.6)), "Black")
    elif mode == "takeoff":
        u = clamp(t / max(dur, 1))
        for i in range(2):
            ui = clamp(u * 1.3 - i * 0.25)
            propliner(s, cw * (0.08 + 0.7 * ui), ch * (0.62 - 0.32 * ui - 0.08 * i), 70, SEP, appear(t, i * 0.6, 0.4), 1)
        text(s, (cw * 0.1, ch * 0.88), "LOS ANGELES", 34, c(SEP, a0), "Black", "lm")
        text(s, (cw / 2, 60), "JUNE 30, 1956", 46, c(SEP, a0), "Black")
    elif mode == "open":
        for i in range(2):
            ph = t * 0.06 + i * 0.5
            x = (cw * 0.1 + cw * 0.8 * (ph % 1.0)); y = ch * (0.3 + 0.14 * i) + math.sin(t * 0.5 + i) * 20
            propliner(s, x, y, 60, SEP, 1.0, 1)
        k = appear(t, ET(v, 0, 0.8), 0.5)
        f = F(40, "Black"); lab = "OFF AIRWAYS · \"SEE AND BE SEEN\""
        text(s, (cw / 2, 60), lab, 40, c(SEP, k), "Black")
    elif mode == "collide":
        # two flight paths converge over the canyon, then fade to black; no fire, no wreckage
        meet = ET(v, 0, dur * 0.45)
        u = clamp(t / max(meet, 0.5))
        p = (cw * 0.5, ch * 0.36)
        a1 = (cw * 0.12, ch * 0.30); a2 = (cw * 0.16, ch * 0.52)
        for st_, col in ((a1, SEP), (a2, SEP)):
            e = (st_[0] + (p[0] - st_[0]) * u, st_[1] + (p[1] - st_[1]) * u)
            dashed(s, st_, e, col, 0.8 * (1 - appear(t, meet, 0.6)), 4)
        dark = appear(t, meet, 0.8)
        s.rectangle((0, 0, cw, ch), fill=c((0, 0, 0), 0.88 * dark))
        k = appear(t, ET(v, 1, meet + 1.0), 0.6)
        text(s, (cw / 2, ch * 0.42), "128", 190, c(WH, k), "Black")
        text(s, (cw / 2, ch * 0.42 + 130), "LIVES LOST · GRAND CANYON, 1956", 40, c(WH, k), "ExtraBold")
    elif mode == "law":
        k = appear(t, ET(v, 0, 0.6), 0.25)
        s.rounded_rectangle((cw * 0.3, ch * 0.12, cw * 0.7, ch * 0.88), 10, fill=c((236, 222, 192)))
        for i in range(10):
            y = ch * (0.24 + 0.055 * i)
            s.line((cw * 0.34, y, cw * (0.66 - 0.08 * (i % 3)), y), fill=c((150, 130, 100)), width=5)
        text(s, (cw / 2, ch * 0.18), "FEDERAL AVIATION ACT", 34, c((80, 60, 40)), "Black")
        if k > 0:
            st = Image.new("RGBA", (520, 170), (0, 0, 0, 0)); g = ImageDraw.Draw(st)
            g.rounded_rectangle((6, 6, 514, 164), 20, outline=c(RD, k), width=10)
            text(g, (260, 62), "1958", 70, c(RD, k), "Black")
            text(g, (260, 126), "FEDERAL AVIATION AGENCY", 30, c(RD, k), "Black")
            sz = 1 + 0.6 * (1 - k)
            st = st.resize((int(520 * sz), int(170 * sz))).rotate(-8, expand=True, resample=Image.BICUBIC)
            sc.paste(st, (int(cw / 2 - st.width / 2), int(ch * 0.62 - st.height / 2)), st)
    elif mode == "legacy":
        k = appear(t, 0.4, 0.8)
        for i in range(4):
            y = ch * (0.2 + 0.12 * i)
            dashed(s, (40, y), (cw - 40, y), mix(SEP, CY, k), 0.6 * k, 3, 16, 10)
        for i in range(3):
            x = cw * (0.25 + 0.25 * i) + math.sin(t + i) * 20; y = ch * (0.2 + 0.12 * i) - 4
            r = 54
            s.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), outline=c(CY, 0.7 * k), width=3)
            plane_side(s, x, y, 40, mix(SEP, WH, k), 1.0, 1)
    paste_card(img, sc, box, a0, border=(120, 96, 70))


# ================================================================ part 4: holding
def _race(s, cx, cy, w, h, col, a, width=4):
    r = h / 2
    s.arc((cx - w / 2 - r, cy - r, cx - w / 2 + r, cy + r), 90, 270, fill=c(col, a), width=width)
    s.arc((cx + w / 2 - r, cy - r, cx + w / 2 + r, cy + r), 270, 90, fill=c(col, a), width=width)
    s.line((cx - w / 2, cy - r, cx + w / 2, cy - r), fill=c(col, a), width=width)
    s.line((cx - w / 2, cy + r, cx + w / 2, cy + r), fill=c(col, a), width=width)


def _race_pos(cx, cy, w, h, u):
    r = h / 2; L = 2 * w + 2 * math.pi * r; d_ = (u % 1.0) * L
    if d_ < w:
        return cx - w / 2 + d_, cy - r, 0
    d_ -= w
    if d_ < math.pi * r:
        ang = -math.pi / 2 + d_ / r; return cx + w / 2 + math.cos(ang) * r, cy + math.sin(ang) * r, ang + math.pi / 2
    d_ -= math.pi * r
    if d_ < w:
        return cx + w / 2 - d_, cy + r, math.pi
    d_ -= w
    ang = math.pi / 2 + d_ / r; return cx - w / 2 + math.cos(ang) * r, cy + math.sin(ang) * r, ang + math.pi / 2


def v_holding(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    mode = v.get("mode", "race")
    if mode == "stack":
        sc, s = sky(cw, ch, t, clouds=False)
    else:
        sc = bg(cw, ch, (14, 22, 30), (8, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    if mode == "funnel":
        rx, ry = cw * 0.86, ch * 0.55
        s.rounded_rectangle((rx - 30, ry - 120, rx + 30, ry + 120), 8, fill=c((70, 76, 88)))
        text(s, (rx, ry + 160), "1 RUNWAY", 30, c(WH, a0), "Black")
        for q in range(10):
            u = (t * 0.12 + q * 0.1) % 1.0
            lane = (q % 5 - 2) * 0.12
            x = cw * 0.06 + (rx - 80 - cw * 0.06) * u
            y = ry + ch * lane * (1 - u) ** 0.7
            plane_top(s, x, y, math.atan2(-ch * lane * 0.7, rx - cw * 0.06), 24, WH if q % 3 else OR)
        k = appear(t, 0.8, 0.5)
        text(s, (cw * 0.4, 60), "TOO MANY ARRIVALS AT ONCE", 42, c(OR, k), "Black")
    elif mode in ("race", "timer"):
        cx, cy, w, h = cw * 0.5, ch * 0.52, cw * 0.36, ch * 0.42
        k = appear(t, ET(v, 0, 0.3) if mode == "race" else 0.2, 0.6)
        _race(s, cx, cy, w, h, CY, 0.7 * k, 5)
        s.ellipse((cx - w / 2 - 12, cy - h / 2 - 12, cx - w / 2 + 12, cy - h / 2 + 12), fill=c(OR, k))
        text(s, (cx - w / 2, cy - h / 2 - 40), "FIX", 28, c(OR, k), "Black")
        x, y, hd = _race_pos(cx, cy, w, h, t * 0.09)
        plane_top(s, x, y, hd, 36, WH, k)
        if mode == "timer":
            kt = appear(t, ET(v, 0, 0.5), 0.4)
            sx, sy = cx, cy - h / 2 - 90
            s.ellipse((sx - 60, sy - 60, sx + 60, sy + 60), fill=c((24, 30, 42), kt), outline=c(OR, kt), width=6)
            ang = -math.pi / 2 + (t * 1.2 % (2 * math.pi))
            s.line((sx, sy, sx + math.cos(ang) * 46, sy + math.sin(ang) * 46), fill=c(OR, kt), width=6)
            text(s, (cx, cy), "1 MIN", 90, c(OR, kt), "Black")
            text(s, (cx, cy + 80), "EACH STRAIGHT LEG", 34, c(WH, kt), "ExtraBold")
        else:
            text(s, (cw / 2, 60), "HOLDING PATTERN", 44, c(WH, k), "Black")
    elif mode == "stack":
        n = 5; leave = ET(v, 1, dur * 0.55)
        step = ease(clamp((t - leave) / 1.2))
        base = ch * 0.82
        for i in range(n):
            lvl = i - step  # everyone steps down one level after the bottom plane leaves
            y = base - lvl * ch * 0.14
            ka = appear(t, 0.1 + i * 0.15, 0.4)
            if i == 0:
                ka *= 1 - step
            cx, w, h = cw * 0.5, cw * 0.30, ch * 0.075
            _race(s, cx, y, w, h, CY, 0.25 * ka, 3)
            x, yy, hd = _race_pos(cx, y, w, h, t * 0.08 + i * 0.21)
            ex = (cw * 0.9 - x) * step if i == 0 else 0
            plane_top(s, x + ex, yy, hd if i else hd * (1 - step), 26, OR if i == 0 else WH, ka if i else max(0.0, 1 - step) + 0.0)
            if i >= 1:
                text(s, (cw * 0.12, y), f"{(int(round(10 + lvl)) )},000 FT", 30, c(WH, ka), "ExtraBold", "lm")
        k = appear(t, ET(v, 0, 0.8), 0.4)
        s.line((cw * 0.8, base - ch * 0.14 * 2, cw * 0.8, base - ch * 0.14 * 3), fill=c(OR, k), width=5)
        text(s, (cw * 0.82, base - ch * 0.14 * 2.5), "1,000 FT", 34, c(OR, k), "Black", "lm")
        if step > 0:
            text(s, (cw * 0.8, base + 40), "→ CLEARED TO LAND", 32, c(OR, step), "Black")
    elif mode == "gate":
        gy = ch * 0.74
        s.rectangle((0, gy, cw, ch), fill=c((22, 26, 32)))
        s.rounded_rectangle((cw * 0.05, gy - 230, cw * 0.38, gy), 12, fill=c((40, 48, 60)))
        for k in range(6):
            s.rectangle((cw * 0.07 + k * 70, gy - 200, cw * 0.07 + k * 70 + 48, gy - 120), fill=c(CY, 0.25))
        plane_side(s, cw * 0.58, gy - 40, 140, WH, 1.0, -1)
        kb = appear(t, 0.5, 0.4)
        bx, by = cw * 0.62, ch * 0.10
        s.rounded_rectangle((bx, by, bx + 520, by + 190), 14, fill=c((10, 12, 16), kb), outline=c(OR, kb), width=4)
        text(s, (bx + 260, by + 50), "GROUND DELAY", 44, c(OR, kb), "Black")
        text(s, (bx + 260, by + 120), "WAIT AT THE GATE · NOT IN THE AIR", 26, c(WH, kb), "ExtraBold")
        sx, sy = cw * 0.86, gy + 90
        ang = -math.pi / 2 + t * 1.5
        s.ellipse((sx - 40, sy - 40, sx + 40, sy + 40), outline=c(WH, kb), width=5)
        s.line((sx, sy, sx + math.cos(ang) * 30, sy + math.sin(ang) * 30), fill=c(WH, kb), width=5)
    paste_card(img, sc, box, a0, border=(40, 70, 90))


# ================================================================ part 5: the busiest day
def v_calendar(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (18, 22, 30), (10, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    x0, y0, w, h = cw * 0.1, ch * 0.16, cw * 0.32, ch * 0.66
    flip = appear(t, ET(v, 0, 0.5), 0.5)
    s.rounded_rectangle((x0, y0, x0 + w, y0 + h), 24, fill=c(WH))
    s.rounded_rectangle((x0, y0, x0 + w, y0 + h * 0.26), 24, fill=c(RD))
    s.rectangle((x0, y0 + h * 0.18, x0 + w, y0 + h * 0.26), fill=c(RD))
    top, big, sub = v.get("cal", ["2025", "", "FULL YEAR"])
    text(s, (x0 + w / 2, y0 + h * 0.13), top, 60, c(WH), "Black")
    text(s, (x0 + w / 2, y0 + h * 0.58), big, 200 if len(big) < 4 else 110, c((20, 24, 32), flip), "Black")
    text(s, (x0 + w / 2, y0 + h * 0.86), sub, 36, c((90, 96, 110), flip), "Black")
    for k in range(2):
        s.ellipse((x0 + w * (0.3 + 0.4 * k) - 14, y0 - 14, x0 + w * (0.3 + 0.4 * k) + 14, y0 + 14), fill=c(DIM))
    kc = appear(t, ET(v, 1, 0.8), 0.4)
    val = v["value"] * ease((t - ET(v, 1, 0.8)) / v.get("count", 1.8))
    txt = v.get("fmt", "{:,.0f}").format(val)
    text(s, (cw * 0.7, ch * 0.42), txt, 150, c(OR, kc), "Black")
    text(s, (cw * 0.7, ch * 0.42 + 110), v.get("label", "FLIGHTS"), 42, c(WH, kc), "ExtraBold")
    if v.get("sub"):
        text(s, (cw * 0.7, ch * 0.42 + 166), v["sub"], 30, c(DIM, kc), "Bold")
    paste_card(img, sc, box, a0)


def v_storm(img, d, T, W, H, t, dur, v):
    """Weather radar: a thunderstorm cell blocks the lane, the stream of planes bends around it."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (10, 16, 20), (6, 10, 12)); s = ImageDraw.Draw(sc, "RGBA")
    ks = appear(t, ET(v, 0, 0.6), 1.0)
    scx, scy = cw * 0.5, ch * 0.5
    for i, (col, r) in enumerate((((40, 160, 70), 1.0), ((230, 200, 40), 0.7), ((230, 70, 50), 0.42))):
        rr = ch * 0.32 * r * ks * (1 + 0.03 * math.sin(t * 2 + i))
        pts = [(scx + math.cos(a) * rr * (1 + 0.18 * math.sin(a * 3 + t * 0.7 + i)), scy + math.sin(a) * rr * 0.8 * (1 + 0.15 * math.cos(a * 4 + i))) for a in np.linspace(0, 2 * math.pi, 40)]
        s.polygon(pts, fill=c(col, 0.45))
    dev = ks
    for q in range(8):
        u = (t * 0.08 + q / 8) % 1.0
        x = cw * 0.04 + cw * 0.92 * u
        off = math.exp(-((x - scx) / (cw * 0.18)) ** 2) * ch * 0.42 * dev
        y = scy - off
        plane_top(s, x, y, -math.atan2(math.exp(-((x - scx) / (cw * 0.18)) ** 2) * (-2 * (x - scx) / (cw * 0.18) ** 2) * ch * 0.42 * dev, 1), 22, WH)
    dashed(s, (cw * 0.04, scy), (cw * 0.96, scy), DIM, 0.3 * (1 - dev) + 0.15, 2)
    text(s, (cw / 2, 52), v.get("caption", "SUMMER THUNDERSTORMS"), 42, c(WH, a0), "Black", stroke=4)
    paste_card(img, sc, box, a0, border=(40, 80, 60))


def person_icon(s, x, y, sz, col, a=1.0):
    s.ellipse((x - sz * 0.22, y - sz, x + sz * 0.22, y - sz * 0.56), fill=c(col, a))
    s.rounded_rectangle((x - sz * 0.34, y - sz * 0.5, x + sz * 0.34, y), int(sz * 0.18), fill=c(col, a))


def v_crowd(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (18, 22, 30), (10, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    cols, rows = 22, 7
    fill = 0.2 + 0.8 * ease(clamp(t / max(dur * 0.6, 1)))  # never an empty card
    rng = np.random.default_rng(3)
    order = rng.permutation(cols * rows)
    shown = int(cols * rows * fill)
    for idx in order[:shown]:
        i, j = idx % cols, idx // cols
        x = cw * 0.06 + (cw * 0.52) * i / (cols - 1); y = ch * 0.3 + j * 70
        person_icon(s, x, y + 40, 52, [CY, OR, WH, DIM][(i + j) % 4], 0.85)
    kc = appear(t, ET(v, 0, 0.8), 0.4)
    val = v["value"] * ease((t - ET(v, 0, 0.8)) / 1.8)
    fs = 140
    while fs > 70 and F(fs, "Black").getlength(v.get("fmt", "{:.2f}M").format(v["value"])) > cw * 0.36:
        fs -= 6
    lab = v.get("label", "TRAVELERS SCREENED"); ls = 38
    while ls > 22 and F(ls, "ExtraBold").getlength(lab) > cw * 0.38:
        ls -= 2
    text(s, (cw * 0.8, ch * 0.42), v.get("fmt", "{:.2f}M").format(val), fs, c(OR, kc), "Black")
    text(s, (cw * 0.8, ch * 0.42 + 100), lab, ls, c(WH, kc), "ExtraBold")
    text(s, (cw * 0.8, ch * 0.42 + 152), v.get("sub", ""), 28, c(DIM, kc), "Bold")
    paste_card(img, sc, box, a0)


# ================================================================ part 6: controllers
def v_controller(img, d, T, W, H, t, dur, v):
    """Dark radar room: a controller silhouette at a glowing scope."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (8, 12, 14), (4, 6, 8)); s = ImageDraw.Draw(sc, "RGBA")
    cx, cy, R = cw * 0.62, ch * 0.45, ch * 0.3
    s.ellipse((cx - R - 30, cy - R - 30, cx + R + 30, cy + R + 30), fill=c((20, 26, 30)))
    s.ellipse((cx - R, cy - R, cx + R, cy + R), fill=c((6, 20, 14)))
    sw = (t * 1.5) % (2 * math.pi)
    for k in range(20):
        a1 = sw - k * 0.035
        s.polygon([(cx, cy), (cx + math.cos(a1) * R, cy + math.sin(a1) * R), (cx + math.cos(a1 - 0.035) * R, cy + math.sin(a1 - 0.035) * R)], fill=c(GRN, 0.2 * (1 - k / 20)))
    rng = np.random.default_rng(4)
    for i in range(24):
        rr = R * math.sqrt(rng.random()) * 0.92; a = rng.random() * 2 * math.pi
        s.ellipse((cx + math.cos(a) * rr - 4, cy + math.sin(a) * rr - 4, cx + math.cos(a) * rr + 4, cy + math.sin(a) * rr + 4), fill=c(GRN, 0.8))
    for k in range(6, 0, -1):  # scope glow on the room
        s.ellipse((cx - R - k * 40, cy - R - k * 30, cx + R + k * 40, cy + R + k * 30), fill=c(GRN, 0.012))
    hx, hy = cw * 0.3, ch * 0.62
    s.ellipse((hx - 70, hy - 230, hx + 70, hy - 90), fill=c((14, 18, 20)))
    s.arc((hx - 84, hy - 250, hx + 84, hy - 90), 200, 340, fill=c((40, 50, 54)), width=10)
    s.rounded_rectangle((hx - 150, hy - 90, hx + 150, ch + 40), 70, fill=c((14, 18, 20)))
    s.arc((hx - 74, hy - 232, hx + 74, hy - 88), 300, 20, fill=c(GRN, 0.5), width=4)
    s.rectangle((0, ch * 0.86, cw, ch), fill=c((18, 22, 26)))
    if v.get("caption"):
        text(s, (cw / 2, 52), v["caption"], 40, c(WH, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0, border=(40, 80, 60))


def v_headcount(img, d, T, W, H, t, dur, v):
    """Two grids of people icons: have vs need; the missing ones blink as empty outlines."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (18, 22, 30), (10, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    have, need = v.get("values", [11000, 12563])
    per = v.get("per", 250)
    nh, nn = round(have / per), round(need / per)
    cols = 10
    k1 = appear(t, ET(v, 0, 0.3), 0.5); k2 = appear(t, ET(v, 1, dur * 0.5), 0.5)
    for idx in range(nn):
        i, j = idx % cols, idx // cols
        x = cw * 0.2 + i * 64; y = ch * 0.84 - j * 70
        if idx < nh:
            person_icon(s, x, y, 56, CY, appear(t, min(ET(v, 0, 0.3), 0.3) + idx * 0.02, 0.2))  # icons fill in from the start
        else:
            ka = k2 * (0.55 + 0.45 * math.sin(t * 5))
            s.ellipse((x - 12, y - 56, x + 12, y - 31), outline=c(OR, ka), width=3)
            s.rounded_rectangle((x - 19, y - 28, x + 19, y), 9, outline=c(OR, ka), width=3)
    text(s, (cw * 0.76, ch * 0.32), f"{have:,}", 110, c(CY, k1), "Black")
    text(s, (cw * 0.76, ch * 0.32 + 76), "CERTIFIED CONTROLLERS", 32, c(WH, k1), "ExtraBold")
    text(s, (cw * 0.76, ch * 0.62), f"{need:,}", 110, c(OR, k2), "Black")
    text(s, (cw * 0.76, ch * 0.62 + 76), "FAA'S OWN TARGET", 32, c(WH, k2), "ExtraBold")
    text(s, (cw * 0.2 + 4.5 * 64, 52), f"EACH ICON ≈ {per} PEOPLE · SPRING 2026", 26, c(DIM, a0), "Bold")
    paste_card(img, sc, box, a0)


def v_pipeline(img, d, T, W, H, t, dur, v):
    """Training pipeline: people enter, move through stages over years; some drop out; mode 'retire' adds the 56 clock."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (18, 22, 30), (10, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    stages = v.get("stages", ["CLASSES", "SIMULATORS", "LIVE TRAFFIC"])
    n = len(stages); x0, x1 = cw * 0.08, cw * 0.78; y = ch * 0.5
    for i, lab in enumerate(stages):
        a = appear(t, ET(v, i, 0.3 + i * 0.6), 0.4)
        sx0 = x0 + (x1 - x0) * i / n; sx1 = x0 + (x1 - x0) * (i + 1) / n - 16
        hh = 150 - i * 28
        s.rounded_rectangle((sx0, y - hh / 2, sx1, y + hh / 2), 20, fill=c((30, 38, 52), a), outline=c(CY, 0.6 * a), width=3)
        text(s, ((sx0 + sx1) / 2, y - hh / 2 - 34), lab, 32, c(WH, a), "Black")
    rng = np.random.default_rng(9)
    for q in range(16):
        u = (t * 0.1 + q / 16) % 1.0
        drop = rng.random() < (0.35 if v.get("drops") else 0.0)
        dpos = rng.uniform(0.3, 0.8)
        x = x0 + (x1 - x0 + 80) * u
        yy = y + (q % 3 - 1) * 26
        if drop and u > dpos:
            yy += (u - dpos) * ch * 1.6
            if yy > ch:
                continue
        person_icon(s, x, yy + 20, 40, RD if drop and u > dpos else WH, 0.9)
    s.line([(x1 + 40, y), (x1 + 62, y + 24), (x1 + 104, y - 26)], fill=c(GRN, a0), width=12, joint="curve")
    kt = appear(t, 0.4, 0.4)
    text(s, (cw * 0.43, ch * 0.86), v.get("bottom", "YEARS OF TRAINING"), 38, c(OR, kt), "Black")
    if v.get("retire"):
        kr = appear(t, ET(v, n, dur * 0.55), 0.4)
        rx, ry = cw * 0.9, ch * 0.24
        s.ellipse((rx - 70, ry - 70, rx + 70, ry + 70), fill=c((24, 30, 42), kr), outline=c(RD, kr), width=6)
        text(s, (rx, ry), "56", 70, c(RD, kr), "Black")
        text(s, (rx, ry + 106), "MANDATORY\nRETIREMENT", 26, c(WH, kr), "Black")
    paste_card(img, sc, box, a0)


def v_delayboard(img, d, T, W, H, t, dur, v):
    """Clear sunny sky, but the departures board says DELAYED; a funnel lets fewer planes through."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (70, 140, 210), (160, 205, 240)); s = ImageDraw.Draw(sc, "RGBA")
    sx, sy = cw * 0.14, ch * 0.24
    for k in range(5, 0, -1):
        s.ellipse((sx - 60 - k * 14, sy - 60 - k * 14, sx + 60 + k * 14, sy + 60 + k * 14), fill=c((255, 230, 120), 0.08))
    s.ellipse((sx - 60, sy - 60, sx + 60, sy + 60), fill=c((255, 220, 90)))
    bx, by, bw = cw * 0.42, ch * 0.12, cw * 0.52
    s.rounded_rectangle((bx, by, bx + bw, by + ch * 0.72), 16, fill=c((14, 16, 22)))
    text(s, (bx + 30, by + 46), "DEPARTURES", 40, c(WH), "Black", "lm")
    rows = v.get("rows", [("DENVER", "14:05"), ("CHICAGO", "14:20"), ("NEW YORK", "14:35"), ("ATLANTA", "14:50"), ("DALLAS", "15:05")])
    for i, (city, tm) in enumerate(rows):
        y = by + 120 + i * 78
        ka = appear(t, 0.3 + i * 0.25, 0.3)
        text(s, (bx + 30, y), tm, 34, c(WH, ka), "ExtraBold", "lm")
        text(s, (bx + 170, y), city, 34, c(WH, ka), "ExtraBold", "lm")
        kd = appear(t, 0.8 + i * 0.35, 0.2)
        blink = 0.6 + 0.4 * (math.sin(t * 6 + i) > 0)
        text(s, (bx + bw - 30, y), "DELAYED" if i % 2 == 0 or i == 3 else "ON TIME", 32, c(OR if i % 2 == 0 or i == 3 else GRN, ka * (blink if (i % 2 == 0 or i == 3) and kd > 0 else 1)), "Black", "rm")
    text(s, (cw * 0.2, ch * 0.78), "CLEAR SKIES", 44, c((20, 40, 70), a0), "Black")
    paste_card(img, sc, box, a0)


# ================================================================ part 7: ocean
def v_ocean(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (10, 26, 44), (6, 16, 30)); s = ImageDraw.Draw(sc, "RGBA")
    mode = v.get("mode", "coast")
    # coasts: North America left, Europe right (stylised)
    s.polygon([(0, 0), (cw * 0.16, 0), (cw * 0.13, ch * 0.3), (cw * 0.18, ch * 0.5), (cw * 0.12, ch * 0.75), (cw * 0.15, ch), (0, ch)], fill=c((34, 46, 40)))
    s.polygon([(cw, 0), (cw * 0.86, 0), (cw * 0.88, ch * 0.25), (cw * 0.84, ch * 0.45), (cw * 0.9, ch * 0.7), (cw * 0.87, ch), (cw, ch)], fill=c((34, 46, 40)))
    text(s, (cw * 0.06, ch * 0.92), "NORTH AMERICA", 24, c(DIM, a0), "Bold", "lm")
    text(s, (cw * 0.94, ch * 0.92), "EUROPE", 24, c(DIM, a0), "Bold", "rm")
    for k in range(40):  # waves
        x = (k * 97 + t * 20) % cw; y = (k * 53) % ch
        s.arc((x - 20, y - 6, x + 20, y + 6), 200, 340, fill=c(CY, 0.08), width=2)
    if mode == "coast":
        k = appear(t, 0.2, 0.6)
        for cx_, cy_ in ((cw * 0.12, ch * 0.3), (cw * 0.15, ch * 0.62), (cw * 0.88, ch * 0.35), (cw * 0.86, ch * 0.66)):
            r = ch * 0.24
            s.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=c(GRN, 0.10 * k), outline=c(GRN, 0.5 * k), width=3)
        u = (t * 0.1) % 1.0
        px = cw * 0.1 + cw * 0.8 * u
        out = cw * 0.32 < px < cw * 0.66
        plane_top(s, px, ch * 0.45, 0, 30, DIM if out else WH)
        if out:
            text(s, (px, ch * 0.45 - 60), "NO RADAR", 30, c(RD, 0.8), "Black")
        text(s, (cw / 2, 52), "RADAR COVERAGE ENDS AT THE COAST", 40, c(WH, a0), "Black", stroke=4)
    elif mode == "reports":  # the controller only sees a jump every "14 minutes"
        period = 1.6
        u = (t * 0.08) % 1.0
        step = math.floor(t / period) * period
        uj = (step * 0.08) % 1.0
        px = cw * 0.2 + cw * 0.6 * uj
        plane_top(s, cw * 0.2 + cw * 0.6 * u, ch * 0.5, 0, 26, DIM, 0.3)
        s.ellipse((px - 12, ch * 0.5 - 12, px + 12, ch * 0.5 + 12), fill=c(OR))
        fl = 1 - clamp((t - step) / 0.5)
        s.ellipse((px - 12 - 30 * fl, ch * 0.5 - 12 - 30 * fl, px + 12 + 30 * fl, ch * 0.5 + 12 + 30 * fl), outline=c(OR, fl), width=3)
        text(s, (cw / 2, ch * 0.24), "POSITION REPORT ≈ EVERY 14 MIN", 40, c(OR, a0), "Black")
        text(s, (cw / 2, ch * 0.78), "(BEFORE SATELLITES)", 30, c(DIM, a0), "Bold")
    elif mode == "tracks":
        letters = "ABCDEF"
        for i, L in enumerate(letters):
            k = appear(t, 0.3 + i * 0.25, 0.5)
            pts = [(cw * (0.17 + 0.68 * u), ch * (0.2 + 0.11 * i) - math.sin(u * math.pi) * ch * 0.12 + math.sin(t * 0.3 + i) * 3) for u in np.linspace(0, k, 30)]
            if len(pts) > 1:
                s.line(pts, fill=c(CY, 0.7), width=4)
            text(s, (cw * 0.15, ch * (0.2 + 0.11 * i)), L, 30, c(OR, k), "Black", "rm")
            u = (t * 0.06 + i * 0.13) % 1.0
            if u < k:
                plane_top(s, cw * (0.17 + 0.68 * u), ch * (0.2 + 0.11 * i) - math.sin(u * math.pi) * ch * 0.12, -math.cos(u * math.pi) * 0.5, 20, WH)
        text(s, (cw / 2, ch * 0.93), "REDRAWN EVERY DAY AROUND THE WINDS", 32, c(WH, a0), "Black")
    elif mode == "sat":
        for i in range(3):
            sx = (cw * (0.2 + 0.3 * i) + t * 40) % cw; sy = ch * 0.12
            s.rectangle((sx - 14, sy - 10, sx + 14, sy + 10), fill=c(WH))
            s.rectangle((sx - 60, sy - 6, sx - 18, sy + 6), fill=c(CY)); s.rectangle((sx + 18, sy - 6, sx + 60, sy + 6), fill=c(CY))
        for q in range(4):
            u = (t * 0.05 + q * 0.23) % 1.0
            px = cw * 0.18 + cw * 0.64 * u; py = ch * (0.38 + 0.12 * q)
            plane_top(s, px, py, 0, 24, WH)
            ph = (t / 0.8 + q * 0.3) % 1.0
            if ph < 0.4:
                s.line((px, py - 20, cw * 0.5, ch * 0.14), fill=c(CY, 0.5 * (1 - ph / 0.4)), width=2)
        k = appear(t, ET(v, 0, 0.6), 0.4)
        text(s, (cw / 2, ch * 0.92), "SATELLITE ADS-B · POSITION ≈ EVERY 8 SECONDS", 34, c(OR, k), "Black")
    paste_card(img, sc, box, a0, border=(40, 70, 90))


# ================================================================ part 8: TCAS
def v_tcas(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    mode = v.get("mode", "ra")
    sc, s = sky(cw, ch, t)
    if mode == "talk":
        x1, x2, y = cw * 0.25, cw * 0.75, ch * 0.5
        plane_side(s, x1 + math.sin(t) * 10, y, 110, WH, 1.0, 1); plane_side(s, x2 - math.sin(t) * 10, y, 110, WH, 1.0, -1)
        for q in range(4):
            u = (t * 0.6 + q / 4) % 1.0
            r = 40 + u * (x2 - x1) * 0.45
            s.arc((x1 + 60 - r, y - r, x1 + 60 + r, y + r), -30, 30, fill=c(CY, 0.6 * (1 - u)), width=4)
            s.arc((x2 - 60 - r, y - r, x2 - 60 + r, y + r), 150, 210, fill=c(OR, 0.6 * (1 - u)), width=4)
    elif mode == "ra":
        T0 = ET(v, 0, dur * 0.45)
        k = ease(clamp((t - T0) / 1.6))
        u = clamp(t / max(dur, 1))
        y = ch * 0.5
        x1 = cw * (0.12 + 0.3 * u); x2 = cw * (0.88 - 0.3 * u)
        plane_side(s, x1, y - k * ch * 0.22, 100, WH, 1.0, 1)
        plane_side(s, x2, y + k * ch * 0.22, 100, WH, 1.0, -1)
        kr = appear(t, T0, 0.3)
        if kr > 0:
            for (xx, yy, lab, col, up) in ((x1, y - k * ch * 0.22 - 110, "CLIMB", GRN, True), (x2, y + k * ch * 0.22 + 120, "DESCEND", OR, False)):
                f = F(44, "Black"); tw = f.getlength(lab)
                s.rounded_rectangle((xx - tw / 2 - 60, yy - 36, xx + tw / 2 + 24, yy + 36), 14, fill=c((10, 12, 16), 0.9 * kr), outline=c(col, kr), width=4)
                ax = xx - tw / 2 - 30
                if up:
                    s.polygon([(ax, yy - 22), (ax - 16, yy + 6), (ax + 16, yy + 6)], fill=c(col, kr))
                else:
                    s.polygon([(ax, yy + 22), (ax - 16, yy - 6), (ax + 16, yy - 6)], fill=c(col, kr))
                text(s, (xx + 4 - 18, yy + 1), lab, 44, c(col, kr), "Black")
        text(s, (cw / 2, 52), "TCAS · RESOLUTION ADVISORY", 40, c(WH, a0), "Black", stroke=4)
    elif mode == "stamp":
        plane_side(s, cw * 0.5, ch * 0.5, 160, WH, 1.0, 1)
        k = appear(t, ET(v, 0, 0.6), 0.25)
        if k > 0:
            st = Image.new("RGBA", (760, 150), (0, 0, 0, 0)); g = ImageDraw.Draw(st)
            g.rounded_rectangle((6, 6, 754, 144), 20, outline=c(OR, k), width=10)
            text(g, (380, 76), v.get("stamp", "REQUIRED · EARLY 1990s"), 48, c(OR, k), "Black")
            sz = 1 + 0.6 * (1 - k)
            st = st.resize((int(760 * sz), int(150 * sz))).rotate(-8, expand=True, resample=Image.BICUBIC)
            sc.paste(st, (int(cw / 2 - st.width / 2), int(ch * 0.25 - st.height / 2)), st)
    elif mode == "cross":  # outro: two contrails crossing, 1,000 ft apart
        u = clamp(t / max(dur * 0.7, 1))
        for i, (p0, p1, col) in enumerate((((-0.05, 0.75), (1.05, 0.2), WH), ((-0.05, 0.25), (1.05, 0.7), WH))):
            pts = [(cw * (p0[0] + (p1[0] - p0[0]) * q), ch * (p0[1] + (p1[1] - p0[1]) * q)) for q in np.linspace(0, u, 40)]
            if len(pts) > 1:
                s.line(pts, fill=c(WH, 0.55), width=10 - i * 3)
            plane_top(s, pts[-1][0], pts[-1][1], math.atan2(p1[1] - p0[1], p1[0] - p0[0]), 24 - i * 6, WH)
        k = appear(t, ET(v, 0, dur * 0.5), 0.4)
        f = F(44, "Black"); lab = "≈ 1,000 FT APART"; tw = f.getlength(lab)
        s.rounded_rectangle((cw / 2 - tw / 2 - 30, ch * 0.47 - 36, cw / 2 + tw / 2 + 30, ch * 0.47 + 36), 16, fill=c(OR, k))
        text(s, (cw / 2, ch * 0.47 + 1), lab, 44, c((16, 18, 24), k), "Black")
    paste_card(img, sc, box, a0)


def _mini_tcas(s, x0, y0, w, h, t, a):
    k = 0.5 + 0.5 * math.sin(t * 1.2)
    plane_side(s, x0 + w * 0.32, y0 + h * 0.5 - k * h * 0.18, 34, WH, a, 1)
    plane_side(s, x0 + w * 0.68, y0 + h * 0.5 + k * h * 0.18, 34, WH, a, -1)
    ax, ay = x0 + w * 0.32, y0 + h * 0.2
    s.polygon([(ax, ay - 14), (ax - 14, ay + 10), (ax + 14, ay + 10)], fill=c(GRN, a))
    bx, by = x0 + w * 0.68, y0 + h * 0.82
    s.polygon([(bx, by + 14), (bx - 14, by - 10), (bx + 14, by - 10)], fill=c(OR, a))


def v_daystrip(img, d, T, W, H, t, dur, v):
    """Row of calendar days; marked days light up at their anchor: busy = red tile + a crowd stacking up + planes taking off,
    quiet = green tile + one lonely traveller. Levels are qualitative (pattern from past years), never fake counts."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = 1.0  # hard cut: consecutive daystrip beats must not blink to an empty card
    sc = bg(cw, ch, (18, 22, 30), (10, 12, 18)); s = ImageDraw.Draw(sc, "RGBA")
    days = v["days"]; n = len(days)
    marks = v.get("marks", [])  # [[index, "BUSIEST", "busy"|"quiet"], ...] revealed in order via "at"
    gap = 14; tw = (cw - 60 - gap * (n - 1)) / n; th = min(tw * 1.25, ch * 0.30)
    y0 = ch - th - 70
    if v.get("title"):
        text(s, (cw / 2, 56), v["title"], 40, c(WH), "Black")
    state = {}
    for k, (idx, label, kind) in enumerate(marks):
        state[idx] = (appear(t, ET(v, k, 0.4 + k * 0.9), 0.45), label, kind)
    for i, (wd, dd) in enumerate(days):
        ka = 1.0  # days are on from the first frame (hard cuts between beats)
        x = 30 + i * (tw + gap)
        m = state.get(i)
        hl = m[0] if m else 0.0
        col = (RD if m and m[2] == "busy" else GRN) if m else (60, 68, 82)
        yy = y0 - 18 * ease(hl)
        s.rounded_rectangle((x, yy, x + tw, yy + th), 18, fill=c(mix((34, 40, 52), (40, 30, 34) if m and m[2] == "busy" else (26, 44, 36), hl), ka),
                            outline=c(mix((70, 80, 96), col, hl), ka), width=3 + int(3 * hl))
        s.rounded_rectangle((x, yy, x + tw, yy + th * 0.28), 18, fill=c(mix((70, 80, 96), col, hl), ka))
        s.rectangle((x, yy + th * 0.18, x + tw, yy + th * 0.28), fill=c(mix((70, 80, 96), col, hl), ka))
        text(s, (x + tw / 2, yy + th * 0.14), wd, int(min(30, tw * 0.28)), c((14, 18, 26), ka), "Black")
        text(s, (x + tw / 2, yy + th * 0.63), dd, int(min(84, tw * 0.62)), c(WH, ka), "Black")
        if not m or hl <= 0:
            continue
        cx = x + tw / 2
        if m[2] == "busy":  # crowd stacks up above the tile, planes leave
            rows = 4; per = max(2, int(tw // 34))
            for r in range(rows):
                for q in range(per):
                    kk = clamp((hl * 1.6) - (r * per + q) / (rows * per))
                    if kk > 0:
                        person_icon(s, x + 20 + q * (tw - 40) / max(per - 1, 1), yy - 16 - r * 50, 40, RD if (r + q) % 3 else OR, kk)
            for j in range(2):
                u = ((t - ET(v, 0, 0) * 0) * 0.35 + j * 0.5) % 1.0
                plane_side(s, cx - 60 + u * 180, yy - 230 - u * 120, 50, WH, hl * (1 - u))
        else:  # one lonely traveller, walking
            bob = math.sin(t * 6) * 3
            person_icon(s, cx + math.sin(t * 1.2) * tw * 0.2, yy - 16 + bob, 44, GRN, hl)
        lab = m[1]
        fz = 34; f = F(fz, "Black")
        while f.getlength(lab) > max(tw * 2.2, 200) and fz > 20:
            fz -= 2; f = F(fz, "Black")
        order = [mk[0] for mk in marks].index(i)
        near = any(abs(mk[0] - i) == 1 for mk in marks)
        ly = yy - (260 if m[2] == "busy" else 110) - 20 - (70 if near and order % 2 else 0)  # neighbours: stagger labels
        lx = min(max(cx, f.getlength(lab) / 2 + 40), cw - f.getlength(lab) / 2 - 40)
        chip(s, lx, ly, lab, RD if m[2] == "busy" else GRN, hl, size=fz)
    paste_card(img, sc, box, a0)


VISUALS = {k[2:]: f for k, f in dict(globals()).items() if k.startswith("v_")}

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
        text(s, (cw * 0.77, ch * 0.44), v.get("prefix", "≈ ") + f"{val:,.0f}", 130, c(OR, kc), "Black")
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
    fns = [_mini_layers, _mini_bubble, _mini_relay]
    pw = (cw - 160) / 3
    for i in range(3):
        st = ET(v, i, 0.3 + i * dur * 0.25)
        a = appear(t, st, 0.45)
        if a <= 0:
            continue
        x0 = 40 + i * (pw + 40); y0 = 90 + (1 - a) * 40
        s.rounded_rectangle((x0, y0, x0 + pw, y0 + ch * 0.62), 26, fill=c((26, 32, 44), a), outline=c(OR if i == 1 else CY, 0.5 * a), width=3)
        fns[i](s, x0, y0, pw, ch * 0.62, t, a)
        text(s, (x0 + pw / 2, y0 + ch * 0.62 + 56), labels[i], 40, c(WH, a), "Black")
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


VISUALS = {k[2:]: f for k, f in dict(globals()).items() if k.startswith("v_")}

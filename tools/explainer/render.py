#!/usr/bin/env python3
"""Long-form 16:9 explainer renderer: narration per scene + code-drawn animated charts.

    python3 -m tools.explainer.render channels/<slug>/videos/<id> [--draft] [--only s01,s02] [--still]

--draft : Kokoro voice (free). Without it: ElevenLabs voice from channels/<slug>/channel.json (else config/channel.json) (costs characters).
--still : write one PNG per scene (at 75% of its length) to build/stills/ instead of rendering video.
Outputs in <project>/build/: video.mp4, captions.srt, timeline.json, voice cache in <project>/audio/<engine>/.
"""
import argparse, json, math, re, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.shorts import audio, style, voice  # noqa: E402
from tools.explainer import music  # noqa: E402

THEMES = {
    "economy": dict(bg=[(0, (8, 14, 30)), (1, (14, 32, 52))], g=(46, 204, 113), r=(231, 76, 60),
                    w=(240, 244, 248), dim=(120, 140, 165), panel=(18, 30, 50), grid=False, y=(255, 212, 0)),
    "aviation": dict(bg=[(0, (6, 18, 48)), (0.6, (14, 52, 110)), (1, (40, 110, 170))], g=(255, 140, 40),
                     r=(255, 90, 90), w=(245, 248, 252), dim=(150, 175, 210), panel=(14, 34, 70), grid=False, y=(255, 212, 0)),
}


# ------------------------------------------------------------------ helpers
def F(size, weight="ExtraBold"):
    return style.font(int(size), italic=False, weight=weight)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def appear(t, start, d=0.5):
    return ease((t - start) / d)


def col(T, c, a=1.0):
    rgb = T[c] if isinstance(c, str) else c
    return tuple(rgb) + (int(255 * clamp(a)),)


def gradient(w, h, stops):
    y = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, w, 3), np.float32)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = ((y >= p0) & (y <= p1)).astype(np.float32)
        t = np.clip((y - p0) / max(p1 - p0, 1e-6), 0, 1)
        out += m[..., None] * (np.array(c0) * (1 - t) + np.array(c1) * t)[:, None, :]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


def text_c(d, xy, s, size, fill, weight="ExtraBold", anchor="mm"):
    d.text(xy, s, font=F(size, weight), fill=fill, anchor=anchor)


def fit(s, max_w, start, weight="ExtraBold"):
    size = start
    while size > 16 and F(size, weight).getlength(s) > max_w:
        size -= 2
    return size


def fmt(spec, v):
    s = spec.format(v)
    return s


def count_val(target, k):
    return target * k


# ------------------------------------------------------------------ frame chrome
class Chrome:
    def __init__(self, T, W, H, brand):
        self.T, self.W, self.H, self.brand = T, W, H, brand
        bg = gradient(W, H, T["bg"])
        if T["grid"]:
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            for x in range(0, W, 60):
                gd.line((x, 0, x, H), fill=(255, 255, 255, 10), width=1)
            for y in range(0, H, 60):
                gd.line((0, y, W, y), fill=(255, 255, 255, 10), width=1)
            bg.alpha_composite(g)
        vig = Image.new("L", (W, H), 0)
        ImageDraw.Draw(vig).ellipse((-W * 0.25, -H * 0.4, W * 1.25, H * 1.4), fill=255)
        vig = vig.filter(ImageFilter.GaussianBlur(160))
        dark = Image.new("RGBA", (W, H), (0, 0, 0, 120)); dark.putalpha(Image.eval(vig, lambda v: int((255 - v) * 0.55)))
        bg.alpha_composite(dark)
        d = ImageDraw.Draw(bg)
        words = brand.split(); x = 56
        for i, w in enumerate(words):
            c = T["g"] if i == len(words) - 1 else T["w"]
            d.text((x, 50), w, font=F(26, "Black"), fill=c + (200,), anchor="lm")
            x += F(26, "Black").getlength(w + " ")
        self.bg = bg

    def frame(self, chapter=None, chapter_t=None, source=None, t=0.0):
        img = self.bg.copy()
        d = ImageDraw.Draw(img)
        T, W, H = self.T, self.W, self.H
        if chapter:
            a = appear(t, 0.0, 0.45) if chapter_t is not None else 1.0
            f = F(26, "Bold"); tw = f.getlength(chapter)
            x1 = W - 56; x0 = x1 - tw - 44
            off = (1 - a) * 40
            d.rounded_rectangle((x0 + off, 28, x1 + off, 74), 23, fill=col(T, "panel", 0.95 * a), outline=col(T, "g", a), width=3)
            d.text(((x0 + x1) / 2 + off, 51), chapter, font=f, fill=col(T, "w", a), anchor="mm")
        if source:
            d.text((56, H - 44), "SOURCE: " + source.upper(), font=F(20, "SemiBold"), fill=col(T, "dim", 0.9), anchor="lm")
        return img, d


# ------------------------------------------------------------------ scene visuals
def v_title(img, d, T, W, H, t, dur, v):
    lines = v["lines"]; acc = v.get("accent", -1)
    size = min(fit(max(lines, key=len), W - 300, 110, "Black"), 110)
    y0 = H / 2 - (len(lines) - 1) * size * 0.62 - 30
    for i, ln in enumerate(lines):
        a = appear(t, 0.15 + i * 0.3, 0.5)
        text_c(d, (W / 2, y0 + i * size * 1.2 + (1 - a) * 30), ln, size, col(T, "g" if i == acc else "w", a), "Black")
    if v.get("sub"):
        a = appear(t, 0.3 + len(lines) * 0.3, 0.5)
        yb = y0 + len(lines) * size * 1.2 + 10
        d.line((W / 2 - 140, yb - 18, W / 2 + 140, yb - 18), fill=col(T, "g", a), width=6)
        text_c(d, (W / 2, yb + 30), v["sub"], 38, col(T, "dim", a), "Bold")
    if v.get("subscribe"):
        a = appear(t, dur * 0.7, 0.4)
        f = F(40, "Black"); tw = f.getlength("SUBSCRIBE")
        cx, cy = W / 2, H - 170
        d.rounded_rectangle((cx - tw / 2 - 40, cy - 40, cx + tw / 2 + 40, cy + 40), 40, fill=col(T, "r", a))
        d.text((cx, cy), "SUBSCRIBE", font=f, fill=col(T, "w", a), anchor="mm")


def v_statement(img, d, T, W, H, t, dur, v):
    lines = v["lines"]; acc = v.get("accent", -1)
    size = min(fit(max(lines, key=len), W - 320, 96, "Black"), 96)
    y0 = H / 2 - (len(lines) - 1) * size * 0.6
    for i, ln in enumerate(lines):
        a = appear(t, 0.2 + i * dur * 0.18, 0.5)
        text_c(d, (W / 2, y0 + i * size * 1.2 + (1 - a) * 24), ln, size, col(T, "g" if i == acc else "w", a), "Black")


def v_bignum(img, d, T, W, H, t, dur, v):
    k = ease((t - 0.1) / v.get("count", 1.6))
    s = fmt(v["fmt"], v["value"] * k)
    c = v.get("color", "w")
    size = fit(fmt(v["fmt"], v["value"]), W - 300, 260, "Black")
    a = appear(t, 0.1, 0.4)
    text_c(d, (W / 2, H / 2 - 40), s, size, col(T, c, a), "Black")
    a2 = appear(t, 0.5, 0.5)
    text_c(d, (W / 2, H / 2 + 120), v["label"], 46, col(T, "g" if c == "w" else "w", a2), "ExtraBold")
    if v.get("sub"):
        a3 = appear(t, min(dur * 0.5, 4.0), 0.5)
        text_c(d, (W / 2, H / 2 + 190), v["sub"], 32, col(T, "dim", a3), "Bold")


def v_bars(img, d, T, W, H, t, dur, v):
    items = v["items"]; n = len(items)
    mx = max(x[1] for x in items)
    if v.get("title"):
        text_c(d, (W / 2, 190), v["title"], 44, col(T, "dim", appear(t, 0, 0.4)), "ExtraBold")
    x0, x1 = 520, W - 260
    rowh = min(180, 560 / n)
    ytop = H / 2 - rowh * n / 2 + 60
    for i, (lab, val, c) in enumerate(items):
        st = 0.3 + i * dur * 0.22
        k = ease((t - st) / 1.1)
        y = ytop + i * rowh
        d.text((x0 - 30, y), lab, font=F(38, "ExtraBold"), fill=col(T, "w", appear(t, st - 0.2, 0.4)), anchor="rm")
        wbar = max(6, (x1 - x0) * val / mx * k)
        d.rounded_rectangle((x0, y - rowh * 0.3, x0 + wbar, y + rowh * 0.3), 10, fill=col(T, c, 0.95 if k > 0 else 0))
        if k > 0:
            d.text((x0 + wbar + 24, y), fmt(v["fmt"], val * k), font=F(44, "Black"), fill=col(T, c, k), anchor="lm")


def v_stack(img, d, T, W, H, t, dur, v):
    text_c(d, (W / 2, 250), v["title"], 44, col(T, "dim", appear(t, 0, 0.4)), "ExtraBold")
    x0, x1, y0, y1 = 200, W - 200, H / 2 - 90, H / 2 + 90
    d.rounded_rectangle((x0, y0, x1, y1), 18, outline=col(T, "dim", 0.6), width=3)
    x = x0
    for i, (lab, val, c) in enumerate(v["parts"]):
        st = 0.4 + i * dur * 0.3
        k = ease((t - st) / 1.2)
        w = (x1 - x0) * val / v["total"]
        if k > 0:
            d.rounded_rectangle((x, y0, x + w * k, y1), 18, fill=col(T, c, 0.9 if c == "g" else 0.25))
            pct = val / v["total"] * 100
            d.text((x + w / 2, y0 + 90), f"{pct:.0f}%", font=F(84, "Black"), fill=col(T, "w" if c == "g" else "w", k), anchor="mm")
            d.text((x + w / 2, y1 + 60), lab, font=F(38, "ExtraBold"), fill=col(T, c, k), anchor="mm")
            d.text((x + w / 2, y1 + 110), fmt(v["fmt"], val), font=F(34, "Bold"), fill=col(T, "dim", k), anchor="mm")
        x += w


def v_dollar(img, d, T, W, H, t, dur, v):
    text_c(d, (W / 2, 200), v["label"], 40, col(T, "dim", appear(t, 0.1, 0.4)), "ExtraBold")
    bw, bh = 1100, 470
    x0, y0 = (W - bw) / 2, H / 2 - bh / 2 + 40
    keep = v["keep"]
    st = 0.6 if v.get("fast") else dur * 0.25
    k = ease((t - st) / (1.4 if v.get("fast") else 2.2))
    cut_w = bw * (1 - keep) * k
    # the bill
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 26, fill=col(T, "g", 0.18), outline=col(T, "g", 0.9), width=5)
    d.rounded_rectangle((x0 + 26, y0 + 26, x0 + bw - 26, y0 + bh - 26), 18, outline=col(T, "g", 0.4), width=2)
    d.ellipse((x0 + bw / 2 - 150, y0 + bh / 2 - 150, x0 + bw / 2 + 150, y0 + bh / 2 + 150), outline=col(T, "g", 0.6), width=4)
    # dark overlay sliding over the part Costco doesn't keep; "$1" stays readable on top
    if cut_w > 1:
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle((x0 + bw - cut_w, y0, x0 + bw, y0 + bh), 26, fill=(10, 16, 30, 225))
        img.alpha_composite(ov)
        d = ImageDraw.Draw(img)
    text_c(d, (x0 + bw / 2, y0 + bh / 2 - 30), "$1", 200, col(T, "g", 0.95), "Black")
    if k > 0.3:
        text_c(d, (x0 + bw / 2, y0 + bh - 70), "~97¢ COVERS COSTS & TAXES", 48, col(T, "dim", (k - 0.3) / 0.7), "Black")
    a = appear(t, st + (1.2 if v.get("fast") else 2.0), 0.4)
    text_c(d, (x0 + bw * keep / 2 + 10, y0 + bh + 70), v["keep_label"], 74, col(T, "g", a), "Black")


def v_cards(img, d, T, W, H, t, dur, v):
    n = len(v["items"]); cw, ch = 560, 340; gap = 90
    x = W / 2 - (n * cw + (n - 1) * gap) / 2
    for i, (name, price, sub) in enumerate(v["items"]):
        a = appear(t, 0.3 + i * dur * 0.3, 0.5)
        y0 = H / 2 - ch / 2 + (1 - a) * 40 - 20
        c = "g" if i == 0 else "w"
        d.rounded_rectangle((x, y0, x + cw, y0 + ch), 30, fill=col(T, "panel", a), outline=col(T, c, a), width=5)
        d.text((x + 40, y0 + 55), name, font=F(40, "Black"), fill=col(T, c, a), anchor="lm")
        d.text((x + 40, y0 + 175), price, font=F(150, "Black"), fill=col(T, "w", a), anchor="lm")
        d.text((x + 40, y0 + 285), sub, font=F(28, "Bold"), fill=col(T, "dim", a), anchor="lm")
        d.rounded_rectangle((x + cw - 120, y0 + 30, x + cw - 40, y0 + 85), 10, fill=col(T, c, 0.5 * a))
        x += cw + gap
    if v.get("note"):
        text_c(d, (W / 2, H / 2 + ch / 2 + 60), v["note"], 30, col(T, "dim", appear(t, dur * 0.6, 0.5)), "Bold")


def v_donut(img, d, T, W, H, t, dur, v):
    cx, cy, R = W / 2, H / 2 - 20, 250
    k = ease((t - 0.3) / 1.8)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=col(T, "dim", 0.25), width=46)
    if k > 0:
        d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * v["value"] / 100 * k, fill=col(T, "g"), width=46)
    text_c(d, (cx, cy - 10), f"{v['value'] * k:.1f}%", 120, col(T, "w", appear(t, 0.2, 0.4)), "Black")
    text_c(d, (cx, cy + R + 80), v["label"], 42, col(T, "g", appear(t, 0.6, 0.4)), "ExtraBold")
    if v.get("sub"):
        text_c(d, (cx, cy + R + 135), v["sub"], 32, col(T, "dim", appear(t, dur * 0.65, 0.4)), "Bold")


def v_flywheel(img, d, T, W, H, t, dur, v):
    nodes = v["nodes"]; n = len(nodes)
    cx, cy, R = W / 2, H / 2 + 30, 330
    rot = t * 6  # slow spin of arrows (deg/s)
    for i in range(n):  # arc arrows between nodes
        a0 = -90 + i * 360 / n + 14 + rot * 0; a1 = -90 + (i + 1) * 360 / n - 14
        d.arc((cx - R, cy - R, cx + R, cy + R), a0, a1, fill=col(T, "dim", 0.5), width=6)
        ang = math.radians(a1)
        px, py = cx + R * math.cos(ang), cy + R * math.sin(ang)
        tang = ang + math.pi / 2
        pts = [(px + 22 * math.cos(tang), py + 22 * math.sin(tang)),
               (px + 14 * math.cos(tang + 2.4), py + 14 * math.sin(tang + 2.4)),
               (px + 14 * math.cos(tang - 2.4), py + 14 * math.sin(tang - 2.4))]
        d.polygon(pts, fill=col(T, "dim", 0.8))
    seg = dur * 0.85 / n
    active = int(clamp(t / seg, 0, n - 1 + 0.999)) if t > 0.2 else -1
    if t > dur * 0.85:
        active = (int((t - dur * 0.85) / 0.6)) % n
    for i, name in enumerate(nodes):
        ang = math.radians(-90 + i * 360 / n)
        px, py = cx + R * math.cos(ang), cy + R * math.sin(ang)
        a = appear(t, i * seg, 0.4)
        on = i == active
        f = F(32, "Black"); tw = f.getlength(name)
        d.rounded_rectangle((px - tw / 2 - 28, py - 38, px + tw / 2 + 28, py + 38), 38,
                            fill=col(T, "g" if on else "panel", a), outline=col(T, "g", a), width=4)
        d.text((px, py), name, font=f, fill=col(T, "panel" if on else "w", a) if on else col(T, "w", a), anchor="mm")
    text_c(d, (cx, cy), "THE LOOP", 44, col(T, "dim", appear(t, 0.2, 0.5)), "Black")


def v_list(img, d, T, W, H, t, dur, v):
    items = v["items"]; n = len(items)
    text_c(d, (W / 2, 230), v["title"], 56, col(T, "r" if v.get("marker") == "warn" else "g", appear(t, 0.1, 0.4)), "Black")
    gap = 110; y0 = H / 2 - (n - 1) * gap / 2 + 50
    xl = W / 2 - 520
    for i, it in enumerate(items):
        a = appear(t, 0.5 + i * dur * 0.7 / n, 0.45)
        y = y0 + i * gap
        warn = v.get("marker") == "warn"
        d.ellipse((xl - 24, y - 24, xl + 24, y + 24), fill=col(T, "r" if warn else "g", a))
        if warn:
            d.text((xl, y), "!", font=F(36, "Black"), fill=col(T, "w", a), anchor="mm")
        else:
            d.line((xl - 10, y, xl - 2, y + 9), fill=col(T, "panel", a), width=6)
            d.line((xl - 2, y + 9, xl + 12, y - 9), fill=col(T, "panel", a), width=6)
        d.text((xl + 60 + (1 - a) * 40, y), it, font=F(54, "ExtraBold"), fill=col(T, "w", a), anchor="lm")


def v_grid(img, d, T, W, H, t, dur, v):
    items = v["items"]; unit = v["unit"]
    cols = 40; cell = 24; gap = 5
    tot_h = sum(max(math.ceil(int(x[1] / unit) / cols), 1) * (cell + gap) + 70 for x in items) - 70
    y = (H - tot_h) / 2 + 20
    for i, (lab, val, c) in enumerate(items):
        n = int(val / unit)
        st = 0.4 + i * dur * 0.35
        k = ease((t - st) / 2.0)
        rows = math.ceil(n / cols)
        gw = cols * (cell + gap)
        x0 = W / 2 - gw / 2 + 230
        d.text((x0 - 40, y + 14), lab, font=F(36, "Black"), fill=col(T, c, appear(t, st - 0.2, 0.4)), anchor="rm")
        d.text((x0 - 40, y + 58), f"~{val:,} ITEMS", font=F(28, "Bold"), fill=col(T, "dim", appear(t, st, 0.4)), anchor="rm")
        shown = int(n * k)
        for j in range(shown):
            r, q = divmod(j, cols)
            xx, yy = x0 + q * (cell + gap), y + r * (cell + gap)
            d.rectangle((xx, yy, xx + cell, yy + cell), fill=col(T, c, 0.9 if c == "g" else 0.55))
        y += max(rows, 1) * (cell + gap) + 60
    if v.get("note"):
        d.text((W - 60, H - 44), v["note"], font=F(22, "Bold"), fill=col(T, "dim", appear(t, 1.0, 0.5)), anchor="rm")


def v_calc(img, d, T, W, H, t, dur, v):
    rows = v["rows"]; n = len(rows)
    pw, ph = 900, 120 * n + 80
    x0, y0 = W / 2 - pw / 2, H / 2 - ph / 2 + 30
    d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), 30, fill=col(T, "panel", 0.95), outline=col(T, "dim", 0.5), width=3)
    for i, r in enumerate(rows):
        a = appear(t, 0.4 + i * dur * 0.75 / n, 0.4)
        c = "g" if r.startswith("=") else ("dim" if r.startswith("≈") else "w")
        if r.startswith("="):
            d.line((x0 + 60, y0 + 40 + i * 120 + 5, x0 + pw - 60, y0 + 40 + i * 120 + 5), fill=col(T, "dim", a), width=3)
        d.text((x0 + pw - 70, y0 + 100 + i * 120), r, font=F(72 if c != "dim" else 54, "Black"), fill=col(T, c, a), anchor="rm")


def v_split(img, d, T, W, H, t, dur, v):
    for side, key, c, st in ((0, "left", "g", 0.3), (1, "right", "w", dur * 0.35)):
        a = appear(t, st, 0.5)
        x0 = 160 if side == 0 else W / 2 + 40
        x1 = W / 2 - 40 if side == 0 else W - 160
        d.rounded_rectangle((x0, 260, x1, 780), 30, fill=col(T, "panel", a), outline=col(T, c, a), width=5)
        l1, l2, l3 = v[key]
        text_c(d, ((x0 + x1) / 2, 360), l1, 40, col(T, "dim", a), "Bold")
        text_c(d, ((x0 + x1) / 2, 480), l2, 90, col(T, "w", a), "Black")
        text_c(d, ((x0 + x1) / 2, 640), l3, 46, col(T, c, a), "Black")
    if v.get("note"):
        text_c(d, (W / 2, 870), v["note"], 30, col(T, "dim", appear(t, dur * 0.6, 0.5)), "Bold")


def v_kinetic(img, d, T, W, H, t, dur, v):
    words = v["words"]; n = len(words)
    seg = (dur - 0.2) / n
    for i, w in enumerate(words):
        st = i * seg
        if t < st:
            break
        a = appear(t, st, 0.18)
        cur = i == min(n - 1, int(t / seg))
        size = fit(w, W - 300, 150 if len(w) < 12 else 110, "Black")
        if cur:
            sc = 1 + 0.25 * (1 - a)
            text_c(d, (W / 2, H / 2), w, size * sc, col(T, "g" if i % 2 == 0 else "w", a), "Black")
        else:  # previous words drift up small and faded, like a receipt
            k = min(n - 1, int(t / seg)) - i
            text_c(d, (W / 2, H / 2 - 150 - (k - 1) * 70), w, 44, col(T, "dim", max(0, 0.7 - 0.15 * k)), "Black")


def v_cardreveal(img, d, T, W, H, t, dur, v):
    k = ease((t - 0.15) / 0.7)
    cw, ch = 760, 470
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, cw - 1, ch - 1), 44, fill=T["g"] + (255,))
    cd.rounded_rectangle((cw - 160, 50, cw - 50, 130), 14, fill=(255, 215, 120, 255))
    cd.text((60, ch / 2 - 10), v["big"], font=F(230, "Black"), fill=(10, 20, 30, 255), anchor="lm")
    cd.text((60, ch - 70), v["label"], font=F(54, "Black"), fill=(10, 20, 30, 230), anchor="lm")
    ang = -8 + 8 * (1 - k)
    card = card.rotate(ang * -1 + 8 * (1 - k), expand=True, resample=Image.BICUBIC)
    sc = 0.6 + 0.4 * k
    card = card.resize((max(1, int(card.width * sc)), max(1, int(card.height * sc))), Image.BICUBIC)
    if k > 0:
        alpha = card.getchannel("A").point(lambda a_: int(a_ * min(1, k * 1.5)))
        card.putalpha(alpha)
        gl = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse((W / 2 - 500, H / 2 - 380, W / 2 + 500, H / 2 + 300), fill=T["g"] + (int(70 * k),))
        img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(120)))
        img.alpha_composite(card, (int(W / 2 - card.width / 2), int(H / 2 - card.height / 2 - 40 + (1 - k) * 200)))
    a = appear(t, 1.2, 0.4)
    ImageDraw.Draw(img).text((W / 2, H - 150), v["caption"], font=F(64, "Black"), fill=col(T, "w", a), anchor="mm")


VISUALS = {k[2:]: f for k, f in globals().items() if k.startswith("v_")}


# ------------------------------------------------------------------ voice + timeline
def make_voice(proj, spec, draft):
    scenes = spec["scenes"]
    if draft:
        vc = spec["voice_draft"]; vdir = proj / "audio" / "kokoro"
        sig = lambda s: s["text"] + f"|{vc['voice']}|{vc['speed']}"
    else:
        chan = proj.parents[1] / "channel.json"  # channels/<slug>/channel.json wins over the GTA default
        vc = json.loads((chan if chan.exists() else ROOT / "config" / "channel.json").read_text())["voice_final"]
        vdir = proj / "audio" / "elevenlabs"
        sig = lambda s: s["text"] + f"|el|{vc['voice_id']}|{vc['model']}|{vc['settings'].get('speed', 1.0)}"
    vdir.mkdir(parents=True, exist_ok=True)
    cache = vdir / "spoken.json"
    have = json.loads(cache.read_text()) if cache.exists() else {}
    todo = [(s["id"], s["text"]) for s in scenes if have.get(s["id"]) != sig(s) or not (vdir / f"{s['id']}.wav").exists()]
    if todo:
        print(f"[voice] {'kokoro' if draft else 'elevenlabs'}: {len(todo)} scene(s), {sum(len(x) for _, x in todo)} chars", flush=True)
        if draft:
            voice.tts_kokoro(todo, vc["voice"], vc["speed"], vdir)
        else:
            st = dict(vc["settings"]); spd = spec.get("voice_final_tempo", 1.0)
            voice.tts_elevenlabs(todo, vc["voice_id"], vdir, vc["model"], st, spd)
        for i, _ in todo:
            have[i] = sig(next(s for s in scenes if s["id"] == i))
        cache.write_text(json.dumps(have, indent=1))
    return vdir


def build_timeline(proj, spec, vdir):
    pad = spec.get("pad", 0.45)
    t = 0.0; tl = []; chapter = None
    for s in spec["scenes"]:
        wav = audio.load_wav(vdir / f"{s['id']}.wav")
        vdur = len(wav) / audio.SR
        new_ch = s["visual"].get("chapter")
        if new_ch:
            chapter = new_ch
        pd = spec.get("pad_overrides", {}).get(s["id"], pad)
        dur = vdur + pd + (0.35 if new_ch else 0)
        lead = 0.35 if new_ch else (0.0 if s["id"] in spec.get("pad_overrides", {}) else 0.1)
        tl.append({"id": s["id"], "t0": round(t, 3), "dur": round(dur, 3), "voice_at": round(t + lead, 3),
                   "voice_dur": round(vdur, 3), "chapter": chapter, "chapter_new": bool(new_ch),
                   "cut": s["id"] in spec.get("pad_overrides", {})})
        t += dur
    return tl, t


def captions_srt(proj, spec, vdir, tl):
    def ts(x):
        h, r = divmod(x, 3600); m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s - int(s)) * 1000):03d}"
    out = []; n = 1
    for s, seg in zip(spec["scenes"], tl):
        try:
            words = voice.whisper_words(vdir / f"{s['id']}.wav")
        except Exception as e:  # fall back to even spacing
            print("[srt] whisper failed, even spacing:", e)
            ws = s["text"].split(); step = seg["voice_dur"] / len(ws)
            words = [{"w": w, "s": i * step, "e": (i + 1) * step} for i, w in enumerate(ws)]
        chunk = []
        for i, w in enumerate(words):
            chunk.append(w)
            end_sent = w["w"].endswith((".", "?", "!"))
            if len(chunk) >= 8 or end_sent or i == len(words) - 1:
                a = seg["voice_at"] + chunk[0]["s"]; b = seg["voice_at"] + chunk[-1]["e"]
                out.append(f"{n}\n{ts(a)} --> {ts(b)}\n{' '.join(c['w'] for c in chunk)}\n"); n += 1
                chunk = []
    txt = "\n".join(out)
    txt = re.sub(r"(\d) ([.,]\d)", r"\1\2", txt)  # whisper splits "84 .1", "4 ,000"
    txt = re.sub(r"(\d) %", r"\1%", txt)
    (proj / "build" / "captions.srt").write_text(txt)


def make_audio(proj, spec, vdir, tl, total):
    n = int(total * audio.SR)
    vo = np.zeros(n, np.float32)
    for seg in tl:
        w = audio.load_wav(vdir / f"{seg['id']}.wav")
        w = w / (np.abs(w).max() + 1e-9) * 0.85
        i = int(seg["voice_at"] * audio.SR); j = min(n, i + len(w))
        vo[i:j] += w[:j - i]
    sfx = [(seg["t0"] + 0.02, "whoosh", -10) for seg in tl if seg["chapter_new"] or seg.get("cut")]
    sfx += [(seg["t0"] + 0.3, "impact", -8) for seg in tl if seg["id"] == "h5"]
    bed = music.calm_bed(total) if spec.get("music", {}).get("on", True) else None
    mixed = audio.mix(total, vo, sfx, bed, music_db=spec.get("music", {}).get("db", -27), sfx_db=-12, duck_db=-6)
    path = proj / "build" / "mix.wav"
    audio.write_wav(path, mixed)
    return path


# ------------------------------------------------------------------ render
def render_scene_frame(chrome, T, W, H, scene, seg, t):
    v = scene["visual"]
    base, _ = chrome.frame(seg["chapter"], 0 if seg["chapter_new"] else None, scene.get("source"), t)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    VISUALS[v["type"]](layer, ImageDraw.Draw(layer), T, W, H, t, seg["dur"], v)
    # slow push-in on the content only (brand, chapter and source stay put); hook scenes push harder
    z = 1 + (v.get("zoom", 1.025) - 1) * clamp(t / seg["dur"])
    if z > 1.001:
        cw, ch = W / z, H / z
        layer = layer.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    base.alpha_composite(layer)
    if not seg.get("cut"):
        fade = min(1, t / 0.25, (seg["dur"] - t) / 0.25)
        if fade < 1:
            base = Image.blend(chrome.bg, base, max(0, fade))
    return base


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--still", action="store_true")
    ap.add_argument("--no-srt", action="store_true")
    ap.add_argument("--upto", default="", help="render a preview ending with this scene id")
    a = ap.parse_args()
    proj = Path(a.project).resolve()
    spec = json.loads((proj / "edit.json").read_text())
    (proj / "build").mkdir(exist_ok=True)
    T = THEMES[spec["theme"]]; W, H, fps = spec["width"], spec["height"], spec["fps"]
    chrome = Chrome(T, W, H, spec["brand"])
    scenes = {s["id"]: s for s in spec["scenes"]}

    vdir = make_voice(proj, spec, a.draft)
    tl, total = build_timeline(proj, spec, vdir)
    (proj / "build" / "timeline.json").write_text(json.dumps({"total": total, "scenes": tl}, indent=1))
    print(f"[timeline] {len(tl)} scenes, {total / 60:.2f} min")

    only = set(x for x in a.only.split(",") if x)
    if a.still:
        sd = proj / "build" / "stills"; sd.mkdir(exist_ok=True)
        for seg in tl:
            if only and seg["id"] not in only:
                continue
            render_scene_frame(chrome, T, W, H, scenes[seg["id"]], seg, seg["dur"] * 0.75).convert("RGB").save(sd / f"{seg['id']}.jpg", quality=88)
        print("[still] written to", sd)
        return

    if a.upto:
        k = [s_["id"] for s_ in tl].index(a.upto) + 1
        tl = tl[:k]; total = tl[-1]["t0"] + tl[-1]["dur"]; a.no_srt = True
    mix = make_audio(proj, spec, vdir, tl, total)
    if not a.no_srt:
        captions_srt(proj, spec, vdir, tl)
    out = proj / "build" / (("preview" if a.upto else "video") + ("_draft" if a.draft else "") + ".mp4")
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(fps), "-i", "-", "-i", str(mix), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)],
                          stdin=subprocess.PIPE)
    for seg in tl:
        sc = scenes[seg["id"]]
        nfr = int(round(seg["dur"] * fps)); last = None; settle = None
        for f in range(nfr):
            t = f / fps
            # most visuals finish animating early; reuse frames once nothing changes (except flywheel/fades)
            static_ok = False
            if static_ok and last is not None:
                ff.stdin.write(last); continue
            buf = render_scene_frame(chrome, T, W, H, sc, seg, t).convert("RGB").tobytes()
            if static_ok:
                last = buf
            ff.stdin.write(buf)
        print(f"[render] {seg['id']} {seg['dur']:.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    print("[done]", out)


if __name__ == "__main__":
    main()

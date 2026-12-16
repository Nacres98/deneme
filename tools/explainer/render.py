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
from tools.explainer.mascot import TagDirector, voice_features  # noqa: E402


def _swish():
    x = audio.whoosh(0.32)
    return (x * np.hanning(len(x)) * 0.8).astype(np.float32)


def _coin():
    n = int(0.45 * audio.SR); t = np.arange(n) / audio.SR
    a = np.sin(2 * np.pi * 1975 * t) * np.exp(-t * 9); b = np.sin(2 * np.pi * 2637 * t) * np.exp(-t * 7)
    b[: int(0.07 * audio.SR)] = 0
    return (0.35 * (a + b)).astype(np.float32)


def _hop():
    n = int(0.22 * audio.SR); t = np.arange(n) / audio.SR
    f = 320 + 900 * t / 0.22
    return (0.4 * np.sin(2 * np.pi * np.cumsum(f) / audio.SR) * np.exp(-t * 12)).astype(np.float32)


audio.SFX.update({"swish": _swish, "coin": _coin, "hop": _hop})


# ---- aviation pack (Runway Logic): original synthesised effects, kept soft so they never fight the narration
def _bell(f, dur, decay):
    n = int(dur * audio.SR); t = np.arange(n) / audio.SR
    x = (np.sin(2 * np.pi * f * t) + 0.18 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * decay)
    return x * np.minimum(1, t / 0.004)


def _chime():  # cabin PA "ding-dong"
    out = np.zeros(int(2.2 * audio.SR), np.float32)
    a = _bell(932, 1.5, 2.6); b = _bell(740, 1.7, 2.2); o = int(0.42 * audio.SR)
    out[:len(a)] += a; out[o:o + len(b)] += b
    return (0.32 * out).astype(np.float32)


def _stamp():
    n = int(0.4 * audio.SR); t = np.arange(n) / audio.SR
    thud = np.sin(2 * np.pi * (70 + 120 * np.exp(-t * 30)) * t) * np.exp(-t * 14)
    slap = audio.lowpass(audio.rng.standard_normal(n).astype(np.float32), 1800) * np.exp(-t * 45)
    x = thud * 0.8 + slap * 1.4
    return (0.8 * x / np.abs(x).max()).astype(np.float32)


def _lock():
    n = int(0.25 * audio.SR); t = np.arange(n) / audio.SR; out = np.zeros(n, np.float32)
    for at, f, g in ((0.0, 2400, 0.7), (0.07, 1500, 1.0)):
        i = int(at * audio.SR); m = n - i; tt = t[:m]
        clk = audio.highpass(audio.rng.standard_normal(m).astype(np.float32), 1500) * np.exp(-tt * 260)
        ring = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 55) * 0.4
        out[i:] += g * (clk / (np.abs(clk).max() + 1e-9) * 0.6 + ring)
    return (0.5 * out / np.abs(out).max()).astype(np.float32)


def _flap():  # split-flap departure board settling
    dur = 1.0; n = int(dur * audio.SR); out = np.zeros(n, np.float32)
    r = np.random.default_rng(4); t_ = 0.0; gap = 0.028
    while t_ < dur - 0.02:
        m = int(0.012 * audio.SR); tt = np.arange(m) / audio.SR
        c = audio.highpass(r.standard_normal(m).astype(np.float32), 900) * np.exp(-tt * 500) * r.uniform(0.5, 1)
        i = int(t_ * audio.SR); out[i:i + m] += c[:n - i]
        t_ += gap; gap *= 1.07
    return (0.35 * out / np.abs(out).max()).astype(np.float32)


def _radar():
    n = int(1.4 * audio.SR); t = np.arange(n) / audio.SR
    x = np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 3.2) * np.minimum(1, t / 0.006)
    e = int(0.28 * audio.SR); x[e:] += 0.3 * x[:n - e]
    return (0.3 * x).astype(np.float32)


def _flyby():  # distant jet passing, low and smooth
    n = int(2.6 * audio.SR); u = np.linspace(0, 1, n)
    nz = audio.rng.standard_normal(n).astype(np.float32)
    lo = audio.lowpass(nz, 350); mid = audio.lowpass(nz, 1600) - audio.lowpass(nz, 500)
    bell = np.exp(-((u - 0.45) / 0.22) ** 2)
    x = (lo * 1.0 + mid * 0.9 * bell) * bell
    return (0.55 * x / np.abs(x).max()).astype(np.float32)


def _tag():
    return audio.pop(620, 0.11) * 0.8


def cabin_bed(total):
    """Very quiet low cabin hum, sits under the music bed."""
    n = int(total * audio.SR)
    nz = np.cumsum(audio.rng.standard_normal(n).astype(np.float32)) * 0.02
    nz = audio.highpass(audio.lowpass(nz, 220), 40)
    nz /= np.abs(nz).max() + 1e-9
    t = np.arange(n) / audio.SR
    return (0.8 * nz + 0.06 * np.sin(2 * np.pi * 112 * t)).astype(np.float32)


audio.SFX.update({"chime": _chime, "stamp": _stamp, "lock": _lock, "flap": _flap, "radar": _radar, "flyby": _flyby, "tag": _tag})


def aviation_sfx(seg, b, at):
    """Topic sounds for one beat of a Runway Logic scene -> [(time, name, gain_db)]."""
    v = b["visual"]; ty = v["type"]; dur = (b["end"] or seg["dur"]) - b["start"]; ev = []
    if ty == "seats" and not v.get("instant"):
        for i in range(2):
            ev.append((at + ET(v, i, 0.3 + i * 0.9), "tag", -15))
    if ty == "seats":
        if v.get("stamp"):
            ev.append((at + ET(v, 3, dur * 0.4), "stamp", -7))
    elif ty == "buckets":
        for i in range(v.get("close", 0)):
            ev.append((at + ET(v, i, 0.8 + i * 1.2), "lock", -9))
    elif ty == "bignum" and "$" not in v.get("fmt", ""):
        ev.append((at + 0.1, "flap", -15))
    elif ty == "planefill":
        ev.append((at + 0.4, "flap", -17))
    elif ty == "dots":
        ev.append((at + 1.4, "radar", -10))
    return ev

THEMES = {
    "economy": dict(bg=[(0, (8, 14, 30)), (1, (14, 32, 52))], g=(46, 204, 113), r=(231, 76, 60),
                    w=(240, 244, 248), dim=(120, 140, 165), panel=(18, 30, 50), grid=False, y=(255, 212, 0)),
    "story": dict(bg=[(0, (20, 18, 40)), (1, (40, 30, 70))], g=(255, 214, 64), r=(255, 84, 112),
                  w=(255, 255, 255), dim=(190, 186, 214), panel=(28, 24, 52), grid=False, y=(120, 220, 255)),
    "aviation": dict(bg=[(0, (13, 15, 19)), (0.6, (24, 29, 36)), (1, (40, 48, 58))], g=(255, 140, 40),   # cockpit graphite
                     r=(255, 90, 90), w=(245, 248, 252), dim=(160, 172, 188), panel=(30, 36, 46), grid=False, y=(79, 195, 247),
                     glow=(255, 140, 40), dust=(220, 220, 225)),
    "ocean": dict(bg=[(0, (6, 22, 40)), (0.6, (10, 48, 72)), (1, (16, 78, 100))], g=(255, 196, 0),   # deep sea navy to teal
                  r=(255, 92, 80), w=(245, 250, 252), dim=(150, 190, 205), panel=(12, 40, 60), grid=False, y=(90, 220, 230),
                  glow=(90, 220, 230), dust=(200, 235, 240)),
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


def _glues(prev, tok):
    """Whisper splits "84 .1", "1 ,250", "40 %", "U .S." into two tokens; True if tok belongs to prev."""
    return bool((re.match(r"^[.,]\d", tok) and prev[-1:].isdigit()) or (tok.startswith("%") and prev[-1:].isdigit())
                or (re.match(r"^\.[A-Za-z]", tok) and re.fullmatch(r"[A-Z]\.?", prev)))


def glue_text(tokens):
    """-> [(display_token, [source indices])] with whisper splits merged."""
    out = []
    for i, tok in enumerate(tokens):
        if out and _glues(out[-1][0], tok):
            out[-1] = (out[-1][0] + tok, out[-1][1] + [i])
        else:
            out.append((tok, [i]))
    return out


def ET(v, i, default):
    """Start time of element i: word-anchored time if resolved (v['_t']), else the default."""
    ts = v.get("_t")
    if ts and i < len(ts) and ts[i] is not None:
        return ts[i]
    return default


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
            d.text((W / 2, H - 36), "SOURCE: " + source.upper(), font=F(19, "SemiBold"), fill=col(T, "dim", 0.85), anchor="mm")
        return img, d


# ------------------------------------------------------------------ scene visuals
def v_title(img, d, T, W, H, t, dur, v):
    lines = v["lines"]; acc = v.get("accent", -1)
    size = min(fit(max(lines, key=len), W - 300, 110, "Black"), 110)
    y0 = H / 2 - (len(lines) - 1) * size * 0.62 - 30
    for i, ln in enumerate(lines):
        a = appear(t, ET(v, i, 0.15 + i * 0.3), 0.45)
        text_c(d, (W / 2, y0 + i * size * 1.2 + (1 - a) * 30), ln, size * (1 + 0.1 * (1 - a)), col(T, "g" if i == acc else "w", a), "Black")
    if v.get("sub"):
        a = appear(t, 0.3 + len(lines) * 0.3, 0.5)
        yb = y0 + len(lines) * size * 1.2 + 10
        d.line((W / 2 - 140, yb - 18, W / 2 + 140, yb - 18), fill=col(T, "g", a), width=6)
        text_c(d, (W / 2, yb + 30), v["sub"], 38, col(T, "dim", a), "Bold")
    if v.get("subscribe"):
        a = appear(t, v.get("_tsub", dur * 0.7), 0.3)
        a *= 1 + 0.06 * math.sin(t * 6) * a
        f = F(40, "Black"); tw = f.getlength("SUBSCRIBE")
        cx, cy = W / 2, H - 170
        d.rounded_rectangle((cx - tw / 2 - 40, cy - 40, cx + tw / 2 + 40, cy + 40), 40, fill=col(T, "r", a))
        d.text((cx, cy), "SUBSCRIBE", font=f, fill=col(T, "w", a), anchor="mm")


def v_statement(img, d, T, W, H, t, dur, v):
    lines = v["lines"]; acc = v.get("accent", -1)
    size = min(fit(max(lines, key=len), W - 320, 96, "Black"), 96)
    y0 = H / 2 - (len(lines) - 1) * size * 0.6
    for i, ln in enumerate(lines):
        st = ET(v, i, 0.2 + i * dur * 0.18)
        a = appear(t, st, 0.4)
        bob = math.sin((t + i) * 1.3) * 4
        sc = 1 + 0.12 * (1 - a)
        text_c(d, (W / 2, y0 + i * size * 1.2 + (1 - a) * 24 + bob), ln, size * sc, col(T, "g" if i == acc else "w", a), "Black")


def v_bignum(img, d, T, W, H, t, dur, v):
    k = ease((t - 0.1) / v.get("count", 1.6))
    s = fmt(v["fmt"], v["value"] * k)
    c = v.get("color", "w")
    size = fit(fmt(v["fmt"], v["value"]), W - 300, 260, "Black")
    a = appear(t, 0.1, 0.4)
    bob = math.sin(t * 1.4) * 6
    pulse = 1 + 0.035 * max(0, math.sin((t - v.get("count", 1.6)) * 2.2)) * (k >= 1)
    text_c(d, (W / 2, H / 2 - 40 + bob), s, size * pulse * (0.85 + 0.15 * a), col(T, c, a), "Black")
    a2 = appear(t, 0.5, 0.5)
    text_c(d, (W / 2, H / 2 + 120), v["label"], 46, col(T, "g" if c == "w" else "w", a2), "ExtraBold")
    if v.get("sub"):
        a3 = appear(t, v.get("_tsub", min(dur * 0.5, 2.5)), 0.4)
        text_c(d, (W / 2, H / 2 + 190), v["sub"], 32, col(T, "dim", a3), "Bold")


def v_bars(img, d, T, W, H, t, dur, v):
    items = v["items"]; n = len(items)
    mx = max(x[1] for x in items)
    if v.get("title"):
        text_c(d, (W / 2, 190), v["title"], 44, col(T, "dim", appear(t, 0, 0.4)), "ExtraBold")
    lw = max(F(38, "ExtraBold").getlength(x[0]) for x in items)
    x0, x1 = max(520, int(lw) + 150), W - 260
    rowh = min(180, 560 / n)
    ytop = H / 2 - rowh * n / 2 + 60
    for i, (lab, val, c) in enumerate(items):
        st = ET(v, i, 0.3 + i * dur * 0.22)
        k = ease((t - st) / 0.9)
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
        st = ET(v, i, 0.4 + i * dur * 0.3)
        k = ease((t - st) / 1.0)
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
        a = appear(t, ET(v, i, 0.3 + i * dur * 0.3), 0.4)
        y0 = H / 2 - ch / 2 + (1 - a) * 60 - 20 + math.sin(t * 1.2 + i) * 6
        c = "g" if i == 0 else "w"
        d.rounded_rectangle((x, y0, x + cw, y0 + ch), 30, fill=col(T, "panel", a), outline=col(T, c, a), width=5)
        d.text((x + 40, y0 + 55), name, font=F(40, "Black"), fill=col(T, c, a), anchor="lm")
        d.text((x + 40, y0 + 175), price, font=F(150, "Black"), fill=col(T, "w", a), anchor="lm")
        d.text((x + 40, y0 + 285), sub, font=F(28, "Bold"), fill=col(T, "dim", a), anchor="lm")
        d.rounded_rectangle((x + cw - 120, y0 + 30, x + cw - 40, y0 + 85), 10, fill=col(T, c, 0.5 * a))
        x += cw + gap
    if v.get("note"):
        text_c(d, (W / 2, H / 2 + ch / 2 + 60), v["note"], 30, col(T, "dim", appear(t, v.get("_tsub", dur * 0.6), 0.5)), "Bold")


def v_donut(img, d, T, W, H, t, dur, v):
    cx, cy, R = W / 2, H / 2 - 20, 250
    k = ease((t - 0.3) / 1.8)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=col(T, "dim", 0.25), width=46)
    if k > 0:
        d.arc((cx - R, cy - R, cx + R, cy + R), -90, -90 + 360 * v["value"] / 100 * k, fill=col(T, "g"), width=46)
    text_c(d, (cx, cy - 10), f"{v['value'] * k:.1f}%", 120, col(T, "w", appear(t, 0.2, 0.4)), "Black")
    text_c(d, (cx, cy + R + 80), v["label"], 42, col(T, "g", appear(t, 0.6, 0.4)), "ExtraBold")
    if v.get("sub"):
        text_c(d, (cx, cy + R + 135), v["sub"], 32, col(T, "dim", appear(t, v.get("_tsub", dur * 0.65), 0.4)), "Bold")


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
    starts = [ET(v, i, i * seg) for i in range(n)]
    active = max([i for i in range(n) if starts[i] <= t], default=-1)
    loop_from = ET(v, n, dur * 0.85)
    if t > loop_from:
        active = (n - 1 + int((t - loop_from) / 0.45)) % n
    for i, name in enumerate(nodes):
        ang = math.radians(-90 + i * 360 / n)
        px, py = cx + R * math.cos(ang), cy + R * math.sin(ang)
        a = appear(t, starts[i] - 0.2, 0.4)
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
        a = appear(t, ET(v, i, 0.5 + i * dur * 0.7 / n), 0.35)
        y = y0 + i * gap
        warn = v.get("marker") == "warn"
        g = appear(t, 0.2 + i * 0.12, 0.4) * (1 - a)  # empty bullet slots until each item is spoken: no blank card
        if g > 0:
            d.ellipse((xl - 24, y - 24, xl + 24, y + 24), outline=col(T, "w", 0.25 * g), width=3)
            d.rounded_rectangle((xl + 60, y - 8, xl + 60 + 300 - i * 40, y + 8), 8, fill=col(T, "w", 0.08 * g))
        d.ellipse((xl - 24, y - 24, xl + 24, y + 24), fill=col(T, "r" if warn else "g", a))
        if warn:
            d.text((xl, y), "!", font=F(36, "Black"), fill=col(T, "w", a), anchor="mm")
        else:
            d.line((xl - 10, y, xl - 2, y + 9), fill=col(T, "panel", a), width=6)
            d.line((xl - 2, y + 9, xl + 12, y - 9), fill=col(T, "panel", a), width=6)
        newest = all(ET(v, j, 0.5 + j * dur * 0.7 / n) > t for j in range(i + 1, n))
        if a > 0 and newest:  # highlight bar behind the item being talked about
            tw = F(54, "ExtraBold").getlength(it)
            d.rounded_rectangle((xl + 40, y - 40, xl + 40 + (tw + 50) * a, y + 40), 16, fill=col(T, "g", 0.16 * a))
        d.text((xl + 60 + (1 - a) * 40, y), it, font=F(54, "ExtraBold"), fill=col(T, "w", a), anchor="lm")


def v_grid(img, d, T, W, H, t, dur, v):
    items = v["items"]; unit = v["unit"]
    cols = 40; cell = 24; gap = 5
    tot_h = sum(max(math.ceil(int(x[1] / unit) / cols), 1) * (cell + gap) + 70 for x in items) - 70
    y = (H - tot_h) / 2 + 20
    for i, (lab, val, c) in enumerate(items):
        n = int(val / unit)
        st = ET(v, i, 0.4 + i * dur * 0.35)
        k = ease((t - st) / 1.6)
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
        a = appear(t, ET(v, i, 0.4 + i * dur * 0.75 / n), 0.35)
        c = "g" if r.startswith("=") else ("dim" if r.startswith("≈") else "w")
        if r.startswith("="):
            d.line((x0 + 60, y0 + 40 + i * 120 + 5, x0 + pw - 60, y0 + 40 + i * 120 + 5), fill=col(T, "dim", a), width=3)
        d.text((x0 + pw - 70, y0 + 100 + i * 120), r, font=F(72 if c != "dim" else 54, "Black"), fill=col(T, c, a), anchor="rm")


def v_split(img, d, T, W, H, t, dur, v):
    for side, key, c, st in ((0, "left", "g", ET(v, 0, 0.3)), (1, "right", "w", ET(v, 1, dur * 0.35))):
        a = appear(t, st, 0.4)
        x0 = 160 if side == 0 else W / 2 + 40
        x1 = W / 2 - 40 if side == 0 else W - 160
        d.rounded_rectangle((x0, 260, x1, 780), 30, fill=col(T, "panel", a), outline=col(T, c, a), width=5)
        l1, l2, l3 = v[key]
        text_c(d, ((x0 + x1) / 2, 360), l1, 40, col(T, "dim", a), "Bold")
        text_c(d, ((x0 + x1) / 2, 480), l2, 90, col(T, "w", a), "Black")
        text_c(d, ((x0 + x1) / 2, 640), l3, 46, col(T, c, a), "Black")
    if v.get("note"):
        text_c(d, (W / 2, 870), v["note"], 30, col(T, "dim", appear(t, v.get("_tsub", dur * 0.6), 0.5)), "Bold")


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
    ImageDraw.Draw(img).text((W / 2, H - 215), v["caption"], font=F(64, "Black"), fill=col(T, "w", a), anchor="mm")


def _chip(d, T, x, y, text, a=1.0, c="y"):
    f = F(24, "Black"); tw = f.getlength(text)
    d.rounded_rectangle((x, y - 22, x + tw + 44, y + 22), 22, fill=col(T, "panel", 0.9 * a), outline=col(T, c, a), width=3)
    d.text((x + 22, y), text, font=f, fill=col(T, "w", a), anchor="lm")


def _seat(d, T, cx, by, s, a, c):
    """Economy seat seen from the front-side: backrest, headrest, cushion, armrests. by = floor line."""
    bw, bh = 230 * s, 330 * s
    x0, x1 = cx - bw / 2, cx + bw / 2
    d.rounded_rectangle((x0, by - bh - 120 * s, x1, by - 120 * s), 46 * s, fill=col(T, "panel", a), outline=col(T, c, a), width=5)
    d.rounded_rectangle((x0 + 40 * s, by - bh - 105 * s, x1 - 40 * s, by - bh - 40 * s), 18 * s, fill=col(T, c, 0.35 * a))
    d.rounded_rectangle((x0 - 20 * s, by - 150 * s, x1 + 20 * s, by - 70 * s), 26 * s, fill=col(T, "panel", a), outline=col(T, c, a), width=5)
    for sx in (x0 - 34 * s, x1 + 4 * s):
        d.rounded_rectangle((sx, by - 230 * s, sx + 30 * s, by - 120 * s), 12 * s, fill=col(T, "dim", 0.8 * a))
    d.line((cx, by - 70 * s, cx, by), fill=col(T, "dim", 0.8 * a), width=int(10 * s))
    d.line((cx - 70 * s, by, cx + 70 * s, by), fill=col(T, "dim", 0.8 * a), width=int(10 * s))


def v_seats(img, d, T, W, H, t, dur, v):
    """Two identical seats with different price tags (hook). prices, colors, letters (optional), stamp (optional)."""
    prices = v["prices"]; cols = v.get("colors", ["y", "g"])
    a0 = appear(t, 0.0, 0.4)
    for i, cx in enumerate((W / 2 - 300, W / 2 + 300)):
        _seat(d, T, cx, H / 2 + 330 + (1 - a0) * 60, 1.0, a0, "dim")
        st = -1.0 if v.get("instant") else ET(v, i, 0.3 + i * 0.9)   # instant: tags already on (continuing shot)
        k = appear(t, st, 0.45)
        if k <= 0:
            continue
        sw = math.sin(max(0, t - st) * 3.2) * 6 * math.exp(-max(0, t - st) * 1.2)   # tag swings, settles
        ty = H / 2 - 230 + (1 - k) * -60
        d.line((cx, H / 2 - 60, cx + sw, ty + 40), fill=col(T, "dim", k), width=4)
        f = F(110, "Black"); tw = f.getlength(prices[i])
        tx0, tx1 = cx + sw - tw / 2 - 50, cx + sw + tw / 2 + 50
        hot = v.get("glow") == i
        if hot:
            gl = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(gl).rounded_rectangle((tx0 - 30, ty - 110, tx1 + 30, ty + 110), 60, fill=col(T, cols[i], 0.45 * k))
            img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(img)
        d.rounded_rectangle((tx0, ty - 80, tx1, ty + 80), 30, fill=col(T, cols[i], k))
        d.ellipse((tx0 + 22, ty - 12, tx0 + 46, ty + 12), fill=col(T, "panel", k))
        d.text((cx + sw + 12, ty), prices[i], font=f, fill=(10, 18, 34, int(255 * k)), anchor="mm")
        if v.get("letters"):
            ka = appear(t, ET(v, 2, dur * 0.5), 0.4)
            if ka > 0:
                d.ellipse((tx1 - 50, ty - 120, tx1 + 30, ty - 40), fill=col(T, "w", ka), outline=col(T, cols[i], ka), width=6)
                d.text((tx1 - 10, ty - 80), v["letters"][i], font=F(52, "Black"), fill=(10, 18, 34, int(255 * ka)), anchor="mm")
    if v.get("stamp"):
        ks = appear(t, ET(v, 3, dur * 0.4), 0.25)
        if ks > 0:
            st_img = Image.new("RGBA", (700, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(st_img)
            sd.rounded_rectangle((10, 10, 690, 190), 30, outline=col(T, "r", ks), width=12)
            sd.text((350, 100), v["stamp"], font=F(96, "Black"), fill=col(T, "r", ks), anchor="mm")
            sc = 1 + 0.6 * (1 - ks)
            st_img = st_img.resize((int(700 * sc), int(200 * sc))).rotate(-8, expand=True, resample=Image.BICUBIC)
            img.alpha_composite(st_img, (int(W / 2 - st_img.width / 2), int(H / 2 + 120 - st_img.height / 2)))
    if v.get("caption"):
        text_c(ImageDraw.Draw(img), (W / 2, 122), v["caption"], 44, col(T, "dim", appear(t, 0.2, 0.4)), "ExtraBold")


def v_buckets(img, d, T, W, H, t, dur, v):
    """Fare boxes ("buckets"): one seat, many prices. boxes [[letter, price]]; closed: closed from start;
    close: how many more boxes close during the beat (times from 'at' or spread); caption (optional)."""
    boxes = v["boxes"]; n = len(boxes)
    closed0 = v.get("closed", 0); ncl = v.get("close", 0)
    tclose = [ET(v, i, 0.8 + i * 1.2) for i in range(ncl)]
    gap = 34; bw = min(250, (W - 360 - gap * (n - 1)) / n)
    x = W / 2 - (n * bw + (n - 1) * gap) / 2
    base = H / 2 + 250
    cur = closed0 + sum(1 for tc in tclose if t >= tc)
    cur = min(cur, n - 1)
    for i, (letter, price) in enumerate(boxes):
        a = appear(t, ET(v, ncl + i, 0.1 + i * 0.12) if v.get("stagger") else 0.0, 0.35)
        h = 180 + i * 55
        y0 = base - h
        is_closed = i < closed0 or (i - closed0 < ncl and i >= closed0 and t >= tclose[i - closed0])
        fill = 1.0 if i < closed0 else 0.0
        if closed0 <= i < closed0 + ncl:
            tc = tclose[i - closed0]
            fill = ease((t - (tc - 1.0)) / 1.0)
        elif i == cur and not is_closed:
            fill = 0.35 + 0.05 * math.sin(t * 2)
        on = i == cur
        oc = "dim" if is_closed else ("g" if on else "w")
        d.rounded_rectangle((x, y0, x + bw, base), 22, fill=col(T, "panel", 0.95 * a), outline=col(T, oc, a), width=6 if on else 4)
        fy = base - (h - 12) * fill
        if fill > 0 and max(y0 + 8, fy) < base - 24:
            d.rounded_rectangle((x + 8, max(y0 + 8, fy), x + bw - 8, base - 8), 16, fill=col(T, "dim" if is_closed else "y", 0.35 * a))
        if is_closed:
            text_c(d, (x + bw / 2, y0 + 36), letter, 48, col(T, "dim", a), "Black")
        else:
            text_c(d, (x + bw / 2, y0 + 62), letter, 80, col(T, "w", a), "Black")
        text_c(d, (x + bw / 2, base + 50), price, 46, col(T, "dim" if is_closed else ("g" if on else "w"), a), "Black")
        if is_closed:
            ly = base - 88
            d.rounded_rectangle((x + bw / 2 - 40, ly - 10, x + bw / 2 + 40, ly + 50), 10, fill=col(T, "r", a))
            d.arc((x + bw / 2 - 26, ly - 50, x + bw / 2 + 26, ly + 10), 180, 360, fill=col(T, "r", a), width=12)
            text_c(d, (x + bw / 2, base - 22), "SOLD OUT", 24, col(T, "r", a), "Black")
        if on:
            ay = y0 - 50 + math.sin(t * 4) * 8
            d.polygon([(x + bw / 2 - 26, ay - 30), (x + bw / 2 + 26, ay - 30), (x + bw / 2, ay)], fill=col(T, "g", a))
        x += bw + gap
    lowest = boxes[cur][1]
    f = F(40, "Black"); lbl = "LOWEST FARE NOW:  "; lw = f.getlength(lbl); pw = F(64, "Black").getlength(lowest)
    jump = clamp(1 - (t - max([tc for tc in tclose if tc <= t], default=-9)) / 0.4)
    cx0 = W / 2 - (lw + pw) / 2
    d.text((cx0, 200), lbl, font=f, fill=col(T, "dim"), anchor="lm")
    d.text((cx0 + lw, 200 - jump * 12), lowest, font=F(64 * (1 + 0.2 * jump), "Black"), fill=col(T, "g"), anchor="lm")
    if v.get("caption"):
        kc = appear(t, v.get("_tsub", dur * 0.6), 0.4)
        text_c(d, (W / 2, 275), v["caption"], 40, col(T, "w", kc), "Black")


def v_planefill(img, d, T, W, H, t, dur, v):
    """Top-down cabin whose seats fill up to `value` percent."""
    rows, cols_ = 30, 6
    L, R = 260, W - 260; cy = H / 2 - 90
    fw = 250
    a = appear(t, 0.0, 0.4)
    d.polygon([(W / 2 - 60, cy - fw / 2), (W / 2 + 120, cy - fw / 2), (W / 2 - 20, cy - 270), (W / 2 - 150, cy - 270)], fill=col(T, "panel", a), outline=col(T, "dim", a), width=4)
    d.polygon([(W / 2 - 60, cy + fw / 2), (W / 2 + 120, cy + fw / 2), (W / 2 - 20, cy + 270), (W / 2 - 150, cy + 270)], fill=col(T, "panel", a), outline=col(T, "dim", a), width=4)
    d.rounded_rectangle((L, cy - fw / 2, R, cy + fw / 2), fw / 2, fill=col(T, "panel", a), outline=col(T, "dim", a), width=5)
    d.polygon([(L + 40, cy), (L - 40, cy - 150), (L + 10, cy - 150), (L + 120, cy)], fill=col(T, "panel", a), outline=col(T, "dim", a), width=4)
    k = ease((t - 0.4) / v.get("count", 2.6))
    target = v["value"] / 100 * rows * cols_
    filled = int(target * k)
    sx0 = L + 170; sw = (R - 120 - sx0) / rows
    order = [(r, c) for r in range(rows) for c in range(cols_)]
    rng = np.random.default_rng(3); rng.shuffle(order)
    full = set(order[:filled])
    for r in range(rows):
        for c in range(cols_):
            x = sx0 + r * sw; y = cy - 95 + c * 34 + (16 if c >= 3 else 0)
            on = (r, c) in full
            d.rounded_rectangle((x, y, x + sw - 8, y + 26), 6, fill=col(T, "g" if on else "dim", (0.95 if on else 0.25) * a))
    text_c(d, (W / 2, cy + 345), f"{v['value'] * k:.0f}% FULL", 96, col(T, "w", a), "Black")
    text_c(d, (W / 2, cy + 425), v["label"], 38, col(T, "g", appear(t, 0.6, 0.4)), "ExtraBold")
    if v.get("sub"):
        text_c(d, (W / 2, 132), v["sub"], 32, col(T, "dim", appear(t, 0.8, 0.4)), "Bold")


def v_dots(img, d, T, W, H, t, dur, v):
    """A field of dots with one highlighted: 'one in N'. Each dot = v['per'] people."""
    cols_, rows = 100, 40
    sp = min((W - 300) / cols_, 13.5)
    x0 = W / 2 - cols_ * sp / 2; y0 = H / 2 - rows * sp / 2 - 40
    k = ease((t - 0.1) / 1.2)
    shown = int(cols_ * k)
    hi = (71, 23)
    for c in range(shown):
        for r in range(rows):
            x = x0 + c * sp; y = y0 + r * sp
            d.ellipse((x, y, x + sp * 0.62, y + sp * 0.62), fill=col(T, "dim", 0.45))
    ka = appear(t, 1.4, 0.3)
    if ka > 0:
        x = x0 + hi[0] * sp; y = y0 + hi[1] * sp
        pr = 14 + 6 * math.sin(t * 5)
        d.ellipse((x - pr, y - pr, x + sp * 0.62 + pr, y + sp * 0.62 + pr), outline=col(T, "g", ka), width=4)
        d.ellipse((x - 2, y - 2, x + sp * 0.62 + 2, y + sp * 0.62 + 2), fill=col(T, "g", ka))
    text_c(d, (W / 2, y0 + rows * sp + 80), v["label"], 72, col(T, "w", appear(t, 0.8, 0.4)), "Black")
    if v.get("sub"):
        text_c(d, (W / 2, y0 + rows * sp + 150), v["sub"], 32, col(T, "dim", appear(t, 1.2, 0.4)), "Bold")


VISUALS = {k[2:]: f for k, f in globals().items() if k.startswith("v_")}
from tools.explainer import anim  # noqa: E402  illustrated, animated scenes (cinema, lobby, ticket, coins, ...)
VISUALS.update(anim.VISUALS)
from tools.explainer import anim_avi  # noqa: E402
VISUALS.update(anim_avi.VISUALS)
from tools.explainer import anim_fuel  # noqa: E402
VISUALS.update(anim_fuel.VISUALS)
from tools.explainer import anim_price  # noqa: E402
VISUALS.update(anim_price.VISUALS)
from tools.explainer import anim_airport  # noqa: E402
VISUALS.update(anim_airport.VISUALS)
from tools.explainer import anim_bag  # noqa: E402
VISUALS.update(anim_bag.VISUALS)
from tools.explainer import anim_burger  # noqa: E402
VISUALS.update(anim_burger.VISUALS)
from tools.explainer import anim_story  # noqa: E402
VISUALS.update(anim_story.VISUALS)
from tools.explainer import anim_illo  # noqa: E402
VISUALS.update(anim_illo.VISUALS)


# ------------------------------------------------------------------ voice + timeline
def make_voice(proj, spec, draft):
    scenes = spec["scenes"]
    if draft:
        vc = spec["voice_draft"]; vdir = proj / "audio" / "kokoro"
        sig = lambda s: s["text"] + f"|{vc['voice']}|{vc['speed']}"
    else:
        # nearest channels/<slug>/channel.json above the project wins over the GTA default
        chan = next((p / "channel.json" for p in proj.parents if (p / "channel.json").exists()), ROOT / "config" / "channel.json")
        vc = json.loads(chan.read_text())["voice_final"]
        if vc.get("engine") == "kokoro":  # free channels: the final uses the same local voice as the draft
            return make_voice(proj, dict(spec, voice_draft={"engine": "kokoro", "voice": vc["voice"], "speed": vc.get("speed", 1.0)}), True)
        if vc.get("engine") == "chatterbox":  # local clone of the channel narrator (see tools/shorts/voice.py)
            vc = dict(vc, ref=str(chan.parent / vc["ref"]), **spec.get("voice_final_override", {}))  # e.g. faster tempo for escalation Shorts
            vdir = proj / "audio" / "chatterbox"
            sig = lambda s: s["text"] + "|cb|" + "|".join(str(vc.get(k)) for k in ("ref", "exaggeration", "cfg_weight", "gap", "tempo", "seed"))
        else:
            vdir = proj / "audio" / "elevenlabs"
            sig = lambda s: s["text"] + f"|el|{vc['voice_id']}|{vc['model']}|{vc['settings'].get('speed', 1.0)}"
    vdir.mkdir(parents=True, exist_ok=True)
    cache = vdir / "spoken.json"
    have = json.loads(cache.read_text()) if cache.exists() else {}
    todo = [(s["id"], s["text"]) for s in scenes if have.get(s["id"]) != sig(s) or not (vdir / f"{s['id']}.wav").exists()]
    if todo:
        print(f"[voice] {'kokoro' if draft else vc.get('engine', 'elevenlabs')}: {len(todo)} scene(s), {sum(len(x) for _, x in todo)} chars", flush=True)
        if draft:
            voice.tts_kokoro(todo, vc["voice"], vc["speed"], vdir)
        elif vc.get("engine") == "chatterbox":
            voice.tts_chatterbox(todo, vdir, vc)
        else:
            st = dict(vc["settings"]); spd = spec.get("voice_final_tempo", 1.0)
            voice.tts_elevenlabs(todo, vc["voice_id"], vdir, vc["model"], st, spd)
        for i, _ in todo:
            have[i] = sig(next(s for s in scenes if s["id"] == i))
        cache.write_text(json.dumps(have, indent=1))
    return vdir


SUB_FIX = {"yata": "IATA", "iata": "IATA", "aida": "IATA", "eia": "EIA", "iea": "IEA"}  # whisper mishearings of acronyms


def _fix_words(words):
    for key in [k for k in SUB_FIX if " " in k]:  # "ghost moth" -> "Ghostmoth": join split tokens into one word
        toks, i = key.split(), 0
        while i + len(toks) <= len(words):
            if [re.sub(r"[^\w]", "", w["w"]).lower() for w in words[i:i + len(toks)]] == toks:
                tail = re.sub(r"^\W*\w+", "", words[i + len(toks) - 1]["w"].lstrip())
                words[i:i + len(toks)] = [dict(words[i], w=" " * words[i]["w"].startswith(" ") + SUB_FIX[key] + tail,
                                               e=words[i + len(toks) - 1]["e"])]
            i += 1
    for w in words:
        core = re.sub(r"[^\w]", "", w["w"]).lower()
        if core in SUB_FIX:
            w["w"] = re.sub(r"[\w]+", SUB_FIX[core], w["w"], count=1)
    for w in words:  # whisper keeps the script's nested quote marks: 'Hey ... bugged?' -> drop stray single quotes
        w["w"] = re.sub(r"(?<![sS])'(?=[\s.,?!\"]*$)", "", re.sub(r"^(\s*\"?)'", r"\1", w["w"]))
    return [w for w in words if w["w"].strip(" .,?!")]  # a sub_fix to "" drops a hallucinated word


def scene_words(vdir, sid):
    """Whisper word timings of a scene's narration (cached next to the wav)."""
    cache = vdir / f"{sid}.words.json"
    wav = vdir / f"{sid}.wav"
    if cache.exists() and cache.stat().st_mtime >= wav.stat().st_mtime:
        return _fix_words(merge_split_numbers(json.loads(cache.read_text())))
    words = voice.whisper_words(wav)
    cache.write_text(json.dumps(words))
    return _fix_words(merge_split_numbers(words))


def merge_split_numbers(words):
    """Whisper splits "0.25" into "0" ".25" and "10,000" into "10" ",000": join them so subtitles never break a number."""
    out = []
    for w in words:
        if out and re.match(r"^[.,]\d", w["w"]) and re.search(r"\d$", out[-1]["w"]):
            out[-1] = dict(out[-1], w=out[-1]["w"] + w["w"], e=w["e"])
        elif out and re.match(r"^\.[A-Za-z]", w["w"]) and re.match(r"^[A-Z]\.?$", out[-1]["w"]):  # "U" ".S."
            out[-1] = dict(out[-1], w=out[-1]["w"].rstrip(".") + w["w"], e=w["e"])
        elif out and re.match(r"^%", w["w"]) and re.search(r"\d$", out[-1]["w"]):
            out[-1] = dict(out[-1], w=out[-1]["w"] + w["w"], e=w["e"])
        else:
            out.append(w)
    return out


def find_anchor(words, key, after=0):
    """Index of the first word at/after `after` that matches `key` (one or more words, prefix match)."""
    toks = [voice.norm(k) for k in key.split()]
    for i in range(after, len(words)):
        ok = True
        for j, k in enumerate(toks):
            if i + j >= len(words):
                ok = False; break
            n = voice.norm(words[i + j]["w"])
            if not (n == k or (len(k) >= 3 and n.startswith(k))):
                ok = False; break
        if ok:
            return i
    return None


ELEMENT_KEYS = ("at",)


def resolve_beats(scene, words, lead):
    """-> list of beats [{start, visual}] with element anchor times resolved relative to each beat start."""
    beats = [{"at": None, "visual": scene["visual"]}] + scene.get("beats", [])
    out, idx = [], 0
    for k, bt in enumerate(beats):
        start = 0.0
        if bt.get("at"):
            i = find_anchor(words, bt["at"], idx)
            if i is None:
                print(f"[anchor] {scene['id']}: beat '{bt['at']}' not found; skipped"); continue
            start = max(0.0, lead + words[i]["s"] - 0.15); idx = i
        v = dict(bt["visual"])
        el_idx = idx
        if v.get("at"):
            ts = []
            for key in v["at"]:
                if not key:
                    ts.append(None); continue
                i = find_anchor(words, key, el_idx)
                if i is None:
                    print(f"[anchor] {scene['id']}: element '{key}' not found"); ts.append(None); continue
                el_idx = i
                ts.append(max(0.0, lead + words[i]["s"] - 0.12 - start))
            v["_t"] = ts
        if v.get("sub_at"):
            i = find_anchor(words, v["sub_at"], idx)
            if i is not None:
                v["_tsub"] = max(0.0, lead + words[i]["s"] - 0.12 - start)
        out.append({"start": round(start, 3), "visual": v})
    for k in range(len(out)):
        out[k]["end"] = out[k + 1]["start"] if k + 1 < len(out) else None
    return out


STOP = set("the a an and or but of to in on at for with from by as is are was were be been it its it's that this these those "
           "there here so if you your we our they their he she them than then just about into over very can will would".split())


def element_times(v, bd):
    """When something new appears inside a beat (mirrors the defaults used by the visual functions)."""
    ty = v["type"]
    n = len(v.get("items") or v.get("lines") or v.get("rows") or v.get("parts") or v.get("nodes") or v.get("words") or [])
    ts = [0.0]
    if ty == "statement":
        ts += [ET(v, i, 0.2 + i * bd * 0.18) for i in range(n)]
    elif ty == "title":
        ts += [ET(v, i, 0.15 + i * 0.3) for i in range(n)]
    elif ty == "bars":
        ts += [ET(v, i, 0.3 + i * bd * 0.22) + 0.9 for i in range(n)]
    elif ty == "stack":
        ts += [ET(v, i, 0.4 + i * bd * 0.3) + 1.0 for i in range(n)]
    elif ty == "list":
        ts += [ET(v, i, 0.5 + i * bd * 0.7 / n) for i in range(n)]
    elif ty == "cards":
        ts += [ET(v, i, 0.3 + i * bd * 0.3) for i in range(n)]
    elif ty == "calc":
        ts += [ET(v, i, 0.4 + i * bd * 0.75 / n) for i in range(n)]
    elif ty == "split":
        ts += [ET(v, 0, 0.3), ET(v, 1, bd * 0.35)]
    elif ty == "grid":
        ts += [ET(v, i, 0.4 + i * bd * 0.35) + 1.6 for i in range(n)]
    elif ty == "flywheel":
        ts += [ET(v, i, i * bd * 0.85 / n) for i in range(n)]
        lf = ET(v, n, bd * 0.85); ts += [lf + 0.45 * k for k in range(int(max(0, bd - lf) / 0.45))]
    elif ty == "bignum":
        ts += [v.get("count", 1.6)]
    elif ty == "donut":
        ts += [2.1]
    elif ty == "kinetic":
        ts += [i * (bd - 0.2) / max(n, 1) for i in range(n)]
    elif ty == "dollar":
        st = 0.6 if v.get("fast") else bd * 0.25; ts += [st, st + 1.4]
    elif ty == "cardreveal":
        ts += [1.2]
    elif ty == "seats":
        ts += [ET(v, 0, 0.3), ET(v, 1, 1.2)] + ([ET(v, 2, bd * 0.5)] if v.get("letters") else []) + ([ET(v, 3, bd * 0.4)] if v.get("stamp") else [])
    elif ty == "buckets":
        ts += [ET(v, i, 0.8 + i * 1.2) for i in range(v.get("close", 0))]
    elif ty == "planefill":
        ts += [0.4 + v.get("count", 2.6)]
    elif ty == "dots":
        ts += [1.4]
    if "_tsub" in v:
        ts.append(v["_tsub"])
    return ts


CALLOUT_SKIP = STOP | set("really because using what's that's company's there's here's it's doesn't don't actually "
                          "probably something everything anything people things think about".split())


def callout_word(words, t0, t1, brand_skip=()):
    """Most telling word spoken between t0 and t1 (numbers with units first, then long content words)."""
    merged = []  # glue whisper splits like "84" ".1" / "1" ",250" and attach units
    for w in words:
        tok = w["w"].strip()
        if merged and re.match(r"^[.,]\d", tok) and merged[-1]["tok"][-1:].isdigit():
            merged[-1]["tok"] += tok.rstrip(" ,.?!"); continue
        merged.append({"tok": tok, "s": w["s"]})
    best, score = None, -1
    for i, m in enumerate(merged):
        if not (t0 <= m["s"] <= t1):
            continue
        tok = m["tok"].strip(" ,.?!\"'")
        nxt = merged[i + 1]["tok"].strip(" ,.?!").lower() if i + 1 < len(merged) else ""
        if tok[:1].isdigit() or tok[:1] == "$":
            unit = {"billion": "B", "million": "M", "percent": "%", "%": "%"}.get(nxt, "")
            tok += unit
            sc = 100 + len(tok) + (10 if unit else 0)
        elif tok.lower() in CALLOUT_SKIP or tok.lower() in brand_skip or len(tok) < 5:
            continue
        else:
            sc = len(tok) + (5 if tok[:1].isupper() else 0)
        if sc > score:
            best, score = (m["s"], tok.upper()), sc
    return best


def plan_callouts(seg, words_rel, lead, max_gap, skip=()):
    """Fill every visual gap longer than max_gap with a keyword callout + punch."""
    ev = sorted({round(b["start"] + x, 2) for b in seg["beats"] for x in element_times(b["visual"], b["end"] - b["start"])
                 if 0 <= b["start"] + x <= seg["dur"]})
    ev = [e for e in ev if e <= seg["dur"] - 0.6] + [seg["dur"]]
    words = [{"w": w["w"], "s": lead + w["s"]} for w in words_rel]
    out = []
    changed = True
    while changed:
        changed = False
        allev = sorted(ev + [c["t"] for c in out])
        for a, b in zip(allev, allev[1:]):
            if b - a > max_gap:
                mid_lo, mid_hi = a + max(1.2, (b - a) / 2 - 1.5), min(b - 1.0, a + max_gap)
                pick = callout_word(words, mid_lo, mid_hi, skip) or callout_word(words, a + 1.0, b - 0.8, skip)
                t = pick[0] - 0.1 if pick else (a + b) / 2
                out.append({"t": round(t, 2), "text": pick[1] if pick else ""})
                changed = True
                break
    return sorted(out, key=lambda c: c["t"])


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
        words = clean_words(s, scene_words(vdir, s["id"]))
        beats = resolve_beats(s, words, lead)
        for b_ in beats:
            if b_["end"] is None:
                b_["end"] = dur
        seg_ = {"beats": beats, "dur": dur}
        callouts = plan_callouts(seg_, words, lead, spec.get("max_still", 4.0),
                                 {w.lower() for w in spec.get("callout_skip", [])}) if spec.get("callouts", True) else []
        if spec.get("callouts_numeric"):  # keyword pills only for numbers; the punch zoom stays
            for c in callouts:
                if not re.match(r"^[$\d-]", c["text"]):
                    c["text"] = ""
        tl.append({"id": s["id"], "t0": round(t, 3), "dur": round(dur, 3), "voice_at": round(t + lead, 3), "callouts": callouts,
                   "voice_dur": round(vdur, 3), "chapter": chapter, "chapter_new": bool(new_ch),
                   "cut": s["id"] in spec.get("pad_overrides", {}), "beats": beats,
                   "words": [{"w": w["w"], "s": round(t + lead + w["s"], 3), "e": round(t + lead + w["e"], 3)} for w in words]})
        t += dur
    return tl, t


def clean_words(s, words):
    """Drop whisper hallucinations: invented lead-in words and tails in the trailing silence."""
    first = s["text"].split()[0].strip(",.?!").lower()
    if len(words) > 1 and words[0]["w"].strip(",.?!").lower() != first and words[0]["s"] == words[1]["s"]:
        words = words[1:]  # whisper sometimes invents a zero-length lead-in word ("And nobody")
    # ...or a whole hallucinated lead-in squeezed into a fraction of a second ("For more information on ... dot com")
    k = next((i for i, w in enumerate(words[:14]) if w["w"].strip(",.?!").lower() == first), 0)
    if k > 1 and words[k]["s"] - words[0]["s"] < 1.0:
        words = words[k:]
    last = s["text"].split()[-1].strip(",.?!\"'”").lower()
    j = max((i for i, w in enumerate(words) if w["w"].strip(",.?!\"'”").lower() == last), default=len(words) - 1)
    if j < len(words) - 1 and len(words) - 1 - j >= 2 and words[-1]["e"] - words[j + 1]["s"] < 1.5:
        words = words[:j + 1]  # hallucinated tail in the trailing silence
    return words


def captions_srt(proj, spec, vdir, tl):
    def ts(x):
        h, r = divmod(x, 3600); m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s - int(s)) * 1000):03d}"
    out = []; n = 1
    for s, seg in zip(spec["scenes"], tl):
        try:
            words = scene_words(vdir, s["id"])
        except Exception as e:  # fall back to even spacing
            print("[srt] whisper failed, even spacing:", e)
            ws = s["text"].split(); step = seg["voice_dur"] / len(ws)
            words = [{"w": w, "s": i * step, "e": (i + 1) * step} for i, w in enumerate(ws)]
        words = clean_words(s, words)
        if words and words[0]["w"][:1].islower() and s["text"][:1].isupper():
            words = [dict(words[0], w=words[0]["w"][:1].upper() + words[0]["w"][1:])] + words[1:]
        chunk = []
        for i, w in enumerate(words):
            chunk.append(w)
            end_sent = w["w"].endswith((".", "?", "!")) and not re.match(r"^([A-Z]\.){2,}$", w["w"])  # "U.S." is not a sentence end
            if len(chunk) >= 8 or end_sent or i == len(words) - 1:
                a = seg["voice_at"] + chunk[0]["s"]; b = seg["voice_at"] + chunk[-1]["e"]
                out.append(f"{n}\n{ts(a)} --> {ts(b)}\n{' '.join(c['w'] for c in chunk)}\n"); n += 1
                chunk = []
    txt = "\n".join(out)
    txt = re.sub(r"(\d) ([.,]\d)", r"\1\2", txt)  # whisper splits "84 .1", "4 ,000"
    txt = re.sub(r"(\d) %", r"\1%", txt)
    txt = re.sub(r"\b([A-Z]\.?) (\.[A-Za-z])", r"\1\2", txt)  # "U .S."
    (proj / "build" / "captions.srt").write_text(txt)


def make_audio(proj, spec, vdir, tl, total):
    n = int(total * audio.SR)
    vo = np.zeros(n, np.float32)
    for seg in tl:
        w = audio.load_wav(vdir / f"{seg['id']}.wav")
        w = w / (np.abs(w).max() + 1e-9) * 0.85
        i = int(seg["voice_at"] * audio.SR); j = min(n, i + len(w))
        vo[i:j] += w[:j - i]
    sfx = []
    avi = spec.get("sfx_pack") == "aviation"
    for seg in tl:
        if avi and seg["chapter_new"]:
            sfx.append((seg["t0"] + 0.02, "chime", -8))
        elif seg["chapter_new"] or seg.get("cut"):
            sfx.append((seg["t0"] + 0.02, "whoosh", -13 if avi else -10))
        if avi:
            for b in seg["beats"]:
                sfx += aviation_sfx(seg, b, seg["t0"] + b["start"])
        prev_type = None
        for k, b in enumerate(seg["beats"]):
            v = b["visual"]; at = seg["t0"] + b["start"]
            if k > 0 and v["type"] != prev_type:
                sfx.append((at, "swish", -9))
            if v["type"] == "bignum" and "$" in v.get("fmt", "") and v.get("count", 1.6):
                sfx.append((at + v.get("count", 1.6) * 0.85, "coin", -14))
            prev_type = v["type"]
        for c in seg.get("callouts", []):
            if c["text"]:
                sfx.append((seg["t0"] + c["t"], "pop", -16))
        if seg["chapter_new"] and spec.get("mascot", {}).get("on"):
            sfx.append((seg["t0"] + 0.05, "hop", -19))
    sfx += [(seg["t0"] + 0.3, "impact", -11 if avi else -8) for seg in tl if seg["id"] == "h5"]
    scmap = {s["id"]: s for s in spec.get("scenes", [])}  # Shorts: a hit on every question card / numbered step
    for seg in tl:
        s = scmap.get(seg["id"], {})
        if s.get("ask"):
            sfx.append((seg["t0"] + 0.03, "impact", -10))
        elif s.get("step"):
            sfx.append((seg["t0"] + 0.03, "pop", -11))
    if avi:  # jet flyby under the channel title card, closing chime on the outro
        sfx += [(seg["t0"] + 0.1, "flyby", -9) for seg in tl if seg["id"] == "s02"]
        sfx += [(tl[-1]["t0"] + 0.1, "chime", -10)]
    # thin out: never two effects closer than 0.9 s (keep the earlier / louder one)
    sfx.sort(key=lambda e: e[0]); kept = []
    for e in sfx:
        if kept and e[0] - kept[-1][0] < 0.9:
            if e[2] > kept[-1][2]:
                kept[-1] = e
            continue
        kept.append(e)
    bed = music.calm_bed(total) if spec.get("music", {}).get("on", True) else None
    if avi and bed is not None:
        bed = bed[:int(total * audio.SR)]
        bed = bed + cabin_bed(total)[:len(bed)] * np.abs(bed).max() * 0.35
    mixed = audio.mix(total, vo, kept, bed, music_db=spec.get("music", {}).get("db", -27), sfx_db=-12, duck_db=-6)
    path = proj / "build" / "mix.wav"
    audio.write_wav(path, mixed)
    return path, vo


# ------------------------------------------------------------------ render
class Ambient:
    """Slow drifting particles + a wandering soft light: the frame is never fully still."""
    def __init__(self, T, W, H, seed=11):
        r = np.random.default_rng(seed)
        self.p = [(r.uniform(0, W), r.uniform(0, H), r.uniform(6, 22), r.uniform(2, 5), r.uniform(18, 55)) for _ in range(26)]
        light = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
        ImageDraw.Draw(light).ellipse((150, 150, 750, 750), fill=T.get("glow", T["g"]) + (38,))
        self.light = light.filter(ImageFilter.GaussianBlur(140))
        self.T, self.W, self.H = T, W, H

    def draw(self, img, gt):
        W, H, T = self.W, self.H, self.T
        lx = W * 0.5 + math.sin(gt * 0.11) * W * 0.32 - 450
        ly = H * 0.5 + math.cos(gt * 0.08) * H * 0.25 - 450
        img.alpha_composite(self.light, (int(lx), int(ly)))
        d = ImageDraw.Draw(img)
        for x, y, sp, r, al in self.p:
            yy = (y - sp * gt) % (H + 40) - 20
            xx = x + math.sin(gt * 0.4 + y) * 12
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=T.get("dust", (200, 235, 215)) + (int(al * 0.35),))


def draw_subtitle(img, T, W, H, words, gt):
    """One line of the narration at the bottom; the word being spoken is highlighted."""
    if not words:
        return
    cur = None
    for i, w in enumerate(words):
        if w["s"] - 0.05 <= gt <= w["e"] + 0.25:
            cur = i
    if cur is None:
        return
    # chunk = sentence-aware group of <= 6 words containing cur
    starts = [0]
    for i in range(1, len(words)):
        prev = words[i - 1]["w"]
        if i - starts[-1] >= 6 or prev.endswith((".", "?", "!", ",")) and i - starts[-1] >= 3 or prev.endswith((".", "?", "!")):
            starts.append(i)
    c0 = max(st for st in starts if st <= cur)
    nxt = [st for st in starts if st > c0]
    chunk = words[c0:(nxt[0] if nxt else len(words))]
    toks = glue_text([w["w"] for w in chunk])
    txt = " ".join(t for t, _ in toks)
    f = F(40, "ExtraBold")
    d = ImageDraw.Draw(img)
    tw = f.getlength(txt); x = W / 2 - tw / 2; y = H - 118
    d.rounded_rectangle((x - 26, y - 34, x + tw + 26, y + 34), 18, fill=(6, 10, 22, 190))
    for tok, js in toks:
        on = c0 + js[0] <= cur <= c0 + js[-1]
        d.text((x, y), tok, font=f, fill=(T["g"] if on else T["w"]) + (255,), anchor="lm")
        x += f.getlength(tok + " ")


def render_scene_frame(chrome, T, W, H, scene, seg, t, ambient=None, subs=True):
    gt = seg["t0"] + t
    base, _ = chrome.frame(seg["chapter"], 0 if seg["chapter_new"] else None, scene.get("source"), t)
    if ambient:
        ambient.draw(base, gt)
    beats = seg.get("beats") or [{"start": 0.0, "end": seg["dur"], "visual": scene["visual"]}]
    bi = max(i for i, b_ in enumerate(beats) if b_["start"] <= t or i == 0)
    TR = 0.35

    def beat_layer(b_, alpha, dy, scale):
        v = b_["visual"]; lt = max(0.0, t - b_["start"]); bd = b_["end"] - b_["start"]
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        VISUALS[v["type"]](layer, ImageDraw.Draw(layer), T, W, H, lt, bd, v)
        if v.get("chip"):  # e.g. "ILLUSTRATIVE EXAMPLE"
            _chip(ImageDraw.Draw(layer), T, 56, 118, v["chip"], appear(lt, 0.2, 0.4))
        z = (1 + (v.get("zoom", 1.03) - 1) * clamp(lt / max(bd, 0.1))) * scale
        if z > 1.001:
            cw, ch = W / z, H / z
            layer = layer.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        elif z < 0.999:
            small = layer.resize((int(W * z), int(H * z)), Image.BILINEAR)
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); layer.paste(small, ((W - small.width) // 2, (H - small.height) // 2))
        if dy:
            shifted = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shifted.paste(layer, (0, -int(dy)))
            layer = shifted
        if alpha < 1:
            layer.putalpha(layer.getchannel("A").point(lambda q: int(q * alpha)))
        return layer

    cos = [c for c in seg.get("callouts", []) if c["t"] <= t]
    punch = 1.0
    if cos:
        dtp = t - cos[-1]["t"]
        if dtp < 0.35:
            punch = 1 + 0.035 * math.sin(math.pi * dtp / 0.35)
    b_ = beats[bi]; k = clamp((t - b_["start"]) / TR) if bi > 0 else 1.0
    if k < 1 and bi > 0:
        base.alpha_composite(beat_layer(beats[bi - 1], 1 - k, 60 * k, 1.0))
        base.alpha_composite(beat_layer(b_, ease(k), 0, 0.94 + 0.06 * ease(k)))
    else:
        base.alpha_composite(beat_layer(b_, 1.0, 0, punch))
    if cos and cos[-1]["text"]:
        c = cos[-1]; dtc = t - c["t"]
        nxt_ev = min([x["t"] for x in seg.get("callouts", []) if x["t"] > c["t"]] + [b2["start"] for b2 in beats if b2["start"] > c["t"]] + [seg["dur"]])
        life = min(3.2, nxt_ev - c["t"])
        if dtc < life:
            a = ease(dtc / 0.3) * clamp((life - dtc) / 0.3)
            f = F(34, "Black"); tw = f.getlength(c["text"])
            x1 = W - 56 + (1 - a) * 80; y = 128
            d2 = ImageDraw.Draw(base)
            d2.rounded_rectangle((x1 - tw - 70, y - 30, x1, y + 30), 30, fill=col(T, "panel", 0.95 * a), outline=col(T, "y", a), width=3)
            d2.ellipse((x1 - tw - 52, y - 8, x1 - tw - 36, y + 8), fill=col(T, "y", a))
            d2.text((x1 - 26, y), c["text"], font=f, fill=col(T, "w", a), anchor="rm")
    if subs:
        draw_subtitle(base, T, W, H, seg.get("words"), gt)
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
    SUB_FIX.update({k.lower(): v for k, v in spec.get("sub_fix", {}).items()})
    (proj / "build").mkdir(exist_ok=True)
    T = THEMES[spec["theme"]]; W, H, fps = spec["width"], spec["height"], spec["fps"]
    chrome = Chrome(T, W, H, spec["brand"] if spec.get("brand_mark", True) else "")
    scenes = {s["id"]: s for s in spec["scenes"]}
    ambient = Ambient(T, W, H) if spec.get("ambient", True) else None
    subs = spec.get("subtitles", True)

    vdir = make_voice(proj, spec, a.draft)
    tl, total = build_timeline(proj, spec, vdir)
    (proj / "build" / "timeline.json").write_text(json.dumps({"total": total, "scenes": [{k: v for k, v in x.items() if k != "words"} for x in tl]}, indent=1))
    gaps = []
    for x in tl:
        ev = sorted({b["start"] + e for b in x["beats"] for e in element_times(b["visual"], b["end"] - b["start"])} | {c["t"] for c in x["callouts"]} | {x["dur"]})
        gaps += [(round(b2 - a2, 1), x["id"]) for a2, b2 in zip(ev, ev[1:])]
    print(f"[motion] callouts: {sum(len(x['callouts']) for x in tl)} · longest still: {max(gaps)}")
    print(f"[timeline] {len(tl)} scenes, {total / 60:.2f} min")

    only = set(x for x in a.only.split(",") if x)
    if a.still:
        sd = proj / "build" / "stills"; sd.mkdir(exist_ok=True)
        for seg in tl:
            if only and seg["id"] not in only:
                continue
            render_scene_frame(chrome, T, W, H, scenes[seg["id"]], seg, seg["dur"] * 0.75, ambient, subs).convert("RGB").save(sd / f"{seg['id']}.jpg", quality=88)
        print("[still] written to", sd)
        return

    if a.upto:
        k = [s_["id"] for s_ in tl].index(a.upto) + 1
        tl = tl[:k]; total = tl[-1]["t0"] + tl[-1]["dur"]; a.no_srt = True
    mix, vo = make_audio(proj, spec, vdir, tl, total)
    director = None
    mcfg = spec.get("mascot", {})
    if mcfg.get("on"):
        loud, bright = voice_features(vo, audio.SR, fps, int(total * fps) + 2)
        rig = presets = None
        if mcfg.get("character") == "pip":
            from tools.explainer import pip
            rig, presets = pip.draw_pip, pip.PRESETS
        director = TagDirector(tl, scenes, loud, bright, fps, W, H, height=mcfg.get("height", 290), rig=rig, presets=presets)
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
            fr = render_scene_frame(chrome, T, W, H, sc, seg, t, ambient, subs)
            if director:
                tag, pos, _ = director.frame(seg["t0"] + t)
                x0, y0 = pos
                cx0, cy0 = max(0, -x0), max(0, -y0)
                cx1, cy1 = min(tag.width, W - x0), min(tag.height, H - y0)
                if cx1 > cx0 and cy1 > cy0:
                    fr.alpha_composite(tag.crop((cx0, cy0, cx1, cy1)), (x0 + cx0, y0 + cy0))
            buf = fr.convert("RGB").tobytes()
            if static_ok:
                last = buf
            ff.stdin.write(buf)
        print(f"[render] {seg['id']} {seg['dur']:.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    print("[done]", out)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
""""Tag", the Behind The Price mascot: a living green price tag, drawn entirely in code.

    python3 -m tools.explainer.mascot sheet out.jpg     # expression sheet

Rig: draw_rig(params) draws one pose from continuous parameters, so poses can be blended smoothly.
TagDirector turns the narration (loudness + brightness per frame), the scene beats and word timings into
a per-frame pose: lip-sync with mouth shapes, gestures, blinks, eyebrow accents, hops between spots.
"""
import math, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.shorts import style  # noqa: E402

GREEN = (46, 204, 113)
DARK = (16, 96, 56)
INK = (14, 22, 34)
WHITE = (246, 248, 250)
TONGUE = (232, 92, 110)
CW, CH = 1000, 1300

# Expression presets. Hands are canvas coords for a character facing right (+1); mirrored when facing left.
# brow: (inner_dy, outer_dy) negative = up. eye: eye scale. mouth_idle: shape when not talking.
PRESETS = {
    "normal":    dict(lh=(215, 860), rh=(785, 860), brow=(0, 0), eye=1.0, mouth_idle="smile", finger=0, closed=0),
    "talk":      dict(lh=(205, 820), rh=(800, 790), brow=(-4, 0), eye=1.0, mouth_idle="smile", finger=0, closed=0),
    "point":     dict(lh=(215, 860), rh=(880, 600), brow=(-10, 4), eye=1.0, mouth_idle="smile", finger=1, closed=0),
    "surprised": dict(lh=(150, 560), rh=(850, 560), brow=(-34, -30), eye=1.2, mouth_idle="o", finger=0, closed=0),
    "shrug":     dict(lh=(115, 640), rh=(885, 640), brow=(-18, 6), eye=1.0, mouth_idle="flat", finger=0, closed=0),
    "worried":   dict(lh=(330, 760), rh=(670, 760), brow=(-20, 14), eye=1.05, mouth_idle="wavy", finger=0, closed=0),
    "happy":     dict(lh=(150, 520), rh=(850, 520), brow=(-12, -12), eye=1.0, mouth_idle="grin", finger=0, closed=1),
    "wave":      dict(lh=(215, 860), rh=(900, 380), brow=(-8, -8), eye=1.0, mouth_idle="grin", finger=0, closed=0),
    "think":     dict(lh=(215, 860), rh=(560, 790), brow=(-16, 8), eye=0.95, mouth_idle="flat", finger=0, closed=0),
}


def _limb(d, a, b, w, bend=0.0):
    (x0, y0), (x1, y1) = a, b
    mx, my = (x0 + x1) / 2 + bend, (y0 + y1) / 2 + abs(bend) * 0.3
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1)
           for t in [i / 16 for i in range(17)]]
    d.line(pts, fill=DARK, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=DARK)


def _hand(d, p, finger=0.0, fdir=1, r=44):
    x, y = p
    if finger > 0.3:
        fx, fy = fdir, -0.35
        L = 95 * min(1, finger)
        d.line((x, y, x + fx * L, y + fy * L), fill=INK, width=44)
        d.line((x, y, x + fx * L, y + fy * L), fill=WHITE, width=28)
    d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE, outline=INK, width=8)


def draw_rig(p):
    """p: dict with lh, rh, brow, eye, mouth_open, mouth_wide, mouth_idle, finger, closed, blink, facing,
    squash, gaze, breathe. Returns RGBA CWxCH."""
    img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    fac = p.get("facing", 1)
    br = p.get("breathe", 0.0)
    sq = p.get("squash", 0.0)  # + = taller (stretch), - = squashed

    # legs + white sneakers
    d = ImageDraw.Draw(img)
    for sx in (-1, 1):
        hip = (500 + sx * 85, 1000); foot = (500 + sx * 105, 1185)
        _limb(d, hip, foot, 30)
        d.ellipse((foot[0] - 72 + sx * 20, foot[1] - 22, foot[0] + 72 + sx * 20, foot[1] + 46), fill=WHITE, outline=INK, width=9)
        d.line((foot[0] - 60 + sx * 20, foot[1] + 30, foot[0] + 60 + sx * 20, foot[1] + 30), fill=INK, width=8)

    lift = -sq * 60 + br
    top, y0, y1 = 190 + lift, 330 + lift, 1010
    x0, x1 = 230 + sq * 20, 770 - sq * 20
    body = [(x0, y0), (500, top), (x1, y0), (x1, y1 - 60), (x1 - 60, y1), (x0 + 60, y1), (x0, y1 - 60)]
    rim = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rd.ellipse((300, 1170, 700, 1240), fill=(0, 0, 0, 90))
    rd.polygon(body, fill=(120, 255, 170, 45))
    img.alpha_composite(rim.filter(ImageFilter.GaussianBlur(24)))
    d = ImageDraw.Draw(img)
    d.polygon(body, fill=GREEN)
    d.line(body + [body[0]], fill=DARK, width=14, joint="curve")
    hx, hy = 500, 300 + lift
    d.ellipse((hx - 30, hy - 30, hx + 30, hy + 30), fill=(10, 30, 40), outline=DARK, width=8)
    d.arc((hx - 70, hy - 190, hx + 90, hy + 10), 100, 330, fill=(240, 200, 120), width=10)
    d.text((500, 905 + lift * 0.3), "$", font=style.font(110, italic=False, weight="Black"), fill=(30, 160, 90), anchor="mm")

    # arms + hands (mirror x for facing left)
    lh, rh = p["lh"], p["rh"]
    if fac < 0:
        lh, rh = (CW - rh[0], rh[1]), (CW - lh[0], lh[1])
    sh_l, sh_r = (x0 + 20, 700 + lift * 0.5), (x1 - 20, 700 + lift * 0.5)
    _limb(d, sh_l, lh, 24, bend=-40); _limb(d, sh_r, rh, 24, bend=40)
    fin = p.get("finger", 0)
    _hand(d, lh, fin if fac < 0 else 0, -1); _hand(d, rh, fin if fac > 0 else 0, 1)

    # eyes
    ey = 540 + lift
    es = p.get("eye", 1.0)
    rx, ry = 60 * es, 70 * es
    blink = max(p.get("blink", 0), 0)
    closed = p.get("closed", 0) > 0.5
    gx, gy = p.get("gaze", (0, 0))
    for sx in (-1, 1):
        ex = 500 + sx * 105
        if closed or blink > 0.85:
            if closed:
                d.arc((ex - rx, ey - ry * 0.5, ex + rx, ey + ry * 0.7), 200, 340, fill=INK, width=12)
            else:
                d.line((ex - rx * 0.8, ey + 6, ex + rx * 0.8, ey + 6), fill=INK, width=11)
            continue
        k = 1 - blink
        d.ellipse((ex - rx, ey - ry * k, ex + rx, ey + ry * k), fill=WHITE, outline=INK, width=9)
        pr = 24 / max(es, 1) ** 0.5
        px, py = ex + gx * 20, ey + gy * 16 + 6
        d.ellipse((px - pr, py - pr * k, px + pr, py + pr * k), fill=INK)
        d.ellipse((px + 2, py - 12 * k, px + 12, py - 3 * k), fill=WHITE)
    # brows (inner/outer offsets)
    bi, bo = p.get("brow", (0, 0))
    for sx in (-1, 1):
        ex = 500 + sx * 105
        by = ey - ry - 32
        inner = (ex - sx * 48, by + bi); outer = (ex + sx * 48, by + bo)
        d.line((inner, outer), fill=INK, width=14)

    # mouth
    my = 748 + lift
    mo, mw = p.get("mouth_open", 0.0), p.get("mouth_wide", 0.5)
    idle = p.get("mouth_idle", "smile")
    if mo > 0.06:
        w = 90 + 70 * mw + 10 * mo
        h = 16 + 96 * mo * (1.15 - 0.4 * mw)
        if idle == "o":
            w = 70 + 30 * mo
        d.rounded_rectangle((500 - w / 2, my - 12, 500 + w / 2, my - 12 + h), radius=int(min(w, h) / 2), fill=INK)
        if mo > 0.3:
            tw = w * 0.55
            d.chord((500 - tw / 2, my - 12 + h - 34 * mo, 500 + tw / 2, my - 12 + h + 10), 180, 360, fill=TONGUE)
        if mw > 0.55 and mo > 0.2:  # teeth hint on wide vowels
            d.rectangle((500 - w * 0.32, my - 12, 500 + w * 0.32, my - 1), fill=WHITE)
    elif idle == "o":
        d.ellipse((500 - 38, my - 30, 500 + 38, my + 40), fill=INK)
    elif idle == "wavy":
        d.line([(440, my + 10), (470, my - 5), (500, my + 10), (530, my - 5), (560, my + 10)], fill=INK, width=12, joint="curve")
    elif idle == "flat":
        d.line((450, my + 4, 550, my - 4), fill=INK, width=12)
    elif idle == "grin":
        d.chord((430, my - 30, 570, my + 40), 0, 180, fill=INK)
        d.chord((462, my + 8, 538, my + 40), 180, 360, fill=TONGUE)
    else:
        d.arc((430, my - 50, 570, my + 30), 25, 155, fill=INK, width=12)
    return img


def draw_tag(expr="normal", mouth=0.0, blink=0.0, t=0.0, gaze=(0.0, 0.0), facing=1):
    """Single pose (used by the expression sheet)."""
    p = dict(PRESETS[expr]); p.update(mouth_open=mouth, mouth_wide=0.5, blink=blink, gaze=gaze, facing=facing,
                                      breathe=math.sin(t * 2.2) * 8)
    if expr == "wave":
        p["rh"] = (p["rh"][0] + math.sin(t * 9) * 40, p["rh"][1])
    return draw_rig(p)


# ------------------------------------------------------------------ direction
def _lerp(a, b, k):
    if isinstance(a, tuple):
        return tuple(_lerp(x, y, k) for x, y in zip(a, b))
    return a + (b - a) * k


def voice_features(voice, sr, fps, n_frames):
    """Per-frame loudness (0..1, attack/release smoothed) and brightness (0..1) of the narration track."""
    hop = sr // fps
    loud = np.zeros(n_frames); bright = np.zeros(n_frames)
    win = np.hanning(hop * 2)
    freqs = np.fft.rfftfreq(hop * 2, 1 / sr)
    for k in range(n_frames):
        seg = voice[k * hop:k * hop + hop * 2]
        if len(seg) < hop * 2:
            break
        loud[k] = math.sqrt(float(np.mean(seg ** 2)) + 1e-12)
        spec = np.abs(np.fft.rfft(seg * win))
        band = (freqs > 300) & (freqs < 5000)
        if spec[band].sum() > 1e-6:
            bright[k] = float((freqs[band] * spec[band]).sum() / spec[band].sum())
    ref = np.percentile(loud[loud > 0], 92) if (loud > 0).any() else 1
    loud = np.clip(loud / (ref + 1e-9), 0, 1)
    gate = loud > 0.12
    sm = np.zeros_like(loud); v = 0.0
    for k in range(len(loud)):  # fast attack, slower release
        tgt = loud[k] if gate[k] else 0.0
        v += (tgt - v) * (0.65 if tgt > v else 0.35)
        sm[k] = v
    b = bright.copy()
    lo, hi = np.percentile(b[gate], 10) if gate.any() else 0, np.percentile(b[gate], 90) if gate.any() else 1
    b = np.clip((b - lo) / (hi - lo + 1e-9), 0, 1)
    sb = np.zeros_like(b); v = 0.5
    for k in range(len(b)):
        v += (b[k] - v) * 0.3; sb[k] = v
    return sm, sb


def expr_for_visual(v):
    ty = v["type"]
    if v.get("tag"):
        return v["tag"]
    if ty in ("bignum", "kinetic"):
        return "surprised"
    if ty == "dots":
        return "surprised"
    if ty in ("cinema", "booth"):
        return "talk"
    if ty in ("coinsplit", "tickettear", "linechart", "lobby", "decoy", "coinstacks", "twopaths", "nocut", "oldtheater",
              "radar", "skyroad", "threeideas", "layers", "bubble", "relay", "usmap", "readback", "tower", "terminal",
              "history", "holding", "calendar", "storm", "crowd", "controller", "headcount", "pipeline", "delayboard", "ocean", "tcas", "daystrip",
              "pump", "gallon", "strait", "barrels", "rocket", "stations", "truck", "domino", "thermo", "fueltank", "costpie", "board", "seesaw", "moneybag"):
        return "point"
    if ty in ("bars", "stack", "grid", "donut", "calc", "split", "cards", "flywheel", "dollar", "seats", "buckets", "planefill"):
        return "point"
    if ty == "list":
        return "warn" if v.get("marker") == "warn" else "point"
    if ty == "statement":
        txt = " ".join(v.get("lines", []))
        if "?" in txt:
            return "shrug"
        if any(w in txt for w in ("DON'T KNOW", "NOT REPORTED")):
            return "shrug"
        return "talk"
    if ty in ("cardreveal",):
        return "happy"
    if ty == "title":
        return "wave" if v.get("subscribe") else "happy"
    return "talk"


class TagDirector:
    """Stateful per-frame animator. Call frame(gt) in increasing time order."""

    SPOTS = {"right": 0.865, "left": 0.135}

    def __init__(self, tl, scenes, loud, bright, fps, W, H, height=300, seed=7, rig=None, presets=None):
        self.rig, self.P = rig or draw_rig, presets or PRESETS
        self.tl, self.scenes, self.loud, self.bright, self.fps = tl, scenes, loud, bright, fps
        self.W, self.H, self.h = W, H, height
        self.w = int(height * CW / CH)
        rng = np.random.default_rng(seed)
        total = tl[-1]["t0"] + tl[-1]["dur"]
        self.blinks, t = [], 1.2
        while t < total:
            self.blinks.append(t)
            if rng.random() < 0.2:
                self.blinks.append(t + 0.28)  # double blink
            t += rng.uniform(2.6, 4.8)
        # plan: expression per beat, spot changes at chapter starts (hop), small hops on surprised beats
        self.events = []  # (time, expr, spot, hop)
        spot = "right"
        for seg in tl:
            sc = scenes[seg["id"]]
            for k, b in enumerate(seg["beats"]):
                ex = expr_for_visual(b["visual"])
                if ex == "warn":
                    ex = "worried"
                hop = False
                if k == 0 and seg.get("chapter_new"):
                    spot = "left" if spot == "right" else "right"; hop = True
                if seg["id"] == tl[0]["id"] and k == 0:
                    ex = "talk"
                self.events.append((seg["t0"] + b["start"], ex, spot, hop))  # hops only when changing spot
            if sc.get("tag_seq"):
                pass
        self.events.sort(key=lambda e: e[0])
        self.ann_peaks = set()
        # eyebrow accents on stressed syllables: local loudness peaks well above the running mean
        for k in range(2, len(loud) - 2):
            if loud[k] > 0.93 and loud[k] >= loud[k - 1] and loud[k] >= loud[k + 1] and loud[k] - loud[k - 2] > 0.25:
                self.ann_peaks.add(k)
        self.cur = dict(self.P["talk"]); self.cur["x"] = self.SPOTS["right"]
        self.state_expr = "talk"; self.spot = "right"
        self.hop_t = -10.0; self.hop_from = self.SPOTS["right"]; self.hop_big = False
        self.ev_i = 0; self.last_accent = -10; self.ev_t = -10.0

    def frame(self, gt):
        f = int(gt * self.fps)
        while self.ev_i < len(self.events) and self.events[self.ev_i][0] <= gt:
            t, ex, spot, hop = self.events[self.ev_i]; self.ev_i += 1
            if spot != self.spot:
                self.hop_from = self.cur["x"]; self.spot = spot; self.hop_t = t; self.hop_big = True
            elif hop and gt - self.hop_t > 1.2:
                self.hop_t = t; self.hop_big = False; self.hop_from = self.cur["x"]
            self.state_expr = ex; self.ev_t = t
        loud = float(self.loud[f]) if f < len(self.loud) else 0.0
        bright = float(self.bright[f]) if f < len(self.bright) else 0.5
        talking = loud > 0.08
        ex = self.state_expr
        if ex in ("surprised", "happy", "wave", "shrug", "point") and gt - self.ev_t > 1.4 and talking:
            ex = "talk"  # reactions are short; then back to talking
        tgt = self.P["talk" if ex == "normal" and talking else ex]
        # smooth toward target pose (about 0.2 s)
        k = 0.22
        for key in ("lh", "rh", "brow", "eye", "finger", "closed"):
            self.cur[key] = _lerp(self.cur[key], tgt[key], k)
        self.cur["mouth_idle"] = tgt["mouth_idle"]
        # talking gestures: hands follow the voice a little
        lh, rh = self.cur["lh"], self.cur["rh"]
        if ex in ("talk", "normal", "point"):
            g = loud * 12
            lh = (lh[0] + math.sin(gt * 2.1) * 5, lh[1] - g + math.sin(gt * 1.7) * 4)
            if ex != "point":
                rh = (rh[0] + math.sin(gt * 1.9 + 1) * 5, rh[1] - g * 0.8 + math.sin(gt * 2.2 + 2) * 4)
            else:
                rh = (rh[0] + math.sin(gt * 3) * 3, rh[1] + math.sin(gt * 3) * 3)
        if ex == "wave":
            rh = (rh[0] + math.sin(gt * 7) * 25, rh[1])
        brow = self.cur["brow"]
        if f in self.ann_peaks and f - self.last_accent > 30:
            self.last_accent = f
        acc = max(0.0, 1 - (f - self.last_accent) / 8) if f - self.last_accent < 8 else 0.0
        brow = (brow[0] - 9 * acc, brow[1] - 9 * acc)
        blink = 0.0
        for b in self.blinks:
            dt = gt - b
            if 0 <= dt < 0.16:
                blink = 1 - abs(dt - 0.08) / 0.08
        # position: hop arcs
        target_x = self.SPOTS[self.spot]
        ht = gt - self.hop_t
        dur = 0.7 if self.hop_big else 0.38
        y_off = 0.0; squash = 0.0
        if 0 <= ht < dur:
            u = ht / dur
            x = _lerp(self.hop_from, target_x, u * u * (3 - 2 * u)) if self.hop_big else target_x
            y_off = -(90 if self.hop_big else 30) * 4 * u * (1 - u)
            squash = 0.18 * math.sin(math.pi * u)
        else:
            x = target_x
            if 0 <= ht - dur < 0.18:  # landing squash
                squash = -0.12 * math.sin(math.pi * (ht - dur) / 0.18)
        self.cur["x"] = x
        squash += loud * 0.025  # tiny stretch with syllables
        facing = -1 if x > 0.5 else 1
        p = dict(lh=lh, rh=rh, brow=brow, eye=self.cur["eye"], finger=self.cur["finger"], closed=self.cur["closed"],
                 mouth_idle=self.cur["mouth_idle"], mouth_open=loud if talking else 0.0, mouth_wide=bright,
                 blink=blink, facing=facing, squash=squash, breathe=math.sin(gt * 2.2) * 8,
                 gaze=(0.6 * facing, 0.1))
        img = self.rig(p)
        tilt = math.sin(gt * 0.7) * 1.2 + (loud - 0.4) * 0.6 * facing
        img = img.resize((self.w, self.h), Image.LANCZOS).rotate(tilt, resample=Image.BICUBIC, center=(self.w / 2, self.h * 0.95))
        px = int(x * self.W - self.w / 2)
        py = int(self.H - self.h - 14 + y_off)
        # entrance: pop up from below in the first 0.6 s
        if gt < 0.6:
            py += int((1 - gt / 0.6) ** 2 * (self.h + 40))
        return img, (px, py), {"hop": 0 <= ht < 0.05}


def sheet(out):
    from tools.explainer.render import THEMES, gradient, F
    T = THEMES["economy"]
    exprs = [("normal", 0, "NORMAL"), ("talk", 0.7, "TALKING"), ("point", 0.3, "POINTING"), ("surprised", 0.4, "SURPRISED"),
             ("shrug", 0, "SHRUG"), ("worried", 0, "WORRIED"), ("happy", 0, "HAPPY"), ("wave", 0.5, "HELLO")]
    W, H = 2400, 1500
    img = gradient(W, H, T["bg"])
    d = ImageDraw.Draw(img)
    d.text((W / 2, 80), "TAG · BEHIND THE PRICE MASCOT", font=F(60, "Black"), fill=T["g"] + (255,), anchor="mm")
    for i, (e, m, lab) in enumerate(exprs):
        c = draw_tag(e, m, 0, 0.4 * i).resize((400, 520), Image.LANCZOS)
        x = 100 + (i % 4) * 560; y = 170 + (i // 4) * 650
        img.alpha_composite(c, (x + 40, y))
        d.text((x + 240, y + 560), lab, font=F(40, "Black"), fill=T["w"] + (255,), anchor="mm")
    img.convert("RGB").save(out, quality=92)


if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        sheet(sys.argv[2])

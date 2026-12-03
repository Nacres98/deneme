#!/usr/bin/env python3
""""Pip", the Runway Logic mascot: a chubby little jet with a captain's hat, drawn entirely in code.

    python3 -m tools.explainer.pip sheet out.jpg     # expression sheet

Same rig interface as Tag (tools/explainer/mascot.py: draw_rig params, PRESETS, CW x CH canvas), so TagDirector
drives Pip unchanged: pass rig=draw_pip. Wings are the arms (white-gloved tips), the cockpit windshield frames the eyes,
landing gear wheels are the feet, the orange tail fin and belly stripe carry the channel's runway-light colour.
"""
import math, sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.explainer.mascot import CW, CH  # noqa: E402

# Wings are long, so hands sit further out than Tag's (same keys, same meaning).
PRESETS = {
    "normal":    dict(lh=(95, 770), rh=(905, 770), brow=(0, 0), eye=1.0, mouth_idle="smile", finger=0, closed=0),
    "talk":      dict(lh=(90, 740), rh=(915, 720), brow=(-4, 0), eye=1.0, mouth_idle="smile", finger=0, closed=0),
    "point":     dict(lh=(95, 770), rh=(950, 560), brow=(-10, 4), eye=1.0, mouth_idle="smile", finger=1, closed=0),
    "surprised": dict(lh=(110, 470), rh=(890, 470), brow=(-34, -30), eye=1.2, mouth_idle="o", finger=0, closed=0),
    "shrug":     dict(lh=(70, 600), rh=(930, 600), brow=(-18, 6), eye=1.0, mouth_idle="flat", finger=0, closed=0),
    "worried":   dict(lh=(170, 880), rh=(830, 880), brow=(-20, 14), eye=1.05, mouth_idle="wavy", finger=0, closed=0),
    "happy":     dict(lh=(120, 440), rh=(880, 440), brow=(-12, -12), eye=1.0, mouth_idle="grin", finger=0, closed=1),
    "wave":      dict(lh=(95, 770), rh=(930, 330), brow=(-8, -8), eye=1.0, mouth_idle="grin", finger=0, closed=0),
    "think":     dict(lh=(95, 770), rh=(640, 860), brow=(-16, 8), eye=0.95, mouth_idle="flat", finger=0, closed=0),
}

NAVY = (14, 30, 66)
BODY = (238, 243, 250)
SHADE = (196, 210, 230)
AMBER = (255, 140, 40)
CYAN = (79, 195, 247)
GLASS = (34, 92, 150)
WHITE = (248, 250, 252)
GOLD = (245, 196, 80)
INK = (12, 20, 40)
TONGUE = (232, 92, 110)


def _wing(d, root, tip, root_w=128, tip_w=54):
    (x0, y0), (x1, y1) = root, tip
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    if ny < 0:
        nx, ny = -nx, -ny          # n points "down" (towards the belly side)
    pts = [(x0 - nx * root_w * 0.35, y0 - ny * root_w * 0.35), (x1 - nx * tip_w * 0.4, y1 - ny * tip_w * 0.4),
           (x1 + nx * tip_w * 0.6, y1 + ny * tip_w * 0.6), (x0 + nx * root_w * 0.65, y0 + ny * root_w * 0.65)]
    d.polygon(pts, fill=SHADE, outline=NAVY, width=10)
    k = 0.8
    a = (x0 + dx * k, y0 + dy * k)
    w = root_w + (tip_w - root_w) * k
    d.line(((a[0] - nx * w * 0.37, a[1] - ny * w * 0.37), (a[0] + nx * w * 0.62, a[1] + ny * w * 0.62)), fill=AMBER, width=18)
    # engine pod hanging under the wing, 40% out
    e = (x0 + dx * 0.45 + nx * 100, y0 + dy * 0.45 + ny * 100)
    d.line(((x0 + dx * 0.45, y0 + dy * 0.45), e), fill=NAVY, width=16)
    r = 74
    d.ellipse((e[0] - r, e[1] - r, e[0] + r, e[1] + r), fill=(205, 216, 232), outline=NAVY, width=10)
    d.ellipse((e[0] - r * 0.68, e[1] - r * 0.68, e[0] + r * 0.68, e[1] + r * 0.68), fill=(36, 44, 62))
    d.ellipse((e[0] - 14, e[1] - 14, e[0] + 14, e[1] + 14), fill=(190, 200, 215))


def _hand(d, p, finger=0.0, fdir=1, r=42):
    x, y = p
    if finger > 0.3:
        L = 92 * min(1, finger)
        d.line((x, y, x + fdir * L, y - 0.35 * L), fill=INK, width=42)
        d.line((x, y, x + fdir * L, y - 0.35 * L), fill=WHITE, width=26)
    d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE, outline=INK, width=8)


def draw_pip(p):
    img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    fac = p.get("facing", 1)
    br = p.get("breathe", 0.0)
    sq = p.get("squash", 0.0)
    lift = -sq * 60 + br
    d = ImageDraw.Draw(img)

    # ground shadow + landing gear (feet)
    sh = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((290, 1185, 710, 1250), fill=(0, 0, 0, 95))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    for sx in (-1, 1):
        top = (500 + sx * 85, 1000); wh = (500 + sx * 100, 1160)
        d.line((top, wh), fill=NAVY, width=26)
        d.ellipse((wh[0] - 50, wh[1] - 50, wh[0] + 50, wh[1] + 50), fill=(40, 46, 60), outline=INK, width=8)
        d.ellipse((wh[0] - 18, wh[1] - 18, wh[0] + 18, wh[1] + 18), fill=(170, 180, 196))

    # fuselage (a bean seen nose-on)
    x0, x1 = 290 + sq * 20, 710 - sq * 20
    top, bot = 330 + lift, 1040
    glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle((x0 - 20, top - 20, x1 + 20, bot + 20), 220, fill=CYAN + (40,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(26)))
    body = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); bd = ImageDraw.Draw(body)
    bd.rounded_rectangle((x0, top, x1, bot), 210, fill=BODY)
    bd.ellipse((x0 + 40, bot - 260, x1 - 40, bot + 120), fill=SHADE)          # belly shade
    bd.rectangle((x0, 880, x1, 930), fill=AMBER)                              # belly stripe
    mask = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(mask).rounded_rectangle((x0, top, x1, bot), 210, fill=255)
    body.putalpha(Image.composite(body.getchannel("A"), Image.new("L", (CW, CH), 0), mask))
    img.alpha_composite(body)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, top, x1, bot), 210, outline=NAVY, width=14)

    # captain's hat
    hy = top + 10
    d.polygon([(385, hy), (615, hy), (645, hy - 90), (355, hy - 90)], fill=NAVY)
    d.ellipse((350, hy - 132, 650, hy - 48), fill=NAVY)
    d.rounded_rectangle((362, hy - 20, 638, hy + 20), 20, fill=INK)          # visor
    d.ellipse((480, hy - 98, 520, hy - 58), fill=GOLD)
    for sx in (-1, 1):
        d.line((500 + sx * 26, hy - 78, 500 + sx * 78, hy - 90), fill=GOLD, width=10)

    # wings as arms
    lh, rh = p["lh"], p["rh"]
    if fac < 0:
        lh, rh = (CW - rh[0], rh[1]), (CW - lh[0], lh[1])
    sl, sr = (x0 + 30, 740 + lift * 0.5), (x1 - 30, 740 + lift * 0.5)
    _wing(d, sl, lh); _wing(d, sr, rh)
    fin_ = p.get("finger", 0)
    _hand(d, lh, fin_ if fac < 0 else 0, -1); _hand(d, rh, fin_ if fac > 0 else 0, 1)

    # windshield goggles framing the eyes
    ey = 545 + lift
    d.rounded_rectangle((338, ey - 98, 662, ey + 90), 90, fill=GLASS, outline=NAVY, width=12)
    d.line((500, ey - 100, 500, ey + 90), fill=NAVY, width=10)
    d.polygon([(362, ey - 64), (402, ey - 86), (378, ey + 36)], fill=CYAN + (255,))   # glare
    es = p.get("eye", 1.0)
    rx, ry = 52 * es, 60 * es
    blink = max(p.get("blink", 0), 0)
    closed = p.get("closed", 0) > 0.5
    gx, gy = p.get("gaze", (0, 0))
    for sx in (-1, 1):
        ex = 500 + sx * 80
        if closed or blink > 0.85:
            if closed:
                d.arc((ex - rx, ey - ry * 0.5, ex + rx, ey + ry * 0.7), 200, 340, fill=WHITE, width=12)
            else:
                d.line((ex - rx * 0.8, ey + 6, ex + rx * 0.8, ey + 6), fill=WHITE, width=11)
            continue
        k = 1 - blink
        d.ellipse((ex - rx, ey - ry * k, ex + rx, ey + ry * k), fill=WHITE, outline=INK, width=8)
        pr = 23 / max(es, 1) ** 0.5
        px, py = ex + gx * 18, ey + gy * 14 + 6
        d.ellipse((px - pr, py - pr * k, px + pr, py + pr * k), fill=INK)
        d.ellipse((px + 2, py - 11 * k, px + 11, py - 3 * k), fill=WHITE)
    bi, bo = p.get("brow", (0, 0))
    for sx in (-1, 1):
        ex = 500 + sx * 80
        by = ey - 120
        d.line(((ex - sx * 46, by + bi), (ex + sx * 46, by + bo)), fill=NAVY, width=14)

    # cheeks + mouth
    my = 760 + lift
    for sx in (-1, 1):
        d.ellipse((500 + sx * 148 - 26, my - 38, 500 + sx * 148 + 26, my - 12), fill=AMBER + (255,))
    mo, mw = p.get("mouth_open", 0.0), p.get("mouth_wide", 0.5)
    idle = p.get("mouth_idle", "smile")
    if mo > 0.06:
        w = 86 + 66 * mw + 10 * mo
        h = 16 + 90 * mo * (1.15 - 0.4 * mw)
        if idle == "o":
            w = 68 + 30 * mo
        d.rounded_rectangle((500 - w / 2, my - 12, 500 + w / 2, my - 12 + h), radius=int(min(w, h) / 2), fill=INK)
        if mo > 0.3:
            tw = w * 0.55
            d.chord((500 - tw / 2, my - 12 + h - 32 * mo, 500 + tw / 2, my - 12 + h + 10), 180, 360, fill=TONGUE)
        if mw > 0.55 and mo > 0.2:
            d.rectangle((500 - w * 0.32, my - 12, 500 + w * 0.32, my - 1), fill=WHITE)
    elif idle == "o":
        d.ellipse((500 - 36, my - 28, 500 + 36, my + 38), fill=INK)
    elif idle == "wavy":
        d.line([(442, my + 10), (471, my - 5), (500, my + 10), (529, my - 5), (558, my + 10)], fill=INK, width=12, joint="curve")
    elif idle == "flat":
        d.line((452, my + 4, 548, my - 4), fill=INK, width=12)
    elif idle == "grin":
        d.chord((432, my - 30, 568, my + 40), 0, 180, fill=INK)
        d.chord((464, my + 8, 536, my + 40), 180, 360, fill=TONGUE)
    else:
        d.arc((432, my - 48, 568, my + 30), 25, 155, fill=INK, width=12)
    return img


def draw_pose(expr="normal", mouth=0.0, t=0.0, facing=1):
    p = dict(PRESETS[expr]); p.update(mouth_open=mouth, mouth_wide=0.5, blink=0, gaze=(0.6 * facing, 0.1), facing=facing,
                                      breathe=math.sin(t * 2.2) * 8)
    return draw_pip(p)


def sheet(out):
    from tools.explainer.render import THEMES, gradient, F
    T = THEMES["aviation"]
    exprs = [("normal", 0, "NORMAL"), ("talk", 0.7, "TALKING"), ("point", 0.3, "POINTING"), ("surprised", 0.4, "SURPRISED"),
             ("shrug", 0, "SHRUG"), ("worried", 0, "WORRIED"), ("happy", 0, "HAPPY"), ("wave", 0.5, "HELLO")]
    W, H = 2400, 1500
    img = gradient(W, H, T["bg"])
    d = ImageDraw.Draw(img)
    d.text((W / 2, 80), "PIP · RUNWAY LOGIC MASCOT", font=F(60, "Black"), fill=T["g"] + (255,), anchor="mm")
    for i, (e, m, lab) in enumerate(exprs):
        c = draw_pose(e, m, 0.4 * i, 1 if i % 2 == 0 else -1).resize((400, 520), Image.LANCZOS)
        x = 100 + (i % 4) * 560; y = 170 + (i // 4) * 650
        img.alpha_composite(c, (x + 40, y))
        d.text((x + 240, y + 560), lab, font=F(40, "Black"), fill=T["w"] + (255,), anchor="mm")
    img.convert("RGB").save(out, quality=92)


if __name__ == "__main__":
    if sys.argv[1] == "sheet":
        sheet(sys.argv[2])

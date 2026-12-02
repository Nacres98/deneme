#!/usr/bin/env python3
""""Tag", the Behind The Price mascot: a living green price tag, drawn entirely in code.

    python3 -m tools.explainer.mascot sheet  out.png          # expression sheet
    draw_tag(expr, mouth, blink, t) -> RGBA image (1000x1300 canvas, feet at bottom)

Expressions: normal, talk_point (points right), surprised, shrug, worried, happy, wave.
mouth: 0..1 (from narration loudness), blink: 0..1 (1 = closed), t: seconds (idle sway/breathing).
"""
import math, sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

GREEN = (46, 204, 113)
DARK = (16, 96, 56)
INK = (14, 22, 34)
WHITE = (246, 248, 250)
TONGUE = (232, 92, 110)
CW, CH = 1000, 1300

# hand targets per expression (left hand, right hand) relative to canvas; None = resting
POSES = {
    "normal":     ((215, 860), (785, 860)),
    "talk":       ((200, 820), (800, 800)),
    "point":      ((215, 860), (870, 600)),
    "surprised":  ((150, 560), (850, 560)),
    "shrug":      ((120, 640), (880, 640)),
    "worried":    ((330, 760), (670, 760)),
    "happy":      ((150, 520), (850, 520)),
    "wave":       ((215, 860), (900, 380)),
}


def _limb(d, a, b, w, bend=0.0):
    """Soft bent limb from a to b (quadratic curve), drawn as round-capped segments."""
    (x0, y0), (x1, y1) = a, b
    mx, my = (x0 + x1) / 2 + bend, (y0 + y1) / 2 + abs(bend) * 0.3
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1)
           for t in [i / 16 for i in range(17)]]
    d.line(pts, fill=DARK, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=DARK)


def _hand(d, p, r=44, finger=None):
    x, y = p
    d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE, outline=INK, width=8)
    if finger:  # pointing finger direction (dx, dy)
        fx, fy = finger
        d.line((x, y, x + fx * 95, y + fy * 95), fill=INK, width=44)
        d.line((x, y, x + fx * 95, y + fy * 95), fill=WHITE, width=28)
        d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE, outline=INK, width=8)


def draw_tag(expr="normal", mouth=0.0, blink=0.0, t=0.0, gaze=(0.0, 0.0), facing=1):
    img = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    breathe = math.sin(t * 2.2) * 8
    lh, rh = POSES.get(expr, POSES["normal"])
    if facing < 0:  # mirror the pose so the character can point/wave to the left
        lh, rh = (CW - rh[0], rh[1]), (CW - lh[0], lh[1])
    if expr == "wave":
        if facing < 0:
            lh = (lh[0] + math.sin(t * 9) * 40, lh[1])
        else:
            rh = (rh[0] + math.sin(t * 9) * 40, rh[1])
    if expr in ("talk", "normal"):
        lh = (lh[0], lh[1] + math.sin(t * 3.1) * 14); rh = (rh[0], rh[1] + math.sin(t * 2.7 + 1) * 14)

    # legs + shoes
    for sx in (-1, 1):
        hip = (500 + sx * 85, 1000)
        foot = (500 + sx * 105, 1185)
        _limb(d, hip, foot, 30)
        d.ellipse((foot[0] - 72 + sx * 20, foot[1] - 22, foot[0] + 72 + sx * 20, foot[1] + 46), fill=WHITE, outline=INK, width=9)
        d.line((foot[0] - 60 + sx * 20, foot[1] + 30, foot[0] + 60 + sx * 20, foot[1] + 30), fill=INK, width=8)

    # body (tag shape) with outline, slight squash for breathing
    top, y0, y1 = 190 + breathe, 330 + breathe, 1010
    x0, x1 = 230, 770
    body = [(x0, y0), (500, top), (x1, y0), (x1, y1 - 60), (x1 - 60, y1), (x0 + 60, y1), (x0, y1 - 60)]
    shadow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((300, 1170, 700, 1240), fill=(0, 0, 0, 90))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)))
    rim = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ImageDraw.Draw(rim).polygon(body, fill=(120, 255, 170, 110))
    img.alpha_composite(rim.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(img)
    d.polygon(body, fill=GREEN, outline=DARK)
    d.line(body + [body[0]], fill=DARK, width=14, joint="curve")
    # string loop through the hole
    hx, hy = 500, 300 + breathe
    d.ellipse((hx - 30, hy - 30, hx + 30, hy + 30), fill=(10, 30, 40), outline=DARK, width=8)
    d.arc((hx - 70, hy - 190, hx + 90, hy + 10), 100, 330, fill=(240, 200, 120), width=10)
    # belly "$" emblem
    from tools.shorts import style
    d.text((500, 900 + breathe * 0.3), "$", font=style.font(110, italic=False, weight="Black"), fill=(30, 160, 90), anchor="mm")

    # arms (behind hands, in front of body)
    shoulders = ((x0 + 20, 700 + breathe), (x1 - 20, 700 + breathe))
    for sh, hand, sx in ((shoulders[0], lh, -1), (shoulders[1], rh, 1)):
        _limb(d, sh, hand, 24, bend=sx * 40)
    _hand(d, lh, finger=(-1, -0.35) if expr == "point" and facing < 0 else None)
    _hand(d, rh, finger=(1, -0.35) if expr == "point" and facing > 0 else None)

    # eyes
    ey = 540 + breathe
    surprised = expr == "surprised"
    rx, ry = (70, 84) if surprised else (60, 70)
    for sx in (-1, 1):
        ex = 500 + sx * 105
        if expr == "happy" or blink > 0.6:
            d.arc((ex - rx, ey - ry * 0.5, ex + rx, ey + ry * 0.7), 200 if expr == "happy" else 10,
                  340 if expr == "happy" else 170, fill=INK, width=12)
            continue
        k = 1 - blink
        d.ellipse((ex - rx, ey - ry * k, ex + rx, ey + ry * k), fill=WHITE, outline=INK, width=9)
        pr = 24 if not surprised else 20
        px, py = ex + gaze[0] * 18, ey + gaze[1] * 18 + 6
        d.ellipse((px - pr, py - pr * k, px + pr, py + pr * k), fill=INK)
        d.ellipse((px - 8 + 8, py - 10 * k, px + 6 + 8, py - 2 * k + 2), fill=WHITE)
    # brows
    for sx in (-1, 1):
        ex = 500 + sx * 105
        by = ey - ry - 30 - (25 if surprised else 0)
        if expr == "worried":
            a, b = (ex + 50 * sx, by + 16), (ex - 45 * sx, by - 16)
        elif expr == "shrug":
            a, b = (ex - 50 * sx, by - 5 if sx > 0 else by + 10), (ex + 45 * sx, by - 20 if sx > 0 else by)
        elif expr in ("point", "talk"):
            a, b = (ex - 50, by + (6 if sx < 0 else -6)), (ex + 50, by)
        else:
            a, b = (ex - 48, by), (ex + 48, by - 6 * sx)
        d.line((a, b), fill=INK, width=14)

    # mouth
    my = 745 + breathe
    if surprised:
        h = 60 + 30 * mouth
        d.ellipse((500 - 42, my - h / 2, 500 + 42, my + h / 2), fill=INK)
    elif mouth > 0.08:
        w, h = 120 + 20 * mouth, 18 + 92 * mouth
        d.chord((500 - w / 2, my - h / 2 - 10, 500 + w / 2, my + h / 2), 0, 180, fill=INK)
        d.rectangle((500 - w / 2, my - 10, 500 + w / 2, my - 2), fill=INK)
        if mouth > 0.35:
            d.chord((500 - w / 3, my + h / 2 - 40, 500 + w / 3, my + h / 2 + 10), 180, 360, fill=TONGUE)
    elif expr == "worried":
        d.line([(440, my + 10), (470, my - 5), (500, my + 10), (530, my - 5), (560, my + 10)], fill=INK, width=12, joint="curve")
    elif expr == "shrug":
        d.line((450, my, 550, my - 8), fill=INK, width=12)
    else:
        d.arc((430, my - 50, 570, my + 30), 25, 155, fill=INK, width=12)
    return img


def sheet(out):
    from tools.explainer.render import THEMES, gradient, F
    T = THEMES["economy"]
    exprs = [("normal", 0, "NORMAL"), ("talk", 0.7, "TALKING"), ("point", 0.3, "POINTING"), ("surprised", 0.4, "SURPRISED"),
             ("shrug", 0, "SHRUG"), ("worried", 0, "WORRIED"), ("happy", 0.5, "HAPPY"), ("wave", 0.5, "HELLO")]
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

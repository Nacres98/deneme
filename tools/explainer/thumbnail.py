#!/usr/bin/env python3
"""Thumbnails (1280x720) for explainer videos, drawn in code. Reads the "thumbnail" block of edit.json.

    python3 -m tools.explainer.thumbnail channels/<slug>/videos/<id>

thumbnail block: {"variants": [{"big": "$65", "card_label": "MEMBERSHIP", "words": [["COSTCO'S", "w"], ["REAL", "g"], ["PRODUCT", "w"]],
                                "small": "NOT THE GROCERIES"}]}
"""
import json, sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.explainer.render import THEMES, F, gradient  # noqa: E402

W, H = 1280, 720


def cart(d, x, y, s, color):
    d.line((x, y, x + s * 0.18, y), fill=color, width=int(s * 0.06))
    d.line((x + s * 0.18, y, x + s * 0.32, y + s * 0.62), fill=color, width=int(s * 0.06))
    d.polygon([(x + s * 0.26, y + s * 0.15), (x + s, y + s * 0.15), (x + s * 0.88, y + s * 0.55), (x + s * 0.32, y + s * 0.55)], fill=color)
    d.line((x + s * 0.32, y + s * 0.62, x + s * 0.9, y + s * 0.62), fill=color, width=int(s * 0.06))
    for cx in (x + s * 0.4, x + s * 0.82):
        r = s * 0.08
        d.ellipse((cx - r, y + s * 0.75 - r, cx + r, y + s * 0.75 + r), fill=color)


def seats(v, T, out):
    """Two identical seats with very different price tags, big question on top, Pip reacting on the right."""
    from tools.explainer.render import _seat
    from tools.explainer import pip
    img = gradient(W, H, T["bg"])
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse((560, 260, 1000, 700), fill=T["g"] + (110,)); gd.ellipse((60, 260, 500, 700), fill=T["y"] + (70,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(img)
    for i, cx in enumerate((270, 720)):
        _seat(d, T, cx, 712, 0.68, 1.0, "dim")
        c = T[v.get("colors", ["y", "g"])[i]]
        f = F(104, "Black"); tw = f.getlength(v["prices"][i])
        ty = 335; x0, x1 = cx - tw / 2 - 40, cx + tw / 2 + 40
        d.line((cx, ty + 50, cx, 420), fill=T["dim"] + (255,), width=5)
        d.rounded_rectangle((x0 + 8, ty - 58 + 10, x1 + 8, ty + 58 + 10), 30, fill=(0, 0, 0, 120))
        d.rounded_rectangle((x0, ty - 58, x1, ty + 58), 28, fill=c + (255,))
        d.text((cx + 8, ty), v["prices"][i], font=f, fill=(10, 18, 34, 255), anchor="mm")
    y = 36
    for word, c in v["words"]:
        size = 128 if len(v["words"]) == 1 else 100; f = F(size, "Black")
        while f.getlength(word) > 880 and size > 40:
            size -= 4; f = F(size, "Black")
        d.text((40, y), word, font=f, fill=T[c] + (255,), anchor="lt", stroke_width=7, stroke_fill=(5, 10, 20, 255))
        y += size + 6
    p = pip.draw_pose(v.get("pip", "surprised"), 0.6, 0.3, -1)
    p = p.resize((int(p.width * 600 / p.height), 600), Image.LANCZOS)
    img.alpha_composite(p, (W - p.width + 30, H - p.height + 60))
    img.convert("RGB").save(out, quality=92)


def popcorn(v, T, out):
    """Big glowing popcorn bucket with a price tag, a small grey torn ticket, words on the right, Tag at bottom right."""
    from tools.explainer import anim
    from tools.explainer.mascot import draw_tag
    img = gradient(W, H, v.get("bg", T["bg"]))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((20, 120, 640, 740), fill=(255, 200, 80, 110))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    base = Image.new("RGB", (W, H)); base.paste(img.convert("RGB"))
    d = ImageDraw.Draw(base, "RGBA")
    anim.bucket(d, 320, 700, 440)
    # small grey ticket (de-emphasised), tilted
    tk = Image.new("RGBA", (230, 110), (0, 0, 0, 0)); td = ImageDraw.Draw(tk)
    td.rounded_rectangle((0, 0, 229, 109), 14, fill=(120, 135, 150, 255))
    td.line((160, 8, 160, 102), fill=(70, 80, 95, 255), width=4)
    td.text((80, 55), "TICKET", font=F(34, "Black"), fill=(60, 70, 85, 255), anchor="mm")
    tk = tk.rotate(-14, expand=True, resample=Image.BICUBIC)
    base.paste(tk, (455, 585), tk)
    # price tag on the bucket
    tag = v.get("tag_text", "19¢")
    f = F(110, "Black"); tw = f.getlength(tag)
    x0, y0 = 120, 330
    d.rounded_rectangle((x0 + 8, y0 + 10, x0 + tw + 68, y0 + 150), 26, fill=(0, 0, 0, 120))
    d.rounded_rectangle((x0, y0, x0 + tw + 60, y0 + 140), 26, fill=T[v.get("tag_color", "y")] + (255,))
    d.text((x0 + 30 + tw / 2, y0 + 72), tag, font=f, fill=(10, 18, 34, 255), anchor="mm")
    if v.get("tag_label"):
        d.text((x0 + 30 + tw / 2, y0 - 26), v["tag_label"], font=F(38, "Black"), fill=(255, 255, 255, 255), anchor="mm",
               stroke_width=5, stroke_fill=(5, 10, 20, 255))
    y = 70
    for word, c in v["words"]:
        size = 118; f = F(size, "Black")
        while f.getlength(word) > 600 and size > 40:
            size -= 4; f = F(size, "Black")
        d.text((1240, y), word, font=f, fill=T[c] + (255,), anchor="rt", stroke_width=7, stroke_fill=(5, 10, 20, 255))
        y += size + 8
    if v.get("small"):
        f = F(42, "Black"); tw = f.getlength(v["small"])
        pill = T[v.get("pill", "r")]; ink = (10, 10, 10, 255) if v.get("pill") == "y" else (255, 255, 255, 255)
        d.rounded_rectangle((1240 - tw - 40, y + 16, 1240, y + 88), 14, fill=pill + (255,))
        d.text((1240 - tw / 2 - 20, y + 52), v["small"], font=f, fill=ink, anchor="mm")
    t = draw_tag(v.get("tag_expr", "surprised"), 0.6, 0.0, 0.3, (-0.5, 0), -1)
    t = t.crop(t.getbbox())
    t = t.resize((int(t.width * 300 / t.height), 300), Image.LANCZOS)
    base.paste(t, (725 - t.width // 2, H - t.height + 30), t)
    base.save(out, quality=92)


def radar(v, T, out):
    """Radar scope with two blips on a collision line, big question on the right, Pip reacting."""
    from tools.explainer import pip
    from tools.explainer.anim_avi import plane_top, dashed, GRN, OR, RD
    img = gradient(W, H, T["bg"]).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy, R = 330, 380, 300
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((cx - R - 60, cy - R - 60, cx + R + 60, cy + R + 60), fill=GRN + (70,))
    img.paste(glow.filter(ImageFilter.GaussianBlur(60)), (0, 0), glow.filter(ImageFilter.GaussianBlur(60)))
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(6, 20, 14, 255), outline=GRN + (200,), width=6)
    for k in (1, 2, 3):
        r = R * k / 4
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GRN + (60,), width=3)
    import math
    sw = -0.6
    for k in range(30):
        a1 = sw - k * 0.03
        d.polygon([(cx, cy), (cx + math.cos(a1) * R, cy + math.sin(a1) * R), (cx + math.cos(a1 - 0.03) * R, cy + math.sin(a1 - 0.03) * R)], fill=GRN + (int(70 * (1 - k / 30)),))
    for bx, by in ((cx - 150, cy + 120), (cx + 160, cy - 170), (cx - 60, cy - 200), (cx + 120, cy + 180), (cx - 220, cy - 40)):
        d.ellipse((bx - 7, by - 7, bx + 7, by + 7), fill=GRN + (230,))
    p1, p2 = (cx - 175, cy + 40), (cx + 175, cy + 40)
    dashed(d, (p1[0] + 60, p1[1]), (p2[0] - 60, p2[1]), RD, 1.0, 9, 24, 12)
    for (px, py), hd in ((p1, 0), (p2, math.pi)):  # dark halo so the planes read at phone size
        d.ellipse((px - 70, py - 70, px + 70, py + 70), fill=(6, 20, 14, 200))
        plane_top(d, px, py, hd, 84, OR)
    d.text((cx, cy - 90), "?", font=F(200, "Black"), fill=RD + (255,), anchor="mm", stroke_width=10, stroke_fill=(5, 10, 20, 255))
    y = 70
    for word, c in v["words"]:
        size = 118; f = F(size, "Black")
        while f.getlength(word) > 560 and size > 40:
            size -= 4; f = F(size, "Black")
        d.text((1240, y), word, font=f, fill=T[c] + (255,), anchor="rt", stroke_width=7, stroke_fill=(5, 10, 20, 255))
        y += size + 8
    if v.get("small"):
        f = F(42, "Black"); tw = f.getlength(v["small"])
        d.rounded_rectangle((1240 - tw - 40, y + 16, 1240, y + 88), 14, fill=T[v.get("pill", "g")] + (255,))
        d.text((1240 - tw / 2 - 20, y + 52), v["small"], font=f, fill=(10, 10, 10, 255), anchor="mm")
    p = pip.draw_pose(v.get("pip", "surprised"), 0.6, 0.3, -1)
    p = p.crop(p.getbbox())
    p = p.resize((int(p.width * 300 / p.height), 300), Image.LANCZOS)
    img.paste(p, (v.get("pip_x", 620) - p.width // 2, H - p.height + 20), p)
    img.save(out, quality=92)


def _words(d, v, T, y=70, maxw=600):
    for word, c in v["words"]:
        size = 118; f = F(size, "Black")
        while f.getlength(word) > maxw and size > 40:
            size -= 4; f = F(size, "Black")
        d.text((1240, y), word, font=f, fill=T[c] + (255,), anchor="rt", stroke_width=7, stroke_fill=(5, 10, 20, 255))
        y += size + 8
    if v.get("small"):
        f = F(42, "Black"); tw = f.getlength(v["small"])
        pill = T[v.get("pill", "r")]; ink = (10, 10, 10, 255) if v.get("pill") == "y" else (255, 255, 255, 255)
        d.rounded_rectangle((1240 - tw - 40, y + 16, 1240, y + 88), 14, fill=pill + (255,))
        d.text((1240 - tw / 2 - 20, y + 52), v["small"], font=f, fill=ink, anchor="mm")


def _glow(img, box, rgb, a=110, blur=90):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse(box, fill=rgb + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))


def pump(v, T, out):
    """Big gas pump whose display jumps from an old (struck) price to a new red one; Tag reacting."""
    from tools.explainer.mascot import draw_tag
    img = gradient(W, H, T["bg"]); _glow(img, (0, 80, 700, 760), (230, 70, 60), 90)
    d = ImageDraw.Draw(img, "RGBA")
    x, y, w, h = 70, 120, 420, 640
    d.rounded_rectangle((x, y, x + w, y + h), 36, fill=(48, 58, 78, 255), outline=(110, 124, 150, 255), width=6)
    d.rounded_rectangle((x + 40, y - 40, x + w - 40, y + 14), 18, fill=T["y"] + (255,))
    disp = (x + 30, y + 50, x + w - 30, y + 300)
    d.rounded_rectangle(disp, 22, fill=(8, 12, 10, 255), outline=(80, 94, 110, 255), width=4)
    old = v.get("old", "$2.98"); new = v.get("new", "$4.56")
    f = F(70, "Black"); cx = (disp[0] + disp[2]) / 2
    d.text((cx, disp[1] + 50), old, font=f, fill=(150, 160, 170, 255), anchor="mm")
    ow = f.getlength(old)
    d.line((cx - ow / 2 - 10, disp[1] + 58, cx + ow / 2 + 10, disp[1] + 42), fill=(230, 70, 60, 255), width=9)
    size = 130
    while F(size, "Black").getlength(new) > disp[2] - disp[0] - 40:
        size -= 4
    d.text((cx, disp[1] + 165), new, font=F(size, "Black"), fill=(255, 80, 64, 255), anchor="mm")
    # hose + nozzle
    hx = x + w
    d.line((hx, y + 200, hx + 70, y + 240, hx + 80, y + 520, hx + 40, y + 600), fill=(20, 24, 32, 255), width=18, joint="curve")
    # up arrow
    ax, ay = 560, 250
    d.polygon([(ax, ay - 110), (ax + 70, ay - 10), (ax + 28, ay - 10), (ax + 28, ay + 120), (ax - 28, ay + 120), (ax - 28, ay - 10), (ax - 70, ay - 10)],
              fill=(255, 80, 64, 255), outline=(5, 10, 20, 255), width=5)
    _words(d, v, T, maxw=560)
    t = draw_tag(v.get("tag_expr", "surprised"), 0.6, 0.0, 0.3, (-0.5, 0), -1)
    t = t.crop(t.getbbox()); t = t.resize((int(t.width * 300 / t.height), 300), Image.LANCZOS)
    img.alpha_composite(t, (v.get("tag_x", 590) - t.width // 2, H - t.height + 30))
    img.convert("RGB").save(out, quality=92)


def fare(v, T, out):
    """Boarding pass with the old fare struck and the new one in red, fuel gauge in the red, Pip worried."""
    import math
    from tools.explainer import pip
    img = gradient(W, H, T["bg"]); _glow(img, (0, 80, 720, 760), (240, 150, 40), 90)
    bp = Image.new("RGBA", (600, 300), (0, 0, 0, 0)); b = ImageDraw.Draw(bp)
    b.rounded_rectangle((0, 0, 599, 299), 30, fill=(245, 245, 240, 255))
    b.rectangle((0, 0, 599, 70), fill=T["g"] + (255,)); b.rounded_rectangle((0, 0, 599, 70), 30, fill=T["g"] + (255,))
    b.text((30, 36), "BOARDING PASS", font=F(36, "Black"), fill=(10, 20, 30, 255), anchor="lm")
    b.line((430, 90, 430, 290), fill=(150, 150, 150, 255), width=4)
    old = v.get("old", "$180"); new = v.get("new", "$220")
    f = F(70, "Black"); b.text((40, 135), old, font=f, fill=(140, 145, 150, 255), anchor="lm")
    ow = f.getlength(old); b.line((30, 145, 50 + ow, 122), fill=(220, 50, 40, 255), width=9)
    b.text((40, 235), new, font=F(110, "Black"), fill=(220, 50, 40, 255), anchor="lm")
    from tools.explainer.anim_avi import plane_top
    plane_top(b, 515, 185, -math.pi / 2, 90, (10, 20, 30))
    bp = bp.rotate(7, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", bp.size, (0, 0, 0, 0)); sh.putalpha(bp.getchannel("A").point(lambda a: a * 0.6))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (50, 120)); img.alpha_composite(bp, (30, 95))
    d = ImageDraw.Draw(img, "RGBA")
    # fuel gauge
    gx, gy, r = 230, 610, 150
    d.pieslice((gx - r, gy - r, gx + r, gy + r), 180, 360, fill=(20, 26, 38, 255), outline=(200, 206, 216, 255), width=6)
    d.pieslice((gx - r + 12, gy - r + 12, gx + r - 12, gy + r - 12), 315, 360, fill=(230, 60, 50, 255))
    d.pieslice((gx - r + 40, gy - r + 40, gx + r - 40, gy + r - 40), 180, 360, fill=(20, 26, 38, 255))
    a = math.radians(20)
    d.line((gx, gy, gx + math.cos(a) * (r - 24), gy - math.sin(a) * (r - 24)), fill=(255, 220, 60, 255), width=10)
    d.ellipse((gx - 16, gy - 16, gx + 16, gy + 16), fill=(255, 220, 60, 255))
    d.text((gx, gy + 40), "JET FUEL", font=F(34, "Black"), fill=(255, 255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(5, 10, 20, 255))
    _words(d, v, T, maxw=560)
    p = pip.draw_pose(v.get("pip", "worried"), 0.6, 0.3, -1)
    p = p.crop(p.getbbox()); p = p.resize((int(p.width * 300 / p.height), 300), Image.LANCZOS)
    img.alpha_composite(p, (v.get("pip_x", 640) - p.width // 2, H - p.height + 20))
    img.convert("RGB").save(out, quality=92)


def stairs(v, T, out):
    """Price staircase: green steps climbing left to right, a cart + price tag on top, a dashed 'back down?' arrow struck out."""
    from tools.explainer.mascot import draw_tag
    img = gradient(W, H, T["bg"]); _glow(img, (0, 120, 760, 820), T["g"], 80)
    d = ImageDraw.Draw(img, "RGBA")
    n, x0, sw, yb = 6, 40, 100, 690
    for i in range(n):
        top = yb - 90 - i * 78
        col = tuple(int(a + (b - a) * (0.35 + 0.65 * i / (n - 1))) for a, b in zip((20, 60, 50), T["g"]))
        d.rectangle((x0 + i * sw, top, x0 + (i + 1) * sw, yb + 40), fill=col + (255,))
        d.line((x0 + i * sw, top, x0 + (i + 1) * sw, top), fill=(240, 244, 248, 255), width=6)
    # cart and tag on the top step
    cart(d, x0 + (n - 1) * sw + 4, yb - 90 - (n - 1) * 78 - 92, 90, (240, 244, 248, 255))
    tag = Image.new("RGBA", (330, 170), (0, 0, 0, 0)); g = ImageDraw.Draw(tag)
    g.polygon([(0, 85), (60, 6), (324, 6), (324, 164), (60, 164)], fill=(255, 214, 92, 255), outline=(5, 10, 20, 255))
    g.ellipse((30, 70, 60, 100), fill=(10, 14, 24, 255))
    g.text((195, 88), v.get("new", "$131"), font=F(100, "Black"), fill=(10, 14, 24, 255), anchor="mm")
    tag = tag.rotate(12, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(tag, (v.get("tag_px", 250), 24))
    # old price at the bottom step
    d.text((x0 + sw / 2, yb - 40), v.get("old", "$100"), font=F(44, "Black"), fill=(10, 14, 24, 255), anchor="mm")
    # dashed arrow 'back down?' struck out
    p0, p1 = (520, 230), (120, 500)
    L = ((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2) ** 0.5
    for k in range(0, int(L), 34):
        a, b = k / L, min(1, (k + 20) / L)
        d.line((p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a, p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b),
               fill=T["y"] + (255,), width=10)
    d.polygon([(p1[0] - 10, p1[1] + 20), (p1[0] + 40, p1[1] - 40), (p1[0] + 58, p1[1] + 6)], fill=T["y"] + (255,))
    cx, cy = 300, 380
    d.line((cx - 80, cy - 80, cx + 80, cy + 80), fill=(235, 60, 50, 255), width=22)
    d.line((cx - 80, cy + 80, cx + 80, cy - 80), fill=(235, 60, 50, 255), width=22)
    _words(d, v, T, maxw=560)
    t = draw_tag(v.get("tag_expr", "shrug"), 0.6, 0.0, 0.3, (-0.5, 0), -1)
    t = t.crop(t.getbbox()); t = t.resize((int(t.width * 280 / t.height), 280), Image.LANCZOS)
    img.alpha_composite(t, (v.get("tag_x", 600) - t.width // 2, H - t.height + 30))
    img.convert("RGB").save(out, quality=92)


def gate(v, T, out):
    """Two identical sandwiches split by a security arch: cheap green tag before, big red tag after; Pip staring."""
    from tools.explainer import pip
    from tools.explainer.anim_airport import sandwich
    img = gradient(W, H, T["bg"]); _glow(img, (300, 60, 760, 700), (230, 70, 60), 90); _glow(img, (-120, 160, 360, 700), (80, 200, 140), 70)
    d = ImageDraw.Draw(img, "RGBA")
    base = 560
    d.rectangle((0, base, 760, H), fill=(52, 60, 78, 255))
    # arch
    ax = 300
    d.rounded_rectangle((ax - 60, 250, ax - 30, base), 8, fill=(160, 170, 190, 255))
    d.rounded_rectangle((ax + 30, 250, ax + 60, base), 8, fill=(160, 170, 190, 255))
    d.rounded_rectangle((ax - 60, 220, ax + 60, 260), 10, fill=(120, 130, 150, 255))
    d.text((ax, 196), "SECURITY", font=F(30, "Black"), fill=(240, 244, 248, 255), anchor="mm", stroke_width=4, stroke_fill=(5, 10, 20, 255))
    sandwich(d, 120, base - 10, 150)
    sandwich(d, 520, base - 10, 210)

    def ptag(x, y, w, label, col, ink, ang):
        h = w * 0.5
        lay = Image.new("RGBA", (int(w * 1.3), int(w * 1.3)), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
        ox, oy = lay.width / 2 - w / 2, lay.height / 2 - h / 2
        g.polygon([(ox, oy + h / 2), (ox + h * 0.4, oy), (ox + w, oy), (ox + w, oy + h), (ox + h * 0.4, oy + h)], fill=col + (255,), outline=(5, 10, 20, 255))
        g.ellipse((ox + h * 0.18, oy + h * 0.4, ox + h * 0.38, oy + h * 0.6), fill=(10, 14, 24, 255))
        size = int(h * 0.62)
        while F(size, "Black").getlength(label) > w - h * 0.55 and size > 20:
            size -= 4
        g.text((ox + w * 0.58, oy + h / 2), label, font=F(size, "Black"), fill=ink, anchor="mm")
        lay = lay.rotate(ang, resample=Image.BICUBIC)
        img.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))
    ptag(130, 330, 200, v.get("old", "$8"), (110, 230, 160), (10, 14, 24, 255), 6)
    ptag(500, 250, 300, v.get("new", "$14"), (240, 70, 60), (255, 255, 255, 255), -8)
    _words(d, v, T, maxw=520)
    p = pip.draw_pose(v.get("pip", "surprised"), 0.6, 0.3, -1)
    p = p.crop(p.getbbox()); p = p.resize((int(p.width * 260 / p.height), 260), Image.LANCZOS)
    img.alpha_composite(p, (v.get("pip_x", 690) - p.width // 2, H - p.height + 20))
    img.convert("RGB").save(out, quality=92)


def maze(v, T, out):
    """A suitcase on a maze of conveyor belts; the green branch reaches the plane, a red branch heads the wrong way; Pip pointing."""
    from tools.explainer import pip
    from tools.explainer.anim_bag import suitcase, tag_card
    from tools.explainer.anim_avi import plane_top
    img = gradient(W, H, T["bg"]); _glow(img, (120, 80, 700, 660), (79, 195, 247), 70); _glow(img, (340, 420, 760, 760), (230, 70, 60), 90)
    d = ImageDraw.Draw(img, "RGBA")
    belt = (70, 80, 104, 255)
    for seg in [((40, 470), (330, 470)), ((330, 470), (330, 190)), ((330, 190), (480, 190)), ((330, 470), (560, 470)), ((560, 470), (560, 690))]:
        d.line(seg, fill=belt, width=46)
    for x, y in [(330, 470), (330, 190), (560, 470)]:
        d.ellipse((x - 23, y - 23, x + 23, y + 23), fill=belt)
    d.line(((330, 190), (480, 190)), fill=(110, 230, 160, 200), width=10)
    d.line(((330, 470), (560, 470), (560, 690)), fill=(240, 70, 60, 230), width=10)
    d.polygon([(536, 650), (584, 650), (560, 700)], fill=(240, 70, 60, 255))
    plane_top(d, 560, 190, 0, 85, (230, 236, 246))
    d.text((560, 380), "?", font=F(130, "Black"), fill=(240, 70, 60, 255), anchor="mm", stroke_width=6, stroke_fill=(5, 10, 20, 255))
    suitcase(d, 170, 470, 170, (70, 140, 220))
    tag_card(d, 280, 300, 170, v.get("code", "ORD"), num=False)
    _words(d, v, T, maxw=500)
    p = pip.draw_pose(v.get("pip", "point"), 0.6, 0.3, -1)
    p = p.crop(p.getbbox()); p = p.resize((int(p.width * 225 / p.height), 225), Image.LANCZOS)
    img.alpha_composite(p, (v.get("pip_x", 1130) - p.width // 2, H - p.height + 20))
    img.convert("RGB").save(out, quality=92)


def landlord(v, T, out):
    """A giant burger sitting on top of a restaurant on a glowing land plot; coins stream to a RENT tag; Tag surprised."""
    from tools.explainer.mascot import draw_tag
    from tools.explainer.anim_burger import restaurant, burger, coin
    img = gradient(W, H, T["bg"]); _glow(img, (40, 200, 640, 760), (255, 206, 84), 80); _glow(img, (300, 0, 760, 360), T["g"], 70)
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(20, 640), (560, 640), (620, 720), (-40, 720)], fill=(70, 120, 60, 255))
    restaurant(d, 270, 650, 380)
    burger(d, 270, 290, 250)
    for i in range(5):
        u = i / 4
        coin(d, 500 + 40 * u, 560 - 300 * u, 22)
    big = Image.new("RGBA", (360, 180), (0, 0, 0, 0)); g = ImageDraw.Draw(big)
    g.polygon([(0, 90), (60, 6), (354, 6), (354, 174), (60, 174)], fill=(255, 214, 92, 255), outline=(5, 10, 20, 255))
    g.ellipse((30, 75, 60, 105), fill=(10, 14, 24, 255))
    g.text((205, 92), v.get("tagtext", "RENT"), font=F(96, "Black"), fill=(10, 14, 24, 255), anchor="mm")
    big = big.rotate(-10, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(big, (v.get("tag_px", 380), 16))
    _words(d, v, T, y=v.get("words_y", 230), maxw=520)
    t = draw_tag(v.get("tag_expr", "surprised"), 0.6, 0.0, 0.3, (-0.5, 0), -1)
    t = t.crop(t.getbbox()); t = t.resize((int(t.width * 240 / t.height), 240), Image.LANCZOS)
    img.alpha_composite(t, (v.get("tag_x", 590) - t.width // 2, H - t.height + 30))
    img.convert("RGB").save(out, quality=92)


def make(v, T, out):
    if v.get("layout") == "illo":
        from tools.explainer.anim_illo import thumb
        return thumb(v, out)
    if v.get("layout") == "story":
        from tools.explainer.anim_story import thumb
        return thumb(v, out)
    if v.get("layout") == "landlord":
        return landlord(v, T, out)
    if v.get("layout") == "maze":
        return maze(v, T, out)
    if v.get("layout") == "gate":
        return gate(v, T, out)
    if v.get("layout") == "stairs":
        return stairs(v, T, out)
    if v.get("layout") == "pump":
        return pump(v, T, out)
    if v.get("layout") == "fare":
        return fare(v, T, out)
    if v.get("layout") == "seats":
        return seats(v, T, out)
    if v.get("layout") == "radar":
        return radar(v, T, out)
    if v.get("layout") == "popcorn":
        return popcorn(v, T, out)
    img = gradient(W, H, v.get("bg", T["bg"]))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((60, 120, 700, 700), fill=T["g"] + (90,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(img)
    # membership card, tilted
    card = Image.new("RGBA", (560, 350), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, 559, 349), 34, fill=T["g"] + (255,))
    cd.rounded_rectangle((430, 40, 520, 105), 12, fill=(255, 215, 120, 255))
    cd.text((40, 175), v["big"], font=F(170, "Black"), fill=(10, 20, 30, 255), anchor="lm")
    cd.text((40, 300), v["card_label"], font=F(40, "Black"), fill=(10, 20, 30, 220), anchor="lm")
    card = card.rotate(8, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.putalpha(card.getchannel("A").point(lambda a: a * 0.6))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (70, 200))
    img.alpha_composite(card, (50, 170))
    # small grey cart = "the groceries" (de-emphasised)
    cart(d, 380, 590, 100, (120, 135, 150, 255))
    if v.get("tag_expr", "surprised"):
        from tools.explainer.mascot import draw_tag
        tg = draw_tag(v.get("tag_expr", "surprised"), 0.6, 0.0, 0.3, (-0.5, 0), -1)
        tg = tg.crop(tg.getbbox()); tg = tg.resize((int(tg.width * 300 / tg.height), 300), Image.LANCZOS)
        img.alpha_composite(tg, (590 - tg.width // 2, H - tg.height + 30))
    # words on the right
    y = 150
    for word, c in v["words"]:
        size = 120
        f = F(size, "Black")
        while f.getlength(word) > 560 and size > 40:
            size -= 4; f = F(size, "Black")
        d.text((1230, y), word, font=f, fill=T[c] + (255,), anchor="rm", stroke_width=6, stroke_fill=(5, 10, 20, 255))
        y += size + 10
    if v.get("small"):
        f = F(40, "Black"); tw = f.getlength(v["small"])
        pill = T[v.get("pill", "r")]; ink = (10, 10, 10, 255) if v.get("pill") == "y" else (255, 255, 255, 255)
        d.rounded_rectangle((1230 - tw - 40, y + 20, 1230, y + 90), 14, fill=pill + (255,))
        d.text((1230 - tw / 2 - 20, y + 55), v["small"], font=f, fill=ink, anchor="mm")
    img.convert("RGB").save(out, quality=92)


def main():
    proj = Path(sys.argv[1]).resolve()
    spec = json.loads((proj / "edit.json").read_text())
    T = THEMES[spec["theme"]]
    (proj / "build").mkdir(exist_ok=True)
    for i, v in enumerate(spec["thumbnail"]["variants"]):
        out = proj / "build" / f"thumbnail_{chr(65 + i)}.jpg"
        make(v, T, out); print(out)


if __name__ == "__main__":
    main()

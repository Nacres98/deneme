"""Boxhead Buddy art: our own blocky hero (orange hoodie, cube head) + Grump the frog, sets, props, emotes.
Original designs (not Roblox's Noob or Minecraft's Steve). Everything is drawn in code at 1080x1920."""
import math
from PIL import Image, ImageDraw, ImageFont

INK = (30, 24, 40)
SKIN = (250, 236, 214); HOOD = (255, 128, 40); PANTS = (40, 56, 110); SHOE = (240, 240, 245); FROG = (120, 196, 90)
from tools.explainer.render import F as _F


def F(size):
    return _F(int(size), "Black")


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def box(d, x, y, w, h, dep, c, r=10, ow=4):
    """Front face + top + right side: the pseudo-3D block every part is built from."""
    d.polygon([(x, y), (x + dep, y - dep * 0.6), (x + w + dep, y - dep * 0.6), (x + w, y)], fill=shade(c, 1.15), outline=INK, width=ow)
    d.polygon([(x + w, y), (x + w + dep, y - dep * 0.6), (x + w + dep, y + h - dep * 0.6), (x + w, y + h)], fill=shade(c, 0.75), outline=INK, width=ow)
    d.rounded_rectangle((x, y, x + w, y + h), r, fill=c, outline=INK, width=ow)


def limb(d, sx, sy, ang, L, wd, c, hand=None, ow=4):
    """Arm from shoulder (sx, sy); ang 0 = hanging down, 90 = straight out to the side it is on (sign of wd), 180 = up."""
    a = math.radians(ang); side = 1 if wd > 0 else -1; wd = abs(wd)
    ux, uy = side * math.sin(a), math.cos(a)          # along the arm
    px, py = -uy, ux                                    # across
    def quad(t0, t1, col):
        pts = [(sx + ux * t0 * L + px * s * wd / 2, sy + uy * t0 * L + py * s * wd / 2) for s in (-1, 1)]
        pts += [(sx + ux * t1 * L + px * s * wd / 2, sy + uy * t1 * L + py * s * wd / 2) for s in (1, -1)]
        d.polygon(pts, fill=col, outline=INK, width=ow)
    quad(0, 0.74, c)
    quad(0.74, 1.0, hand or SKIN)
    return sx + ux * L * 0.92, sy + uy * L * 0.92      # hand point


def face(d, cx, cy, s, expr, look=(0, 0), blink=False):
    ex = 34 * s; ey = cy - 6 * s; er = 17 * s; lx, ly = look[0] * 6 * s, look[1] * 5 * s
    for sx in (-1, 1):
        x = cx + sx * ex
        if expr in ("sleepy", "content") or blink:
            if expr == "content":
                d.arc((x - er, ey - er * 0.6, x + er, ey + er), 200, 340, fill=INK, width=int(6 * s))
            else:
                d.line((x - er, ey, x + er, ey), fill=INK, width=int(6 * s))
        else:
            rr = er * (1.4 if expr == "shock" else 1)
            d.ellipse((x - rr, ey - rr * 1.15, x + rr, ey + rr * 1.15), fill="white", outline=INK, width=int(4 * s))
            p = (6 if expr == "shock" else 8) * s
            d.ellipse((x - p + lx, ey - p + 3 * s + ly, x + p + lx, ey + p + 3 * s + ly), fill=INK)
        tilt = {"angry": -1, "smug": 0.4, "worried": 1, "sad": 1}.get(expr, 0) * sx
        by = ey - er * (1.9 if expr == "shock" else 1.6)
        d.line((x - er, by - tilt * 8 * s, x + er, by + tilt * 8 * s), fill=INK, width=int(7 * s))
    my = cy + 40 * s
    if expr in ("happy", "content"):
        d.chord((cx - 26 * s, my - 26 * s, cx + 26 * s, my + 16 * s), 0, 180, fill=(120, 40, 50), outline=INK, width=int(5 * s))
    elif expr == "shock":
        d.ellipse((cx - 14 * s, my - 12 * s, cx + 14 * s, my + 22 * s), fill=(120, 40, 50), outline=INK, width=int(4 * s))
    elif expr == "smug":
        d.arc((cx - 10 * s, my - 18 * s, cx + 34 * s, my + 8 * s), 20, 140, fill=INK, width=int(6 * s))
    elif expr in ("angry", "sad"):
        d.arc((cx - 22 * s, my, cx + 22 * s, my + 26 * s), 200, 340, fill=INK, width=int(6 * s))
    elif expr == "worried":
        d.line((cx - 18 * s, my + 6 * s, cx + 18 * s, my), fill=INK, width=int(6 * s))
    elif expr == "eat":
        d.ellipse((cx - 18 * s, my - 12 * s, cx + 18 * s, my + 16 * s), fill=(120, 40, 50), outline=INK, width=int(4 * s))
    else:
        d.line((cx - 14 * s, my + 4 * s, cx + 14 * s, my + 4 * s), fill=INK, width=int(6 * s))


def buddy(img, x, base, s=1.0, expr="happy", al=0, ar=0, look=(0, 0), blink=False, hop=0, legs=True, hold=None, t=0.0):
    """Boxhead Buddy standing on `base` (pixels). Returns the right hand point (for held items)."""
    d = ImageDraw.Draw(img); dep = 26 * s; base -= hop
    if legs:
        box(d, x - 62 * s, base - 150 * s, 58 * s, 150 * s, dep, PANTS, 8)
        box(d, x + 4 * s, base - 150 * s, 58 * s, 150 * s, dep, PANTS, 8)
        box(d, x - 66 * s, base - 30 * s, 64 * s, 30 * s, dep * 0.6, SHOE, 8)
        box(d, x + 2 * s, base - 30 * s, 64 * s, 30 * s, dep * 0.6, SHOE, 8)
    ty = base - 330 * s
    box(d, x - 80 * s, ty, 160 * s, 185 * s, dep, HOOD, 14)
    d.rounded_rectangle((x - 48 * s, base - 225 * s, x + 48 * s, base - 175 * s), 10, outline=INK, width=int(4 * s), fill=shade(HOOD, 0.9))
    for sx in (-1, 1):
        d.line((x + sx * 22 * s, ty + 4, x + sx * 26 * s, ty + 60 * s), fill=SHOE, width=int(6 * s))
    hl = limb(d, x - 86 * s, ty + 26 * s, al, 190 * s, -56 * s, HOOD)
    hr = limb(d, x + 86 * s, ty + 26 * s, ar, 190 * s, 56 * s, HOOD)
    hx, hy = x - 92 * s, base - 520 * s
    d.rounded_rectangle((hx - 14 * s, hy + 18 * s, hx + 198 * s, hy + 200 * s), 30, fill=shade(HOOD, 0.85), outline=INK, width=int(4 * s))
    box(d, hx, hy, 184 * s, 184 * s, dep * 1.1, SKIN, 26)
    face(d, x, hy + 92 * s, s, expr, look, blink)
    if hold:
        item(img, hold[0], hr[0], hr[1], s, **hold[1])
    return {"hand_r": hr, "hand_l": hl, "head": (x, hy + 92 * s), "top": hy}


def frog(img, x, base, s=1.0, expr="grump", look=(0, 0), hop=0, mouth=0.0):
    d = ImageDraw.Draw(img); base -= hop
    box(d, x - 70 * s, base - 110 * s, 140 * s, 110 * s, 24 * s, FROG, 20)
    for sx in (-1, 1):
        ex = x + sx * 42 * s
        box(d, ex - 26 * s, base - 160 * s, 52 * s, 52 * s, 14 * s, FROG, 12)
        d.ellipse((ex - 16 * s, base - 150 * s, ex + 16 * s, base - 118 * s), fill="white", outline=INK, width=4)
        p = 7 * s
        d.ellipse((ex - p + look[0] * 5 * s, base - 134 * s - p + look[1] * 4 * s, ex + p + look[0] * 5 * s, base - 134 * s + p + look[1] * 4 * s), fill=INK)
        if expr == "grump":  # heavy lids
            d.rectangle((ex - 17 * s, base - 152 * s, ex + 17 * s, base - 136 * s), fill=FROG, outline=None)
            d.line((ex - 17 * s, base - 136 * s, ex + 17 * s, base - 136 * s), fill=INK, width=int(5 * s))
    if mouth > 0.05:
        d.ellipse((x - 44 * s, base - 70 * s - 22 * s * mouth, x + 44 * s, base - 50 * s + 22 * s * mouth), fill=(120, 40, 50), outline=INK, width=4)
    else:
        d.line((x - 40 * s, base - 50 * s, x + 40 * s, base - 56 * s), fill=INK, width=int(6 * s))
    return {"top": base - 160 * s, "head": (x, base - 100 * s)}


SCOOP = {"vanilla": (250, 240, 210), "straw": (250, 160, 180), "choc": (120, 70, 50), "mint": (160, 230, 200), "gold": (255, 205, 60)}


def item(img, kind, x, y, s=1.0, **kw):
    d = ImageDraw.Draw(img); k = s * kw.get("k", 1.0)
    if kind == "cone":   # (x, y) = the grip point; cone points down
        gold = kw.get("gold", False); cc = (240, 190, 70) if gold else (220, 160, 90)
        d.polygon([(x - 34 * k, y - 50 * k), (x + 34 * k, y - 50 * k), (x, y + 70 * k)], fill=cc, outline=INK)
        for i in range(-2, 3):
            d.line((x + i * 14 * k - 14 * k, y - 50 * k, x + i * 7 * k, y + 20 * k), fill=shade(cc, 0.8), width=int(3 * k))
        sy = y - 50 * k
        for j, fl in enumerate(kw.get("scoops", ["vanilla"])):
            r = 40 * k * kw.get("scoop_k", 1.0)
            d.ellipse((x - r, sy - r * 1.6, x + r, sy + r * 0.3), fill=SCOOP[fl], outline=INK, width=int(4 * k))
            sy -= r * 1.3
        if kw.get("cherry"):
            d.ellipse((x - 12 * k, sy - 22 * k, x + 12 * k, sy + 2 * k), fill=(220, 30, 50), outline=INK, width=3)
        if gold:
            for i in range(7):
                gx = x + math.sin(i * 2.4) * 30 * k; gy = y - 70 * k - (i % 4) * 30 * k
                d.polygon([(gx, gy - 6 * k), (gx + 5 * k, gy), (gx, gy + 6 * k), (gx - 5 * k, gy)], fill=(255, 240, 150), outline=INK)
        return sy
    if kind == "scoop":
        r = 40 * k; fl = kw.get("flavor", "vanilla")
        d.ellipse((x - r, y - r * 1.1, x + r, y + r * 0.6), fill=SCOOP[fl], outline=INK, width=int(4 * k))
    if kind == "splat":
        fl = kw.get("flavor", "vanilla")
        d.ellipse((x - 60 * k, y - 16 * k, x + 60 * k, y + 16 * k), fill=SCOOP[fl], outline=INK, width=int(4 * k))
    if kind == "price":  # small tag
        d.rounded_rectangle((x - 70 * k, y - 34 * k, x + 70 * k, y + 34 * k), 12, fill="white", outline=INK, width=4)
        d.text((x, y), kw.get("text", "$1"), font=F(44 * k), fill=INK, anchor="mm")


def emote(img, kind, x, y, s=1.0, a=1.0):
    if a <= 0:
        return
    d = ImageDraw.Draw(img)
    if kind == "sweat":
        d.polygon([(x, y - 30 * s), (x + 16 * s, y), (x - 16 * s, y)], fill=(120, 190, 255), outline=INK)
        d.ellipse((x - 16 * s, y - 14 * s, x + 16 * s, y + 18 * s), fill=(120, 190, 255), outline=INK, width=3)
    elif kind == "anger":
        for ang in (45, 135, 225, 315):
            r = math.radians(ang)
            d.line((x + math.cos(r) * 8 * s, y + math.sin(r) * 8 * s, x + math.cos(r) * 30 * s, y + math.sin(r) * 30 * s), fill=(230, 40, 50), width=int(9 * s))
    elif kind == "sparkle":
        for i, (dx, dy, r) in enumerate([(0, 0, 26), (60, 40, 16), (-50, 50, 14)]):
            cx, cy = x + dx * s, y + dy * s; rr = r * s * (0.7 + 0.3 * a)
            d.polygon([(cx, cy - rr), (cx + rr * 0.3, cy - rr * 0.3), (cx + rr, cy), (cx + rr * 0.3, cy + rr * 0.3),
                       (cx, cy + rr), (cx - rr * 0.3, cy + rr * 0.3), (cx - rr, cy), (cx - rr * 0.3, cy - rr * 0.3)], fill=(255, 230, 80), outline=INK)
    elif kind in ("!", "?", "!?", "..."):
        f = F(110 * s)
        d.text((x, y), kind, font=f, fill=(255, 214, 64), anchor="mm", stroke_width=int(9 * s), stroke_fill=INK)


def set_room(img, kind="kitchen"):
    W, H = img.size; d = ImageDraw.Draw(img)
    if kind == "outside":
        for y in range(0, int(H * 0.62)):
            c = tuple(int(a + (b - a) * y / (H * 0.62)) for a, b in zip((120, 190, 250), (200, 230, 255)))
            d.line((0, y, W, y), fill=c)
        d.rectangle((0, H * 0.58, W, H), fill=(110, 190, 90))
        for i in range(-1, 12):
            d.rectangle((i * 110, H * 0.47, i * 110 + 80, H * 0.6), fill=(200, 150, 100), outline=INK, width=3)
        d.rectangle((0, H * 0.5, W, H * 0.52), fill=(180, 130, 85), outline=INK, width=3)
        return
    wall = (232, 228, 222) if kind == "kitchen" else (214, 226, 236)
    d.rectangle((0, 0, W, H), fill=wall)
    # window with blinds (left-centre)
    wx0, wy0, wx1, wy1 = W * 0.12, H * 0.22, W * 0.62, H * 0.5
    d.rectangle((wx0, wy0, wx1, wy1), fill=(170, 210, 245), outline=INK, width=6)
    for i in range(14):
        y = wy0 + 10 + i * (wy1 - wy0 - 20) / 14
        d.line((wx0 + 6, y, wx1 - 6, y), fill=(240, 240, 240), width=7)
    d.rectangle((W * 0.7, H * 0.2, W * 0.95, H * 0.34), fill=(250, 250, 250), outline=INK, width=5)  # picture frame
    d.polygon([(W * 0.72, H * 0.33), (W * 0.8, H * 0.25), (W * 0.86, H * 0.3), (W * 0.93, H * 0.24), (W * 0.93, H * 0.33)], fill=(120, 190, 120))
    d.rectangle((0, H * 0.62, W, H), fill=(196, 170, 140))


def table(img, top, h=None):
    W, H = img.size; d = ImageDraw.Draw(img); h = h or (H - top)
    d.polygon([(0, top - 40), (W, top - 40), (W, top), (0, top)], fill=(170, 120, 75), outline=INK)
    d.rectangle((0, top, W, top + h), fill=(150, 100, 60), outline=INK, width=5)
    for i in range(6):  # wood grain
        y = top + 30 + i * 46
        d.arc((-200 + i * 90, y - 20, 700 + i * 90, y + 30), 190, 350, fill=(130, 86, 52), width=4)


def caption_ticks(img, ticks, on, y=290):
    """Capybluh-style price ladder on top: all labels white, the current one green and bigger."""
    d = ImageDraw.Draw(img); W = img.size[0]
    fs = [F(86 if i == on else 60) for i in range(len(ticks))]
    total = sum(f.getlength(t) for f, t in zip(fs, ticks)) + 40 * (len(ticks) - 1)
    x = W / 2 - total / 2
    for i, (t, f) in enumerate(zip(ticks, fs)):
        col = (90, 230, 100) if i == on else ((255, 255, 255) if i < on else (255, 255, 255, 120))
        d.text((x, y), t, font=f, fill=col, anchor="lm", stroke_width=8, stroke_fill=INK)
        x += f.getlength(t) + 40


def caption(img, text, y=380, size=78, col=(255, 255, 255)):
    d = ImageDraw.Draw(img); W = img.size[0]
    while size > 40 and F(size).getlength(text) > W - 120:
        size -= 4
    d.text((W / 2, y), text, font=F(size), fill=col, anchor="mm", stroke_width=9, stroke_fill=INK)

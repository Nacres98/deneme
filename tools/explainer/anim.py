"""Illustrated, animated scene visuals (drawn in code, no footage). Registered into render.VISUALS.

Each visual draws a small animated "window" (a rounded card) so the channel brand and chapter pill stay visible:
    cinema      dark hall from behind the audience, flickering screen and projector beam; buckets glow; coins can stream to the studio
    coinsplit   a $1 coin drops into a popcorn bucket and splits into two labelled pie slices
    tickettear  a ticket tears; one half flies to the STUDIO building, the other stays with the THEATER
    lobby       cinema lobby with a popping popcorn machine; optional question marks, closing doors, counter spotlight
    booth       night street, marquee with chasing bulbs, a queue shuffling to the ticket window
    linechart   a price line drawn over the years, a ticket riding the tip; optional inflation ghost line
Common keys: "at" (anchor words, element times), "tag" (Tag expression), "chip".
"""
import math

import numpy as np
from PIL import Image, ImageDraw

from tools.shorts import style

POP = (255, 232, 160)
POP_S = (232, 196, 110)
RED = (214, 48, 49)
WHITE = (244, 244, 246)
GOLD = (255, 196, 40)
GOLD_D = (196, 136, 20)
INK = (12, 14, 24)
SKIN = [(70, 58, 80), (58, 50, 70), (80, 66, 88), (64, 54, 76)]   # silhouettes (muted, not realistic people)
CLOTH = [(92, 112, 160), (150, 90, 110), (90, 140, 120), (170, 130, 80), (120, 100, 160)]


# ---------------------------------------------------------------- helpers (self-contained: render.py imports this module)
def F(size, weight="ExtraBold"):
    return style.font(int(max(6, size)), italic=False, weight=weight)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def appear(t, start, d=0.5):
    return ease((t - start) / d)


def ET(v, i, default):
    ts = v.get("_t")
    if ts and i < len(ts) and ts[i] is not None:
        return ts[i]
    return default


def c(rgb, a=1.0):
    return tuple(int(x) for x in rgb[:3]) + (int(255 * clamp(a)),)


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def text(d, xy, s, size, fill, weight="ExtraBold", anchor="mm", stroke=0):
    """ImageDraw ignores the alpha of text fills, so translucent text is drawn on a patch and pasted with a scaled mask."""
    a = fill[3] if len(fill) > 3 else 255
    if a <= 0:
        return
    f = F(size, weight)
    if a >= 255:
        d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(5, 8, 16, 255))
        return
    l, t_, r, b = d.textbbox(xy, s, font=f, anchor=anchor, stroke_width=stroke)
    l, t_ = int(math.floor(l)) - 2, int(math.floor(t_)) - 2
    w, h = int(math.ceil(r)) - l + 4, int(math.ceil(b)) - t_ + 4
    if w <= 0 or h <= 0:
        return
    patch = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(patch).text((xy[0] - l, xy[1] - t_), s, font=f, fill=tuple(fill[:3]) + (255,), anchor=anchor,
                               stroke_width=stroke, stroke_fill=(5, 8, 16, 255))
    m = patch.getchannel("A").point(lambda v: v * a // 255)
    d._image.paste(patch.convert("RGB") if d._image.mode == "RGB" else patch, (l, t_), m)


def card(W, H):
    x0 = int(W * 0.052); y0 = 92 if H >= 900 else 40
    return x0, y0, W - x0, H - 175


def paste_card(img, scene, box, a=1.0, border=None):
    x0, y0, x1, y1 = box
    m = Image.new("L", scene.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, scene.width - 1, scene.height - 1), 34, fill=int(255 * a))
    img.paste(scene, (x0, y0), m)
    if border:
        ImageDraw.Draw(img).rounded_rectangle((x0, y0, x1, y1), 34, outline=c(border, 0.55 * a), width=3)


def vgrad(w, h, top, bot):
    y = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top) * (1 - y) + np.array(bot) * y) * np.ones((1, w, 1))
    return Image.fromarray(arr.astype(np.uint8))  # RGB: ImageDraw blends RGBA fills only on RGB images


_GRAD = {}


def bg(w, h, top, bot):
    k = (w, h, top, bot)
    if k not in _GRAD:
        _GRAD[k] = vgrad(w, h, top, bot)
    return _GRAD[k].copy()


def noise1(t, seed=0.0):
    return 0.5 + 0.25 * math.sin(t * 7.3 + seed) + 0.15 * math.sin(t * 13.1 + seed * 2) + 0.1 * math.sin(t * 29.7 + seed * 3)


# ---------------------------------------------------------------- props
def bucket(d, x, base, h, a=1.0, glow=0.0):
    """Striped popcorn bucket standing on `base`."""
    w1, w0 = h * 0.82, h * 0.6
    top = base - h
    if glow > 0:
        for k in range(5, 0, -1):
            g = k * 9
            d.rounded_rectangle((x - w1 / 2 - g, top - h * 0.25 - g, x + w1 / 2 + g, base + g), 30 + g, fill=c(POP, 0.05 * glow * a))
    n = 6
    for i in range(n):
        tl = x - w1 / 2 + w1 * i / n; tr = x - w1 / 2 + w1 * (i + 1) / n
        bl = x - w0 / 2 + w0 * i / n; br = x - w0 / 2 + w0 * (i + 1) / n
        d.polygon([(tl, top), (tr, top), (br, base), (bl, base)], fill=c(RED if i % 2 == 0 else WHITE, a))
    d.line((x - w1 / 2, top, x + w1 / 2, top), fill=c((150, 30, 30), a), width=max(2, int(h * 0.03)))
    rng = np.random.default_rng(int(h))
    for _ in range(16):
        px = x + rng.uniform(-w1 * 0.45, w1 * 0.45); py = top - rng.uniform(0, h * 0.2) * (1 - abs(px - x) / w1)
        r = h * rng.uniform(0.07, 0.11)
        d.ellipse((px - r, py - r, px + r, py + r), fill=c(POP if rng.random() > 0.3 else POP_S, a))


def coin(d, x, y, r, a=1.0, label="$1"):
    d.ellipse((x - r, y - r, x + r, y + r), fill=c(GOLD, a), outline=c(GOLD_D, a), width=max(2, int(r * 0.09)))
    d.ellipse((x - r * 0.78, y - r * 0.78, x + r * 0.78, y + r * 0.78), outline=c(GOLD_D, 0.6 * a), width=max(1, int(r * 0.04)))
    if label and r > 14:
        text(d, (x, y + r * 0.03), label, r * 0.8, c((120, 80, 10), a), "Black")


def person(d, x, y, s, k=0, a=1.0, walk=0.0, back=False):
    """Simple flat silhouette standing on y. walk: phase for leg swing (0 = still)."""
    body = CLOTH[k % len(CLOTH)]; head = SKIN[k % len(SKIN)]
    sw = math.sin(walk) * 14 * s if walk else 0
    bob = abs(math.sin(walk)) * 4 * s if walk else 0
    y -= bob
    d.line((x - 10 * s, y - 60 * s, x - 10 * s - sw, y), fill=c(mix(body, INK, 0.5), a), width=int(13 * s))
    d.line((x + 10 * s, y - 60 * s, x + 10 * s + sw, y), fill=c(mix(body, INK, 0.5), a), width=int(13 * s))
    d.rounded_rectangle((x - 30 * s, y - 150 * s, x + 30 * s, y - 52 * s), int(22 * s), fill=c(body, a))
    d.ellipse((x - 21 * s, y - 196 * s, x + 21 * s, y - 154 * s), fill=c(head, a))
    if not back:
        d.ellipse((x - 9 * s, y - 180 * s, x - 3 * s, y - 174 * s), fill=c((235, 235, 240), a))
        d.ellipse((x + 3 * s, y - 180 * s, x + 9 * s, y - 174 * s), fill=c((235, 235, 240), a))


def building(d, x, base, w, h, label, kind, a=1.0, lit=1.0):
    """kind: 'studio' (film reels on the roof) or 'theater' (marquee)."""
    body = (44, 52, 84) if kind == "studio" else (70, 40, 60)
    d.rectangle((x - w / 2, base - h, x + w / 2, base), fill=c(body, a))
    for i in range(3):
        for j in range(2):
            wx = x - w / 2 + w * (0.18 + i * 0.27); wy = base - h + h * (0.3 + j * 0.28)
            d.rectangle((wx, wy, wx + w * 0.14, wy + h * 0.14), fill=c(mix((30, 30, 40), (255, 220, 140), lit), a))
    if kind == "studio":
        for k, dx in enumerate((-0.18, 0.18)):
            r = w * 0.17; cx = x + w * dx; cy = base - h - r * 0.9
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c((200, 206, 220), a))
            for q in range(5):
                ang = q * 2 * math.pi / 5
                d.ellipse((cx + r * 0.55 * math.cos(ang) - r * 0.2, cy + r * 0.55 * math.sin(ang) - r * 0.2,
                           cx + r * 0.55 * math.cos(ang) + r * 0.2, cy + r * 0.55 * math.sin(ang) + r * 0.2), fill=c(body, a))
    else:
        d.rectangle((x - w * 0.6, base - h - 10, x + w * 0.6, base - h + h * 0.18), fill=c((240, 200, 60), a))
    text(d, (x, base + 34), label, 30, c(WHITE, a), "Black")


def popper(d, x, base, w, h, t, a=1.0, rate=1.0):
    """Glass popcorn machine with kernels bouncing inside."""
    d.rounded_rectangle((x - w / 2, base - h, x + w / 2, base), 14, fill=c((150, 30, 36), a))
    gx0, gy0, gx1, gy1 = x - w / 2 + 12, base - h + 44, x + w / 2 - 12, base - 36
    d.rectangle((gx0, gy0, gx1, gy1), fill=c((255, 236, 180), 0.18 * a), outline=c((255, 240, 200), 0.7 * a), width=3)
    text(d, (x, base - h + 22), "POPCORN", w * 0.15, c(GOLD, a), "Black")
    pile = gy1 - (gy1 - gy0) * 0.28
    rng = np.random.default_rng(5)
    for _ in range(40):  # resting pile
        px = rng.uniform(gx0 + 8, gx1 - 8); py = rng.uniform(pile, gy1 - 6); r = rng.uniform(5, 9)
        d.ellipse((px - r, py - r, px + r, py + r), fill=c(POP if rng.random() > 0.3 else POP_S, a))
    for k in range(int(14 * rate)):  # popping kernels: ballistic arcs on a loop
        ph = (t * 1.3 + k * 0.137) % 1.0
        sx = gx0 + (gx1 - gx0) * ((k * 0.381) % 1.0)
        vx = ((k * 0.73) % 1.0 - 0.5) * (gx1 - gx0) * 0.5
        px = clamp(sx + vx * ph, gx0 + 8, gx1 - 8) if gx1 - gx0 > 16 else sx
        py = pile - (gy1 - gy0) * 0.75 * 4 * ph * (1 - ph)
        r = 7
        d.ellipse((px - r, py - r, px + r, py + r), fill=c(POP, a))
    d.rectangle((x - w * 0.18, gy0 - 4, x + w * 0.18, gy0 + 16), fill=c((90, 90, 100), a))   # kettle


def qmark(d, x, y, size, a, wob):
    text(d, (x, y + math.sin(wob) * 8), "?", size, c(GOLD, a), "Black", stroke=6)


# ---------------------------------------------------------------- scenes
def v_cinema(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.4)
    sc = bg(cw, ch, (20, 14, 34), (6, 5, 12)); s = ImageDraw.Draw(sc, "RGBA")
    lights = v.get("lights", 0.0)
    fl = 0.8 + 0.2 * noise1(t, 1.0)
    on = appear(t, ET(v, 0, 0.15), 0.6)
    sx0, sy0, sx1, sy1 = cw * 0.17, 34, cw * 0.83, ch * 0.5
    hue = (t * 0.07) % 1.0
    scol = mix((90, 140, 220), (240, 160, 90), 0.5 + 0.5 * math.sin(hue * 2 * math.pi))
    for k in range(6, 0, -1):  # light spill around the screen
        g = k * 16
        s.rounded_rectangle((sx0 - g, sy0 - g * 0.6, sx1 + g, sy1 + g), 20 + g, fill=c(scol, 0.035 * on * fl))
    s.rectangle((sx0, sy0, sx1, sy1), fill=c(mix((20, 20, 30), scol, 0.85 * on * fl)))
    for i in range(3):  # soft abstract shapes on the screen (no footage)
        ph = t * 0.4 + i * 2.1
        cx = sx0 + (sx1 - sx0) * (0.3 + 0.4 * (0.5 + 0.5 * math.sin(ph))); cy = sy0 + (sy1 - sy0) * (0.4 + 0.2 * math.cos(ph * 1.3))
        r = (sy1 - sy0) * (0.18 + 0.06 * i)
        s.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c(mix(scol, WHITE, 0.35), 0.25 * on))
    s.polygon([(cw * 0.93, -10), (cw * 0.97, -10), (sx1, sy1), (sx0, sy0 + 40)], fill=c(mix(scol, WHITE, 0.6), 0.10 * on * fl))
    s.polygon([(cw * 0.935, -10), (cw * 0.955, -10), (sx1 - 60, sy1 - 40), (sx0 + 120, sy0 + 60)], fill=c(WHITE, 0.06 * on * fl))
    rng = np.random.default_rng(2)
    for k in range(40):  # dust in the beam
        u = (rng.random() + t * 0.02 * (1 + k % 3)) % 1.0; w_ = rng.random()
        px = cw * 0.95 + (sx0 + (sx1 - sx0) * w_ - cw * 0.95) * u; py = (sy0 + (sy1 - sy0) * w_) * u
        s.ellipse((px - 2, py - 2, px + 2, py + 2), fill=c(WHITE, 0.35 * on))
    glow = appear(t, ET(v, 1, 1e9) if v.get("glow_at") is None else ET(v, 1, v["glow_at"]), 0.5) if v.get("buckets", True) else 0
    rows = [(ch * 0.66, 0.78, 9), (ch * 0.82, 0.98, 7), (ch * 1.02, 1.25, 6)]
    for ri, (ry, k, n) in enumerate(rows):
        gap = cw / n
        for i in range(n):
            x = gap * (i + 0.5) + (gap * 0.5 if ri == 1 else 0) - gap * 0.25
            seat_c = mix((70, 18, 30), (20, 10, 16), 0.3)
            s.rounded_rectangle((x - 58 * k, ry - 70 * k, x + 58 * k, ry + 60 * k), int(22 * k), fill=c(seat_c))
            if (i * 7 + ri * 3) % 5 != 0 or v.get("full"):
                bob = math.sin(t * 1.1 + i + ri) * 2
                hx = x + ((i * 13) % 9 - 4) * k
                s.ellipse((hx - 30 * k, ry - 150 * k + bob, hx + 30 * k, ry - 88 * k + bob), fill=c(SKIN[(i + ri) % 4]))
                s.arc((hx - 30 * k, ry - 150 * k + bob, hx + 30 * k, ry - 88 * k + bob), 200, 340, fill=c(mix(scol, WHITE, 0.3), 0.6 * on), width=max(2, int(3 * k)))
                s.rounded_rectangle((hx - 52 * k, ry - 96 * k, hx + 52 * k, ry - 40 * k), int(20 * k), fill=c(mix(SKIN[(i + ri) % 4], INK, 0.3)))
                if (i + ri * 2) % 3 == 0 and v.get("buckets", True):
                    bucket(s, hx + 66 * k, ry - 46 * k, 70 * k, 1.0, glow)
    if lights:
        s.rectangle((0, 0, cw, ch), fill=c((255, 230, 180), 0.12 * lights))
    if v.get("coins"):  # money streams from the screen to the studio (right edge)
        kc = appear(t, ET(v, 2, 0.8), 0.4)
        for q in range(10):
            ph = (t * 0.5 + q / 10) % 1.0
            px = cw * 0.5 + (cw * 1.02 - cw * 0.5) * ph; py = sy1 * 0.6 - math.sin(ph * math.pi) * 160 + ph * 140
            coin(s, px, py, 20, kc * (1 - max(0, ph - 0.85) / 0.15), "")
        text(s, (cw - 40, ch * 0.62), v.get("coins_label", "TO THE STUDIO →"), 40, c(GOLD, kc), "Black", "rm", stroke=5)
    paste_card(img, sc, box, a0)


def v_coinsplit(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.35)
    sc = bg(cw, ch, (22, 30, 52), (10, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    s.ellipse((cw * 0.2, ch * 0.1, cw * 0.8, ch * 1.3), fill=c((255, 220, 150), 0.05))
    bx, base, bh = cw * 0.5, ch * 0.93, ch * 0.44
    top = base - bh
    t_drop, t_split = ET(v, 0, 0.25), ET(v, 1, max(1.3, dur * 0.4))
    sl = v.get("slices", [[19, "19¢", "FOOD & DRINK COST", "r"], [81, "81¢", "STAYS WITH THE THEATER", "g"]])
    if v.get("container", "bucket") == "bucket":
        bucket(s, bx, base, bh, 1.0, 0.4 + 0.3 * math.sin(t * 3) if t > t_drop + 0.6 else 0)
    r0 = 70
    if t < t_split:
        k = clamp((t - t_drop) / 0.6)
        y = -r0 + (top - 20 + r0) * (k * k)
        if k >= 1:
            y = top - 20 - abs(math.sin((t - t_drop - 0.6) * 9)) * 30 * math.exp(-(t - t_drop - 0.6) * 4)
        if t >= t_drop:
            coin(s, bx, y, r0, 1.0)
    else:
        k = ease((t - t_split) / 0.8)
        lift = top - 20 - (top - ch * 0.4) * k
        R = r0 + 80 * k
        start = -90
        for i, (pct, big, lab, col_) in enumerate(sl):
            ang0 = start; ang1 = start + 360 * pct / 100; start = ang1
            mid = math.radians((ang0 + ang1) / 2)
            dx = (cw * (0.22 if i == 0 else 0.78) - bx) * k
            cx, cy = bx + dx + math.cos(mid) * 6, lift + math.sin(mid) * 6
            s.pieslice((cx - R, cy - R, cx + R, cy + R), ang0, ang1, fill=c(GOLD), outline=c(GOLD_D), width=4)
            ka = appear(t, t_split + 0.6 + i * 0.25, 0.4)
            tc = T.get(col_, T["g"])
            text(s, (bx + dx, lift + R + 70), big, 96, c(tc, ka), "Black", stroke=5)
            text(s, (bx + dx, lift + R + 140), lab, 34, c(WHITE, ka), "ExtraBold", stroke=4)
    if v.get("caption"):
        text(s, (cw / 2, 56), v["caption"], 40, c(WHITE, appear(t, 0.3, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0)


def ticket_img(w, h, price, a=1.0):
    im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle((0, 0, w - 1, h - 1), int(h * 0.12), fill=c(GOLD))
    for y in (h * 0.25, h * 0.5, h * 0.75):
        for x in (0, w):
            g.ellipse((x - h * 0.07, y - h * 0.07, x + h * 0.07, y + h * 0.07), fill=(0, 0, 0, 0))
    g.rounded_rectangle((w * 0.06, h * 0.12, w * 0.94, h * 0.88), int(h * 0.08), outline=c(GOLD_D), width=4)
    text(g, (w / 2, h * 0.36), "ADMIT ONE", h * 0.2, c((90, 50, 0)), "Black")
    if price:
        text(g, (w / 2, h * 0.66), price, h * 0.26, c((60, 30, 0)), "Black")
    return im


def v_tickettear(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.35)
    sc = bg(cw, ch, (24, 22, 46), (10, 10, 24)); s = ImageDraw.Draw(sc, "RGBA")
    s.rectangle((0, ch * 0.86, cw, ch), fill=c((30, 30, 46)))
    building(s, cw * 0.13, ch * 0.86, 220, 260, v.get("left", "THEATER"), "theater", appear(t, 0.1, 0.4))
    building(s, cw * 0.87, ch * 0.86, 220, 300, v.get("right", "STUDIO"), "studio", appear(t, 0.3, 0.4))
    tw, th = 560, 250
    tk = ticket_img(tw, th, v.get("price", ""))
    t_tear = ET(v, 0, max(0.9, dur * 0.3))
    cx, cy = cw / 2, ch * 0.45
    if t < t_tear:
        shake = math.sin(t * 40) * 3 * clamp((t - (t_tear - 0.4)) / 0.4) if t > t_tear - 0.4 else 0
        sc.paste(tk, (int(cx - tw / 2 + shake), int(cy - th / 2)), tk)
    else:
        k = ease((t - t_tear) / 1.0)
        zig = Image.new("L", (tw, th), 0); zd = ImageDraw.Draw(zig)
        pts = [(tw / 2 + (14 if i % 2 else -14), th * i / 10) for i in range(11)]
        zd.polygon([(0, 0)] + pts + [(0, th)], fill=255)
        left = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); left.paste(tk, (0, 0), zig)
        right = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); right.paste(tk, (0, 0), Image.eval(zig, lambda q: 255 - q))
        right = right.crop((tw // 2 - 20, 0, tw, th)); left = left.crop((0, 0, tw // 2 + 20, th))
        lx = cx - tw / 2 - 40 * k
        lr = left.rotate(4 * k, expand=True, resample=Image.BICUBIC)
        sc.paste(lr, (int(lx), int(cy - th / 2)), lr)
        tx = cx - 20 + (cw * 0.87 - 100 - cx) * k; ty = cy - th / 2 - math.sin(k * math.pi) * 160 + (ch * 0.86 - 330 - cy) * k * 0.6
        rs = 1 - 0.55 * k
        rr = right.resize((max(4, int(right.width * rs)), max(4, int(right.height * rs)))).rotate(-25 * k, expand=True, resample=Image.BICUBIC)
        sc.paste(rr, (int(tx), int(ty)), rr)
        labs = v.get("labels", ["~51¢ STAYS", "~49¢ TO THE STUDIO"])
        for i, lab in enumerate(labs):
            ka = appear(t, t_tear + 0.9 + i * 0.3, 0.4)
            x = cw * (0.3 if i == 0 else 0.7)
            text(s, (x, ch * 0.76), lab, 44, c(T["g"] if i == 0 else GOLD, ka), "Black", stroke=5)
    paste_card(img, sc, box, a0)


def v_lobby(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.35)
    sc = bg(cw, ch, (40, 22, 40), (22, 12, 22)); s = ImageDraw.Draw(sc, "RGBA")
    fy = ch * 0.62
    s.polygon([(0, fy), (cw, fy), (cw, ch), (0, ch)], fill=c((96, 24, 36)))
    for i in range(14):  # carpet pattern
        for j in range(4):
            x = (i + (j % 2) * 0.5) * cw / 13; y = fy + 30 + j * (ch - fy) / 4
            s.ellipse((x - 10, y - 5, x + 10, y + 5), fill=c((150, 50, 50), 0.6))
    for k, px in enumerate((cw * 0.2, cw * 0.36)):  # poster frames (abstract art, no real posters)
        s.rectangle((px - 80, ch * 0.12, px + 80, ch * 0.5), fill=c((20, 20, 30)), outline=c(GOLD, 0.9), width=5)
        s.ellipse((px - 45, ch * 0.2, px + 45, ch * 0.32), fill=c(mix((90, 140, 220), (240, 120, 90), k)))
        s.rectangle((px - 50, ch * 0.38, px + 50, ch * 0.42), fill=c(WHITE, 0.7))
    dc = appear(t, ET(v, 0, 0.6), 0.6) if v.get("doors_close") else 0
    dw = 120
    s.rectangle((cw * 0.02, ch * 0.18, cw * 0.02 + 2 * dw + 20, fy), fill=c((14, 10, 16)))
    for side in (0, 1):
        open_ = 1 - dc
        w = dw * (1 - 0.8 * open_)
        x0 = cw * 0.02 + 10 + (0 if side == 0 else 2 * dw - w)
        s.rectangle((x0, ch * 0.2, x0 + w, fy - 4), fill=c((110, 60, 40)), outline=c((60, 30, 20)), width=3)
    focus = v.get("focus") == "counter"
    sp = appear(t, ET(v, 1, 0.3), 0.6) if focus else 0.0
    if sp:
        s.polygon([(cw * 0.7, -10), (cw * 0.82, -10), (cw * 0.98, fy + 40), (cw * 0.5, fy + 40)], fill=c((255, 230, 160), 0.12 * sp))
    s.rectangle((cw * 0.5, ch * 0.08, cw * 0.97, ch * 0.24), fill=c((20, 16, 30)), outline=c(GOLD, 0.8), width=4)  # menu board
    for i in range(3):
        mx = cw * (0.54 + i * 0.145)
        s.rectangle((mx, ch * 0.11, mx + cw * 0.12, ch * 0.21), fill=c(mix((60, 40, 90), GOLD, 0.25 + 0.15 * math.sin(t * 2 + i))))
        bucket(s, mx + cw * 0.06, ch * 0.2, ch * 0.07, 1.0)
    s.rectangle((cw * 0.5, fy - ch * 0.17, cw * 0.98, fy + 30), fill=c((60, 30, 34)), outline=c(GOLD, 0.7), width=4)
    popper(s, cw * 0.62, fy - ch * 0.17, 170, 220, t, 1.0)
    s.rounded_rectangle((cw * 0.78, fy - ch * 0.17 - 140, cw * 0.86, fy - ch * 0.17), 10, fill=c((40, 120, 180)))
    for i in range(3):
        s.rectangle((cw * 0.785 + i * 40, fy - ch * 0.17 - 60, cw * 0.785 + i * 40 + 26, fy - ch * 0.17 - 20), fill=c(WHITE, 0.8))
    if v.get("crowd", True):
        for i in range(4):
            px = cw * (0.28 + i * 0.07) + math.sin(t * 0.8 + i) * 10
            person(s, px, ch * 0.95, 1.05, i + 1, 1.0)
    for i in range(v.get("qmarks", 0)):
        ka = appear(t, ET(v, 2 + i, 0.5 + i * 0.7), 0.3)
        if ka > 0:
            sz = 160 * (1.25 - 0.25 * ka)
            qmark(s, cw * (0.3 + i * 0.16), ch * 0.4, sz, ka, t * 3 + i)
    if v.get("caption"):
        text(s, (cw / 2, 50), v["caption"], 40, c(WHITE, appear(t, 0.3, 0.4)), "Black", stroke=5)
    paste_card(img, sc, box, a0)


def v_booth(img, d, T, W, H, t, dur, v):
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.35)
    sc = bg(cw, ch, (10, 14, 34), (24, 20, 40)); s = ImageDraw.Draw(sc, "RGBA")
    rng = np.random.default_rng(9)
    for _ in range(50):
        x, y = rng.uniform(0, cw), rng.uniform(0, ch * 0.3)
        s.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=c(WHITE, 0.3 + 0.3 * math.sin(t * 2 + x)))
    gy = ch * 0.84
    s.rectangle((cw * 0.12, ch * 0.18, cw * 0.62, gy), fill=c((70, 34, 50)))
    mx0, my0, mx1, my1 = cw * 0.08, ch * 0.08, cw * 0.66, ch * 0.34
    s.rectangle((mx0, my0, mx1, my1), fill=c((30, 16, 26)), outline=c(GOLD), width=6)
    n = 26; per = 2 * ((mx1 - mx0) + (my1 - my0))
    for i in range(n):  # chasing bulbs round the marquee
        u = i / n * per
        if u < mx1 - mx0: x, y = mx0 + u, my0
        elif u < (mx1 - mx0) + (my1 - my0): x, y = mx1, my0 + u - (mx1 - mx0)
        elif u < 2 * (mx1 - mx0) + (my1 - my0): x, y = mx1 - (u - (mx1 - mx0) - (my1 - my0)), my1
        else: x, y = mx0, my1 - (u - 2 * (mx1 - mx0) - (my1 - my0))
        on = (i + int(t * 8)) % 3 == 0
        r = 9
        s.ellipse((x - r, y - r, x + r, y + r), fill=c((255, 240, 170) if on else (120, 90, 50)))
    text(s, ((mx0 + mx1) / 2, (my0 + my1) / 2), v.get("marquee", "NOW SHOWING"), 64, c(WHITE), "Black")
    wx0, wy0, wx1, wy1 = cw * 0.3, ch * 0.46, cw * 0.44, ch * 0.7
    s.rectangle((wx0 - 20, wy0 - 60, wx1 + 20, gy), fill=c((120, 30, 40)))
    s.rectangle((wx0, wy0, wx1, wy1), fill=c((255, 220, 150), 0.9))
    text(s, ((wx0 + wx1) / 2, wy0 - 30), "TICKETS", 36, c(GOLD), "Black")
    s.rectangle((0, gy, cw, ch), fill=c((40, 40, 56)))
    step = int(t / 1.6); frac = clamp((t % 1.6) / 0.6)
    for i in range(6):
        slot = i - min(step, 2) + (0 if t % 1.6 > 0.6 or step == 0 else 0)
        x = cw * 0.5 + (i * 120) - 120 * min(step, 2) - (120 * ease(frac) if step < 2 else 0) + 120
        walking = step < 2 and frac < 1
        person(s, x, gy + 40, 1.1, i, 1.0, (t * 9 + i) if walking else 0)
    if v.get("caption"):
        text(s, (cw * 0.82, ch * 0.2), v["caption"], 44, c(GOLD, appear(t, 0.4, 0.4)), "Black", stroke=5)
    paste_card(img, sc, box, a0)


def v_linechart(img, d, T, W, H, t, dur, v):
    """points: [[year, value, label]]; ghost: [[year, value]] (e.g. inflation-adjusted); fmt."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.35)
    sc = bg(cw, ch, (18, 28, 50), (10, 16, 30)); s = ImageDraw.Draw(sc, "RGBA")
    pts = v["points"]; fmt = v.get("fmt", "${:.2f}")
    x0, x1, y0, y1 = cw * 0.1, cw * 0.9, ch * 0.18, ch * 0.82
    ymin, ymax = 0, v.get("ymax", max(p[1] for p in pts) * 1.15)
    X = lambda yr: x0 + (x1 - x0) * (yr - pts[0][0]) / (pts[-1][0] - pts[0][0])
    Y = lambda val: y1 - (y1 - y0) * (val - ymin) / (ymax - ymin)
    s.line((x0, y1, x1, y1), fill=c(WHITE, 0.4), width=3)
    xl = v.get("xlabels")
    for i, p in enumerate(pts):
        text(s, (X(p[0]), y1 + 34), xl[i] if xl else str(p[0]), 30, c(WHITE, 0.7), "Bold")
    times = [ET(v, i, 0.3 + i * (dur * 0.7) / max(1, len(pts) - 1)) for i in range(len(pts))]
    for i in range(len(pts)):
        if t < times[i]:
            break
        if i > 0:
            k = clamp((t - times[i - 1]) / max(0.3, times[i] - times[i - 1])) if t < times[i] + 0.01 else 1
    prog = 0.0
    for i in range(1, len(pts)):
        if t >= times[i]:
            prog = i
        elif t > times[i - 1]:
            prog = i - 1 + clamp((t - times[i - 1]) / (times[i] - times[i - 1]))
            break
    if v.get("ghost"):
        kg = appear(t, ET(v, len(pts), dur * 0.75), 0.6)
        g = v["ghost"]
        for i in range(1, len(g)):
            s.line((X(g[i - 1][0]), Y(g[i - 1][1]), X(g[i - 1][0]) + (X(g[i][0]) - X(g[i - 1][0])) * kg,
                    Y(g[i - 1][1]) + (Y(g[i][1]) - Y(g[i - 1][1])) * kg), fill=c(T["dim"], 0.9 * kg), width=6)
        if kg > 0:
            s.line((x1 - 330, y1 - 50, x1 - 290, y1 - 50), fill=c(T["dim"], kg), width=6)
            text(s, (x1, y1 - 50), v.get("ghost_label", "1979 PRICE + INFLATION"), 28, c(T["dim"], kg), "ExtraBold", "rm")
    shown = v.get("show", len(pts)) - 1; first = v.get("from", 0)   # draw points [0..show-1]; the first `from` are on already
    if first:
        times = [-1.0] * first + [ET(v, i, 0.3 + (i - first) * (dur * 0.7) / max(1, shown - first + 1)) for i in range(first, len(pts))]
        prog = 0.0
        for i in range(1, len(pts)):
            if t >= times[i]:
                prog = i
            elif t > times[i - 1]:
                prog = i - 1 + clamp((t - max(0, times[i - 1])) / (times[i] - max(0, times[i - 1])))
                break
    prog = min(prog, shown)
    full = int(prog)
    for i in range(1, full + 1):
        s.line((X(pts[i - 1][0]), Y(pts[i - 1][1]), X(pts[i][0]), Y(pts[i][1])), fill=c(T["y"]), width=9)
    tipx, tipy = X(pts[0][0]), Y(pts[0][1])
    if full < shown:
        f = prog - full
        tipx = X(pts[full][0]) + (X(pts[full + 1][0]) - X(pts[full][0])) * f
        tipy = Y(pts[full][1]) + (Y(pts[full + 1][1]) - Y(pts[full][1])) * f
        s.line((X(pts[full][0]), Y(pts[full][1]), tipx, tipy), fill=c(T["y"]), width=9)
    else:
        tipx, tipy = X(pts[full][0]), Y(pts[full][1])
    for i in range(full + 1):
        ka = appear(t, times[i], 0.3)
        px, py = X(pts[i][0]), Y(pts[i][1])
        s.ellipse((px - 12, py - 12, px + 12, py + 12), fill=c(T["y"], ka))
        text(s, (px, py - 46), pts[i][2] if len(pts[i]) > 2 else fmt.format(pts[i][1]), 40, c(WHITE, ka), "Black", stroke=5)
    tk = ticket_img(110, 50, "") if v.get("tip", True) else None
    tr = tk and tk.rotate(math.sin(t * 3) * 6, expand=True, resample=Image.BICUBIC)
    if tr:
        sc.paste(tr, (int(tipx - 40), int(tipy + 18)), tr)
    if v.get("title"):
        text(s, (cw / 2, 52), v["title"], 40, c(WHITE, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0)


SEPIA_BG = ((70, 52, 36), (34, 24, 16))
SEP = lambda k: mix((60, 44, 30), (236, 214, 170), k)


def facade(s, x, base, w, h, t, a=1.0, lit=1.0, label="THEATRE", sepia=True, closed=0.0, seed=0):
    body = SEP(0.35) if sepia else (70, 40, 60)
    s.rectangle((x - w / 2, base - h, x + w / 2, base), fill=c(mix(body, (20, 16, 12), closed * 0.5), a))
    mx0, my0, mx1, my1 = x - w * 0.55, base - h * 0.62, x + w * 0.55, base - h * 0.42
    s.rectangle((mx0, my0, mx1, my1), fill=c(SEP(0.15), a), outline=c(SEP(0.8), a), width=4)
    n = 16
    for i in range(n):
        u = i / (n - 1)
        for yy in (my0, my1):
            on = lit > 0.5 and (i + int(t * 7) + seed) % 3 == 0
            bx = mx0 + (mx1 - mx0) * u
            s.ellipse((bx - 6, yy - 6, bx + 6, yy + 6), fill=c(SEP(0.95) if on else SEP(0.4 + 0.3 * lit), a))
    text(s, (x, (my0 + my1) / 2), label, w * 0.13, c(SEP(0.9 * max(0.35, lit)), a), "Black")
    s.rectangle((x - w * 0.16, base - h * 0.34, x + w * 0.16, base), fill=c(SEP(0.08 + 0.5 * lit), a))
    s.polygon([(x - w * 0.12, base - h), (x + w * 0.12, base - h), (x + w * 0.08, base - h - h * 0.3), (x - w * 0.08, base - h - h * 0.3)], fill=c(SEP(0.25), a))
    if closed > 0:
        s.rectangle((x - w * 0.3, base - h * 0.3, x + w * 0.3, base - h * 0.18), fill=c((150, 40, 30), closed * a))
        text(s, (x, base - h * 0.24), "CLOSED", w * 0.09, c((240, 220, 200), closed * a), "Black")


def cart(s, x, base, t, a=1.0):
    s.rectangle((x - 90, base - 150, x + 90, base - 40), fill=c(SEP(0.55), a), outline=c(SEP(0.85), a), width=4)
    s.rectangle((x - 70, base - 140, x + 70, base - 80), fill=c(SEP(0.85), 0.6 * a))
    rng = np.random.default_rng(3)
    for _ in range(14):
        px, py = x + rng.uniform(-60, 60), base - 90 - rng.uniform(0, 30)
        s.ellipse((px - 7, py - 7, px + 7, py + 7), fill=c(SEP(1.0), a))
    for w_ in (x - 60, x + 60):
        s.ellipse((w_ - 26, base - 52, w_ + 26, base), outline=c(SEP(0.9), a), width=6)
    text(s, (x, base - 172), "POPCORN 5¢", 30, c(SEP(0.95), a), "Black")
    for k in range(6):  # steam
        ph = (t * 0.35 + k / 6) % 1.0
        r = 10 + 30 * ph
        s.ellipse((x - 20 + math.sin(ph * 6 + k) * 18 - r, base - 190 - ph * 180 - r, x - 20 + math.sin(ph * 6 + k) * 18 + r, base - 190 - ph * 180 + r),
                  fill=c(SEP(1.0), 0.18 * (1 - ph) * a))


def v_oldtheater(img, d, T, W, H, t, dur, v):
    """1920s-30s sepia street. mode: 'vendor' (one theater + popcorn cart outside), 'row' (theaters close one by one;
    `survivor` keeps its lights and a popcorn machine), 'inside' (popcorn machine glowing in the lobby window)."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.35)
    sc = bg(cw, ch, *SEPIA_BG); s = ImageDraw.Draw(sc, "RGBA")
    gy = ch * 0.86
    s.rectangle((0, gy, cw, ch), fill=c(SEP(0.25)))
    mode = v.get("mode", "vendor")
    if mode == "row":
        surv = v.get("survivor", 1)
        for i in range(3):
            x = cw * (0.2 + 0.3 * i)
            cl = 0 if i == surv else (1.0 if v.get("instant") else appear(t, ET(v, i, 0.8 + i * 0.9), 0.5))
            facade(s, x, gy, 360, 470, t, 1.0, 1 - cl, "THEATRE", True, cl, i)
            if i == surv:
                kp = appear(t, ET(v, 3, dur * 0.55), 0.5)
                if kp > 0:
                    popper(s, x, gy - 10, 110, 150, t, kp, 0.6)
    else:
        facade(s, cw * 0.33, gy, 520, 600, t, 1.0, 1.0, "THEATRE", True)
        if mode == "inside":
            popper(s, cw * 0.33, gy - 10, 130, 170, t, appear(t, 0.4, 0.5), 0.7)
        else:
            cart(s, cw * 0.74, gy, t, appear(t, 0.3, 0.4))
            for i, px in enumerate((0.6, 0.88, 0.95)):
                person(s, cw * px, gy + 10, 1.0, i + 2, appear(t, 0.5 + i * 0.3, 0.4))
            if v.get("sign"):
                ka = appear(t, ET(v, 0, 1.0), 0.4)
                s.rounded_rectangle((cw * 0.33 - 200, ch * 0.08, cw * 0.33 + 200, ch * 0.2), 12, fill=c((150, 40, 30), ka))
                text(s, (cw * 0.33, ch * 0.14), v["sign"], 34, c((245, 230, 210), ka), "Black")
    for k in range(60):  # film grain + flicker
        rng = np.random.default_rng(int(t * 24) * 100 + k)
        x, y = rng.uniform(0, cw), rng.uniform(0, ch)
        s.point((x, y), fill=c(SEP(1.0), 0.5))
    s.rectangle((0, 0, cw, ch), fill=c((0, 0, 0), 0.06 * noise1(t * 3, 4)))
    if v.get("caption"):
        text(s, (cw / 2, 50), v["caption"], 42, c(SEP(0.95), appear(t, 0.3, 0.4)), "Black", stroke=5)
    paste_card(img, sc, box, a0)


def v_decoy(img, d, T, W, H, t, dur, v):
    """Small / medium / large buckets with example prices; the medium gets a DECOY stamp, the large glows."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.35)
    sc = bg(cw, ch, (22, 30, 52), (10, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    sizes = v.get("sizes", [["SMALL", "$7.50"], ["MEDIUM", "$8.75"], ["LARGE", "$9.25"]])
    td = ET(v, 3, dur * 0.55)
    for i, (lab, price) in enumerate(sizes):
        k = appear(t, ET(v, i, 0.3 + i * 0.5), 0.45)
        if k <= 0:
            continue
        h = (190 + i * 85) * (0.7 + 0.3 * k)
        x = cw * (0.25 + 0.25 * i); base = ch * 0.8
        glow = appear(t, td + 0.6, 0.5) if i == 2 else 0
        bucket(s, x, base, h, k, glow)
        wob = math.sin((t - td) * 14) * 6 * math.exp(-(t - td) * 2) if i == 1 and t > td else 0
        tx, ty = x + h * 0.38 + wob, base - h * 0.95
        s.rounded_rectangle((tx - 70, ty - 34, tx + 70, ty + 34), 12, fill=c(WHITE, k), outline=c(INK, k), width=3)
        text(s, (tx, ty), price, 38, c(INK, k), "Black")
        text(s, (x, base + 46), lab, 36, c(WHITE, k), "Black")
    kd = appear(t, td, 0.25)
    if kd > 0:
        x = cw * 0.5
        st = Image.new("RGBA", (420, 130), (0, 0, 0, 0)); g = ImageDraw.Draw(st)
        g.rounded_rectangle((6, 6, 414, 124), 20, outline=c(T["r"], kd), width=10)
        text(g, (210, 66), "DECOY", 80, c(T["r"], kd), "Black")
        sz = 1 + 0.6 * (1 - kd)
        st = st.resize((int(420 * sz), int(130 * sz))).rotate(-10, expand=True, resample=Image.BICUBIC)
        sc.paste(st, (int(x - st.width / 2), int(ch * 0.62 - st.height / 2)), st)
    kl = appear(t, td + 0.6, 0.4)
    if kl > 0:
        text(s, (cw * 0.75, ch * 0.13), "LOOKS LIKE A BARGAIN", 38, c(T["g"], kl), "Black", stroke=5)
    paste_card(img, sc, box, a0)


def stack(s, x, base, value, unit, k, color):
    n = int(value / unit * k)
    for i in range(n):
        y = base - i * 16
        s.ellipse((x - 70, y - 16, x + 70, y + 8), fill=c(GOLD_D))
        s.ellipse((x - 70, y - 22, x + 70, y + 2), fill=c(GOLD), outline=c(GOLD_D), width=2)
    return base - n * 16


def v_coinstacks(img, d, T, W, H, t, dur, v):
    """Two (or more) coin stacks growing to their values. items: [[label, value, color]]; fmt; title."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.35)
    sc = bg(cw, ch, (22, 30, 52), (10, 14, 28)); s = ImageDraw.Draw(sc, "RGBA")
    items = v["items"]; fmt = v.get("fmt", "${:.2f}"); unit = v.get("unit", 0.25)
    n = len(items)
    for i, (lab, val, col_) in enumerate(items):
        k = ease((t - ET(v, i, 0.3 + i * 0.9)) / 1.2)
        x = cw * (i + 1) / (n + 1); base = ch * 0.8
        top = stack(s, x, base, val, unit, k, col_)
        if k > 0:
            text(s, (x, top - 60), fmt.format(val * k), 72, c(T.get(col_, T["w"]), 1), "Black", stroke=5)
            text(s, (x, base + 50), lab, 32, c(WHITE, appear(t, ET(v, i, 0.3 + i * 0.9), 0.4)), "Black")
    if v.get("title"):
        text(s, (cw / 2, 52), v["title"], 40, c(WHITE, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0)


def v_twopaths(img, d, T, W, H, t, dur, v):
    """Customers walk in and split: ticket-only to the seats (top), popcorn buyers via the counter (bottom); values show."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.35)
    sc = bg(cw, ch, (40, 22, 40), (22, 12, 22)); s = ImageDraw.Draw(sc, "RGBA")
    s.rectangle((0, ch * 0.5, cw, ch), fill=c((96, 24, 36)))
    s.rectangle((cw * 0.78, ch * 0.12, cw * 0.97, ch * 0.42), fill=c((30, 20, 40)), outline=c(GOLD, 0.8), width=4)
    text(s, (cw * 0.875, ch * 0.27), v.get("top_label", "SEATS"), 40, c(WHITE), "Black")
    s.rectangle((cw * 0.5, ch * 0.62, cw * 0.75, ch * 0.8), fill=c((60, 30, 34)), outline=c(GOLD, 0.7), width=4)
    popper(s, cw * 0.56, ch * 0.62, 100, 130, t, 1.0, 0.6)
    vals = v.get("values", ["$5.94", "$11.74"]); labs = v.get("labels", ["TICKET ONLY", "TICKET + POPCORN & SODA"])
    for lane in range(2):
        for q in range(3):
            ph = (t * 0.18 + q / 3 + lane * 0.17) % 1.0
            if lane == 0:
                x = cw * (0.05 + 0.85 * ph); y = ch * 0.62 - ph * ch * 0.12
            else:
                x = cw * (0.05 + 0.85 * ph); y = ch * 0.95
            person(s, x, y, 0.85, q + lane * 3, 1.0 if ph < 0.9 else (1 - ph) * 10, t * 8 + q)
            if lane == 1 and ph > 0.6:
                bucket(s, x + 34, y - 70, 44, 1.0)
    for lane in range(2):
        ka = appear(t, ET(v, lane, 0.6 + lane * 1.2), 0.4)
        y = ch * (0.2 if lane == 0 else 0.5)
        text(s, (cw * 0.3, y), labs[lane], 34, c(WHITE, ka), "Black", stroke=4)
        text(s, (cw * 0.3, y + 62), vals[lane], 70, c(T["g"] if lane else T["w"], ka), "Black", stroke=5)
    if v.get("chip_note"):
        text(s, (cw * 0.3, ch * 0.08), v["chip_note"], 26, c(T["dim"], a0), "Bold")
    paste_card(img, sc, box, a0)


def v_nocut(img, d, T, W, H, t, dur, v):
    """Coins drop into the snack bar's bucket; the studio's dotted arrow gets blocked by a NO CUT stamp."""
    box = card(W, H); cw, ch = box[2] - box[0], box[3] - box[1]
    a0 = appear(t, 0.0, 0.35)
    sc = bg(cw, ch, (24, 22, 46), (10, 10, 24)); s = ImageDraw.Draw(sc, "RGBA")
    s.rectangle((0, ch * 0.86, cw, ch), fill=c((30, 30, 46)))
    building(s, cw * 0.85, ch * 0.86, 220, 300, "STUDIO", "studio", 1.0)
    bucket(s, cw * 0.32, ch * 0.84, 300, 1.0, 0.3)
    for q in range(5):
        ph = (t * 0.7 + q / 5) % 1.0
        coin(s, cw * 0.32 + (q - 2) * 30, -40 + (ch * 0.84 - 300 + 40) * ph, 26, 1 - max(0, ph - 0.9) * 10, "")
    k = appear(t, 0.5, 0.8)
    for i in range(int(14 * k)):
        x = cw * 0.72 - i * 22
        s.ellipse((x - 5, ch * 0.5 - 5, x + 5, ch * 0.5 + 5), fill=c(T["dim"]))
    ks = appear(t, ET(v, 0, 1.4), 0.25)
    if ks > 0:
        st = Image.new("RGBA", (420, 130), (0, 0, 0, 0)); g = ImageDraw.Draw(st)
        g.rounded_rectangle((6, 6, 414, 124), 20, outline=c(T["r"], ks), width=10)
        text(g, (210, 66), v.get("stamp", "NO CUT"), 80, c(T["r"], ks), "Black")
        sz = 1 + 0.6 * (1 - ks)
        st = st.resize((int(420 * sz), int(130 * sz))).rotate(-8, expand=True, resample=Image.BICUBIC)
        sc.paste(st, (int(cw * 0.6 - st.width / 2), int(ch * 0.5 - st.height / 2)), st)
    if v.get("caption"):
        text(s, (cw / 2, 52), v["caption"], 40, c(WHITE, appear(t, 0.2, 0.4)), "Black", stroke=4)
    paste_card(img, sc, box, a0)


VISUALS = {k[2:]: f for k, f in dict(globals()).items() if k.startswith("v_")}

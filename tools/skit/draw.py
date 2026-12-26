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


def limb(d, sx, sy, ang, L, wd, c, hand=None, ow=4, bend=0.0):
    """Arm from shoulder (sx, sy); ang 0 = hanging down, 90 = straight out to the side it is on (sign of wd), 180 = up.
    bend folds the forearm (degrees, same sense as ang) so a hand can reach the mouth."""
    side = 1 if wd > 0 else -1; wd = abs(wd)
    def seg(x0, y0, a_deg, ln, cols):
        a = math.radians(a_deg); ux, uy = side * math.sin(a), math.cos(a); px, py = -uy, ux
        t = 0.0
        for frac, col in cols:
            t1 = t + frac
            pts = [(x0 + ux * t * ln + px * s_ * wd / 2, y0 + uy * t * ln + py * s_ * wd / 2) for s_ in (-1, 1)]
            pts += [(x0 + ux * t1 * ln + px * s_ * wd / 2, y0 + uy * t1 * ln + py * s_ * wd / 2) for s_ in (1, -1)]
            d.polygon(pts, fill=col, outline=INK, width=ow)
            t = t1
        return x0 + ux * ln, y0 + uy * ln, ux, uy
    if abs(bend) < 1:
        ex, ey, ux, uy = seg(sx, sy, ang, L, [(0.74, c), (0.26, hand or SKIN)])
        return ex - ux * L * 0.08, ey - uy * L * 0.08
    ex, ey, _, _ = seg(sx, sy, ang, L * 0.5, [(1.0, c)])
    d.ellipse((ex - wd / 2, ey - wd / 2, ex + wd / 2, ey + wd / 2), fill=c, outline=INK, width=ow)
    hx, hy, ux, uy = seg(ex, ey, ang + bend, L * 0.5, [(0.55, c), (0.45, hand or SKIN)])
    return hx - ux * L * 0.08, hy - uy * L * 0.08


def face(d, cx, cy, s, expr, look=(0, 0), blink=False, mouth=None):
    """mouth=(open 0..1, width) overrides the expression's mouth (cheer voice lip sync, see cheer.py)."""
    ex = 34 * s; ey = cy - 6 * s; er = 17 * s; lx, ly = look[0] * 6 * s, look[1] * 5 * s
    for sx in (-1, 1):
        x = cx + sx * ex
        if expr in ("pain", "freeze"):  # squeezed shut: > <
            o = -sx   # left eye points right (>), right eye points left (<)
            d.line([(x - o * er, ey - er * 0.7), (x + o * er * 0.6, ey), (x - o * er, ey + er * 0.7)], fill=INK, width=int(6 * s), joint="curve")
            continue
        if expr == "lucky":   # half-lidded smug eyes: lower half of the eye, lid line on top, pupils to the side
            hh = er * (1.0 if sx < 0 else 0.8)
            d.chord((x - er, ey - hh, x + er, ey + hh), 0, 180, fill="white", outline=INK, width=int(4 * s))
            p = 7 * s; px = x + lx; py = ey + hh * 0.45
            d.ellipse((px - p, py - p * 0.8, px + p, py + p * 0.8), fill=INK)
            d.line((x - er * 1.1, ey, x + er * 1.1, ey + (2 if sx < 0 else -3) * s), fill=INK, width=int(7 * s))
            if sx < 0:   # raised, arched brow
                d.arc((x - er * 1.2, ey - er * 3.0, x + er * 1.2, ey - er * 1.2), 200, 340, fill=INK, width=int(7 * s))
            else:        # low brow slanting to the centre
                d.line((x - er, ey - er * 1.0, x + er, ey - er * 1.6), fill=INK, width=int(7 * s))
            continue
        if expr == "bored":   # half-closed lids, flat brow
            d.chord((x - er, ey - er, x + er, ey + er), 0, 180, fill="white", outline=INK, width=int(4 * s)); p = 7 * s; d.ellipse((x - p + lx, ey + 1 * s, x + p + lx, ey + 14 * s), fill=INK)
            d.line((x - er * 1.15, ey, x + er * 1.15, ey), fill=INK, width=int(7 * s)); d.line((x - er, ey - er * 1.25, x + er, ey - er * 1.25), fill=INK, width=int(6 * s)); continue
        if expr == "relief":   # eyes closed, brows up: "phew"
            d.arc((x - er, ey - er, x + er, ey + er * .7), 20, 160, fill=INK, width=int(6 * s)); d.line((x - er, ey - er * (1.5 if sx < 0 else 1.9), x + er, ey - er * (1.9 if sx < 0 else 1.5)), fill=INK, width=int(6 * s)); continue
        if expr in ("sleepy", "content", "joy") or blink:
            if expr in ("content", "joy"):
                d.arc((x - er, ey - er * 0.6, x + er, ey + er), 200, 340, fill=INK, width=int(6 * s))
            else:
                d.line((x - er, ey, x + er, ey), fill=INK, width=int(6 * s))
        else:
            rr = er * (1.4 if expr in ("shock", "fullshock") else 1)
            d.ellipse((x - rr, ey - rr * 1.15, x + rr, ey + rr * 1.15), fill="white", outline=INK, width=int(4 * s))
            p = (6 if expr in ("shock", "fullshock") else 8) * s
            d.ellipse((x - p + lx, ey - p + 3 * s + ly, x + p + lx, ey + p + 3 * s + ly), fill=INK)
        if expr == "whistle":
            by = ey - er * 2.0
            d.line((x - er, by, x + er, by - 2 * s), fill=INK, width=int(7 * s))
            continue
        tilt = {"angry": -1, "smug": 0.4, "worried": 1, "sad": 1, "full": .5}.get(expr, 0) * sx
        by = ey - er * (1.9 if expr in ("shock", "fullshock", "grin") else 1.6)
        d.line((x - er, by - tilt * 8 * s, x + er, by + tilt * 8 * s), fill=INK, width=int(7 * s))
    my = cy + 40 * s
    if mouth is not None and mouth[0] < .06 and expr in ("shock", "bored", "worried", "angry", "grin", "full", "fullshock", "relief", "chomp", "freeze"): mouth = None   # keep the feeling between sounds
    if mouth is not None:
        op, wd = mouth
        if op < 0.06:   # between sounds: closed, smiling
            d.arc((cx - 24 * s, my - 14 * s, cx + 24 * s, my + 18 * s), 20, 160, fill=INK, width=int(6 * s))
        else:
            hw = 27 * s * wd * (0.75 + 0.35 * op); top = my - 6 * s - 10 * s * op; bot = my + 4 * s + 40 * s * op
            d.ellipse((cx - hw, top, cx + hw, bot), fill=(120, 40, 50), outline=INK, width=int(5 * s))
            if op > 0.4:   # tongue shows when the mouth is wide open
                tw = hw * 0.6; d.chord((cx - tw, bot - (bot - top) * 0.42, cx + tw, bot + (bot - top) * 0.1), 180, 360, fill=(230, 110, 120))
            if wd > 0.95 and op > 0.25:   # wide "ee": top teeth
                d.chord((cx - hw * 0.8, top + 2 * s, cx + hw * 0.8, top + (bot - top) * 0.5), 180, 360, fill="white")
    elif expr in ("happy", "content", "joy"):
        d.chord((cx - 26 * s, my - 26 * s, cx + 26 * s, my + 16 * s), 0, 180, fill=(120, 40, 50), outline=INK, width=int(5 * s))
    elif expr == "shock":
        d.ellipse((cx - 14 * s, my - 12 * s, cx + 14 * s, my + 22 * s), fill=(120, 40, 50), outline=INK, width=int(4 * s))
    elif expr == "smug":
        d.arc((cx - 10 * s, my - 18 * s, cx + 34 * s, my + 8 * s), 20, 140, fill=INK, width=int(6 * s))
    elif expr == "lucky":   # lopsided smirk rising to the right, with a dimple
        pts = [(cx - 30 * s + u * 76 * s, my + 2 * s + 10 * s * math.sin(math.pi * min(1, u * 1.4)) - 30 * s * max(0, u - 0.55) ** 1.5 * 3)
               for u in [i / 14 for i in range(15)]]
        d.line(pts, fill=INK, width=int(7 * s), joint="curve")
        ex_, ey_ = pts[-1]
        d.line((ex_ - 2 * s, ey_ + 8 * s, ex_ + 8 * s, ey_ - 6 * s), fill=INK, width=int(6 * s))
    elif expr == "bored":
        d.line((cx - 20 * s, my + 10 * s, cx + 14 * s, my + 5 * s), fill=INK, width=int(6 * s))
    elif expr == "relief":   # blowing the air out
        d.ellipse((cx - 11 * s, my - 6 * s, cx + 11 * s, my + 14 * s), fill=(120, 40, 50), outline=INK, width=int(5 * s))
    elif expr in ("full", "fullshock"):   # pressed shut over a stuffed mouth
        d.line([(cx + i * 7 * s, my + 2 * s + (4 if i % 2 else -4) * s) for i in range(-2, 3)], fill=INK, width=int(6 * s), joint="curve")
    elif expr == "grin":   # stiff fake smile
        d.chord((cx - 32 * s, my - 30 * s, cx + 32 * s, my + 18 * s), 0, 180, fill="white", outline=INK, width=int(5 * s)); d.line((cx - 26 * s, my + 5 * s, cx + 26 * s, my + 5 * s), fill=INK, width=int(3 * s))
        for i in (-1, 0, 1): d.line((cx + i * 13 * s, my - 5 * s, cx + i * 13 * s, my + 15 * s), fill=INK, width=int(3 * s))
    elif expr == "whistle":  # small puckered "o", off to one side
        d.ellipse((cx + 4 * s, my - 6 * s, cx + 24 * s, my + 14 * s), fill=(120, 40, 50), outline=INK, width=int(5 * s))
    elif expr in ("angry", "sad"):
        d.arc((cx - 22 * s, my, cx + 22 * s, my + 26 * s), 200, 340, fill=INK, width=int(6 * s))
    elif expr == "worried":
        d.line((cx - 18 * s, my + 6 * s, cx + 18 * s, my), fill=INK, width=int(6 * s))
    elif expr == "chomp":  # wide open, top teeth
        d.chord((cx - 40 * s, my - 30 * s, cx + 40 * s, my + 46 * s), 0, 360, fill=(120, 40, 50), outline=INK, width=int(5 * s))
        d.rectangle((cx - 26 * s, my - 26 * s, cx + 26 * s, my - 14 * s), fill="white", outline=INK, width=int(3 * s))
        d.ellipse((cx - 18 * s, my + 18 * s, cx + 18 * s, my + 38 * s), fill=(230, 110, 120))
    elif expr == "pain":
        pts = [(cx - 30 * s + i * 10 * s, my + (6 if i % 2 else -6) * s) for i in range(7)]
        d.line(pts, fill=INK, width=int(6 * s))
    elif expr == "freeze":
        d.rectangle((cx - 28 * s, my - 10 * s, cx + 28 * s, my + 14 * s), fill="white", outline=INK, width=int(4 * s))
        for i in range(1, 4):
            d.line((cx - 28 * s + i * 14 * s, my - 10 * s, cx - 28 * s + i * 14 * s, my + 14 * s), fill=INK, width=int(3 * s))
    elif expr == "eat":
        d.ellipse((cx - 18 * s, my - 12 * s, cx + 18 * s, my + 16 * s), fill=(120, 40, 50), outline=INK, width=int(4 * s))
    else:
        d.line((cx - 14 * s, my + 4 * s, cx + 14 * s, my + 4 * s), fill=INK, width=int(6 * s))


def buddy(img, x, base, s=1.0, expr="happy", al=0, ar=0, look=(0, 0), blink=False, hop=0, legs=True, hold=None, t=0.0,
          hdx=0.0, hdy=0.0, face_tint=None, hold_back=False, bl=0.0, br=0.0, hood=None, pants=None, hair=None, step=0.0, mouth=None):
    """Boxhead Buddy standing on `base` (pixels). Returns the right hand point (for held items).
    hood / pants recolour the outfit, hair="bun" gives the cube head a hair cap + bun (Mom), step -1..1 lifts one leg (running)."""
    d = ImageDraw.Draw(img); dep = 26 * s; base -= hop
    HD = tuple(hood) if hood else HOOD; PT = tuple(pants) if pants else PANTS
    if legs == "kneel":   # kneeling: short thighs to the knees on the ground (ground = base - 80 s), shoes tucked behind
        for lx in (x - 62 * s, x + 4 * s):
            box(d, lx, base - 150 * s, 58 * s, 70 * s, dep, PT, 8)
    elif legs:
        for i, lx in enumerate((x - 62 * s, x + 4 * s)):
            lift = max(0.0, step if i == 0 else -step) * 55 * s
            box(d, lx, base - 150 * s, 58 * s, 150 * s - lift, dep, PT, 8)
            box(d, lx - 4 * s, base - 30 * s - lift, 64 * s, 30 * s, dep * 0.6, SHOE, 8)
    ty = base - 330 * s
    box(d, x - 80 * s, ty, 160 * s, 185 * s, dep, HD, 14)
    d.rounded_rectangle((x - 48 * s, base - 225 * s, x + 48 * s, base - 175 * s), 10, outline=INK, width=int(4 * s), fill=shade(HD, 0.9))
    for sx in (-1, 1):
        d.line((x + sx * 22 * s, ty + 4, x + sx * 26 * s, ty + 60 * s), fill=SHOE, width=int(6 * s))
    hl = limb(d, x - 86 * s, ty + 26 * s, al, 190 * s, -56 * s, HD, bend=bl)
    hr = limb(d, x + 86 * s, ty + 26 * s, ar, 190 * s, 56 * s, HD, bend=br)
    hx, hy = x - 92 * s, base - 520 * s
    if hair != "bun":
        d.rounded_rectangle((hx - 14 * s, hy + 18 * s, hx + 198 * s, hy + 200 * s), 30, fill=shade(HD, 0.85), outline=INK, width=int(4 * s))
    box(d, hx, hy, 184 * s, 184 * s, dep * 1.1, face_tint or SKIN, 26)
    if hair == "bun":   # Mom: brown hair cap with a side part and a bun on top
        HR = (120, 70, 40)
        d.ellipse((hx + 50 * s, hy - 110 * s, hx + 150 * s, hy - 10 * s), fill=HR, outline=INK, width=int(4 * s))
        box(d, hx - 6 * s, hy - 14 * s, 196 * s, 58 * s, dep * 1.1, HR, 18)
        d.rectangle((hx - 6 * s, hy + 30 * s, hx + 22 * s, hy + 150 * s), fill=HR, outline=INK, width=int(4 * s))
        d.rectangle((hx + 162 * s, hy + 30 * s, hx + 190 * s, hy + 150 * s), fill=HR, outline=INK, width=int(4 * s))
        d.line((hx + 120 * s, hy - 10 * s, hx + 90 * s, hy + 40 * s), fill=shade(HR, 0.7), width=int(5 * s))
    if hold and hold_back:   # item between head and face? no: drawn under the face so the mouth bites over it
        item(img, hold[0], hr[0] + hdx * s, hr[1] + hdy * s, s, **hold[1])
    face(d, x, hy + 92 * s, s, expr, look, blink, mouth)
    if hold and not hold_back:
        item(img, hold[0], hr[0] + hdx * s, hr[1] + hdy * s, s, **hold[1])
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
    from tools.skit import world
    if kind in world.ITEMS:
        return world.ITEMS[kind](img, x, y, s * kw.pop("k", 1.0), **kw)
    d = ImageDraw.Draw(img); k = s * kw.get("k", 1.0)
    if kind == "cone":   # (x, y) = the grip point; cone points down
        gold = kw.get("gold", False); cc = (240, 190, 70) if gold else (220, 160, 90)
        d.polygon([(x - 34 * k, y - 50 * k), (x + 34 * k, y - 50 * k), (x, y + 70 * k)], fill=cc, outline=INK)
        for i in range(-2, 3):
            d.line((x + i * 14 * k - 14 * k, y - 50 * k, x + i * 7 * k, y + 20 * k), fill=shade(cc, 0.8), width=int(3 * k))
        sy = y - 50 * k
        sc_ = kw.get("scoops", ["vanilla"]); bite = kw.get("bite", 0)
        for j, fl in enumerate(sc_):
            r = 40 * k * kw.get("scoop_k", 1.0); bb = (sy - r * 1.6, sy + r * 0.3)
            if j >= len(sc_) - int(round(bite)):   # bite = number of top scoops already eaten
                continue
            d.ellipse((x - r, bb[0], x + r, bb[1]), fill=SCOOP[fl], outline=INK, width=int(4 * k))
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
    if kind == "bag":
        return bag(img, x, y, k, kw.get("puff", 1.0), kw.get("open", 0), kw.get("rot", 0.0), kw.get("label", "CRUNCHOS"), kw.get("full", 0))
    if kind == "chip":
        return chip(img, x, y, k, kw.get("rot", 0.0))
    if kind == "bin":    # trash can, (x, y) = bottom centre
        d.polygon([(x - 90 * k, y - 230 * k), (x + 90 * k, y - 230 * k), (x + 70 * k, y), (x - 70 * k, y)], fill=(120, 130, 145), outline=INK, width=int(5 * k))
        for i in (-1, 0, 1):
            d.line((x + i * 40 * k, y - 210 * k, x + i * 32 * k, y - 15 * k), fill=(95, 105, 120), width=int(6 * k))
        d.ellipse((x - 96 * k, y - 250 * k, x + 96 * k, y - 212 * k), fill=(40, 44, 52), outline=INK, width=int(5 * k))
        return
    if kind == "paperball":
        r = 30 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(246, 246, 240), outline=INK, width=int(4 * min(k, 1.5)))
        for i in range(4):
            a0 = i * 1.7 + kw.get("rot", 0) / 50
            d.line((x + math.cos(a0) * r * 0.7, y + math.sin(a0) * r * 0.7, x + math.cos(a0 + 2) * r * 0.3, y + math.sin(a0 + 2) * r * 0.3), fill=(170, 170, 165), width=int(3 * k))
        return
    if kind == "bill":   # generic cartoon banknote (not a real currency design)
        w, h = 260 * k, 120 * k
        d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), int(10 * k), fill=(150, 210, 140), outline=INK, width=int(4 * k))
        d.rounded_rectangle((x - w / 2 + 12 * k, y - h / 2 + 12 * k, x + w / 2 - 12 * k, y + h / 2 - 12 * k), int(8 * k), outline=(70, 140, 80), width=int(3 * k))
        d.ellipse((x - 30 * k, y - 34 * k, x + 30 * k, y + 34 * k), fill=(120, 190, 120), outline=(70, 140, 80), width=int(3 * k))
        f = F(40 * k)
        for sx_ in (-1, 1):
            d.text((x + sx_ * 85 * k, y), kw.get("text", "$10"), font=f, fill=(50, 110, 60), anchor="mm")
        return
    if kind == "shoe":   # Buddy's leg + shoe stepping down, (x, y) = sole centre
        box(d, x - 70 * k, y - 600 * k, 120 * k, 560 * k, 24 * k, PANTS, 10)
        box(d, x - 80 * k, y - 60 * k, 150 * k, 60 * k, 18 * k, SHOE, 12)
        return
    if kind == "vending":   # our own snack machine, (x, y) = bottom centre; taken = cans already dropped from slot B2
        w, h = 420 * k, 1000 * k; x0, y0 = x - w / 2, y - h
        gx0, gy0, gx1, gy1 = x0 + 30 * k, y0 + 60 * k, x0 + w - 120 * k, y0 + 640 * k
        if kw.get("front"):   # only the panel between the glass and the tray: drawn over falling cans so they drop INSIDE
            d.rectangle((x0 + 3 * k, gy1 + 3 * k, x0 + w - 3 * k, y - 233 * k), fill=(200, 40, 50))
            d.line((gx0, gy1, gx1, gy1), fill=INK, width=int(5 * k) or 2)
            d.line((x0 + 40 * k, y - 230 * k, x0 + w - 140 * k, y - 230 * k), fill=INK, width=int(5 * k) or 2)
            d.text((x0 + (w - 100 * k) / 2, y - 260 * k), "PUSH", font=F(26 * k), fill=(250, 230, 230), anchor="mm")
            return
        box(d, x0, y0, w, h, 30 * k, (200, 40, 50), int(18 * k), int(5 * k) or 2)
        d.rectangle((gx0, gy0, gx1, gy1), fill=(40, 52, 70), outline=INK, width=int(5 * k) or 2)
        cols = [(230, 60, 60), (60, 130, 230), (90, 190, 90), (250, 160, 40)]
        cw = (gx1 - gx0) / 4; rh = (gy1 - gy0) / 4
        for r_ in range(4):
            for c_ in range(4):
                if r_ == 3 and c_ == 1 and kw.get("taken", 0) >= 1:
                    continue
                cx_, cy_ = gx0 + cw * (c_ + 0.5), gy0 + rh * (r_ + 0.55)
                can(img, cx_, cy_, 0.55 * k, cols[(r_ + c_) % 4], label=False)
            d.line((gx0, gy0 + rh * (r_ + 1) - 4 * k, gx1, gy0 + rh * (r_ + 1) - 4 * k), fill=(150, 160, 175), width=int(6 * k) or 2)
        d.rectangle((gx0 + 6 * k, gy0 + 6 * k, gx0 + 40 * k, gy1 - 6 * k), fill=(90, 110, 140))   # glass shine
        px0 = x0 + w - 105 * k
        d.rounded_rectangle((px0, y0 + 80 * k, px0 + 80 * k, y0 + 150 * k), int(8 * k), fill=(30, 200, 120), outline=INK, width=int(3 * k) or 1)
        for i in range(9):
            bx_, by_ = px0 + 8 * k + (i % 3) * 24 * k, y0 + 180 * k + (i // 3) * 30 * k
            d.rounded_rectangle((bx_, by_, bx_ + 18 * k, by_ + 22 * k), int(4 * k), fill=(230, 230, 235), outline=INK, width=max(1, int(2 * k)))
        d.rectangle((px0 + 20 * k, y0 + 300 * k, px0 + 60 * k, y0 + 380 * k), fill=(20, 20, 26), outline=INK, width=int(3 * k) or 1)
        d.rectangle((x0 + 40 * k, y - 230 * k, x0 + w - 140 * k, y - 110 * k), fill=(18, 18, 24), outline=INK, width=int(5 * k) or 2)  # tray
        d.text((x0 + (w - 100 * k) / 2, y - 260 * k), "PUSH", font=F(26 * k), fill=(250, 230, 230), anchor="mm")
        return
    if kind == "can":
        return can(img, x, y, k, tuple(kw.get("col", (230, 60, 60))), rot=kw.get("rot", 0))
    if kind == "bottle":
        return bottle(img, x, y, k, kw.get("rot", 0))
    if kind == "crate":     # cardboard box, (x, y) = bottom centre
        w, h = 260 * k, 230 * k
        box(d, x - w / 2, y - h, w, h, 40 * k, (205, 160, 100), int(6 * k), int(5 * k) or 2)
        d.rectangle((x - 18 * k, y - h, x + 18 * k, y - h * 0.45), fill=(225, 200, 150))
        d.line((x - w * 0.3, y - h * 0.3, x - w * 0.1, y - h * 0.3), fill=(150, 110, 60), width=int(4 * k) or 1)
        return
    if kind == "reach":     # Buddy's arm reaching down from the top of the frame, (x, y) = hand centre
        box(d, x - 60 * k, y - 900 * k, 120 * k, 820 * k, 22 * k, HOOD, int(10 * k))
        box(d, x - 55 * k, y - 85 * k, 110 * k, 100 * k, 18 * k, SKIN, int(12 * k))
        return
    if kind == "price":  # small tag
        d.rounded_rectangle((x - 70 * k, y - 34 * k, x + 70 * k, y + 34 * k), 12, fill="white", outline=INK, width=4)
        d.text((x, y), kw.get("text", "$1"), font=F(44 * k), fill=INK, anchor="mm")


def can(img, x, y, k=1.0, col=(230, 60, 60), label=True, rot=0):
    """Soda can of our own made-up brand FIZZ."""
    w, h = 70 * k, 120 * k; pad = int(20 * k + 4)
    L = Image.new("RGBA", (int(w + 2 * pad), int(h + 2 * pad)), (0, 0, 0, 0)); d = ImageDraw.Draw(L); cx, cy = L.width / 2, L.height / 2
    ow = max(2, int(4 * k))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(12 * k), fill=col, outline=INK, width=ow)
    d.ellipse((cx - w / 2 + 3 * k, cy - h / 2 - 6 * k, cx + w / 2 - 3 * k, cy - h / 2 + 10 * k), fill=(200, 205, 215), outline=INK, width=max(1, ow - 1))
    d.rectangle((cx - w / 2 + 10 * k, cy - h / 2 + 18 * k, cx - w / 2 + 20 * k, cy + h / 2 - 18 * k), fill=shade(col, 1.3))
    if label and k > 0.6:
        d.text((cx + 4 * k, cy), "FIZZ", font=F(22 * k), fill="white", anchor="mm", stroke_width=max(1, int(2 * k)), stroke_fill=INK)
    if rot:
        L = L.rotate(rot, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(L, (int(x - L.width / 2), int(y - L.height / 2)))


def bottle(img, x, y, k=1.0, rot=0.0):
    """Plastic water bottle (centre at x, y; rot in degrees, counter-clockwise)."""
    w, h = 80 * k, 230 * k; pad = int(40 * k + 4)
    L = Image.new("RGBA", (int(w + 2 * pad), int(h + 2 * pad)), (0, 0, 0, 0)); d = ImageDraw.Draw(L); cx, cy = L.width / 2, L.height / 2
    ow = max(2, int(4 * k)); top = cy - h / 2
    d.rounded_rectangle((cx - w / 2, top + 50 * k, cx + w / 2, cy + h / 2), int(16 * k), fill=(200, 230, 250), outline=INK, width=ow)
    d.polygon([(cx - w / 2 + 2 * k, top + 62 * k), (cx - 16 * k, top + 22 * k), (cx + 16 * k, top + 22 * k), (cx + w / 2 - 2 * k, top + 62 * k)], fill=(200, 230, 250), outline=INK)
    d.rounded_rectangle((cx - 18 * k, top, cx + 18 * k, top + 24 * k), int(5 * k), fill=(40, 110, 220), outline=INK, width=ow)
    d.rectangle((cx - w / 2 + 2 * k, cy + h / 2 - 90 * k, cx + w / 2 - 2 * k, cy + h / 2 - 2 * k), fill=(120, 180, 240))   # water
    d.rectangle((cx - w / 2 + 2 * k, top + 90 * k, cx + w / 2 - 2 * k, top + 130 * k), fill="white", outline=INK, width=max(1, ow - 1))
    d.text((cx, top + 110 * k), "WATER", font=F(16 * k), fill=(40, 110, 220), anchor="mm")
    if rot:
        L = L.rotate(rot, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(L, (int(x - L.width / 2), int(y - L.height / 2)))


BAG = (40, 120, 220); BAG_BAND = (255, 214, 64); CHIP = (246, 196, 72)


def chip(img, x, y, k=1.0, rot=0.0):
    """One wavy potato chip (original prop)."""
    d = ImageDraw.Draw(img); pts = []
    for i in range(12):
        a = math.radians(i * 30 + rot); r = 34 * k * (1 + 0.12 * math.sin(i * 2.3))
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r * 0.78))
    d.polygon(pts, fill=CHIP, outline=INK, width=max(2, int(4 * min(1, k))))
    d.arc((x - 18 * k, y - 10 * k, x + 14 * k, y + 14 * k), 200, 320, fill=shade(CHIP, 0.8), width=max(1, int(3 * k)))


def bag(img, x, y, k=1.0, puff=1.0, open_=0, rot=0.0, label="CRUNCHOS", full=0):
    """Our own snack bag, centred on (x, y). puff 1 = fat pillow of air, 0 = flat and wrinkled; open_ tears the top."""
    w, h = 250 * k * (0.78 + 0.22 * min(puff, 1.3)), 330 * k * (0.88 + 0.12 * min(puff, 1.3)); pad = int(90 * k + (60 * k if full else 0))
    L = Image.new("RGBA", (int(w + 2 * pad), int(h + 2 * pad)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx, cy = L.width / 2, L.height / 2; bulge = (puff - 0.45) * 60 * k
    side = lambda sx: [(cx + sx * (w / 2 + bulge * math.sin(math.pi * u)) + (0 if puff > 0.5 else sx * 8 * k * math.sin(u * 19)),
                        cy - h / 2 + u * h) for u in [i / 16 for i in range(17)]]
    pts = side(1) + side(-1)[::-1]
    d.polygon(pts, fill=BAG, outline=INK, width=int(5 * k) or 2)
    d.polygon([(cx + w * 0.12, cy - h * 0.42), (cx + w * 0.3, cy - h * 0.4), (cx + w * 0.22, cy + h * 0.3), (cx + w * 0.06, cy + h * 0.25)],
              fill=shade(BAG, 1.25))   # shine
    for yy, torn in ((cy - h / 2, open_), (cy + h / 2, 0)):   # crimped seals (top one torn when open)
        n = 12
        if torn:
            zz = [(cx - w / 2 + i * w / n, yy + (14 * k if i % 2 else -4 * k)) for i in range(n + 1)]
            d.polygon(zz + [(cx + w / 2 - 20 * k, yy + 30 * k), (cx - w / 2 + 20 * k, yy + 30 * k)], fill=(20, 20, 30))
            d.line(zz, fill=INK, width=int(4 * k) or 2)
        else:
            d.rectangle((cx - w / 2 - 4 * k, yy - 16 * k, cx + w / 2 + 4 * k, yy + 16 * k), fill=shade(BAG, 0.8), outline=INK, width=int(4 * k) or 2)
            for i in range(n + 1):
                xx = cx - w / 2 + i * w / n
                d.line((xx, yy - 16 * k, xx, yy + 16 * k), fill=INK, width=max(1, int(2 * k)))
    by = cy - h * 0.12
    d.rounded_rectangle((cx - w * 0.46, by - 46 * k, cx + w * 0.46, by + 46 * k), int(16 * k), fill=BAG_BAND, outline=INK, width=int(4 * k) or 2)
    f = F(44 * k)
    while f.getlength(label) > w * 0.86 and f.size > 8:
        f = F(f.size - 2)
    d.text((cx, by), label, font=f, fill=(220, 40, 40), anchor="mm", stroke_width=int(3 * k), stroke_fill=INK)
    chip(L, cx - w * 0.1, cy + h * 0.22, 1.2 * k, 10); chip(L, cx + w * 0.16, cy + h * 0.25, 1.0 * k, 70)
    for i in range(int(full)):   # chips heaped above the open top
        row = i // 5; col = i % 5
        chip(L, cx - w * 0.36 + col * w * 0.18 + (row % 2) * w * 0.09, cy - h / 2 + 6 * k - row * 26 * k - (col % 2) * 8 * k, 1.05 * k, i * 47)
    if puff < 0.5:   # wrinkles
        for i in range(5):
            xx = cx - w * 0.35 + i * w * 0.17
            d.line((xx, cy - h * 0.38, xx + 12 * k, cy - h * 0.2, xx - 8 * k, cy - h * 0.05), fill=shade(BAG, 0.6), width=int(4 * k) or 2)
    if rot:
        L = L.rotate(rot, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(L, (int(x - L.width / 2), int(y - L.height / 2)))


def sfx_word(img, text, x, y, s=1.0, a=1.0, rot=-8, col=(255, 214, 64)):
    """Comic SFX word ("CLANK!", "BRRR", "CHOMP") that punches in."""
    if a <= 0:
        return
    f = F(int(110 * s * (1 + 0.4 * (1 - a))))
    tw = int(f.getlength(text) + 80); th = int(f.size * 1.6)
    lay = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((tw / 2, th / 2), text, font=f, fill=col, anchor="mm", stroke_width=int(10 * s), stroke_fill=INK)
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))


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
    elif kind == "frost":
        for i, (dx, dy) in enumerate([(0, 0), (-120, 60), (110, 40), (-60, -70), (70, -60)]):
            cx, cy, r = x + dx * s, y + dy * s, 18 * s
            for ang in (0, 60, 120):
                ra = math.radians(ang + 20 * a)
                d.line((cx - math.cos(ra) * r, cy - math.sin(ra) * r, cx + math.cos(ra) * r, cy + math.sin(ra) * r), fill=(150, 210, 255), width=int(6 * s))
    elif kind == "clank":
        for i in range(10):
            ra = math.radians(i * 36)
            d.line((x + math.cos(ra) * 30 * s, y + math.sin(ra) * 30 * s, x + math.cos(ra) * 80 * s * (0.7 + 0.3 * a), y + math.sin(ra) * 80 * s * (0.7 + 0.3 * a)), fill=(255, 220, 60), width=int(8 * s))
    elif kind == "crumbs":
        for i in range(8):
            ra = math.radians(i * 47 + 10); rr = (40 + 50 * a) * s
            cx, cy = x + math.cos(ra) * rr, y + math.sin(ra) * rr * 0.7
            d.ellipse((cx - 9 * s, cy - 9 * s, cx + 9 * s, cy + 9 * s), fill=(250, 240, 210) if i % 2 else (250, 160, 180), outline=INK, width=3)
    elif kind == "notes":   # whistling: two music notes drifting up
        for i, (dx, dy) in enumerate([(0, 0), (60, -50)]):
            nx, ny = x + dx * s, y + dy * s - 20 * a * s
            d.ellipse((nx - 16 * s, ny - 11 * s, nx + 16 * s, ny + 11 * s), fill=INK)
            d.line((nx + 14 * s, ny, nx + 14 * s, ny - 60 * s), fill=INK, width=int(6 * s))
            d.line((nx + 14 * s, ny - 60 * s, nx + 36 * s, ny - 44 * s), fill=INK, width=int(6 * s))
    elif kind in ("!", "?", "!?", "..."):
        f = F(110 * s)
        d.text((x, y), kind, font=f, fill=(255, 214, 64), anchor="mm", stroke_width=int(9 * s), stroke_fill=INK)


def set_room(img, kind="kitchen"):
    from tools.skit import world
    if kind in world.SETS:
        return world.SETS[kind](img)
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


def caption_ticks(img, ticks, on, y=290, on_col=(90, 230, 100)):
    """Capybluh-style price ladder on top: all labels white, the current one green and bigger."""
    d = ImageDraw.Draw(img); W = img.size[0]
    fs = [F(86 if i == on else 60) for i in range(len(ticks))]
    total = sum(f.getlength(t) for f, t in zip(fs, ticks)) + 40 * (len(ticks) - 1)
    x = W / 2 - total / 2
    for i, (t, f) in enumerate(zip(ticks, fs)):
        col = tuple(on_col) if i == on else ((255, 255, 255) if i < on else (255, 255, 255, 120))
        d.text((x, y), t, font=f, fill=col, anchor="lm", stroke_width=8, stroke_fill=INK)
        x += f.getlength(t) + 40


def subcap(img, text, y, size=64, col=(140, 235, 120)):
    """Second caption line (the activity under the title), channel green."""
    caption(img, text, y=y, size=size, col=col)


def caption(img, text, y=380, size=78, col=(255, 255, 255)):
    d = ImageDraw.Draw(img); W = img.size[0]
    while size > 40 and F(size).getlength(text) > W - 120:
        size -= 4
    d.text((W / 2, y), text, font=F(size), fill=col, anchor="mm", stroke_width=9, stroke_fill=INK)

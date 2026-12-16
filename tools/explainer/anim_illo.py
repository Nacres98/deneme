"""Illustrated scenes ("illo"): every shot is a full cartoon illustration with thick dark outlines, a detailed set
(store, office, street...), blocky box-head people and labelled props, like an editorial comic panel.
Motion = slow camera push/pan + elements that pop in on narration anchors. Static layers are drawn once per scene
at 2x and cached, so frames are cheap.
Continuous motion (Shorts, since 2026-12-15): give a prop or person "live": true and/or "anim": [moves] and it is redrawn
every frame with its parameters interpolated (see _anim_kw: x, y, s and each prop's own knobs, e.g. xsec explode/air/crack,
window fog/ring, cereal fill/shake, wind th/speed, coins drop); live props also get t (clouds drift, wind flows, jets bob).
"cam": {"keys": [{"zoom", "x", "y"}, {"at": i | "t0": s, "dur": s, "zoom", "x", "y"}, ...]} is a smooth camera path; scenes with
live elements or camera keys render on the 2x world, so deep zooms stay sharp, and labels stay in screen space
(a label's "until": anchor index makes it leave).

visual = {"type": "illo", "set": "lobby", "tint": None,
          "people": [{"x": 0.3, "h": 0.55, "base": 0.93, "look": "host", "pose": "point", "expr": "happy", "hold": "popcorn",
                      "at": None}],             # at: anchor index -> person pops in then
          "props": [{"kind": "money", "x": 0.7, "y": 0.8, "s": 1.0, "at": None, ...}],
          "labels": [{"text": "NO STUDIO CUT", "x": 0.7, "y": 0.2, "at": 1, "arrow": [0.6, 0.5], "style": "tag|sign|note|burst"}],
          "board": {"kind": "bars|line|big|split|list", ...},   # chart drawn on the set's screen/board (office/boardroom sets)
          "headline": [["THE MOVIE", "w"], ["ISN'T THE PRODUCT", "y"]],
          "cam": {"zoom": 1.08, "x": 0.5, "y": 0.5, "move": "push|pull|pan|still", "x0": 0.4}}
"""
import math
import random
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from tools.explainer.anim import F, clamp, ease, appear, ET
from tools.shorts.style import FONTS

SS = 2  # supersampling for the static layers
INK = (28, 26, 34)
WHITE = (255, 255, 255)
PAPER = (250, 246, 236)
RED = (226, 54, 54)
GREEN = (60, 168, 84)
MONEY = (118, 186, 110)
MONEY_D = (78, 140, 74)
YELLOW = (255, 206, 54)
BLUE = (52, 120, 210)
NAVY = (36, 48, 84)
WOOD = (150, 98, 58)
WOOD_L = (190, 132, 82)
GREY = (150, 150, 158)
SKINS = {"1": (255, 224, 196), "2": (241, 194, 150), "3": (214, 160, 112), "4": (176, 118, 76), "5": (126, 82, 52), "w": (246, 246, 246), "s": (64, 56, 92)}
COLS = {"w": WHITE, "y": YELLOW, "r": RED, "g": (110, 220, 120), "b": (120, 190, 255), "k": INK}


@lru_cache(None)
def FH(size):  # condensed comic headline font
    return ImageFont.truetype(str(FONTS / "BigShoulders-Bold.ttf"), int(size))


# ------------------------------------------------------------------ primitives (k = pixels per 1080p pixel)
class RecDraw(ImageDraw.ImageDraw):
    """ImageDraw that remembers where text was written (normalized boxes), so pop-in labels can avoid covering it."""
    rects = None

    def text(self, xy, text, *a, **kw):
        if self.rects is not None and str(text).strip():
            try:
                b = self.textbbox(xy, text, font=kw.get("font"), anchor=kw.get("anchor"), stroke_width=kw.get("stroke_width", 0))
                W, H = self.im.size
                self.rects.append((b[0] / W, b[1] / H, b[2] / W, b[3] / H, str(text)[:24]))
            except Exception:
                pass
        return super().text(xy, text, *a, **kw)


class Pen:
    def __init__(self, img, k, record=None):
        self.img, self.k = img, k
        self.d = RecDraw(img, "RGBA")
        self.d.rects = record
        self.heads = []
        self.W, self.H = img.size
        self.ow = max(2, int(5.5 * k))

    def X(self, x):
        return x * self.W

    def Y(self, y):
        return y * self.H

    def box(self, x0, y0, x1, y1, fill, r=0, ow=None, outline=INK):
        fill = tuple(fill) if isinstance(fill, list) else fill
        ow = self.ow if ow is None else ow
        b = (self.X(x0), self.Y(y0), self.X(x1), self.Y(y1))
        if b[2] - b[0] < 1 or b[3] - b[1] < 1:
            return
        if r:
            self.d.rounded_rectangle(b, radius=min(r * self.k, (b[2] - b[0]) / 2, (b[3] - b[1]) / 2), fill=fill, outline=outline, width=ow)
        else:
            self.d.rectangle(b, fill=fill, outline=outline, width=ow)

    def pbox(self, x0, y0, x1, y1, fill, r=0, ow=None):  # pixel coords
        fill = tuple(fill) if isinstance(fill, list) else fill
        ow = self.ow if ow is None else ow
        if x1 - x0 < 1 or y1 - y0 < 1:
            return
        if r:
            self.d.rounded_rectangle((x0, y0, x1, y1), radius=min(r, (x1 - x0) / 2, (y1 - y0) / 2), fill=fill, outline=INK, width=ow)
        else:
            self.d.rectangle((x0, y0, x1, y1), fill=fill, outline=INK, width=ow)

    def oval(self, x0, y0, x1, y1, fill, ow=None):
        fill = tuple(fill) if isinstance(fill, list) else fill
        self.d.ellipse((self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)), fill=fill, outline=INK, width=self.ow if ow is None else ow)

    def poly(self, pts, fill, ow=None):
        fill = tuple(fill) if isinstance(fill, list) else fill
        P = [(self.X(x), self.Y(y)) for x, y in pts]
        self.d.polygon(P, fill=fill)
        self.d.line(P + [P[0]], fill=INK, width=self.ow if ow is None else ow, joint="curve")

    def line(self, pts, w=1.0, fill=INK):
        fill = tuple(fill) if isinstance(fill, list) else fill
        self.d.line([(self.X(x), self.Y(y)) for x, y in pts], fill=fill, width=max(1, int(self.ow * w)), joint="curve")

    def text(self, x, y, s, size, fill=INK, font=None, anchor="mm", stroke=0, sfill=INK):
        f = font or F(size * self.k, "Black")
        self.d.text((self.X(x), self.Y(y)), s, font=f, fill=fill, anchor=anchor, stroke_width=int(stroke * self.k), stroke_fill=sfill)

    def fit(self, s, maxw, size, weight="Black", head=False):
        size *= self.k
        f = FH(size) if head else F(size, weight)
        while f.getlength(s) > maxw * self.W and size > 8:
            size -= 2
            f = FH(size) if head else F(size, weight)
        return f


def shade(c, k=0.8):
    return tuple(int(v * k) for v in c[:3])


def tint(c, k=1.2):
    return tuple(min(255, int(v * k)) for v in c[:3])


# ------------------------------------------------------------------ people (original box-head cast)
LOOKS = {
    # --- channel narrators (same character in every video of the channel) ---
    # Behind The Price: "Max", the price detective: orange beanie, round glasses, teal hoodie, gold "$" badge
    "host": {"name": "Max", "skin": "2", "hat": "beanie", "hatc": (240, 128, 48), "glasses": True, "top": "hoodie", "topc": (40, 160, 160),
             "pants": (60, 70, 96), "acc": ("badge",), "badgec": YELLOW, "badget": "$"},
    # Runway Logic: "Juno", the flight nerd: aviator goggles up, brown bomber jacket with fur collar, red scarf
    "juno": {"name": "Juno", "skin": "4", "hair": "short", "hairc": (26, 22, 20), "top": "bomber", "topc": (150, 92, 50), "pants": (196, 170, 120),
             "acc": ("goggles", "scarf"), "scarfc": RED},
    # Plot Twist You: "Kai" (you), the hero of every story: spiky hair, yellow hoodie
    "kai": {"name": "Kai", "skin": "3", "hair": "spiky", "hairc": (34, 28, 26), "top": "hoodie", "topc": (250, 196, 40), "pants": (60, 90, 160), "small": True},
    "mira": {"name": "Mira", "skin": "1", "hair": "long", "hairc": (30, 26, 30), "top": "cardigan", "topc": (120, 90, 200), "pants": (50, 50, 66),
             "acc": ("headphones",), "small": True},
    "ollie": {"name": "Ollie", "skin": "1", "hair": "curly", "hairc": (220, 120, 50), "glasses": True, "top": "tee", "topc": (90, 190, 120), "pants": (70, 70, 90), "small": True},
    "brick": {"name": "Brick", "skin": "2", "hair": "short", "hairc": (110, 70, 40), "top": "tee", "topc": RED, "pants": (50, 60, 90), "small": True},
    "zara": {"name": "Zara", "skin": "4", "hair": "pony", "hairc": (30, 22, 20), "top": "tee", "topc": (240, 110, 160), "pants": (70, 60, 110), "small": True},
    "teacher": {"name": "Teacher", "skin": "2", "hair": "side", "hairc": (90, 60, 40), "glasses": True, "top": "sweater" if False else "shirt", "topc": (170, 200, 230), "pants": (80, 80, 96)},
    "atc": {"skin": "2", "hair": "short", "hairc": (60, 40, 30), "top": "shirt", "topc": (170, 200, 230), "pants": (60, 64, 80), "acc": ("headphones",)},
    "atc2": {"skin": "5", "hair": "pony", "hairc": (20, 18, 18), "top": "polo", "topc": (60, 90, 150), "pants": (50, 50, 60), "acc": ("headphones",)},
    "pilot": {"skin": "1", "hair": "side", "hairc": (120, 80, 40), "hat": "visor", "hatc": NAVY, "top": "suit", "topc": NAVY, "tie": (30, 30, 36), "pants": NAVY},
    "suit": {"skin": "1", "hair": "side", "hairc": (70, 50, 40), "top": "suit", "topc": NAVY, "tie": RED, "pants": NAVY},
    "suit2": {"skin": "4", "hair": "short", "hairc": (30, 26, 24), "top": "suit", "topc": (64, 64, 72), "tie": BLUE, "pants": (64, 64, 72)},
    "exec": {"skin": "1", "hair": "bald", "top": "suit", "topc": (30, 30, 36), "tie": (200, 160, 40), "pants": (30, 30, 36), "mustache": True},
    "worker": {"skin": "3", "hat": "visor", "hatc": RED, "top": "polo", "topc": RED, "apron": True, "pants": (40, 40, 48)},
    "worker2": {"skin": "1", "hair": "pony", "hairc": (150, 80, 40), "hat": "visor", "hatc": RED, "top": "polo", "topc": RED, "apron": True, "pants": (40, 40, 48)},
    "fan": {"skin": "2", "hair": "curly", "hairc": (40, 30, 26), "top": "tee", "topc": (230, 90, 120), "pants": (70, 90, 150)},
    "fan2": {"skin": "5", "hair": "short", "hairc": (20, 18, 18), "top": "jacket", "topc": (90, 120, 60), "pants": (50, 50, 60)},
    "fan3": {"skin": "1", "hair": "long", "hairc": (220, 180, 90), "top": "tee", "topc": (110, 90, 200), "pants": (60, 60, 80)},
    "kid": {"skin": "3", "hair": "short", "hairc": (40, 30, 26), "top": "tee", "topc": (250, 190, 40), "pants": (60, 90, 150), "small": True},
    "old": {"skin": "1", "hat": "fedora", "hatc": (90, 70, 50), "top": "suit", "topc": (110, 90, 70), "tie": (120, 30, 30), "pants": (90, 75, 60)},
    "oldlady": {"skin": "1", "hat": "cloche", "hatc": (150, 60, 70), "top": "coat", "topc": (170, 120, 90), "pants": (120, 90, 70)},
    "seller": {"skin": "2", "hat": "paper", "hatc": WHITE, "top": "shirt", "topc": WHITE, "apron": True, "pants": (70, 60, 50), "mustache": True},
}


def person(p, x, base, h, look="host", pose="idle", expr="happy", hold=None, face=1):
    """Box-head person standing on `base` (fractions of the canvas), total height h (fraction of canvas height)."""
    L = LOOKS[look] if isinstance(look, str) else look
    if L.get("small"):
        h *= 0.78
    H = p.H * h; cx = p.X(x); by = p.Y(base)
    u = H / 100.0  # body unit
    ow = max(2, int(p.ow * min(1.0, h / 0.45)))
    skin = SKINS[L.get("skin", "1")]
    topc = L.get("topc", BLUE); pants = L.get("pants", NAVY)
    # proportions: head 34, torso 32, legs 30
    hw, hh = 36 * u, 34 * u
    hy0 = by - H; hy1 = hy0 + hh
    ty0 = hy1 + 1 * u; ty1 = ty0 + 33 * u
    tw = 34 * u
    ly1 = by
    # legs + shoes
    lw = 13 * u
    for s in (-1, 1):
        lx = cx + s * 8.5 * u
        p.pbox(lx - lw / 2, ty1 - 4 * u, lx + lw / 2, ly1 - 4 * u, pants, ow=ow)
        p.pbox(lx - lw / 2 - 1.5 * u + (2 * u if s > 0 else -2 * u) * 0, ly1 - 6 * u, lx + lw / 2 + 2 * u * s, ly1, (46, 40, 40), r=3 * u, ow=ow)
    # arms (behind torso for idle); pose decides angles
    def arm(side, kind):
        sx = cx + side * (tw / 2 - 1 * u); sy = ty0 + 4 * u
        aw = 10 * u
        if kind == "down":
            p.pbox(sx - aw / 2 + side * 3 * u, sy, sx + aw / 2 + side * 3 * u, sy + 26 * u, topc, r=4 * u, ow=ow)
            p.pbox(sx - aw / 2 + side * 3 * u, sy + 24 * u, sx + aw / 2 + side * 3 * u, sy + 31 * u, skin, r=3 * u, ow=ow)
            return (sx + side * 3 * u, sy + 28 * u)
        if kind == "up":  # raised to the side (point / wave)
            ex, ey = sx + side * 22 * u, sy - 14 * u
            p.d.line((sx, sy + 3 * u, ex, ey), fill=INK, width=int(aw + 2 * ow))
            p.d.line((sx, sy + 3 * u, ex, ey), fill=topc, width=int(aw))
            p.d.ellipse((ex - 6 * u, ey - 6 * u, ex + 6 * u, ey + 6 * u), fill=skin, outline=INK, width=ow)
            return (ex, ey)
        if kind == "out":  # pointing sideways
            ex, ey = sx + side * 28 * u, sy + 2 * u
            p.d.line((sx, sy + 3 * u, ex, ey), fill=INK, width=int(aw + 2 * ow))
            p.d.line((sx, sy + 3 * u, ex, ey), fill=topc, width=int(aw))
            p.d.ellipse((ex - 5.5 * u, ey - 5.5 * u, ex + 5.5 * u, ey + 5.5 * u), fill=skin, outline=INK, width=ow)
            p.d.line((ex + side * 3 * u, ey, ex + side * 10 * u, ey - 1 * u), fill=INK, width=int(4.5 * u) + ow)
            p.d.line((ex + side * 3 * u, ey, ex + side * 10 * u, ey - 1 * u), fill=skin, width=int(4.5 * u))
            return (ex, ey)
        if kind == "front":  # holding something in front of the belly
            ex, ey = cx + side * 6 * u, ty0 + 20 * u
            p.d.line((sx, sy + 3 * u, ex, ey), fill=INK, width=int(aw + 2 * ow))
            p.d.line((sx, sy + 3 * u, ex, ey), fill=topc, width=int(aw))
            p.d.ellipse((ex - 5.5 * u, ey - 5.5 * u, ex + 5.5 * u, ey + 5.5 * u), fill=skin, outline=INK, width=ow)
            return (ex, ey)
        if kind == "chin":
            ex, ey = cx + side * 9 * u, hy1 - 3 * u
            p.d.line((sx, sy + 3 * u, sx + side * 4 * u, ty0 + 18 * u), fill=INK, width=int(aw + 2 * ow))
            p.d.line((sx, sy + 3 * u, sx + side * 4 * u, ty0 + 18 * u), fill=topc, width=int(aw))
            p.d.line((sx + side * 4 * u, ty0 + 18 * u, ex, ey + 3 * u), fill=INK, width=int(aw + 2 * ow))
            p.d.line((sx + side * 4 * u, ty0 + 18 * u, ex, ey + 3 * u), fill=topc, width=int(aw))
            return (ex, ey)
        if kind == "shrug":
            ex, ey = sx + side * 20 * u, sy - 6 * u
            p.d.line((sx, sy + 3 * u, sx + side * 12 * u, sy + 14 * u), fill=INK, width=int(aw + 2 * ow))
            p.d.line((sx, sy + 3 * u, sx + side * 12 * u, sy + 14 * u), fill=topc, width=int(aw))
            p.d.line((sx + side * 12 * u, sy + 14 * u, ex, ey), fill=INK, width=int(aw + 2 * ow))
            p.d.line((sx + side * 12 * u, sy + 14 * u, ex, ey), fill=topc, width=int(aw))
            p.d.ellipse((ex - 5.5 * u, ey - 5.5 * u, ex + 5.5 * u, ey + 5.5 * u), fill=skin, outline=INK, width=ow)
            return (ex, ey)
        return None

    poses = {"idle": ("down", "down"), "point": ("down", "out"), "pointl": ("out", "down"), "wave": ("down", "up"),
             "hold": ("front", "front"), "think": ("down", "chin"), "shrug": ("shrug", "shrug"), "cheer": ("up", "up"),
             "present": ("down", "up"), "holdpoint": ("front", "out")}
    left, right = poses.get(pose, ("down", "down"))
    if face < 0:
        left, right = right, left
    # back arms first if they go "down" (drawn after torso otherwise)
    torso = lambda: _torso(p, L, cx, ty0, ty1, tw, u, topc, skin, ow)
    torso()
    hands = {-1: arm(-1, left), 1: arm(1, right)}
    # head
    p.pbox(cx - hw / 2, hy0, cx + hw / 2, hy1, skin, r=7 * u, ow=ow)
    _hair_hat(p, L, cx, hy0, hy1, hw, u, ow, skin)
    _face(p, L, cx, hy0, hy1, hw, u, ow, expr, face)
    _acc(p, L, cx, hy0, hy1, hw, u, ow, ty0, tw)
    p.heads.append(((cx - hw / 2) / p.W, (hy0 - 6 * u) / p.H, (cx + hw / 2) / p.W, hy1 / p.H, L.get("name", "person")))
    if hold:
        hx = (hands[-1][0] + hands[1][0]) / 2 if left == "front" and right == "front" else (hands[1] or hands[-1])[0]
        hy = (hands[1] or hands[-1])[1]
        prop(p, hold, hx / p.W, hy / p.H, h / 0.5 * 0.9)
    return {"head": (cx, hy0, hw), "hand": hands[1] or hands[-1]}


def _torso(p, L, cx, ty0, ty1, tw, u, topc, skin, ow):
    t = L.get("top", "tee")
    p.pbox(cx - tw / 2, ty0, cx + tw / 2, ty1, topc, r=6 * u, ow=ow)
    if t == "suit":
        p.d.polygon([(cx - 7 * u, ty0 + ow), (cx + 7 * u, ty0 + ow), (cx, ty0 + 16 * u)], fill=WHITE)
        p.d.line([(cx - 7 * u, ty0), (cx, ty0 + 16 * u), (cx + 7 * u, ty0)], fill=INK, width=ow)
        tie = L.get("tie", RED)
        p.d.polygon([(cx - 2.5 * u, ty0 + 3 * u), (cx + 2.5 * u, ty0 + 3 * u), (cx + 3.5 * u, ty0 + 17 * u), (cx, ty0 + 21 * u), (cx - 3.5 * u, ty0 + 17 * u)], fill=tie, outline=INK)
        p.d.line([(cx - 7 * u, ty0), (cx - 3 * u, ty1 - 2 * u)], fill=shade(topc, 0.6), width=max(1, ow // 2))
        p.d.line([(cx + 7 * u, ty0), (cx + 3 * u, ty1 - 2 * u)], fill=shade(topc, 0.6), width=max(1, ow // 2))
    elif t == "hoodie":
        p.d.rounded_rectangle((cx - 9 * u, ty0 + 18 * u, cx + 9 * u, ty0 + 27 * u), radius=3 * u, outline=shade(topc, 0.6), width=max(1, ow // 2))
        p.d.line((cx - 3 * u, ty0 + 2 * u, cx - 3 * u, ty0 + 10 * u), fill=WHITE, width=max(2, int(1.6 * u)))
        p.d.line((cx + 3 * u, ty0 + 2 * u, cx + 3 * u, ty0 + 10 * u), fill=WHITE, width=max(2, int(1.6 * u)))
    elif t == "polo":
        p.d.polygon([(cx - 6 * u, ty0 + ow), (cx + 6 * u, ty0 + ow), (cx, ty0 + 8 * u)], fill=tint(topc, 1.25), outline=INK)
    elif t == "jacket":
        p.d.rectangle((cx - 5 * u, ty0 + ow, cx + 5 * u, ty1 - ow), fill=(235, 235, 235))
        p.d.line((cx - 5 * u, ty0, cx - 5 * u, ty1), fill=INK, width=ow); p.d.line((cx + 5 * u, ty0, cx + 5 * u, ty1), fill=INK, width=ow)
    elif t == "bomber":
        p.d.rectangle((cx - 1.5 * u, ty0 + 6 * u, cx + 1.5 * u, ty1 - ow), fill=(200, 200, 200))
        p.d.line((cx, ty0 + 6 * u, cx, ty1), fill=INK, width=max(1, ow // 2))
        for sx in (-1, 1):  # fur collar
            p.d.polygon([(cx + sx * 2 * u, ty0 + 1 * u), (cx + sx * 15 * u, ty0 + 1 * u), (cx + sx * 5 * u, ty0 + 12 * u)], fill=(236, 220, 190), outline=INK, width=ow)
        p.d.rectangle((cx - tw / 2 + ow, ty1 - 5 * u, cx + tw / 2 - ow, ty1 - ow), fill=shade(topc, 0.8))
    elif t == "cardigan":
        p.d.rectangle((cx - 5 * u, ty0 + ow, cx + 5 * u, ty1 - ow), fill=WHITE)
        p.d.line((cx - 5 * u, ty0, cx - 5 * u, ty1), fill=INK, width=ow); p.d.line((cx + 5 * u, ty0, cx + 5 * u, ty1), fill=INK, width=ow)
    elif t == "coat":
        for yy in (10, 18, 26):
            p.d.ellipse((cx - 1.6 * u, ty0 + yy * u, cx + 1.6 * u, ty0 + (yy + 3.2) * u), fill=INK)
    elif t == "shirt":
        p.d.line((cx, ty0 + 3 * u, cx, ty1 - 2 * u), fill=shade(topc, 0.7), width=max(1, ow // 2))
    if L.get("apron"):
        p.pbox(cx - tw / 2 + 4 * u, ty0 + 12 * u, cx + tw / 2 - 4 * u, ty1 + 6 * u, (250, 250, 250) if topc != WHITE else (70, 60, 50), r=3 * u, ow=ow)


def _acc(p, L, cx, hy0, hy1, hw, u, ow, ty0, tw):
    a = L.get("acc", ())
    if "scarf" in a:
        sc = L.get("scarfc", RED)
        p.pbox(cx - tw / 2 + 1 * u, ty0 - 2 * u, cx + tw / 2 - 1 * u, ty0 + 6 * u, sc, r=4 * u, ow=ow)
        p.pbox(cx + 4 * u, ty0 + 3 * u, cx + 11 * u, ty0 + 20 * u, sc, r=3 * u, ow=ow)
    if "goggles" in a:  # aviator goggles pushed up on the forehead
        gy = hy0 + 4 * u
        p.d.rectangle((cx - hw / 2 - 1 * u, gy - 1.5 * u, cx + hw / 2 + 1 * u, gy + 1.5 * u), fill=(60, 44, 36), outline=INK, width=max(1, ow // 2))
        for sx in (-1, 1):
            gx = cx + sx * 7.5 * u
            p.d.ellipse((gx - 6.5 * u, gy - 5.5 * u, gx + 6.5 * u, gy + 5.5 * u), fill=(120, 80, 50), outline=INK, width=ow)
            p.d.ellipse((gx - 4.2 * u, gy - 3.4 * u, gx + 4.2 * u, gy + 3.4 * u), fill=(150, 210, 240), outline=INK, width=max(1, ow // 2))
            p.d.ellipse((gx - 2.5 * u, gy - 2.6 * u, gx - 0.5 * u, gy - 0.6 * u), fill=WHITE)
    if "headphones" in a:
        hc = L.get("phonec", WHITE)
        p.d.arc((cx - hw / 2 - 3 * u, hy0 - 8 * u, cx + hw / 2 + 3 * u, hy0 + 26 * u), 180, 360, fill=INK, width=int(4.5 * u) + ow)
        p.d.arc((cx - hw / 2 - 3 * u, hy0 - 8 * u, cx + hw / 2 + 3 * u, hy0 + 26 * u), 180, 360, fill=hc, width=int(4.5 * u))
        for sx in (-1, 1):
            ex = cx + sx * (hw / 2 + 1 * u)
            p.pbox(ex - 4.5 * u, hy0 + 9 * u, ex + 4.5 * u, hy0 + 22 * u, hc, r=3 * u, ow=ow)
    if "badge" in a:  # small round badge on the chest (narrator signature)
        bx, by = cx - tw / 2 + 9 * u, ty0 + 11 * u
        p.d.ellipse((bx - 4.5 * u, by - 4.5 * u, bx + 4.5 * u, by + 4.5 * u), fill=L.get("badgec", YELLOW), outline=INK, width=max(1, ow // 2))
        if L.get("badget"):
            p.d.text((bx, by), L["badget"], font=F(6.5 * u, "Black"), fill=INK, anchor="mm")


def _hair_hat(p, L, cx, hy0, hy1, hw, u, ow, skin):
    hair, hc = L.get("hair"), L.get("hairc", (40, 30, 26))
    if hair == "spiky":
        pts = [(cx - hw / 2 - 2 * u, hy0 + 8 * u)]
        n = 6
        for i in range(n + 1):
            xx = cx - hw / 2 - 2 * u + (hw + 4 * u) * i / n
            pts.append((xx, hy0 - (9 if i % 2 else 2) * u))
        pts.append((cx + hw / 2 + 2 * u, hy0 + 8 * u))
        p.d.polygon(pts, fill=hc, outline=INK, width=ow)
    if hair == "side":
        p.pbox(cx - hw / 2, hy0, cx + hw / 2, hy0 + 8 * u, hc, r=6 * u, ow=ow)
        p.pbox(cx - hw / 2, hy0 + 2 * u, cx - hw / 2 + 6 * u, hy0 + 15 * u, hc, r=3 * u, ow=ow)
    elif hair == "short":
        p.pbox(cx - hw / 2 - 1 * u, hy0 - 2 * u, cx + hw / 2 + 1 * u, hy0 + 7 * u, hc, r=5 * u, ow=ow)
    elif hair == "curly":
        for i in range(6):
            xx = cx - hw / 2 + i * hw / 5
            p.d.ellipse((xx - 5 * u, hy0 - 6 * u, xx + 5 * u, hy0 + 4 * u), fill=hc, outline=INK, width=ow)
        p.d.rectangle((cx - hw / 2 + ow, hy0 + 0 * u, cx + hw / 2 - ow, hy0 + 4 * u), fill=hc)
    elif hair == "long":
        p.pbox(cx - hw / 2 - 3 * u, hy0 - 2 * u, cx - hw / 2 + 6 * u, hy1 + 12 * u, hc, r=4 * u, ow=ow)
        p.pbox(cx + hw / 2 - 6 * u, hy0 - 2 * u, cx + hw / 2 + 3 * u, hy1 + 12 * u, hc, r=4 * u, ow=ow)
        p.pbox(cx - hw / 2 - 2 * u, hy0 - 3 * u, cx + hw / 2 + 2 * u, hy0 + 8 * u, hc, r=6 * u, ow=ow)
    elif hair == "pony":
        p.pbox(cx + hw / 2 - 2 * u, hy0 + 4 * u, cx + hw / 2 + 7 * u, hy0 + 22 * u, hc, r=4 * u, ow=ow)
        p.pbox(cx - hw / 2 - 1 * u, hy0 - 2 * u, cx + hw / 2 + 1 * u, hy0 + 7 * u, hc, r=5 * u, ow=ow)
    hat, hatc = L.get("hat"), L.get("hatc", (200, 60, 60))
    if hat == "beanie":
        p.pbox(cx - hw / 2 - 1 * u, hy0 - 9 * u, cx + hw / 2 + 1 * u, hy0 + 6 * u, hatc, r=9 * u, ow=ow)
        p.pbox(cx - hw / 2 - 2 * u, hy0 + 2 * u, cx + hw / 2 + 2 * u, hy0 + 9 * u, shade(hatc, 0.85), r=3 * u, ow=ow)
        p.d.ellipse((cx - 4 * u, hy0 - 15 * u, cx + 4 * u, hy0 - 7 * u), fill=tint(hatc, 1.15), outline=INK, width=ow)
    elif hat == "visor":
        p.pbox(cx - hw / 2, hy0 - 1 * u, cx + hw / 2, hy0 + 6 * u, hatc, r=3 * u, ow=ow)
        p.pbox(cx - hw / 2 - 1 * u, hy0 + 4 * u, cx + hw / 2 + 9 * u, hy0 + 9 * u, shade(hatc, 0.85), r=3 * u, ow=ow)
    elif hat == "fedora":
        p.pbox(cx - hw / 2 - 8 * u, hy0 + 1 * u, cx + hw / 2 + 8 * u, hy0 + 6 * u, shade(hatc, 0.9), r=3 * u, ow=ow)
        p.pbox(cx - hw / 2 + 3 * u, hy0 - 12 * u, cx + hw / 2 - 3 * u, hy0 + 3 * u, hatc, r=4 * u, ow=ow)
        p.d.rectangle((cx - hw / 2 + 3 * u + ow, hy0 - 3 * u, cx + hw / 2 - 3 * u - ow, hy0 + 0.5 * u), fill=INK)
    elif hat == "cloche":
        p.pbox(cx - hw / 2 - 3 * u, hy0 - 8 * u, cx + hw / 2 + 3 * u, hy0 + 9 * u, hatc, r=10 * u, ow=ow)
    elif hat == "paper":
        p.d.polygon([(cx - hw / 2, hy0 + 3 * u), (cx + hw / 2, hy0 + 3 * u), (cx + hw / 2 - 5 * u, hy0 - 9 * u), (cx - hw / 2 + 5 * u, hy0 - 9 * u)], fill=hatc, outline=INK, width=ow)
        p.d.rectangle((cx - hw / 2 + ow, hy0 - 1 * u, cx + hw / 2 - ow, hy0 + 1.5 * u), fill=RED)


def _face(p, L, cx, hy0, hy1, hw, u, ow, expr, face):
    ey = hy0 + 17 * u; ex = 7.5 * u; fx = cx + face * 1.5 * u
    big = expr in ("shock", "surprised", "scared")
    for s in (-1, 1):
        x = fx + s * ex
        if expr in ("happy", "laugh") and False:
            pass
        rw, rh = (3.2 * u, 4.6 * u) if big else (2.4 * u, 3.6 * u)
        if expr == "laugh":
            p.d.arc((x - 3 * u, ey - 2 * u, x + 3 * u, ey + 4 * u), 200, 340, fill=INK, width=max(2, int(1.6 * u)))
        else:
            p.d.ellipse((x - rw, ey - rh, x + rw, ey + rh), fill=INK)
            p.d.ellipse((x - rw * 0.2, ey - rh * 0.75, x + rw * 0.5, ey - rh * 0.15), fill=WHITE)
        # brows
        by = ey - 7 * u
        if expr == "angry":
            p.d.line((x - s * 3.5 * u, by - 1.5 * u, x + s * 3.5 * u, by + 1.5 * u), fill=INK, width=max(2, int(1.6 * u)))
        elif expr == "determined":
            p.d.line((x - s * 3.5 * u, by - 1 * u, x + s * 3.5 * u, by + 1 * u), fill=INK, width=max(2, int(1.6 * u)))
        elif expr in ("worried", "sad", "scared", "cry"):
            p.d.line((x - s * 3.5 * u, by + 1.2 * u, x + s * 3.5 * u, by - 1.2 * u), fill=INK, width=max(2, int(1.4 * u)))
        elif expr in ("shock", "surprised"):
            p.d.arc((x - 3.5 * u, by - 3.5 * u, x + 3.5 * u, by + 1 * u), 200, 340, fill=INK, width=max(2, int(1.4 * u)))
    if L.get("glasses"):
        for s in (-1, 1):
            x = fx + s * ex
            p.d.ellipse((x - 5.2 * u, ey - 5.2 * u, x + 5.2 * u, ey + 5.2 * u), outline=INK, width=max(2, int(1.3 * u)))
        p.d.line((fx - ex + 5.2 * u, ey, fx + ex - 5.2 * u, ey), fill=INK, width=max(2, int(1.3 * u)))
    my = hy0 + 26 * u
    lw = max(2, int(1.6 * u))
    if L.get("mustache"):
        p.d.rounded_rectangle((fx - 6 * u, my - 3.5 * u, fx + 6 * u, my - 0.5 * u), radius=1.5 * u, fill=(60, 44, 36))
    if expr in ("happy", "proud"):
        p.d.arc((fx - 4.5 * u, my - 4 * u, fx + 4.5 * u, my + 2.5 * u), 20, 160, fill=INK, width=lw)
    elif expr in ("laugh", "talk"):
        p.d.chord((fx - 4.5 * u, my - 3.5 * u, fx + 4.5 * u, my + 4 * u), 0, 180, fill=(120, 30, 40), outline=INK, width=lw)
    elif expr in ("shock", "surprised"):
        p.d.ellipse((fx - 2.6 * u, my - 2.5 * u, fx + 2.6 * u, my + 3.5 * u), fill=(120, 30, 40), outline=INK, width=lw)
    elif expr == "scared":
        p.d.line([(fx - 4.5 * u + i * 1.5 * u, my + (1 if i % 2 else -1) * 0.9 * u) for i in range(7)], fill=INK, width=lw)
    elif expr in ("sad", "worried", "cry"):
        p.d.arc((fx - 4 * u, my - 0.5 * u, fx + 4 * u, my + 5 * u), 200, 340, fill=INK, width=lw)
    elif expr in ("angry", "determined"):
        p.d.line((fx - 4 * u, my + 1 * u, fx + 4 * u, my + 0 * u), fill=INK, width=lw)
    elif expr == "smirk":
        p.d.arc((fx - 1 * u, my - 4 * u, fx + 6 * u, my + 1.5 * u), 20, 140, fill=INK, width=lw)
    else:
        p.d.line((fx - 3.5 * u, my, fx + 3.5 * u, my), fill=INK, width=lw)


# ------------------------------------------------------------------ props
def money_stack(p, x, y, s, n=4):
    """Stack of banded green bills, bottom centre at (x, y)."""
    W, Hh = p.W * 0.13 * s, p.H * 0.035 * s
    cx, by = p.X(x), p.Y(y)
    for i in range(n):
        y1 = by - i * Hh * 0.82
        p.pbox(cx - W / 2, y1 - Hh, cx + W / 2, y1, MONEY, r=4 * p.k * s)
        p.d.line((cx - W / 2 + 6 * p.k, y1 - Hh * 0.5, cx + W / 2 - 6 * p.k, y1 - Hh * 0.5), fill=MONEY_D, width=max(1, int(2 * p.k)))
    top = by - (n - 1) * Hh * 0.82 - Hh
    p.pbox(cx - W * 0.12, top - 2 * p.k, cx + W * 0.12, by, (236, 220, 170), ow=max(2, p.ow // 2))
    return top


def coin(p, x, y, r, label="", fill=(240, 190, 60)):
    R = r * p.H
    cx, cy = p.X(x), p.Y(y)
    p.d.ellipse((cx - R, cy - R + R * 0.12, cx + R, cy + R + R * 0.12), fill=shade(fill, 0.75), outline=INK, width=p.ow)
    p.d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=fill, outline=INK, width=p.ow)
    p.d.ellipse((cx - R * 0.78, cy - R * 0.78, cx + R * 0.78, cy + R * 0.78), outline=shade(fill, 0.8), width=max(2, p.ow // 2))
    if label:
        f = F(R * 0.9, "Black")
        while f.getlength(label) > R * 1.5 and f.size > 8:
            f = F(f.size - 2, "Black")
        p.d.text((cx, cy), label, font=f, fill=shade(fill, 0.45), anchor="mm")


def obj_face(p, cx, cy, r, expr="happy", t=0.0, look=(0.0, 0.0), talk=False):
    """Cartoon face for any object (cx, cy = face centre in px, r = eye radius in px): big white eyes, brows by mood,
    mouth by mood; blinks every ~3 s; "talk" moves the mouth. Moods: happy, worried, shock, angry, smug, sleepy."""
    d, ow = p.d, max(2, int(r * 0.22))
    blink = (t % 3.1) < 0.12
    gap = r * 1.25
    for sx in (-1, 1):
        ex = cx + sx * gap
        if blink or expr == "sleepy":
            d.line((ex - r, cy, ex + r, cy), fill=INK, width=ow)
        else:
            d.ellipse((ex - r, cy - r * 1.15, ex + r, cy + r * 1.15), fill=(255, 255, 255), outline=INK, width=ow)
            pr = r * (0.32 if expr == "shock" else 0.45)
            px, py = ex + look[0] * r * 0.4, cy + look[1] * r * 0.4
            d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=INK)
        by_ = cy - r * 1.55
        if expr == "angry":
            d.line((ex + sx * r, by_ - r * 0.25, ex - sx * r * 0.7, by_ + r * 0.35), fill=INK, width=ow + 2)
        elif expr in ("worried", "shock"):
            d.line((ex + sx * r * 0.9, by_ + r * 0.1, ex - sx * r * 0.6, by_ - r * 0.35), fill=INK, width=ow + 2)
        elif expr == "smug":
            d.line((ex - r * 0.8, by_ + (r * 0.2 if sx < 0 else -r * 0.2), ex + r * 0.8, by_), fill=INK, width=ow + 2)
    my = cy + r * 2.0
    open_ = talk and (t * 7) % 2 < 1
    if expr == "shock" or open_:
        d.ellipse((cx - r * 0.55, my - r * 0.5, cx + r * 0.55, my + r * 0.7), fill=(120, 30, 40), outline=INK, width=ow)
    elif expr in ("worried", "angry"):
        d.arc((cx - r * 0.8, my, cx + r * 0.8, my + r * 1.1), 200, 340, fill=INK, width=ow)
    elif expr == "smug":
        d.arc((cx - r * 0.9, my - r * 0.8, cx + r * 0.5, my + r * 0.3), 20, 120, fill=INK, width=ow)
    else:
        d.arc((cx - r * 0.8, my - r * 0.9, cx + r * 0.8, my + r * 0.4), 20, 160, fill=INK, width=ow)
    if expr == "worried":  # sweat drop
        sx_, sy_ = cx + gap + r * 1.6, cy - r * 1.2
        d.polygon([(sx_, sy_ - r * 0.8), (sx_ - r * 0.45, sy_ + r * 0.2), (sx_ + r * 0.45, sy_ + r * 0.2)], fill=(120, 200, 255))
        d.ellipse((sx_ - r * 0.45, sy_ - r * 0.25, sx_ + r * 0.45, sy_ + r * 0.6), fill=(120, 200, 255))


def prop(p, kind, x, y, s=1.0, **kw):
    """Draw a prop centred horizontally at x with its bottom at y (fractions)."""
    k = p.k * s
    cx, by = p.X(x), p.Y(y)
    if kind == "popcorn":
        w, h = 70 * k, 90 * k
        for i in range(9):  # kernels heap
            a = i / 8 * math.pi
            r = 16 * k
            px, py = cx + math.cos(a) * w * 0.42, by - h + 4 * k - math.sin(a) * 22 * k
            p.d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 244, 200), outline=INK, width=p.ow)
        p.d.ellipse((cx - 18 * k, by - h - 34 * k, cx + 14 * k, by - h - 4 * k), fill=(255, 240, 190), outline=INK, width=p.ow)
        pts = [(cx - w / 2, by - h), (cx + w / 2, by - h), (cx + w * 0.36, by), (cx - w * 0.36, by)]
        p.d.polygon(pts, fill=WHITE, outline=INK, width=p.ow)
        for j in (-1, 0, 1):  # red stripes
            x0 = cx + j * w * 0.26
            p.d.polygon([(x0 - 8 * k, by - h + p.ow), (x0 + 8 * k, by - h + p.ow), (x0 + 6 * k, by - p.ow), (x0 - 6 * k, by - p.ow)], fill=RED)
        p.d.polygon(pts, outline=INK, width=p.ow)
        p.d.text((cx, by - h * 0.45), kw.get("label", ""), font=F(18 * k, "Black"), fill=INK, anchor="mm")
    elif kind == "soda":
        w, h = 44 * k, 80 * k
        p.d.line((cx + 6 * k, by - h - 34 * k, cx + 12 * k, by - h + 4 * k), fill=INK, width=int(9 * k))
        p.d.line((cx + 6 * k, by - h - 34 * k, cx + 12 * k, by - h + 4 * k), fill=RED, width=int(5 * k))
        p.pbox(cx - w / 2 - 4 * k, by - h - 8 * k, cx + w / 2 + 4 * k, by - h + 4 * k, WHITE, r=4 * k)
        p.d.polygon([(cx - w / 2, by - h), (cx + w / 2, by - h), (cx + w * 0.38, by), (cx - w * 0.38, by)], fill=BLUE, outline=INK, width=p.ow)
        p.d.ellipse((cx - 11 * k, by - h * 0.62, cx + 11 * k, by - h * 0.34), fill=WHITE, outline=INK, width=max(2, p.ow // 2))
    elif kind == "ticket":
        w, h = 120 * k, 56 * k
        rot = kw.get("rot", -8)
        t = Image.new("RGBA", (int(w + 20 * k), int(h + 20 * k)), (0, 0, 0, 0)); tp = Pen(t, k / s * s)
        tp.ow = p.ow
        tp.pbox(10 * k, 10 * k, 10 * k + w, 10 * k + h, kw.get("color", (255, 214, 90)), r=6 * k)
        tp.d.line((10 * k + w * 0.72, 14 * k, 10 * k + w * 0.72, 6 * k + h), fill=INK, width=max(2, p.ow // 2))
        tp.d.text((10 * k + w * 0.36, 10 * k + h / 2), kw.get("label", "ADMIT ONE"), font=F(15 * k, "Black"), fill=INK, anchor="mm")
        t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
        p.img.alpha_composite(t, (int(cx - t.width / 2), int(by - t.height)))
    elif kind == "money":
        money_stack(p, x, y, s, kw.get("n", 4))
    elif kind == "coins":
        y -= (1 - kw.get("drop", 1.0)) * 0.35
        for i in range(int(kw.get("n", 3))):
            coin(p, x + (i - 1) * 0.022 * s, y - 0.02 * s - i * 0.006, 0.026 * s)
    elif kind == "laptop":
        w = 150 * k
        p.pbox(cx - w / 2, by - 95 * k, cx + w / 2, by - 8 * k, (70, 74, 86), r=6 * k)
        p.pbox(cx - w / 2 + 8 * k, by - 87 * k, cx + w / 2 - 8 * k, by - 16 * k, kw.get("screen", (150, 200, 240)), r=2 * k, ow=max(2, p.ow // 2))
        p.pbox(cx - w * 0.62, by - 10 * k, cx + w * 0.62, by, (180, 184, 196), r=3 * k)
    elif kind == "clipboard":
        w, h = 80 * k, 105 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, WOOD_L, r=6 * k)
        p.pbox(cx - w / 2 + 8 * k, by - h + 12 * k, cx + w / 2 - 8 * k, by - 8 * k, WHITE, r=2 * k, ow=max(2, p.ow // 2))
        p.pbox(cx - 18 * k, by - h - 6 * k, cx + 18 * k, by - h + 10 * k, GREY, r=3 * k)
        for i in range(4):
            yy = by - h + 30 * k + i * 16 * k
            p.d.line((cx - w / 2 + 16 * k, yy, cx + w / 2 - 16 * k, yy), fill=GREY, width=max(1, int(3 * k)))
        if kw.get("label"):
            p.d.text((cx, by - h + 30 * k), kw["label"], font=F(13 * k, "Black"), fill=INK, anchor="mm")
    elif kind == "plant":
        p.pbox(cx - 34 * k, by - 60 * k, cx + 34 * k, by, (200, 110, 70), r=6 * k)
        for a, l in [(-60, 110), (-25, 140), (10, 150), (45, 120), (80, 100)]:
            r = math.radians(a - 90)
            ex, ey = cx + math.cos(r) * l * k * 0.6, by - 60 * k + math.sin(r) * l * k
            p.d.polygon([(cx, by - 58 * k), (ex - 16 * k, ey + 30 * k), (ex, ey), (ex + 16 * k, ey + 30 * k)], fill=GREEN, outline=INK, width=p.ow)
    elif kind == "candy":
        p.pbox(cx - 40 * k, by - 26 * k, cx + 40 * k, by, (240, 90, 140), r=8 * k)
        p.d.text((cx, by - 13 * k), "CANDY", font=F(14 * k, "Black"), fill=WHITE, anchor="mm")
    elif kind == "corn":  # bag of raw kernels
        p.pbox(cx - 50 * k, by - 110 * k, cx + 50 * k, by, (214, 180, 120), r=14 * k)
        p.d.text((cx, by - 55 * k), kw.get("label", "CORN"), font=F(20 * k, "Black"), fill=(110, 70, 30), anchor="mm")
    elif kind == "gavel":
        p.pbox(cx - 50 * k, by - 16 * k, cx + 50 * k, by, WOOD, r=4 * k)
        p.pbox(cx - 30 * k, by - 70 * k, cx + 30 * k, by - 44 * k, WOOD_L, r=6 * k)
    elif kind == "phone":
        w, h = 70 * k, 130 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, (40, 40, 48), r=12 * k)
        p.pbox(cx - w / 2 + 7 * k, by - h + 12 * k, cx + w / 2 - 7 * k, by - 12 * k, kw.get("screen", (240, 246, 255)), r=4 * k, ow=max(2, p.ow // 2))
        if kw.get("label"):
            for i, l in enumerate(kw["label"].split("\n")):
                p.d.text((cx, by - h + 40 * k + i * 26 * k), l, font=F(17 * k, "Black"), fill=kw.get("ink", INK), anchor="mm")
    elif kind == "controller":
        w, h = 120 * k, 52 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, (56, 56, 72), r=24 * k)
        p.d.line((cx - 40 * k, by - h / 2, cx - 18 * k, by - h / 2), fill=WHITE, width=int(6 * k))
        p.d.line((cx - 29 * k, by - h / 2 - 11 * k, cx - 29 * k, by - h / 2 + 11 * k), fill=WHITE, width=int(6 * k))
        for dx, dy, cc in ((26, -8, RED), (40, 4, (110, 200, 255))):
            p.d.ellipse((cx + dx * k - 6 * k, by - h / 2 + dy * k - 6 * k, cx + dx * k + 6 * k, by - h / 2 + dy * k + 6 * k), fill=cc, outline=INK, width=max(2, p.ow // 2))
    elif kind == "book":
        w, h = 100 * k, 70 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, kw.get("color", (200, 70, 70)), r=4 * k)
        p.d.line((cx, by - h, cx, by), fill=INK, width=p.ow)
    elif kind == "tray":
        w = 160 * k
        p.d.ellipse((cx - 50 * k, by - 40 * k, cx - 6 * k, by - 10 * k), fill=(250, 230, 120), outline=INK, width=p.ow)
        p.pbox(cx + 10 * k, by - 48 * k, cx + 40 * k, by - 10 * k, WHITE, r=3 * k)
        p.pbox(cx - w / 2, by - 14 * k, cx + w / 2, by, (230, 130, 80), r=5 * k)
    elif kind == "card":  # membership-style card (generic, no real logo)
        w, h = 240 * k, 150 * k; c = kw.get("color", (240, 196, 70))
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, c, r=16 * k)
        p.d.rectangle((cx - w / 2 + p.ow, by - h + 26 * k, cx + w / 2 - p.ow, by - h + 50 * k), fill=shade(c, 0.7))
        fs = 52 * k
        while F(fs, "Black").getlength(kw.get("big", "")) > w * 0.8 and fs > 12:
            fs -= 2
        p.d.text((cx, by - h * 0.32), kw.get("big", ""), font=F(fs, "Black"), fill=INK, anchor="mm")
        p.d.text((cx - w / 2 + 18 * k, by - h + 13 * k), kw.get("label", "MEMBER"), font=F(17 * k, "Black"), fill=INK, anchor="lm")
        p.pbox(cx + w / 2 - 70 * k, by - h + 62 * k, cx + w / 2 - 22 * k, by - h + 96 * k, (250, 230, 160), r=5 * k, ow=max(2, p.ow // 2))
    elif kind == "hotdog":
        w = 150 * k
        p.d.rounded_rectangle((cx - w / 2, by - 44 * k, cx + w / 2, by), radius=22 * k, fill=(236, 186, 110), outline=INK, width=p.ow)
        p.d.rounded_rectangle((cx - w / 2 - 12 * k, by - 58 * k, cx + w / 2 + 12 * k, by - 30 * k), radius=14 * k, fill=(196, 84, 60), outline=INK, width=p.ow)
        p.d.line([(cx - w / 2 + 6 * k + i * 15 * k, by - 44 * k + (5 if i % 2 else -5) * k) for i in range(10)], fill=YELLOW, width=int(6 * k))
    elif kind == "suitcase":
        w, h = 90 * k, 120 * k; c = kw.get("color", (220, 80, 70))
        p.pbox(cx - 22 * k, by - h - 28 * k, cx + 22 * k, by - h + 6 * k, (60, 60, 66), r=6 * k)
        p.pbox(cx - w / 2, by - h, cx + w / 2, by - 8 * k, c, r=12 * k)
        for i in (-1, 1):
            p.d.line((cx + i * w * 0.22, by - h + 10 * k, cx + i * w * 0.22, by - 18 * k), fill=shade(c, 0.7), width=int(6 * k))
        for i in (-1, 1):
            p.d.ellipse((cx + i * w * 0.32 - 7 * k, by - 14 * k, cx + i * w * 0.32 + 7 * k, by), fill=INK)
    elif kind == "pass":  # boarding pass
        w, h = 170 * k, 76 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, WHITE, r=8 * k)
        p.pbox(cx - w / 2, by - h, cx + w / 2, by - h + 20 * k, BLUE, r=8 * k)
        p.d.text((cx, by - h + 10 * k), "BOARDING PASS", font=F(13 * k, "Black"), fill=WHITE, anchor="mm")
        p.d.text((cx, by - 26 * k), kw.get("label", "SEAT 14C"), font=F(22 * k, "Black"), fill=INK, anchor="mm")
    elif kind == "calendar":
        w, h = 130 * k, 130 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, WHITE, r=8 * k)
        p.pbox(cx - w / 2, by - h, cx + w / 2, by - h + 34 * k, RED, r=8 * k)
        p.d.text((cx, by - h + 17 * k), kw.get("month", "MONTH"), font=F(18 * k, "Black"), fill=WHITE, anchor="mm")
        p.d.text((cx, by - h * 0.4), kw.get("label", "SUN"), font=F(40 * k, "Black"), fill=INK, anchor="mm")
    elif kind == "voucher":
        w, h = 180 * k, 90 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, (255, 236, 160), r=8 * k)
        p.d.rectangle((cx - w / 2 + 10 * k, by - h + 10 * k, cx + w / 2 - 10 * k, by - 10 * k), outline=(200, 150, 40), width=int(3 * k))
        p.d.text((cx, by - h / 2), kw.get("label", "VOUCHER"), font=F(26 * k, "Black"), fill=INK, anchor="mm")
    elif kind == "box":  # cardboard box with a letter
        w, h = 90 * k, 80 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, kw.get("color", (214, 170, 110)), r=4 * k)
        p.d.text((cx, by - h / 2), kw.get("label", ""), font=F(40 * k, "Black"), fill=INK, anchor="mm")
    elif kind == "film":  # film reel
        R = 60 * k
        p.d.ellipse((cx - R, by - 2 * R, cx + R, by), fill=(60, 60, 70), outline=INK, width=p.ow)
        for i in range(5):
            a = i / 5 * 2 * math.pi
            px, py = cx + math.cos(a) * R * 0.55, by - R + math.sin(a) * R * 0.55
            p.d.ellipse((px - R * 0.2, py - R * 0.2, px + R * 0.2, py + R * 0.2), fill=(30, 30, 36), outline=INK, width=max(2, p.ow // 2))
        p.d.ellipse((cx - R * 0.15, by - R * 1.15, cx + R * 0.15, by - R * 0.85), fill=GREY, outline=INK, width=max(2, p.ow // 2))

    elif kind == "barrel":  # oil barrel
        w, h = 70 * k, 100 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, kw.get("color", (40, 40, 48)), r=8 * k)
        for f in (0.3, 0.7):
            p.d.line((cx - w / 2, by - h * f, cx + w / 2, by - h * f), fill=INK, width=p.ow)
        if kw.get("label"):
            p.d.text((cx, by - h / 2), kw["label"], font=F(18 * k, "Black"), fill=YELLOW, anchor="mm")
    elif kind == "fueltruck":  # airport fuel truck, cab on the right
        w, h = 260 * k, 90 * k
        p.pbox(cx - w / 2, by - h - 14 * k, cx + w * 0.2, by - 14 * k, (240, 240, 236), r=30 * k)
        p.d.text((cx - w * 0.15, by - h / 2 - 14 * k), "JET A", font=F(30 * k, "Black"), fill=RED, anchor="mm")
        p.pbox(cx + w * 0.22, by - h * 0.95 - 14 * k, cx + w / 2, by - 14 * k, RED, r=10 * k)
        p.pbox(cx + w * 0.3, by - h * 0.85 - 14 * k, cx + w * 0.46, by - h * 0.45 - 14 * k, (170, 210, 240), r=4 * k)
        for wx in (cx - w * 0.32, cx + w * 0.05, cx + w * 0.38):
            p.d.ellipse((wx - 20 * k, by - 40 * k, wx + 20 * k, by), fill=(40, 40, 44), outline=INK, width=p.ow)
    elif kind == "tanker":  # oil tanker seen from the side, bow to the right
        w, h = 300 * k, 60 * k
        p.d.polygon([(cx - w / 2, by - h), (cx + w / 2, by - h), (cx + w / 2 - 30 * k, by), (cx - w / 2 + 10 * k, by)], fill=(180, 50, 50), outline=INK)
        p.d.line([(cx - w / 2, by - h), (cx + w / 2, by - h), (cx + w / 2 - 30 * k, by), (cx - w / 2 + 10 * k, by), (cx - w / 2, by - h)], fill=INK, width=p.ow)
        p.d.rectangle((cx - w / 2 + 4 * k, by - h, cx + w / 2 - 4 * k, by - h + 14 * k), fill=(60, 60, 70))
        p.pbox(cx - w / 2 + 10 * k, by - h - 50 * k, cx - w / 2 + 70 * k, by - h, WHITE)
        for i in range(2):
            p.pbox(cx - w / 2 + 18 * k + i * 26 * k, by - h - 40 * k, cx - w / 2 + 34 * k + i * 26 * k, by - h - 28 * k, (170, 210, 240), ow=max(2, p.ow // 2))
        for i in range(4):
            p.d.line((cx - w / 2 + 90 * k + i * 50 * k, by - h, cx - w / 2 + 90 * k + i * 50 * k, by - h - 10 * k), fill=INK, width=max(2, p.ow // 2))
        if kw.get("label"):
            p.d.text((cx + 30 * k, by - h / 2 + 4 * k), kw["label"], font=F(22 * k, "Black"), fill=WHITE, anchor="mm")
    elif kind == "tankertop":  # tanker seen from above (map), pointing right
        w, h = 90 * k, 26 * k; cy = by - h / 2
        p.d.polygon([(cx - w / 2, cy - h / 2), (cx + w / 3, cy - h / 2), (cx + w / 2, cy), (cx + w / 3, cy + h / 2), (cx - w / 2, cy + h / 2)], fill=(180, 50, 50), outline=INK)
        p.d.line([(cx - w / 2, cy - h / 2), (cx + w / 3, cy - h / 2), (cx + w / 2, cy), (cx + w / 3, cy + h / 2), (cx - w / 2, cy + h / 2), (cx - w / 2, cy - h / 2)], fill=INK, width=max(2, p.ow // 2))
        p.d.rectangle((cx - w / 2 + 4 * k, cy - h / 3, cx - w / 2 + 18 * k, cy + h / 3), fill=WHITE)
    elif kind == "truck":  # box truck, cab on the right
        w, h = 280 * k, 120 * k
        if kw.get("bump"):
            by -= abs(math.sin(kw.get("t", 0.0) * 9)) * 6 * k * kw["bump"]
        p.pbox(cx - w / 2, by - h - 16 * k, cx + w * 0.22, by - 16 * k, kw.get("color", (240, 240, 236)), r=6 * k)
        if kw.get("label"):
            p.d.text((cx - w * 0.14, by - h / 2 - 16 * k), kw["label"], font=F(28 * k, "Black"), fill=kw.get("textc", GREEN), anchor="mm")
        p.pbox(cx + w * 0.24, by - h * 0.75 - 16 * k, cx + w / 2, by - 16 * k, (60, 110, 190), r=10 * k)
        p.pbox(cx + w * 0.3, by - h * 0.68 - 16 * k, cx + w * 0.46, by - h * 0.38 - 16 * k, (170, 210, 240), r=4 * k)
        for wx in (cx - w * 0.32, cx + w * 0.02, cx + w * 0.38):
            p.d.ellipse((wx - 22 * k, by - 44 * k, wx + 22 * k, by), fill=(40, 40, 44), outline=INK, width=p.ow)
    elif kind == "sandwich":
        w, h = 110 * k, 60 * k
        p.d.polygon([(cx - w / 2, by - 8 * k), (cx + w / 2, by - 8 * k), (cx, by - h)], fill=(240, 210, 150), outline=INK)
        p.d.line([(cx - w / 2, by - 8 * k), (cx + w / 2, by - 8 * k), (cx, by - h), (cx - w / 2, by - 8 * k)], fill=INK, width=p.ow)
        p.d.line((cx - w * 0.42, by - 16 * k, cx + w * 0.42, by - 16 * k), fill=(110, 190, 90), width=int(8 * k))
        p.d.line((cx - w * 0.38, by - 24 * k, cx + w * 0.38, by - 24 * k), fill=(220, 80, 70), width=int(6 * k))
        p.pbox(cx - w / 2, by - 10 * k, cx + w / 2, by, (240, 210, 150), r=4 * k)
    elif kind == "bottle":  # empty reusable water bottle
        w, h = 40 * k, 110 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, (170, 220, 245), r=10 * k)
        p.pbox(cx - w * 0.3, by - h - 18 * k, cx + w * 0.3, by - h + 2 * k, (60, 120, 200), r=4 * k)
    elif kind == "stairs":  # price staircase: x = left edge, y = floor; w/h fractions; steps = list of [label, rel height]
        steps = kw.get("steps", [["2020", 1], ["2021", 2], ["2022", 3], ["2023", 4]])
        w, h = kw.get("w", 0.6), kw.get("h", 0.45)
        n = len(steps); sw = w / n; mx = max(b for _, b in steps)
        for i, (lb, hh) in enumerate(steps):
            x0 = x + i * sw; top = y - h * hh / mx
            col = tuple(kw.get("color", (240, 200, 120))) if i < n - 1 or not kw.get("hi") else tuple(kw["hi"])
            p.box(x0, top, x0 + sw, y, col)
            if lb:
                f = p.fit(lb, sw * 0.85, 26, "Black")
                p.d.text((p.X(x0 + sw / 2), p.Y(top) + 26 * p.k), lb, font=f, fill=INK, anchor="mm")
    elif kind == "cart":  # shopping cart with groceries
        w, h = 150 * k, 90 * k
        top = by - 40 * k - h
        for i in range(5):
            gx = cx - w * 0.38 + i * w * 0.18
            col = [(230, 80, 70), (110, 190, 90), (250, 200, 60), (240, 150, 60), (120, 160, 230)][i]
            p.pbox(gx - 12 * k, top - 30 * k - (i % 2) * 14 * k, gx + 12 * k, top + 10 * k, col, r=4 * k, ow=max(2, p.ow // 2))
        p.d.polygon([(cx - w / 2, top), (cx + w / 2, top), (cx + w * 0.4, top + h), (cx - w * 0.4, top + h)], fill=(220, 224, 232), outline=INK)
        p.d.line([(cx - w / 2, top), (cx + w / 2, top), (cx + w * 0.4, top + h), (cx - w * 0.4, top + h), (cx - w / 2, top)], fill=INK, width=p.ow)
        for i in range(1, 5):
            xx = cx - w / 2 + i * w / 5
            p.d.line((xx, top, xx - (xx - cx) * 0.2, top + h), fill=GREY, width=max(2, p.ow // 2))
        p.d.line((cx + w / 2, top, cx + w * 0.62, top - 30 * k), fill=INK, width=p.ow)
        for wx in (cx - w * 0.3, cx + w * 0.3):
            p.d.ellipse((wx - 14 * k, by - 28 * k, wx + 14 * k, by), fill=(40, 40, 44), outline=INK, width=p.ow)
    elif kind == "bagtag":  # big airline bag tag: airport code, barcode, 10-digit number
        w, h = 200 * k, 320 * k
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, WHITE, r=10 * k)
        p.d.ellipse((cx - 10 * k, by - h + 14 * k, cx + 10 * k, by - h + 34 * k), fill=(200, 200, 206), outline=INK, width=2)
        p.d.text((cx, by - h + 90 * k), kw.get("code", "DEN"), font=F(76 * k, "Black"), fill=INK, anchor="mm")
        rnd = random.Random(11)
        xx = cx - w * 0.38
        while xx < cx + w * 0.38:
            bw = (2 + rnd.random() * 5) * k
            p.d.rectangle((xx, by - h * 0.55, xx + bw, by - h * 0.22), fill=INK)
            xx += bw + (2 + rnd.random() * 4) * k
        p.d.text((cx, by - h * 0.12), kw.get("num", "0 016 123456"), font=F(22 * k, "Black"), fill=INK, anchor="mm")
    elif kind == "bag":  # suitcase on its side (for belts), colour kw
        w, h = 110 * k, 70 * k
        col = tuple(kw.get("color", (60, 110, 190)))
        p.pbox(cx - w / 2, by - h, cx + w / 2, by, col, r=10 * k)
        p.pbox(cx - w * 0.15, by - h - 12 * k, cx + w * 0.15, by - h + 2 * k, (60, 60, 66), r=4 * k, ow=max(2, p.ow // 2))
        if kw.get("tagged", True):
            p.pbox(cx + w * 0.2, by - h - 6 * k, cx + w * 0.34, by - h + 22 * k, WHITE, r=2 * k, ow=max(2, p.ow // 2))
    elif kind == "burger":
        w = 110 * k
        p.d.chord((cx - w / 2, by - 90 * k, cx + w / 2, by - 30 * k), 180, 360, fill=(230, 160, 70), outline=INK, width=p.ow)
        p.d.rectangle((cx - w / 2, by - 60 * k, cx + w / 2, by - 54 * k), fill=(110, 190, 90))
        p.d.rounded_rectangle((cx - w / 2 - 4 * k, by - 54 * k, cx + w / 2 + 4 * k, by - 34 * k), radius=8 * k, fill=(120, 70, 40), outline=INK, width=p.ow)
        p.d.rectangle((cx - w / 2, by - 34 * k, cx + w / 2, by - 28 * k), fill=(250, 200, 60))
        p.d.rounded_rectangle((cx - w / 2, by - 28 * k, cx + w / 2, by), radius=10 * k, fill=(230, 160, 70), outline=INK, width=p.ow)
    elif kind == "jet":  # airliner seen from the side; s=1 is ~0.15 of the frame wide; flip=True faces left
        sz = 0.6 * s
        if "t" in kw:  # live: gentle bob
            y += 0.006 * math.sin(kw["t"] * 2.2 + x * 9)
        if kw.get("flip"):
            tmp = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
            tp = Pen(tmp, p.k)
            plane_side(tp, 1 - x, y, sz); _zap(tp, 1 - x, y, sz, kw.get("zap", 0.0))
            p.img.alpha_composite(tmp.transpose(Image.FLIP_LEFT_RIGHT))
        else:
            plane_side(p, x, y, sz); _zap(p, x, y, sz, kw.get("zap", 0.0))
    elif kind == "planetop":  # airliner seen from above, nose pointing right; y = centre
        L = 150 * k; cy = p.Y(y)
        p.d.polygon([(cx - 0.05 * L, cy), (cx + 0.12 * L, cy - 0.62 * L), (cx + 0.26 * L, cy - 0.62 * L), (cx + 0.2 * L, cy)], fill=(230, 232, 238), outline=INK, width=p.ow)
        p.d.polygon([(cx - 0.05 * L, cy), (cx + 0.12 * L, cy + 0.62 * L), (cx + 0.26 * L, cy + 0.62 * L), (cx + 0.2 * L, cy)], fill=(230, 232, 238), outline=INK, width=p.ow)
        p.d.polygon([(cx - 0.62 * L, cy), (cx - 0.68 * L, cy - 0.24 * L), (cx - 0.58 * L, cy - 0.24 * L), (cx - 0.5 * L, cy)], fill=(230, 232, 238), outline=INK, width=p.ow)
        p.d.polygon([(cx - 0.62 * L, cy), (cx - 0.68 * L, cy + 0.24 * L), (cx - 0.58 * L, cy + 0.24 * L), (cx - 0.5 * L, cy)], fill=(230, 232, 238), outline=INK, width=p.ow)
        p.d.rounded_rectangle((cx - 0.7 * L, cy - 0.09 * L, cx + 0.6 * L, cy + 0.09 * L), radius=0.09 * L, fill=WHITE, outline=INK, width=p.ow)
        p.d.ellipse((cx + 0.4 * L, cy - 0.05 * L, cx + 0.52 * L, cy + 0.05 * L), fill=(70, 110, 170))
    elif kind == "rwylights":  # approach lights + runway seen from the cockpit, softened by fog (x = centre, y = horizon)
        lay = Image.new("RGBA", p.img.size, (0, 0, 0, 0)); lp = Pen(lay, p.k)
        hz = y; bot = 0.6
        lp.d.polygon([(lp.X(x - 0.03), lp.Y(hz)), (lp.X(x + 0.03), lp.Y(hz)), (lp.X(x + 0.22), lp.Y(bot)), (lp.X(x - 0.22), lp.Y(bot))], fill=(90, 92, 100, 255))
        for i in range(9):
            u = i / 8; yy = hz + (bot - hz) * (u ** 1.6); half = 0.03 + 0.2 * (u ** 1.6)
            r = (3 + 9 * u) * p.k
            for sgn in (-1, 1):
                X = lp.X(x + sgn * half * 1.08)
                lp.d.ellipse((X - r, lp.Y(yy) - r, X + r, lp.Y(yy) + r), fill=(255, 240, 160, 255))
            X = lp.X(x); lp.d.ellipse((X - r, lp.Y(yy) - r, X + r, lp.Y(yy) + r), fill=(255, 255, 255, 255))
        a = kw.get("alpha", 200)
        lay.putalpha(lay.getchannel("A").point(lambda v: v * a // 255))
        p.img.alpha_composite(lay)
    elif kind == "window":  # cabin window close-up (x, y = centre; h = height fraction). Live-friendly: t (clouds drift), fog 0-1,
        # ring 0-1 (pulsing red ring round the hole), glow 0-1 (hole glints), hole, shade
        T_ = kw.get("t", 0.0)
        hh = kw.get("h", 0.62) * p.H; ww = hh * 0.7; cy = p.Y(y)
        sur = 0.16 * hh
        p.d.rounded_rectangle((cx - ww / 2 - sur, cy - hh / 2 - sur, cx + ww / 2 + sur, cy + hh / 2 + sur), radius=ww * 0.5 + sur, fill=(236, 232, 224), outline=INK, width=p.ow)
        p.d.rounded_rectangle((cx - ww / 2 - sur * 0.35, cy - hh / 2 - sur * 0.35, cx + ww / 2 + sur * 0.35, cy + hh / 2 + sur * 0.35), radius=ww * 0.5 + sur * 0.35, fill=(206, 200, 190), outline=INK, width=max(2, p.ow // 2))
        box = (cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2)
        bx0, by0, bx1, by1 = (int(b) for b in box)
        win = Image.new("RGBA", (bx1 - bx0, by1 - by0), (0, 0, 0, 0)); wd = ImageDraw.Draw(win)
        Wb, Hb = win.size
        for i in range(30):  # sky gradient inside the pane
            a = i / 29
            c_ = (int(70 + 100 * a), int(140 + 80 * a), int(225 + 25 * a), 255)
            wd.rectangle((0, a * Hb - Hb / 29, Wb, a * Hb + 2), fill=c_)
        drift = (T_ * 0.05) % 1.6
        for dx, dy, r in [(-0.15, 0.62, 0.16), (0.05, 0.6, 0.2), (0.25, 0.63, 0.14), (-0.3, 0.7, 0.12), (0.3, 0.72, 0.16), (-0.95, 0.64, 0.18), (-0.7, 0.58, 0.13)]:
            R = r * Wb
            xx = ((0.5 + dx + drift + 0.8) % 1.6 - 0.8) * Wb
            wd.ellipse((xx - R * 1.4, dy * Hb - R, xx + R * 1.4, dy * Hb + R), fill=(255, 255, 255, 235))
        wd.rectangle((0, 0.8 * Hb, Wb, Hb), fill=(150, 190, 130, 255))
        for i in range(8):  # fields far below slide by slowly too
            xx = ((i / 8 + T_ * 0.03) % 1.0) * Wb
            wd.rectangle((xx, 0.84 * Hb, xx + Wb * 0.06, 0.86 * Hb), fill=(120, 160, 100, 255))
        fog = kw.get("fog", 0.0)
        if fog:
            a = int(225 * clamp(fog))
            wd.rectangle((0, 0, Wb, Hb), fill=(236, 240, 246, a))
            rnd = random.Random(7)
            for i in range(40):
                px, py = rnd.random() * Wb, rnd.random() * Hb; r = (3 + rnd.random() * 6) * p.k
                wd.ellipse((px - r, py - r, px + r, py + r), fill=(200, 214, 230, a))
        mask = Image.new("L", win.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, Wb - 1, Hb - 1), radius=ww * 0.5, fill=255)
        win.putalpha(Image.composite(win.getchannel("A"), Image.new("L", win.size, 0), mask))
        p.img.alpha_composite(win, (bx0, by0))
        p.d.rounded_rectangle(box, radius=ww * 0.5, outline=INK, width=p.ow)
        p.d.line((box[0] + ww * 0.2, box[1] + hh * 0.18, box[0] + ww * 0.38, box[1] + hh * 0.1), fill=(255, 255, 255), width=int(6 * p.k))  # glint
        if kw.get("shade"):
            p.d.rounded_rectangle((box[0] - sur * 0.35, box[1] - sur * 0.35, box[2] + sur * 0.35, box[1] + hh * 0.12), radius=10 * p.k, fill=(244, 242, 236), outline=INK, width=max(2, p.ow // 2))
        if kw.get("hole", True):
            hx, hy, r = cx, box[1] + hh * 0.88, max(4, 0.012 * p.H * kw.get("hs", 1))
            p.d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(40, 44, 60), outline=(230, 236, 246), width=max(1, int(1.5 * p.k)))
            g = float(kw.get("glow", 0.0))
            if g > 0:
                gr = r * (1.6 + 0.4 * math.sin(T_ * 6))
                p.d.ellipse((hx - gr, hy - gr, hx + gr, hy + gr), outline=(255, 240, 150), width=max(2, int(3 * p.k * g)))
            rk = float(kw.get("ring", 0.0))
            if rk > 0:
                R = r * (5 + 0.5 * math.sin(T_ * 5)) * (0.6 + 0.4 * rk)
                p.d.ellipse((hx - R, hy - R, hx + R, hy + R), outline=RED, width=max(2, int(7 * p.k * min(1, rk * 1.5))))
    elif kind == "xsec":  # animated window cross-section: cabin | inner | middle (hole) | gap | outer | sky. x, y = centre, h = height.
        # params (0-1 unless noted, all animatable): explode (panes slide apart), names (pane name tags), ring (hole), air (pressure
        # particles through the hole onto the outer pane), load (outer pane glows), crack (crack grows), backup (middle pane takes
        # the push, air leaks out of the crack), mist (droplets in the gap), dry (droplets leave through the hole), t (seconds)
        T_ = kw.get("t", 0.0)
        hh = kw.get("h", 0.62) * p.H; cy = p.Y(y); top, bot = cy - hh / 2, cy + hh / 2
        e = clamp(kw.get("explode", 1.0))
        L_ = lambda a, b: a + (b - a) * e
        sp = kw.get("sp", 1.0)  # horizontal spread (0.7 fits a vertical 9:16 crop); stack stays centred when closed
        c0 = cx - 0.09 * p.W * sp * (1 - e) if sp != 1.0 else cx
        xi, xm, xo = (c0 + L_(0.0, -0.25) * p.W * sp, c0 + L_(0.045, -0.04) * p.W * sp, c0 + L_(0.1, 0.16) * p.W * sp)
        ti, tm, to = 0.03 * p.W * sp, 0.05 * p.W * sp, 0.085 * p.W * sp
        hole_y = top + hh * 0.82; hr = 0.03 * p.H
        p.d.rectangle((cx - 0.42 * p.W, top - 0.05 * p.H, xo + to / 2, bot + 0.05 * p.H), fill=(246, 230, 206))
        p.d.rectangle((xo + to / 2, top - 0.05 * p.H, cx + 0.42 * p.W, bot + 0.05 * p.H), fill=(120, 180, 236))
        f9 = F(30 * p.k, "Black")
        p.d.text((cx - 0.4 * p.W * min(1.0, sp * 0.62 if sp != 1.0 else 1.0), top - 0.02 * p.H), "CABIN", font=f9, fill=(150, 110, 70), anchor="ls")
        p.d.text((cx + 0.4 * p.W * min(1.0, sp * 0.62 if sp != 1.0 else 1.0), top - 0.02 * p.H), "OUTSIDE", font=f9, fill=WHITE, anchor="rs", stroke_width=int(3 * p.k), stroke_fill=(60, 110, 170))
        glass = (196, 226, 248)
        p.pbox(xi, top + hh * 0.06, xi + ti, bot - hh * 0.06, glass, r=4 * p.k)
        bk = clamp(kw.get("backup", 0.0))
        mcol = tuple(int(glass[j] + ((150, 235, 160)[j] - glass[j]) * bk) for j in range(3))
        p.pbox(xm, top, xm + tm, hole_y - hr, mcol, r=4 * p.k)
        p.pbox(xm, hole_y + hr, xm + tm, bot, mcol, r=4 * p.k)
        ld = clamp(kw.get("load", 0.0)) * (0.8 + 0.2 * math.sin(T_ * 5))
        ocol = tuple(int((170, 210, 240)[j] + ((250, 150, 140)[j] - (170, 210, 240)[j]) * ld) for j in range(3))
        p.pbox(xo, top - hh * 0.03, xo + to, bot + hh * 0.03, ocol, r=6 * p.k)
        ck = clamp(kw.get("crack", 0.0))
        if ck > 0:
            for pts in ([(0.2, 0.12), (0.62, 0.3), (0.3, 0.46), (0.72, 0.62), (0.4, 0.78)], [(0.62, 0.3), (0.92, 0.4)], [(0.3, 0.46), (0.08, 0.56)]):
                seg = [(xo + a * to, top + b * hh) for a, b in pts]
                n = (len(seg) - 1) * ck
                part = seg[:int(n) + 1]
                if int(n) < len(seg) - 1:
                    a_, b_ = seg[int(n)], seg[int(n) + 1]; fr = n - int(n)
                    part.append((a_[0] + (b_[0] - a_[0]) * fr, a_[1] + (b_[1] - a_[1]) * fr))
                if len(part) > 1:
                    p.d.line(part, fill=INK, width=int(5 * p.k), joint="curve")
        air = clamp(kw.get("air", 0.0))
        if air > 0:  # pressure particles
            rnd = random.Random(21)
            for i in range(46):
                y0_, y2_, ph = top + rnd.random() * hh, top + 0.05 * hh + rnd.random() * hh * 0.9, rnd.random()
                u = (T_ * 0.32 + ph) % 1.0
                R = (7 + 3 * rnd.random()) * p.k
                if bk < 0.5:
                    if u < 0.55:  # gather towards the hole
                        w_ = u / 0.55
                        px = xi + ti + 10 * p.k + (xm - xi - ti - 10 * p.k) * w_
                        py = y0_ + (hole_y - y0_) * (w_ ** 1.6)
                    else:  # through the hole, spread out and press on the outer pane
                        w_ = (u - 0.55) / 0.45
                        px = xm + tm * 0.5 + (xo - 10 * p.k - xm - tm * 0.5) * min(1, w_ * 1.4)
                        py = hole_y + (y2_ - hole_y) * ease(min(1, w_ * 1.2))
                else:  # backup: the push stops on the middle pane; the gap air leaks out through the crack
                    w_ = u
                    px = xi + ti + 10 * p.k + (xm - 12 * p.k - xi - ti - 10 * p.k) * min(1, w_ * 1.3)
                    py = y0_
                a = air * min(1, u * 6, (1 - u) * 6 + 0.4)
                p.d.ellipse((px - R, py - R, px + R, py + R), fill=(235, 70, 70, int(255 * clamp(a))), outline=(120, 20, 20, int(255 * clamp(a))), width=max(1, int(2 * p.k)))
            if bk >= 0.5 and ck > 0.5:
                for i in range(10):
                    u = (T_ * 0.5 + i / 10) % 1.0
                    px = xo + to * 0.5 + u * 0.2 * p.W; py = top + hh * (0.3 + 0.4 * ((i * 37) % 10) / 10)
                    R = 6 * p.k
                    p.d.ellipse((px - R, py - R, px + R, py + R), fill=(235, 70, 70, int(200 * (1 - u))))
        mist, dry = clamp(kw.get("mist", 0.0)), clamp(kw.get("dry", 0.0))
        if mist > 0:
            rnd = random.Random(11)
            for i in range(26):
                px = xm + tm + 8 * p.k + rnd.random() * (xo - xm - tm - 16 * p.k); py = top + rnd.random() * hh
                dl = clamp(dry * 1.6 - rnd.random() * 0.6)
                px += (xm + tm * 0.5 - px) * ease(dl); py += (hole_y - py) * ease(dl)
                if dl > 0.95:
                    px -= (dl - 0.95) * 20 * 0.1 * p.W
                r = (5 + rnd.random() * 6) * p.k
                a = int(255 * mist * (1 - max(0, dl - 0.9) * 10))
                if a > 0:
                    p.d.ellipse((px - r, py - r, px + r, py + r), fill=(170, 210, 250, a), outline=(60, 100, 160, a), width=max(2, int(3 * p.k)))
        rk = clamp(kw.get("ring", 0.0))
        if rk > 0:
            R = hr * (2.4 + 0.25 * math.sin(T_ * 5)) * (0.6 + 0.4 * rk)
            p.d.ellipse((xm + tm / 2 - R, hole_y - R, xm + tm / 2 + R, hole_y + R), outline=RED, width=max(2, int(7 * p.k * min(1, rk * 1.5))))
        nm = kw.get("names", 0.0)
        nms = nm if isinstance(nm, (list, tuple)) else [nm, nm, nm]
        nms = [kw.get("ni", nms[0]), kw.get("nm", nms[1]), kw.get("no", nms[2])]
        for (nx, nt), a in zip(((xi + ti / 2, "INNER"), (xm + tm / 2, "MIDDLE"), (xo + to / 2, "OUTER")), nms):
            a = clamp(a)
            if a <= 0:
                continue
            f = F(32 * p.k * (0.7 + 0.3 * a), "Black"); tw = f.getlength(nt)
            yy = bot + 0.07 * p.H - (1 - a) * 0.03 * p.H
            p.d.rounded_rectangle((nx - tw / 2 - 12 * p.k, yy - 24 * p.k, nx + tw / 2 + 12 * p.k, yy + 24 * p.k), radius=10 * p.k, fill=(255, 255, 255, int(255 * a)), outline=(28, 26, 34, int(255 * a)), width=max(2, int(3 * p.k)))
            p.d.text((nx, yy), nt, font=f, fill=(28, 26, 34, int(255 * a)), anchor="mm")
    elif kind in ("panes", "panearrows"):  # window cross-section: cabin | inner | middle (hole) | gap | outer | sky. x, y = centre, h = height
        hh = kw.get("h", 0.62) * p.H; cy = p.Y(y); top, bot = cy - hh / 2, cy + hh / 2
        xi, xm, xo = cx - 0.25 * p.W, cx - 0.04 * p.W, cx + 0.16 * p.W  # left faces of the panes
        ti, tm, to = 0.03 * p.W, 0.05 * p.W, 0.085 * p.W
        hole_y = top + hh * 0.82; hr = 0.03 * p.H
        if kind == "panes":
            p.d.rectangle((cx - 0.42 * p.W, top - 0.05 * p.H, xo + to / 2, bot + 0.05 * p.H), fill=(246, 230, 206))
            p.d.rectangle((xo + to / 2, top - 0.05 * p.H, cx + 0.42 * p.W, bot + 0.05 * p.H), fill=(120, 180, 236))
            glass = (196, 226, 248)
            p.pbox(xi, top + hh * 0.06, xi + ti, bot - hh * 0.06, glass, r=4 * p.k)
            p.pbox(xm, top, xm + tm, hole_y - hr, glass, r=4 * p.k)
            p.pbox(xm, hole_y + hr, xm + tm, bot, glass, r=4 * p.k)
            p.pbox(xo, top - hh * 0.03, xo + to, bot + hh * 0.03, (170, 210, 240), r=6 * p.k)
            if kw.get("mist"):
                rnd = random.Random(11)
                for i in range(26):
                    px = xm + tm + 6 * p.k + rnd.random() * (xo - xm - tm - 12 * p.k); py = top + rnd.random() * hh
                    r = (5 + rnd.random() * 6) * p.k
                    p.d.ellipse((px - r, py - r, px + r, py + r), fill=(250, 252, 255), outline=(120, 150, 190), width=max(1, int(2 * p.k)))
            if kw.get("crack"):
                for pts in ([(0.2, 0.15), (0.6, 0.3), (0.3, 0.45), (0.7, 0.6)], [(0.6, 0.3), (0.9, 0.38)], [(0.3, 0.45), (0.1, 0.55)]):
                    p.d.line([(xo + a * to, top + b * hh) for a, b in pts], fill=INK, width=int(4 * p.k))
            if kw.get("ring"):
                R = hr * 2.6
                p.d.ellipse((xm + tm / 2 - R, hole_y - R, xm + tm / 2 + R, hole_y + R), outline=RED, width=int(7 * p.k))
        else:  # pressure arrows; push = "outer" | "middle"; flow = air through the hole; dry = moisture out
            col = tuple(kw.get("color", RED))
            def arr(x0, y0, x1, y1, w=10):
                w = w * p.k
                p.d.line((x0, y0, x1, y1), fill=INK, width=int(w + 2 * p.ow))
                p.d.line((x0, y0, x1, y1), fill=col, width=int(w))
                a = math.atan2(y1 - y0, x1 - x0); L = w * 2.6
                pts = [(x1 + math.cos(a) * L * 0.5, y1 + math.sin(a) * L * 0.5), (x1 + math.cos(a + 2.3) * L, y1 + math.sin(a + 2.3) * L), (x1 + math.cos(a - 2.3) * L, y1 + math.sin(a - 2.3) * L)]
                p.d.polygon(pts, fill=col, outline=INK, width=max(2, p.ow // 2))
            if kw.get("flow"):
                arr(xi + ti + 10 * p.k, hole_y, xm + tm + 0.04 * p.W, hole_y, 9)
            push = kw.get("push")
            if push:
                tx = (xo if push == "outer" else xm) - 22 * p.k
                x0 = (xm + tm + 14 * p.k) if push == "outer" else (xi + ti + 14 * p.k)
                for f in (0.2, 0.42, 0.64):
                    arr(x0, top + f * hh, tx, top + f * hh, 12)
            if kw.get("dry"):
                arr(xm + tm + 0.06 * p.W, hole_y, xi + ti + 14 * p.k, hole_y, 9)
    elif kind == "wind":  # jet stream band: wavy cyan ribbon with arrows; x = centre, y = centre line, w = width fraction, dir = 1 (east) | -1
        w = kw.get("w", 1.0) * p.W; cy = p.Y(y); amp = kw.get("amp", 0.03) * p.H; th = kw.get("th", 0.05) * p.H
        col = tuple(kw.get("color", (120, 220, 255)))
        lay = Image.new("RGBA", p.img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        T_ = kw.get("t", 0.0)
        pts = [(cx - w / 2 + i / 80 * w, cy + math.sin(i / 80 * math.pi * 3 - T_ * 0.9) * amp) for i in range(81)]
        ld.line(pts, fill=col + (120,), width=int(th), joint="curve")
        p.img.alpha_composite(lay)
        dr = kw.get("dir", 1)
        for j in range(kw.get("n", 6)):
            i = int((((j + 0.5) / kw.get("n", 6) + dr * T_ * kw.get("speed", 0.12)) % 1.0) * 80); x0, y0 = pts[i]
            a = math.atan2(pts[min(i + 1, 80)][1] - pts[max(i - 1, 0)][1], pts[min(i + 1, 80)][0] - pts[max(i - 1, 0)][0]) + (0 if dr > 0 else math.pi)
            L = th * 0.55
            tri = [(x0 + math.cos(a) * L, y0 + math.sin(a) * L), (x0 + math.cos(a + 2.5) * L, y0 + math.sin(a + 2.5) * L), (x0 + math.cos(a - 2.5) * L, y0 + math.sin(a - 2.5) * L)]
            p.d.polygon(tri, fill=WHITE, outline=INK, width=max(2, p.ow // 2))
        if kw.get("text"):
            p.d.text((cx, cy - amp - th * 0.9), kw["text"], font=F(30 * p.k, "Black"), fill=WHITE, anchor="ms", stroke_width=int(5 * p.k), stroke_fill=INK)
    elif kind == "gassign":  # roadside gas price sign: price + small 9/10; x = centre, y = bottom; s = size; kw price, frac, ring
        w, h = 320 * k, 300 * k
        p.pbox(cx - 10 * k, by - h * 0.55, cx + 10 * k, by, (120, 120, 130))
        top = by - h
        p.pbox(cx - w / 2, top, cx + w / 2, top + h * 0.5, (36, 40, 52), r=10 * k)
        p.pbox(cx - w / 2, top - 46 * k, cx + w / 2, top + 4 * k, RED, r=10 * k)
        p.d.text((cx, top - 21 * k), kw.get("label", "REGULAR"), font=F(30 * k, "Black"), fill=WHITE, anchor="mm")
        f = F(92 * k, "Black"); pr = kw.get("price", "3.49")
        tw = f.getlength(pr)
        px0 = cx - (tw + 56 * k) / 2
        p.d.text((px0, top + h * 0.26), pr, font=f, fill=(255, 214, 80), anchor="lm")
        fx0 = px0 + tw + 6 * k
        fr = kw.get("frac", "9")
        f2 = F(34 * k, "Black")
        if not fr:
            px0 = cx - tw / 2
        if not fr:
            p.d.rectangle((cx - w / 2 + 8 * k, top + 8 * k, cx + w / 2 - 8 * k, top + h * 0.5 - 8 * k), fill=(36, 40, 52))
            p.d.text((cx, top + h * 0.26), pr, font=f, fill=(255, 214, 80), anchor="mm")
        if fr:
          p.d.text((fx0 + 22 * k, top + h * 0.15), fr, font=f2, fill=(255, 214, 80), anchor="mm")
          p.d.line((fx0 + 6 * k, top + h * 0.22, fx0 + 38 * k, top + h * 0.22), fill=(255, 214, 80), width=int(4 * k))
          p.d.text((fx0 + 22 * k, top + h * 0.3), "10", font=f2, fill=(255, 214, 80), anchor="mm")
        if kw.get("ring"):
            R = 40 * k * (1 + 0.08 * math.sin(kw.get("t", 0.0) * 5)) * (0.6 + 0.4 * min(1.0, float(kw["ring"])))
            p.d.ellipse((fx0 + 22 * k - R, top + h * 0.22 - R * 1.25, fx0 + 22 * k + R, top + h * 0.22 + R * 1.25), outline=RED, width=int(7 * k))
    elif kind == "cereal":  # generic cereal box in cut-away: flakes up to `fill` (0-1); x = centre, y = bottom; kw fill, line, name
        w, h = 210 * k, 320 * k; x0, y0 = cx - w / 2, by - h
        p.pbox(x0, y0, x0 + w, by, (250, 200, 60), r=8 * k)
        p.pbox(x0 + 16 * k, y0 + 16 * k, x0 + w - 16 * k, by - 16 * k, (255, 248, 230), r=6 * k, ow=max(2, p.ow // 2))
        fl = kw.get("fill", 0.95); iy0 = y0 + 16 * k; ih = h - 32 * k
        lvl = by - 16 * k - ih * fl
        rnd = random.Random(4)
        T_ = kw.get("t", 0.0); sh = kw.get("shake", 0.0)
        for i in range(170):  # the same flakes at every fill level, so settling reads as the pile sinking
            u, xr = rnd.random(), rnd.random()
            fx_ = x0 + 26 * k + xr * (w - 52 * k) + sh * math.sin(T_ * 31 + i) * 5 * k
            fy = by - 28 * k - u * max(1, by - 28 * k - lvl - 10 * k) + sh * math.cos(T_ * 27 + i) * 4 * k
            r = (9 + (i % 7)) * k
            p.d.ellipse((fx_ - r, fy - r * 0.7, fx_ + r, fy + r * 0.7), fill=(230, 160, 60), outline=(150, 90, 30), width=max(1, int(2 * k)))
        p.d.text((cx, y0 + 46 * k), kw.get("name", "FLAKES"), font=F(40 * k, "Black"), fill=RED, anchor="mm", stroke_width=int(4 * k), stroke_fill=WHITE)
        if kw.get("line"):  # dashed "filled to" line at the top + arrow down to the current level
            yy = iy0 + ih * 0.03; xx = x0 + 16 * k
            while xx < x0 + w - 16 * k:
                p.d.line((xx, yy, min(xx + 14 * k, x0 + w - 16 * k), yy), fill=RED, width=int(4 * k)); xx += 24 * k
            if fl < 0.9:
                p.d.line((x0 + w + 24 * k, yy, x0 + w + 24 * k, lvl), fill=RED, width=int(6 * k))
                p.d.polygon([(x0 + w + 24 * k, lvl + 4 * k), (x0 + w + 12 * k, lvl - 16 * k), (x0 + w + 36 * k, lvl - 16 * k)], fill=RED)
    elif kind in ("mapgrid", "globe"):  # flat map vs globe for great-circle routes (live: draw, plane, stretch, ring, straight, t)
        T_ = kw.get("t", 0.0)
        RED_ = (230, 60, 60)
        def _route(pts, draw, plane, width=7):
            n = max(2, int(len(pts) * clamp(draw)))
            if draw > 0:
                p.d.line(pts[:n], fill=INK, width=int((width + 5) * p.k), joint="curve")
                p.d.line(pts[:n], fill=RED_, width=int(width * p.k), joint="curve")
            if plane is not None and plane >= 0:
                i = min(len(pts) - 2, int(clamp(plane) * (len(pts) - 1)))
                (ax, ay), (bx, by_) = pts[i], pts[i + 1]
                ang = math.atan2(by_ - ay, bx - ax); L = 26 * p.k
                tri = [(ax + math.cos(ang) * L, ay + math.sin(ang) * L), (ax + math.cos(ang + 2.5) * L * 0.8, ay + math.sin(ang + 2.5) * L * 0.8), (ax + math.cos(ang - 2.5) * L * 0.8, ay + math.sin(ang - 2.5) * L * 0.8)]
                p.d.polygon(tri, fill=WHITE, outline=INK, width=max(2, p.ow // 2))
        def _city(px, py, name, below=True):
            R = 11 * p.k
            p.d.ellipse((px - R, py - R, px + R, py + R), fill=YELLOW, outline=INK, width=max(2, p.ow // 2))
            p.d.text((px, py + (34 if below else -30) * p.k), name, font=F(28 * p.k, "Black"), fill=WHITE, anchor="mm", stroke_width=int(5 * p.k), stroke_fill=INK)
        if kind == "mapgrid":
            w, h = kw.get("w", 0.86) * p.W, kw.get("h", 0.62) * p.H; cy = p.Y(y)
            x0, y0 = cx - w / 2, cy - h / 2
            p.pbox(x0, y0, x0 + w, y0 + h, (70, 130, 200), r=10 * p.k)
            st = clamp(kw.get("stretch", 1.0))
            def LY(lat):  # equal spacing (st=0) -> Mercator-like stretch (st=1); lat in -75..75
                eq = lat / 80
                me = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / math.log(math.tan(math.pi / 4 + math.radians(80) / 2))
                return cy - (eq + (me - eq) * st) * h / 2
            pole = LY(66)
            p.d.rectangle((x0 + p.ow, y0 + p.ow, x0 + w - p.ow, pole), fill=(236, 244, 250))
            for lat in range(-60, 80, 20):
                yy = LY(lat)
                p.d.line((x0, yy, x0 + w, yy), fill=(150, 190, 230), width=max(1, int(2 * p.k)))
            for i in range(1, 12):
                xx = x0 + w * i / 12
                p.d.line((xx, y0, xx, y0 + h), fill=(150, 190, 230), width=max(1, int(2 * p.k)))
            p.d.text((cx, y0 + 26 * p.k), "NORTH", font=F(26 * p.k, "Black"), fill=(120, 150, 180), anchor="mm")
            A = (x0 + w * 0.16, LY(38)); B = (x0 + w * 0.84, LY(38))
            if kw.get("straight", 1.0) > 0:
                n = 24; a_ = clamp(kw.get("straight", 1.0))
                for i in range(n):
                    if i % 2: continue
                    u0, u1 = i / n, (i + 1) / n
                    p.d.line((A[0] + (B[0] - A[0]) * u0, A[1], A[0] + (B[0] - A[0]) * u1, A[1]), fill=(255, 236, 110, int(255 * a_)), width=int(9 * p.k))
            ctl = A[1] - (A[1] - LY(68)) * 2.4 * (0.3 + 0.7 * st)
            pts = [((1 - u) ** 2 * A[0] + 2 * (1 - u) * u * cx + u * u * B[0], (1 - u) ** 2 * A[1] + 2 * (1 - u) * u * ctl + u * u * B[1]) for u in (i / 60 for i in range(61))]
            _route(pts, kw.get("draw", 1.0), kw.get("plane"))
            _city(*A, kw.get("a", "TOKYO")); _city(*B, kw.get("b", "NEW YORK"))
        else:
            R = kw.get("r", 0.32) * p.H; cy = p.Y(y)
            p.d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(60, 120, 200), outline=INK, width=p.ow)
            lay = Image.new("RGBA", (int(2 * R) + 4, int(2 * R) + 4), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); o = 2
            for i in range(12):  # meridians turning with the Earth
                lam = (i / 12 * math.pi + T_ * 0.25) % math.pi
                hw = abs(math.cos(lam)) * R
                ld.ellipse((o + R - hw, o, o + R + hw, o + 2 * R), outline=(140, 190, 240, 255), width=max(1, int(2 * p.k)))
            for lat in (-60, -30, 0, 30, 60):
                yy = o + R - math.sin(math.radians(lat)) * R; hw = math.cos(math.radians(lat)) * R
                ld.line((o + R - hw, yy, o + R + hw, yy), fill=(140, 190, 240, 255), width=max(1, int(2 * p.k)))
            ld.ellipse((o + R - R * 0.5, o + 2, o + R + R * 0.5, o + R * 0.28), fill=(236, 244, 250, 255))
            m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse((o, o, o + 2 * R, o + 2 * R), fill=255)
            lay.putalpha(Image.composite(lay.getchannel("A"), Image.new("L", lay.size, 0), m))
            p.img.alpha_composite(lay, (int(cx - R - o), int(cy - R - o)))
            p.d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=INK, width=p.ow)
            p.d.text((cx, cy - R - 24 * p.k), "N", font=F(34 * p.k, "Black"), fill=WHITE, anchor="mm", stroke_width=int(5 * p.k), stroke_fill=INK)
            ea, eb = 0.6 * R, 0.62 * R
            A = (cx - 0.55 * R, cy + 0.08 * R); B = (cx + 0.55 * R, cy + 0.08 * R)
            a0 = math.atan2(-(A[1] - cy) / eb, (A[0] - cx) / ea); a1 = math.atan2(-(B[1] - cy) / eb, (B[0] - cx) / ea)
            if kw.get("ring", 0) > 0:
                rk = clamp(kw["ring"])
                pts = [(cx + ea * math.cos(a), cy - eb * math.sin(a)) for a in (2 * math.pi * i / 90 * rk for i in range(91))]
                p.d.line(pts, fill=(255, 230, 120), width=int(5 * p.k), joint="curve")
            pts = [(cx + ea * math.cos(a), cy - eb * math.sin(a)) for a in (a0 + (a1 - a0 - 2 * math.pi * (a1 < a0)) * i / 60 for i in range(61))]
            if a1 > a0:
                pts = [(cx + ea * math.cos(a), cy - eb * math.sin(a)) for a in (a0 - (a0 + 2 * math.pi - a1) * i / 60 for i in range(61))]
            _route(pts, kw.get("draw", 1.0), kw.get("plane"))
            _city(*A, kw.get("a", "TOKYO")); _city(*B, kw.get("b", "NEW YORK"))
    elif kind == "lav":  # airliner toilet cross-section. live: valve (0-1), flush (air/waste particles), rinse, level (tank), hose, t
        T_ = kw.get("t", 0.0)
        w, h = kw.get("w", 0.92) * p.W, kw.get("h", 0.86) * p.H; cy = p.Y(y)
        Lp = lambda u, v: (cx + (u - 0.5) * w, cy + (v - 0.5) * h)
        p.d.rectangle((*Lp(0, 0), *Lp(1, 0.5)), fill=(240, 232, 216))
        p.d.rectangle((*Lp(0, 0.5), *Lp(1, 1)), fill=(170, 176, 190))
        p.d.line((*Lp(0, 0.5), *Lp(1, 0.5)), fill=INK, width=p.ow * 2)
        p.d.text(Lp(0.04, 0.05), "CABIN", font=F(30 * p.k, "Black"), fill=(150, 110, 70), anchor="lt")
        p.d.text(Lp(0.04, 0.55), "UNDER THE FLOOR", font=F(26 * p.k, "Black"), fill=(70, 76, 96), anchor="lt")
        # bowl
        bx, byy = Lp(0.28, 0.33)
        bw = 0.16 * w
        p.d.chord((bx - bw / 2, byy - bw * 0.45, bx + bw / 2, byy + bw * 0.55), 0, 180, fill=(250, 250, 252), outline=INK, width=p.ow)
        p.pbox(bx - bw * 0.55, byy - bw * 0.12, bx + bw * 0.55, byy + bw * 0.02, (230, 230, 236), r=6 * p.k)
        p.pbox(bx - bw * 0.35, byy - bw * 0.9, bx + bw * 0.25, byy - bw * 0.12, (236, 236, 242), r=8 * p.k)
        p.pbox(bx - bw * 0.05, byy + bw * 0.5, bx + bw * 0.12, Lp(0.3, 0.5)[1], (236, 236, 242), r=4 * p.k)
        # pipe: bowl -> down -> valve -> right -> tank
        path = [Lp(0.29, 0.43), Lp(0.29, 0.66), Lp(0.5, 0.66), Lp(0.6, 0.72)]
        p.d.line(path, fill=INK, width=int(34 * p.k), joint="curve")
        p.d.line(path, fill=(200, 204, 214), width=int(24 * p.k), joint="curve")
        vx, vy = Lp(0.29, 0.58); vo = clamp(kw.get("valve", 0.0)); R = 26 * p.k
        p.d.ellipse((vx - R, vy - R, vx + R, vy + R), fill=(250, 200, 70), outline=INK, width=p.ow)
        ang = vo * math.pi / 2
        p.d.line((vx - math.cos(ang) * R * 0.8, vy - math.sin(ang) * R * 0.8, vx + math.cos(ang) * R * 0.8, vy + math.sin(ang) * R * 0.8), fill=INK, width=int(6 * p.k))
        p.d.text((vx + R + 10 * p.k, vy), "VALVE", font=F(24 * p.k, "Black"), fill=INK, anchor="lm")
        # tank
        t0, t1 = Lp(0.58, 0.64), Lp(0.9, 0.92)
        p.pbox(t0[0], t0[1], t1[0], t1[1], (120, 126, 140), r=18 * p.k)
        lv = clamp(kw.get("level", 0.2))
        if lv > 0:
            p.d.rounded_rectangle((t0[0] + p.ow, t1[1] - (t1[1] - t0[1] - 2 * p.ow) * lv - p.ow, t1[0] - p.ow, t1[1] - p.ow), radius=14 * p.k, fill=tuple(kw.get("tankc", (60, 110, 170))))
        vt = clamp(kw.get("vent", 0.0))
        if vt > 0:  # vent line from the tank to the thin outside air
            a_, b_ = (t1[0] - 0.06 * w, t0[1]), Lp(0.985, 0.58)
            q = [a_, (a_[0], b_[1]), b_]
            p.d.line(q, fill=INK, width=int(22 * p.k), joint="curve"); p.d.line(q, fill=(210, 214, 224), width=int(14 * p.k), joint="curve")
            for i in range(4):
                u = (T_ * 1.2 + i / 4) % 1.0
                xx = a_[0] + (b_[0] - a_[0]) * u
                p.d.polygon([(xx + 12 * p.k, b_[1]), (xx - 6 * p.k, b_[1] - 9 * p.k), (xx - 6 * p.k, b_[1] + 9 * p.k)], fill=(120, 200, 255, int(255 * vt)))
            p.d.text(Lp(0.86, 0.53), kw.get("vtext", "THIN AIR OUTSIDE"), font=F(24 * p.k, "Black"), fill=(40, 60, 120, int(255 * vt)), anchor="mm")
        bl = clamp(kw.get("blower", 0.0))
        if bl > 0:  # ground blower: spinning fan on the vent line
            fx_, fy_ = Lp(0.94, 0.66); R2 = 30 * p.k
            p.d.ellipse((fx_ - R2, fy_ - R2, fx_ + R2, fy_ + R2), fill=(250, 200, 70), outline=INK, width=p.ow)
            for j in range(3):
                an = T_ * 9 + j * 2.094
                p.d.line((fx_, fy_, fx_ + math.cos(an) * R2 * 0.85, fy_ + math.sin(an) * R2 * 0.85), fill=INK, width=int(7 * p.k))
            p.d.text((fx_, fy_ + R2 + 18 * p.k), "BLOWER", font=F(22 * p.k, "Black"), fill=INK, anchor="mm")
        p.d.text(((t0[0] + t1[0]) / 2, t0[1] + 24 * p.k), "WASTE TANK", font=F(26 * p.k, "Black"), fill=WHITE, anchor="mm", stroke_width=int(4 * p.k), stroke_fill=INK)
        if kw.get("lowp", 0) > 0:
            p.d.text(((t0[0] + t1[0]) / 2, (t0[1] + t1[1]) / 2 + 10 * p.k), "LOW PRESSURE", font=F(24 * p.k, "Black"), fill=(255, 230, 120, int(255 * clamp(kw["lowp"]))), anchor="mm")
        hz = clamp(kw.get("hose", 0.0))
        if hz > 0:
            px0, py0 = Lp(0.9, 0.86); px1, py1 = Lp(1.02, 1.0)
            q = [(px0 + (px1 - px0) * u, py0 + (py1 - py0) * u + math.sin(u * 3) * 10 * p.k) for u in (i / 20 * hz for i in range(21))]
            p.d.line(q, fill=INK, width=int(26 * p.k), joint="curve"); p.d.line(q, fill=(60, 140, 90), width=int(18 * p.k), joint="curve")
        fl = clamp(kw.get("flush", 0.0))
        if fl > 0:
            full = [Lp(0.29, 0.36)] + path + [Lp(0.7, 0.82)]
            segs = [(a, b, math.dist(a, b)) for a, b in zip(full, full[1:])]; tot = sum(s_[2] for s_ in segs)
            rnd = random.Random(5)
            for i in range(36):
                u = (T_ * 0.9 + rnd.random()) % 1.0; dd = u * tot
                for a, b, L in segs:
                    if dd <= L:
                        px, py = a[0] + (b[0] - a[0]) * dd / L, a[1] + (b[1] - a[1]) * dd / L; break
                    dd -= L
                r = (7 + rnd.random() * 5) * p.k; jit = (rnd.random() - 0.5) * 12 * p.k
                p.d.ellipse((px - r + jit, py - r + jit, px + r + jit, py + r + jit), fill=(255, 255, 255, int(230 * fl)), outline=(90, 140, 200, int(255 * fl)), width=max(1, int(2 * p.k)))
            for i in range(5):  # cabin air rushing into the bowl
                u = (T_ * 1.4 + i / 5) % 1.0
                ax_, ay_ = bx + (i - 2) * 0.05 * w, byy - 0.18 * h + u * 0.14 * h
                p.d.line((ax_, ay_ - 26 * p.k, ax_ + (bx - ax_) * u * 0.6, ay_), fill=(120, 200, 255, int(255 * fl * (1 - u))), width=int(7 * p.k))
        rn = clamp(kw.get("rinse", 0.0))
        if rn > 0:
            for i in range(8):
                u = (T_ * 2 + i / 8) % 1.0
                dx = (i - 3.5) * bw * 0.09; dy = u * bw * 0.4
                r = 6 * p.k
                p.d.ellipse((bx + dx - r, byy + dy - r, bx + dx + r, byy + dy + r), fill=(120, 190, 255, int(255 * rn * (1 - u))))
    elif kind == "chips":  # generic chip bag; x = centre, y = bottom. live: size (bag scale), fill (chips in the window), oz (number), price
        sz = kw.get("size", 1.0); k2 = k * sz
        w, h = 230 * k2, 320 * k2; x0, y0 = cx - w / 2, by - h
        crimp = lambda yy: [(x0 + w * i / 12, yy + (6 * k2 if i % 2 else -6 * k2)) for i in range(13)]
        body = [(x0, y0 + 14 * k2)] + crimp(y0 + 8 * k2)[1:-1] + [(x0 + w, y0 + 14 * k2), (x0 + w - 8 * k2, by - 14 * k2)] + crimp(by - 8 * k2)[::-1][1:-1] + [(x0 + 8 * k2, by - 14 * k2)]
        p.d.polygon(body, fill=tuple(kw.get("color", (230, 70, 50))), outline=INK, width=p.ow)
        p.d.text((cx, y0 + 62 * k2), kw.get("name", "CRUNCH"), font=F(46 * k2, "Black"), fill=YELLOW, anchor="mm", stroke_width=int(4 * k2), stroke_fill=INK)
        wx0, wy0, wx1, wy1 = x0 + 34 * k2, y0 + 100 * k2, x0 + w - 34 * k2, by - 70 * k2
        p.d.rounded_rectangle((wx0, wy0, wx1, wy1), radius=30 * k2, fill=(255, 246, 220), outline=INK, width=max(2, p.ow // 2))
        fl = clamp(kw.get("fill", 0.85)); lvl = wy1 - (wy1 - wy0) * fl
        rnd = random.Random(9)
        for i in range(40):
            u, xr = rnd.random(), rnd.random()
            fx_, fy = wx0 + 14 * k2 + xr * (wx1 - wx0 - 28 * k2), wy1 - 12 * k2 - u * max(1, wy1 - lvl - 16 * k2)
            r = (16 + i % 6) * k2
            p.d.ellipse((fx_ - r, fy - r * 0.55, fx_ + r, fy + r * 0.55), fill=(245, 200, 90), outline=(170, 120, 40), width=max(1, int(2 * k2)))
        oz = kw.get("oz")
        if oz is not None:
            txt = ("%d OZ" % round(oz)) if abs(oz - round(oz)) < 0.05 else ("%.1f OZ" % oz)
            p.d.text((cx, by - 38 * k2), txt, font=F(34 * k2, "Black"), fill=WHITE, anchor="mm", stroke_width=int(4 * k2), stroke_fill=INK)
    elif kind in ("unittag", "pricetag", "receipt"):  # shelf tag with unit price / big price tag / itemised receipt (live counters)
        if kind == "unittag":
            w, h = 380 * k, 200 * k; x0, y0 = cx - w / 2, by - h
            p.pbox(x0, y0, x0 + w, by, (255, 250, 230), r=10 * k)
            p.d.text((x0 + 24 * k, y0 + 60 * k), "$" + kw.get("price", "4.29"), font=F(76 * k, "Black"), fill=INK, anchor="lm")
            per = kw.get("per", 0.43)
            hl = clamp(kw.get("hl", 0.0))
            if hl > 0:
                p.d.rounded_rectangle((x0 + 14 * k, y0 + 116 * k, x0 + w - 14 * k, by - 14 * k), radius=10 * k, fill=tuple(int(a + (b - a) * hl) for a, b in zip((255, 250, 230), (255, 220, 80))), outline=RED, width=max(1, int(5 * k * hl)))
            p.d.text((cx, y0 + 150 * k), "UNIT PRICE  $%.3f / OZ" % per, font=F(26 * k, "Black"), fill=RED if hl > 0.5 else INK, anchor="mm")
        elif kind == "pricetag":
            w, h = 340 * k, 220 * k; x0, y0 = cx - w / 2, by - h
            p.d.polygon([(x0, y0 + h / 2), (x0 + 50 * k, y0), (x0 + w, y0), (x0 + w, by), (x0 + 50 * k, by)], fill=tuple(kw.get("color", (255, 214, 80))), outline=INK)
            p.d.line([(x0, y0 + h / 2), (x0 + 50 * k, y0), (x0 + w, y0), (x0 + w, by), (x0 + 50 * k, by), (x0, y0 + h / 2)], fill=INK, width=p.ow)
            p.d.ellipse((x0 + 34 * k, y0 + h / 2 - 12 * k, x0 + 58 * k, y0 + h / 2 + 12 * k), fill=WHITE, outline=INK, width=max(2, p.ow // 2))
            p.d.text((cx + 25 * k, y0 + 50 * k), kw.get("label", "TICKET"), font=F(34 * k, "Black"), fill=INK, anchor="mm")
            p.d.text((cx + 25 * k, y0 + 135 * k), "$%d" % round(kw.get("val", 80)), font=F(92 * k, "Black"), fill=tuple(kw.get("vc", INK)), anchor="mm")
            if kw.get("sub"):
                p.d.text((cx + 25 * k, by - 22 * k), kw["sub"], font=F(24 * k, "Black"), fill=INK, anchor="mm")
        else:
            items = kw.get("items", [["TICKET", 80]]); n = kw.get("n", len(items))
            w = 420 * k; lh = 56 * k; h = (len(items) + 2.6) * lh; x0, y0 = cx - w / 2, by - h
            p.pbox(x0, y0, x0 + w, by, (252, 252, 248), r=6 * k)
            tot = 0.0
            for i, (lab, amt) in enumerate(items):
                a = clamp(n - i)
                if a <= 0:
                    continue
                tot += amt * a
                yy = y0 + lh * (i + 0.8) + (1 - a) * 20 * k
                col = (INK if i == 0 else RED)
                p.d.text((x0 + 24 * k, yy), lab, font=F(32 * k, "Black"), fill=col + (int(255 * a),), anchor="lm")
                p.d.text((x0 + w - 24 * k, yy), "$%d" % amt, font=F(32 * k, "Black"), fill=col + (int(255 * a),), anchor="rm")
            yl = by - lh * 1.4
            p.d.line((x0 + 20 * k, yl, x0 + w - 20 * k, yl), fill=INK, width=int(3 * k))
            p.d.text((x0 + 24 * k, by - lh * 0.7), "TOTAL", font=F(40 * k, "Black"), fill=INK, anchor="lm")
            p.d.text((x0 + w - 24 * k, by - lh * 0.7), "$%d" % round(tot), font=F(46 * k, "Black"), fill=INK, anchor="rm")
    elif kind == "bubble":  # dashed safety bubble (centre x, y = centre, r = radius as a fraction of height)
        R = kw.get("r", 0.12) * p.H; cy = p.Y(y)
        col = tuple(kw.get("color", (230, 80, 80)))
        tmp = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
        ImageDraw.Draw(tmp).ellipse((cx - R, cy - R, cx + R, cy + R), fill=col + (50,))
        p.img.alpha_composite(tmp)
        n = 28
        for i in range(n):
            if i % 2:
                continue
            a0, a1 = i / n * 360, (i + 1) / n * 360
            p.d.arc((cx - R, cy - R, cx + R, cy + R), a0, a1, fill=col, width=max(3, int(p.ow * 0.9)))
    elif kind == "dash":  # horizontal dashed altitude line across w, text at the left end
        w = kw.get("w", 0.8) * p.W; yy = by
        col = tuple(kw.get("color", (255, 255, 255)))
        xx = cx - w / 2
        while xx < cx + w / 2:
            p.d.line((xx, yy, min(xx + 24 * p.k, cx + w / 2), yy), fill=col, width=max(3, int(p.ow * 0.8)))
            xx += 40 * p.k
        if kw.get("text"):
            f = F(26 * p.k, "Black")
            p.d.text((cx - w / 2 + 0.05 * p.W, yy - 8 * p.k), kw["text"], font=f, fill=col, anchor="ls", stroke_width=int(4 * p.k), stroke_fill=INK)
    elif kind == "track":  # holding pattern racetrack (dashed), w/h as fractions
        w, h = kw.get("w", 0.4) * p.W, kw.get("h", 0.16) * p.H; cy = p.Y(y)
        col = tuple(kw.get("color", (255, 255, 255)))
        r = h / 2
        pts = []
        for i in range(60):
            a = math.pi / 2 + i / 59 * math.pi
            pts.append((cx - w / 2 + r + math.cos(a) * r, cy + math.sin(a) * r * -1))
        for i in range(60):
            a = -math.pi / 2 + i / 59 * math.pi
            pts.append((cx + w / 2 - r + math.cos(a) * r, cy + math.sin(a) * r * -1))
        pts.append(pts[0])
        dash, gap, acc, on = 22 * p.k, 16 * p.k, 0.0, True
        for a, b in zip(pts, pts[1:]):  # dash along the whole path by length
            L = math.dist(a, b); u = 0.0
            while u < L:
                step = min((dash if on else gap) - acc, L - u)
                if on:
                    p.d.line((a[0] + (b[0] - a[0]) * u / L, a[1] + (b[1] - a[1]) * u / L, a[0] + (b[0] - a[0]) * (u + step) / L, a[1] + (b[1] - a[1]) * (u + step) / L), fill=col, width=max(3, int(p.ow * 0.9)))
                u += step; acc += step
                if acc >= (dash if on else gap) - 1e-6:
                    acc, on = 0.0, not on
    elif kind == "storm":  # dark thunder cloud with a bolt
        R = 60 * k
        for dx, dy, r in [(-1.1, 0.2, 0.8), (0, -0.3, 1.1), (1.1, 0.2, 0.8), (0.5, 0.4, 0.8), (-0.5, 0.4, 0.8)]:
            p.d.ellipse((cx + dx * R - r * R * 1.3, by - 1.4 * R + dy * R - r * R, cx + dx * R + r * R * 1.3, by - 1.4 * R + dy * R + r * R), fill=(90, 96, 116), outline=INK, width=p.ow)
        for dx, dy, r in [(-1.1, 0.2, 0.8), (0, -0.3, 1.1), (1.1, 0.2, 0.8), (0.5, 0.4, 0.8), (-0.5, 0.4, 0.8)]:
            p.d.ellipse((cx + dx * R - r * R * 1.3 + p.ow, by - 1.4 * R + dy * R - r * R + p.ow, cx + dx * R + r * R * 1.3 - p.ow, by - 1.4 * R + dy * R + r * R - p.ow), fill=(90, 96, 116))
        if kw.get("bolt", 1.0) > 0.5:  # "bolt": 0 hides it, "blen" stretches it down
            bl = kw.get("blen", 1.0)
            bolt = [(0, 0), (-0.25, 0.9 * bl), (0.05, 0.9 * bl), (-0.2, 1.8 * bl), (0.4, 0.6 * bl), (0.1, 0.6 * bl), (0.3, 0)]
            p.d.polygon([(cx + a * R, by - 0.6 * R + b * R) for a, b in bolt], fill=YELLOW, outline=INK, width=max(2, p.ow // 2))
    elif kind == "ship":  # cargo ship from the side, bow to the right; y = waterline, "draft" = share of the hull below it
        w, h = 420 * k, 90 * k
        dr = kw.get("draft", 0.45); top, bot = by - h * (1 - dr), by + h * dr
        hull = [(cx - w / 2, top), (cx + w / 2 + 20 * k, top - 12 * k), (cx + w / 2 - 30 * k, bot), (cx - w / 2 + 14 * k, bot)]
        p.d.polygon(hull, fill=tuple(kw.get("color", (200, 60, 50))), outline=INK)
        p.d.line(hull + [hull[0]], fill=INK, width=p.ow)
        p.d.polygon([(cx - w / 2 + 14 * k, bot - 12 * k), (cx + w / 2 - 24 * k, bot - 12 * k), (cx + w / 2 - 30 * k, bot), (cx - w / 2 + 14 * k, bot)], fill=(120, 40, 40))
        p.d.line((cx - w / 2, top + 16 * k, cx + w / 2 + 14 * k, top + 4 * k), fill=WHITE, width=max(2, int(4 * k)))
        cols = [(60, 120, 200), (240, 180, 40), (60, 160, 90), (220, 90, 60), (150, 150, 160)]
        for i in range(int(kw.get("cargo", 5))):  # container stacks
            x0 = cx - w / 2 + 110 * k + i * 52 * k
            for j in range(2):
                p.pbox(x0, top - (j + 1) * 26 * k, x0 + 48 * k, top - j * 26 * k, cols[(i + j) % 5], ow=max(2, p.ow // 2))
        p.pbox(cx - w / 2 + 16 * k, top - 92 * k, cx - w / 2 + 92 * k, top, WHITE)
        for i in range(3):
            p.pbox(cx - w / 2 + 24 * k + i * 22 * k, top - 82 * k, cx - w / 2 + 38 * k + i * 22 * k, top - 68 * k, (170, 210, 240), ow=max(2, p.ow // 2))
        p.pbox(cx - w / 2 + 40 * k, top - 120 * k, cx - w / 2 + 60 * k, top - 92 * k, (60, 60, 70))
    elif kind == "cube":  # solid steel block; bottom at y
        a = 110 * k * kw.get("size", 1.0)
        p.pbox(cx - a / 2, by - a, cx + a / 2, by, tuple(kw.get("color", (150, 156, 168))), r=6 * k)
        p.d.polygon([(cx - a / 2 + 8 * k, by - a + 8 * k), (cx + a / 2 - 8 * k, by - a + 8 * k), (cx + a / 2 - 22 * k, by - a + 22 * k), (cx - a / 2 + 22 * k, by - a + 22 * k)], fill=(200, 206, 216))
        if kw.get("label"):
            p.d.text((cx, by - a / 2 + 8 * k), kw["label"], font=F(30 * k * kw.get("size", 1.0), "Black"), fill=WHITE, anchor="mm", stroke_width=int(3 * k), stroke_fill=INK)
    elif kind == "water":  # see-through water from y down: put it AFTER the props it should cover
        t = kw.get("t", 0.0)
        col = tuple(kw.get("color", (30, 110, 190))) + (int(kw.get("alpha", 140)),)
        x0, x1 = cx - p.W * kw.get("w", 1.0) / 2, cx + p.W * kw.get("w", 1.0) / 2
        n = 40; amp = 8 * k * kw.get("chop", 1.0)
        pts = [(x0 + (x1 - x0) * i / n, by + amp * math.sin(i * 0.9 + t * 4)) for i in range(n + 1)]
        top = max(0, int(by - amp - 4))
        lay = Image.new("RGBA", (int(p.W), int(p.H) - top), (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon([(x_, y_ - top) for x_, y_ in pts] + [(x1, p.H - top), (x0, p.H - top)], fill=col)
        if p.img.mode == "RGBA":
            p.img.alpha_composite(lay, (0, top))
        else:
            p.img.paste(lay, (0, top), lay)
        p.d.line(pts, fill=(200, 236, 250), width=max(2, int(5 * k)))
    elif kind == "wave":  # one big breaking wave, its base at y, "h" = height in screen fractions, crest curls left
        t = kw.get("t", 0.0)
        hh = kw.get("h", 0.3) * p.H; w = kw.get("w", 0.7) * p.W
        n = 48; pts = []
        for i in range(n + 1):
            u = i / n; xx = cx - w / 2 + w * u
            yy = by - hh * math.exp(-((u - 0.6) / 0.2) ** 2) - 6 * k * math.sin(u * 20 + t * 5)
            pts.append((xx, yy))
        tipx, tipy = cx - w / 2 + w * 0.6, by - hh
        curl = [(tipx, tipy), (tipx - hh * 0.32, tipy + hh * 0.08), (tipx - hh * 0.38, tipy + hh * 0.26), (tipx - hh * 0.24, tipy + hh * 0.2), (tipx - hh * 0.1, tipy + hh * 0.06)]
        p.d.polygon(pts + [(cx + w / 2, p.H), (cx - w / 2, p.H)], fill=tuple(kw.get("color", (40, 100, 170))))
        p.d.line(pts, fill=INK, width=p.ow)
        p.d.polygon(curl, fill=(236, 248, 252), outline=INK)
        p.d.line(curl + [curl[0]], fill=INK, width=max(2, p.ow // 2))
        rnd = random.Random(7)
        for i in range(10):  # foam along the face
            u = 0.42 + rnd.random() * 0.16; yy = by - hh * math.exp(-((u - 0.6) / 0.2) ** 2) * (0.4 + rnd.random() * 0.5)
            r = (6 + rnd.random() * 8) * k
            p.d.ellipse((cx - w / 2 + w * u - r, yy - r, cx - w / 2 + w * u + r, yy + r), fill=(220, 240, 250))
    elif kind == "bucket":
        w, h = 60 * k, 64 * k
        p.d.polygon([(cx - w / 2, by - h), (cx + w / 2, by - h), (cx + w * 0.38, by), (cx - w * 0.38, by)], fill=tuple(kw.get("color", (230, 90, 60))), outline=INK)
        p.d.line([(cx - w / 2, by - h), (cx + w / 2, by - h), (cx + w * 0.38, by), (cx - w * 0.38, by), (cx - w / 2, by - h)], fill=INK, width=p.ow)
        p.d.ellipse((cx - w / 2, by - h - 8 * k, cx + w / 2, by - h + 8 * k), fill=(60, 140, 210), outline=INK, width=max(2, p.ow // 2))
        p.d.arc((cx - w / 2, by - h - 40 * k, cx + w / 2, by - h + 20 * k), 180, 360, fill=INK, width=max(2, p.ow // 2))
    elif kind == "rig":  # offshore platform: legs from below the waterline (y = deck bottom), deck, derrick
        w = 200 * k; legs = kw.get("legs", 0.25) * p.H
        for dx in (-0.4, -0.13, 0.13, 0.4):
            p.pbox(cx + dx * w - 7 * k, by, cx + dx * w + 7 * k, by + legs, (230, 190, 60), ow=max(2, p.ow // 2))
        p.pbox(cx - w / 2, by - 30 * k, cx + w / 2, by, (200, 200, 206))
        p.pbox(cx - w * 0.45, by - 80 * k, cx - w * 0.1, by - 30 * k, WHITE)
        p.d.polygon([(cx + w * 0.1, by - 30 * k), (cx + w * 0.4, by - 30 * k), (cx + w * 0.25, by - 150 * k)], outline=INK, fill=None)
        p.d.line([(cx + w * 0.1, by - 30 * k), (cx + w * 0.25, by - 150 * k), (cx + w * 0.4, by - 30 * k)], fill=(220, 60, 50), width=p.ow)
        if kw.get("laser", 0) > 0:  # downward laser gauge from the deck edge (on: 1)
            lx = cx - w * 0.5 - 20 * k
            p.pbox(lx - 12 * k, by - 16 * k, lx + 12 * k, by + 4 * k, (60, 60, 70), ow=max(2, p.ow // 2))
            yy = by + 6 * k; L_ = legs * kw.get("laser", 1.0); step = 18 * k
            while yy < by + L_:
                p.d.line((lx, yy, lx, min(yy + step * 0.6, by + L_)), fill=(255, 60, 60), width=max(2, int(5 * k)))
                yy += step
    elif kind == "building":  # plain apartment block with "floors" storeys, bottom at y
        fl = int(kw.get("floors", 8)); fh = 26 * k; w = 90 * k
        p.pbox(cx - w / 2, by - fl * fh, cx + w / 2, by, tuple(kw.get("color", (226, 200, 160))))
        for i in range(fl):
            for j in range(3):
                x0 = cx - w / 2 + 12 * k + j * 26 * k
                p.pbox(x0, by - (i + 1) * fh + 6 * k, x0 + 16 * k, by - i * fh - 6 * k, (170, 210, 240), ow=max(1, p.ow // 3))
    elif kind == "seabed":  # sea floor cross-section from y down, with one deep trench at x
        rnd = random.Random(2); n = 30; pts = []
        for i in range(n + 1):
            u = i / n; xx = u * p.W
            d = math.exp(-((u - kw.get("tx", 0.5)) / 0.025) ** 2) * kw.get("depth", 0.35) * p.H
            pts.append((xx, by + d + 10 * k * math.sin(u * 17)))
        p.d.polygon(pts + [(p.W, p.H), (0, p.H)], fill=(150, 110, 80), outline=INK)
        p.d.line(pts, fill=INK, width=p.ow)
    elif kind == "satellite":
        w = 50 * k
        p.pbox(cx - w * 0.4, by - w * 1.2, cx + w * 0.4, by - w * 0.4, (220, 220, 230), r=4 * k)
        for sgn in (-1, 1):
            x0 = cx + sgn * w * 0.5; x1 = cx + sgn * w * 2.0
            p.pbox(min(x0, x1), by - w, max(x0, x1), by - w * 0.6, (60, 100, 180))
        p.d.line((cx, by - w * 0.4, cx, by - w * 0.1), fill=INK, width=p.ow)
        p.d.ellipse((cx - w * 0.15, by - w * 0.2, cx + w * 0.15, by + w * 0.05), fill=GREY, outline=INK, width=max(2, p.ow // 2))
    elif kind == "blip":  # radar blip with a data tag (text)
        col = tuple(kw.get("color", (120, 255, 150)))
        R = 10 * k
        p.d.polygon([(cx, by - 2 * R), (cx + R, by), (cx - R, by)], fill=col)
        p.d.line((cx + R, by - R, cx + 3 * R, by - 3 * R), fill=col, width=max(2, int(2 * k)))
        if kw.get("text"):
            p.d.text((cx + 3.4 * R, by - 3.4 * R), kw["text"], font=F(24 * k, "Black"), fill=col, anchor="ls")
    elif kind == "tower":  # airport control tower (exterior)
        w = 60 * k
        p.pbox(cx - w * 0.35, by - w * 4, cx + w * 0.35, by, (220, 216, 206))
        p.d.polygon([(cx - w * 1.0, by - w * 4.0), (cx + w * 1.0, by - w * 4.0), (cx + w * 0.8, by - w * 4.9), (cx - w * 0.8, by - w * 4.9)], fill=(110, 170, 210), outline=INK)
        p.d.line([(cx - w * 1.0, by - w * 4.0), (cx + w * 1.0, by - w * 4.0), (cx + w * 0.8, by - w * 4.9), (cx - w * 0.8, by - w * 4.9), (cx - w * 1.0, by - w * 4.0)], fill=INK, width=p.ow)
        for i in range(1, 4):
            xx = cx - w * 0.9 + i * w * 0.45
            p.d.line((xx, by - w * 4.0, xx + (cx - xx) * 0.1, by - w * 4.9), fill=INK, width=max(2, p.ow // 2))
        p.pbox(cx - w * 0.9, by - w * 5.3, cx + w * 0.9, by - w * 4.9, (200, 196, 186))
        p.d.line((cx, by - w * 5.3, cx, by - w * 5.9), fill=INK, width=p.ow)
        p.d.ellipse((cx - w * 0.1, by - w * 6.0, cx + w * 0.1, by - w * 5.8), fill=RED, outline=INK, width=2)

# ------------------------------------------------------------------ labels (pop-ins)
def label(p, text, x, y, style="tag", size=40, color=None, arrow=None, rot=0):
    """Sign / tag / note / burst with optional hand-drawn arrow towards `arrow` (x, y)."""
    k = p.k
    if arrow:
        ax, ay = p.X(arrow[0]), p.Y(arrow[1]); sx, sy = p.X(x), p.Y(y)
        mx, my = (sx + ax) / 2 + (ay - sy) * 0.18, (sy + ay) / 2 - (ax - sx) * 0.18
        pts = [((1 - t) ** 2 * sx + 2 * (1 - t) * t * mx + t * t * ax, (1 - t) ** 2 * sy + 2 * (1 - t) * t * my + t * t * ay) for t in [i / 16 for i in range(17)]]
        pts = pts[3:]
        p.d.line(pts, fill=INK, width=int(7 * k), joint="curve")
        a = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
        for da in (2.6, -2.6):
            p.d.line((ax, ay, ax + math.cos(a + da) * 26 * k, ay + math.sin(a + da) * 26 * k), fill=INK, width=int(7 * k))
    lines = text.split("\n")
    f = F(size * k, "Black")
    tw = max(f.getlength(l) for l in lines); lh = size * k * 1.12; th = lh * len(lines)
    padx, pady = 22 * k, 14 * k
    cx, cy = p.X(x), p.Y(y)
    lay = Image.new("RGBA", (int(tw + padx * 2 + 30 * k), int(th + pady * 2 + 30 * k)), (0, 0, 0, 0))
    lp = Pen(lay, k); lp.ow = p.ow
    x0, y0, x1, y1 = 15 * k, 15 * k, 15 * k + tw + padx * 2, 15 * k + th + pady * 2
    ink = INK
    if style == "burst":
        bc = color or YELLOW
        cxl, cyl = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2 * 1.3 + 8 * k, (y1 - y0) / 2 * 1.5 + 8 * k
        pts = []
        for i in range(28):
            a = i / 28 * 2 * math.pi
            rr = 1.0 if i % 2 == 0 else 0.8
            pts.append((cxl + math.cos(a) * rx * rr * 1.05, cyl + math.sin(a) * ry * rr * 1.25))
        lay = Image.new("RGBA", (int(rx * 2.6 + 30 * k), int(ry * 3 + 30 * k)), (0, 0, 0, 0)); lp = Pen(lay, k); lp.ow = p.ow
        ox, oy = lay.width / 2 - cxl, lay.height / 2 - cyl
        pts = [(a + ox, b + oy) for a, b in pts]; x0 += ox; x1 += ox; y0 += oy; y1 += oy
        lp.d.polygon(pts, fill=bc); lp.d.line(pts + [pts[0]], fill=INK, width=p.ow)
    elif style == "sign":  # white board with a red top bar
        lp.pbox(x0, y0, x1, y1, color or WHITE, r=6 * k)
    elif style == "note":  # sticky note
        lp.pbox(x0, y0, x1, y1, color or (255, 236, 130), r=2 * k)
    elif style == "red":
        lp.pbox(x0, y0, x1, y1, color or RED, r=8 * k); ink = WHITE
    elif style == "dark":
        lp.pbox(x0, y0, x1, y1, color or (40, 40, 52), r=8 * k); ink = WHITE
    elif style == "item":  # in-world part name: bold coloured word with a dark outline, no box (use rot to lie along the object)
        ink = color or (236, 84, 170)
    else:  # tag: price tag with a hole
        lp.pbox(x0, y0, x1, y1, color or WHITE, r=10 * k)
    yy = (y0 + y1) / 2 - th / 2 + lh / 2
    for l in lines:
        if style == "item":
            lp.d.text(((x0 + x1) / 2, yy), l, font=f, fill=ink, anchor="mm", stroke_width=max(3, int(size * k * 0.12)), stroke_fill=(52, 24, 70))
        else:
            lp.d.text(((x0 + x1) / 2, yy), l, font=f, fill=ink, anchor="mm")
        yy += lh
    if rot:
        lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    p.img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))


def headline(p, lines):
    """Big comic headline at the top (hook / chapter shots), white or yellow with a thick dark stroke."""
    y = 0.035
    for s, c in lines:
        f = p.fit(s, 0.9, 150, head=True)
        p.d.text((p.W / 2, p.Y(y)), s, font=f, fill=COLS.get(c, WHITE), anchor="mt", stroke_width=int(10 * p.k), stroke_fill=INK)
        y += f.size / p.H * 0.98


# ------------------------------------------------------------------ boards (charts drawn inside the scene)
def board(p, spec, box, t=99.0, times=None):
    """Chart drawn inside `box` (fractions) of a screen/whiteboard. spec kinds: bars, line, big, split, list."""
    x0, y0, x1, y1 = box
    kind = spec["kind"]; k = p.k
    if spec.get("bg"):
        p.box(x0, y0, x1, y1, tuple(spec["bg"]), r=4, ow=0)
    title = spec.get("title")
    if title:
        f = p.fit(title, (x1 - x0) * 0.9, 34)
        p.d.text((p.X((x0 + x1) / 2), p.Y(y0) + 26 * k), title, font=f, fill=INK, anchor="mm")
        y0 += 0.065
    T = lambda i: (times[i] if times and i < len(times) and times[i] is not None else 0.0)
    if kind == "bars":
        items = spec["items"]; n = len(items); mx = max(v for _, v, *_ in items) or 1
        bw = (x1 - x0) / n
        for i, it in enumerate(items):
            lab, v = it[0], it[1]; col = it[2] if len(it) > 2 else (BLUE if i else RED)
            g = ease(clamp((t - T(i)) / 0.6))
            bx0 = x0 + bw * (i + 0.2); bx1 = x0 + bw * (i + 0.8)
            top = y1 - 0.07 - (y1 - y0 - 0.16) * v / mx * g
            p.box(bx0, top, bx1, y1 - 0.07, tuple(col))
            disp = it[3] if len(it) > 3 else spec.get("fmt", "{}").format(v)
            p.text((bx0 + bx1) / 2, top - 0.03, disp if g > 0.95 else "", 34, INK)
            fl = p.fit(lab, bw * 0.95, 24, "ExtraBold")
            p.d.text((p.X((bx0 + bx1) / 2), p.Y(y1 - 0.035)), lab, font=fl, fill=INK, anchor="mm")
        p.line([(x0 + 0.01, y1 - 0.07), (x1 - 0.01, y1 - 0.07)], 0.8)
    elif kind == "line":
        pts = spec["points"]; xs = [a for a, _ in pts]; ys = [b for _, b in pts]
        lo, hi = spec.get("lo", min(ys) * 0.8), spec.get("hi", max(ys) * 1.1)
        px = lambda a: x0 + 0.04 + (x1 - x0 - 0.08) * (a - xs[0]) / (xs[-1] - xs[0] or 1)
        py = lambda b: y1 - 0.08 - (y1 - y0 - 0.16) * (b - lo) / (hi - lo or 1)
        g = ease(clamp((t - T(0)) / 1.6))
        m = max(2, int(len(pts) * g + 0.999)) if g > 0 else 0
        p.line([(x0 + 0.02, y1 - 0.08), (x1 - 0.02, y1 - 0.08)], 0.6)
        if m:
            P = [(px(a), py(b)) for a, b in pts[:m]]
            p.line(P, 1.4, tuple(spec.get("color", RED)))
            for (a, b), (X, Y) in zip(pts[:m], P):
                p.oval(X - 0.008, Y - 0.014, X + 0.008, Y + 0.014, WHITE, ow=max(2, p.ow // 2))
                p.text(X, Y - 0.045, spec.get("fmt", "{}").format(b), 26, INK)
                p.text(X, y1 - 0.04, str(a), 24, INK)
    elif kind == "big":
        g = ease(clamp((t - T(0)) / 0.5))
        lines = spec["value"].split("\n")
        f = min((p.fit(l, (x1 - x0) * 0.9, 150 if len(lines) == 1 else 110) for l in lines), key=lambda q: q.size)
        lh = f.size * 1.05 / p.H
        yy = (y0 + y1) / 2 - 0.02 - lh * (len(lines) - 1) / 2
        if g > 0:
            for l in lines:
                p.d.text((p.X((x0 + x1) / 2), p.Y(yy)), l, font=f, fill=tuple(spec.get("color", RED)), anchor="mm")
                yy += lh
        if spec.get("sub"):
            f2 = p.fit(spec["sub"], (x1 - x0) * 0.9, 34, "ExtraBold")
            p.d.text((p.X((x0 + x1) / 2), p.Y(y1 - 0.06)), spec["sub"], font=f2, fill=INK, anchor="mm")
    elif kind == "split":  # one dollar coin split into parts
        parts = spec["parts"]  # [(label, cents, color)]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 0.01
        R = min(x1 - x0, (y1 - y0) * p.H / p.W) * 0.4
        RR = R * p.W
        a0 = -90
        for i, (lab, c, col) in enumerate(parts):
            g = ease(clamp((t - T(i)) / 0.5))
            a1 = a0 + 360 * c / 100 * g
            if g > 0:
                p.d.pieslice((p.X(cx) - RR, p.Y(cy) - RR, p.X(cx) + RR, p.Y(cy) + RR), a0, a1, fill=tuple(col), outline=INK, width=p.ow)
            a0 += 360 * c / 100
        a0 = -90
        for i, (lab, c, col) in enumerate(parts):
            am = math.radians(a0 + 180 * c / 100); a0 += 360 * c / 100
            if t >= T(i) + 0.4:
                side = 1 if math.cos(am) >= 0 else -1
                lx = p.X(cx) + side * RR * 1.25; ly = p.Y(cy) + math.sin(am) * RR * 0.5
                p.d.line((p.X(cx) + math.cos(am) * RR * 0.75, p.Y(cy) + math.sin(am) * RR * 0.75, lx - side * 12 * k, ly), fill=INK, width=max(2, int(3 * k)))
                anc = "lm" if side > 0 else "rm"
                p.d.text((lx, ly - 22 * k), spec.get("fmt", "{}¢").format(c), font=F(64 * k, "Black"), fill=tuple(col) if False else INK, anchor=anc)
                p.d.text((lx, ly + 30 * k), lab, font=F(28 * k, "ExtraBold"), fill=INK, anchor=anc)
    elif kind == "boxes":  # fare buckets: boxes with letter, price, seats; closed ones crossed out
        items = spec["items"]  # [letter, price, seats, state] state: open|closed|next
        n = len(items); bw = (x1 - x0 - 0.04) / n
        for i, it in enumerate(items):
            letter, price, seats = it[0], it[1], it[2]; state = it[3] if len(it) > 3 else "open"
            if t < T(i):
                continue
            bx0 = x0 + 0.02 + bw * i + 0.008; bx1 = bx0 + bw - 0.016
            hgt = (y1 - y0 - 0.14) * (0.6 + 0.4 * (i + 1) / n)
            top = y1 - 0.06 - hgt
            col = {"open": (214, 170, 110), "closed": (190, 190, 196), "next": (255, 210, 90)}[state]
            p.box(bx0, top, bx1, y1 - 0.06, col, r=6)
            p.line([(bx0 + 0.01, top + 0.05), ((bx0 + bx1) / 2, top + 0.025), (bx1 - 0.01, top + 0.05)], 0.5, shade(col, 0.7))
            fl = p.fit(letter, bw * 0.6, 60)
            p.d.text((p.X((bx0 + bx1) / 2), p.Y(top + hgt * 0.3)), letter, font=fl, fill=INK, anchor="mm")
            fp = p.fit(price, bw * 0.8, 40)
            p.d.text((p.X((bx0 + bx1) / 2), p.Y(top + hgt * 0.58)), price, font=fp, fill=INK, anchor="mm")
            if seats:
                fs = p.fit(seats, bw * 0.8, 24, "ExtraBold")
                p.d.text((p.X((bx0 + bx1) / 2), p.Y(top + hgt * 0.82)), seats, font=fs, fill=INK, anchor="mm")
            if state == "closed":
                p.line([(bx0 + 0.008, top + 0.01), (bx1 - 0.008, y1 - 0.07)], 1.4, RED)
                p.line([(bx1 - 0.008, top + 0.01), (bx0 + 0.008, y1 - 0.07)], 1.4, RED)
                fc = F(24 * k, "Black")
                p.d.text((p.X((bx0 + bx1) / 2), p.Y(top - 0.025)), "SOLD OUT", font=fc, fill=RED, anchor="mm")
        p.line([(x0 + 0.01, y1 - 0.06), (x1 - 0.01, y1 - 0.06)], 0.8)
    elif kind == "shop":  # made-up game store: coin bundles, one item, the wallet. at: [bundle0, bundle1, ..., item, wallet]
        bundles = spec.get("bundles", []); nb = len(bundles)
        item = spec.get("item"); wallet = spec.get("wallet")
        cw = (x1 - x0 - 0.04) / max(nb + (1 if item else 0), 1)
        for i, (coins, price) in enumerate(bundles):
            if t < T(i):
                continue
            bx0 = x0 + 0.02 + cw * i + 0.008; bx1 = bx0 + cw - 0.016; top = y0 + 0.02; bot = y1 - (0.12 if wallet else 0.04)
            hi = spec.get("hi") == i
            p.box(bx0, top, bx1, bot, (70, 60, 140) if not hi else (110, 80, 200), r=10)
            for j in range(3):  # coin pile
                coin(p, (bx0 + bx1) / 2 + (j - 1) * 0.03, top + 0.13 - (j % 2) * 0.02, 0.026)
            f1 = p.fit(f"{coins} COINS", cw * 0.85, 34)
            p.d.text((p.X((bx0 + bx1) / 2), p.Y(top + 0.25)), f"{coins} COINS", font=f1, fill=YELLOW, anchor="mm")
            p.box(bx0 + 0.02, bot - 0.1, bx1 - 0.02, bot - 0.03, GREEN, r=8)
            p.text((bx0 + bx1) / 2, bot - 0.065, price, 34, WHITE)
        if item:
            i = nb
            if t >= T(i):
                bx0 = x0 + 0.02 + cw * i + 0.008; bx1 = bx0 + cw - 0.016; top = y0 + 0.02; bot = y1 - (0.12 if wallet else 0.04)
                p.box(bx0, top, bx1, bot, (230, 120, 60), r=10)
                hx = (bx0 + bx1) / 2  # a simple cape icon
                p.d.polygon([(p.X(hx - 0.035), p.Y(top + 0.05)), (p.X(hx + 0.035), p.Y(top + 0.05)), (p.X(hx + 0.05), p.Y(top + 0.2)), (p.X(hx - 0.05), p.Y(top + 0.2))],
                            fill=RED, outline=INK, width=p.ow)
                p.oval(hx - 0.012, top + 0.03, hx + 0.012, top + 0.07, YELLOW)
                f1 = p.fit(item[0], cw * 0.85, 30)
                p.d.text((p.X(hx), p.Y(top + 0.25)), item[0], font=f1, fill=WHITE, anchor="mm")
                p.box(bx0 + 0.02, bot - 0.1, bx1 - 0.02, bot - 0.03, (40, 30, 70), r=8)
                p.text(hx, bot - 0.065, f"{item[1]} COINS", 30, YELLOW)
        if wallet is not None and t >= T(nb + (1 if item else 0)):
            p.box(x0 + 0.02, y1 - 0.1, x1 - 0.02, y1 - 0.025, (30, 26, 50), r=8)
            p.text((x0 + x1) / 2, y1 - 0.0625, f"YOUR COINS: {wallet}", 34, YELLOW)
    elif kind == "list":
        items = spec["items"]; yy = y0 + 0.03
        for i, s in enumerate(items):
            if t < T(i):
                continue
            p.oval(x0 + 0.03, yy - 0.012, x0 + 0.045, yy + 0.014, spec.get("bullet", RED))
            f = p.fit(s, (x1 - x0) - 0.1, 34, "ExtraBold")
            p.d.text((p.X(x0 + 0.06), p.Y(yy)), s, font=f, fill=INK, anchor="lm")
            yy += (y1 - y0 - 0.06) / max(len(items), 3)


# ------------------------------------------------------------------ sets
def _floor(p, y, c1, c2, kind="planks"):
    p.d.rectangle((0, p.Y(y), p.W, p.H), fill=c1)
    p.d.line((0, p.Y(y), p.W, p.Y(y)), fill=INK, width=p.ow)
    if kind == "planks":
        n = 7
        for i in range(1, n):
            yy = y + (1 - y) * (i / n) ** 1.4
            p.d.line((0, p.Y(yy), p.W, p.Y(yy)), fill=c2, width=max(2, p.ow // 2))
        for i in range(-8, 9):
            p.d.line((p.X(0.5 + i * 0.05), p.Y(y), p.X(0.5 + i * 0.16), p.H), fill=c2, width=max(2, p.ow // 2))
    elif kind == "tiles":
        for i in range(-10, 11):
            p.d.line((p.X(0.5 + i * 0.06), p.Y(y), p.X(0.5 + i * 0.2), p.H), fill=c2, width=max(2, p.ow // 2))
        for i in range(1, 6):
            yy = y + (1 - y) * (i / 6) ** 1.5
            p.d.line((0, p.Y(yy), p.W, p.Y(yy)), fill=c2, width=max(2, p.ow // 2))
    elif kind == "carpet":
        rnd = random.Random(3)
        for i in range(160):
            xx, yy = rnd.random(), y + 0.02 + rnd.random() * (0.98 - y)
            r = 6 * p.k * (0.6 + (yy - y) * 2)
            p.d.ellipse((p.X(xx) - r, p.Y(yy) - r * 0.5, p.X(xx) + r, p.Y(yy) + r * 0.5), fill=c2)


def _window(p, x0, y0, x1, y1, night=False):
    p.box(x0, y0, x1, y1, (180, 220, 245) if not night else (40, 50, 90), ow=int(p.ow * 1.4))
    # skyline
    rnd = random.Random(int(x0 * 100))
    x = x0
    while x < x1 - 0.005:
        w = 0.02 + rnd.random() * 0.03; h = 0.25 + rnd.random() * 0.5
        top = y1 - (y1 - y0) * h
        p.d.rectangle((p.X(x), p.Y(top), p.X(min(x + w, x1)), p.Y(y1)), fill=(150, 172, 196) if not night else (30, 36, 64))
        x += w + 0.004
    p.d.line((p.X((x0 + x1) / 2), p.Y(y0), p.X((x0 + x1) / 2), p.Y(y1)), fill=INK, width=p.ow)
    p.box(x0, y0, x1, y1, None, ow=int(p.ow * 1.4))
    p.box(x0 - 0.008, y1, x1 + 0.008, y1 + 0.02, (236, 230, 220))


def _poster(p, x0, y0, x1, y1, col, title, seed=1):
    rnd = random.Random(seed)
    p.box(x0 - 0.008, y0 - 0.012, x1 + 0.008, y1 + 0.012, (200, 160, 60))
    p.box(x0, y0, x1, y1, col)
    cx = (x0 + x1) / 2
    shape = seed % 3
    if shape == 0:
        p.oval(cx - 0.03, y0 + 0.06, cx + 0.03, y0 + 0.17, tint(col, 1.5))
    elif shape == 1:
        p.poly([(cx, y0 + 0.05), (cx + 0.04, y0 + 0.18), (cx - 0.04, y0 + 0.18)], tint(col, 1.5))
    else:
        p.box(cx - 0.035, y0 + 0.06, cx + 0.035, y0 + 0.17, tint(col, 1.5), r=8)
    f = p.fit(title, (x1 - x0) * 0.85, 30, head=True)
    p.d.text((p.X(cx), p.Y(y1 - 0.05)), title, font=f, fill=WHITE, anchor="mm", stroke_width=int(3 * p.k), stroke_fill=INK)


def _sky(p, y1, top=(130, 196, 240), bot=(196, 230, 250), clouds=True):
    for i in range(40):
        a = i / 39
        c = tuple(int(top[j] + (bot[j] - top[j]) * a) for j in range(3))
        p.d.rectangle((0, p.Y(y1 * i / 40), p.W, p.Y(y1 * (i + 1) / 40) + 1), fill=c)
    if not clouds:
        return
    rnd = random.Random(7)
    for i in range(4):
        cx, cy = 0.1 + i * 0.27 + rnd.random() * 0.05, 0.08 + rnd.random() * 0.1
        for dx, dy, r in [(-0.03, 0.01, 0.025), (0, -0.005, 0.035), (0.035, 0.01, 0.025)]:
            R = r * p.H
            p.d.ellipse((p.X(cx + dx) - R * 1.4, p.Y(cy + dy) - R, p.X(cx + dx) + R * 1.4, p.Y(cy + dy) + R), fill=WHITE)


def _building(p, x0, x1, top, ground, col, sign=None, signc=RED, awning=None, door=True, windows=True):
    p.box(x0, top, x1, ground, col)
    if windows:
        n = max(2, int((x1 - x0) / 0.05))
        for r in range(2):
            for i in range(n):
                wx = x0 + (x1 - x0) * (i + 0.25) / n; ww = (x1 - x0) / n * 0.5
                wy = top + 0.05 + r * 0.11
                if wy + 0.07 < ground - 0.2:
                    p.box(wx, wy, wx + ww, wy + 0.07, (190, 220, 240), ow=max(2, p.ow // 2))
    if awning:
        n = 8
        for i in range(n):
            ax0 = x0 + (x1 - x0) * i / n; ax1 = x0 + (x1 - x0) * (i + 1) / n
            p.poly([(ax0, ground - 0.2), (ax1, ground - 0.2), (ax1 + 0.004, ground - 0.15), (ax0 + 0.004, ground - 0.15)], awning if i % 2 == 0 else WHITE, ow=max(2, p.ow // 2))
    if door:
        dx = (x0 + x1) / 2
        p.box(dx - 0.035, ground - 0.14, dx + 0.035, ground, (120, 170, 200))
        p.line([(dx, ground - 0.14), (dx, ground)], 0.5)
    if sign:
        f = p.fit(sign, (x1 - x0) * 0.8, 46)
        tw = f.getlength(sign) / p.W
        sy = ground - 0.27
        p.box((x0 + x1) / 2 - tw / 2 - 0.015, sy - 0.035, (x0 + x1) / 2 + tw / 2 + 0.015, sy + 0.035, signc, r=6)
        p.d.text((p.X((x0 + x1) / 2), p.Y(sy)), sign, font=f, fill=WHITE, anchor="mm")


def build_set(name, W, H, k, rects=None):
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    p = Pen(img, k, rects)
    if name in ("office", "boardroom"):
        p.d.rectangle((0, 0, W, H), fill=(238, 228, 210))
        p.box(-0.01, 0.6, 1.01, 0.63, (220, 210, 190))
        _window(p, 0.06, 0.1, 0.3, 0.52)
        if name == "boardroom":  # wall screen for charts
            p.box(0.36, 0.06, 0.94, 0.56, (40, 40, 48), r=10)
            p.box(0.375, 0.08, 0.925, 0.54, PAPER, r=4)
            _floor(p, 0.7, (170, 150, 130), (150, 130, 112), "tiles")
        else:
            p.box(0.35, 0.12, 0.62, 0.42, WHITE, r=4)  # whiteboard on the wall
            p.box(0.72, 0.18, 0.84, 0.62, (120, 124, 136))  # filing cabinet
            for i in range(3):
                p.box(0.73, 0.2 + i * 0.14, 0.83, 0.32 + i * 0.14, (150, 154, 166))
                p.box(0.765, 0.25 + i * 0.14, 0.795, 0.27 + i * 0.14, (90, 90, 96))
            prop(p, "plant", 0.92, 0.66, 1.3)
            _floor(p, 0.66, (176, 140, 104), (150, 116, 84))
    elif name == "whiteboard":  # office with a big standing whiteboard for charts
        p.d.rectangle((0, 0, W, H), fill=(238, 228, 210))
        _window(p, 0.04, 0.1, 0.2, 0.5)
        prop(p, "plant", 0.93, 0.7, 1.3)
        _floor(p, 0.7, (176, 140, 104), (150, 116, 84))
        for lx in (0.32, 0.86):
            p.line([(lx, 0.6), (lx - 0.02, 0.95)], 1.6, (120, 120, 128)); p.line([(lx, 0.6), (lx + 0.02, 0.95)], 1.6, (120, 120, 128))
        p.box(0.28, 0.07, 0.9, 0.66, (200, 200, 206), r=8)
        p.box(0.295, 0.09, 0.885, 0.64, WHITE, r=4)
        p.box(0.3, 0.64, 0.88, 0.665, (170, 170, 178), r=4)
    elif name in ("lobby", "concession"):
        p.d.rectangle((0, 0, W, H), fill=(120, 30, 44))
        for i in range(10):  # wall panels
            p.d.line((p.X(i * 0.11), 0, p.X(i * 0.11), p.Y(0.62)), fill=(96, 22, 34), width=p.ow)
        p.d.rectangle((0, 0, W, p.Y(0.06)), fill=(70, 16, 26)); p.d.line((0, p.Y(0.06), W, p.Y(0.06)), fill=INK, width=p.ow)
        for i in range(12):  # marquee bulbs
            p.oval(0.04 + i * 0.083, 0.02, 0.055 + i * 0.083, 0.045, (255, 230, 140), ow=max(2, p.ow // 2))
        # menu boards
        for j, (tt, items) in enumerate([("POPCORN", [("SMALL", "$8.79"), ("MEDIUM", "$9.79"), ("LARGE", "$10.29")]),
                                          ("DRINKS", [("SMALL", "$6.49"), ("MEDIUM", "$7.29"), ("LARGE", "$7.79")])]):
            bx = 0.3 + j * 0.22
            p.box(bx, 0.1, bx + 0.2, 0.36, (30, 30, 36), r=6)
            p.text(bx + 0.1, 0.135, tt, 30, YELLOW)
            for i, (a, b) in enumerate(items):
                p.text(bx + 0.02, 0.19 + i * 0.055, a, 22, WHITE, anchor="lm"); p.text(bx + 0.18, 0.19 + i * 0.055, b, 24, YELLOW, anchor="rm")
        p.text(0.52, 0.39, "EXAMPLE PRICES", 18, (240, 200, 200))
        _poster(p, 0.04, 0.12, 0.17, 0.46, (60, 90, 170), "GALAXY RUN", 1)
        _poster(p, 0.83, 0.12, 0.96, 0.46, (40, 130, 90), "DINO PARK", 2)
        _floor(p, 0.62, (80, 30, 50), (110, 50, 70), "carpet")
        if name == "concession":
            # popcorn machine + counter
            p.box(0.72, 0.18, 0.8, 0.46, (220, 60, 50), r=8)
            p.box(0.73, 0.21, 0.79, 0.4, (255, 240, 200), r=4)
            for i in range(14):
                rr = random.Random(i)
                xx, yy = 0.735 + rr.random() * 0.05, 0.3 + rr.random() * 0.09
                p.oval(xx - 0.006, yy - 0.01, xx + 0.006, yy + 0.01, (255, 250, 220), ow=2)
            p.text(0.76, 0.195, "POPCORN", 18, WHITE)
    elif name == "auditorium":
        p.d.rectangle((0, 0, W, H), fill=(40, 22, 40))
        p.box(0.1, 0.06, 0.9, 0.5, (210, 220, 236), r=4)
        for s in (-1, 1):  # curtains
            x0 = 0.0 if s < 0 else 0.9
            p.box(x0, 0.0, x0 + 0.1, 0.6, (170, 30, 40))
            for i in range(4):
                p.d.line((p.X(x0 + 0.02 + i * 0.022), 0, p.X(x0 + 0.02 + i * 0.022), p.Y(0.6)), fill=(130, 20, 30), width=p.ow)
        for r in range(3):  # seat rows from behind
            y = 0.62 + r * 0.14; n = 9 + r
            for i in range(n):
                cx = (i + 0.5) / n
                p.box(cx - 0.045, y, cx + 0.045, y + 0.16, (180, 36, 48), r=14)
                p.box(cx - 0.035, y + 0.02, cx + 0.035, y + 0.08, (150, 26, 38), r=8)
    elif name == "boxoffice":
        _sky(p, 0.62)
        _building(p, -0.02, 0.24, 0.2, 0.75, (200, 190, 170))
        _building(p, 0.76, 1.02, 0.25, 0.75, (170, 180, 200))
        p.box(0.22, 0.12, 0.78, 0.75, (150, 40, 50))
        p.box(0.25, 0.2, 0.75, 0.34, (250, 240, 220), r=6)  # marquee
        for i in range(16):
            p.oval(0.255 + i * 0.03, 0.205, 0.265 + i * 0.03, 0.222, (255, 220, 100), ow=2)
        p.text(0.5, 0.275, "NOW SHOWING", 52, INK)
        p.box(0.4, 0.07, 0.6, 0.15, (240, 200, 70), r=6); p.text(0.5, 0.11, "CINEMA", 46, INK)
        p.box(0.32, 0.42, 0.48, 0.64, (60, 50, 60), r=6)  # ticket window (the frame is redrawn in front)
        p.box(0.335, 0.44, 0.465, 0.56, (190, 220, 240), r=4)
        p.box(0.55, 0.45, 0.7, 0.75, (90, 30, 40))
        p.line([(0.625, 0.45), (0.625, 0.75)], 0.6)
        _floor(p, 0.75, (190, 190, 196), (160, 160, 168), "tiles")
    elif name == "street":
        _sky(p, 0.62)
        cols = [(214, 120, 90), (120, 160, 200), (230, 200, 120), (150, 190, 140), (200, 150, 190)]
        for i in range(5):
            _building(p, i * 0.2 + 0.005, i * 0.2 + 0.195, 0.18 + (i % 2) * 0.08, 0.72, cols[i])
        _floor(p, 0.72, (190, 190, 196), (160, 160, 168), "tiles")
    elif name == "oldstreet":
        _sky(p, 0.62, (220, 200, 160), (240, 226, 196))
        _building(p, -0.02, 0.26, 0.22, 0.74, (170, 140, 110), sign="SODA", signc=(120, 80, 50))
        _building(p, 0.74, 1.02, 0.26, 0.74, (150, 130, 120), sign="BANK", signc=(80, 70, 60))
        p.box(0.26, 0.08, 0.74, 0.74, (190, 150, 110))
        p.box(0.3, 0.16, 0.7, 0.3, (250, 236, 200), r=4)
        p.text(0.5, 0.23, "THE PALACE", 66, (130, 40, 40), font=FH(66 * p.k))
        p.box(0.4, 0.4, 0.6, 0.74, (110, 60, 50))
        p.line([(0.5, 0.4), (0.5, 0.74)], 0.6)
        _floor(p, 0.74, (196, 180, 150), (170, 154, 126), "tiles")
    elif name == "gate":  # airport gate: big window onto the apron, seats, gate sign, departures board
        p.d.rectangle((0, 0, W, H), fill=(214, 218, 226))
        p.box(0.03, 0.08, 0.68, 0.58, (150, 200, 236), ow=int(p.ow * 1.4))
        p.d.rectangle((p.X(0.03), p.Y(0.42), p.X(0.68), p.Y(0.58)), fill=(120, 124, 132))
        p.d.line((p.X(0.03), p.Y(0.42), p.X(0.68), p.Y(0.42)), fill=INK, width=p.ow)
        for i in range(5):
            p.d.line((p.X(0.06 + i * 0.13), p.Y(0.5), p.X(0.12 + i * 0.13), p.Y(0.5)), fill=WHITE, width=int(5 * p.k))
        plane_side(p, 0.36, 0.42, 0.5)
        for i in range(1, 4):
            p.d.line((p.X(0.03 + i * 0.1625), p.Y(0.08), p.X(0.03 + i * 0.1625), p.Y(0.58)), fill=INK, width=int(p.ow * 1.2))
        p.box(0.03, 0.08, 0.68, 0.58, None, ow=int(p.ow * 1.4))
        p.box(0.73, 0.08, 0.97, 0.18, (30, 40, 70), r=6); p.text(0.85, 0.13, "GATE B12", 44, WHITE)
        p.box(0.73, 0.22, 0.97, 0.5, (24, 26, 34), r=6)
        p.text(0.85, 0.25, "DEPARTURES", 24, YELLOW)
        for i, (a, b, c) in enumerate([("DENVER", "10:40", (110, 220, 120)), ("CHICAGO", "11:05", (110, 220, 120)), ("BOSTON", "11:30", (255, 120, 100)), ("SEATTLE", "12:10", (110, 220, 120))]):
            yy = 0.3 + i * 0.05
            p.text(0.745, yy, a, 20, WHITE, anchor="lm"); p.text(0.955, yy, b, 20, c, anchor="rm")
        _floor(p, 0.62, (196, 190, 180), (170, 164, 154), "tiles")
        for i in range(6):  # row of seats
            sx = 0.06 + i * 0.1
            p.box(sx, 0.6, sx + 0.085, 0.7, (40, 70, 130), r=10)
            p.box(sx, 0.69, sx + 0.085, 0.74, (30, 54, 104), r=6)
            p.line([(sx + 0.04, 0.74), (sx + 0.04, 0.8)], 0.8, (110, 110, 120))
    elif name == "classroom":
        p.d.rectangle((0, 0, W, H), fill=(246, 226, 168))
        p.box(0.22, 0.08, 0.72, 0.44, (40, 92, 70), r=6)
        p.box(0.22, 0.44, 0.72, 0.465, WOOD_L, r=4)
        p.text(0.47, 0.17, "2 + 2 = ?", 50, (240, 240, 230))
        _window(p, 0.78, 0.1, 0.96, 0.46)
        p.oval(0.06, 0.08, 0.13, 0.205, WHITE)
        p.line([(0.095, 0.142), (0.095, 0.11)], 0.6); p.line([(0.095, 0.142), (0.115, 0.15)], 0.6)
        p.box(0.03, 0.26, 0.17, 0.46, (230, 120, 90), r=4); p.text(0.1, 0.36, "READ!", 26, WHITE)
        _floor(p, 0.62, (196, 150, 104), (170, 126, 84))
    elif name == "cabin":  # airliner cabin seen from the front: windows, bins, one row of seats (people sit "behind": true)
        p.d.rectangle((0, 0, W, H), fill=(232, 228, 220))
        p.box(-0.01, 0.0, 1.01, 0.16, (210, 206, 198))  # overhead bins
        for i in range(5):
            p.box(0.02 + i * 0.2, 0.02, 0.18 + i * 0.2, 0.14, (226, 222, 214), r=8)
            p.box(0.08 + i * 0.2, 0.11, 0.12 + i * 0.2, 0.125, (150, 150, 156), r=3)
        for sx in (0.04, 0.92):
            for j in range(2):
                p.box(sx, 0.24 + j * 0.2, sx + 0.04, 0.36 + j * 0.2, (170, 210, 240), r=14)
        _floor(p, 0.86, (90, 96, 120), (110, 116, 140), "carpet")
        for x in SEAT_X:  # seat backs behind the passengers
            p.box(x - 0.065, 0.36, x + 0.065, 0.86, (52, 80, 140), r=22)
            p.box(x - 0.05, 0.37, x + 0.05, 0.45, (236, 236, 240), r=10)
    elif name == "checkin":
        p.d.rectangle((0, 0, W, H), fill=(220, 226, 234))
        p.box(0.0, 0.06, 1.0, 0.2, (40, 70, 140)); p.text(0.5, 0.13, "CHECK-IN", 60, WHITE)
        for i in range(3):
            p.box(0.12 + i * 0.28, 0.26, 0.3 + i * 0.28, 0.42, (24, 26, 34), r=6)
            p.text(0.21 + i * 0.28, 0.3, "FLIGHT 2" + str(41 + i), 22, YELLOW); p.text(0.21 + i * 0.28, 0.36, ["DENVER", "BOSTON", "MIAMI"][i], 26, WHITE)
        _floor(p, 0.66, (200, 196, 188), (176, 170, 160), "tiles")
    elif name == "gameroom":  # living room at night: big wall TV (boards draw on it), couch, rug, shelf
        p.d.rectangle((0, 0, W, H), fill=(70, 72, 120))
        for i in range(9):
            p.d.line((p.X(i * 0.125), 0, p.X(i * 0.125), p.Y(0.66)), fill=(62, 64, 108), width=p.ow)
        _window(p, 0.03, 0.1, 0.17, 0.46, night=True)
        p.box(0.27, 0.04, 0.95, 0.6, (24, 24, 30), r=12)  # TV
        p.box(0.285, 0.065, 0.935, 0.575, (90, 170, 240), r=4)
        p.box(0.285, 0.42, 0.935, 0.575, (90, 190, 100), ow=0)  # made-up game title screen
        p.oval(0.36, 0.33, 0.52, 0.5, (70, 170, 80)); p.oval(0.7, 0.36, 0.9, 0.52, (70, 170, 80))
        p.box(0.56, 0.24, 0.66, 0.44, (200, 200, 210)); p.box(0.585, 0.17, 0.635, 0.24, (230, 80, 80))
        p.text(0.61, 0.13, "SKY CASTLE", 54, WHITE, stroke=4)
        p.box(0.53, 0.47, 0.69, 0.54, YELLOW, r=10); p.text(0.61, 0.505, "PLAY FREE", 30, INK)
        p.box(0.4, 0.6, 0.82, 0.66, WOOD_L, r=4)  # TV stand
        p.box(0.03, 0.5, 0.2, 0.53, WOOD_L); p.box(0.05, 0.44, 0.08, 0.5, RED); p.box(0.09, 0.42, 0.12, 0.5, BLUE); p.box(0.13, 0.45, 0.16, 0.5, YELLOW)
        _floor(p, 0.66, (150, 110, 90), (130, 94, 76))
        p.oval(0.25, 0.8, 0.95, 0.98, (200, 90, 90))
    elif name == "fogside":  # side view of a final approach in fog: glide path to the runway (not to scale)
        _sky(p, 0.86, (150, 160, 172), (205, 210, 216), clouds=False)
        p.d.rectangle((0, p.Y(0.86), W, H), fill=(110, 140, 100)); p.d.line((0, p.Y(0.86), W, p.Y(0.86)), fill=INK, width=p.ow)
        p.box(0.66, 0.84, 1.02, 0.875, (70, 72, 80))
        for i in range(6):
            p.box(0.69 + i * 0.055, 0.853, 0.715 + i * 0.055, 0.861, WHITE, ow=0)
        for i in range(7):  # approach lights on poles
            xx = 0.47 + i * 0.027
            p.d.line((p.X(xx), p.Y(0.86), p.X(xx), p.Y(0.835)), fill=INK, width=max(2, p.ow // 2))
            p.d.ellipse((p.X(xx) - 6 * p.k, p.Y(0.835) - 6 * p.k, p.X(xx) + 6 * p.k, p.Y(0.835) + 6 * p.k), fill=(255, 236, 140), outline=INK, width=2)
        p.box(0.9, 0.79, 0.93, 0.84, (230, 90, 70))  # glide slope antenna
        x0_, y0_, x1_, y1_ = 0.0, 0.2, 0.69, 0.84
        n = 34
        for i in range(n):
            if i % 2:
                continue
            a, b = i / n, (i + 1) / n
            p.d.line((p.X(x0_ + (x1_ - x0_) * a), p.Y(y0_ + (y1_ - y0_) * a), p.X(x0_ + (x1_ - x0_) * b), p.Y(y0_ + (y1_ - y0_) * b)),
                     fill=(255, 210, 60), width=max(4, int(p.ow * 1.1)))
        fog = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fog)
        for i in range(40):
            yy = 0.48 + i * 0.01
            fd.rectangle((0, p.Y(yy), W, p.Y(yy + 0.01)), fill=(236, 238, 240, int(40 + 130 * min(1, i / 25))))
        img.alpha_composite(fog)
    elif name == "fogtop":  # top-down: runway, localizer antenna at the far end, beam fan along the centerline
        p.d.rectangle((0, 0, W, H), fill=(118, 160, 100))
        beam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(beam)
        bd.polygon([(p.X(0.97), p.Y(0.5)), (p.X(-0.02), p.Y(0.12)), (p.X(-0.02), p.Y(0.88))], fill=(120, 220, 255, 70))
        bd.polygon([(p.X(0.97), p.Y(0.5)), (p.X(-0.02), p.Y(0.12)), (p.X(-0.02), p.Y(0.5))], fill=(255, 120, 120, 50))
        img.alpha_composite(beam)
        p.box(0.45, 0.44, 0.95, 0.56, (72, 74, 82))
        for i in range(8):
            p.box(0.47 + i * 0.058, 0.495, 0.5 + i * 0.058, 0.505, WHITE, ow=0)
        for j in range(5):
            p.box(0.455, 0.452 + j * 0.022, 0.47, 0.464 + j * 0.022, WHITE, ow=0)
        p.box(0.965, 0.46, 0.98, 0.54, (230, 90, 70))
        xx = 0.43
        while xx > 0.0:
            p.d.line((p.X(xx), p.Y(0.5), p.X(xx - 0.02), p.Y(0.5)), fill=(255, 255, 255), width=max(3, p.ow // 2)); xx -= 0.04
        fog = Image.new("RGBA", (W, H), (232, 234, 236, 80)); img.alpha_composite(fog)
    elif name == "cockpit":  # pilots' view through the windshield into fog; instruments below
        _sky(p, 0.62, (190, 196, 202), (226, 228, 230), clouds=False)
        p.d.rectangle((0, p.Y(0.6), W, H), fill=(46, 48, 58))
        p.d.polygon([(0, 0), (p.X(0.08), 0), (p.X(0.02), p.Y(0.62)), (0, p.Y(0.62))], fill=(40, 40, 48))
        p.d.polygon([(W, 0), (p.X(0.92), 0), (p.X(0.98), p.Y(0.62)), (W, p.Y(0.62))], fill=(40, 40, 48))
        p.box(-0.01, -0.01, 1.01, 0.04, (40, 40, 48))
        p.box(-0.01, 0.6, 1.01, 0.66, (30, 30, 36), r=0)
        for i, xx in enumerate((0.06, 0.25, 0.58, 0.77)):
            p.box(xx, 0.69, xx + 0.17, 0.95, (20, 22, 30), r=6)
            if i in (0, 2):  # attitude display
                p.box(xx + 0.015, 0.71, xx + 0.155, 0.82, (70, 140, 220), r=0, ow=0); p.box(xx + 0.015, 0.82, xx + 0.155, 0.93, (150, 100, 60), ow=0)
                p.line([(xx + 0.05, 0.82), (xx + 0.12, 0.82)], 0.8, YELLOW)
            else:
                for j in range(4):
                    p.box(xx + 0.02, 0.72 + j * 0.055, xx + 0.15, 0.75 + j * 0.055, (40, 80, 60), ow=0)
        p.box(0.44, 0.68, 0.56, 0.98, (36, 38, 46), r=6)
        for j in range(3):
            for q in range(3):
                p.oval(0.455 + q * 0.035, 0.71 + j * 0.08, 0.475 + q * 0.035, 0.745 + j * 0.08, (90, 90, 100), ow=2)
    elif name == "servers":  # data centre: racks of blinking servers
        p.d.rectangle((0, 0, W, H), fill=(30, 36, 54))
        for i in range(8):
            x0 = 0.02 + i * 0.125
            p.box(x0, 0.08, x0 + 0.105, 0.72, (54, 60, 80), r=6)
            rnd = random.Random(i)
            for j in range(12):
                yy = 0.11 + j * 0.05
                p.box(x0 + 0.01, yy, x0 + 0.095, yy + 0.035, (70, 78, 100), r=3, ow=max(2, p.ow // 2))
                for q in range(3):
                    c = [(110, 230, 140), (255, 200, 80), (100, 180, 255)][(q + j + i) % 3] if rnd.random() > 0.3 else (60, 66, 84)
                    p.d.ellipse((p.X(x0 + 0.02 + q * 0.015) - 4 * p.k, p.Y(yy + 0.0175) - 4 * p.k, p.X(x0 + 0.02 + q * 0.015) + 4 * p.k, p.Y(yy + 0.0175) + 4 * p.k), fill=c)
        _floor(p, 0.72, (60, 66, 84), (80, 86, 106), "tiles")
    elif name == "apron":  # outside: terminal, a big plane on the tarmac
        _sky(p, 0.6)
        p.box(-0.01, 0.3, 1.01, 0.6, (200, 204, 212))
        for i in range(12):
            p.box(0.02 + i * 0.083, 0.36, 0.09 + i * 0.083, 0.5, (150, 200, 236), ow=max(2, p.ow // 2))
        p.box(0.35, 0.22, 0.65, 0.3, (40, 70, 140), r=6); p.text(0.5, 0.26, "TERMINAL 2", 40, WHITE)
        _floor(p, 0.6, (120, 124, 132), (140, 144, 152), "tiles")
        plane_side(p, 0.5, 0.86, 1.4)
    elif name == "station":  # gas station: canopy over two pumps, a shop behind
        _sky(p, 0.62)
        _building(p, 0.62, 0.98, 0.3, 0.62, (220, 214, 200), sign="MART", signc=(40, 120, 70), door=True)
        _floor(p, 0.62, (150, 152, 158), (130, 132, 138), "tiles")
        for px in (0.1, 0.5):
            p.box(px - 0.006, 0.18, px + 0.006, 0.62, (220, 220, 226))
        p.box(0.02, 0.1, 0.58, 0.19, (220, 50, 50), r=6)
        p.d.rectangle((p.X(0.02), p.Y(0.165), p.X(0.58), p.Y(0.19)), fill=WHITE); p.box(0.02, 0.1, 0.58, 0.19, None, r=6)
        p.text(0.3, 0.135, "GAS", 46, WHITE)
        for px in (0.2, 0.4):  # pumps
            p.box(px - 0.04, 0.4, px + 0.04, 0.66, (230, 230, 236), r=8)
            p.box(px - 0.03, 0.43, px + 0.03, 0.5, (30, 40, 34), r=4)
            p.box(px - 0.05, 0.64, px + 0.05, 0.68, (120, 120, 128), r=4)
            p.line([(px + 0.04, 0.52), (px + 0.065, 0.55), (px + 0.065, 0.6)], 0.7)
    elif name == "strait":  # stylised top-down map of a narrow strait between two coasts (not to scale)
        p.d.rectangle((0, 0, W, H), fill=(70, 140, 200))
        land = (226, 206, 160)
        p.poly([(-0.02, -0.02), (1.02, -0.02), (1.02, 0.3), (0.8, 0.34), (0.62, 0.3), (0.55, 0.4), (0.48, 0.42), (0.4, 0.36), (0.25, 0.3), (0.1, 0.32), (-0.02, 0.3)], land)
        p.poly([(-0.02, 1.02), (1.02, 1.02), (1.02, 0.62), (0.85, 0.66), (0.7, 0.7), (0.6, 0.58), (0.53, 0.55), (0.47, 0.6), (0.35, 0.72), (0.2, 0.75), (-0.02, 0.78)], land)
        rnd = random.Random(2)
        for i in range(18):
            xx, yy = rnd.random(), 0.42 + rnd.random() * 0.14
            p.d.arc((p.X(xx) - 20 * p.k, p.Y(yy) - 6 * p.k, p.X(xx) + 20 * p.k, p.Y(yy) + 6 * p.k), 200, 340, fill=(120, 180, 230), width=max(2, int(3 * p.k)))
        p.text(0.3, 0.14, "IRAN", 44, (120, 96, 60))
        p.text(0.88, 0.78, "OMAN", 44, (120, 96, 60))
        p.text(0.1, 0.96, "MAP NOT TO SCALE", 18, (120, 96, 60))
    elif name == "security":  # airport checkpoint: walk-through metal detector, x-ray belt, "GATES" beyond
        p.d.rectangle((0, 0, W, H), fill=(214, 220, 228))
        p.box(0.0, 0.06, 1.0, 0.16, (40, 70, 140)); p.text(0.5, 0.11, "SECURITY CHECKPOINT", 44, WHITE)
        p.box(0.7, 0.2, 0.97, 0.3, (24, 26, 34), r=6); p.text(0.835, 0.25, "GATES  →", 34, YELLOW)
        _floor(p, 0.7, (196, 196, 204), (176, 176, 186), "tiles")
        p.box(0.04, 0.5, 0.36, 0.62, (90, 96, 112), r=6)  # x-ray machine + belt
        p.box(0.12, 0.34, 0.28, 0.52, (150, 156, 172), r=8)
        p.box(0.14, 0.4, 0.26, 0.5, (30, 30, 40), r=4)
        p.box(0.03, 0.62, 0.37, 0.65, (60, 60, 70))
        p.box(0.47, 0.22, 0.49, 0.72, (170, 176, 190)); p.box(0.61, 0.22, 0.63, 0.72, (170, 176, 190))  # detector arch
        p.box(0.46, 0.18, 0.64, 0.24, (170, 176, 190), r=6)
        p.oval(0.545, 0.195, 0.555, 0.215, (110, 220, 120), ow=2)
    elif name == "airfood":  # airport food counter behind security
        p.d.rectangle((0, 0, W, H), fill=(230, 214, 186))
        p.box(0.0, 0.0, 1.0, 0.07, (60, 70, 90))
        p.box(0.22, 0.1, 0.78, 0.2, (40, 110, 80), r=8); p.text(0.5, 0.15, "GATE GRILL", 48, WHITE)
        for j, items in enumerate([["SANDWICH", "SALAD", "WRAP"], ["COFFEE", "SODA", "WATER"]]):
            bx = 0.26 + j * 0.25
            p.box(bx, 0.23, bx + 0.22, 0.42, (30, 30, 36), r=6)
            for i, a in enumerate(items):
                p.text(bx + 0.11, 0.27 + i * 0.05, a, 22, WHITE)
        p.box(0.03, 0.12, 0.17, 0.46, (180, 210, 230), ow=int(p.ow * 1.2))  # window onto the apron
        plane_side(p, 0.1, 0.4, 0.2)
        _floor(p, 0.62, (180, 170, 156), (160, 150, 136), "tiles")
    elif name == "grocery":  # supermarket aisle
        p.d.rectangle((0, 0, W, H), fill=(236, 240, 232))
        p.box(0.0, 0.0, 1.0, 0.08, (50, 130, 80)); p.text(0.5, 0.04, "FRESH MARKET", 36, WHITE)
        for j, x0 in enumerate((0.02, 0.52)):
            p.box(x0, 0.14, x0 + 0.46, 0.64, (200, 190, 176))
            for r in range(4):
                yy = 0.24 + r * 0.11
                p.box(x0, yy, x0 + 0.46, yy + 0.02, (150, 140, 126), ow=max(2, p.ow // 2))
                rnd = random.Random(r * 7 + j)
                xx = x0 + 0.01
                while xx < x0 + 0.44:
                    ww = 0.02 + rnd.random() * 0.02; hh = 0.05 + rnd.random() * 0.04
                    col = [(230, 80, 70), (110, 190, 90), (250, 200, 60), (240, 150, 60), (120, 160, 230), (240, 240, 240)][rnd.randrange(6)]
                    p.box(xx, yy - hh, min(xx + ww, x0 + 0.45), yy, col, ow=max(2, p.ow // 2))
                    xx += ww + 0.004
        _floor(p, 0.64, (220, 222, 226), (200, 202, 208), "tiles")
    elif name == "warehouse":  # members-only warehouse store: tall racks, pallets of boxes, concrete floor
        p.d.rectangle((0, 0, W, H), fill=(214, 218, 224))
        for i in range(7):  # roof trusses
            p.d.line((p.X(i * 0.17), 0, p.X(i * 0.17 + 0.08), p.Y(0.1)), fill=(170, 176, 186), width=p.ow)
        p.d.line((0, p.Y(0.1), W, p.Y(0.1)), fill=(150, 156, 166), width=p.ow)
        p.box(0.3, 0.02, 0.7, 0.09, RED, r=6); p.text(0.5, 0.055, "WAREHOUSE CLUB", 34, WHITE)
        for x0 in (0.0, 0.36, 0.72):
            x1 = x0 + 0.3
            for xx in (x0 + 0.01, x1 - 0.025):
                p.box(xx, 0.14, xx + 0.016, 0.7, (240, 130, 40))
            for r in range(3):
                yy = 0.3 + r * 0.2
                p.box(x0, yy, x1, yy + 0.022, (50, 90, 170))
                rnd = random.Random(int(x0 * 100) + r)
                xx = x0 + 0.03
                while xx < x1 - 0.06:
                    ww = 0.05 + rnd.random() * 0.03; hh = 0.07 + rnd.random() * 0.06
                    p.box(xx, yy - hh, min(xx + ww, x1 - 0.03), yy, rnd.choice([(206, 160, 104), (190, 144, 92), (222, 178, 120)]), ow=max(2, p.ow // 2))
                    xx += ww + 0.008
        _floor(p, 0.7, (186, 188, 192), (170, 172, 176), "tiles")
    elif name == "baghall":  # behind the wall: conveyor belts, a scanner tunnel, bags everywhere
        p.d.rectangle((0, 0, W, H), fill=(70, 78, 96))
        for i in range(8):
            p.d.line((p.X(i * 0.14), 0, p.X(i * 0.14), p.Y(0.7)), fill=(60, 66, 82), width=int(p.ow * 1.4))
        belts = [(0.0, 0.3, 0.62, 0.36), (0.38, 0.48, 1.0, 0.54), (0.0, 0.66, 0.7, 0.72)]
        for x0, y0, x1, y1 in belts:
            p.box(x0, y0, x1, y1, (50, 52, 60))
            n = int((x1 - x0) / 0.03)
            for i in range(n):
                p.d.line((p.X(x0 + i * 0.03), p.Y(y0 + 0.005), p.X(x0 + i * 0.03), p.Y(y1 - 0.005)), fill=(80, 84, 96), width=max(2, int(2 * p.k)))
            p.box(x0, y1, x1, y1 + 0.015, (230, 190, 60), ow=max(2, p.ow // 2))
        p.box(0.4, 0.16, 0.56, 0.36, (190, 196, 210), r=8)  # scanner tunnel on the top belt
        p.box(0.42, 0.22, 0.54, 0.36, (40, 40, 48), r=4)
        p.oval(0.475, 0.18, 0.485, 0.2, (110, 220, 120), ow=2)
        cols = [(60, 110, 190), (220, 70, 70), (60, 160, 90), (240, 180, 50), (130, 90, 190), (40, 40, 48)]
        for i, (bx, by_) in enumerate([(0.08, 0.3), (0.26, 0.3), (0.62, 0.48), (0.8, 0.48), (0.94, 0.48), (0.14, 0.66), (0.36, 0.66), (0.56, 0.66)]):
            prop(p, "bag", bx, by_, 1.6, color=cols[i % len(cols)])
        _floor(p, 0.8, (60, 64, 76), (74, 78, 92), "tiles")
    elif name == "burgerlot":  # a generic burger restaurant on its own lot (the land is the point)
        _sky(p, 0.6)
        p.d.rectangle((0, p.Y(0.6), W, H), fill=(120, 124, 132))
        p.d.line((0, p.Y(0.6), W, p.Y(0.6)), fill=INK, width=p.ow)
        p.poly([(0.05, 0.62), (0.95, 0.62), (1.0, 0.98), (0.0, 0.98)], (150, 190, 120))  # the lot
        p.poly([(0.12, 0.66), (0.88, 0.66), (0.92, 0.95), (0.08, 0.95)], (128, 132, 140))  # parking
        for i in range(7):
            xx = 0.18 + i * 0.1
            p.d.line((p.X(xx), p.Y(0.8), p.X(xx + 0.01), p.Y(0.93)), fill=WHITE, width=int(5 * p.k))
        p.box(0.28, 0.32, 0.72, 0.64, (240, 220, 190))
        p.poly([(0.25, 0.34), (0.75, 0.34), (0.7, 0.26), (0.3, 0.26)], (210, 60, 50))
        p.box(0.36, 0.28, 0.64, 0.33, (250, 200, 60), r=6); p.text(0.5, 0.305, "BURGERS", 34, INK)
        for i in range(3):
            p.box(0.31 + i * 0.12, 0.4, 0.41 + i * 0.12, 0.54, (170, 210, 240), ow=max(2, p.ow // 2))
        p.box(0.65, 0.48, 0.7, 0.64, (120, 80, 50))
        p.box(0.85, 0.2, 0.86, 0.62, (150, 150, 158))  # pole sign
        p.box(0.8, 0.12, 0.91, 0.22, (210, 60, 50), r=8); p.text(0.855, 0.17, "BURGERS", 22, WHITE)
    elif name == "burgerbar":  # inside a generic burger restaurant
        p.d.rectangle((0, 0, W, H), fill=(250, 236, 210))
        p.box(0.0, 0.0, 1.0, 0.07, (210, 60, 50))
        for j, items in enumerate([["BURGER", "CHEESEBURGER", "CHICKEN"], ["FRIES", "SHAKE", "SODA"]]):
            bx = 0.26 + j * 0.25
            p.box(bx, 0.12, bx + 0.22, 0.38, (40, 36, 40), r=6)
            p.text(bx + 0.11, 0.16, ["MAINS", "SIDES"][j], 26, YELLOW)
            for i, a in enumerate(items):
                p.text(bx + 0.11, 0.22 + i * 0.05, a, 20, WHITE)
        p.box(0.03, 0.12, 0.18, 0.46, (170, 210, 240), ow=int(p.ow * 1.2))
        p.box(0.82, 0.14, 0.96, 0.44, (220, 60, 50), r=6); p.text(0.89, 0.29, "ORDER\nHERE" if False else "ORDER", 26, WHITE)
        _floor(p, 0.62, (200, 70, 60), (230, 230, 230), "tiles")
    elif name == "sky":  # open sky, a hint of ground far below
        _sky(p, 1.0, (90, 160, 230), (190, 226, 250))
        p.d.rectangle((0, p.Y(0.93), W, H), fill=(150, 190, 130)); p.d.line((0, p.Y(0.93), W, p.Y(0.93)), fill=INK, width=p.ow)
        rnd = random.Random(3)
        for i in range(10):
            xx = rnd.random()
            p.d.rectangle((p.X(xx), p.Y(0.93), p.X(xx + 0.04), p.Y(0.95)), fill=(120, 160, 100))
    elif name == "nightsky":
        _sky(p, 1.0, (20, 30, 70), (60, 80, 140))
        rnd = random.Random(5)
        for i in range(60):
            xx, yy = rnd.random(), rnd.random() * 0.85
            r = 2 * p.k
            p.d.ellipse((p.X(xx) - r, p.Y(yy) - r, p.X(xx) + r, p.Y(yy) + r), fill=(250, 250, 220))
        p.d.rectangle((0, p.Y(0.93), W, H), fill=(30, 40, 50)); p.d.line((0, p.Y(0.93), W, p.Y(0.93)), fill=INK, width=p.ow)
    elif name == "ocean":
        _sky(p, 0.6, (110, 180, 236), (200, 230, 250))
        p.d.rectangle((0, p.Y(0.6), W, H), fill=(40, 100, 170)); p.d.line((0, p.Y(0.6), W, p.Y(0.6)), fill=INK, width=p.ow)
        rnd = random.Random(9)
        for i in range(26):
            xx, yy = rnd.random(), 0.64 + rnd.random() * 0.34
            p.d.arc((p.X(xx) - 30 * p.k, p.Y(yy) - 10 * p.k, p.X(xx) + 30 * p.k, p.Y(yy) + 10 * p.k), 200, 340, fill=(140, 200, 240), width=max(2, int(4 * p.k)))
    elif name == "beach":  # sea on top, sand below: buckets and people stand at y ~0.8
        _sky(p, 0.5, (110, 180, 236), (200, 230, 250))
        p.d.rectangle((0, p.Y(0.5), W, p.Y(0.72)), fill=(40, 100, 170)); p.d.line((0, p.Y(0.5), W, p.Y(0.5)), fill=INK, width=p.ow)
        p.d.polygon([(0, p.Y(0.7)), (W, p.Y(0.68)), (W, H), (0, H)], fill=(238, 214, 160))
        p.d.line([(0, p.Y(0.7)), (W, p.Y(0.68))], fill=(250, 250, 250), width=int(8 * p.k))
        rnd = random.Random(4)
        for i in range(18):
            xx, yy = rnd.random(), 0.54 + rnd.random() * 0.12
            p.d.arc((p.X(xx) - 30 * p.k, p.Y(yy) - 10 * p.k, p.X(xx) + 30 * p.k, p.Y(yy) + 10 * p.k), 200, 340, fill=(140, 200, 240), width=max(2, int(4 * p.k)))
    elif name == "tower":  # inside a control tower cab: slanted windows over the airfield, consoles
        p.d.rectangle((0, 0, W, H), fill=(70, 76, 92))
        _sky(p, 0.36, (120, 186, 236), (200, 230, 250))
        p.d.rectangle((0, p.Y(0.36), W, p.Y(0.56)), fill=(130, 170, 110))
        p.d.rectangle((0, p.Y(0.43), W, p.Y(0.5)), fill=(90, 92, 100))
        for i in range(10):
            p.d.line((p.X(0.03 + i * 0.1), p.Y(0.465), p.X(0.08 + i * 0.1), p.Y(0.465)), fill=WHITE, width=int(5 * p.k))
        plane_side(p, 0.62, 0.47, 0.32)
        p.d.line((0, p.Y(0.36), W, p.Y(0.36)), fill=INK, width=p.ow)
        for i in range(6):  # window mullions
            xx = i * 0.2
            p.d.line((p.X(xx), 0, p.X(xx + 0.02), p.Y(0.56)), fill=(50, 54, 66), width=int(p.ow * 2.2))
        p.d.rectangle((0, 0, W, p.Y(0.04)), fill=(50, 54, 66))
        p.box(-0.01, 0.56, 1.01, 0.6, (90, 96, 112))
        p.box(-0.01, 0.6, 1.01, 0.78, (110, 116, 132))  # console desk
        for i in range(4):
            sx = 0.08 + i * 0.24
            p.box(sx, 0.62, sx + 0.14, 0.74, (24, 40, 30), r=6)
            p.oval(sx + 0.035, 0.635, sx + 0.105, 0.725, (30, 70, 44), ow=max(2, p.ow // 2))
            p.d.line((p.X(sx + 0.07), p.Y(0.68), p.X(sx + 0.1), p.Y(0.645)), fill=(120, 255, 150), width=int(3 * p.k))
        _floor(p, 0.78, (60, 64, 76), (74, 78, 92), "tiles")
    elif name == "radar":  # dark radar room: one big scope on the wall, consoles
        p.d.rectangle((0, 0, W, H), fill=(26, 32, 44))
        p.box(0.3, 0.05, 0.94, 0.63, (16, 22, 20), r=12)
        cx, cy, R = 0.62, 0.34, 0.26
        RR = R * p.H
        for i in range(1, 5):
            r = RR * i / 4
            p.d.ellipse((p.X(cx) - r, p.Y(cy) - r, p.X(cx) + r, p.Y(cy) + r), outline=(50, 120, 70), width=max(2, int(3 * p.k)))
        p.d.line((p.X(cx) - RR, p.Y(cy), p.X(cx) + RR, p.Y(cy)), fill=(40, 100, 60), width=max(2, int(2 * p.k)))
        p.d.line((p.X(cx), p.Y(cy) - RR, p.X(cx), p.Y(cy) + RR), fill=(40, 100, 60), width=max(2, int(2 * p.k)))
        p.d.pieslice((p.X(cx) - RR, p.Y(cy) - RR, p.X(cx) + RR, p.Y(cy) + RR), -60, -20, fill=(60, 160, 90, 90))
        p.d.line((p.X(cx), p.Y(cy), p.X(cx) + RR * math.cos(math.radians(-20)), p.Y(cy) + RR * math.sin(math.radians(-20))), fill=(140, 255, 170), width=int(4 * p.k))
        p.box(0.05, 0.12, 0.25, 0.5, (16, 22, 20), r=8)  # side strip list
        for i in range(6):
            p.box(0.07, 0.15 + i * 0.055, 0.23, 0.19 + i * 0.055, (30, 60, 40), r=3, ow=max(2, p.ow // 2))
        p.box(-0.01, 0.66, 1.01, 0.8, (60, 66, 82))
        for i in range(5):
            p.box(0.04 + i * 0.2, 0.68, 0.16 + i * 0.2, 0.77, (24, 40, 30), r=5, ow=max(2, p.ow // 2))
        _floor(p, 0.8, (40, 44, 56), (50, 54, 68), "tiles")
    else:  # plain studio wall
        p.d.rectangle((0, 0, W, H), fill=(236, 230, 218))
        _floor(p, 0.7, (176, 140, 104), (150, 116, 84))
    return img


SEAT_X = (0.2, 0.36, 0.52, 0.68, 0.84)


def _zap(p, x, y, s, z):
    """Lightning current running along a plane_side airliner: from the nose (z=0) to the tail fin tip (z=1), then a spark."""
    if z <= 0:
        return
    k = s; L, Hh = 0.5 * k, 0.07 * k; x0, x1 = x - L / 2, x + L / 2; yb = y - 0.03 * k
    path = [(x1, yb - Hh * 0.5), (x1 - 0.05 * k, yb - Hh * 1.05), (x0 + 0.03 * k, yb - Hh * 1.05), (x0 + 0.03 * k, yb - Hh * 2.3)]
    segs = [math.dist((a[0] * p.W, a[1] * p.H), (b[0] * p.W, b[1] * p.H)) for a, b in zip(path, path[1:])]
    goal, pts = min(z, 1.0) * sum(segs), [path[0]]
    for (a, b), d in zip(zip(path, path[1:]), segs):
        if goal <= 0:
            break
        u = min(1.0, goal / d); pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)); goal -= d
    P = [(p.X(a), p.Y(b)) for a, b in pts]
    p.d.line(P, fill=(255, 236, 120, 140), width=int(22 * p.k * k / 0.5), joint="curve")
    p.d.line(P, fill=(255, 214, 40), width=int(9 * p.k * k / 0.5), joint="curve")
    hx, hy = P[-1]; r = 26 * p.k * k / 0.5
    p.d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(255, 250, 200))
    if z >= 1.0:  # spark leaving the tail
        for a in range(0, 360, 45):
            ra = math.radians(a + 10)
            p.d.line((hx, hy, hx + math.cos(ra) * r * 2.6, hy + math.sin(ra) * r * 2.6), fill=(255, 214, 40), width=max(3, int(r * 0.3)))


def plane_side(p, x, y, s):
    """Airliner seen from the side, nose to the right, wheels on y."""
    k = s
    L, Hh = 0.5 * k, 0.07 * k
    x0, x1 = x - L / 2, x + L / 2; yb = y - 0.03 * k
    p.poly([(x0 + 0.03 * k, yb - Hh), (x1 - 0.05 * k, yb - Hh), (x1, yb - Hh * 0.5), (x1 - 0.03 * k, yb), (x0 + 0.05 * k, yb), (x0, yb - Hh * 0.6)], WHITE)
    p.poly([(x0 + 0.01 * k, yb - Hh * 0.9), (x0 + 0.06 * k, yb - Hh * 0.9), (x0 + 0.03 * k, yb - Hh * 2.3), (x0 - 0.005 * k, yb - Hh * 2.3)], BLUE)
    p.poly([(x - 0.04 * k, yb - Hh * 0.35), (x + 0.06 * k, yb - Hh * 0.35), (x - 0.02 * k, yb + 0.02 * k), (x - 0.09 * k, yb + 0.02 * k)], (200, 206, 216))
    p.d.line((p.X(x0 + 0.05 * k), p.Y(yb - Hh * 0.45), p.X(x1 - 0.06 * k), p.Y(yb - Hh * 0.45)), fill=BLUE, width=int(7 * p.k * k / 0.5))
    for i in range(14):
        wx = x0 + 0.08 * k + i * 0.024 * k
        p.oval(wx - 0.005 * k, yb - Hh * 0.82, wx + 0.005 * k, yb - Hh * 0.62, (60, 80, 110), ow=max(1, p.ow // 3))
    for wx in (x0 + 0.1 * k, x + 0.02 * k):
        p.oval(wx - 0.008, y - 0.03 * k + 0.004, wx + 0.008, y, (40, 40, 44), ow=max(1, p.ow // 2))


def set_fg(p, name):
    """Foreground pieces of a set (counters, tables, window frames): drawn over people marked "behind": true."""
    if name in ("airfood", "burgerbar"):
        p.box(0.02, 0.52, 0.98, 0.72, (150, 98, 58), r=8)
        p.box(0.02, 0.5, 0.98, 0.54, (200, 200, 206), r=6)
    if name == "concession":
        p.box(0.02, 0.52, 0.98, 0.72, (60, 60, 70), r=8)
        p.box(0.02, 0.5, 0.98, 0.54, (170, 170, 180), r=6)
        p.box(0.05, 0.57, 0.95, 0.69, (90, 90, 104), r=6)
        p.text(0.5, 0.63, "CONCESSIONS", 34, (255, 220, 120))
    elif name == "boardroom":
        p.box(0.02, 0.74, 0.98, 0.84, WOOD, r=12)
        p.d.rectangle((0, p.Y(0.84), p.W, p.H), fill=WOOD)
        p.d.line((0, p.Y(0.84), p.W, p.Y(0.84)), fill=INK, width=p.ow)
    elif name == "cabin":  # the row of seats in front hides the passengers' laps
        for x in SEAT_X:
            p.box(x - 0.068, 0.74, x + 0.068, 1.02, (44, 68, 120), r=18)
            p.box(x - 0.03, 0.78, x + 0.03, 0.84, (200, 200, 206), r=4)  # tray table latch strip
        for x in (0.28, 0.6, 0.76):
            p.box(x - 0.006, 0.76, x + 0.006, 0.96, (70, 70, 80), r=3)
    elif name == "checkin":
        p.box(0.05, 0.52, 0.95, 0.75, (70, 90, 140), r=8)
        p.box(0.05, 0.5, 0.95, 0.54, (200, 204, 212), r=6)
        for i in range(3):
            p.box(0.17 + i * 0.28, 0.58, 0.25 + i * 0.28, 0.7, (50, 64, 104), r=6)
    elif name == "boxoffice":
        c = (60, 50, 60)
        p.box(0.32, 0.42, 0.48, 0.445, c); p.box(0.32, 0.555, 0.48, 0.64, c)
        p.box(0.32, 0.42, 0.338, 0.64, c); p.box(0.462, 0.42, 0.48, 0.64, c)
        p.box(0.325, 0.55, 0.475, 0.57, (170, 170, 180), r=4)
        p.text(0.4, 0.605, "TICKETS", 26, (255, 220, 120))


def _apply_tint(img, kind):
    if kind == "sepia":
        g = img.convert("L").convert("RGBA")
        sep = Image.new("RGBA", img.size, (190, 150, 100, 255))
        out = Image.blend(img, Image.composite(sep, g, g.convert("L").point(lambda v: 110)), 0.55)
        return out
    if kind == "night":
        return Image.alpha_composite(img, Image.new("RGBA", img.size, (20, 20, 70, 110)))
    return img


# ------------------------------------------------------------------ the shot
_CACHE = {}
BOARD_BOX = {"gameroom": (0.285, 0.065, 0.935, 0.575), "boardroom": (0.385, 0.09, 0.915, 0.53), "whiteboard": (0.305, 0.1, 0.875, 0.63), "office": (0.355, 0.13, 0.615, 0.41)}


def _static(v, W, H):
    key = repr({k_: v.get(k_) for k_ in ("set", "tint", "people", "props", "fgprops", "headline")}) + f"{W}x{H}"
    if key in _CACHE:
        return _CACHE[key]
    k = H / 1080 * SS
    rects = []
    img = build_set(v.get("set", "studio"), W * SS, H * SS, k, rects)
    p = Pen(img, k, rects)
    for pr in v.get("props", []):
        if pr.get("at") is None and not _is_live(pr):
            prop(p, pr["kind"], pr["x"], pr["y"], pr.get("s", 1.0), **{a: b for a, b in pr.items() if a not in ("kind", "x", "y", "s", "at")})
    draw = lambda pe: person(p, pe["x"], pe.get("base", 0.93), pe.get("h", 0.5), pe.get("look", "host"), pe.get("pose", "idle"),
                             pe.get("expr", "happy"), pe.get("hold"), pe.get("face", 1))
    for pe in v.get("people", []):
        if pe.get("at") is None and pe.get("behind") and not _is_live(pe):
            draw(pe)
    set_fg(p, v.get("set", "studio"))
    for pr in v.get("fgprops", []):
        prop(p, pr["kind"], pr["x"], pr["y"], pr.get("s", 1.0), **{a: b for a, b in pr.items() if a not in ("kind", "x", "y", "s", "at")})
    for pe in v.get("people", []):
        if pe.get("at") is None and not pe.get("behind") and not _is_live(pe):
            draw(pe)
    world_mode = bool(v.get("cam", {}).get("keys")) or any(_is_live(x) for x in v.get("props", []) + v.get("people", []))
    if not world_mode:  # world mode tints each frame after the live layers (see _v_world)
        img = _apply_tint(img, v.get("tint"))
    if v.get("headline"):
        headline(Pen(img, k, rects), v["headline"])
    big = img
    img = img.resize((W, H), Image.LANCZOS)
    img.info["ss"] = big
    img.info["rects"] = rects + [h for h in p.heads]
    img.info["settext"] = list(rects); img.info["heads"] = list(p.heads)
    if len(_CACHE) > 6:
        _CACHE.clear()
    _CACHE[key] = img
    return img


WARNED = set()


SUB_BAND = (0.2, 0.82, 0.8, 0.95)  # where captions are drawn


def _label_box(lb, W, H):
    f = F(lb.get("size", 40), "Black"); lines = lb["text"].split("\n")
    tw = max(f.getlength(l) for l in lines) / W + 0.03; th = len(lines) * lb.get("size", 40) * 1.12 / H + 0.03
    return lb["x"] - tw / 2, lb["y"] - th / 2, lb["x"] + tw / 2, lb["y"] + th / 2


def lift_labels(v, W=1920, H=1080):
    """Labels that would sit in the caption band move up just above it (captions always win)."""
    out = []
    moved = []
    for lb in v.get("labels", []):
        x0, y0, x1, y1 = _label_box(lb, W, H)
        if min(x1, SUB_BAND[2]) > max(x0, SUB_BAND[0]) and y1 > SUB_BAND[1]:
            lb = dict(lb, y=round(SUB_BAND[1] - 0.008 - (y1 - y0) / 2, 4)); moved.append(len(out))
        out.append(lb)
    for _ in range(4):  # a label pushed up can land on one above it: push that one up as well
        for i in list(moved):
            a = _label_box(out[i], W, H)
            for j, lb in enumerate(out):
                if j == i:
                    continue
                b = _label_box(lb, W, H)
                if min(a[2], b[2]) > max(a[0], b[0]) + 0.004 and min(a[3], b[3]) > max(a[1], b[1]) + 0.004 and b[1] <= a[1]:
                    out[j] = dict(lb, y=round(a[1] - 0.012 - (b[3] - b[1]) / 2, 4))
                    if j not in moved:
                        moved.append(j)
    return out


def check_overlaps(v, base, W, H, sid=""):
    """Warn when a pop-in label/board covers text that is part of the set, or a face. Returns the list of problems."""
    probs = []
    keep = base.info.get("rects", [])
    boxes = []
    for lb in lift_labels(v, W, H):
        boxes.append((*_label_box(lb, W, H), "label " + lb["text"][:16].replace("\n", " ")))
    if v.get("board"):
        b = BOARD_BOX.get(v.get("set"), (0.3, 0.1, 0.9, 0.6)); boxes.append((*b, "board"))
    for a in boxes:
        for r in keep:
            if a[4] == "board" and r[4] not in ("Max", "Juno", "Kai") and not str(r[4]).isalpha():
                pass
            ix = min(a[2], r[2]) - max(a[0], r[0]); iy = min(a[3], r[3]) - max(a[1], r[1])
            if ix > 0.004 and iy > 0.004:
                if a[4] == "board" and BOARD_BOX.get(v.get("set")) and r[1] >= a[1] - 0.01 and r[3] <= a[3] + 0.01 and r[0] >= a[0] - 0.01 and r[2] <= a[2] + 0.01:
                    continue  # text that is part of the screen itself
                probs.append(f"{a[4]} covers '{r[4]}'")
    for a in boxes:  # the subtitle band at the bottom centre must stay free
        if a[4] != "board" and min(a[2], SUB_BAND[2]) > max(a[0], SUB_BAND[0]) and min(a[3], SUB_BAND[3]) > max(a[1], SUB_BAND[1]):
            probs.append(f"{a[4]} sits in the subtitle band")
    for h in base.info.get("heads", []):  # a face in front of the set's own writing (menus, boards, signs)
        for r in base.info.get("settext", []):
            ix = min(h[2], r[2]) - max(h[0], r[0]); iy = min(h[3], r[3]) - max(h[1], r[1])
            if ix > 0.006 and iy > 0.006:
                probs.append(f"{h[4]}'s head covers '{r[4]}'")
    for i, a in enumerate(boxes):
        for b2 in boxes[i + 1:]:
            if min(a[2], b2[2]) > max(a[0], b2[0]) + 0.004 and min(a[3], b2[3]) > max(a[1], b2[1]) + 0.004:
                probs.append(f"{a[4]} overlaps {b2[4]}")
    key = (sid, tuple(probs))
    if probs and key not in WARNED:
        WARNED.add(key)
        print(f"[illo] {sid}: " + "; ".join(probs))
    return probs


def _is_live(spec):
    """Live elements are redrawn every frame (continuous motion) instead of being baked into the cached set."""
    return bool(spec.get("live") or spec.get("anim"))


def _anim_kw(v, spec, t):
    """Resolve a live element's parameters at time t. spec["anim"] = list of moves, applied in order:
    {"at": anchor index | None, "t0": seconds (used when at is None or the anchor is missing), "delay": s, "dur": s,
     "to": {"param": value, ...}, "from": {...} (optional; default = the value before this move)}.
    Every numeric keyword (x, y, s, and the prop's own ones like explode, fog, crack) can be animated; t is passed too."""
    vals = {a: b for a, b in spec.items() if a not in ("kind", "at", "anim", "live")}
    vals.setdefault("s", 1.0)
    for mv in spec.get("anim") or []:
        st = (ET(v, mv["at"], mv.get("t0", 0.0)) if mv.get("at") is not None else mv.get("t0", 0.0)) + mv.get("delay", 0.0)
        u = ease(clamp((t - st) / max(mv.get("dur", 1.0), 0.01)))
        for key, to in mv["to"].items():
            fr = mv.get("from", {}).get(key, vals.get(key, 0.0))
            fr = 1.0 if fr is True else (0.0 if fr is False else fr)
            if isinstance(to, (int, float)) and isinstance(fr, (int, float)):
                vals[key] = fr + (to - fr) * u
            else:  # text/colour values switch halfway through the move
                vals[key] = to if u >= 0.5 else fr
    vals["t"] = t
    return vals


def _cam_keys(v, keys, t):
    """Camera path: keys = [{"at": i | None, "t0": s, "dur": s, "zoom": z, "x": fx, "y": fy}, ...]; the first key is the start."""
    z, x, y = keys[0].get("zoom", 1.0), keys[0].get("x", 0.5), keys[0].get("y", 0.5)
    for k_ in keys[1:]:
        st = (ET(v, k_["at"], k_.get("t0", 0.0)) if k_.get("at") is not None else k_.get("t0", 0.0)) + k_.get("delay", 0.0)
        u = ease(clamp((t - st) / max(k_.get("dur", 1.2), 0.01)))
        # zoom moves in log space so a push-in feels even
        z = math.exp(math.log(z) + (math.log(k_.get("zoom", z)) - math.log(z)) * u)
        x += (k_.get("x", x) - x) * u; y += (k_.get("y", y) - y) * u
    return z, x, y


def _pop_layer(kind, spec, W, H, ss=False):
    """Layer (full frame, transparent) for one pop-in element, drawn at 2x and cached (kept at 2x when ss)."""
    key = (kind, repr(spec), W, H, ss)
    if key in _CACHE:
        return _CACHE[key]
    k = H / 1080 * SS
    lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    p = Pen(lay, k)
    if kind == "label":
        label(p, spec["text"], spec["x"], spec["y"], spec.get("style", "tag"), spec.get("size", 40), tuple(spec["color"]) if spec.get("color") else None, spec.get("arrow"), spec.get("rot", 0))
    elif kind == "prop":
        prop(p, spec["kind"], spec["x"], spec["y"], spec.get("s", 1.0), **{a: b for a, b in spec.items() if a not in ("kind", "x", "y", "s", "at")})
    elif kind == "person":
        person(p, spec["x"], spec.get("base", 0.93), spec.get("h", 0.5), spec.get("look", "host"), spec.get("pose", "idle"), spec.get("expr", "happy"), spec.get("hold"), spec.get("face", 1))
    if not ss:
        lay = lay.resize((W, H), Image.LANCZOS)
    bb = lay.getbbox() or (0, 0, 1, 1)
    out = (lay.crop(bb), bb)
    _CACHE[key] = out
    return out


def _paste_pop(frame, layer, bb, k):
    """Pop-in: scale from 0.6 with a small overshoot, around the element's centre."""
    if k <= 0:
        return
    s = 0.6 + 0.4 * ease(min(1, k * 1.4)) + 0.08 * math.sin(min(1, k) * math.pi)
    a = min(1.0, k * 2.5)
    w, h = max(1, int(layer.width * s)), max(1, int(layer.height * s))
    L = layer if (w, h) == layer.size else layer.resize((w, h), Image.BILINEAR)
    if a < 1:
        L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    frame.alpha_composite(L, (int(cx - w / 2), int(cy - h / 2)))


def _v_world(img, base, W, H, t, dur, v):
    """Motion path: the set is kept at 2x, live elements are drawn on it every frame, the camera (optionally a key path)
    crops the 2x world, and labels are pasted afterwards in screen space so they stay sharp and readable."""
    world = base.info["ss"].copy()
    k = H / 1080 * SS
    pw = Pen(world, k)
    pops = [("person", pe) for pe in v.get("people", []) if pe.get("at") is not None] + \
           [("prop", pr) for pr in v.get("props", []) if pr.get("at") is not None and not _is_live(pr)]
    for kind, spec in pops:
        st = ET(v, spec["at"], 0.25)
        kk = clamp((t - st) / 0.35)
        if kk > 0:
            layer, bb = _pop_layer(kind, spec, W, H, ss=True)
            _paste_pop(world, layer, bb, kk)
    for pe in v.get("people", []):
        if _is_live(pe) and pe.get("at") is None:
            a = _anim_kw(v, pe, t)
            ph = pe.get("x", 0.5) * 7
            bob = 0.005 * math.sin(t * 2.6 + ph)  # breathing
            person(pw, a.get("x", 0.5), a.get("base", 0.93) + bob, a.get("h", 0.5) * (1 + 0.004 * math.sin(t * 2.6 + ph + 1)), pe.get("look", "host"),
                   pe.get("pose", "idle"), pe.get("expr", "happy"), pe.get("hold"), pe.get("face", 1))
    for pr in v.get("props", []):
        if _is_live(pr):
            a = _anim_kw(v, pr, t)
            if a.get("show", 1.0) <= 0:
                continue
            fc = a.pop("face", None)
            px_, py_, ps_ = a.pop("x"), a.pop("y"), a.pop("s")
            prop(pw, pr["kind"], px_, py_, ps_, **{q: w for q, w in a.items() if q not in ("fdx", "fdy", "fr", "flook", "ftalk")})
            if fc:  # a cartoon face on the object; fdx/fdy = offset from the prop's x/bottom (fractions of H), fr = eye size
                obj_face(pw, pw.X(px_) + a.get("fdx", 0.0) * pw.H, pw.Y(py_) - a.get("fdy", 0.1) * pw.H, a.get("fr", 0.018) * pw.H * ps_,
                         fc, t, tuple(a.get("flook", (0.0, 0.0))), a.get("ftalk", False))
    cam = v.get("cam", {})
    if cam.get("keys"):
        z, fx, fy = _cam_keys(v, cam["keys"], t)
    else:
        z0, z1 = 1.0, cam.get("zoom", 1.07)
        mv = cam.get("move", "push")
        u = ease(clamp(t / max(dur, 0.1)))
        z = {"pull": z1 + (z0 - z1) * u, "still": z1}.get(mv, z0 + (z1 - z0) * u)
        fx, fy = cam.get("x", 0.5), cam.get("y", 0.5)
    WW, HH = world.size
    cw, ch = WW / max(z, 1.0), HH / max(z, 1.0)
    x0 = clamp(fx * WW - cw / 2, 0, WW - cw); y0 = clamp(fy * HH - ch / 2, 0, HH - ch)
    canvas = world.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch), reducing_gap=2.0)
    if v.get("tint"):
        canvas = _apply_tint(canvas, v["tint"])
    for lb in lift_labels(v, W, H):
        st = ET(v, lb["at"], 0.25) if lb.get("at") is not None else 0.25
        kk = clamp((t - st) / 0.35)
        if lb.get("until") is not None:
            kk = min(kk, clamp((ET(v, lb["until"], 1e9) - t) / 0.25))
        if kk > 0:
            layer, bb = _pop_layer("label", lb, W, H)
            _paste_pop(canvas, layer, bb, kk)
    img.alpha_composite(canvas)


def v_illo(img, d, T, W, H, t, dur, v):
    base = _static(v, W, H)
    if t == 0 or v.get("_check"):
        check_overlaps(v, base, W, H, v.get("_sid", ""))
    if v.get("cam", {}).get("keys") or any(_is_live(pr) for pr in v.get("props", []) + v.get("people", [])):
        return _v_world(img, base, W, H, t, dur, v)
    canvas = base.copy()
    if v.get("board"):
        bx = BOARD_BOX.get(v.get("set"), (0.3, 0.1, 0.9, 0.6))
        k = H / 1080
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        times = [(ET(v, a, 0.3) if a is not None else 0.0) for a in v["board"].get("at", [])]  # anchor index per item
        board(Pen(lay, k), v["board"], bx, t, times)
        canvas.alpha_composite(lay)
    pops = [("person", pe) for pe in v.get("people", []) if pe.get("at") is not None] + \
           [("prop", pr) for pr in v.get("props", []) if pr.get("at") is not None] + \
           [("label", lb) for lb in lift_labels(v, W, H)]
    for kind, spec in pops:
        st = ET(v, spec["at"], 0.25) if spec.get("at") is not None else 0.25
        kk = clamp((t - st) / 0.35)
        if kk > 0:
            layer, bb = _pop_layer(kind, spec, W, H)
            _paste_pop(canvas, layer, bb, kk)
    cam = v.get("cam", {})
    z0, z1 = 1.0, cam.get("zoom", 1.07)
    mv = cam.get("move", "push")
    u = ease(clamp(t / max(dur, 0.1)))
    z = {"pull": z1 + (z0 - z1) * u, "still": z1}.get(mv, z0 + (z1 - z0) * u)
    fx, fy = W * cam.get("x", 0.5), H * cam.get("y", 0.5)
    if mv == "pan":
        fx = W * (cam.get("x0", 0.4) + (cam.get("x", 0.6) - cam.get("x0", 0.4)) * u); z = max(z1, 1.12)
    if z > 1.001:
        cw, ch = W / z, H / z
        x0 = clamp(fx - cw / 2, 0, W - cw); y0 = clamp(fy - ch / 2, 0, H - ch)
        canvas = canvas.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    img.alpha_composite(canvas)


# ------------------------------------------------------------------ thumbnails (1280x720)
def thumb(v, out):
    """Illustrated thumbnail: an illo scene (fully built, no camera move) plus a big headline.
    v: {"layout": "illo", "scene": {...illo visual...}, "words": [[text, colour key], ...], "small": str, "pill": key, "side": "right"|"left"}"""
    W, H = 1280, 720
    sc = dict(v["scene"])
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    v_illo(img, None, None, W, H, 99.0, 1.0, dict(sc, cam={"zoom": 1.0, "move": "still"}))
    if sc.get("dim", 0.0):
        img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * sc["dim"]))))
    d = ImageDraw.Draw(img)
    right = v.get("side", "right") == "right"
    x = W - 40 if right else 40
    y = 34
    for word, c in v["words"]:
        size = 150
        f = FH(size)
        while f.getlength(word) > v.get("maxw", 620) and size > 50:
            size -= 4; f = FH(size)
        d.text((x, y), word, font=f, fill=COLS[c], anchor="rt" if right else "lt", stroke_width=9, stroke_fill=INK)
        y += int(size * 0.92)
    if v.get("small"):
        f = F(40, "Black"); tw = f.getlength(v["small"])
        pill = COLS[v.get("pill", "r")] if v.get("pill", "r") != "r" else RED
        ink = INK if v.get("pill") in ("y", "w", "g") else WHITE
        x0 = x - tw - 40 if right else x
        d.rounded_rectangle((x0, y + 14, x0 + tw + 40, y + 82), 14, fill=pill, outline=INK, width=5)
        d.text((x0 + tw / 2 + 20, y + 48), v["small"], font=f, fill=ink, anchor="mm")
    img.convert("RGB").save(out, quality=92)


VISUALS = {"illo": v_illo}

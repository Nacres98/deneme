"""Christmas sets and props for Boxhead Buddy #05 (our own flat cartoon art drawn in code, no game assets, no brands).
Registered into world.SETS / world.ITEMS at the end of world.py."""
import math
import random
from PIL import ImageDraw

from tools.skit.draw import INK, box, shade
from tools.skit.world import _grad, _rot, W, H

SNOW, SNOW_SH = (244, 247, 252), (206, 218, 236)
RED, GREEN, GOLD = (214, 52, 60), (52, 140, 80), (250, 200, 60)


def _pine(d, x, base, h, col=(40, 112, 70), snow=True):
    w = h * 0.55
    for i in range(3):   # three stacked tiers
        y1 = base - h * (0.05 + i * 0.28); y0 = y1 - h * 0.45; ww = w * (1 - i * 0.25)
        d.polygon([(x, y0), (x + ww / 2, y1), (x - ww / 2, y1)], fill=col, outline=INK, width=4)
        if snow:
            d.polygon([(x, y0), (x + ww * 0.18, y0 + h * 0.12), (x - ww * 0.18, y0 + h * 0.12)], fill=SNOW)
    d.rectangle((x - w * 0.06, base - h * 0.06, x + w * 0.06, base), fill=(110, 70, 40), outline=INK, width=3)


def _flakes(d, x0, y0, x1, y1, n, seed, r=(3, 7), col=(255, 255, 255)):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, rr = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(*r)
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)


# ---------------------------------------------------------------- sets
def xtree(d, x, base, h):
    """The decorated Christmas tree: tiers, a tinsel garland, round ornaments, lights and a star."""
    rnd = random.Random(5)
    _pine(d, x, base, h, col=(46, 128, 70), snow=False)
    w = h * 0.55
    for i in range(3):
        y1 = base - h * (0.05 + i * 0.28); ww = w * (1 - i * 0.25)
        d.line([(x - ww * 0.42, y1 - h * 0.05), (x + ww * 0.42, y1 - h * 0.13)], fill=GOLD, width=7)
        for j in range(6):   # ornaments + lights along the tier
            u = rnd.uniform(-0.38, 0.38); oy = y1 - rnd.uniform(0.03, 0.3) * h
            if abs(u) * ww > (oy - (y1 - h * 0.45)) / (h * 0.45) * ww / 2 - 14:
                continue
            c = rnd.choice([RED, (70, 130, 230), GOLD, (240, 240, 250), (200, 80, 200)])
            r = rnd.uniform(12, 18); ox = x + u * ww
            d.ellipse((ox - r, oy - r, ox + r, oy + r), fill=c, outline=INK, width=3)
            d.ellipse((ox - r * 0.45, oy - r * 0.55, ox - r * 0.05, oy - r * 0.15), fill=(255, 255, 255))
    ty = base - h * (0.05 + 2 * 0.28) - h * 0.45
    pts = [(x + (42 if i % 2 == 0 else 18) * math.sin(i * math.pi / 5), ty - 8 + (-(42 if i % 2 == 0 else 18)) * math.cos(i * math.pi / 5)) for i in range(10)]
    d.polygon(pts, fill=GOLD, outline=INK, width=4)


def set_xmas_room(img):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 1180), fill=(238, 214, 182))
    for i in range(0, W, 90):   # soft wallpaper stripes
        d.rectangle((i, 0, i + 45, 1180), fill=(232, 206, 172))
    # night window with falling snow, red curtains
    d.rectangle((600, 330, 1000, 820), fill=(28, 44, 96), outline=INK, width=8)
    _flakes(d, 610, 340, 990, 810, 40, 2, (3, 6))
    d.ellipse((880, 380, 950, 450), fill=(250, 244, 210))
    d.rectangle((600, 700, 1000, 820), fill=(230, 236, 246)); d.line((800, 330, 800, 820), fill=INK, width=6); d.line((600, 575, 1000, 575), fill=INK, width=6)
    for cx, sgn in ((590, 1), (1010, -1)):
        d.polygon([(cx - 50, 300), (cx + 50, 300), (cx + 50 * sgn + 10 * sgn, 870), (cx - 10 * sgn, 870)], fill=(190, 30, 46), outline=INK, width=5)
    d.rectangle((560, 290, 1050, 312), fill=(120, 80, 50), outline=INK, width=4)
    # garland with lights along the ceiling
    pts = [(x, 120 + 40 * math.sin(x / 120)) for x in range(-20, W + 40, 20)]
    d.line(pts, fill=(40, 110, 64), width=22)
    for i, (x, y) in enumerate(pts[::4]):
        d.ellipse((x - 10, y + 6, x + 10, y + 30), fill=[RED, GOLD, (90, 160, 240), (240, 240, 250)][i % 4], outline=INK, width=2)
    # stocking on the wall
    d.polygon([(120, 520), (190, 520), (190, 680), (230, 720), (200, 760), (120, 700)], fill=RED, outline=INK, width=5)
    d.rectangle((110, 500, 200, 540), fill=(250, 250, 250), outline=INK, width=4)
    # wooden floor
    d.rectangle((0, 1180, W, H), fill=(176, 120, 74))
    for i in range(12):
        x = -400 + i * 170; d.line((540 + (x - 540) * 0.35, 1180, x, H), fill=(150, 98, 58), width=4)
    for y in (1290, 1450, 1680):
        d.line((0, y, W, y), fill=(150, 98, 58), width=3)
    d.ellipse((150, 1300, 860, 1460), fill=(190, 60, 64), outline=INK, width=5)   # round rug under the tree
    d.ellipse((200, 1320, 810, 1440), outline=(240, 220, 200), width=5)
    xtree(d, 500, 1380, 880)


def set_snowyard(img):
    d = ImageDraw.Draw(img)
    _grad(d, 0, 900, (140, 192, 240), (222, 236, 250))
    for i in range(9):   # far snowy trees
        cx = 20 + i * 135 + (i % 2) * 30; _pine(d, cx, 860, 280 + (i % 3) * 60, col=(52, 104, 78))
    # wooden fence
    d.rectangle((0, 760, W, 1010), fill=(176, 124, 78), outline=INK, width=5)
    for x in range(0, W, 54):
        d.line((x, 760, x, 1010), fill=(140, 96, 58), width=4)
    d.rectangle((0, 790, W, 806), fill=(150, 104, 64)); d.rectangle((0, 940, W, 956), fill=(150, 104, 64))
    d.rectangle((0, 746, W, 764), fill=SNOW)
    # hedge with snow on top
    for x in range(-40, W + 60, 80):
        d.ellipse((x - 60, 960, x + 60, 1080), fill=(48, 100, 60), outline=INK, width=3)
        d.ellipse((x - 46, 958, x + 46, 990), fill=SNOW)
    d.rectangle((0, 1040, W, H), fill=SNOW)
    rnd = random.Random(8)
    for _ in range(26):   # snow shadows + a few grass patches poking through
        x, y = rnd.uniform(-40, W), rnd.uniform(1100, H); w_ = rnd.uniform(60, 200)
        d.ellipse((x, y, x + w_, y + w_ * 0.25), fill=SNOW_SH if rnd.random() < 0.7 else (176, 200, 160))
    for x, y, w_ in ((60, 1090, 260), (800, 1070, 300)):   # snow mounds by the fence
        d.ellipse((x, y - w_ * 0.25, x + w_, y + w_ * 0.18), fill=SNOW, outline=SNOW_SH, width=5)


SLOPE = (760, 0.42)   # snowhill surface: y = 760 + 0.42 x (about 23 degrees)


def slope_y(x):
    return SLOPE[0] + SLOPE[1] * x


def set_snowhill(img):
    d = ImageDraw.Draw(img)
    _grad(d, 0, 1100, (120, 178, 236), (214, 232, 250))
    d.polygon([(-50, 760), (260, 430), (520, 700), (760, 380), (1130, 760)], fill=(214, 226, 244), outline=(180, 196, 222))
    for x in range(-20, W + 60, 70):   # pines along the ridge behind the slope
        _pine(d, x, slope_y(x) - 30, 230 + (x * 7) % 90, col=(44, 110, 74))
    d.polygon([(0, slope_y(0)), (W, slope_y(W)), (W, H), (0, H)], fill=SNOW)
    d.line([(0, slope_y(0)), (W, slope_y(W))], fill=SNOW_SH, width=10)
    rnd = random.Random(4)
    for _ in range(18):
        x = rnd.uniform(0, W); y = slope_y(x) + rnd.uniform(80, 900); w_ = rnd.uniform(80, 220)
        d.ellipse((x, y, x + w_, y + w_ * 0.2), fill=SNOW_SH)
    for x in (130, 980):   # big pines on the front slope
        _pine(d, x, slope_y(x) + 760, 520, col=(36, 100, 66))


def set_couch_xmas(img):
    from tools.skit.world import set_living_rug
    set_living_rug(img)
    d = ImageDraw.Draw(img)
    for x in range(0, 640, 20):   # garland over the couch
        y = 820 + 30 * math.sin(x / 70)
        d.ellipse((x + 300, y - 12, x + 324, y + 12), fill=(40, 110, 64))
    cx, cy = 200, 560   # wreath with a bow
    d.ellipse((cx - 110, cy - 110, cx + 110, cy + 110), fill=(40, 110, 64), outline=INK, width=5)
    d.ellipse((cx - 55, cy - 55, cx + 55, cy + 55), fill=(232, 230, 226), outline=INK, width=5)
    for a in range(0, 360, 45):
        r = math.radians(a); d.ellipse((cx + 82 * math.cos(r) - 10, cy + 82 * math.sin(r) - 10, cx + 82 * math.cos(r) + 10, cy + 82 * math.sin(r) + 10), fill=RED)
    d.polygon([(cx, cy + 100), (cx - 50, cy + 70), (cx - 50, cy + 130)], fill=RED, outline=INK, width=4)
    d.polygon([(cx, cy + 100), (cx + 50, cy + 70), (cx + 50, cy + 130)], fill=RED, outline=INK, width=4)


SETS = {"xmas_room": set_xmas_room, "snowyard": set_snowyard, "snowhill": set_snowhill, "couch_xmas": set_couch_xmas}


# ---------------------------------------------------------------- props
def gift(img, x, y, k=1.0, col=(70, 150, 230), rib=RED, w=150, h=120, lid=0.0, lidx=0.0, lidr=0.0, **_):
    """Wrapped present standing on (x, y); lid = how far the lid has been lifted off (px), < 0 hides the lid."""
    d = ImageDraw.Draw(img); w, h = w * k, h * k; dep = 22 * k
    box(d, x - w / 2, y - h, w, h, dep, tuple(col), 6)
    d.rectangle((x - 12 * k, y - h, x + 12 * k, y), fill=tuple(rib), outline=INK, width=3)
    if lid >= 0:   # lidx / lidr: the lid flies off sideways, spinning
        def f(dd, cx, cy):
            ly = cy - 15 * k
            box(dd, cx - w / 2 - 8 * k, ly, w + 16 * k, 30 * k, dep, shade(col, 1.08), 6)
            dd.rectangle((cx - 12 * k, ly, cx + 12 * k, ly + 30 * k), fill=tuple(rib), outline=INK, width=3)
            for sx in (-1, 1):   # bow
                dd.ellipse((cx + sx * 6 * k - 34 * k * (sx < 0), ly - 34 * k, cx + sx * 6 * k + 34 * k * (sx > 0), ly + 4 * k), fill=tuple(rib), outline=INK, width=4)
        _rot(img, f, x + lidx, y - h - 11 * k - lid, w + 120 * k, lidr)


def snowball(img, x, y, k=1.0, **_):
    d = ImageDraw.Draw(img); r = 26 * k
    d.ellipse((x - r, y - r, x + r, y + r), fill=SNOW, outline=INK, width=4)
    d.arc((x - r * 0.7, y - r * 0.2, x + r * 0.7, y + r * 0.8), 20, 160, fill=SNOW_SH, width=int(5 * k))


def snowpoof(img, x, y, k=1.0, a=0.5, **_):
    """Snow burst where a snowball hits; a = 0..1 progress."""
    if a <= 0 or a >= 1:
        return
    d = ImageDraw.Draw(img)
    for i in range(10):
        ang = math.radians(i * 36 + 10); r = (20 + 120 * a) * k
        cx, cy = x + math.cos(ang) * r, y + math.sin(ang) * r * 0.8 + 90 * a * a * k
        rr = (22 - 14 * a) * k
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=SNOW, outline=SNOW_SH, width=3)


def snowsplat(img, x, y, k=1.0, **_):
    """Snow left stuck on a face after a hit."""
    d = ImageDraw.Draw(img)
    for dx, dy, r in ((0, 0, 34), (-30, 14, 22), (28, 18, 20), (-8, -26, 18), (34, -14, 14)):
        d.ellipse((x + (dx - r) * k, y + (dy - r) * k, x + (dx + r) * k, y + (dy + r) * k), fill=SNOW, outline=SNOW_SH, width=3)


def snowman(img, x, y, k=1.0, nose=1, hat=1, scarf=1, arms=1, **_):
    d = ImageDraw.Draw(img)
    balls = [(y - 120 * k, 130 * k), (y - 320 * k, 96 * k), (y - 470 * k, 72 * k)]
    if arms:
        for sx in (-1, 1):
            ax = x + sx * 80 * k; ay = balls[1][0] - 10 * k
            d.line((ax, ay, ax + sx * 150 * k, ay - 90 * k), fill=(110, 70, 40), width=int(10 * k))
            d.line((ax + sx * 110 * k, ay - 66 * k, ax + sx * 150 * k, ay - 40 * k), fill=(110, 70, 40), width=int(8 * k))
    for cy, r in balls:
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=SNOW, outline=INK, width=5)
        d.arc((x - r * 0.8, cy - r * 0.1, x + r * 0.8, cy + r * 0.85), 30, 150, fill=SNOW_SH, width=int(8 * k))
    for i in range(3):   # coal buttons
        by = balls[1][0] - 40 * k + i * 40 * k; d.ellipse((x - 9 * k, by - 9 * k, x + 9 * k, by + 9 * k), fill=INK)
    hy = balls[2][0]
    for sx in (-1, 1):
        d.ellipse((x + sx * 26 * k - 9 * k, hy - 22 * k, x + sx * 26 * k + 9 * k, hy - 4 * k), fill=INK)
    for i in range(5):
        u = (i - 2) / 2; d.ellipse((x + u * 30 * k - 5 * k, hy + 30 * k + abs(u) * -10 * k - 5 * k, x + u * 30 * k + 5 * k, hy + 30 * k + abs(u) * -10 * k + 5 * k), fill=INK)
    if nose:
        d.polygon([(x - 4 * k, hy + 2 * k), (x + 70 * k * nose, hy + 14 * k), (x - 4 * k, hy + 22 * k)], fill=(250, 140, 40), outline=INK, width=3)
    if scarf:
        sy = balls[1][0] - 90 * k
        d.rounded_rectangle((x - 80 * k, sy - 16 * k, x + 80 * k, sy + 18 * k), 14, fill=RED, outline=INK, width=4)
        d.rectangle((x + 30 * k, sy, x + 64 * k, sy + 110 * k), fill=RED, outline=INK, width=4)
    if hat:
        tophat(img, x, hy - 62 * k, k)


def tophat(img, x, y, k=1.0, **_):
    """(x, y) = middle of the brim."""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x - 90 * k, y - 10 * k, x + 90 * k, y + 12 * k), 8, fill=(34, 34, 40), outline=INK, width=4)
    d.rectangle((x - 58 * k, y - 120 * k, x + 58 * k, y - 8 * k), fill=(34, 34, 40), outline=INK, width=4)
    d.rectangle((x - 58 * k, y - 36 * k, x + 58 * k, y - 14 * k), fill=RED)


def santahat(img, x, y, k=1.0, **_):
    """(x, y) = middle of the white trim, sitting on a cube head (~190 px wide at k=1)."""
    d = ImageDraw.Draw(img)
    d.polygon([(x - 90 * k, y), (x + 92 * k, y), (x + 150 * k, y - 120 * k), (x + 40 * k, y - 150 * k)], fill=RED, outline=INK, width=5)
    d.ellipse((x + 128 * k, y - 140 * k, x + 176 * k, y - 92 * k), fill=(250, 250, 250), outline=INK, width=4)
    d.rounded_rectangle((x - 104 * k, y - 22 * k, x + 104 * k, y + 22 * k), 20, fill=(250, 250, 250), outline=INK, width=5)


def sled(img, x, y, k=1.0, rot=0.0, **_):
    """Red sled; (x, y) = middle of its runners on the snow."""
    def f(d, cx, cy):
        d.rounded_rectangle((cx - 170 * k, cy - 46 * k, cx + 150 * k, cy - 14 * k), 14, fill=RED, outline=INK, width=5)
        d.arc((cx + 110 * k, cy - 110 * k, cx + 210 * k, cy - 10 * k), 270, 90, fill=INK, width=int(14 * k))
        d.arc((cx + 110 * k, cy - 110 * k, cx + 210 * k, cy - 10 * k), 270, 90, fill=(240, 200, 70), width=int(8 * k))
        d.line((cx - 170 * k, cy - 6 * k, cx + 160 * k, cy - 6 * k), fill=(240, 200, 70), width=int(10 * k))
        for px in (-110, 0, 100):
            d.line((cx + px * k, cy - 14 * k, cx + px * k, cy - 6 * k), fill=INK, width=int(6 * k))
    _rot(img, f, x, y, 460 * k, rot)


def phone(img, x, y, k=1.0, glow=1, **_):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x - 46 * k, y - 30 * k, x + 46 * k, y + 30 * k), 10, fill=(40, 42, 54), outline=INK, width=4)
    d.rounded_rectangle((x - 38 * k, y - 23 * k, x + 38 * k, y + 23 * k), 6, fill=(120, 190, 250) if glow else (20, 22, 30))


def snowfall(img, x, y, k=1.0, ph=0.0, n=70, **_):
    """Falling snow over the whole frame; ph = seconds (keyframe it linearly)."""
    d = ImageDraw.Draw(img); rnd = random.Random(11)
    for _ in range(n):
        x0, y0, v, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(60, 140), rnd.uniform(4, 9)
        yy = (y0 + v * ph) % H; xx = x0 + 20 * math.sin(ph * 1.3 + y0)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255))


def paperbits(img, x, y, k=1.0, a=0.5, **_):
    """Torn wrapping paper flying off a present; a = 0..1."""
    if a <= 0 or a >= 1:
        return
    rnd = random.Random(9)
    for i in range(12):
        ang = math.radians(rnd.uniform(200, 340)); sp = rnd.uniform(140, 260) * k
        cx, cy = x + math.cos(ang) * sp * a, y + math.sin(ang) * sp * a + 260 * a * a * k
        c = [(70, 150, 230), RED, GOLD][i % 3]; sz = 26 * k
        _rot(img, lambda d, px, py: d.polygon([(px - sz, py - sz * 0.6), (px + sz, py - sz * 0.4), (px + sz * 0.7, py + sz * 0.6), (px - sz * 0.8, py + sz * 0.4)], fill=c, outline=INK, width=3),
             cx, cy, sz * 3, rnd.uniform(0, 360) + 500 * a)


def robot(img, x, y, k=1.0, **_):
    """Toy robot from the present; (x, y) = its feet."""
    d = ImageDraw.Draw(img)
    box(d, x - 40 * k, y - 100 * k, 80 * k, 70 * k, 12 * k, (170, 180, 196), 8)
    box(d, x - 34 * k, y - 160 * k, 68 * k, 56 * k, 12 * k, (190, 200, 214), 8)
    for sx in (-1, 1):
        d.ellipse((x + sx * 16 * k - 9 * k, y - 142 * k, x + sx * 16 * k + 9 * k, y - 124 * k), fill=(90, 200, 250), outline=INK, width=3)
        d.rectangle((x + sx * 22 * k - 10 * k, y - 30 * k, x + sx * 22 * k + 10 * k, y), fill=(120, 128, 140), outline=INK, width=3)
    d.line((x, y - 160 * k, x, y - 190 * k), fill=INK, width=int(5 * k)); d.ellipse((x - 9 * k, y - 200 * k, x + 9 * k, y - 182 * k), fill=RED, outline=INK, width=3)
    d.rectangle((x - 18 * k, y - 80 * k, x + 18 * k, y - 60 * k), fill=GOLD, outline=INK, width=3)


ITEMS = {"gift": gift, "snowball": snowball, "snowpoof": snowpoof, "snowsplat": snowsplat, "snowman": snowman, "tophat": tophat,
         "santahat": santahat, "sled": sled, "phone": phone, "snowfall": snowfall, "paperbits": paperbits, "robot": robot}

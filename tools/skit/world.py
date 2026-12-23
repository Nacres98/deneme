"""Extra Boxhead Buddy sets and props for the "how parents see it vs how I see it" skits (04-parents-see).
Everything is our own flat cartoon art drawn in code (no game assets, no brands). Hooked into draw.set_room / draw.item."""
import math
import random
from PIL import Image, ImageDraw

from tools.skit.draw import INK, box, shade, F

W, H = 1080, 1920


def _grad(d, y0, y1, c0, c1, x0=0, x1=W):
    y0, y1 = int(y0), int(y1)
    for y in range(y0, y1):
        u = (y - y0) / max(1, y1 - y0)
        d.line((x0, y, x1, y), fill=tuple(int(a + (b - a) * u) for a, b in zip(c0, c1)))


def _rot(img, fn, x, y, size, rot):
    """Draw fn(d, cx, cy) on a square layer centred on (x, y), rotated by rot degrees (counter-clockwise)."""
    lay = Image.new("RGBA", (int(size), int(size)), (0, 0, 0, 0))
    fn(ImageDraw.Draw(lay), size / 2, size / 2)
    if rot:
        lay = lay.rotate(rot, resample=Image.BICUBIC)
    img.alpha_composite(lay, (int(x - size / 2), int(y - size / 2)))


# ---------------------------------------------------------------- sets
def set_playground(img):
    d = ImageDraw.Draw(img)
    _grad(d, 0, H * 0.46, (125, 195, 250), (205, 232, 255))
    for i in range(7):   # soft far trees
        cx = 60 + i * 170; d.ellipse((cx - 110, H * 0.33, cx + 110, H * 0.5), fill=(120, 185, 110))
    d.rectangle((0, H * 0.45, W, H), fill=(112, 190, 92))
    # slide (back left)
    d.rectangle((90, 560, 118, 1000), fill=(220, 60, 60), outline=INK, width=4)
    d.rectangle((250, 560, 278, 1000), fill=(220, 60, 60), outline=INK, width=4)
    for i in range(6):
        d.line((104, 600 + i * 70, 264, 600 + i * 70), fill=(220, 60, 60), width=8)
    box(d, 80, 540, 210, 40, 20, (60, 150, 230), 6)
    d.polygon([(290, 560), (330, 560), (560, 980), (500, 1000)], fill=(255, 205, 50), outline=INK, width=5)
    # swing frame (back right)
    d.line((760, 980, 840, 560), fill=(60, 150, 230), width=16); d.line((1060, 980, 990, 560), fill=(60, 150, 230), width=16)
    d.line((820, 560, 1010, 560), fill=(60, 150, 230), width=18)
    for sx in (880, 950):
        d.line((sx, 566, sx, 860), fill=(90, 90, 100), width=4)
    d.rectangle((866, 860, 964, 876), fill=(230, 80, 60), outline=INK, width=3)
    # sand pit with a wooden border
    pit = [(40, 1180), (1040, 1180), (1080, 1880), (0, 1880)]
    d.polygon([(p[0], p[1] - 30) for p in pit[:2]] + pit[1:2] + pit[:1], fill=(170, 120, 70), outline=INK)
    d.polygon(pit, fill=(238, 214, 160), outline=INK, width=6)
    rnd = random.Random(3)
    for _ in range(140):
        x, y = rnd.uniform(40, 1040), rnd.uniform(1200, 1870)
        d.ellipse((x - 3, y - 2, x + 3, y + 2), fill=(215, 188, 135))
    d.ellipse((380, 1560, 700, 1665), fill=(206, 176, 122), outline=(180, 150, 100), width=5)   # the hole Buddy digs
    d.ellipse((420, 1580, 660, 1650), fill=(186, 154, 104))


def set_digsite(img):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, H), fill=(190, 136, 88))
    rnd = random.Random(5)
    for _ in range(260):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = rnd.uniform(2, 7)
        d.ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(170, 118, 76))
    d.ellipse((60, 620, 1020, 1300), fill=(166, 112, 70), outline=(140, 92, 56), width=10)   # excavation pit
    d.ellipse((110, 660, 970, 1260), fill=(176, 122, 80))
    bone, bo = (240, 232, 210), (120, 100, 80)
    sp = [(110 + i * 26, 1010 - 230 * math.sin(math.pi * (i / 24)) + 60 * math.sin(i / 3.0)) for i in range(25)]
    for i in range(len(sp) - 1):   # vertebrae
        (x0, y0), (x1, y1) = sp[i], sp[i + 1]; r = 9 + 10 * math.sin(math.pi * i / 24)
        d.line((x0, y0, x1, y1), fill=bone, width=int(r * 1.6))
        d.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=bone, outline=bo, width=3)
    for i in range(7, 17):   # ribs hanging under the spine
        x0, y0 = sp[i]; L = 120 + 60 * math.sin(math.pi * (i - 7) / 10)
        d.arc((x0 - 70, y0 - 20, x0 + 70, y0 + L * 2), 100, 250, fill=bone, width=12)
        d.arc((x0 - 70, y0 - 20, x0 + 70, y0 + L * 2), 100, 250, fill=bo, width=2)
    for (hx, hy, a) in [(sp[8][0], sp[8][1] + 40, 1), (sp[16][0], sp[16][1] + 40, -1)]:   # legs
        kx, ky = hx + a * 90, hy + 160; fx, fy = kx - a * 40, ky + 150
        d.line((hx, hy, kx, ky), fill=bone, width=26); d.line((kx, ky, fx, fy), fill=bone, width=20)
        for j in (-1, 0, 1):
            d.line((fx, fy, fx + j * 30 + a * 20, fy + 40), fill=bone, width=10)
        d.ellipse((kx - 18, ky - 18, kx + 18, ky + 18), fill=bone, outline=bo, width=3)
    sx, sy = sp[-1]   # skull at the head end (right)
    d.polygon([(sx - 20, sy - 50), (sx + 120, sy - 70), (sx + 230, sy - 10), (sx + 220, sy + 40), (sx + 60, sy + 60), (sx - 20, sy + 30)], fill=bone, outline=bo, width=4)
    d.ellipse((sx + 40, sy - 40, sx + 90, sy + 5), fill=(120, 90, 60))
    d.polygon([(sx + 40, sy + 55), (sx + 220, sy + 40), (sx + 190, sy + 100), (sx + 50, sy + 100)], fill=bone, outline=bo, width=4)
    for i in range(7):
        tx = sx + 70 + i * 22; d.polygon([(tx, sy + 44), (tx + 10, sy + 44), (tx + 5, sy + 64)], fill="white", outline=bo)
    for (lx, ly, fl) in [(150, 300, 1), (900, 260, -1)]:   # work lamps on tripods, warm light cones
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.polygon([(lx, ly), (lx + fl * 520, ly + 900), (lx + fl * 120, ly + 1000)], fill=(255, 236, 170, 60))
        img.alpha_composite(lay); d = ImageDraw.Draw(img)
        for a in (-1, 0, 1):
            d.line((lx, ly + 30, lx + a * 50, ly + 230), fill=(60, 60, 66), width=6)
        box(d, lx - 34, ly - 24, 68, 44, 12, (255, 200, 60), 6)
        d.rectangle((lx - 26, ly - 16, lx + 26, ly + 12), fill=(255, 250, 220))
    box(d, 380, 1560, 170, 90, 22, (60, 62, 70), 8)     # tool case
    for (gx, gy) in [(880, 1500), (960, 1640), (840, 1720)]:   # dry grass tufts
        for j in range(-3, 4):
            d.line((gx, gy, gx + j * 12, gy - 60 + abs(j) * 8), fill=(110, 84, 50), width=4)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)   # vignette
    for i in range(14):
        ld.rectangle((i * 18, i * 26, W - i * 18, H - i * 26), outline=(40, 20, 10, 16), width=26)
    img.alpha_composite(lay)


def set_sidewalk(img):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, H * 0.44), fill=(168, 92, 72))
    for r in range(22):   # bricks
        y = r * 39; off = 0 if r % 2 else 60
        d.line((0, y, W, y), fill=(200, 190, 180), width=4)
        for c in range(-1, 10):
            d.line((off + c * 120, y, off + c * 120, y + 39), fill=(200, 190, 180), width=4)
    d.rectangle((0, H * 0.44, W, H * 0.48), fill=(200, 200, 205), outline=INK, width=4)   # curb
    d.rectangle((0, H * 0.48, W, H), fill=(118, 122, 132))
    for i in range(1, 6):
        y = H * 0.48 + i * 190; d.line((0, y, W, y), fill=(104, 108, 118), width=4)
    d.ellipse((320, 1500, 760, 1690), fill=(96, 120, 150), outline=(80, 96, 120), width=6)   # puddle (a kid can leap it)
    d.ellipse((350, 1515, 730, 1672), fill=(110, 138, 170))
    for i in range(3):
        d.line((400 + i * 110, 1570 + (i % 2) * 40, 460 + i * 110, 1570 + (i % 2) * 40), fill=(170, 195, 220), width=6)


def set_ocean(img):
    d = ImageDraw.Draw(img)
    _grad(d, 0, H * 0.34, (52, 60, 82), (104, 114, 134))
    for (cx, cy, r) in [(160, 180, 170), (420, 120, 200), (760, 200, 210), (1000, 140, 160)]:   # storm clouds
        d.ellipse((cx - r, cy - r * 0.5, cx + r, cy + r * 0.5), fill=(70, 76, 96))
    _grad(d, H * 0.34, H, (34, 62, 112), (12, 26, 66))
    rnd = random.Random(9)
    for _ in range(70):   # wave crests
        x, y = rnd.uniform(0, W), rnd.uniform(H * 0.36, H); L = 30 + (y - H * 0.34) / 12
        d.arc((x - L, y - L * 0.25, x + L, y + L * 0.25), 200, 340, fill=(90, 130, 190), width=max(2, int(L / 18)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)   # rain
    for _ in range(140):
        x, y = rnd.uniform(-200, W), rnd.uniform(0, H)
        ld.line((x, y, x + 30, y + 90), fill=(210, 220, 240, 70), width=3)
    img.alpha_composite(lay)


def set_living(img):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, H), fill=(214, 226, 236))
    d.rectangle((40, 420, 300, 1180), fill=(130, 80, 50), outline=INK, width=6)   # door
    d.rectangle((70, 460, 270, 760), outline=(100, 60, 40), width=6); d.rectangle((70, 820, 270, 1120), outline=(100, 60, 40), width=6)
    d.ellipse((240, 790, 270, 820), fill=(240, 200, 60), outline=INK, width=3)
    d.rectangle((640, 600, 1000, 820), fill=(30, 32, 40), outline=INK, width=8)   # TV
    d.rectangle((790, 820, 850, 860), fill=(40, 40, 48)); d.rectangle((600, 860, 1040, 890), fill=(150, 110, 70), outline=INK, width=4)
    d.rectangle((0, 1180, W, H), fill=(176, 124, 78))
    for i in range(12):   # floor planks in perspective
        x = -400 + i * 170; d.line((540 + (x - 540) * 0.35, 1180, x, H), fill=(150, 100, 60), width=4)
    for y in (1290, 1450, 1680):
        d.line((0, y, W, y), fill=(150, 100, 60), width=3)


def set_living_rug(img):
    set_living(img)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 1180), fill=(232, 230, 226))
    d.rectangle((700, 300, 1010, 700), fill=(170, 210, 240), outline=INK, width=6)   # window
    d.line((855, 300, 855, 700), fill=INK, width=5); d.line((700, 500, 1010, 500), fill=INK, width=5)
    box(d, 360, 900, 720, 200, 40, (170, 172, 176), 24)   # couch back
    box(d, 330, 1080, 780, 150, 40, (186, 188, 192), 20)  # couch seat
    for (px, pc) in [(420, (120, 180, 120)), (980, (120, 180, 120))]:
        d.rounded_rectangle((px - 70, 940, px + 70, 1080), 24, fill=pc, outline=INK, width=5)
    d.polygon([(0, 1360), (W, 1360), (W, 1880), (0, 1880)], fill=(96, 168, 90), outline=INK)   # green rug
    for i in range(9):
        d.line((0, 1390 + i * 55, W, 1390 + i * 55), fill=(86, 154, 80), width=6)


def set_city(img):
    d = ImageDraw.Draw(img)
    _grad(d, 0, H * 0.5, (180, 205, 230), (230, 238, 246))
    rnd = random.Random(12)
    x = -40
    while x < W:   # buildings
        w = rnd.randint(140, 240); h = rnd.randint(450, 820); c = rnd.choice([(150, 156, 170), (120, 126, 140), (176, 170, 160), (100, 110, 128)])
        d.rectangle((x, H * 0.5 - h, x + w, H * 0.5), fill=c, outline=INK, width=4)
        for wy in range(int(H * 0.5 - h + 30), int(H * 0.5 - 40), 56):
            for wx in range(x + 18, x + w - 30, 44):
                d.rectangle((wx, wy, wx + 24, wy + 34), fill=(200, 222, 240) if rnd.random() > 0.3 else (90, 110, 140))
        x += w + rnd.randint(4, 20)
    d.rectangle((0, H * 0.5, W, H * 0.54), fill=(190, 190, 196), outline=INK, width=4)   # sidewalk
    d.rectangle((0, H * 0.54, W, H), fill=(74, 76, 86))
    vx, vy = 540, H * 0.52
    for i in range(14):   # dashed centre line in perspective
        u0, u1 = (i / 14) ** 2, ((i + 0.5) / 14) ** 2
        y0, y1 = vy + (H - vy) * u0, vy + (H - vy) * u1; w0, w1 = 3 + 30 * u0, 3 + 30 * u1
        d.polygon([(vx - w0, y0), (vx + w0, y0), (vx + w1, y1), (vx - w1, y1)], fill=(240, 200, 60))
    for sx in (-1, 1):   # lane edges
        d.line((vx + sx * 60, vy, vx + sx * 900, H), fill=(230, 230, 235), width=8)
    for i in range(7):   # crosswalk in the foreground
        x0 = 40 + i * 150; d.polygon([(x0, 1760), (x0 + 90, 1760), (x0 + 100, 1900), (x0 - 10, 1900)], fill=(230, 230, 235))


def set_forest(img):
    d = ImageDraw.Draw(img)
    _grad(d, 0, H, (178, 184, 178), (120, 120, 112))
    rnd = random.Random(21)
    for layer, (c, wmin, wmax) in enumerate([((150, 156, 150), 16, 30), ((112, 112, 106), 26, 46), ((70, 66, 60), 40, 70)]):
        for _ in range(9 - layer * 2):
            x = rnd.uniform(-40, W + 40); w = rnd.uniform(wmin, wmax); top = rnd.uniform(-50, 300)
            d.polygon([(x - w / 2, H * 0.78), (x - w / 3, top), (x + w / 3, top), (x + w / 2, H * 0.78)], fill=c)
            for b in range(3):   # bare branches
                by = top + 120 + b * 160; s = rnd.choice((-1, 1))
                d.line((x, by, x + s * rnd.uniform(70, 140), by - rnd.uniform(60, 120)), fill=c, width=int(w / 4))
    _grad(d, H * 0.74, H, (96, 86, 72), (64, 56, 46))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)   # fog band
    for i in range(10):
        ld.rectangle((0, H * 0.62 + i * 20, W, H * 0.62 + i * 20 + 30), fill=(200, 204, 200, 14))
    img.alpha_composite(lay)


SETS = {"playground": set_playground, "digsite": set_digsite, "sidewalk": set_sidewalk, "ocean": set_ocean,
        "living": set_living, "living_rug": set_living_rug, "city": set_city, "forest": set_forest}


# ---------------------------------------------------------------- props
def shovel(img, x, y, k=1.0, rot=0.0, full=0, **_):
    """Toy shovel; (x, y) = the grip (top of the handle); blade at the far end. rot 0 = blade straight down,
    positive turns it counter-clockwise (90 = blade pointing right). full=1 shows a scoop of sand on the blade."""
    def fn(d, cx, cy):
        d.rounded_rectangle((cx - 9 * k, cy - 10 * k, cx + 9 * k, cy + 100 * k), int(6 * k), fill=(255, 205, 50), outline=INK, width=max(2, int(4 * k)))
        d.polygon([(cx - 36 * k, cy + 96 * k), (cx + 36 * k, cy + 96 * k), (cx + 30 * k, cy + 160 * k), (cx, cy + 176 * k), (cx - 30 * k, cy + 160 * k)],
                  fill=(230, 60, 60), outline=INK, width=max(2, int(4 * k)))
        if full:
            d.ellipse((cx - 40 * k, cy + 104 * k, cx + 40 * k, cy + 162 * k), fill=(226, 196, 138), outline=INK, width=max(2, int(3 * k)))
    _rot(img, fn, x, y, 400 * k, rot)


def sandclump(img, x, y, k=1.0, **_):
    d = ImageDraw.Draw(img)
    for dx, dy, r in ((0, 0, 22), (-18, 8, 14), (16, 10, 12), (6, -14, 10)):
        d.ellipse((x + (dx - r) * k, y + (dy - r) * k, x + (dx + r) * k, y + (dy + r) * k), fill=(226, 196, 138), outline=INK, width=max(1, int(3 * k)))


def sandpile(img, x, y, k=1.0, size=0.0, **_):
    """Pile of dug-out sand beside the hole; grows with `size` (0..1)."""
    if size <= 0.02:
        return
    d = ImageDraw.Draw(img); w, h = (60 + 90 * size) * k, (14 + 50 * size) * k
    d.chord((x - w, y - h * 2, x + w, y + h * 0.4), 180, 360, fill=(222, 192, 134), outline=INK, width=max(2, int(4 * k)))


def sandpuff(img, x, y, k=1.0, a=1.0, col=(226, 198, 140), **_):
    d = ImageDraw.Draw(img)
    if a <= 0 or a >= 1:
        return
    for i in range(8):
        ang = math.radians(200 + i * 18); r = (30 + 110 * a) * k
        cx, cy = x + math.cos(ang) * r, y + math.sin(ang) * r * 0.8 + 140 * a * a * k
        rr = (16 - 10 * a) * k
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=tuple(col), outline=INK, width=2)


def splash(img, x, y, k=1.0, a=1.0, col=(176, 214, 240), **_):
    """Water splash; a = 0..1 progress (drops fly out on arcs and fall)."""
    if a <= 0 or a >= 1:
        return
    d = ImageDraw.Draw(img)
    for i in range(11):
        ang = math.radians(195 + i * 15); v = (260 + 60 * (i % 3)) * k
        cx = x + math.cos(ang) * v * a * 1.1; cy = y + math.sin(ang) * v * a * 1.6 + 520 * k * a * a
        rr = (22 - 12 * a) * k
        d.ellipse((cx - rr, cy - rr * 1.3, cx + rr, cy + rr), fill=tuple(col), outline=INK, width=max(2, int(3 * k)))
    rw = (120 + 220 * a) * k   # ring on the water
    d.ellipse((x - rw, y - rw * 0.22, x + rw, y + rw * 0.22), outline=(200, 230, 250), width=max(2, int(8 * k * (1 - a))))


def rock(img, x, y, k=1.0, **_):
    """Sea rock; (x, y) = the top where an actor stands."""
    d = ImageDraw.Draw(img)
    pts = [(x - 260 * k, y + 120 * k), (x - 200 * k, y + 10 * k), (x - 80 * k, y - 20 * k), (x + 60 * k, y - 14 * k),
           (x + 190 * k, y + 20 * k), (x + 280 * k, y + 130 * k)]
    d.polygon(pts, fill=(120, 124, 132), outline=INK, width=int(5 * k))
    d.polygon([(x - 80 * k, y - 20 * k), (x + 60 * k, y - 14 * k), (x + 30 * k, y + 50 * k), (x - 60 * k, y + 40 * k)], fill=(150, 154, 160))
    d.ellipse((x - 320 * k, y + 90 * k, x + 340 * k, y + 170 * k), fill=(200, 225, 245), outline=INK, width=int(3 * k))   # foam


def water(img, x, y, k=1.0, col=(26, 52, 104), **_):
    """Front water band from y down (wavy top), so things can sink or jump out of the sea."""
    d = ImageDraw.Draw(img)
    pts = [(xx, y + 14 * math.sin(xx / 60.0)) for xx in range(0, W + 30, 30)]
    d.polygon(pts + [(W, H), (0, H)], fill=tuple(col))
    d.line(pts, fill=(110, 150, 210), width=6)


def whale(img, x, y, k=1.0, rot=0.0, **_):
    """Our cartoon whale, side view facing left; (x, y) = body centre."""
    def fn(d, cx, cy):
        body = [(cx - 330 * k, cy + 10 * k), (cx - 300 * k, cy - 90 * k), (cx - 120 * k, cy - 140 * k), (cx + 140 * k, cy - 100 * k),
                (cx + 300 * k, cy - 30 * k), (cx + 360 * k, cy - 10 * k), (cx + 300 * k, cy + 30 * k), (cx + 100 * k, cy + 90 * k),
                (cx - 160 * k, cy + 110 * k), (cx - 300 * k, cy + 80 * k)]
        d.polygon(body, fill=(70, 94, 130), outline=INK, width=int(6 * k))
        d.polygon([(cx - 320 * k, cy + 30 * k), (cx - 150 * k, cy + 100 * k), (cx + 100 * k, cy + 80 * k), (cx - 100 * k, cy + 40 * k)], fill=(225, 230, 236))
        for i in range(5):
            d.line((cx - 280 * k + i * 50 * k, cy + 50 * k, cx - 250 * k + i * 50 * k, cy + 90 * k), fill=(150, 160, 175), width=int(4 * k))
        d.polygon([(cx + 340 * k, cy - 10 * k), (cx + 460 * k, cy - 110 * k), (cx + 430 * k, cy - 10 * k), (cx + 470 * k, cy + 80 * k)], fill=(70, 94, 130), outline=INK, width=int(6 * k))
        d.polygon([(cx - 40 * k, cy + 70 * k), (cx + 60 * k, cy + 170 * k), (cx + 80 * k, cy + 70 * k)], fill=(60, 82, 116), outline=INK, width=int(5 * k))
        d.ellipse((cx - 230 * k, cy - 50 * k, cx - 196 * k, cy - 16 * k), fill="white", outline=INK, width=int(3 * k))
        d.ellipse((cx - 220 * k, cy - 40 * k, cx - 204 * k, cy - 24 * k), fill=INK)
    _rot(img, fn, x, y, 1000 * k, rot)


def toycar(img, x, y, k=1.0, **_):
    """Kid's ride-on toy car, side view facing right; (x, y) = bottom centre. Drawn over the rider's legs."""
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x - 200 * k, y - 150 * k, x + 210 * k, y - 50 * k), int(40 * k), fill=(70, 140, 230), outline=INK, width=int(5 * k))
    d.polygon([(x + 40 * k, y - 150 * k), (x + 120 * k, y - 150 * k), (x + 80 * k, y - 230 * k), (x + 60 * k, y - 230 * k)], fill=(190, 225, 250), outline=INK)
    d.rectangle((x - 200 * k, y - 112 * k, x + 210 * k, y - 92 * k), fill="white")
    d.ellipse((x + 180 * k, y - 130 * k, x + 210 * k, y - 100 * k), fill=(255, 240, 150), outline=INK, width=3)
    for wx in (-130, 130):
        d.ellipse((x + wx * k - 50 * k, y - 100 * k, x + wx * k + 50 * k, y), fill=(40, 40, 46), outline=INK, width=int(4 * k))
        d.ellipse((x + wx * k - 20 * k, y - 70 * k, x + wx * k + 20 * k, y - 30 * k), fill=(200, 200, 210))


def sportscar(img, x, y, k=1.0, **_):
    """Low red sports car, front view; (x, y) = bottom centre. Tinted windshield so the driver's head shows through."""
    d = ImageDraw.Draw(img)
    for sx in (-1, 1):   # wheels
        d.rounded_rectangle((x + sx * 300 * k - 50 * k, y - 110 * k, x + sx * 300 * k + 50 * k, y), int(14 * k), fill=(26, 26, 30), outline=INK, width=int(4 * k))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.polygon([(x - 230 * k, y - 230 * k), (x + 230 * k, y - 230 * k), (x + 170 * k, y - 360 * k), (x - 170 * k, y - 360 * k)], fill=(150, 200, 240, 110),
               outline=INK, width=int(6 * k))
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    body = [(x - 360 * k, y - 60 * k), (x - 340 * k, y - 200 * k), (x - 240 * k, y - 240 * k), (x + 240 * k, y - 240 * k), (x + 340 * k, y - 200 * k),
            (x + 360 * k, y - 60 * k), (x + 300 * k, y - 30 * k), (x - 300 * k, y - 30 * k)]
    d.polygon(body, fill=(220, 30, 40), outline=INK, width=int(6 * k))
    d.polygon([(x - 240 * k, y - 240 * k), (x + 240 * k, y - 240 * k), (x + 200 * k, y - 190 * k), (x - 200 * k, y - 190 * k)], fill=(240, 60, 70))
    for sx in (-1, 1):   # sharp headlights
        d.polygon([(x + sx * 330 * k, y - 190 * k), (x + sx * 190 * k, y - 170 * k), (x + sx * 220 * k, y - 140 * k), (x + sx * 330 * k, y - 160 * k)], fill=(255, 250, 220), outline=INK)
    d.polygon([(x - 150 * k, y - 120 * k), (x + 150 * k, y - 120 * k), (x + 120 * k, y - 60 * k), (x - 120 * k, y - 60 * k)], fill=(30, 30, 36), outline=INK, width=int(4 * k))
    d.rectangle((x - 70 * k, y - 105 * k, x + 70 * k, y - 75 * k), fill="white", outline=INK, width=int(3 * k))
    d.text((x, y - 90 * k), "BOX 1", font=F(24 * k), fill=INK, anchor="mm")


def police(img, x, y, k=1.0, lit=0, **_):
    """Police car, front view, light bar alternating red / blue by `lit` (0 or 1)."""
    d = ImageDraw.Draw(img)
    for sx in (-1, 1):
        d.rounded_rectangle((x + sx * 260 * k - 46 * k, y - 110 * k, x + sx * 260 * k + 46 * k, y), int(12 * k), fill=(26, 26, 30), outline=INK, width=int(4 * k))
    d.polygon([(x - 200 * k, y - 270 * k), (x + 200 * k, y - 270 * k), (x + 160 * k, y - 400 * k), (x - 160 * k, y - 400 * k)], fill=(170, 200, 225), outline=INK, width=int(5 * k))
    d.rectangle((x - 300 * k, y - 270 * k, x + 300 * k, y - 40 * k), fill=(34, 36, 44), outline=INK, width=int(5 * k))
    d.rectangle((x - 300 * k, y - 140 * k, x + 300 * k, y - 100 * k), fill=(240, 240, 244))
    for sx in (-1, 1):
        d.rectangle((x + sx * 200 * k - 60 * k, y - 230 * k, x + sx * 200 * k + 60 * k, y - 180 * k), fill=(255, 250, 220), outline=INK, width=int(3 * k))
    on = int(round(lit)) % 2
    for sx, c_on in ((-1, (255, 60, 60)), (1, (60, 120, 255))):
        lit_here = (sx < 0) == (on == 0)
        c = c_on if lit_here else shade(c_on, 0.45)
        d.rectangle((x + sx * 70 * k - 60 * k, y - 440 * k, x + sx * 70 * k + 60 * k, y - 400 * k), fill=c, outline=INK, width=int(3 * k))
        if lit_here:
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse(
                (x + sx * 70 * k - 160 * k, y - 520 * k, x + sx * 70 * k + 160 * k, y - 320 * k), fill=c_on + (70,))
            img.alpha_composite(lay); d = ImageDraw.Draw(img)


def trex(img, x, y, k=1.0, mouth=0.0, lean=0.0, **_):
    """Our blocky T-rex, facing the viewer slightly; (x, y) = between the feet. mouth 0..1 opens the jaw."""
    d = ImageDraw.Draw(img); G = (122, 140, 70); Gd = shade(G, 0.75); Gl = (196, 200, 150)
    hx = x + lean * 120 * k; hy = y - 1050 * k + lean * 120 * k
    d.polygon([(x + 120 * k, y - 520 * k), (x + 600 * k, y - 820 * k), (x + 640 * k, y - 780 * k), (x + 200 * k, y - 400 * k)], fill=Gd, outline=INK, width=int(6 * k))   # tail
    for sx in (-1, 1):   # legs
        box(d, x + sx * 150 * k - 80 * k, y - 400 * k, 160 * k, 400 * k, 40 * k, Gd, int(20 * k), int(6 * k))
        for j in (-1, 0, 1):
            d.polygon([(x + sx * 150 * k + j * 50 * k - 14 * k, y), (x + sx * 150 * k + j * 50 * k + 14 * k, y), (x + sx * 150 * k + j * 50 * k, y + 30 * k)], fill="white", outline=INK)
    box(d, x - 260 * k + lean * 40 * k, y - 800 * k + lean * 50 * k, 520 * k, 460 * k, 60 * k, G, int(60 * k), int(6 * k))   # body
    d.rounded_rectangle((x - 150 * k + lean * 40 * k, y - 720 * k + lean * 50 * k, x + 150 * k + lean * 40 * k, y - 380 * k + lean * 50 * k), int(50 * k), fill=Gl)
    for sx in (-1, 1):   # tiny arms
        d.line((x + sx * 230 * k + lean * 60 * k, y - 640 * k + lean * 60 * k, x + sx * 270 * k + lean * 80 * k, y - 560 * k + lean * 70 * k), fill=G, width=int(40 * k))
    box(d, hx - 120 * k, hy + 200 * k, 240 * k, 220 * k, 40 * k, G, int(30 * k), int(6 * k))   # neck
    jaw = 40 * k + mouth * 230 * k
    d.rounded_rectangle((hx - 240 * k, hy + 160 * k, hx + 240 * k, hy + 210 * k + jaw), int(40 * k), fill=G, outline=INK, width=int(6 * k))   # lower jaw
    d.rounded_rectangle((hx - 200 * k, hy + 180 * k, hx + 200 * k, hy + 190 * k + jaw), int(30 * k), fill=(140, 40, 50))   # mouth inside
    for i in range(9):   # teeth
        tx = hx - 180 * k + i * 45 * k
        d.polygon([(tx, hy + 170 * k), (tx + 30 * k, hy + 170 * k), (tx + 15 * k, hy + 170 * k + (20 + 30 * mouth) * k)], fill="white", outline=INK)
        d.polygon([(tx, hy + 200 * k + jaw), (tx + 30 * k, hy + 200 * k + jaw), (tx + 15 * k, hy + 200 * k + jaw - (16 + 26 * mouth) * k)], fill="white", outline=INK)
    box(d, hx - 260 * k, hy, 520 * k, 180 * k, 50 * k, G, int(40 * k), int(6 * k))   # upper head
    for sx in (-1, 1):
        ex = hx + sx * 150 * k
        d.ellipse((ex - 40 * k, hy + 30 * k, ex + 40 * k, hy + 100 * k), fill=(255, 210, 60), outline=INK, width=int(5 * k))
        d.rectangle((ex - 8 * k, hy + 40 * k, ex + 8 * k, hy + 90 * k), fill=INK)
        d.line((ex - 60 * k, hy + 10 * k - sx * 0, ex + 50 * k, hy + 30 * k + sx * 0), fill=INK, width=int(12 * k)) if sx < 0 else \
            d.line((ex - 50 * k, hy + 30 * k, ex + 60 * k, hy + 10 * k), fill=INK, width=int(12 * k))
    for sx in (-1, 1):
        d.ellipse((hx + sx * 50 * k - 12 * k, hy + 130 * k, hx + sx * 50 * k + 12 * k, hy + 150 * k), fill=INK)


def toydino(img, x, y, k=1.0, rot=0.0, **_):
    """Small green plastic toy dinosaur held by the hand at (x, y)."""
    def fn(d, cx, cy):
        G = (110, 190, 80)
        d.polygon([(cx - 120 * k, cy - 10 * k), (cx - 20 * k, cy - 50 * k), (cx + 60 * k, cy - 40 * k), (cx + 60 * k, cy + 30 * k), (cx - 20 * k, cy + 30 * k)], fill=G, outline=INK, width=max(2, int(4 * k)))
        d.rounded_rectangle((cx + 30 * k, cy - 110 * k, cx + 130 * k, cy - 40 * k), int(16 * k), fill=G, outline=INK, width=max(2, int(4 * k)))
        d.line((cx + 70 * k, cy - 62 * k, cx + 128 * k, cy - 62 * k), fill=INK, width=max(2, int(4 * k)))
        d.ellipse((cx + 80 * k, cy - 98 * k, cx + 96 * k, cy - 82 * k), fill=INK)
        for lx in (-10, 40):
            d.rectangle((cx + lx * k, cy + 25 * k, cx + (lx + 18) * k, cy + 70 * k), fill=G, outline=INK, width=max(2, int(3 * k)))
    _rot(img, fn, x, y, 320 * k, rot)


def shark(img, x, y, k=1.0, rot=0.0, mouth=1.0, **_):
    """Our cartoon shark, side view facing left, jaws open by `mouth`; (x, y) = body centre."""
    def fn(d, cx, cy):
        C, Cd = (112, 128, 146), (90, 104, 122)
        d.polygon([(cx + 300 * k, cy - 10 * k), (cx + 430 * k, cy - 150 * k), (cx + 400 * k, cy - 10 * k), (cx + 440 * k, cy + 100 * k)], fill=Cd, outline=INK, width=int(6 * k))
        d.polygon([(cx - 20 * k, cy - 80 * k), (cx + 60 * k, cy - 220 * k), (cx + 110 * k, cy - 80 * k)], fill=Cd, outline=INK, width=int(6 * k))
        body = [(cx - 300 * k, cy - 20 * k), (cx - 200 * k, cy - 90 * k), (cx + 100 * k, cy - 100 * k), (cx + 320 * k, cy - 20 * k),
                (cx + 320 * k, cy + 10 * k), (cx + 100 * k, cy + 80 * k), (cx - 200 * k, cy + 70 * k)]
        d.polygon(body, fill=C, outline=INK, width=int(6 * k))
        d.polygon([(cx - 240 * k, cy + 30 * k), (cx + 100 * k, cy + 70 * k), (cx + 250 * k, cy + 15 * k), (cx - 100 * k, cy + 20 * k)], fill=(232, 236, 240))
        jaw = 20 * k + 90 * k * mouth   # open mouth at the front
        d.polygon([(cx - 310 * k, cy - 22 * k), (cx - 170 * k, cy + 10 * k), (cx - 310 * k, cy - 22 * k + jaw)], fill=(150, 40, 50), outline=INK, width=int(5 * k))
        for i in range(4):
            tx = cx - 300 * k + i * 32 * k
            d.polygon([(tx, cy - 18 * k + i * 7 * k), (tx + 20 * k, cy - 14 * k + i * 7 * k), (tx + 10 * k, cy + 4 * k + i * 7 * k)], fill="white", outline=INK)
        for j in range(3):
            d.line((cx - 120 * k + j * 22 * k, cy - 30 * k, cx - 130 * k + j * 22 * k, cy + 10 * k), fill=INK, width=int(4 * k))
        d.ellipse((cx - 230 * k, cy - 60 * k, cx - 200 * k, cy - 30 * k), fill=INK)
        d.polygon([(cx - 20 * k, cy + 40 * k), (cx + 60 * k, cy + 150 * k), (cx + 90 * k, cy + 50 * k)], fill=Cd, outline=INK, width=int(5 * k))
    _rot(img, fn, x, y, 1000 * k, rot)


ITEMS = {"shark": shark, "sandclump": sandclump, "sandpile": sandpile, "shovel": shovel, "sandpuff": sandpuff, "splash": splash, "rock": rock, "water": water, "whale": whale, "toycar": toycar,
         "sportscar": sportscar, "police": police, "trex": trex, "toydino": toydino}


from tools.skit import world_xmas as _xmas  # noqa: E402  (Christmas sets/props, #05)
SETS.update(_xmas.SETS); ITEMS.update(_xmas.ITEMS)

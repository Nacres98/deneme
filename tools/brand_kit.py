#!/usr/bin/env python3
"""Clean explainer-channel branding: avatar (800x800) + banner (2560x1440, text inside the 1235x338 safe area).
Everything is drawn in code (no third-party logos or art).

    python3 tools/brand_kit.py economy  --name "BEHIND THE PRICE" --accent-word PRICE \
        --tagline "THE REAL ECONOMICS BEHIND WHAT YOU PAY" --out channels/behind-the-price/branding
    python3 tools/brand_kit.py aviation --name "RUNWAY LOGIC" --accent-word LOGIC \
        --tagline "HOW AIRLINES, AIRPORTS & TRANSPORT REALLY WORK" --out channels/runway-logic/branding
"""
import argparse, math, random, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tools.shorts import style  # noqa: E402

THEMES = {
    "economy": dict(bg=[(0, (8, 14, 30)), (1, (14, 32, 52))], accent=(46, 204, 113), accent2=(231, 76, 60),
                    ink=(240, 244, 248)),
    "aviation": dict(bg=[(0, (6, 18, 48)), (0.6, (14, 52, 110)), (1, (40, 110, 170))], accent=(255, 140, 40),
                     accent2=(120, 200, 255), ink=(245, 248, 252)),
}


def gradient(w, h, stops):
    y = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, w, 3), np.float32)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = ((y >= p0) & (y <= p1)).astype(np.float32)
        t = np.clip((y - p0) / max(p1 - p0, 1e-6), 0, 1)
        out += m[..., None] * (np.array(c0) * (1 - t) + np.array(c1) * t)[:, None, :]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


def font(size, weight="ExtraBold"):
    return style.font(size, italic=False, weight=weight)


def fit(s, max_w, start, weight="ExtraBold"):
    size = start
    while size > 20 and font(size, weight).getlength(s) > max_w:
        size -= 2
    return size


def blur_layer(layer, r):
    return layer.filter(ImageFilter.GaussianBlur(r))


# ---------- icons ----------
def price_tag(S, color, ink):
    """Price tag with a '$' and a hole, rotated -20 deg, on transparent canvas S x S."""
    L = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    w, h = S * 0.50, S * 0.66
    x0, y0 = (S - w) / 2, (S - h) / 2 + S * 0.04
    tip = y0 - S * 0.15
    poly = [(x0, y0), (S / 2, tip), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    d.polygon(poly, fill=color + (255,))
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=int(S * 0.05), fill=color + (255,))
    r = S * 0.045
    d.ellipse((S / 2 - r, y0 - r * 0.2 - r, S / 2 + r, y0 - r * 0.2 + r), fill=(0, 0, 0, 0))
    d.text((S / 2, y0 + h * 0.56), "$", font=font(int(S * 0.42), "Black"), fill=ink + (255,), anchor="mm")
    return L.rotate(-18, resample=Image.BICUBIC, center=(S / 2, S / 2))


PLANE = [(0, -1), (0.075, -0.86), (0.085, -0.28), (0.95, 0.16), (0.95, 0.29), (0.085, 0.07), (0.07, 0.62),
         (0.36, 0.83), (0.36, 0.94), (0.0, 0.86)]


def plane_pts(cx, cy, size, angle_deg):
    half = PLANE + [(-x, y) for x, y in reversed(PLANE[1:-1])]
    a = math.radians(angle_deg)
    return [(cx + size * (x * math.cos(a) - y * math.sin(a)), cy + size * (x * math.sin(a) + y * math.cos(a)))
            for x, y in half]


def dashed_arc(d, p0, p1, bend, color, width, dash=26, gap=18):
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - bend
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1)
           for t in np.linspace(0, 1, 400)]
    acc, on, seg = 0.0, True, [pts[0]]
    for a, b in zip(pts, pts[1:]):
        acc += math.dist(a, b)
        seg.append(b)
        if acc >= (dash if on else gap):
            if on:
                d.line((seg[0], seg[-1]), fill=color, width=width)
                for (cx_, cy_) in (seg[0], seg[-1]):
                    d.ellipse((cx_ - width / 2, cy_ - width / 2, cx_ + width / 2, cy_ + width / 2), fill=color)
            on, acc, seg = not on, 0.0, [b]
    return pts


# ---------- avatar ----------
def avatar(theme, out, S=800):
    t = THEMES[theme]
    bg = gradient(S, S, t["bg"])
    if theme == "economy":
        g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse((S * .18, S * .18, S * .82, S * .82), fill=t["accent"] + (70,))
        bg.alpha_composite(blur_layer(g, 60))
        tag = price_tag(S, t["accent"], t["ink"])
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sh.putalpha(tag.getchannel("A").point(lambda v: v * 0.55))
        bg.alpha_composite(blur_layer(sh, 14), (10, 16))
        bg.alpha_composite(tag)
    else:
        d = ImageDraw.Draw(bg)
        dashed_arc(d, (S * 0.12, S * 0.86), (S * 0.36, S * 0.62), S * 0.06, t["accent"] + (255,), 16, 34, 22)
        for p in [(S * 0.12, S * 0.86)]:
            d.ellipse((p[0] - 24, p[1] - 24, p[0] + 24, p[1] + 24), fill=t["accent"] + (255,))
        pts = plane_pts(S * 0.56, S * 0.42, S * 0.33, 55)
        sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + 12, y + 18) for x, y in pts], fill=(0, 0, 0, 140))
        bg.alpha_composite(blur_layer(sh, 12))
        ImageDraw.Draw(bg).polygon(pts, fill=t["ink"] + (255,))
    bg.convert("RGB").save(out, quality=95)
    small = bg.resize((98, 98), Image.LANCZOS)
    mask = Image.new("L", (98, 98), 0); ImageDraw.Draw(mask).ellipse((0, 0, 97, 97), fill=255)
    prev = Image.new("RGBA", (98, 98), (0, 0, 0, 0)); prev.paste(small, (0, 0), mask)
    prev.save(Path(out).with_name("avatar_preview_98px.png"))


# ---------- banner ----------
def banner(theme, name, accent_word, tagline, sub, out, Wd=2560, Hd=1440):
    t = THEMES[theme]
    bg = gradient(Wd, Hd, t["bg"])
    layer = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(7)
    if theme == "economy":
        for x in range(0, Wd, 80):
            d.line((x, 0, x, Hd), fill=(255, 255, 255, 14), width=2)
        for y in range(0, Hd, 80):
            d.line((0, y, Wd, y), fill=(255, 255, 255, 14), width=2)
        # two price lines: one climbing (green), one wobbling (red), plus candles at the edges
        for col, drift, seed in ((t["accent"], -0.32, 1), (t["accent2"], 0.05, 4)):
            r2 = random.Random(seed); y = Hd * 0.80; pts = []
            for i, x in enumerate(np.linspace(-20, Wd + 20, 70)):
                y += r2.uniform(-38, 38) + drift * 10
                y = min(max(y, Hd * 0.2), Hd * 0.9); pts.append((x, y))
            d.line(pts, fill=col + (110,), width=7, joint="curve")
        for side in (0, 1):
            for i in range(9):
                x = (90 + i * 70) if side == 0 else (Wd - 90 - i * 70)
                yc = Hd * 0.5 + rnd.uniform(-260, 260); hgt = rnd.uniform(60, 220)
                up = rnd.random() > 0.45
                c = (t["accent"] if up else t["accent2"]) + (120,)
                d.line((x, yc - hgt * 0.8, x, yc + hgt * 0.8), fill=c, width=4)
                d.rectangle((x - 18, yc - hgt / 2, x + 18, yc + hgt / 2), fill=c)
    else:
        for i in range(260):  # dotted "map" field
            x, y = rnd.uniform(0, Wd), rnd.uniform(0, Hd)
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 255, 255, rnd.randint(20, 70)))
        hubs = [(260, 1050), (700, 420), (1900, 380), (2330, 1000), (1280, 1180), (420, 560), (2150, 640)]
        for a, b, bend in [(0, 2, 520), (5, 3, 420), (1, 6, 300), (4, 2, 380), (0, 3, 640)]:
            dashed_arc(d, hubs[a], hubs[b], bend, t["accent2"] + (120,), 5)
        for x, y in hubs:
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=t["accent"] + (220,))
        pts = dashed_arc(d, (60, 1300), (2500, 1300), 1150, (255, 255, 255, 0), 1)
        px, py = pts[60]; qx, qy = pts[63]
        ang = math.degrees(math.atan2(qy - py, qx - px)) + 90
        ImageDraw.Draw(layer).polygon(plane_pts(px, py, 70, ang), fill=t["ink"] + (200,))
    bg.alpha_composite(layer)
    # darken centre band so text pops
    band = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
    ImageDraw.Draw(band).rounded_rectangle((Wd / 2 - 700, Hd / 2 - 200, Wd / 2 + 700, Hd / 2 + 200), 60, fill=(0, 0, 0, 150))
    bg.alpha_composite(blur_layer(band, 50))

    d = ImageDraw.Draw(bg)
    cx, cy = Wd / 2, Hd / 2
    size = fit(name, 1235 - 60, 170)
    f = font(size, "Black")
    words, x = name.split(), cx - f.getlength(name) / 2
    for i, w in enumerate(words):
        col = t["accent"] if w == accent_word else t["ink"]
        d.text((x, cy - 20), w, font=f, fill=col, anchor="lm")
        x += f.getlength(w + " ")
    tsize = fit(tagline, 1235 - 80, 46, "Bold")
    d.text((cx, cy + 95), tagline, font=font(tsize, "Bold"), fill=t["ink"] + (230,), anchor="mm")
    d.line((cx - 120, cy + 58, cx + 120, cy + 58), fill=t["accent"], width=6)
    if sub:  # desktop/TV only pill, outside safe area on purpose
        sf = font(34, "Bold"); tw = sf.getlength(sub); px, py = cx + 1000, cy
        d.rounded_rectangle((px - tw / 2 - 28, py - 36, px + tw / 2 + 28, py + 36), 36, fill=(10, 12, 20, 230),
                            outline=t["accent"], width=4)
        d.text((px, py), sub, font=sf, fill=t["ink"], anchor="mm")
    full = bg.convert("RGB")
    full.save(out, quality=94)
    full.crop((0, (Hd - 423) // 2, Wd, (Hd + 423) // 2)).resize((1280, 212)).save(Path(out).with_name("banner_preview_desktop.jpg"))
    full.crop(((Wd - 1546) // 2, (Hd - 423) // 2, (Wd + 1546) // 2, (Hd + 423) // 2)).save(Path(out).with_name("banner_preview_mobile.jpg"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("theme", choices=THEMES)
    ap.add_argument("--name", required=True)
    ap.add_argument("--accent-word", default="")
    ap.add_argument("--tagline", required=True)
    ap.add_argument("--sub", default="NEW VIDEOS WEEKLY")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    avatar(a.theme, out / "avatar_800.jpg")
    banner(a.theme, a.name, a.accent_word, a.tagline, a.sub, out / "banner_2560x1440.jpg")
    print("written to", out)


if __name__ == "__main__":
    main()

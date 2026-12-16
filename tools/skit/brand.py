#!/usr/bin/env python3
"""Boxhead Buddy channel art: avatar (800x800) and banner (2560x1440), drawn with the skit characters.

    python3 -m tools.skit.brand [channels/boxhead-buddy]

Banner text and characters stay inside YouTube's safe area (1235x338 centred); previews of the desktop strip
(2560x423), the mobile crop (1546x423) and the 98 px round avatar are written next to the files."""
import math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from tools.skit import draw  # noqa: E402
from tools.skit.draw import INK, F  # noqa: E402

BG, BG2, ACC, SUP = (38, 30, 70), (70, 52, 130), (255, 128, 40), (120, 196, 90)
WB, HB = 2560, 1440
SAFE = (WB / 2 - 1235 / 2, HB / 2 - 338 / 2, WB / 2 + 1235 / 2, HB / 2 + 338 / 2)


def sunburst(img, cx, cy, n=18, c1=BG, c2=BG2):
    W, H = img.size; d = ImageDraw.Draw(img); d.rectangle((0, 0, W, H), fill=c1); R = max(W, H) * 1.5
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 0.5) / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=c2)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((cx - 0.45 * W, cy - 0.45 * W, cx + 0.45 * W, cy + 0.45 * W), fill=(255, 190, 120, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(W * 0.08)))


def text(d, xy, s, size, fill, anchor="lm", sw=None):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=sw or max(4, size // 9), stroke_fill=INK)


def avatar(out):
    big = Image.new("RGBA", (1600, 1600)); sunburst(big, 800, 760)
    # Buddy's head fills the circle; a chip in hand and Grump peeking keep the series idea readable at 98 px
    s = 3.4; hy = 470; base = hy + 520 * s
    draw.buddy(big, 800, base, s, "happy", al=0, ar=0, look=(0.15, 0.1), legs=False)
    img = big.resize((800, 800), Image.LANCZOS)
    m = Image.new("L", (800, 800), 0); ImageDraw.Draw(m).ellipse((6, 6, 794, 794), fill=255)
    ring = Image.new("RGBA", (800, 800), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((6, 6, 794, 794), outline=ACC, width=18)
    img.alpha_composite(ring)
    img.convert("RGB").save(out / "avatar_800.jpg", quality=93)
    small = img.resize((98, 98), Image.LANCZOS); mk = Image.new("L", (98, 98), 0); ImageDraw.Draw(mk).ellipse((0, 0, 97, 97), fill=255)
    prev = Image.new("RGBA", (98, 98), (0, 0, 0, 0)); prev.paste(small, (0, 0), mk); prev.save(out / "avatar_preview_98px.png")


def banner(out):
    img = Image.new("RGBA", (WB, HB)); sunburst(img, WB / 2 - 330, HB / 2, n=28)
    d = ImageDraw.Draw(img)
    # table strip along the bottom of the safe area: the stage every skit uses
    ty = SAFE[3] - 40
    d.rectangle((0, ty, WB, HB), fill=(150, 100, 60)); d.rectangle((0, ty - 22, WB, ty), fill=(170, 120, 75)); d.line((0, ty, WB, ty), fill=INK, width=6)
    for i in range(12):   # snacks scattered along the table, outside the characters
        cx = 160 + i * 205 + (i % 3) * 30
        if not (SAFE[0] + 20 < cx < SAFE[0] + 260 or SAFE[2] - 170 < cx < SAFE[2] + 20):
            draw.chip(img, cx, ty - 10 - (i % 2) * 8, 1.3, i * 40)
    # Buddy on the left edge of the safe area, waving; Grump on the right edge with a stolen chip
    s = 0.78; bx = SAFE[0] + 125; base = SAFE[1] + 12 + 520 * s
    draw.buddy(img, bx, base, s, "happy", al=150, bl=-30, ar=10, look=(0.6, 0.1), legs=True)
    fx = SAFE[2] - 75
    draw.frog(img, fx, ty + 4, 0.85, "grump", look=(-1, 0.2))
    draw.chip(img, fx - 30, ty - 165, 0.8, 30)
    d = ImageDraw.Draw(img)
    x0 = SAFE[0] + 285; ycen = SAFE[1] + 92; T = 92
    while F(T).getlength("BOXHEAD BUDDY") + x0 > SAFE[2] - 170:
        T -= 2
    text(d, (x0, ycen), "BOXHEAD", T, (255, 255, 255))
    text(d, (x0 + F(T).getlength("BOXHEAD "), ycen), "BUDDY", T, ACC)
    text(d, (x0 + 4, ycen + 92), "$1 VS $1M • THEN VS NOW • SNACK FAILS", 36, (255, 255, 255))
    bw = F(28).getlength("NEW SHORTS DAILY") + 70
    d.rounded_rectangle((x0, ycen + 128, x0 + bw, ycen + 178), 25, fill=SUP, outline=INK, width=5)
    text(d, (x0 + bw / 2, ycen + 153), "NEW SHORTS DAILY", 28, (255, 255, 255), anchor="mm", sw=4)
    img.convert("RGB").save(out / "banner_2560x1440.jpg", quality=92)
    img.crop((0, (HB - 423) // 2, WB, (HB + 423) // 2)).resize((1280, 212)).convert("RGB").save(out / "banner_preview_desktop.jpg", quality=90)
    img.crop(((WB - 1546) // 2, (HB - 423) // 2, (WB + 1546) // 2, (HB + 423) // 2)).convert("RGB").save(out / "banner_preview_mobile.jpg", quality=90)


def main():
    ch = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "channels" / "boxhead-buddy")
    out = ch / "branding"; out.mkdir(parents=True, exist_ok=True)
    avatar(out); banner(out); print("[brand]", out)


if __name__ == "__main__":
    main()

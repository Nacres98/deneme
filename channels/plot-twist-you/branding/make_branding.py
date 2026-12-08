#!/usr/bin/env python3
"""Plot Twist You: avatar (800x800) and banner (2560x1440), drawn with the story cast. Run from the repo root."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.explainer.anim_story import CAST, COLS, build_set, draw_char, fx_layer  # noqa: E402
from tools.explainer.anim import text  # noqa: E402

OUT = Path(__file__).parent


def glow(img, box, rgb, a=150, blur=60):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse(box, fill=rgb + (a,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(blur)))


# avatar: Kai and Mira close-up, "?!" between them, on the story purple
a = build_set("stage", 1080, 1080).copy()
glow(a, (140, 160, 940, 960), COLS["y"], 90, 90)
draw_char(a, CAST["kai"], 370, 1180, 820, 1.3, "surprised", "idle", 1, look=0.6)
draw_char(a, CAST["mira"], 720, 1180, 820, 1.3, "smirk", "idle", -1, look=-0.6)
d = ImageDraw.Draw(a, "RGBA")
text(d, (545, 200), "?!", 200, COLS["y"] + (255,), "Black", stroke=14)
a.convert("RGB").resize((800, 800), Image.LANCZOS).save(OUT / "avatar_800.jpg", quality=92)

# banner: the safe area (1546x423 centred) holds the name and the cast lineup
W, H = 2560, 1440
b = build_set("stage", W, H).copy()
d = ImageDraw.Draw(b, "RGBA")
fx_layer(d, "sparkle", 1.0, W, H, 0.9)
glow(b, (700, 420, 1860, 1020), COLS["p"], 110, 120)
for who, x, expr, face in [("ollie", 540, "happy", 1), ("kai", 720, "surprised", 1), ("mira", 1840, "smirk", -1), ("zara", 2020, "smirk", -1)]:
    draw_char(b, CAST[who], x, 1080, 430, 1.3, expr, "wave" if who == "ollie" else "idle", face)
d = ImageDraw.Draw(b, "RGBA")
text(d, (W / 2, 640), "PLOT TWIST", 150, COLS["y"] + (255,), "Black", stroke=14)
text(d, (W / 2, 790), "YOU", 150, (255, 255, 255, 255), "Black", stroke=14)
text(d, (W / 2, 905), "NEW STORY · WED & SAT", 52, COLS["r"] + (255,), "Black", stroke=8)
b.convert("RGB").save(OUT / "banner_2560x1440.jpg", quality=90)
print("ok")

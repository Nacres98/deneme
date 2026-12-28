"""Avatar 800x800 and banner 2560x1440 (safe strip 1546x423) from build/hf/logo.png and banner.png."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
H = Path(__file__).parent; B = H.parent / "build/hf"; FONT = sys.argv[1]
l = Image.open(B / "logo.png").convert("RGB"); w = l.width; s = int(w * .74); cx, cy = int(w * .5), int(w * .49)
a = l.crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)).resize((800, 800), Image.LANCZOS); a.save(H / "avatar_800.jpg", quality=94)
W, HH = 2560, 1440; tw = 1152; t = Image.open(B / "banner.png").convert("RGB"); th = t.height * tw // t.width; t = t.resize((tw, th), Image.LANCZOS); y0 = 925 - int(th * 670 / 900)
row = Image.new("RGB", (W, th)); x0 = (W - tw) // 2
# sides: only the two closed dark doors of the left end, mirrored back and forth, so the centre door is the only open one
c2 = t.crop((0, 0, int(tw * 243 / 1600) , th)); mc = ImageOps.mirror(c2); q = c2.width
for i in range(5):
    e = mc if i % 2 == 0 else c2
    row.paste(e, (x0 - q * (i + 1), 0)); row.paste(c2 if i % 2 == 0 else mc, (x0 + tw + q * i, 0))
row.paste(t, (x0, 0)); r = np.asarray(row).astype(float)
c = np.zeros((HH, W, 3)); c[y0:y0 + th] = r
from scipy.ndimage import gaussian_filter1d as g
up = g(r[:6].mean(0), 60, axis=0, mode="nearest"); dn = g(r[-6:].mean(0), 14, axis=0, mode="nearest")
k = np.linspace(.45, 1, y0)[:, None, None]; c[:y0] = up * k; n = HH - y0 - th; k = np.linspace(1, .25, n)[:, None, None]; c[y0 + th:] = dn * k
x = np.abs(np.arange(W) - W / 2) / (W / 2); c *= (1 - .55 * np.clip((x - .42) / .5, 0, 1) ** 1.2)[None, :, None]
c += np.random.RandomState(0).normal(0, 1.1, (HH, W, 1)); im = Image.fromarray(c.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im)
def text(s, y, size, sp, col, f=FONT):
    f = ImageFont.truetype(f, size); ws = [d.textlength(ch, font=f) for ch in s]; x = (W - sum(ws) - sp * (len(s) - 1)) / 2
    for ch, q in zip(s, ws): d.text((x, y), ch, font=f, fill=col); x += q + sp
text("ODD DOOR STUDIOS", 516, 66, 13, (246, 214, 150)); text("EVERY DOOR HIDES A STORY", 592, 24, 8, (178, 200, 204))
im.save(H / "banner_2560x1440.jpg", quality=93)
p = Image.new("RGB", (1546, 423 + 260), "white"); p.paste(im.crop((507, 508, 2053, 931)), (0, 0)); x = 20
for q in (200, 98, 48):
    i = a.resize((q, q), Image.LANCZOS); mk = Image.new("L", (q * 4, q * 4)); ImageDraw.Draw(mk).ellipse((0, 0, q * 4, q * 4), fill=255); p.paste(i, (x, 450), mk.resize((q, q))); x += q + 40
p.save(B / "brand.png")

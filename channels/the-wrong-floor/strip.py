"""python3 strip.py <frames dir> out.jpg n shots... : n evenly spaced frames per shot, one row per shot"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
d, o, n, *S = sys.argv[1:]; n = int(n); w, h = 1800 // n, 1800 // n * 16 // 9; T = Image.new("RGB", (w * n, h * len(S)))
for r, s in enumerate(S):
    f = sorted(Path(d, s).glob("f*.png"))
    for c in range(n): i = f[round(c * (len(f) - 1) / (n - 1))]; T.paste(Image.open(i).convert("RGB").resize((w, h)), (c * w, r * h)); ImageDraw.Draw(T).text((c * w + 4, r * h + 4), f"{s} {i.stem}", fill="yellow")
T.save(o, quality=88)

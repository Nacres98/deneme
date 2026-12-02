#!/usr/bin/env python3
"""Thumbnails (1280x720) for explainer videos, drawn in code. Reads the "thumbnail" block of edit.json.

    python3 -m tools.explainer.thumbnail channels/<slug>/videos/<id>

thumbnail block: {"variants": [{"big": "$65", "card_label": "MEMBERSHIP", "words": [["COSTCO'S", "w"], ["REAL", "g"], ["PRODUCT", "w"]],
                                "small": "NOT THE GROCERIES"}]}
"""
import json, sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.explainer.render import THEMES, F, gradient  # noqa: E402

W, H = 1280, 720


def cart(d, x, y, s, color):
    d.line((x, y, x + s * 0.18, y), fill=color, width=int(s * 0.06))
    d.line((x + s * 0.18, y, x + s * 0.32, y + s * 0.62), fill=color, width=int(s * 0.06))
    d.polygon([(x + s * 0.26, y + s * 0.15), (x + s, y + s * 0.15), (x + s * 0.88, y + s * 0.55), (x + s * 0.32, y + s * 0.55)], fill=color)
    d.line((x + s * 0.32, y + s * 0.62, x + s * 0.9, y + s * 0.62), fill=color, width=int(s * 0.06))
    for cx in (x + s * 0.4, x + s * 0.82):
        r = s * 0.08
        d.ellipse((cx - r, y + s * 0.75 - r, cx + r, y + s * 0.75 + r), fill=color)


def make(v, T, out):
    img = gradient(W, H, v.get("bg", T["bg"]))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((60, 120, 700, 700), fill=T["g"] + (90,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(img)
    # membership card, tilted
    card = Image.new("RGBA", (560, 350), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, 559, 349), 34, fill=T["g"] + (255,))
    cd.rounded_rectangle((430, 40, 520, 105), 12, fill=(255, 215, 120, 255))
    cd.text((40, 175), v["big"], font=F(170, "Black"), fill=(10, 20, 30, 255), anchor="lm")
    cd.text((40, 300), v["card_label"], font=F(40, "Black"), fill=(10, 20, 30, 220), anchor="lm")
    card = card.rotate(8, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.putalpha(card.getchannel("A").point(lambda a: a * 0.6))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (70, 200))
    img.alpha_composite(card, (50, 170))
    # small grey cart = "the groceries" (de-emphasised)
    cart(d, 520, 520, 130, (120, 135, 150, 255))
    # words on the right
    y = 150
    for word, c in v["words"]:
        size = 120
        f = F(size, "Black")
        while f.getlength(word) > 560 and size > 40:
            size -= 4; f = F(size, "Black")
        d.text((1230, y), word, font=f, fill=T[c] + (255,), anchor="rm", stroke_width=6, stroke_fill=(5, 10, 20, 255))
        y += size + 10
    if v.get("small"):
        f = F(40, "Black"); tw = f.getlength(v["small"])
        pill = T[v.get("pill", "r")]; ink = (10, 10, 10, 255) if v.get("pill") == "y" else (255, 255, 255, 255)
        d.rounded_rectangle((1230 - tw - 40, y + 20, 1230, y + 90), 14, fill=pill + (255,))
        d.text((1230 - tw / 2 - 20, y + 55), v["small"], font=f, fill=ink, anchor="mm")
    img.convert("RGB").save(out, quality=92)


def main():
    proj = Path(sys.argv[1]).resolve()
    spec = json.loads((proj / "edit.json").read_text())
    T = THEMES[spec["theme"]]
    (proj / "build").mkdir(exist_ok=True)
    for i, v in enumerate(spec["thumbnail"]["variants"]):
        out = proj / "build" / f"thumbnail_{chr(65 + i)}.jpg"
        make(v, T, out); print(out)


if __name__ == "__main__":
    main()

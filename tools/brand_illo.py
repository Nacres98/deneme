#!/usr/bin/env python3
"""Channel avatars (800x800) and banners (2560x1440) in the illustrated style, with each channel's narrator.

    python3 -m tools.brand_illo [anchor-logic runway-logic plot-twist-you]

Banner text and narrator stay inside YouTube's safe area (1235x338 centred); previews of the desktop strip
(2560x423) and the mobile crop (1546x423) are written next to the banner. Everything is drawn in code."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.explainer import anim_illo as I  # noqa: E402
from tools.explainer import anim_story as ST  # noqa: E402

WB, HB = 2560, 1440
SAFE = (WB / 2 - 1235 / 2, HB / 2 - 338 / 2, WB / 2 + 1235 / 2, HB / 2 + 338 / 2)

CH = {
    "anchor-logic": dict(set="ocean", ship=True, words=[("ANCHOR ", (255, 255, 255)), ("LOGIC", (255, 196, 0))],
                         tagline="THE HIDDEN PHYSICS OF THE SEA & THE SHIPS ON IT", sub="NEW SHORTS 4x A WEEK", accent=(255, 196, 0),
                         bg=(30, 110, 180)),
    "behind-the-price": dict(set="warehouse", look="host", words=[("BEHIND THE ", (255, 255, 255)), ("PRICE", (110, 220, 120))],
                             tagline="THE REAL ECONOMICS BEHIND WHAT YOU PAY", sub="NEW VIDEOS WEEKLY", accent=(110, 220, 120),
                             bg=(36, 150, 150), expr="smirk", pose="point", hold=None),
    "runway-logic": dict(set="gate", look="juno", words=[("RUNWAY ", (255, 255, 255)), ("LOGIC", (255, 150, 60))],
                         tagline="HOW AIRLINES, AIRPORTS & TRANSPORT REALLY WORK", sub="NEW VIDEOS WEEKLY", accent=(255, 150, 60),
                         bg=(52, 110, 200), expr="happy", pose="wave", hold=None),
    "plot-twist-you": dict(story=True, set="arena", words=[("PLOT TWIST ", (255, 212, 70)), ("YOU", (255, 255, 255))],
                           tagline="NEW STORY · WED & SAT", sub=None, accent=(255, 84, 112), bg=(120, 80, 200)),
}


def stroke_text(d, xy, s, font, fill, sw, anchor="lm"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=I.INK)


def avatar(slug, c, out):
    S = 1080
    img = Image.new("RGBA", (S, S), c["bg"] + (255,))
    g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((140, 120, 940, 920), fill=(255, 255, 255, 70))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    if c.get("story"):
        ST.draw_char_box(img, "kai", 330, 1330, 1150, 1.3, "surprised", "idle", 1)
        ST.draw_char_box(img, "mira", 760, 1330, 1150, 1.3, "smirk", "idle", -1)
        d = ImageDraw.Draw(img)
        d.text((545, 250), "?!", font=I.F(150, "Black"), fill=(255, 212, 70), anchor="mm", stroke_width=12, stroke_fill=I.INK)
    elif c.get("ship"):
        img = I.build_set("ocean", S, S, 1.0).convert("RGBA")
        p = I.Pen(img, 1.0)
        I.prop(p, "wave", 0.5, 0.7, 1.0, h=0.08, w=1.2, t=0)
        I.prop(p, "ship", 0.5, 0.64, 1.55, draft=0.35, cargo=4, t=0)
        I.prop(p, "water", 0.5, 0.64, 1.0, w=1.2, alpha=110, t=0, chop=0.6)
        I.obj_face(p, 0.5 * S + 0.12 * S, 0.64 * S - 0.045 * S, 0.034 * S, "happy", 1.0, (0.0, 0.0), False)
    else:
        p = I.Pen(img, S / 1080 * 1.9)
        I.person(p, 0.5, 1.22, 1.02, c["look"], "idle", c["expr"])
    img = img.convert("RGB").resize((800, 800), Image.LANCZOS)
    img.save(out / "avatar_800.jpg", quality=94)
    small = img.resize((98, 98), Image.LANCZOS)
    mask = Image.new("L", (98, 98), 0); ImageDraw.Draw(mask).ellipse((0, 0, 97, 97), fill=255)
    prev = Image.new("RGBA", (98, 98), (0, 0, 0, 0)); prev.paste(small, (0, 0), mask)
    prev.save(out / "avatar_preview_98px.png")


def banner(slug, c, out):
    if c.get("story"):
        img = ST._tint(ST.build_set(c["set"], WB, HB, True), None).copy()
    else:
        img = I.build_set(c["set"], WB, HB, HB / 1080).convert("RGBA")
    # darken outside the middle strip a little, then a soft panel behind the words
    sh = Image.new("RGBA", (WB, HB), (10, 10, 20, 70)); img.alpha_composite(sh)
    x0, y0, x1, y1 = SAFE
    panel = Image.new("RGBA", (WB, HB), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((x0 + 250, y0 + 10, x1 + 60, y1 - 10), 40, fill=(16, 14, 30, 200))
    img.alpha_composite(panel.filter(ImageFilter.GaussianBlur(8)))
    # narrator(s) inside the safe area, on the left
    if c.get("story"):
        ST.draw_char_box(img, "kai", x0 + 90, y1 + 6, 330, 1.3, "surprised", "idle", 1)
        ST.draw_char_box(img, "mira", x0 + 205, y1 + 6, 330, 1.3, "smirk", "idle", -1)
    elif c.get("ship"):
        p = I.Pen(img, HB / 1080)
        I.prop(p, "ship", (x0 + 150) / WB, (y1 - 40) / HB, 0.62, draft=0.4, cargo=3, t=0)
        I.obj_face(p, x0 + 150 + 75, y1 - 40 - 14, 13, "happy", 1.0, (0.0, 0.0), False)
    else:
        p = I.Pen(img, HB / 1080 * 0.62)
        I.person(p, (x0 + 130) / WB, (y1 + 4) / HB, 340 / HB, c["look"], c["pose"], c["expr"])
    d = ImageDraw.Draw(img)
    tx0, tx1 = x0 + 290, x1 + 20
    size = 130
    full = "".join(w for w, _ in c["words"])
    while I.F(size, "Black").getlength(full) > tx1 - tx0 - 20:
        size -= 4
    f = I.F(size, "Black")
    x = (tx0 + tx1) / 2 - f.getlength(full) / 2
    cy = HB / 2 - 30
    for w, col in c["words"]:
        stroke_text(d, (x, cy), w, f, col, 10)
        x += f.getlength(w)
    ts = 44
    while I.F(ts, "Black").getlength(c["tagline"]) > tx1 - tx0 - 40:
        ts -= 2
    stroke_text(d, ((tx0 + tx1) / 2, cy + size * 0.72), c["tagline"], I.F(ts, "Black"), (255, 255, 255), 5, "mm")
    if c.get("sub"):  # schedule pill: desktop/TV only (outside the safe area on purpose)
        sf = I.F(34, "Black"); tw = sf.getlength(c["sub"]); px, py = WB / 2 + 1010, HB / 2
        d.rounded_rectangle((px - tw / 2 - 26, py - 36, px + tw / 2 + 26, py + 36), 36, fill=(15, 15, 18), outline=c["accent"], width=5)
        d.text((px, py), c["sub"], font=sf, fill=(255, 255, 255), anchor="mm")
    full = img.convert("RGB")
    full.save(out / "banner_2560x1440.jpg", quality=93)
    full.crop((0, (HB - 423) // 2, WB, (HB + 423) // 2)).resize((1280, 212)).save(out / "banner_preview_desktop.jpg")
    full.crop(((WB - 1546) // 2, (HB - 423) // 2, (WB + 1546) // 2, (HB + 423) // 2)).save(out / "banner_preview_mobile.jpg")


def main():
    for slug in sys.argv[1:] or list(CH):
        out = ROOT / "channels" / slug / "branding"
        avatar(slug, CH[slug], out)
        banner(slug, CH[slug], out)
        print("ok", slug)


if __name__ == "__main__":
    main()

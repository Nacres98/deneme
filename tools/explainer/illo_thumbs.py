#!/usr/bin/env python3
"""Switch the long videos' thumbnails to the illustrated style (narrator + big headline, no mascot).
Keeps each video's headline words; only the picture changes.

    python3 -m tools.explainer.illo_thumbs            # rewrite edit.json "thumbnail" for every video below
    python3 -m tools.explainer.thumbnail <proj>       # then draw them
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def guy(x, look, pose="idle", expr="happy", h=0.5, base=0.97, **kw):
    return dict(x=x, look=look, pose=pose, expr=expr, h=h, base=base, **kw)


def lab(text, x, y, style="tag", size=60, **kw):
    return dict(text=text, x=x, y=y, style=style, size=size, **kw)


J, M = "juno", "host"
SCENES = {
    "runway-logic/videos/01-ticket-prices": dict(type="illo", set="cabin", people=[guy(0.2, "fan", expr="laugh", h=0.5, base=0.95, behind=True), guy(0.36, "fan3", expr="angry", h=0.5, base=0.95, behind=True)],
                                                 labels=[lab("$89", 0.2, 0.3, color=[200, 245, 200]), lab("$412", 0.37, 0.3, color=[255, 210, 200])]),
    "runway-logic/videos/02-air-traffic-control": dict(type="illo", set="sky", props=[dict(kind="bubble", x=0.2, y=0.42, r=0.17), dict(kind="jet", x=0.2, y=0.48, s=0.7),
                                                                                   dict(kind="bubble", x=0.34, y=0.74, r=0.17, color=[60, 110, 220]), dict(kind="jet", x=0.34, y=0.8, s=0.7, flip=True)]),
    "runway-logic/videos/03-airfare-fuel": dict(type="illo", set="gate", people=[guy(0.13, "fan2", "hold", "shock", 0.5, 0.97, hold="phone"), guy(0.32, J, "shrug", "shock", 0.6, 1.0)]),
    "runway-logic/videos/04-airport-food": dict(type="illo", set="airfood", people=[guy(0.3, J, "hold", "shock", 0.6, 1.0, hold="sandwich")] if False else [guy(0.3, J, "shrug", "shock", 0.6, 1.0)],
                                                props=[dict(kind="sandwich", x=0.12, y=0.52, s=2.2)], labels=[lab("EXAMPLE", 0.12, 0.62, "dark", 30)]),
    "runway-logic/videos/05-checked-bag": dict(type="illo", set="baghall", people=[guy(0.2, J, "shrug", "surprised", 0.6, 1.0)]),
    "behind-the-price/videos/02-movie-popcorn": dict(type="illo", set="concession", people=[guy(0.2, M, "hold", "shock", 0.62, 1.0, hold="popcorn")], labels=[lab("19¢", 0.36, 0.72, "burst", 80)]),
    "behind-the-price/videos/03-gas-prices": dict(type="illo", set="station", people=[guy(0.3, M, "shrug", "shock", 0.62, 1.0)], labels=[lab("$4.56", 0.16, 0.24, "tag", 70, color=[255, 210, 200])]),
    "behind-the-price/videos/04-prices-never-down": dict(type="illo", set="studio", props=[dict(kind="stairs", x=0.03, y=0.95, w=0.5, h=0.52, steps=[["2020", 3], ["2021", 4], ["2022", 6], ["2023", 7.2], ["2024", 8], ["2025", 8.8], ["2026", 9.6]])],
                                                         people=[guy(0.493, M, "cheer", "shock", 0.3, 0.435)]),
    "behind-the-price/videos/05-fast-food-landlord": dict(type="illo", set="burgerlot", people=[guy(0.14, M, "point", "smirk", 0.6, 1.0)]),
}


def main():
    for rel, scene in SCENES.items():
        p = ROOT / "channels" / rel / "edit.json"
        spec = json.loads(p.read_text())
        out = []
        for v in spec["thumbnail"]["variants"]:
            nv = {"layout": "illo", "scene": scene, "words": v["words"]}
            for k in ("small", "pill"):
                if v.get(k):
                    nv[k] = v[k]
            out.append(nv)
        spec["thumbnail"] = {"variants": out}
        p.write_text(json.dumps(spec, indent=1, ensure_ascii=False))
        print("ok", rel, len(out))


if __name__ == "__main__":
    main()

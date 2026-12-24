"""Compose-side view of scenes.py (no Blender needed): voices + SFX per beat, and the one-line caption."""
import ast
from pathlib import Path

from PIL import ImageEnhance

import plan

EV = {}
for n in ast.parse(Path(__file__).with_name("scenes.py").read_text()).body:
    if isinstance(n, ast.FunctionDef) and n.decorator_list and getattr(n.decorator_list[0], "func", None) is not None:
        a = [eval(compile(ast.Expression(x), "scenes", "eval")) for x in n.decorator_list[0].args]   # our own literals
        EV[n.name] = (a[0], a[1] if len(a) > 1 else [])


def shots(slug):
    return [dict(id=i, dur=d, sub=None, ev=EV[i][0], sfx=EV[i][1]) for i, d in plan.shots(slug)]


OUT = set("carry car swing see fish pool castle bury ice bike hoop bat goal snow".split())


def overlay(im, s, i, n, draw):
    if s["id"][:-2] in OUT:   # sunny grade for the outdoor beats
        k = 1.06 if s["id"].startswith("snow") else 1.17
        im.paste(ImageEnhance.Color(ImageEnhance.Brightness(im.convert("RGB")).enhance(k)).enhance(1.14))
    draw.caption(im, "When I'm with mom" if s["id"].endswith("_m") else "When I'm with dad", y=250, size=92)

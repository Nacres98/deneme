"""Compose-side view of scenes.py (no Blender needed): voices + SFX per beat, and the one-line caption."""
import ast
from pathlib import Path

from PIL import ImageEnhance

import plan

EV = {}
for n in [x for f in ("scenes.py", "scenes2.py", "scenes3.py", "scenes4.py", "scenes5.py", "scenes6.py", "scenes7.py") for x in ast.parse(Path(__file__).with_name(f).read_text()).body]:
    if isinstance(n, ast.FunctionDef) and n.decorator_list and getattr(n.decorator_list[0], "func", None) is not None:
        a = [eval(compile(ast.Expression(x), "scenes", "eval")) for x in n.decorator_list[0].args]   # our own literals
        EV[n.name] = (a[0], a[1] if len(a) > 1 else [])


def shots(slug):
    r = [dict(id=i, dur=d, sub=None, ev=EV[i][0], sfx=EV[i][1]) for i, d in plan.shots(slug)]
    for q, b in zip(r, plan.STORIES.get(slug, [])): q["cap"] = (*b, None)[2]; q["clock"] = b[3:]
    return r


OUT = set("carry car swing see fish pool castle bury ice bike hoop bat goal snow".split())


def overlay(im, s, i, n, draw):
    k = 1.05 if s["id"].startswith("snow") or s["id"][:-2] not in OUT else 1.17   # sunny grade outdoors, a light one indoors
    im.paste(ImageEnhance.Color(ImageEnhance.Brightness(im.convert("RGB")).enhance(k)).enhance(1.14))
    draw.caption(im, "When I'm with mom" if s["id"].endswith("_m") else "When I'm with dad", y=250, size=92)


def clock(im, sec, draw, zero):
    """Countdown under the caption: white, red in the last minute, green at 00:00."""
    from PIL import ImageDraw
    col = (120, 235, 120) if zero else ((255, 90, 80) if sec < 60 else (255, 255, 255)); d = ImageDraw.Draw(im); f = draw.F(118); t = f"{int(sec) // 60:02d}:{int(sec) % 60:02d}"; w = f.getlength("00:00") / 2 + 44
    d.rounded_rectangle((540 - w, 318, 540 + w, 468), 40, fill=(28, 30, 38), outline=(255, 255, 255), width=7); d.text((540, 394), t, font=f, fill=col, anchor="mm")


def story(im, s, i, n, draw):
    """Overlay for the stories: grade, caption line, optional countdown."""
    k = 1.12 if s["id"] in ("wk_tiles", "wk_carry", "wk_car", "kp_game") else 1.05
    im.paste(ImageEnhance.Color(ImageEnhance.Brightness(im.convert("RGB")).enhance(k)).enhance(1.14)); draw.caption(im, s["cap"], y=250, size=88)
    if s["clock"]:
        a, b = s["clock"]; v = a + (b - a) * min(1, i / (n - 1)) if s["id"] != "fm_pose" else max(0, a - i / 10); clock(im, v + (.999 if v > 0 and s["id"] == "fm_pose" else 0), draw, v <= 0)


SAY = {   # spoken line shown as a subtitle: (start, end, text)
    "fm_call": [(0, 1.45, "MOM'S COMING!")], "fm_run": [(0, 1.35, "HIDE IT ALL!")], "fm_throw": [(0, 1.3, "HURRY! HURRY!")], "fm_push": [(0, 1.42, "PUSH!")],
    "fm_pose": [(.72, 2.45, "Wow! So clean!")], "fm_burst": [(1.45, 2.25, "BOYS!!"), (2.3, 3.2, "Oops...")]}


def story_look(im, s, i, n, draw):
    """story() for the realistic look: deeper contrast, plus the spoken line as a subtitle (many people watch muted)."""
    im.paste(ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im.convert("RGB")).enhance(.95)).enhance(1.2)).enhance(1.16)); draw.caption(im, "Mom is home!" if s["id"] in ("fm_pose", "fm_burst") else "Mom is home in 5 min!", y=250, size=88)
    a, b = s["clock"]; f = s["id"] == "fm_pose"; v = max(0, a - i / 10) if f else a + (b - a) * min(1, i / (n - 1)); clock(im, v + (.999 if v > 0 and f else 0), draw, v <= 0)
    for t0, t1, x in SAY.get(s["id"], []):
        if t0 <= i / 30 < t1: draw.caption(im, x, y=1400, size=int(104 * (.86 + .14 * min(1, (i / 30 - t0) * 30 / 4))), col=(255, 222, 70))


def watermark(im, y=1430, size=46, a=.30):
    """Channel name, bottom centre, on every frame: faint, but readable when you look for it (above YouTube's own text)."""
    from PIL import Image, ImageDraw
    from tools.skit.draw import F
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(L).text((540, y), "Boxhead Buddy", font=F(size), fill=(255, 255, 255, int(255 * a)), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, int(255 * a * .45))); im.alpha_composite(L)


def story_v3(im, s, i, n, draw):
    """#14 v3: one two-line caption all through, the channel name faint at the bottom, no clock."""
    k = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im.convert("RGB")).enhance(.98)).enhance(1.14)).enhance(1.14); im.paste(k)
    draw.caption(im, "5 minutes before", y=236, size=84); draw.caption(im, "mom gets home", y=330, size=84); watermark(im)
    if s["id"] in ("mh_clean", "m4_clean") and .05 <= i / 30 < 1.68: draw.caption(im, "Wow! So clean!", y=1290, size=100, col=(255, 222, 70))


def balloons(im, s, i, n, draw):
    """#17: one small caption line, the faint channel name, light grade."""
    im.paste(ImageEnhance.Color(ImageEnhance.Contrast(im.convert("RGB")).enhance(1.05)).enhance(1.10))
    if s.get("cap"): draw.caption(im, s["cap"], y=250, size=68)
    watermark(im)


OFFICE = {   # #18: spoken lines as small subtitles: (start, end, who, text)
    "of_fight": [(.12, 1.15, "l", "It's freezing!"), (1.18, 1.95, "g", "It's boiling!"), (1.98, 2.5, "l", "Freezing!"), (2.52, 3.3, "g", "Boiling!")], "of_shout": [(.02, 1.3, "", "MAINTENANCE!")],
    "of_linda": [(1.45, 2.65, "l", "So much better."), (2.72, 4.45, "l", "Is it hot in here?")], "of_greg": [(.7, 2.1, "g", "Finally!"), (3.3, 3.9, "g", "Love it.")],
    "of_boss": [(.4, 1.95, "r", "Zero complaints."), (1.98, 3.0, "r", "How did you do it?"), (3.65, 5.45, "r", "Can I... have one?")], "of_set": [(1.2, 2.15, "r", "Perfect.")], "of_still": [(2.65, 3.75, "r", "Still better.")],
    "pj_jam": [(1.04, 2.75, "l", "It hates me!")], "pj_shout": [(.02, 1.2, "", "MAINTENANCE!")], "pj_stand": [(2.74, 3.85, "l", "Seriously?")], "pj_cut": [(1.5, 2.65, "l", "It works!")], "pj_coffee": [(1.15, 2.1, "g", "Thanks, man.")],
    "pj_award": [(.97, 2.6, "r", "Employee of the month!"), (3.57, 4.95, "r", "Great listener.")]}
OCOL = dict(l=(255, 206, 110), g=(150, 214, 255), r=(255, 255, 255))


def office(im, s, i, n, draw):
    """#18: light grade, each speaker's line in their own shirt colour low in the picture, faint channel name."""
    im.paste(ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im.convert("RGB")).enhance(1.05)).enhance(1.06)).enhance(1.12))
    for t0, t1, w, x in OFFICE.get(s["id"], []):
        if t0 <= i / 30 < t1: draw.caption(im, x, y=1320, size=66 if w else 84, col=OCOL.get(w, (255, 255, 255)))
    watermark(im)

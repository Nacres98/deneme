"""Episode 2 edit: shot order and lengths, dialogue and sound cues (times are local to the shot). 24 fps."""
from pathlib import Path
import importlib.util
_s = importlib.util.spec_from_file_location("wf_script2", Path(__file__).with_name("script.py")); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); VO = _m.VO
q = lambda s: round(s * 24) / 24
SHOTS = [(a, q(b), c, d) for a, b, c, d in [
    ("01", 2.0, [(.0, "a2", -3), (.10, "a3", -5), (.05, "a4", 0)], [(0, "fallwind", -5)]),
    ("02", 1.1, [], [(.0, "riser", -8), (.62, "freeze", -4)]),
    ("03", 3.1, [(.95, "e1", 0)], []),
    ("04", 1.0, [], [(.16, "thud", -2), (.18, "boom", -12)]),
    ("05", 2.5, [(.25, "p1", 0)], [(.02, "boxland", -5)]),
    ("06", 2.4, [], [(.2, "wonder", -8), (.1, "creak", -14)]),
    ("07", 3.6, [(.15, "z1", 0)], [(2.75, "steps", -4)]),
    ("08", 2.1, [], [(0, "dread", -4)]),
    ("08b", 1.3, [], [(.1, "creak", -6)]),
    ("09", 3.0, [(.10, "m1", 0)], [(.1, "heart", -9)]),
    ("10", 2.4, [(.02, "z2", 0), (1.12, "m2", 1)], []),
    ("11", 4.0, [(1.1, "e2", 0)], [(.10, "bell", -5), (.5, "shuffle", -9)]),
    ("12", 3.0, [(1.2, "m3", 0)], [(.0, "book", -7), (.35, "pen", -5)]),
    ("13", 2.8, [(.10, "z3", 0)], []),
    ("14", 1.9, [(.10, "z4", 0)], [(.05, "sting", -11)]),
    ("15", 2.2, [], [(1.7, "lampon", -5)]),
    ("16", 2.9, [], [(.1, "dread", -6)]),
    ("17", 2.0, [(.20, "p2", 0)], [(.1, "heart", -8)]),
    ("18", 3.2, [(.50, "e3", 1)], [(.15, "bow", -4)]),
    ("19", 1.3, [], [(.0, "riser", -8), (.2, "whoosh", -12)]),
    ("end", 1.6, [], [(0, "boom", -6)]),
]]
START, _t = {}, 0.0
for _x in SHOTS: START[_x[0]] = _t; _t += _x[1]
TOTAL = _t; VO_EV = [(START[s] + t, k, VO[k][0]) for s, _, v, _ in SHOTS for t, k, _ in v]
A = START
BEDS = ("drone", "drone2", "room", "wonder", "ball", "heart")
SCORE = [("ball", 0, A["02"] + .6, .02, .03, -13), ("wonder", A["04"] + .9, A["07"] + 1.5, .6, 1.5, -7), ("ball", A["05"], A["07"] + 2.75, .5, .06, -13), ("drone2", A["08"], A["11"] + .1, .1, .4, -5), ("heart", A["09"], A["11"], .3, .1, -7),
         ("drone", A["11"], A["16"] + .1, 1.0, .1, -8), ("drone2", A["14"], A["18"], 2.0, .3, -7), ("heart", A["17"], A["18"] + .2, .1, .1, -6), ("drone2", A["18"], A["end"], .5, .02, -5)]
FXLEN = {"riser": .62, ("19", "riser"): 1.3, "sting": 2.0, "fallwind": 2.6, "dread": 3.4}
MUTE = [(A["02"] + .62, A["03"] + 2.95)]
COVER = ("08", 30)


def titles(im, sid, t, text):
    if sid == "end":
        a = min(1, max(0, (t - .12) / .15)); text(im, "THE WRONG FLOOR", 900, 128, (255, 196, 96), a, 6, glow=True); b = min(1, max(0, (t - .5) / .2)); text(im, "EPISODE 3: WHO ORDERED THE PIZZA?", 1010, 56, (240, 236, 228), b, 4)
    if sid in ("03",) and t > .1: a = min(1, (t - .1) / .2) * min(1, max(0, (2.9 - t) / .3)); text(im, "THE WRONG FLOOR", 420, 84, (255, 224, 170), a * .95, 8, glow=True); text(im, "EPISODE 2", 484, 48, (255, 255, 255), a * .85, 8)

"""Episode 3 edit: shot order and lengths, dialogue and sound cues (times are local to the shot). 24 fps."""
from pathlib import Path
import importlib.util
_s = importlib.util.spec_from_file_location("wf_script3", Path(__file__).with_name("script.py")); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); VO = _m.VO
q = lambda s: round(s * 24) / 24
SHOTS = [(a, q(b), c, d) for a, b, c, d in [
    ("01", 1.8, [(.05, "m1", 0)], [(0, "sting", -10)]),
    ("02", 2.5, [(.05, "p1", 0)], []),
    ("03", 2.4, [(.10, "z1", 0)], []),
    ("04", 2.7, [(.15, "p2", 0)], [(.02, "paper", -4)]),
    ("05", 2.6, [], []),
    ("06", 1.6, [(.12, "m2", 0)], [(.0, "heart", -9)]),
    ("07", 2.8, [], [(.25, "lid", -3), (.9, "dread", -9)]),
    ("08", 1.8, [(.25, "m3", 0)], []),
    ("09", 2.6, [(.35, "e1", 0)], [(.05, "jingle", -3)]),
    ("10", 2.4, [], [(.75, "heads", -3), (.8, "sting", -9)]),
    ("11", 2.0, [(.10, "z2", 0)], []),
    ("12", 3.3, [(.30, "e2", 0)], [(0, "clock", -5)]),
    ("13", 3.5, [], [(0, "clock", -8), (1.0, "drone2", -20)]),
    ("14", 1.9, [], [(.35, "gong", 0), (.36, "boom", -8)]),
    ("15", 2.5, [], [(.15, "lightsoff", -3), (.85, "lightsoff", -2), (1.45, "lightsoff", -1), (1.95, "lightsoff", 0)]),
    ("16", 1.0, [(.02, "z3", 1)], []),
    ("17", 2.3, [], [(0, "run", -5), (.6, "gong", -9)]),
    ("18", 1.8, [], [(0, "run", -8), (.3, "heads", -5)]),
    ("19", 2.4, [(.25, "z4", 0)], []),
    ("20", 3.0, [(.75, "m4", 1)], [(1.7, "dread", -4)]),
    ("21", 3.0, [(.45, "z5", 1)], [(.0, "gasp", -5)]),
    ("22", 2.2, [], [(1.55, "gong", -3)]),
    ("end", 1.6, [], [(0, "boom", -6)]),
]]
START, _t = {}, 0.0
for _x in SHOTS: START[_x[0]] = _t; _t += _x[1]
TOTAL = _t; VO_EV = [(START[s] + t, k, VO[k][0]) for s, _, v, _ in SHOTS for t, k, _ in v]
A = START
BEDS = ("drone", "drone2", "room", "wonder", "ball", "heart", "chase", "music", "clock")
SCORE = [("drone", 0, A["07"] + .4, .1, .5, -9), ("heart", A["04"], A["07"] + .2, .4, .3, -9), ("wonder", A["07"] + .4, A["09"] + 1.0, .5, 1.5, -7), ("drone", A["09"], A["14"] + .3, .8, .05, -8), ("clock", A["11"], A["14"] + .30, .8, .03, -5), ("drone2", A["12"], A["14"] + .3, 2.0, .05, -7),
         ("chase", A["15"], A["19"] + .4, .5, .5, -3), ("room", A["19"], A["end"], .2, .1, -14), ("music", A["19"] + 1.8, A["end"], 1.2, .05, -7), ("heart", A["20"], A["end"], .5, .05, -8), ("drone2", A["21"], A["end"], 1.0, .02, -8)]
FXLEN = {"sting": 2.0, "dread": 3.6, ("10", "sting"): 1.8, ("17", "run"): 2.3, ("18", "run"): 1.8, "gong": 4.4, ("22", "gong"): 1.6}
MUTE = [(A["14"] + .12, A["14"] + .36)]
COVER = ("20", 60)


def titles(im, sid, t, text):
    if sid == "end":
        a = min(1, max(0, (t - .12) / .15)); text(im, "THE WRONG FLOOR", 900, 128, (255, 196, 96), a, 6, glow=True); b = min(1, max(0, (t - .5) / .2)); text(im, "EPISODE 4: SAY SOMETHING, MAX", 1010, 58, (240, 236, 228), b, 4)
    if sid == "02": a = min(1, t / .2) * min(1, max(0, (2.4 - t) / .3)); text(im, "THE WRONG FLOOR", 300, 84, (255, 224, 170), a * .95, 8, glow=True); text(im, "EPISODE 3", 364, 48, (255, 255, 255), a * .85, 8)

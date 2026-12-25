"""Episode 1 edit: shot order and lengths, dialogue and sound cues (times are local to the shot). 24 fps."""
from pathlib import Path
import importlib.util
_s = importlib.util.spec_from_file_location("wf_script", Path(__file__).with_name("script.py")); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); VO = _m.VO
q = lambda s: round(s * 24) / 24
# (shot, seconds, [(t, voice, dB)], [(t, sfx, dB)])
SHOTS = [(a, q(b), c, d) for a, b, c, d in [
    ("01", 3.2, [(.55, "m1", 0)], [(0, "muzak", -23), (0, "room", -24), (.22, "btn_pop", -8), (.5, "btn_glow", -12), (.0, "drone", -17)]),
    ("02", 3.3, [(.10, "z1", 0)], []),
    ("03", 1.1, [], [(.36, "click", -2), (.40, "boom", -9)]),
    ("04", 1.6, [(.28, "z2", 0)], []),
    ("05", 3.7, [(.20, "p1", 0)], []),
    ("06", 3.2, [(.15, "e1", 0)], [(1.85, "flicker", -8), (1.9, "riser", -13)]),
    ("07", 1.8, [(.30, "a1", 0)], [(.26, "stop", -5), (.28, "boom", -4), (.4, "drop", -9)]),
    ("08", 1.6, [], [(0, "tick", -7), (0, "drone2", -12)]),
    ("09", 2.55, [(.04, "z3", 0)], [(.1, "mash", -9)]),
    ("10", 1.5, [], [(.1, "flicker", -17), (.5, "sink", -5)]),
    ("11", 2.1, [(.35, "m2", 0)], [(0, "sting", -10)]),
    ("12", 2.3, [(.05, "p2", 0)], [(.1, "creak", -12)]),
    ("13", 4.5, [(.08, "e2", 0)], [(2.2, "heart", -9), (3.35, "sting", -12)]),
    ("14", 5.1, [(2.05, "e3", 0)], [(.0, "stop", -5), (.02, "boom", -9), (1.15, "ding", -5)]),
    ("14b", 1.7, [], [(.05, "doors", -9), (0, "creak", -13)]),
    ("15", 3.8, [], [(.1, "wonder", -6), (0, "ball", -13)]),
    ("16", 2.1, [(.95, "p3", 1)], [(.3, "float", -9)]),
    ("17", 2.1, [(.22, "m3", 0)], []),
    ("18", 2.8, [(1.35, "e4", 0)], [(.35, "whoosh", -7), (.2, "ball", -15)]),
    ("19", 2.2, [(.75, "e5", 1)], [(.35, "boom", -5), (0, "ball", -26)]),
    ("20", 1.2, [], [(.1, "riser", -9), (.25, "float", -10), (.3, "creak", -12)]),
    ("21", 1.5, [(.0, "a2", -3), (.10, "a3", -5), (.05, "a4", -1)], [(.1, "whoosh", -6)]),
    ("end", 1.6, [], [(0, "boom", -6)]),
]]
START, _t = {}, 0.0
for _x in SHOTS: START[_x[0]] = _t; _t += _x[1]
TOTAL = _t; VO_EV = [(START[s] + t, k, VO[k][0]) for s, _, v, _ in SHOTS for t, k, _ in v]
if __name__ == "__main__": print(round(TOTAL, 2), "s", round(TOTAL * 24), "frames")
A = START
BEDS = ("drone", "drone2", "room", "muzak", "wonder", "ball", "heart")
# score: (clip, start, end, fade in, fade out, dB). The film breathes: muzak -> dread -> silence before the ding -> wonder -> cut.
SCORE = [("muzak", 0, A["06"] + 1.95, .05, .10, -15), ("room", 0, A["06"] + 2.2, .05, .4, -17), ("drone", .2, A["03"] + .36, 1.2, .05, -12), ("drone", A["04"], A["06"] + 2.2, 1.0, .3, -17),
         ("drone2", A["07"] + .3, A["14"] + .05, .4, .06, -4), ("heart", A["12"], A["14"] + .02, .5, .05, -5), ("drone", A["14"] + 2.2, A["15"] + .4, 1.6, .8, -8), ("wonder", A["14b"] + .5, A["18"] + 1.2, .7, 1.4, -4), ("ball", A["14b"] + .3, A["19"] + .35, .8, .12, -9),
         ("drone2", A["18"] + .2, A["end"], 1.4, .02, -5)]
FXLEN = {"room": 1, "drop": 1.5, "riser": 4, ("14", "stop"): 1.4, "sting": 2.0, "tick": 1.6, "whoosh": 2.4, "doors": 3.6, ("20", "riser"): 1.1, ("20", "creak"): 1.1, "mash": 1.7}
MUTE = [(A["14"] + .7, A["14"] + 2.2), (A["19"] + .36, A["19"] + .74)]
COVER = ("19", 40)


def titles(im, sid, t, text):
    if sid == "end":
        a = min(1, max(0, (t - .12) / .15)); text(im, "THE WRONG FLOOR", 900, 128, (255, 196, 96), a, 6, glow=True); b = min(1, max(0, (t - .5) / .2)); text(im, "EPISODE 2: HOLD ON TO THE FLOOR", 1010, 58, (240, 236, 228), b, 4)
    if sid == "01" and t < 2.6: a = min(1, max(0, (2.6 - t) / .3)); text(im, "THE WRONG FLOOR", 640, 84, (255, 224, 170), a * .95, 8, glow=True); text(im, "EPISODE 1", 704, 48, (255, 255, 255), a * .85, 8)

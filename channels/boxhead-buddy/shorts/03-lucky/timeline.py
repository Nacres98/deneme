"""Boxhead Buddy #03 "When I'm Lucky", 3D version: 4 lucky moments x (wide -> close-up -> smug face), like the panel
reference's rhythm. Our moments: vending machine drops two cans, bottle flip lands upright, paper ball goes in the bin,
a note on the sidewalk. b_* = Buddy (ElevenLabs sound-effects generations, our own prompts). No music."""
G = 9.81
TITLE = "When I'm Lucky"
COVER = (2, 0.6)
CREST = 9.0   # many short hard hits (clunks, thuds): limit them harder so the mix reaches -16 LUFS
T = dict(press=0.55, can1=0.15, can2=0.42, fall=0.194, toss=0.45, flight=0.56, land2=0.32, throw=0.55, fly=0.62, drop2=0.38,
         notice=0.95, pick=0.55)
SHOTS = [
    dict(id="v1", dur=1.4, ev=[(0.1, "b_hmm", "b", -6)], sfx=[(0.0, "s_street", -16), (T["press"], "s_beep", -10), (T["press"] + 0.2, "s_whirr", -12)]),
    dict(id="v2", dur=1.1, ev=[], sfx=[(0.0, "s_street", -18), (T["can1"] + T["fall"], "s_clunk", -9), (T["can2"] + T["fall"], "s_clunk", -9)]),
    dict(id="v3", dur=1.3, ev=[(0.18, "b_hehe", "b", -3)], sfx=[(0.0, "s_street", -18), (0.05, "s_sparkle", -14)]),
    dict(id="b1", dur=1.27, ev=[], sfx=[(0.0, "s_room", -16), (T["toss"] - 0.03, "s_toss", -8), (T["toss"] + T["flight"], "s_land", -10)]),
    dict(id="b2", dur=1.15, ev=[], sfx=[(0.0, "s_room", -16), (T["land2"], "s_land", -9), (T["land2"] + 0.25, "s_sparkle", -14)]),
    dict(id="b3", dur=1.3, ev=[(0.15, "b_hmhm", "b", -3)], sfx=[(0.0, "s_room", -16)]),
    dict(id="c1", dur=1.3, ev=[], sfx=[(0.0, "s_room", -16), (0.0, "s_crumple", -8), (T["throw"] - 0.03, "s_throw", -8)]),
    dict(id="c2", dur=1.0, ev=[], sfx=[(0.0, "s_room", -16), (T["drop2"], "s_swish", -9), (T["drop2"] + 0.2, "s_sparkle", -14)]),
    dict(id="c3", dur=1.3, ev=[(0.15, "b_heh", "b", -3)], sfx=[(0.0, "s_room", -16)]),
    dict(id="d1", dur=1.4, ev=[(T["notice"], "b_ooh", "b", -10)], sfx=[(0.0, "s_street", -12), (0.0, "s_steps", -8)]),
    dict(id="d2", dur=1.2, ev=[], sfx=[(0.0, "s_street", -14), (T["pick"], "s_paper", -4)]),
    dict(id="d3", dur=1.7, ev=[(0.2, "b_hehe", "b", -3)], sfx=[(0.0, "s_street", -14), (0.1, "s_sparkle", -12)]),
]


def overlay(im, s, i, n, draw):
    draw.caption(im, TITLE, y=250, size=74)

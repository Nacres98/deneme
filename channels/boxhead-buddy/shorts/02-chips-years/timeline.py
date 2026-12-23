"""Boxhead Buddy #02 "Chips: 2000 vs 2026 vs 2050", 3D version. Shared by scene3d.py (render, lip sync) and
tools.skit3d.compose (year label, mix). b_* = Buddy, p_* = Grump (ElevenLabs sound-effects generations, our prompts);
say_* = the channel announcer. ev = (t, clip, who, gain_db) voice lines that drive the lip sync; sfx = (t, clip, gain_db)."""
G = 9.81
TITLE = "Chips: 2000 vs 2026 vs 2050"
COVER = (2, 0.2)
# key times (seconds inside each shot)
T = dict(rip=0.95, pour=1.25, pick1=2.25, eat1=2.75, pick2=3.45, eat2=3.95,          # 2000
         hiss=1.05, shake=1.95, drop=2.35, pick=3.0, eat=3.45,                         # 2026
         rip50=0.9, hiss50=1.05, up=2.35, crumb=3.3, pop=3.02, tongue=3.36, catch=3.52, gulp=3.78)   # 2050

SHOTS = [
    dict(id="y2000", dur=5.0, year="2000",
         ev=[(0.1, "say_2000", "x", -2), (1.35, "b_ooh", "b", -4), (3.05, "b_mmm", "b", -4), (4.25, "b_yum", "b", -4)],
         sfx=[(0.0, "s_room", -18), (T["rip"], "s_rip", -9), (T["pour"], "s_pour", -6), (T["eat1"], "s_crunch", -9),
              (T["eat1"] + 0.2, "s_munch", -10), (T["eat2"], "s_crunch", -9), (T["eat2"] + 0.2, "s_munch", -10)]),
    dict(id="y2026", dur=5.0, year="2026",
         ev=[(0.1, "say_2026", "x", -2), (1.75, "b_huh", "b", -4), (4.05, "b_meh", "b", -4)],
         sfx=[(0.0, "s_room", -18), (T["rip"], "s_rip", -9), (T["hiss"], "s_hiss", -6), (T["shake"], "s_rattle", -8),
              (T["drop"] + 0.12, "s_tink", -8), (T["eat"], "s_crunch", -8)]),
    dict(id="y2050", dur=6.0, year="2050",
         ev=[(0.1, "say_2050", "x", -2), (1.5, "b_gasp", "b", -4), (4.1, "b_hey", "b", -3), (4.9, "p_hmph", "p", -5)],
         sfx=[(0.0, "s_room", -18), (T["rip50"], "s_rip", -8), (T["hiss50"], "s_hiss_long", -4), (T["up"] + 0.15, "s_rattle", -8),
              (T["pop"], "s_pop", -10), (T["tongue"], "s_tongue", -8), (T["gulp"], "s_gulp", -8)]),
]


def overlay(im, s, i, n, draw):
    """One big year label on top like a ladder rung: white, the last one red."""
    col = (235, 50, 50) if s["year"] == "2050" else (255, 255, 255)
    pop = min(1.0, i / 5)
    draw.caption(im, s["year"], y=250, size=int(120 * (0.8 + 0.2 * pop)), col=col)

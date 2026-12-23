"""Boxhead Buddy #04 "How parents see it vs how I see it", 3D version: 4 pairs, hard cut from reality to imagination
(structure from the panel reference: caption swap on every cut, quick punch-in cuts in the car chase, the run-at-camera ending).
b_* = Buddy, m_* = Mom (ElevenLabs sound-effects generations, our own prompts). No music."""
G = 9.81
TITLE = "How parents see it vs how I see it"
COVER = (7, 0.5)
P, I = "How parents see it", "How I see it"
T = dict(dig=(0.45, 1.05, 1.65), takeoff=0.72, air=0.46, breach=0.5, hop1=0.35, hop2=1.35, jump_air=0.62)
SHOTS = [
    dict(id="p1", dur=2.0, sub=P, ev=[(0.2, "b_hum", "b", -8), (1.2, "m_aww", "m", -6)],
         sfx=[(0.0, "s_park", -16)] + [(t + 0.05, "s_dig", -8) for t in T["dig"]]),
    dict(id="i1", dur=2.0, sub=I, ev=[(0.9, "b_whoa", "b", -6)],
         sfx=[(0.0, "s_night", -14), (0.0, "s_boom", -6)] + [(t + 0.05, "s_dig2", -10) for t in T["dig"]]),
    dict(id="p2", dur=2.0, sub=P, ev=[(T["takeoff"] - 0.05, "b_hup", "b", -5), (T["takeoff"] + T["air"] + 0.15, "b_yay", "b", -5)],
         sfx=[(0.0, "s_street", -16), (0.1, "s_run", -8), (T["takeoff"], "s_whoosh", -10), (T["takeoff"] + T["air"], "s_land", -4)]),
    dict(id="i2", dur=2.1, sub=I, ev=[(T["breach"] + 0.15, "b_aah", "b", -4)],
         sfx=[(0.0, "s_storm", -10), (T["hop1"], "s_whoosh", -10), (T["breach"], "s_breach", -2), (T["breach"] + 0.45, "s_chomp", 0),
              (T["hop1"] + T["jump_air"], "s_rock", -4), (T["breach"] + 1.1, "s_breach", -6), (T["hop2"] + T["jump_air"], "s_rock", -6)]),
    dict(id="p3", dur=1.9, sub=P, ev=[(0.1, "b_vroom", "b", -6), (0.85, "m_hey", "m", -4)],
         sfx=[(0.0, "s_room", -16), (0.0, "s_toycar", -6)]),
    dict(id="i3a", dur=0.3, sub=I, ev=[], sfx=[(0.0, "s_engine", -2), (0.0, "s_siren", -10)]),
    dict(id="i3b", dur=0.22, sub=I, trans=False, ev=[(0.0, "b_yeehaw", "b", -3)], sfx=[]),
    dict(id="i3c", dur=0.38, sub=I, trans=False, ev=[], sfx=[]),
    dict(id="i3d", dur=0.2, sub=I, trans=False, ev=[], sfx=[(0.0, "s_screech", -8)]),
    dict(id="i3e", dur=0.9, sub=I, trans=False, ev=[], sfx=[]),
    dict(id="p4", dur=1.9, sub=P, ev=[(0.35, "b_rawr", "b", -5), (1.1, "m_laugh", "m", -7)],
         sfx=[(0.0, "s_room", -16), (0.4, "s_toyroar", -14)]),
    dict(id="i4", dur=2.0, sub=I, ev=[(0.3, "b_scream", "b", -4)],
         sfx=[(0.0, "s_forest", -14), (0.0, "s_roar", -2), (0.55, "s_stomp", -4), (1.15, "s_stomp", -4), (1.75, "s_stomp", -4)]),
]
TRANS = ("s_whoosh", -18)


def overlay(im, s, i, n, draw):
    draw.caption(im, s["sub"], y=270, size=70)

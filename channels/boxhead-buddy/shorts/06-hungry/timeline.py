"""Boxhead Buddy #06 "When I'm hungry: Mom vs Dad vs Grandma" (3D). Our own idea on the proven family-comparison format:
one situation, three answers that escalate (one carrot slice -> a sandwich tower -> a table that never stops filling up),
and Grump the frog gets the food every time. b_* Buddy, m_* Mom, d_* Dad, g_* Grandma, p_* Grump; s_* SFX
(ElevenLabs sound-effects generations from our own prompts). No music in the file (the user adds a YouTube sound at upload)."""
G = 9.81
TITLE = "When I'm hungry:"
COVER = (3, 0.2)
CREST = 10.0
T = dict(
    hand=(0.7, 1.3),                      # m1: plate from Mom's hand to Buddy's (start, handoff)
    hop=(0.55, 0.42), lunge=1.05,         # m2: Grump hop (start, airtime), lunge for the carrot
    toss0=0.25, toss_dt=0.16, nlay=14, flight=0.3,   # d1: Dad tosses layers onto the sandwich
    fall=0.75,                            # d2: tower starts to tip
    dishes=(0.25, 0.7, 1.15, 1.6, 2.05), carry=0.32,  # g1: Grandma sets down a dish at each time (+carry)
    cake=0.85,                            # g2: the giant cake starts its swing in
)
LAND = [T["toss0"] + i * T["toss_dt"] + T["flight"] for i in range(T["nlay"])]
SHOTS = [
    dict(id="m1", dur=2.3, sub="Mom:", ev=[(0.12, "b_hungry", "b", -5), (0.6, "m_here", "m", -5), (1.75, "b_aww", "b", -6)],
         sfx=[(0.0, "s_room", -20), (0.02, "s_growl", -6)]),
    dict(id="m2", dur=2.0, sub="Mom:", ev=[(T["lunge"] + 0.2, "b_hey", "b", -4), (1.55, "p_gulp", "p", -7)],
         sfx=[(0.0, "s_room", -20), (T["hop"][0], "s_hop", -12), (T["hop"][0] + T["hop"][1], "s_land", -10), (T["lunge"] + 0.08, "s_chomp", -6)]),
    dict(id="d1", dur=2.6, sub="Dad:", ev=[(0.05, "d_hah", "d", -5), (1.5, "b_whoa", "b", -5)],
         sfx=[(0.0, "s_room", -20), (0.0, "s_fridge", -14)] + [(t, "s_plop", -11 - (i % 3)) for i, t in enumerate(LAND) if t < 2.6]),
    dict(id="d2", dur=2.2, sub="Dad:", ev=[(0.5, "b_uhoh", "b", -5), (0.9, "d_oops", "d", -6), (1.55, "b_giggle", "b", -6)],
         sfx=[(0.0, "s_room", -20), (0.0, "s_wobble", -10), (T["fall"] + 0.3, "s_tumble", -6), (T["fall"] + 0.55, "s_plop", -6)]),
    dict(id="g1", dur=2.6, sub="Grandma:", ev=[(0.15, "g_eat", "g", -5), (1.25, "b_yum", "b", -5)],
         sfx=[(0.0, "s_room", -20)] + [(t + T["carry"], "s_thud", -9) for t in T["dishes"]]),
    dict(id="g2", dur=2.0, sub="Grandma:", ev=[(0.1, "b_burp", "b", -6), (0.5, "b_full", "b", -6), (1.3, "g_more", "g", -5), (1.25, "b_gasp", "b", -8)],
         sfx=[(0.0, "s_room", -20), (T["cake"] + 0.35, "s_bigthud", -4)]),
    dict(id="g3", dur=1.2, sub="Grandma:", ev=[(0.05, "p_ribbit", "p", -9)],
         sfx=[(0.0, "s_room", -20), (0.0, "s_munch", -8), (0.55, "s_growl", -5)]),
]
TRANS = ("s_whoosh", -18)

"""Shot list + sound events for Boxhead Buddy #05 (3D version). Shared by scene3d.py (Blender render, lip sync)
and compose.py (captions, audio mix). Voices: b_* = Buddy, p_* = Grump the frog (ElevenLabs sound-effects generations, our own prompts).
ev = voice lines (t, clip, who, gain_db) -> drive the lip sync; sfx = (t, clip, gain_db)."""

TITLE = "How do you have fun on Christmas?"
G = 9.81

# key times inside each shot (seconds from the shot start)
T = dict(
    s2a_rel=0.86, s2a_fly=0.40,             # Buddy's throw: release, flight time to Pip's face
    s2b_hit=0.62, s2b_fly=0.36,             # Pip's snowball hits Buddy
    s4_nose=0.55, s4_toss=1.05, s4_fly=0.55, s4_jump=1.85,
    s5_lid=0.50, s5_grab=1.30,
)

SHOTS = [
    dict(id="s1", dur=1.7, sub=None,
         ev=[(0.22, "b_yay", "b", -1), (0.80, "p_yeah", "p", -3)],
         sfx=[(0.0, "s_room", -14)]),
    dict(id="s2a", dur=1.75, sub="Snowball fight:",
         ev=[(T["s2a_rel"] + T["s2a_fly"] + 0.03, "p_oof", "p", -2)],
         sfx=[(0.0, "s_wind", -16), (0.08, "s_pack", -12), (T["s2a_rel"] - 0.06, "s_throw", -8), (T["s2a_rel"] + T["s2a_fly"], "s_hit", 0)]),
    dict(id="s2b", dur=1.75, sub="Snowball fight:",
         ev=[(0.0, "b_hehe", "b", -3), (T["s2b_hit"] + 0.02, "b_oof", "b", -3), (1.05, "b_laugh", "b", -2)],
         sfx=[(0.0, "s_wind", -16), (T["s2b_hit"] - T["s2b_fly"] - 0.05, "s_throw", -10), (T["s2b_hit"], "s_hit", 0), (T["s2b_hit"] + 0.25, "s_fall", -6)]),
    dict(id="s3a", dur=1.75, sub="Sledding:",
         ev=[(0.25, "b_wheee", "b", -1), (0.9, "p_woohoo", "p", -4)],
         sfx=[(0.0, "s_sled", -6)]),
    dict(id="s3b", dur=1.65, sub="Sledding:",
         ev=[(0.15, "p_woohoo", "p", -3), (0.75, "b_yippee", "b", -2)],
         sfx=[(0.0, "s_sled", -7)]),
    dict(id="s4", dur=2.75, sub="Building a snowman:",
         ev=[(T["s4_jump"] - 0.05, "b_yay", "b", -1), (T["s4_jump"] + 0.15, "p_yay", "p", -4)],
         sfx=[(0.0, "s_wind", -16), (T["s4_nose"], "s_carrot", -8), (T["s4_toss"] - 0.05, "s_throw", -12),
              (T["s4_toss"] + T["s4_fly"], "s_hat", -2), (T["s4_jump"] + 0.56, "s_land", -4)]),
    dict(id="s5", dur=2.55, sub="Opening presents:",
         ev=[(0.75, "b_wow", "b", -2), (1.5, "b_yippee", "b", -1), (1.85, "p_yay", "p", -5)],
         sfx=[(0.0, "s_room", -14), (T["s5_lid"], "s_lid", -6), (T["s5_lid"] + 0.12, "s_robot", -12)]),
    dict(id="s6", dur=3.0, sub="Scrolling on our phones:",
         ev=[(1.6, "b_hmm", "b", -8)],
         sfx=[(0.0, "s_room", -16), (0.55, "s_tap", -12), (1.05, "s_tap", -14), (1.25, "s_tap", -14), (2.1, "s_tap", -12), (2.55, "s_tap", -14)]),
]
TRANS = ("s_whoosh", -10)   # soft whoosh on every cut into a new activity

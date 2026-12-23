"""Generator for skit.json (Boxhead Buddy #05, How do you have fun on Christmas?).
Adapted from a panel reference (structure and shot rhythm only): a title over the Christmas tree, then one activity per shot with
its name under the title, ending on the deadpan punchline (everyone on their phones). Our own characters (Buddy + his friend Pip),
our own art and sounds, no music. Buddy and Pip cheer in their OWN synth voices (tools/skit/cheer.py) with lip sync: the mouth
opens with the loudness and takes the vowel's shape. Extra shot not in the reference: opening presents.
Physics: Buddy (s=0.85, ~440 px tall ~ 1.1 m) -> ~400 px/m, so gravity ~3900 px/s^2 at that scale (scaled with s elsewhere).
Run: python3 make_skit.py"""
import json, math
from pathlib import Path

TITLE = "How do you have fun on Christmas?"
TR = [["soft_whoosh", -5, -0.12], ["soft_swish", -8, 0.0]]   # between activities
SUBCUT = [["soft_swish", -12, 0.0]]                           # angle change inside one activity
BUD_V, PIP_V = [340, 1.12], [262, 1.03]                       # cheer voice: base pitch, formant shift
PIP = dict(kind="buddy", hood=[66, 140, 226], pants=[64, 64, 84])
G = 3900   # px/s^2 for s = 0.85


def hat(ai, s):   # Santa hat riding on actor ai's cube head
    return dict(kind="santahat", x=14 * s, y=-84 * s, s=1, k=s, attach=[ai, "head"])


def hand_r(x, base, s, ar, hop=0):
    sh = (x + 86 * s, base - 304 * s - hop); L = 0.92 * 190 * s
    return sh[0] + L * math.sin(math.radians(ar)), sh[1] + L * math.cos(math.radians(ar))


def hand_l(x, base, s, al, hop=0):
    sh = (x - 86 * s, base - 304 * s - hop); L = 0.92 * 190 * s
    return sh[0] - L * math.sin(math.radians(al)), sh[1] + L * math.cos(math.radians(al))


def throw(t0, p0, p1, T, g):
    vx = (p1[0] - p0[0]) / T; vy = (p1[1] - p0[1] - 0.5 * g * T * T) / T
    return dict(t0=t0, t1=t0 + T, x0=p0[0], y0=p0[1], vx=vx, vy=vy, g=g)


def path(fn, t0, t1, step=1 / 30):
    """Lin keys following fn(t) -> dict of numbers (sled rides, camera tracking)."""
    out, t = [], t0
    while t < t1 - 1e-6:
        out.append(dict({"t": round(t, 4), "dur": step, "lin": 1}, **fn(min(t1, t + step))))
        t += step
    return out


def cheer_up(t, dur=0.5, hop=60):
    """Arms up + a little hop for a cheer starting at t."""
    return [{"t": t - 0.05, "dur": 0.12, "al": 165, "ar": 165, "expr": "joy", "hop": hop}, {"t": t + 0.18, "dur": 0.16, "hop": 0},
            {"t": t + dur, "dur": 0.2, "al": 150, "ar": 150}]


sc = []
# ---------------- 0) title over the tree
sc.append(dict(dur=1.7, set="xmas_room", tr=[],
  actors=[dict(kind="buddy", x=205, base=1610, s=0.8, expr="happy", al=20, ar=20, keys=cheer_up(0.3, 0.6, 70)),
          dict(PIP, x=870, base=1610, s=0.8, expr="happy", al=20, ar=20, look=[-0.6, 0], keys=cheer_up(0.62, 0.5, 50))],
  items=[dict(kind="gift", x=350, y=1420, s=1, k=0.9, col=[70, 150, 230]), dict(kind="gift", x=640, y=1432, s=1, k=0.8, col=[60, 170, 100], rib=[250, 200, 60]),
         dict(kind="gift", x=500, y=1468, s=1, k=0.7, col=[214, 52, 60], rib=[250, 250, 250]), hat(0, 0.8)],
  cheer=[[0.3, "yay", 0, -3] + BUD_V, [0.62, "yeah", 1, -5] + PIP_V],
  cam=[{"t": 0, "zoom": 1.0, "x": 0.5, "y": 0.55}, {"t": 0.01, "dur": 1.7, "zoom": 1.06, "x": 0.5, "y": 0.55}]))

# ---------------- 1) snowball fight: Buddy packs and throws -> hits Pip in the face
bx, bb, bs = 250, 1650, 0.85; px_, pb, ps = 840, 1560, 0.76
g1 = G * bs / 0.85
rel = hand_r(bx, bb, bs, 125); head_p = (px_ - 6, pb - 428 * ps)
T1 = 0.46; t_rel = 0.78; t_hit = t_rel + T1
sc.append(dict(dur=1.8, set="snowyard", sub="Snowball fight:", tr=TR,
  actors=[dict(kind="buddy", x=bx, base=bb, s=bs, expr="smug", al=35, ar=35, bl=70, br=70, look=[0.4, 0.6],
               keys=[{"t": 0.12, "dur": 0.12, "bl": 40, "br": 40}, {"t": 0.26, "dur": 0.12, "bl": 75, "br": 75},
                     {"t": 0.5, "dur": 0.18, "ar": 175, "br": 0, "al": 60, "bl": 0, "look": [1, -0.2], "expr": "angry"},
                     {"t": t_rel - 0.08, "dur": 0.08, "ar": 125}, {"t": t_rel + 0.05, "dur": 0.25, "ar": 60},
                     {"t": t_hit + 0.05, "expr": "joy"}] + cheer_up(t_hit + 0.08, 0.5, 40)),
          dict(PIP, x=px_, base=pb, s=ps, expr="happy", al=15, ar=15, look=[-1, 0],
               keys=[{"t": t_hit, "expr": "freeze", "jitter": 6, "hop": -10}, {"t": t_hit + 0.08, "dur": 0.1, "hop": 0, "al": 60, "ar": 60},
                     {"t": t_hit + 0.3, "jitter": 0, "expr": "worried"}])],
  items=[dict(kind="snowball", x=8, y=-6, s=1, k=bs, attach=[0, "hand_r"], keys=[{"t": t_rel, "show": 0}]),
         dict(kind="snowball", x=rel[0], y=rel[1], s=1, k=bs, show=0, keys=[{"t": t_rel, "show": 1}, {"t": t_hit, "show": 0}],
              traj=throw(t_rel, rel, head_p, T1, g1)),
         dict(kind="snowsplat", x=0, y=10, s=1, k=ps * 0.8, attach=[1, "head"], show=0, keys=[{"t": t_hit, "show": 1}]),
         dict(kind="snowpoof", x=head_p[0], y=head_p[1], s=1, k=ps, a=0, keys=[{"t": t_hit, "a": 0.01}, {"t": t_hit + 0.01, "dur": 0.4, "a": 0.99, "lin": 1}]),
         dict(kind="snowfall", x=0, y=0, s=1, ph=0, keys=[{"t": 0, "dur": 1.8, "ph": 1.8, "lin": 1}])],
  sfx=[[0.03, "pack", -14], [t_rel - 0.05, "soft_whoosh", -10], [t_hit, "poof", -6]],
  cheer=[[t_hit + 0.05, "oof", 1, -7] + PIP_V, [t_hit + 0.12, "hehe", 0, -5] + BUD_V],
  cam=[{"t": 0, "zoom": 1.04, "x": 0.5, "y": 0.6}, {"t": 0.01, "dur": 1.8, "zoom": 1.1, "x": 0.52, "y": 0.6}]))

# Pip throws back, Buddy ducks, the ball sails over him -> "woohoo"
bx2, bb2, bs2 = 330, 1700, 0.95; px2, pb2, ps2 = 880, 1600, 0.8
rel2 = hand_r(px2, pb2, ps2, -150)   # Pip's right arm swings over (negative = across to the left)
rel2 = (px2 - 40, pb2 - 430 * ps2)
aim = (-120, bb2 - 470 * bs2)        # where Buddy's head was: the ball flies on through, off frame left
T2 = 0.55; t_rel2 = 0.32
sc.append(dict(dur=1.6, set="snowyard", sub="Snowball fight:", sub_size=64, tr=SUBCUT,
  actors=[dict(kind="buddy", x=bx2, base=bb2, s=bs2, expr="shock", al=30, ar=30, look=[1, -0.3],
               keys=[{"t": 0.38, "dur": 0.12, "legs": "kneel", "al": 150, "ar": 150, "bl": 60, "br": 60, "expr": "pain"},
                     {"t": 0.98, "legs": True, "bl": 0, "br": 0}] + cheer_up(1.0, 0.45, 60)),
          dict(PIP, x=px2, base=pb2, s=ps2, expr="angry", al=20, ar=20, look=[-1, 0],
               keys=[{"t": 0.0, "dur": 0.2, "al": 170}, {"t": t_rel2 - 0.05, "dur": 0.1, "al": 70}, {"t": 1.0, "expr": "shock"}]),
          ],
  items=[dict(kind="snowsplat", x=0, y=6, s=1, k=ps2, attach=[1, "head"]),
         dict(kind="snowball", x=-8, y=-6, s=1, k=ps2, attach=[1, "hand_l"], keys=[{"t": t_rel2, "show": 0}]),
         dict(kind="snowball", x=rel2[0], y=rel2[1], s=1, k=0.9, show=0, keys=[{"t": t_rel2, "show": 1}, {"t": t_rel2 + T2, "show": 0}],
              traj=throw(t_rel2, rel2, aim, T2, G * 0.9 / 0.85)),
         dict(kind="snowfall", x=0, y=0, s=1, ph=1.8, keys=[{"t": 0, "dur": 1.6, "ph": 3.4, "lin": 1}])],
  sfx=[[t_rel2 - 0.02, "soft_whoosh", -8]],
  cheer=[[1.0, "woohoo", 0, -3] + BUD_V],
  cam=[{"t": 0, "zoom": 1.12, "x": 0.45, "y": 0.62}, {"t": 0.01, "dur": 1.6, "zoom": 1.18, "x": 0.45, "y": 0.62}]))

# ---------------- 2) sledding: wide shot down the slope, then a tracking punch-in
SL = math.degrees(math.atan(0.42)); SLOPE0 = 760


def sled_scene(dur, x_of_t, s, k, cam_fn=None, sub_tr=TR, cheers=(), ph0=0.0):
    sy = lambda x: SLOPE0 + 0.42 * x
    def st(t):
        x = x_of_t(t)
        return x
    def sled_k(t):
        x = st(t); return {"x": x, "y": sy(x)}
    def rider(dx):   # rider sits on the sled at offset dx (along x), kneeling: ground = base - 80 s on the sled deck
        return lambda t: {"x": st(t) + dx, "base": sy(st(t) + dx) - 40 * k + 80 * s - 8 * k}
    acts = [dict(PIP, x=0, base=0, s=s, legs="kneel", expr="joy", al=150, ar=150, idle=0, keys=path(rider(-85 * k), 0, dur)),
            dict(kind="buddy", x=0, base=0, s=s, legs="kneel", expr="joy", al=165, ar=160, idle=0, keys=path(rider(60 * k), 0, dur))]
    for a in acts:
        a.update({"x": a["keys"][0]["x"], "base": a["keys"][0]["base"]})
    its = [dict(kind="sled", x=st(0), y=sy(st(0)), s=1, k=k, rot=-SL, layer="back", keys=path(sled_k, 0, dur)),
           hat(1, s), dict(kind="snowfall", x=0, y=0, s=1, ph=ph0, keys=[{"t": 0, "dur": dur, "ph": ph0 + dur, "lin": 1}])]
    d = dict(dur=dur, set="snowhill", sub="Sledding:", tr=sub_tr, actors=acts, items=its, cheer=list(cheers),
             sfx=[[0.0, "slide", -8]])
    if cam_fn:
        d["cam"] = [dict({"t": 0}, **cam_fn(0))] + path(cam_fn, 0, dur)
    return d


sc.append(sled_scene(1.7, lambda t: 60 + 220 * t + 120 * t * t, 0.5, 0.62,
                     cam_fn=lambda t: {"zoom": 1.1, "x": 0.5, "y": 0.5}, cheers=[[0.25, "wheee", 1, -3] + BUD_V, [0.55, "woohoo", 0, -7] + PIP_V]))
xo = lambda t: 260 + 420 * t
sc.append(sled_scene(1.6, xo, 0.72, 0.9, sub_tr=SUBCUT, ph0=1.7,
                     cam_fn=lambda t: {"zoom": 1.55, "x": min(0.68, max(0.32, xo(t) / 1080)), "y": min(0.7, max(0.3, (SLOPE0 + 0.42 * xo(t) - 220) / 1920))},
                     cheers=[[0.15, "yippee", 1, -3] + BUD_V, [0.85, "wheee", 0, -7] + PIP_V]))

# ---------------- 3) building a snowman: Pip pushes in the carrot nose, Buddy jumps to put the top hat on, both cheer
snx, sny, snk = 590, 1560, 0.7
bx4, bb4, bs4 = 400, 1665, 0.8; px4, pb4, ps4 = 860, 1640, 0.78
t_jump, TJ = 0.75, 0.42; gj = G * bs4 / 0.85
brim = (snx, sny - (470 + 52) * snk)
sc.append(dict(dur=2.6, set="snowyard", sub="Building a snowman:", tr=TR,
  actors=[dict(kind="buddy", x=bx4, base=bb4, s=bs4, expr="happy", al=25, ar=40, look=[1, -0.6],
               keys=[{"t": t_jump - 0.15, "dur": 0.12, "hop": -14}, {"t": t_jump - 0.02, "dur": 0.16, "ar": 160, "al": 120}]
                    + path(lambda t: {"hop": max(0, gj * TJ / 2 * (t - t_jump) - 0.5 * gj * (t - t_jump) ** 2)}, t_jump, t_jump + TJ)
                    + [{"t": t_jump + TJ + 0.02, "dur": 0.1, "hop": -10, "ar": 60, "al": 40}, {"t": t_jump + TJ + 0.14, "dur": 0.1, "hop": 0}]
                    + cheer_up(1.5, 0.7, 70)),
          dict(PIP, x=px4, base=pb4, s=ps4, expr="happy", al=20, ar=20, look=[-1, -0.6],
               keys=[{"t": 0.1, "dur": 0.2, "al": 95, "look": [-1, -0.4]}, {"t": 0.42, "dur": 0.12, "al": 80}, {"t": 0.62, "dur": 0.2, "al": 25}]
                    + cheer_up(1.75, 0.6, 50))],
  items=[dict(kind="snowman", x=snx, y=sny, s=1, k=snk, nose=0, hat=0, layer="back",
              keys=[{"t": 0.3, "dur": 0.14, "nose": 1}, {"t": t_jump + TJ / 2, "hat": 1}]),
         dict(kind="tophat", x=40, y=10, s=1, k=snk, attach=[0, "hand_r"], keys=[{"t": t_jump + TJ / 2, "show": 0}]),
         hat(0, bs4),
         dict(kind="snowfall", x=0, y=0, s=1, ph=5.0, keys=[{"t": 0, "dur": 2.6, "ph": 7.6, "lin": 1}])],
  sfx=[[0.32, "pack", -14], [t_jump + TJ / 2, "pop", -14], [t_jump + TJ + 0.02, "step", -16]],
  cheer=[[1.5, "yay", 0, -3] + BUD_V, [1.75, "yeah", 1, -6] + PIP_V],
  cam=[{"t": 0, "zoom": 1.08, "x": 0.52, "y": 0.6}, {"t": 0.01, "dur": 2.6, "zoom": 1.14, "x": 0.52, "y": 0.58}]))

# ---------------- 4) EXTRA: opening presents (rip, the lid flies off, a toy robot pops up, "wow" -> "yippee")
gx, gy, gk = 520, 1800, 1.35
t_rip = 0.42; lid_T = 0.5
sc.append(dict(dur=2.5, set="xmas_room", sub="Opening presents:", tr=TR,
  actors=[dict(kind="buddy", x=500, base=1740, s=0.85, legs="kneel", expr="happy", al=40, ar=40, bl=50, br=50, look=[0, 1], idle=0,
               keys=[{"t": 0.15, "dur": 0.1, "al": 30, "ar": 30}, {"t": 0.28, "dur": 0.1, "al": 45, "ar": 45},
                     {"t": t_rip, "dur": 0.1, "al": 110, "ar": 110, "bl": 0, "br": 0},
                     {"t": 0.8, "expr": "shock", "look": [0, 0.6], "al": 60, "ar": 60},
                     {"t": 1.45, "legs": True, "base": 1760, "expr": "joy"}] + cheer_up(1.5, 0.6, 90)),
          dict(PIP, x=900, base=1620, s=0.72, expr="happy", al=15, ar=15, look=[-1, 0.4], keys=[{"t": 0.85, "expr": "shock"}] + cheer_up(1.75, 0.6, 45))],
  items=[dict(kind="robot", x=gx, y=gy - 40, s=1, k=1.1, keys=[{"t": t_rip + 0.15, "dur": 0.35, "y": gy - 150 * gk}, {"t": 1.45, "show": 0}], show=0),
         dict(kind="robot", x=25, y=80, s=1, k=0.9, attach=[0, "hand_r"], show=0, keys=[{"t": 1.45, "show": 1}]),
         dict(kind="gift", x=gx, y=gy, s=1, k=gk, col=[214, 52, 60], rib=[250, 200, 60], lid=0,
              keys=path(lambda t: {"lid": 2000 * (t - t_rip) - 0.5 * 4600 * (t - t_rip) ** 2, "lidx": 1400 * (t - t_rip), "lidr": -700 * (t - t_rip)}, t_rip, t_rip + lid_T)
                   + [{"t": t_rip + lid_T, "lid": -1}]),
         dict(kind="paperbits", x=gx, y=gy - 120 * gk, s=1, k=1.0, a=0, keys=[{"t": t_rip, "a": 0.01}, {"t": t_rip + 0.01, "dur": 0.8, "a": 0.99, "lin": 1}]),
         hat(0, 0.85)],
  sfx=[[t_rip, "rip", -10], [t_rip + 0.2, "pop", -12]],
  cheer=[[0.85, "wow", 0, -4] + BUD_V, [1.5, "yippee", 0, -3] + BUD_V, [1.8, "yay", 1, -7] + PIP_V],
  cam=[{"t": 0, "zoom": 1.1, "x": 0.5, "y": 0.66}, {"t": 0.01, "dur": 2.5, "zoom": 1.16, "x": 0.5, "y": 0.64}]))
sc[-1]["items"][0]["keys"].insert(0, {"t": t_rip + 0.1, "show": 1})

# ---------------- 5) punchline: both on the couch, glued to their phones (quiet, just taps)
TINT = [206, 226, 246]
sit = lambda s: 1080 + 80 * s + 6
acts = [dict(kind="buddy", x=560, base=sit(0.78), s=0.78, legs="kneel", expr="neutral", al=28, ar=28, bl=70, br=70, look=[0.3, 1], idle=0.3, tint=TINT),
        dict(PIP, x=850, base=sit(0.74), s=0.74, legs="kneel", expr="neutral", al=28, ar=28, bl=70, br=70, look=[-0.2, 1], idle=0.3, tint=TINT)]
acts[0]["keys"] = [{"t": 1.2, "dur": 0.08, "br": 80}, {"t": 1.3, "dur": 0.08, "br": 70}, {"t": 2.2, "dur": 0.08, "br": 80}, {"t": 2.3, "dur": 0.08, "br": 70}]
acts[1]["keys"] = [{"t": 0.7, "dur": 0.08, "br": 80}, {"t": 0.8, "dur": 0.08, "br": 70}, {"t": 1.9, "dur": 0.08, "br": 80}, {"t": 2.0, "dur": 0.08, "br": 70}]
sc.append(dict(dur=3.0, set="couch_xmas", sub="Scrolling on our phones:", tr=TR,
  actors=acts,
  items=[dict(kind="phone", x=-10, y=-10, s=1, k=0.78, attach=[0, "hand_r"]), dict(kind="phone", x=-10, y=-10, s=1, k=0.74, attach=[1, "hand_r"]),
         hat(0, 0.78)],
  sfx=[[0.72, "tap", -20], [1.22, "tap", -20], [1.92, "tap", -20], [2.22, "tap", -20]],
  cheer=[[1.4, "hmm", 0, -14] + BUD_V],
  cam=[{"t": 0, "zoom": 1.4, "x": 0.64, "y": 0.43}, {"t": 0.01, "dur": 3.0, "zoom": 1.55, "x": 0.64, "y": 0.43}]))

spec = dict(fps=30, caption=TITLE, caption_y=250, caption_size=62, sub_size=60, music={"on": False}, cover_at=[4, 0.75], scenes=sc)
out = Path(__file__).with_name("skit.json")
out.write_text(json.dumps(spec, indent=1))
print("wrote", out, f"{sum(s['dur'] for s in sc):.1f}s", len(sc), "scenes")

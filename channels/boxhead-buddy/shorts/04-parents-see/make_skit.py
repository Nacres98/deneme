"""Generator for skit.json (Boxhead Buddy #04, How parents see it vs how I see it).
Adapted from a panel reference (structure, shot rhythm, transitions, animation beats only); our own characters (Buddy + Mom),
our own art and sounds, no music. Four pairs, each a hard cut from the ordinary view to Buddy's imagination:
  1) digging in the sandbox -> a dinosaur dig site        2) jumping in a puddle -> a rock in a stormy sea, a whale breaches
  3) a ride-on toy car -> a sports car with police behind (quick punch-in cuts)   4) a toy dinosaur -> running from a T-rex
Run: python3 make_skit.py"""
import json, math
from pathlib import Path

P, I = "How parents see it", "How I see it"
TO_I = [["soft_whoosh", -3, -0.12], ["soft_swish", -6, 0.0]]   # cut into the imagination: noticeable whoosh
TO_P = [["soft_swish", -8, 0.0]]                                # back to reality: light swish
MOM = dict(kind="buddy", hood=[70, 170, 165], pants=[70, 70, 92], hair="bun")


def alt(t0, t1, step, **vals):
    """Alternating keys (vals given as (a, b) pairs), e.g. digging strokes or flailing arms."""
    out, t, i = [], t0, 0
    while t < t1:
        out.append(dict({"t": round(t, 3), "dur": step * 0.9}, **{k: v[i % 2] for k, v in vals.items()}))
        t += step; i += 1
    return out


def push(dur, z0=1.0, z1=1.08, x=0.5, y=0.5):
    return [{"t": 0, "zoom": z0, "x": x, "y": y}, {"t": 0.01, "dur": dur, "zoom": z1, "x": x, "y": y}]


sc = []
# ---------------- 1) sandbox -> dig site
dig = alt(0.1, 2.0, 0.32, ar=(85, 30), look=([0, 1], [0.4, 1]))
sc.append(dict(dur=2.0, set="playground", caption=P, tr=TO_P,
  actors=[dict(MOM, x=780, base=1250, s=1.2, expr="happy", look=[-1, 0.6], al=12, ar=12, keys=[{"t": 1.0, "expr": "content"}]),
          dict(kind="buddy", x=420, base=1560, s=0.85, expr="happy", look=[0, 1], al=25, ar=85, keys=dig)],
  items=[dict(kind="shovel", x=0, y=10, s=1, k=0.85, rot=-30, attach=[1, "hand_r"], keys=alt(0.1, 2.0, 0.32, rot=(-30, 25)))] +
        [dict(kind="sandpuff", x=470, y=1530, s=1, k=0.9, a=0, keys=[{"t": t, "a": 0.01}, {"t": t + 0.01, "dur": 0.3, "a": 0.99, "lin": 1}])
         for t in (0.42, 1.06, 1.7)],
  cam=push(2.0, 1.0, 1.05, 0.5, 0.55), sfx=[[t, "dig", -10] for t in (0.42, 1.06, 1.7)]))
sc.append(dict(dur=2.0, set="digsite", caption=I, tr=TO_I,
  actors=[dict(kind="buddy", x=820, base=1340, s=0.3, expr="happy", look=[-1, 0.5], al=25, ar=85, keys=alt(0.1, 2.0, 0.32, ar=(85, 30)))],
  items=[dict(kind="shovel", x=0, y=4, s=1, k=0.3, rot=-30, attach=[0, "hand_r"], keys=alt(0.1, 2.0, 0.32, rot=(-30, 25)))],
  cam=push(2.0, 1.0, 1.12, 0.5, 0.52), sfx=[[0.0, "impact", -18]] + [[t, "dig", -14] for t in (0.42, 1.06, 1.7)]))

# ---------------- 2) puddle -> stormy sea with a whale
sc.append(dict(dur=2.0, set="sidewalk", caption=P, tr=TO_P,
  actors=[dict(MOM, x=800, base=1420, s=1.2, expr="happy", look=[-1, 0.4], al=10, ar=10,
               keys=[{"t": 0.75, "expr": "shock"}, {"t": 1.15, "expr": "angry", "al": 105, "dur": 0.2}]),
          dict(kind="buddy", x=420, base=1530, s=0.85, expr="happy", look=[0, 0.6], al=20, ar=20,
               keys=[{"t": 0.2, "dur": 0.18, "al": 150, "ar": 150}, {"t": 0.25, "dur": 0.25, "hop": 170},
                     {"t": 0.5, "dur": 0.2, "hop": 0}, {"t": 0.72, "dur": 0.2, "al": 40, "ar": 40}, {"t": 1.2, "look": [1, -0.2]}])],
  items=[dict(kind="splash", x=420, y=1530, s=1, k=0.9, a=0, keys=[{"t": 0.7, "a": 0.01}, {"t": 0.71, "dur": 0.55, "a": 0.99, "lin": 1}])],
  cam=push(2.0, 1.0, 1.05, 0.5, 0.58), sfx=[[0.7, "splash", -6], [1.15, "pop", -18]]))
# whale breach: real projectile (g ~ 2600 px/s^2 at this scale), leaves the water at t=0.30, re-enters at t=1.80
WG, WVY, WVX, WT0 = 2600, -2337, -180, 0.15
wexit = WT0 + 0.149; wback = WT0 + 1.648; wx_back = 900 + WVX * 1.648
sc.append(dict(dur=2.1, set="ocean", caption=I, tr=TO_I,
  actors=[dict(kind="buddy", x=330, base=1185, s=0.42, expr="angry", look=[1, 0], al=70, ar=70,
               keys=[{"t": 0.45, "expr": "shock", "dur": 0.15, "al": 150, "ar": 150, "look": [1, -1]}, {"t": 1.3, "look": [1, 0.3]}])],
  items=[dict(kind="whale", x=900, y=1700, s=1, k=0.8, layer="back", traj=dict(t0=WT0, t1=wback + 0.4, x0=900, y0=1700, vx=WVX, vy=WVY, g=WG, r0=-50, w=55)),
         dict(kind="water", x=0, y=1380, s=1, layer="back"),
         dict(kind="rock", x=330, y=1180, s=1, k=0.9, layer="back"),
         dict(kind="splash", x=900, y=1390, s=1, k=1.0, a=0, keys=[{"t": wexit, "a": 0.01}, {"t": wexit + 0.01, "dur": 0.6, "a": 0.99, "lin": 1}]),
         dict(kind="splash", x=wx_back, y=1390, s=1, k=1.5, a=0, keys=[{"t": wback, "a": 0.01}, {"t": wback + 0.01, "dur": 0.5, "a": 0.99, "lin": 1}])],
  cam=push(2.1, 1.0, 1.06, 0.5, 0.5), sfx=[[0.0, "waves", -12], [wexit, "splash", -8], [wback, "splash", -3], [wback, "thud", -10]]))

# ---------------- 3) toy car -> sports car with police behind (quick punch-in cuts)
sc.append(dict(dur=1.9, set="living", caption=P, tr=TO_P,
  actors=[dict(MOM, x=840, base=1470, s=1.25, expr="happy", look=[-1, 0.5], al=12, ar=12,
               keys=[{"t": 0.7, "expr": "angry", "al": 40, "ar": 40, "dur": 0.2}]),
          dict(kind="buddy", x=250, base=1556, s=0.8, legs=False, expr="happy", look=[1, 0], al=60, ar=60,
               keys=[{"t": 0.01, "dur": 1.9, "x": 470, "lin": 1}])],
  items=[dict(kind="toycar", x=290, y=1600, s=1, k=0.9, keys=[{"t": 0.01, "dur": 1.9, "x": 510, "lin": 1}])],
  emotes=[dict(kind="anger", x=760, y=760, t0=0.8)],
  cam=push(1.9, 1.0, 1.05, 0.5, 0.6), sfx=[[0.05, "toyvroom", -12], [0.8, "pop", -18]]))
CAR_T = 2.0


def car_at(T):
    u = T / CAR_T; k = 0.45 + 0.6 * u; y = 1150 + 520 * u; x = 540 + 30 * math.sin(2.4 * u)
    return dict(x=x, y=y, k=k)


def police_at(T):
    u = T / CAR_T; return dict(x=840 - 80 * u, y=1085 + 260 * u, k=0.28 + 0.3 * u)


def driver(c):
    return dict(x=c["x"] - 40 * c["k"], base=c["y"] - 86 * c["k"], s=0.5 * c["k"])


shots = [(0.30, [1.0, 0.5, 0.56]), (0.22, [1.3, 0.5, 0.64]), (0.38, [1.08, 0.45, 0.58]), (0.20, [1.4, 0.48, 0.6]), (0.90, None)]
T = 0.0
for j, (d_, cam) in enumerate(shots):
    c0, c1 = car_at(T), car_at(T + d_); p0, p1 = police_at(T), police_at(T + d_); b0, b1 = driver(c0), driver(c1)
    lit = [{"t": round(i * 0.125 - (T % 0.125), 3), "lit": int((T + i * 0.125) / 0.125) % 2} for i in range(int(d_ / 0.125) + 2)]
    sc.append(dict(dur=d_, set="city", caption=I, tr=TO_I if j == 0 else [],
      actors=[dict(kind="buddy", x=b0["x"], base=b0["base"], s=b0["s"], legs=False, expr="lucky", look=[0, 0], al=40, ar=40, idle=0,
                   keys=[dict({"t": 0.0, "dur": d_, "lin": 1}, **b1)])],
      items=[dict(kind="police", x=p0["x"], y=p0["y"], s=1, k=p0["k"], lit=0, layer="back", keys=[dict({"t": 0.0, "dur": d_, "lin": 1}, **p1)] + lit),
             dict(kind="sportscar", x=c0["x"], y=c0["y"], s=1, k=c0["k"], keys=[dict({"t": 0.0, "dur": d_, "lin": 1}, **c1)])],
      cam=[{"t": 0, "zoom": cam[0], "x": cam[1], "y": cam[2]}] if cam else push(d_, 1.0, 1.1, 0.5, 0.6),
      sfx=([[0.0, "engine", -6], [0.0, "siren", -20]] if j == 0 else [])))
    T += d_

# ---------------- 4) toy dinosaur -> running from a T-rex
sc.append(dict(dur=1.9, set="living_rug", caption=P, tr=TO_P,
  actors=[dict(MOM, x=760, base=1290, s=1.1, legs=False, expr="content", look=[-1, 0.6], al=15, ar=15),
          dict(kind="buddy", x=390, base=1720, s=0.9, legs=False, expr="angry", look=[1, -0.6], al=30, ar=150,
               keys=alt(0.1, 1.9, 0.28, ar=(165, 140)))],
  items=[dict(kind="toydino", x=10, y=-40, s=1, k=0.9, rot=10, attach=[1, "hand_r"], keys=alt(0.1, 1.9, 0.28, rot=(20, -5)))],
  words=[dict(text="rawr!", x=640, y=1250, s=0.6, t0=0.6, rot=8, col=[255, 255, 255])],
  cam=push(1.9, 1.0, 1.05, 0.5, 0.6), sfx=[[0.6, "pop", -16]]))
flail = alt(0.0, 2.0, 0.14, al=(150, 100), ar=(100, 150))
shake = [{"t": 0, "zoom": 1.04, "x": 0.5, "y": 0.5}] + [{"t": 0.32 + i * 0.05, "dur": 0.05, "zoom": 1.04 + 0.002 * i, "x": 0.5 + (0.006 if i % 2 else -0.006),
                                                         "y": 0.5 + (0.004 if i % 2 else -0.004)} for i in range(10)] + [{"t": 0.85, "dur": 1.1, "zoom": 1.1, "x": 0.5, "y": 0.52}]
sc.append(dict(dur=2.0, set="forest", caption=I, tr=TO_I,
  actors=[dict(kind="buddy", x=540, base=1740, s=0.85, expr="shock", look=[0, 0], al=150, ar=100, run=3.2, idle=0,
               keys=flail + [{"t": 0.01, "dur": 1.95, "s": 1.05, "base": 1880, "lin": 1}])],
  items=[dict(kind="trex", x=560, y=1480, s=1, k=0.95, mouth=0.1, lean=0, layer="back",
              keys=[{"t": 0.25, "dur": 0.25, "mouth": 1.0, "lean": 0.5}, {"t": 1.3, "dur": 0.4, "mouth": 0.4, "lean": 0.8}])],
  cam=shake, sfx=[[0.0, "thud", -6], [0.3, "roar", -3], [0.9, "thud", -8], [1.5, "thud", -8]] + [[0.05 + i * 0.156, "step", -14] for i in range(12)]))

spec = dict(title="How parents see it vs how I see it", series="Buddy's imagination", fps=30, music={"on": False},
            caption_y=270, caption_size=70, cover_at=[7, 0.5], scenes=sc)
Path(__file__).with_name("skit.json").write_text(json.dumps(spec, indent=1))
print(f"{sum(s['dur'] for s in sc):.1f} s, {len(sc)} scenes")

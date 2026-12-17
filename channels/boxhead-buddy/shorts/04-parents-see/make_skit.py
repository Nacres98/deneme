"""Generator for skit.json (Boxhead Buddy #04, How parents see it vs how I see it).
Adapted from a panel reference (structure, shot rhythm, transitions, animation beats only); our own characters (Buddy + Mom),
our own art and sounds, no music. Four pairs, each a hard cut from the ordinary view to Buddy's imagination:
  1) digging in the sandbox -> a dinosaur dig site        2) leaping over a puddle -> leaping over a breaching shark in a stormy sea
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
# Digging that reads: Buddy kneels at the hole, stabs the shovel in, lifts it full of sand, tosses the sand onto a pile beside him.
# The sand clump flies on a real arc (g scaled to Buddy's size) and the pile grows on every landing.
def dig(bx, base, s, cycles, pile, puff_g=3900):
    sh = (bx + 86 * s, base - 304 * s); L = 0.92 * 190 * s
    hand = lambda ar: (sh[0] + L * math.sin(math.radians(ar)), sh[1] + L * math.cos(math.radians(ar)))
    ak, sk, items, sfx = [], [], [], []
    for n, c in enumerate(cycles):
        ak += [{"t": c, "dur": 0.18, "ar": 12, "hop": -12 * s, "look": [0.2, 1]},          # stab into the sand
               {"t": c + 0.22, "dur": 0.16, "ar": 55, "hop": 0},                              # lift it, full
               {"t": c + 0.40, "dur": 0.10, "ar": 95, "look": [1, 0.4]},                     # toss to the side
               {"t": c + 0.52, "dur": 0.12, "ar": 30, "look": [0, 1]}]
        sk += [{"t": c, "dur": 0.18, "rot": -12, "full": 0}, {"t": c + 0.22, "full": 1}, {"t": c + 0.22, "dur": 0.16, "rot": 60},
               {"t": c + 0.40, "dur": 0.10, "rot": 135}, {"t": c + 0.47, "full": 0}, {"t": c + 0.52, "dur": 0.12, "rot": 20}]
        hx, hy = hand(95); r = math.radians(135); x0, y0 = hx + 120 * s * math.sin(r), hy + 120 * s * math.cos(r)
        T = 0.45; g = puff_g * s / 0.85; vx = (pile[0] - x0) / T; vy = (pile[1] - 10 * s - y0 - 0.5 * g * T * T) / T
        t0 = c + 0.47
        items.append(dict(kind="sandclump", x=x0, y=y0, s=1, k=s / 0.85, show=0, keys=[{"t": t0, "show": 1}, {"t": t0 + T, "show": 0}],
                          traj=dict(t0=t0, t1=t0 + T, x0=x0, y0=y0, vx=vx, vy=vy, g=g)))
        sfx += [[c + 0.06, "dig", -10], [t0 + T, "step", -18]]
    pk = [{"t": c + 0.92, "dur": 0.1, "size": (n + 1) / len(cycles)} for n, c in enumerate(cycles)]
    items.insert(0, dict(kind="sandpile", x=pile[0], y=pile[1], s=1, k=s / 0.85, size=0.15, keys=pk))
    return ak, sk, items, sfx


ak, sk, its, fx = dig(420, 1625, 0.85, (0.05, 0.65, 1.25), (850, 1625))
sc.append(dict(dur=2.0, set="playground", caption=P, tr=TO_P,
  actors=[dict(MOM, x=760, base=1250, s=1.2, expr="happy", look=[-1, 0.6], al=12, ar=12, keys=[{"t": 1.0, "expr": "content"}]),
          dict(kind="buddy", x=420, base=1625, s=0.85, legs="kneel", expr="happy", look=[0, 1], al=20, ar=30, idle=0, keys=ak)],
  items=its + [dict(kind="shovel", x=0, y=0, s=1, k=0.85, rot=20, attach=[1, "hand_r"], keys=sk)],
  cam=push(2.0, 1.0, 1.05, 0.5, 0.58), sfx=fx))
ak, sk, its, fx = dig(800, 1374, 0.3, (0.05, 0.65, 1.25), (900, 1352))
sc.append(dict(dur=2.0, set="digsite", caption=I, tr=TO_I,
  actors=[dict(kind="buddy", x=800, base=1374, s=0.3, legs="kneel", expr="happy", look=[0, 1], al=20, ar=30, idle=0, keys=ak)],
  items=its + [dict(kind="shovel", x=0, y=0, s=1, k=0.3, rot=20, attach=[0, "hand_r"], keys=sk)],
  cam=push(2.0, 1.0, 1.12, 0.5, 0.52), sfx=[[0.0, "impact", -18]] + [[t, n, g - 4] for t, n, g in fx]))

# ---------------- 2) leap over a puddle -> leap over a shark
# Puddle: Buddy (s=0.85, ~442 px ~ 1.1 m, so ~400 px/m, g ~ 3900 px/s^2) runs in and long-jumps it: 0.6 s flight, 480 px, apex 176 px.
def leap(t0, T, x0, x1, g, base, step=1 / 30):
    """Lin keys for an actor's ballistic leap: x moves evenly, height follows the parabola for gravity g."""
    vy = g * T / 2; out = []
    n = int(T / step)
    for i in range(1, n + 1):
        u = i * step if i < n else T
        out.append({"t": round(t0 + u - step, 4), "dur": step, "lin": 1, "x": x0 + (x1 - x0) * u / T, "base": base - (vy * u - 0.5 * g * u * u)})
    return out


GP = 3900; TP = 0.6
run_in = [{"t": 0.0, "dur": 0.5, "x": 300, "lin": 1}]
jump = [{"t": 0.5, "run": 0, "step": 0.5, "al": 150, "ar": 150, "expr": "happy"}] + leap(0.5, TP, 300, 780, GP, 1600)
after = [{"t": 1.1, "run": 3, "step": 0, "al": 30, "ar": 30}, {"t": 1.1, "dur": 0.45, "x": 820, "lin": 1}, {"t": 1.55, "run": 0, "al": 140, "ar": 140, "dur": 0.15, "expr": "content"}]
sc.append(dict(dur=2.0, set="sidewalk", caption=P, tr=TO_P,
  actors=[dict(MOM, x=975, base=1320, s=1.08, expr="happy", look=[-1, 0.4], al=10, ar=10,
               keys=[{"t": 0.45, "expr": "worried", "look": [-1, 0.6]}, {"t": 0.75, "expr": "shock", "look": [-0.4, 0.4]}, {"t": 1.25, "expr": "content", "look": [0, 0.6]}]),
          dict(kind="buddy", x=110, base=1600, s=0.85, expr="happy", look=[1, 0], al=30, ar=30, run=3, idle=0, keys=run_in + jump + after)],
  cam=push(2.0, 1.0, 1.04, 0.5, 0.6), sfx=[[0.05 + i * 0.167, "step", -14] for i in range(3)] + [[0.5, "soft_swish", -16], [1.1, "step", -8],
                                                                                              [1.27, "step", -14], [1.43, "step", -14], [1.55, "pop", -18]]))
# Sea: Buddy (s=0.42, ~218 px ~ 1.1 m, ~200 px/m, g ~ 1960 px/s^2) leaps from rock to rock (1.2 s, apex 353 px);
# a shark breaches under him with the SAME gravity (apex 600 px over its start), jaws snapping just below his feet at t=0.95.
GS = 1960
SH_T0, SH_X0, SH_Y0, SH_VX, SH_VY = 0.17, 860, 1600, -410, -1529
sh_exit = SH_T0 + 0.160; sh_back = SH_T0 + 1.40; sh_xback = SH_X0 + SH_VX * 1.40
sc.append(dict(dur=2.1, set="ocean", caption=I, tr=TO_I,
  actors=[dict(kind="buddy", x=230, base=1250, s=0.42, expr="angry", look=[1, 0], al=60, ar=60, idle=0,
               keys=[{"t": 0.3, "dur": 0.1, "al": 150, "ar": 150, "step": 0.5}, {"t": 0.6, "expr": "shock", "look": [0, 1]}] + leap(0.35, 1.2, 230, 850, GS, 1250) +
                    [{"t": 1.55, "step": 0, "al": 40, "ar": 40, "dur": 0.15, "expr": "lucky", "look": [-1, 0.3]}])],
  items=[dict(kind="shark", x=SH_X0, y=SH_Y0, s=1, k=0.6, layer="back", mouth=0.3, keys=[{"t": 0.75, "dur": 0.15, "mouth": 1.0}, {"t": 1.0, "dur": 0.1, "mouth": 0.1}],
              traj=dict(t0=SH_T0, t1=sh_back + 0.4, x0=SH_X0, y0=SH_Y0, vx=SH_VX, vy=SH_VY, g=GS, r0=-40, w=55)),
         dict(kind="water", x=0, y=1380, s=1, layer="back"),
         dict(kind="rock", x=230, y=1245, s=1, k=0.75, layer="back"),
         dict(kind="rock", x=850, y=1245, s=1, k=0.75, layer="back"),
         dict(kind="splash", x=SH_X0 + SH_VX * 0.16, y=1390, s=1, k=1.0, a=0, keys=[{"t": sh_exit, "a": 0.01}, {"t": sh_exit + 0.01, "dur": 0.6, "a": 0.99, "lin": 1}]),
         dict(kind="splash", x=sh_xback, y=1390, s=1, k=1.2, a=0, keys=[{"t": sh_back, "a": 0.01}, {"t": sh_back + 0.01, "dur": 0.5, "a": 0.99, "lin": 1}])],
  words=[dict(text="CHOMP!", x=540, y=860, s=0.7, t0=0.95, t1=1.4, rot=-6)],
  cam=push(2.1, 1.0, 1.06, 0.5, 0.5), sfx=[[0.0, "waves", -12], [0.35, "soft_swish", -12], [sh_exit, "splash", -6], [0.95, "chomp", -8],
                                           [sh_back, "splash", -4], [1.55, "step", -8]]))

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

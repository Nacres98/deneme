"""Generator for skit.json (Boxhead Buddy #03, When I'm Lucky) -- v2, closer to the user's reference.
Four lucky moments, each in three hard-cut shots (wide action -> close-up of the lucky thing -> smug face):
  1) snack machine drops TWO cans   2) bottle flip lands upright on a box   3) paper ball straight into the bin
  4) a note on the street: Buddy picks it up.
Everything thrown follows real ballistics (render "traj": constant gravity, parabola, spin matched to flight time).
Scale: Buddy (s=1.7, ~884 px tall) is ~1 m, so g = 9.8 m/s^2 ~ 8660 px/s^2 in wide shots; close-ups scale g by the zoom.
Run: python3 make_skit.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from PIL import Image
from tools.skit import draw

CAP = "When I'm Lucky"
S, BASE = 1.7, 1760
G = 9.8 * 520 * S                   # px/s^2 in the wide shots
FS = 4.2; FX, FBASE = 520, 560 + 520 * FS
HC = [["soft_swish", -8, 0.0]]       # cut inside a moment: light swish (no music bed, the cuts carry the sound)
NEW = [["soft_whoosh", -4, -0.12], ["soft_swish", -7, 0.0]]   # cut into a new lucky moment


def hand(x, **pose):
    return draw.buddy(Image.new("RGBA", (1080, 1920)), x, BASE, S, **pose)["hand_r"]


def shot(t0, p0, p1, T, g=G):
    """Launch from p0 that reaches p1 after T seconds under gravity g: returns (vx, vy)."""
    return (p1[0] - p0[0]) / T, (p1[1] - p0[1] - 0.5 * g * T * T) / T


def close_traj(land, v_land, Tr, Z, r_land=None, w=None, t1=99):
    """Close-up continuation: the same flight seen Z times bigger, arriving at `land` Tr seconds after the cut."""
    g = G * Z; vx, vy = v_land[0] * Z, v_land[1] * Z
    vy0 = vy - g * Tr; x0 = land[0] - vx * Tr; y0 = land[1] - vy0 * Tr - 0.5 * g * Tr * Tr
    tr = dict(t0=0.0, t1=t1, x0=x0, y0=y0, vx=vx, vy=vy0, g=g)
    if w is not None:
        tr.update(r0=r_land - w * Tr, w=w)
    return tr


def face(expr, look, keys=(), **kw):
    return dict(dict(kind="buddy", x=FX, base=FBASE, s=FS, expr=expr, look=list(look), al=0, ar=0, legs=False, keys=list(keys)), **kw)


def push(dur, z0=1.0, z1=1.07, x=0.5, y=0.45):
    return [{"t": 0, "zoom": z0, "x": x, "y": y}, {"t": 0.01, "dur": dur, "zoom": z1, "x": x, "y": y}]


sc = []
# ---------------- 1) snack machine: pay for one, get two
MX = 800
sc.append(dict(dur=1.4, set="room", tr=HC,
  actors=[dict(kind="buddy", x=330, base=BASE, s=S, expr="happy", look=[1, 0], al=10, ar=20, br=0,
               keys=[{"t": 0.35, "dur": 0.2, "ar": 88}, {"t": 0.75, "dur": 0.2, "ar": 20}, {"t": 0.9, "expr": "neutral", "look": [1, 0.8]}])],
  items=[dict(kind="vending", x=MX, y=BASE, s=1, k=1.0)],
  cam=push(1.4, 1.02, 1.06, 0.55, 0.55), sfx=[[0.55, "pop", -12], [0.75, "rattle", -16]]))
K2 = 2.6; VB = 2140                                  # close-up on the tray: machine bottom below the frame
gx0 = MX - 210 * K2 + 30 * K2; cw = (420 * K2 - 150 * K2) / 4
slot_x = 540 - 210 * K2 + 30 * K2 + cw * 1.5          # machine re-centred on x=540
rh = (580 * K2) / 4; slot_y = VB - 1000 * K2 + 60 * K2 + rh * 3.55
floor_y = VB - 110 * K2 - 60 * (0.9 * K2 / 1.6)   # can (h = 120 k) resting on the tray floor
gC = G * K2 / 1.0 * 0.6                              # machine is ~1.8 m: 555 px/m at k=1 -> g scales with k
can_fall = lambda t0, dx, col: dict(kind="can", x=slot_x, y=slot_y, s=1, k=0.9 * K2 / 1.6, col=col, rot=0, show=0,
                                   keys=[{"t": t0, "show": 1}],
                                   traj=dict(t0=t0, t1=t0 + (2 * (floor_y - slot_y) / gC) ** 0.5, x0=slot_x, y0=slot_y, vx=dx, vy=0, g=gC, r0=0, w=dx * 0.25))
t_a, t_b = 0.15, 0.42
land_a = t_a + (2 * (floor_y - slot_y) / gC) ** 0.5; land_b = t_b + (2 * (floor_y - slot_y) / gC) ** 0.5
sc.append(dict(dur=1.1, set="room", tr=HC,
  items=[dict(kind="vending", x=540, y=VB, s=1, k=K2, taken=0, keys=[{"t": t_a, "taken": 1}]),
         can_fall(t_a, -60, [60, 130, 230]), can_fall(t_b, 80, [60, 130, 230]),
         dict(kind="vending", x=540, y=VB, s=1, k=K2, front=1)],
  words=[dict(text="x2!", x=840, y=1080, t0=land_b, t1=1.1, s=0.9)],
  cam=push(1.1, 1.0, 1.04, 0.5, 0.62), sfx=[[land_a, "clunk", -2], [land_b, "clunk", -2]]))
sc.append(dict(dur=1.3, set="room", tr=HC, actors=[face("lucky", (1, 0))],
  items=[dict(kind="can", x=400, y=1760, s=1, k=2.6, col=[60, 130, 230], rot=8), dict(kind="can", x=640, y=1770, s=1, k=2.6, col=[60, 130, 230], rot=-6)],
  cam=push(1.3)))

# ---------------- 2) bottle flip: one full turn, lands upright on a cardboard box
BX2, BOXX = 300, 800
pose = dict(ar=150, br=0, al=10)
h0 = hand(BX2, **pose); BK = 1.0
rel = (h0[0], h0[1] - 80)                      # bottle centre in the hand at release
box_top = BASE - 230
land = (BOXX, box_top - 115 * BK)
T = 0.72; t_rel = 0.85
vx, vy = shot(0, rel, land, T)
W_ = -360 / T                                  # one full forward flip, upright on landing
sc.append(dict(dur=t_rel + 0.42, set="room", tr=NEW,
  actors=[dict(kind="buddy", x=BX2, base=BASE, s=S, expr="content", look=[1, -0.3], al=10, ar=40, br=60,
               keys=[{"t": t_rel - 0.25, "dur": 0.25, **pose}, {"t": t_rel + 0.15, "expr": "worried", "look": [1, -1]}])],
  items=[dict(kind="crate", x=BOXX, y=BASE, s=1, k=1.0),
         dict(kind="bottle", attach=[0, "hand_r"], x=0, y=-80, s=1, k=BK, rot=0,
              traj=dict(t0=t_rel, t1=t_rel + T, x0=rel[0], y0=rel[1], vx=vx, vy=vy, g=G, r0=0, w=W_))],
  cam=push(t_rel + 0.42, 1.0, 1.05, 0.52, 0.5), sfx=[[t_rel, "soft_swish", -12]]))
Tr = T - 0.42; Z = 2.2
cbox_top = 1500; cland = (540, cbox_top - 115 * BK * Z)
v_land = (vx, vy + G * T)
wob = [{"t": Tr + 0.06 * i, "dur": 0.06, "rot": a} for i, a in enumerate([7, -5, 3, -1.5, 0])]
sc.append(dict(dur=1.15, set="room", tr=HC,
  items=[dict(kind="crate", x=540, y=cbox_top + 230 * Z, s=1, k=Z),
         dict(kind="bottle", x=0, y=0, s=1, k=BK * Z, rot=0, keys=wob,
              traj=close_traj(cland, v_land, Tr, Z, r_land=-360, w=W_, t1=Tr))],
  emotes=[dict(kind="sparkle", x=760, y=820, t0=Tr + 0.3)],
  cam=push(1.15, 1.0, 1.04, 0.5, 0.5), sfx=[[Tr, "step", -2]]))
sc.append(dict(dur=1.3, set="room", tr=HC, actors=[face("shock", (0, 0), keys=[{"t": 0.35, "expr": "lucky", "look": [1, 0]}])],
  cam=[{"t": 0, "zoom": 1.08, "x": 0.5, "y": 0.45}, {"t": 0.35, "zoom": 1.0}, {"t": 0.36, "dur": 0.9, "zoom": 1.06}]))

# ---------------- 3) paper ball: straight into the bin, nothing but bin
BX3, BINX = 250, 880
pose3 = dict(ar=150, br=0, al=10)
h3 = hand(BX3, **pose3); rel3 = (h3[0], h3[1] - 30)
rim = (BINX, BASE - 231)                       # centre of the bin mouth (k=1)
T3 = 0.78; t3 = 0.7
vx3, vy3 = shot(0, rel3, rim, T3)
sc.append(dict(dur=t3 + 0.6, set="room", tr=NEW,
  actors=[dict(kind="buddy", x=BX3, base=BASE, s=S, expr="content", look=[1, 0], al=10, ar=40, br=70,
               keys=[{"t": t3 - 0.22, "dur": 0.22, **pose3}, {"t": t3 + 0.3, "expr": "neutral", "look": [1, 0.3]}])],
  items=[dict(kind="paperball", attach=[0, "hand_r"], x=0, y=-30, s=1, k=1.0, rot=0,
              traj=dict(t0=t3, t1=t3 + T3 + 0.12, x0=rel3[0], y0=rel3[1], vx=vx3, vy=vy3, g=G, r0=0, w=-400)),
         dict(kind="bin", x=BINX, y=BASE, s=1, k=1.0)],
  cam=push(t3 + 0.6, 1.0, 1.04, 0.55, 0.55), sfx=[[t3, "soft_swish", -12]]))
Tr3 = T3 - 0.6; Z3 = 2.4
crim = (540, 1880 - 231 * Z3)
v3 = (vx3, vy3 + G * T3)
sc.append(dict(dur=1.0, set="room", tr=HC,
  items=[dict(kind="paperball", x=0, y=0, s=1, k=Z3, traj=close_traj(crim, v3, Tr3, Z3, r_land=0, w=-400, t1=Tr3 + 0.1)),
         dict(kind="bin", x=540, y=1880, s=1, k=Z3)],
  words=[dict(text="SWISH", x=540, y=820, t0=Tr3 + 0.05, t1=1.0, s=0.8, col=[255, 255, 255])],
  cam=push(1.0, 1.0, 1.04, 0.5, 0.55), sfx=[[Tr3 + 0.05, "step", -10]]))
sc.append(dict(dur=1.3, set="room", tr=HC, actors=[face("lucky", (-1, 0))], cam=push(1.3)))

# ---------------- 4) a note on the street: pick it up
walk = [{"t": 0.0, "dur": 1.0, "x": 520}] + [{"t": 0.13 * i, "dur": 0.065, "hop": 12 if i % 2 else 0} for i in range(8)]
sc.append(dict(dur=1.4, set="outside", tr=NEW,
  actors=[dict(kind="buddy", x=200, base=BASE, s=S, expr="happy", look=[1, 0.3], al=20, ar=20, keys=walk + [{"t": 1.05, "look": [1, 1], "expr": "shock"}])],
  items=[dict(kind="bill", x=790, y=BASE - 12, s=1, k=0.55)],
  emotes=[dict(kind="!", x=620, y=720, t0=1.05)],
  cam=push(1.4, 1.03, 1.08, 0.55, 0.6), sfx=[[0.13 * i, "step", -12] for i in range(0, 8, 2)]))
grab = 0.5
sc.append(dict(dur=1.2, set="outside", tr=HC,
  items=[dict(kind="bill", x=540, y=1560, s=1, k=3.0, keys=[{"t": grab + 0.05, "dur": 0.4, "y": -300}]),
         dict(kind="reach", x=560, y=-200, s=1, k=2.0, keys=[{"t": 0.1, "dur": 0.35, "y": 1500}, {"t": grab + 0.05, "dur": 0.4, "y": -360}])],
  cam=push(1.2, 1.0, 1.04, 0.5, 0.7), sfx=[[grab, "rattle", -12]]))
sc.append(dict(dur=1.7, set="outside", tr=HC, actors=[face("lucky", (1, 0))],
  items=[dict(kind="bill", x=560, y=1760, s=1, k=2.4)],
  emotes=[dict(kind="sparkle", x=860, y=1500, t0=0.3)],
  cam=push(1.7)))

spec = dict(title="When I'm Lucky", series="Buddy vs Grump", fps=30, caption=CAP, caption_y=270, caption_size=74,
            music={"style": "boombap", "bpm": 103, "seed": 11, "db": -12, "on": False}, cover_at=[2, 0.6], scenes=sc)
Path(__file__).with_name("skit.json").write_text(json.dumps(spec, indent=1))
print(round(sum(s["dur"] for s in sc), 1), "s", "bottle v", round(vx), round(vy), "apex y", round(rel[1] - vy * vy / (2 * G)))

"""Generator for skit.json (Boxhead Buddy #02, Chips: 2000 vs 2026 vs 2050).
Structure adapted from a user-supplied reference (year label -> open the same snack -> less inside every era).
Our own characters, our own invented brand (CRUNCHOS), our own gags (air hiss, Grump steals the last crumb).
Run: python3 make_skit.py"""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from PIL import Image
from tools.skit import draw

Y = ["2000", "2026", "2050"]
BX, BASE, S = 420, 1600, 1.9
TABLE = 1360
MOUTH = (BX + 10, BASE - 520 * S + 92 * S + 76 * S)
HOLD = dict(ar=45, br=110)          # bag held in front, right hand
UP = dict(ar=130, br=60)           # bag lifted and flipped


def pts(ar=45, br=110, al=10, bl=0):
    return draw.buddy(Image.new("RGBA", (1080, 1920)), BX, BASE, S, ar=ar, br=br, al=al, bl=bl)


def bag_h(k, puff):
    return 330 * k * (0.88 + 0.12 * min(puff, 1.3))


def B(**k):
    return dict(dict(kind="buddy", x=BX, base=BASE, s=S, expr="happy", al=10, bl=0, look=[0.4, 0.2], jitter=0, **HOLD), **k)


def bag(k, puff, keys, **kw):
    """Bag in Buddy's right hand: centre 70 px above the hand while upright."""
    return dict(dict(kind="bag", attach=[0, "hand_r"], x=0, y=-70 - bag_h(k, puff) / 2 + 40, s=1, k=k, puff=puff, open=0, rot=0, keys=keys), **kw)


def eat_chip(t0, k=1.0, t_bite=None):
    """A chip in Buddy's left hand that rises to his mouth with the arm (offset eases with the pose)."""
    h0 = pts(al=10)["hand_l"]; h1 = pts(al=150, bl=150)["hand_l"]
    dx, dy = MOUTH[0] - h1[0] - 10, MOUTH[1] - h1[1] - 10
    tb = t_bite or t0 + 0.45
    return dict(kind="chip", attach=[0, "hand_l"], x=0, y=-20, s=1, k=k, rot=15, show=0,
                keys=[{"t": t0, "show": 1}, {"t": t0 + 0.05, "dur": 0.35, "x": dx, "y": dy}, {"t": tb, "show": 0}])


sc = []
# 1) 2000: the bag is full -- rip it open and chips fountain out onto the table
k1, p1 = 1.0, 1.0
hr = pts(**HOLD)["hand_r"]; mouth1 = (hr[0], hr[1] - 70 - bag_h(k1, p1) + 40)
chips = []
for i in range(11):
    lx = 560 + (i * 37) % 380; ly = TABLE - 22 - (i % 3) * 14
    up = (mouth1[0] + (i - 5) * 26, mouth1[1] - 220 - (i * 53) % 160)
    chips.append(dict(kind="chip", x=mouth1[0], y=mouth1[1], s=1, k=1.0 + 0.15 * (i % 3), rot=i * 33, show=0, layer=None,
                      keys=[{"t": 1.15, "show": 1}, {"t": 1.15, "dur": 0.3, "x": up[0], "y": up[1], "rot": i * 33 + 120},
                            {"t": 1.48 + 0.03 * i, "dur": 0.4, "x": lx, "y": ly, "rot": i * 33 + 220}]))
sc.append(dict(dur=5.0, set="kitchen", table=TABLE, ticks=[Y, 0], say=[[0.1, "Two thousand."]],
  actors=[B(keys=[{"t": 1.0, "expr": "shock", "look": [0.6, -0.6]},
                  {"t": 1.9, "expr": "happy", "look": [0.6, 0.6]},
                  {"t": 2.5, "dur": 0.4, "al": 150, "bl": 150, "expr": "eat", "look": [0, 0]},
                  {"t": 2.95, "expr": "chomp"}, {"t": 3.1, "expr": "content", "dur": 0.3, "al": 10, "bl": 0},
                  {"t": 3.6, "dur": 0.35, "al": 150, "bl": 150, "expr": "eat"}, {"t": 4.0, "expr": "chomp"},
                  {"t": 4.15, "expr": "content", "dur": 0.3, "al": 10, "bl": 0}])],
  items=[bag(k1, p1, [{"t": 1.0, "open": 1}])] + chips + [eat_chip(2.5, 1.1, 2.95), eat_chip(3.6, 1.1, 4.0)],
  words=[dict(text="RIP!", x=mouth1[0] + 40, y=mouth1[1] - 120, t0=1.0, t1=1.5, s=0.8, rot=8),
         dict(text="CRUNCH!", x=MOUTH[0] + 60, y=MOUTH[1] - 330, t0=2.95, t1=3.5, s=0.85),
         dict(text="CRUNCH!", x=MOUTH[0] + 80, y=MOUTH[1] - 330, t0=4.0, t1=4.6, s=0.85, rot=6)],
  emotes=[dict(kind="!", x=BX - 160, y=560, t0=1.05, t1=1.6), dict(kind="crumbs", x=MOUTH[0], y=MOUTH[1], t0=2.95, t1=3.4),
          dict(kind="crumbs", x=MOUTH[0], y=MOUTH[1], t0=4.0, t1=4.45), dict(kind="sparkle", x=BX + 330, y=620, t0=4.2, t1=5.0)],
  cam=[{"t": 0, "zoom": 1.08, "x": 0.5, "y": 0.55}, {"t": 0.9, "dur": 0.3, "zoom": 1.15, "x": 0.58, "y": 0.45},
       {"t": 1.4, "dur": 0.4, "zoom": 1.05, "x": 0.55, "y": 0.6}, {"t": 2.5, "dur": 0.4, "zoom": 1.2, "x": 0.45, "y": 0.45}],
  sfx=[[0.05, "pop", -8], [1.0, "rip", -2], [1.15, "soft_whoosh", -6], [1.55, "crunch", -10], [1.75, "crunch", -12],
       [2.95, "crunch", -3], [3.1, "munch", -6], [4.0, "crunch", -3], [4.15, "munch", -6], [4.3, "ding", -12]]))

# 2) 2026: same bag, bigger -- it's mostly air; flip and shake, one small chip falls
k2, p2 = 1.15, 1.0
hu = pts(**UP)["hand_r"]
hang = lambda k, puff: bag_h(k, puff) / 2 - 30          # flipped: hand grips the sealed end, mouth hangs below
mouth2 = (hu[0], hu[1] + 2 * hang(1.0, 0.35) + 30)
shake = [{"t": 2.3 + 0.12 * i, "dur": 0.1, "rot": 180 + (14 if i % 2 else -14)} for i in range(6)] + [{"t": 3.05, "dur": 0.1, "rot": 180}]
sc.append(dict(dur=5.0, set="kitchen", table=TABLE, ticks=[Y, 1], tick_col=[255, 200, 40], say=[[0.1, "Twenty twenty-six."]],
  actors=[B(keys=[{"t": 1.15, "expr": "shock"}, {"t": 1.9, "expr": "worried"},
                  {"t": 1.9, "dur": 0.35, **UP, "look": [0.5, 0.6]}, {"t": 2.3, "jitter": 6}, {"t": 3.05, "jitter": 0},
                  {"t": 3.2, "expr": "neutral", "look": [0.6, 1]},
                  {"t": 3.7, "dur": 0.35, "al": 150, "bl": 150, "expr": "eat", "look": [0, 0]}, {"t": 4.1, "expr": "chomp"},
                  {"t": 4.25, "expr": "sad", "dur": 0.3, "al": 10, "bl": 0}])],
  items=[bag(k2, p2, [{"t": 0.9, "open": 1}, {"t": 1.15, "dur": 0.6, "puff": 0.35, "k": 1.0, "y": -70 - bag_h(1.0, 0.35) / 2 + 40},
                      {"t": 1.9, "dur": 0.35, "rot": 180, "y": hang(1.0, 0.35)}] + shake),
         dict(kind="chip", x=mouth2[0], y=mouth2[1], s=1, k=0.9, rot=0, show=0,
              keys=[{"t": 2.95, "show": 1}, {"t": 2.95, "dur": 0.3, "y": TABLE - 18, "x": mouth2[0] - 20, "rot": 200}, {"t": 3.7, "show": 0}]),
         eat_chip(3.7, 0.7, 4.1)],
  words=[dict(text="PFFFT", x=BX + 300, y=760, t0=1.15, t1=1.85, s=0.8, col=[200, 230, 255], rot=6),
         dict(text="crunch", x=MOUTH[0] + 60, y=MOUTH[1] - 320, t0=4.1, t1=4.6, s=0.5)],
  emotes=[dict(kind="?", x=BX - 150, y=540, t0=3.2, t1=3.7), dict(kind="sweat", x=BX - 190, y=680, t0=4.3)],
  cam=[{"t": 0, "zoom": 1.08, "x": 0.5, "y": 0.55}, {"t": 1.1, "dur": 0.3, "zoom": 1.15, "x": 0.58, "y": 0.45},
       {"t": 1.9, "dur": 0.4, "zoom": 1.1, "x": 0.55, "y": 0.5}, {"t": 3.6, "dur": 0.4, "zoom": 1.2, "x": 0.45, "y": 0.45}],
  sfx=[[0.05, "pop", -8], [0.9, "rip", 0], [1.15, "hiss", -4], [2.3, "rattle", -2], [3.2, "pop", -10],
       [4.1, "crunch", -8], [4.35, "wahwah", -8]]))

# 3) 2050: a giant bag -- all air; flip it, one crumb falls, Grump leaps up and eats it
k3, p3 = 1.45, 1.25
k3b = 0.95
mouth3 = (hu[0], hu[1] + 2 * hang(k3b, 0.0) + 30)
catch = (mouth3[0] + 10, mouth3[1] + 150)
FS = 1.5
FB = TABLE - 10                                   # frog sits on the table edge
shake3 = [{"t": 2.6 + 0.11 * i, "dur": 0.09, "rot": 180 + (16 if i % 2 else -16)} for i in range(6)] + [{"t": 3.26, "dur": 0.1, "rot": 180}]
sc.append(dict(dur=6.0, set="kitchen", table=TABLE, ticks=[Y, 2], tick_col=[240, 50, 50], say=[[0.1, "Twenty fifty!"]],
  actors=[B(expr="content", keys=[{"t": 1.2, "expr": "shock"}, {"t": 2.1, "expr": "worried"},
                  {"t": 2.2, "dur": 0.35, **UP, "look": [0.5, 0.6]}, {"t": 2.6, "jitter": 6}, {"t": 3.3, "jitter": 0, "expr": "happy", "look": [0.6, 1]},
                  {"t": 3.55, "expr": "shock", "look": [1, 0.4]}, {"t": 4.2, "expr": "angry", "jitter": 7}, {"t": 5.4, "jitter": 0}]),
          dict(kind="frog", x=1250, base=FB, s=FS, expr="grump", look=[-1, -0.5], mouth=0,
               keys=[{"t": 2.9, "dur": 0.3, "x": 940}, {"t": 3.35, "dur": 0.2, "x": catch[0] + 20, "base": catch[1] + 60 * FS, "mouth": 1.2, "look": [-0.5, -1]},
                     {"t": 3.58, "dur": 0.1, "mouth": 0}, {"t": 3.7, "dur": 0.3, "x": 900, "base": FB},
                     {"t": 4.0, "dur": 0.08, "mouth": 0.8}, {"t": 4.1, "dur": 0.08, "mouth": 0}, {"t": 4.2, "dur": 0.08, "mouth": 0.8},
                     {"t": 4.3, "dur": 0.08, "mouth": 0, "look": [-1, 0]}])],
  items=[bag(k3, p3, [{"t": 1.0, "open": 1}, {"t": 1.2, "dur": 0.9, "puff": 0.0, "k": k3b, "y": -70 - bag_h(k3b, 0) / 2 + 40},
                      {"t": 2.2, "dur": 0.35, "rot": 180, "y": hang(k3b, 0.0)}] + shake3),
         dict(kind="chip", x=mouth3[0], y=mouth3[1], s=1, k=0.42, rot=0, show=0,
              keys=[{"t": 3.25, "show": 1}, {"t": 3.25, "dur": 0.3, "x": catch[0], "y": catch[1], "rot": 160}, {"t": 3.58, "show": 0}])],
  words=[dict(text="PFFFFFFT", x=BX + 280, y=700, t0=1.2, t1=2.2, s=0.9, col=[200, 230, 255], rot=6),
         dict(text="GULP", x=900, y=1060, t0=4.0, t1=4.7, s=0.8, rot=-6, col=[160, 230, 120])],
  emotes=[dict(kind="sparkle", x=BX + 350, y=560, t0=0.2, t1=1.0), dict(kind="!", x=BX - 160, y=540, t0=3.55, t1=4.1),
          dict(kind="anger", x=BX - 170, y=600, t0=4.2)],
  cam=[{"t": 0, "zoom": 1.0, "x": 0.5, "y": 0.5}, {"t": 1.1, "dur": 0.3, "zoom": 1.12, "x": 0.57, "y": 0.45},
       {"t": 2.2, "dur": 0.4, "zoom": 1.08, "x": 0.55, "y": 0.5}, {"t": 3.3, "dur": 0.2, "zoom": 1.2, "x": 0.6, "y": 0.58},
       {"t": 4.2, "dur": 0.3, "zoom": 1.15, "x": 0.52, "y": 0.45}],
  sfx=[[0.05, "pop", -8], [1.0, "rip", -2], [1.2, "hiss", -5], [1.75, "hiss", -8], [2.6, "rattle", -2],
       [3.35, "soft_whoosh", -6], [3.58, "chomp", -2], [4.0, "munch", -4], [4.35, "gulp", -2], [4.3, "impact", -12], [4.7, "wahwah", -4]]))

spec = dict(title="Chips: 2000 vs 2026 vs 2050", series="Buddy vs Grump", fps=30, music={"on": False, "db": -22, "bpm": 116, "seed": 9},
            cover_at=[2, 0.3], transition=[["soft_whoosh", -3, -0.12], ["soft_swish", -6, 0.0], ["impact", -16, 0.02]], scenes=sc)
for s_ in sc:
    for it in s_["items"]:
        it.pop("layer", None)
Path(__file__).with_name("skit.json").write_text(json.dumps(spec, indent=1))
print(round(sum(s["dur"] for s in sc), 1), "s", "mouth2", mouth2, "mouth3", mouth3, "catch", catch)

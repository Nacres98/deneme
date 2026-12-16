"""Generator for skit.json (Boxhead Buddy #01, Ice Cream $1 vs $1M).
Each rung: the announcer says the price -> Buddy tries to eat it -> it goes wrong (funny) -> eating SFX behind.
Run: python3 make_skit.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from PIL import Image
from tools.skit import draw
T = ["$1", "$100", "$1K", "$1M"]
BX, BASE, S = 390, 1600, 1.9
TABLE = 1360
MOUTH = (BX + 10, BASE - 520 * S + 92 * S + 76 * S)


def hand(ar, br=0, al=0, bl=0):
    """Right-hand point for a pose (dry run of the real drawing)."""
    return draw.buddy(Image.new("RGBA", (1080, 1920)), BX, BASE, S, ar=ar, br=br, al=al, bl=bl)["hand_r"]


def to_mouth(ar, br, k, n_left):
    """hdx/hdy (in Buddy units) that put the top remaining scoop of a held cone on the mouth."""
    hx, hy = hand(ar, br); kk = S * k; r = 40 * kk
    top = hy - 50 * kk - 0.65 * r - 1.3 * r * (n_left - 1)
    return (MOUTH[0] - hx) / S, (MOUTH[1] - top) / S


def B(**k): return dict(dict(kind="buddy", x=BX, base=BASE, s=S, expr="happy", al=8, ar=100, br=0, look=[0.3, 0], hdx=0, hdy=0, jitter=0), **k)


sc = []
# 1) $1 -- a lick, the only scoop falls off, sad trombone
dx, dy = to_mouth(150, 150, 0.8, 1)
hx1, hy1 = hand(150, 150)
sc.append(dict(dur=3.6, set="kitchen", table=TABLE, ticks=[T, 0], say=[[0.1, "One dollar."]],
  actors=[B(hold=["cone", {"scoops": [], "k": 0.8}], hold_back=True,
            keys=[{"t": 1.0, "dur": 0.3, "ar": 150, "br": 150, "hdx": dx, "hdy": dy, "expr": "eat"},
                  {"t": 1.55, "expr": "shock", "look": [0.3, 1]},
                  {"t": 2.2, "dur": 0.3, "ar": 70, "br": 0, "hdx": 0, "hdy": 0, "expr": "sad"}])],
  items=[dict(kind="scoop", x=hand(100)[0], y=hand(100)[1] - 50 * S * 0.8 - 22, s=S, k=0.55, flavor="straw",
              keys=[{"t": 1.0, "dur": 0.3, "x": MOUTH[0] + 20, "y": MOUTH[1] - 10}, {"t": 1.5, "dur": 0.4, "y": TABLE - 10, "x": MOUTH[0] + 60},
                    {"t": 1.9, "show": 0}]),
         dict(kind="splat", x=MOUTH[0] + 60, y=TABLE - 10, s=S, k=0.7, flavor="straw", show=0, keys=[{"t": 1.9, "show": 1}])],
  words=[dict(text="PLOP", x=MOUTH[0] + 120, y=TABLE - 120, t0=1.9, t1=2.7, s=0.8, col=[250, 160, 180])],
  emotes=[dict(kind="sweat", x=BX - 200, y=700, t0=2.3)],
  cam=[{"t": 0, "zoom": 1.0}, {"t": 0.9, "dur": 0.4, "zoom": 1.25, "x": 0.42, "y": 0.5}, {"t": 1.6, "dur": 0.3, "zoom": 1.15, "x": 0.45, "y": 0.6}],
  sfx=[[0.05, "pop", -8], [1.15, "slurp", -4], [1.9, "plop", -2], [2.35, "wahwah", -2]]))
# 2) $100 -- one huge chomp, then brain freeze
dx, dy = to_mouth(150, 150, 1.0, 3)
sc.append(dict(dur=3.8, set="kitchen", table=TABLE, ticks=[T, 1], say=[[0.1, "One hundred dollars."]],
  actors=[B(expr="smug", hold=["cone", {"scoops": ["vanilla", "straw", "choc"], "k": 1.0}], hold_back=True,
            keys=[{"t": 1.0, "dur": 0.25, "ar": 150, "br": 150, "hdx": dx, "hdy": dy, "expr": "chomp"},
                  {"t": 1.3, "hold": ["cone", {"scoops": ["vanilla", "straw", "choc"], "k": 1.0, "bite": 1}], "expr": "eat"},
                  {"t": 1.9, "dur": 0.25, "ar": 100, "br": 0, "hdx": 0, "hdy": 0},
                  {"t": 2.1, "expr": "freeze", "tint": [200, 228, 255], "jitter": 7}])],
  emotes=[dict(kind="crumbs", x=MOUTH[0], y=MOUTH[1], t0=1.3, t1=1.8), dict(kind="frost", x=BX, y=640, t0=2.1)],
  words=[dict(text="CHOMP", x=MOUTH[0] + 250, y=620, t0=1.3, t1=1.9, s=0.8), dict(text="BRRR", x=BX + 10, y=420, t0=2.15, s=1.0, col=[150, 210, 255], rot=6)],
  cam=[{"t": 0, "zoom": 1.05, "x": 0.45, "y": 0.5}, {"t": 0.9, "dur": 0.3, "zoom": 1.3, "x": 0.4, "y": 0.45}, {"t": 2.05, "dur": 0.15, "zoom": 1.45, "x": 0.38, "y": 0.42}],
  sfx=[[0.05, "pop", -8], [1.3, "chomp", 0], [1.55, "munch", -4], [2.1, "brrr", 0], [2.2, "impact", -12]]))
# 3) $1K -- golden cone: the bite hits gold (CLANK), hand on mouth
dx, dy = to_mouth(150, 150, 1.1, 3)
sc.append(dict(dur=3.6, set="kitchen", table=TABLE, ticks=[T, 2], say=[[0.1, "One thousand dollars!"]],
  actors=[B(expr="shock", hold=["cone", {"scoops": ["gold", "vanilla", "gold"], "k": 1.1, "gold": True, "cherry": True}], hold_back=True,
            keys=[{"t": 0.9, "expr": "content"},
                  {"t": 1.25, "dur": 0.25, "ar": 150, "br": 150, "hdx": dx, "hdy": dy, "expr": "chomp"},
                  {"t": 1.55, "expr": "pain", "jitter": 5, "dur": 0.2, "ar": 100, "br": 0, "hdx": 0, "hdy": 0, "al": 150, "bl": 150}])],
  emotes=[dict(kind="sparkle", x=BX + 360, y=520, t0=0.2, t1=1.2), dict(kind="clank", x=MOUTH[0], y=MOUTH[1] - 40, t0=1.55, t1=2.0)],
  words=[dict(text="CLANK!", x=BX + 120, y=470, t0=1.55, s=1.1, rot=-10)],
  cam=[{"t": 0, "zoom": 1.0}, {"t": 0.2, "dur": 1.0, "zoom": 1.12, "x": 0.45, "y": 0.5}, {"t": 1.5, "dur": 0.1, "zoom": 1.4, "x": 0.4, "y": 0.45}],
  sfx=[[0.05, "coin", -6], [0.7, "ding", -10], [1.5, "chomp", -4], [1.55, "clank", 0]]))
# 4) $1M -- giant cone drops in, Buddy goes for it, Grump is on top eating it and burps in his face
CX, CY, K, N = 770, 1380, 3.0, 3
r = 40 * K; frog_top = lambda eaten: CY - 50 * K - (N - 1 - eaten) * r * 1.3 - r * 0.9
sc.append(dict(dur=5.0, set="kitchen", table=TABLE, ticks=[T, 3], say=[[0.1, "One... MILLION dollars!"]],
  items=[dict(kind="cone", x=CX, y=CY - 1900, s=1.0, k=K, scoops=["choc", "straw", "vanilla"], bite=0, layer="back",
              keys=[{"t": 0.0, "y": CY - 1900}, {"t": 0.6, "dur": 0.4, "y": CY}, {"t": 2.2, "bite": 1}])],
  actors=[B(x=330, ar=40, al=40, expr="happy", look=[1, -0.5],
            keys=[{"t": 1.0, "expr": "shock", "dur": 0.15, "ar": 160, "al": 160},
                  {"t": 1.5, "expr": "chomp", "dur": 0.3, "x": 420, "ar": 120, "al": 60},
                  {"t": 2.0, "expr": "shock", "dur": 0.2, "x": 360},
                  {"t": 2.9, "expr": "pain", "jitter": 8, "tint": [215, 240, 200]},
                  {"t": 3.6, "expr": "angry", "jitter": 0, "tint": [250, 236, 214], "dur": 0.2, "ar": 20, "al": 20}]),
          dict(kind="frog", x=CX, base=frog_top(0) - 1900, s=2.0, expr="grump", look=[-1, 0.3],
               keys=[{"t": 0.0, "base": frog_top(0) - 1900}, {"t": 0.6, "dur": 0.4, "base": frog_top(0)},
                     {"t": 1.8, "dur": 0.1, "mouth": 1}, {"t": 1.95, "dur": 0.1, "mouth": 0}, {"t": 2.1, "dur": 0.1, "mouth": 1},
                     {"t": 2.2, "dur": 0.25, "mouth": 0, "base": frog_top(1)},
                     {"t": 2.8, "dur": 0.1, "mouth": 1.4, "look": [-1, 0]}, {"t": 3.5, "dur": 0.2, "mouth": 0}])],
  emotes=[dict(kind="!", x=330, y=500, t0=1.0, t1=1.5), dict(kind="crumbs", x=CX, y=frog_top(0) - 60, t0=1.8, t1=2.4),
          dict(kind="anger", x=520, y=580, t0=3.65)],
  words=[dict(text="MUNCH", x=CX - 40, y=430, t0=1.8, t1=2.5, s=0.8, rot=8), dict(text="BUUURP", x=520, y=440, t0=2.85, t1=3.6, s=1.0, col=[160, 230, 120])],
  cam=[{"t": 0, "zoom": 1.0}, {"t": 1.1, "dur": 0.4, "zoom": 1.2, "x": 0.6, "y": 0.42}, {"t": 2.8, "dur": 0.15, "zoom": 1.35, "x": 0.48, "y": 0.4},
       {"t": 3.6, "dur": 0.3, "zoom": 1.15, "x": 0.45, "y": 0.45}],
  sfx=[[0.05, "whoosh", -6], [1.0, "impact", -3], [1.55, "chomp", -6], [1.8, "munch", -2], [2.3, "gulp", -4], [2.85, "burp", 2], [3.65, "impact", -12]]))
spec = dict(title="Ice Cream: $1 vs $1M", series="Buddy vs Grump", fps=30, music={"on": True, "db": -22, "bpm": 118, "seed": 4},
            cover_at=[3, 0.6], scenes=sc)
Path(__file__).with_name("skit.json").write_text(json.dumps(spec, indent=1))
print(round(sum(s["dur"] for s in sc), 1), "s")

"""Generator for skit.json (Boxhead Buddy #01, Ice Cream $1 vs $1M). Run: python3 make_skit.py"""
import json, math
from pathlib import Path
T = ["$1", "$100", "$1K", "$1M"]
BX, BASE, S = 390, 1600, 1.9          # Buddy behind the table (legs hidden)
TABLE = 1360
def hand(ar, x=BX, base=BASE, s=S):
    a = math.radians(ar); sx, sy = x + 86 * s, base - 330 * s + 26 * s
    return sx + math.sin(a) * 190 * s * 0.92, sy + math.cos(a) * 190 * s * 0.92
def B(**k): return dict(dict(kind="buddy", x=BX, base=BASE, s=S, expr="happy", al=8, ar=40, look=[0.3, 0]), **k)
sc = []
# 1) $1: one tiny scoop, it falls off
hx, hy = hand(108)
sc.append(dict(dur=2.6, set="kitchen", table=TABLE, ticks=[T, 0],
  actors=[B(ar=40, hold=["cone", {"scoops": [], "k": 1.0}], keys=[{"t": 0.4, "dur": 0.3, "ar": 108, "expr": "content"},
          {"t": 1.25, "expr": "shock", "look": [0.2, 1]}, {"t": 1.75, "expr": "sad", "dur": 0.2, "ar": 70}])],
  items=[dict(kind="scoop", x=hand(40)[0], y=hand(40)[1] - 70, s=1.0, k=0.6, flavor="straw",
              keys=[{"t": 0.4, "dur": 0.3, "x": hx, "y": hy - 70}, {"t": 1.1, "dur": 0.35, "y": TABLE - 10, "x": hx + 30}, {"t": 1.45, "show": 0}]),
         dict(kind="splat", x=hx + 30, y=TABLE - 10, s=1.0, k=0.6, flavor="straw", show=0, keys=[{"t": 1.45, "show": 1}])],
  emotes=[dict(kind="sweat", x=BX - 200, y=700, t0=1.8)],
  cam=[{"t": 0, "zoom": 1.0}, {"t": 1.2, "dur": 0.5, "zoom": 1.15, "x": 0.45, "y": 0.6}],
  sfx=[[0.05, "pop", -6], [1.42, "plop", -2]], say=[[0.1, "One dollar."]]))
# 2) $100: three scoops, happy lick
sc.append(dict(dur=2.4, set="kitchen", table=TABLE, ticks=[T, 1],
  actors=[B(ar=108, expr="smug", hold=["cone", {"scoops": ["vanilla", "straw", "choc"], "k": 1.0}],
           keys=[{"t": 0.9, "dur": 0.3, "ar": 118, "expr": "eat"}, {"t": 1.5, "dur": 0.25, "ar": 108, "expr": "content"}])],
  emotes=[dict(kind="sparkle", x=BX + 330, y=520, t0=1.6)],
  cam=[{"t": 0, "zoom": 1.1, "x": 0.45, "y": 0.55}, {"t": 0.2, "dur": 2.0, "zoom": 1.2}],
  sfx=[[0.05, "pop", -6], [1.0, "swish", -10], [1.6, "chime", -10]], say=[[0.1, "One hundred dollars."]]))
# 3) $1K: gold cone, cherry, glitter
sc.append(dict(dur=2.4, set="kitchen", table=TABLE, ticks=[T, 2],
  actors=[B(ar=108, expr="shock", hold=["cone", {"scoops": ["gold", "vanilla", "gold"], "k": 1.1, "gold": True, "cherry": True}],
           keys=[{"t": 1.0, "expr": "content"}])],
  emotes=[dict(kind="sparkle", x=BX + 360, y=460, t0=0.2), dict(kind="sparkle", x=BX - 220, y=620, t0=0.6)],
  cam=[{"t": 0, "zoom": 1.0}, {"t": 0.1, "dur": 2.0, "zoom": 1.12, "x": 0.45, "y": 0.5}],
  sfx=[[0.05, "coin", -4], [0.9, "ding", -8]], say=[[0.1, "One thousand dollars!"]]))
# 4) $1M: a giant cone drops in, the frog is already on top eating it
CX, CY, K, N = 770, 1380, 3.0, 3
r = 40 * K; frog_base = CY - 50 * K - (N - 1) * r * 1.3 - r * 0.9
drop = lambda y0, y1: [{"t": 0.0, "y": y0}, {"t": 0.5, "dur": 0.45, "y": y1}]
sc.append(dict(dur=4.4, set="kitchen", table=TABLE, ticks=[T, 3],
  items=[dict(kind="cone", x=CX, y=CY - 1900, s=1.0, k=K, scoops=["choc", "straw", "vanilla"], layer="back", keys=drop(CY - 1900, CY))],
  actors=[B(x=330, ar=60, al=60, expr="happy", look=[1, -0.5],
            keys=[{"t": 1.0, "expr": "shock", "ar": 150, "al": 150, "dur": 0.15}, {"t": 2.9, "expr": "angry", "ar": 30, "al": 30, "dur": 0.2}]),
          dict(kind="frog", x=CX, base=frog_base - 1900, s=2.0, expr="grump", look=[-1, 0.3],
               keys=[{"t": 0.0, "base": frog_base - 1900}, {"t": 0.5, "dur": 0.45, "base": frog_base},
                     {"t": 1.4, "dur": 0.12, "mouth": 1}, {"t": 1.55, "dur": 0.12, "mouth": 0}, {"t": 1.75, "dur": 0.12, "mouth": 1}, {"t": 1.9, "dur": 0.12, "mouth": 0},
                     {"t": 2.3, "dur": 0.1, "mouth": 1.3}, {"t": 2.8, "dur": 0.2, "mouth": 0}])],
  emotes=[dict(kind="!", x=330, y=520, t0=1.0, t1=2.6), dict(kind="anger", x=500, y=600, t0=2.95)],
  cam=[{"t": 0, "zoom": 1.0}, {"t": 1.2, "dur": 0.4, "zoom": 1.25, "x": 0.68, "y": 0.42}, {"t": 2.85, "dur": 0.25, "zoom": 1.1, "x": 0.45, "y": 0.45}],
  sfx=[[0.05, "whoosh", -6], [0.95, "impact", -3], [1.45, "pop", -8], [1.8, "pop", -8], [2.3, "burp", 0], [2.95, "impact", -10]], say=[[0.1, "One... MILLION dollars!"]]))
spec = dict(title="Ice Cream: $1 vs $1M", series="Buddy vs Grump", fps=30, music={"on": True, "db": -21, "bpm": 118, "seed": 4},
            cover_at=[3, 0.45], scenes=sc)
Path(__file__).with_name("skit.json").write_text(json.dumps(spec, indent=1))
print(sum(s["dur"] for s in sc), "s")

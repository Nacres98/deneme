"""Generator for skit.json (Boxhead Buddy #03, When I'm Lucky).
Structure adapted from a user-supplied reference: one caption on top, four lucky moments, each told in three hard-cut
shots (wide action -> close-up of the lucky thing -> smug face close-up), calm lo-fi beat underneath, diegetic SFX only.
Our characters, our own four moments (full chip bag, bonus scoop, paper-ball bank shot, found note + Grump side-eye).
Run: python3 make_skit.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

CAP = "When I'm Lucky"
FS = 4.2                       # face close-up scale
FX, FBASE = 520, 560 + 520 * FS


def face(expr, look, keys=(), **kw):
    """Smug face close-up: Buddy's cube head fills the frame."""
    return dict(dict(kind="buddy", x=FX, base=FBASE, s=FS, expr=expr, look=list(look), al=0, ar=0, legs=False, keys=list(keys)), **kw)


def push(dur, z0=1.0, z1=1.07, x=0.5, y=0.45):
    return [{"t": 0, "zoom": z0, "x": x, "y": y}, {"t": 0.01, "dur": dur, "zoom": z1, "x": x, "y": y}]


HC = []                        # hard cut: no transition sound (the reference cuts on the beat, music carries it)
sc = []

# ---- 1) the chip bag is FULL (callback to "Chips: 2000 vs 2026 vs 2050")
sc.append(dict(dur=1.3, set="kitchen", table=1360, tr=HC,
  actors=[dict(kind="buddy", x=420, base=1600, s=1.9, expr="neutral", look=[0.5, 0.3], al=10, ar=45, br=110,
               keys=[{"t": 0.75, "expr": "shock", "look": [0.8, -0.2]}])],
  items=[dict(kind="bag", attach=[0, "hand_r"], x=0, y=-190, s=1, k=1.0, puff=1.0, open=0, keys=[{"t": 0.5, "open": 1}])],
  cam=push(1.3, 1.05, 1.12, 0.52, 0.5), sfx=[[0.5, "rip", -6]]))
sc.append(dict(dur=0.9, set="kitchen", table=1500, tr=HC,
  items=[dict(kind="bag", x=540, y=1240, s=1, k=2.3, puff=1.1, open=1, full=0, keys=[{"t": 0.05, "dur": 0.35, "full": 15}])],
  emotes=[dict(kind="sparkle", x=820, y=640, t0=0.35, s=1.4)],
  cam=push(0.9, 1.0, 1.06, 0.5, 0.5), sfx=[[0.1, "crunch", -12], [0.3, "crunch", -14]]))
sc.append(dict(dur=1.5, set="kitchen", tr=HC, actors=[face("lucky", (1, 0))], cam=push(1.5)))

# ---- 2) a bonus scoop lands on the cone
sc.append(dict(dur=1.3, set="outside", tr=HC,
  actors=[dict(kind="buddy", x=500, base=1760, s=1.9, expr="happy", look=[0.3, 0], al=8, ar=100, br=0,
               hold=["cone", {"scoops": ["vanilla"], "k": 0.9}],
               keys=[{"t": 0.6, "look": [0.4, -1], "expr": "neutral"}])],
  cam=push(1.3, 1.05, 1.1, 0.5, 0.52), sfx=[[0.2, "step", -10], [0.55, "step", -12]]))
K = 3.8; CY = 1420; r = 40 * K
top_y = CY - 50 * K - 1.3 * r - 0.65 * r + 0.25 * r
sc.append(dict(dur=1.0, set="outside", tr=HC,
  items=[dict(kind="cone", x=540, y=CY, s=1, k=K, scoops=["vanilla"], keys=[{"t": 0.45, "scoops": ["vanilla", "straw"]}]),
         dict(kind="scoop", x=540, y=-150, s=1, k=K, flavor="straw", keys=[{"t": 0.05, "dur": 0.4, "y": top_y}, {"t": 0.45, "show": 0}])],
  words=[dict(text="PLOP", x=830, y=700, t0=0.45, t1=1.0, s=0.7, col=[250, 160, 180])],
  emotes=[dict(kind="sparkle", x=300, y=820, t0=0.5)],
  cam=push(1.0, 1.0, 1.05), sfx=[[0.45, "plop", -4]]))
sc.append(dict(dur=1.4, set="outside", tr=HC, actors=[face("lucky", (-1, 0))], cam=push(1.4)))

# ---- 3) paper ball thrown without looking: rim, then in
sc.append(dict(dur=1.4, set="room", tr=HC,
  actors=[dict(kind="buddy", x=330, base=1760, s=1.9, expr="content", look=[-1, 0], al=8, ar=30, br=60,
               keys=[{"t": 0.25, "dur": 0.15, "ar": 170, "br": 0}, {"t": 0.8, "dur": 0.3, "ar": 30, "br": 60}])],
  items=[dict(kind="bin", x=930, y=1760, s=1, k=0.9),
         dict(kind="paperball", x=520, y=1000, s=1, k=1.0, show=0,
              keys=[{"t": 0.38, "show": 1, "x": 420, "y": 720}, {"t": 0.4, "dur": 0.45, "x": 800, "y": 520, "rot": 300},
                    {"t": 0.85, "dur": 0.4, "x": 1180, "y": 900, "rot": 600}])],
  cam=push(1.4, 1.02, 1.06, 0.5, 0.55), sfx=[[0.38, "soft_swish", -10]]))
sc.append(dict(dur=1.0, set="room", tr=HC,
  items=[dict(kind="bin", x=540, y=1880, s=1, k=2.2),
         dict(kind="paperball", x=-80, y=700, s=1, k=2.2,
              keys=[{"t": 0.0, "dur": 0.3, "x": 690, "y": 1290, "rot": 200}, {"t": 0.3, "dur": 0.15, "x": 610, "y": 1180, "rot": 260},
                    {"t": 0.45, "dur": 0.2, "x": 540, "y": 1370, "rot": 330}, {"t": 0.62, "show": 0}])],
  words=[dict(text="SWISH", x=540, y=900, t0=0.62, t1=1.0, s=0.75, col=[255, 255, 255])],
  cam=push(1.0, 1.0, 1.05, 0.5, 0.55), sfx=[[0.3, "ding", -16], [0.62, "plop", -8]]))
sc.append(dict(dur=1.3, set="room", tr=HC, actors=[face("shock", (0, 0), keys=[{"t": 0.4, "expr": "lucky", "look": [1, 0]}])],
  cam=[{"t": 0, "zoom": 1.08, "x": 0.5, "y": 0.45}, {"t": 0.4, "zoom": 1.0}, {"t": 0.41, "dur": 0.9, "zoom": 1.06}]))

# ---- 4) a note on the street: step on it, whistle... Grump saw
walk = [{"t": 0.0, "dur": 1.1, "x": 620}] + [{"t": 0.14 * i, "dur": 0.07, "hop": 14 if i % 2 else 0} for i in range(9)]
sc.append(dict(dur=1.4, set="outside", tr=HC,
  actors=[dict(kind="buddy", x=230, base=1760, s=1.7, expr="happy", look=[1, 0.3], al=20, ar=20, keys=walk + [{"t": 1.15, "look": [0.6, 1], "expr": "shock"}])],
  items=[dict(kind="bill", x=860, y=1740, s=1, k=0.55)],
  cam=push(1.4, 1.03, 1.08, 0.55, 0.6), sfx=[[0.14 * i, "step", -12] for i in range(0, 8, 2)]))
sc.append(dict(dur=1.1, set="outside", tr=HC,
  items=[dict(kind="bill", x=540, y=1500, s=1, k=3.3),
         dict(kind="shoe", x=520, y=-400, s=1, k=2.6, keys=[{"t": 0.35, "dur": 0.15, "y": 1560}])],
  cam=push(1.1, 1.0, 1.04, 0.5, 0.7), sfx=[[0.5, "step", -2]]))
sc.append(dict(dur=1.9, set="outside", tr=HC,
  actors=[face("whistle", (0.8, -1)),
          dict(kind="frog", x=1400, base=1960, s=3.2, expr="grump", look=[-1, -0.3], keys=[{"t": 0.8, "dur": 0.3, "x": 850}])],
  emotes=[dict(kind="notes", x=880, y=560, t0=0.15, s=1.8), dict(kind="...", x=850, y=1340, t0=1.15, s=1.4)],
  cam=push(1.9, 1.0, 1.05)))

spec = dict(title="When I'm Lucky", series="Buddy vs Grump", fps=30, caption=CAP, caption_y=270, caption_size=74,
            music={"on": True, "style": "boombap", "bpm": 103, "seed": 11, "db": -12}, cover_at=[2, 0.6], scenes=sc)
Path(__file__).with_name("skit.json").write_text(json.dumps(spec, indent=1))
print(round(sum(s["dur"] for s in sc), 1), "s")

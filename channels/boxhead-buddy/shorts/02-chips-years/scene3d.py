"""3D render of Boxhead Buddy #02 (Blender/Cycles). Run with the bpy venv:
  /root/.venvs/bpy/bin/python scene3d.py <y2000|y2026|y2050> [--still 0.5,2] [--pct 50] [--samples 14]
Framing from the panel reference: one static camera at table height, the character big behind a wooden table, grey wall,
blinds, a couch behind. Hands are placed with two-bone IK on the bag / chips; chips and the crumb fall under real gravity."""
import math, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3])); sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
from tools.skit3d import kit as K, sets as Z, shot as H  # noqa: E402
from tools.skit3d.kit import rad, track  # noqa: E402
import timeline as TL  # noqa: E402

T = TL.T; AUD = str(HERE / "audio" / "gen"); SHOT = {s["id"]: s for s in TL.SHOTS}
G = 9.81
TH = 0.62                      # table top (kid-height table, more of Buddy shows, like the reference)
BPOS = (0.0, 0.42)             # Buddy behind the table


def common(sid):
    Z.table_room(TH)
    b = K.Char("buddy")
    cam = K.camera((0.02, -1.55, 1.0), (0.0, 0.4, 0.9), 35)
    return b, cam, SHOT[sid]["ev"]


def puff_mat():
    m = bpy.data.materials.get("puff")
    if m:
        return m
    m = K.mat("puff", (245, 248, 255), 0.9); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
    return m


class Puffs:
    """Air puffing out of the bag mouth: soft blobs drift up, grow and vanish (no gravity: it's air)."""
    def __init__(self, n=8, seed=3, size=0.05):
        rnd = random.Random(seed); self.p = []
        for i in range(n):
            o = K.blob(f"puff{i}", size * rnd.uniform(0.7, 1.3), puff_mat(), noise=0.3, seed=i, sub=2); o.hide_render = True
            self.p.append((o, rnd.uniform(0, 0.6), Vector((rnd.uniform(-0.25, 0.25), rnd.uniform(-0.2, 0.05), rnd.uniform(0.3, 0.6)))))

    def update(self, t, t0, t1, at):
        for o, d, v in self.p:
            u = t - t0 - d * (t1 - t0)
            if u < 0 or u > 0.5 or t > t1 + 0.5:
                o.hide_render = True; continue
            o.hide_render = False; o.location = at + v * u; k = 0.5 + 2.0 * u; o.scale = (k, k, k)


def place(o, loc, rot=(0, 0, 0), scale=None):
    o.location = loc; o.rotation_euler = Euler(tuple(rad(a) for a in rot), "XYZ")
    if scale is not None:
        o.scale = scale


def grip(bag, local):
    bpy.context.view_layer.update(); return bag["root"].matrix_world @ Vector(local)


def mouth_pt(b):
    bpy.context.view_layer.update(); return b.face.matrix_world @ Vector((0, -0.03, -0.075))


def rip_strip(bag, hand_pos, t, t_rip, land_x=0.55):
    """The torn top strip rides in the right hand, then falls on the table on a ballistic arc."""
    top = bag["top"]
    if t < t_rip:
        return
    p0 = hand_pos; v = Vector((0.9, -0.15, 0.9)); u = t - t_rip
    dz = p0.z - (TH + 0.012); ul = (v.z + math.sqrt(v.z * v.z + 2 * G * dz)) / G   # lands here, then friction holds it
    p = H.ballistic(p0, v, min(u, ul), floor=TH + 0.012)
    p.x = min(p.x, land_x)
    top.parent = None; top.location = p; top.rotation_euler = (rad(90), 0, rad(25)) if p.z <= TH + 0.013 else (rad(20 + 300 * u), rad(30), 0)


# ---------------------------------------------------------------- 2000: full bag, a pile of chips, happy munching
def shot_y2000():
    b, cam, ev = common("y2000"); bag = Z.chip_bag("bag")
    rnd = random.Random(4)
    chips = [Z.chip(f"c{i}", seed=i) for i in range(14)]
    emit = []
    for i, c in enumerate(chips):
        emit.append((T["pour"] + 0.035 * i, Vector((rnd.uniform(0.02, 0.32), rnd.uniform(-0.32, -0.08), rnd.uniform(-0.1, 0.25))), rnd.uniform(0, 360)))
    pick = {3: (T["pick1"], T["eat1"]), 8: (T["pick2"], T["eat2"])}
    crumbs = [H.Debris(f"cr{k}", bpy.data.materials["chipm"], n=8, seed=k, size=0.008, spread=0.35, up=(0.1, 0.6), life=0.35) for k in range(2)]
    bk = [(0, dict(x=BPOS[0], y=BPOS[1], expr="happy", look=(-0.5, 0.3), lean=0, nod=6)),
          (0.6, dict(lean=3, nod=8)), (T["rip"] - 0.2, dict(expr="happy", look=(-0.4, 0.2))),
          (T["pour"] + 0.1, dict(expr="shock", look=(0.5, 0.8), lean=8, nod=16)), (T["pour"] + 0.75, dict(expr="happy", look=(0.4, 0.7))),
          (T["pick1"] + 0.2, dict(expr="happy", look=(0, 0.2), nod=6, lean=3)),
          (T["eat1"] - 0.15, dict(expr="eat")), (T["eat1"], dict(expr="chomp")), (T["eat1"] + 0.18, dict(expr="content", nod=-4)),
          (T["pick2"], dict(expr="happy", look=(0.4, 0.6), nod=10)), (T["eat2"] - 0.15, dict(expr="eat", nod=0)), (T["eat2"], dict(expr="chomp")),
          (T["eat2"] + 0.18, dict(expr="content", nod=-6, lean=-3)), (4.6, dict(expr="joy"))]
    def bag_pose(t):
        """bag centre / tilt: held up at the left, tipped over the table to pour, then put back down at the side."""
        k = [(0, dict(p=(-0.24, 0.14, 1.0), r=(0, 0, 8))), (T["rip"], dict(p=(-0.22, 0.12, 1.02), r=(0, 0, 6))),
             (T["pour"] - 0.05, dict(p=(0.11, 0.0, 0.83), r=(0, 112, 0))), (T["pour"] + 0.55, dict(p=(0.13, 0.0, 0.82), r=(0, 122, 0))),
             (T["pour"] + 0.9, dict(p=(-0.42, 0.1, TH + 0.19), r=(0, 0, 10))), (5.0, dict(p=(-0.42, 0.1, TH + 0.19), r=(0, 0, 10)))]
        return track(k, t)
    rest_r = Vector((0.36, 0.05, TH + 0.06))
    def upd(t):
        st = H.apply(b, bk, t, "b", ev, AUD); bp = bag_pose(t)
        place(bag["root"], Vector(bp["p"]), bp["r"])
        bag["mouth"].hide_render = t < T["rip"]
        H.reach(b, "L", grip(bag, (-0.16, 0, -0.06)), roll=-10)
        # right hand: rip the top, rest, pick chips, bring them to the mouth
        hr = None
        if t < T["rip"]:
            u = K._ease((t - (T["rip"] - 0.5)) / 0.4); hr = rest_r.lerp(grip(bag, (0.06, -0.02, 0.21)), u)
        elif t < T["rip"] + 0.25:
            hr = grip(bag, (0.06, -0.02, 0.21)).lerp(Vector((0.42, -0.05, 1.12)), K._ease((t - T["rip"]) / 0.25))
        else:
            hr = Vector((0.42, -0.05, 1.12)).lerp(rest_r, K._ease((t - T["rip"] - 0.25) / 0.35))
        for ci, (tp, te) in pick.items():
            cp = land[ci] if ci in land else rest_r
            if tp - 0.35 <= t < tp:
                hr = hr.lerp(cp + Vector((0, 0, 0.05)), K._ease((t - tp + 0.35) / 0.35))
            elif tp <= t < te:
                hr = (cp + Vector((0, 0, 0.05))).lerp(mouth_pt(b) + Vector((0.03, -0.06, -0.03)), K._ease((t - tp) / (te - tp)))
            elif te <= t < te + 0.4:
                hr = (mouth_pt(b) + Vector((0.03, -0.06, -0.03))).lerp(rest_r, K._ease((t - te) / 0.4))
        H.reach(b, "R", hr, roll=-20, guess=(40, 5, 70))
        top_hand = H.wpos(b.hand["R"]) if t < T["rip"] + 0.02 else None
        if t < T["rip"]:
            bag["top"].parent = bag["root"]; bag["top"].location = (0, 0, bag["h"] / 2 + bag["h"] * 0.03); bag["top"].rotation_euler = (0, 0, 0)
        else:
            if not hasattr(upd, "rip0"):
                upd.rip0 = grip(bag, (0, 0, bag["h"] / 2 + 0.01))
            rip_strip(bag, upd.rip0, t, T["rip"])
        mo = grip(bag, (0, 0, bag["h"] / 2))
        for i, c in enumerate(chips):
            t0, v, spin = emit[i]
            if t < t0:
                c.hide_render = True; continue
            c.hide_render = False
            if i in pick and t >= pick[i][0]:
                c.hide_render = t >= pick[i][1]; c.location = H.wpos(b.hand["R"]) + Vector((0, -0.07, 0.0)); c.rotation_euler = (rad(70), 0, 0); continue
            if i not in launch:
                launch[i] = mo.copy()
            p = H.ballistic(launch[i], v, t - t0, floor=TH + 0.008 + 0.006 * (i % 3))
            c.location = p; on = p.z <= TH + 0.008 + 0.006 * (i % 3) + 1e-4
            c.rotation_euler = (rad(8 * (i % 4)), rad(-6 + 3 * (i % 5)), rad(spin)) if on else (rad(600 * (t - t0)), rad(spin), 0)
            if on and i not in land:
                land[i] = p.copy()
        for k, (ci, (tp, te)) in enumerate(pick.items()):
            crumbs[k].update(t, te, mouth_pt(b) + Vector((0, -0.05, 0)))
    launch, land = {}, {}
    # pre-run the pour so picked chips know where they landed (render frames may start anywhere)
    for i in range(int(T["pick1"] * 30)):
        upd(i / 30)
    return upd


# ---------------------------------------------------------------- 2026: hiss, half the air, two chips
def shot_y2026():
    b, cam, ev = common("y2026"); bag = Z.chip_bag("bag")
    chips = [Z.chip(f"c{i}", r=0.026, seed=i) for i in range(2)]
    drops = [T["drop"], T["drop"] + 0.22]
    bk = [(0, dict(x=BPOS[0], y=BPOS[1], expr="happy", look=(-0.5, 0.3), nod=6)),
          (T["hiss"] + 0.1, dict(expr="shock", look=(-0.6, 0.6), lean=-4)), (T["hiss"] + 0.6, dict(expr="neutral", look=(-0.6, 0.5))),
          (T["shake"], dict(expr="worried", look=(0.2, 0.8), nod=14, lean=6)), (T["pick"], dict(expr="neutral", look=(0.3, 0.7))),
          (T["eat"] - 0.15, dict(expr="eat")), (T["eat"], dict(expr="chomp")), (T["eat"] + 0.18, dict(expr="neutral", nod=0, lean=0, look=(0, 0))),
          (4.0, dict(expr="sad", look=(-0.3, 0.1)))]
    def bag_pose(t):
        k = [(0, dict(p=(-0.24, 0.14, 1.0), r=(0, 0, 8), s=(1, 1, 1))), (T["rip"], dict(p=(-0.22, 0.12, 1.02), r=(0, 0, 6))),
             (T["hiss"], dict(s=(1, 1, 1))), (T["hiss"] + 0.6, dict(s=(0.9, 0.5, 0.86), p=(-0.22, 0.12, 1.02), r=(0, 0, 6), _e="out")),
             (T["shake"] - 0.15, dict(p=(0.19, 0.0, 0.84), r=(0, 126, 0))), (T["drop"] + 0.45, dict(p=(0.19, 0.0, 0.84), r=(0, 126, 0))),
             (T["drop"] + 0.8, dict(p=(-0.42, 0.1, TH + 0.17), r=(0, 0, 10))), (5.0, dict(p=(-0.42, 0.1, TH + 0.17), r=(0, 0, 10)))]
        st = track(k, t); sh = H.osc(t, T["shake"], T["drop"] + 0.4, 7, -10, 10)
        if sh is not None:
            st["r"] = (st["r"][0], st["r"][1] + sh, st["r"][2]); st["p"] = (st["p"][0], st["p"][1], st["p"][2] + 0.01 * sh / 10)
        return st
    rest_r = Vector((0.36, 0.05, TH + 0.06))
    land = {}
    def upd(t):
        H.apply(b, bk, t, "b", ev, AUD); bp = bag_pose(t)
        place(bag["root"], Vector(bp["p"]), bp["r"], bp["s"])
        bag["mouth"].hide_render = t < T["rip"]
        H.reach(b, "L", grip(bag, (-0.16, 0, -0.06)), roll=-10)
        if t < T["rip"]:
            hr = rest_r.lerp(grip(bag, (0.06, -0.02, 0.21)), K._ease((t - (T["rip"] - 0.5)) / 0.4))
        elif t < T["rip"] + 0.25:
            hr = grip(bag, (0.06, -0.02, 0.21)).lerp(Vector((0.42, -0.05, 1.12)), K._ease((t - T["rip"]) / 0.25))
        else:
            hr = Vector((0.42, -0.05, 1.12)).lerp(rest_r, K._ease((t - T["rip"] - 0.25) / 0.35))
        cp = land.get(0, rest_r)
        tp, te = T["pick"], T["eat"]
        if tp - 0.35 <= t < tp:
            hr = hr.lerp(cp + Vector((0, 0, 0.05)), K._ease((t - tp + 0.35) / 0.35))
        elif tp <= t < te:
            hr = (cp + Vector((0, 0, 0.05))).lerp(mouth_pt(b) + Vector((0.03, -0.06, -0.03)), K._ease((t - tp) / (te - tp)))
        elif te <= t < te + 0.4:
            hr = (mouth_pt(b) + Vector((0.03, -0.06, -0.03))).lerp(rest_r, K._ease((t - te) / 0.4))
        H.reach(b, "R", hr, roll=-20, guess=(40, 5, 70))
        if t < T["rip"]:
            bag["top"].parent = bag["root"]; bag["top"].location = (0, 0, bag["h"] / 2 + bag["h"] * 0.03); bag["top"].rotation_euler = (0, 0, 0)
        else:
            if not hasattr(upd, "rip0"):
                upd.rip0 = grip(bag, (0, 0, bag["h"] / 2 + 0.01))
            rip_strip(bag, upd.rip0, t, T["rip"])
        mo = grip(bag, (0, 0, bag["h"] / 2))
        for i, c in enumerate(chips):
            t0 = drops[i]
            if t < t0:
                c.hide_render = True; continue
            c.hide_render = False
            if i == 0 and t >= tp:
                c.hide_render = t >= te; c.location = H.wpos(b.hand["R"]) + Vector((0, -0.07, 0)); c.rotation_euler = (rad(70), 0, 0); continue
            if i not in launch:
                launch[i] = mo.copy()
            p = H.ballistic(launch[i], Vector((0.25 + 0.2 * i, -0.15, 0.0)), t - t0, floor=TH + 0.007); c.location = p
            on = p.z <= TH + 0.0071; c.rotation_euler = (0, 0, rad(40 * i)) if on else (rad(500 * (t - t0)), rad(30), 0)
            if on and i not in land:
                land[i] = p.copy()
    launch = {}
    for i in range(int(T["pick"] * 30)):
        upd(i / 30)
    return upd


# ---------------------------------------------------------------- 2050: a giant bag, a long hiss, one crumb, Grump steals it
def shot_y2050():
    b, cam, ev = common("y2050"); bag = Z.chip_bag("bag", 0.56, 0.24, 0.78)
    g = K.Frog("grump", scarf=False); GP = (0.65, 0.62)
    crumb = Z.chip("crumb", r=0.014, seed=9)
    tongue = K.cyl("tongue", 0.022, 0.018, 1.0, K.mat("tonguem", (235, 110, 130), 0.35, sss=0.1), None, (0, 0, 0), seg=12)
    tip = K.sphere("tonguetip", 0.03, bpy.data.materials["tonguem"], None, (0, 0, 0), sub=2)
    bk = [(0, dict(x=BPOS[0] + 0.12, y=BPOS[1], expr="happy", look=(-0.8, 0.2), nod=0)),
          (T["rip50"] + 0.2, dict(expr="happy")), (T["hiss50"] + 0.3, dict(expr="shock", look=(-0.7, 0.3), lean=-6)),
          (T["up"] - 0.1, dict(expr="worried", lean=0, nod=0)), (T["up"] + 0.3, dict(expr="eat", look=(-0.9, -0.5), nod=-10, turn=-12, lean=-2)),
          (T["catch"] + 0.05, dict(expr="eat", turn=0)), (T["catch"] + 0.15, dict(expr="shock", look=(1, -0.2), turn=18, nod=-8)),
          (T["gulp"] + 0.1, dict(expr="angry", look=(1, 0), turn=30, nod=4, lean=4)), (6.0, dict(expr="angry", turn=32, nod=6))]
    gk = [(0, dict(x=GP[0], y=GP[1], rz=-20, z=-0.8, expr="grump", look=(-0.6, -0.4))),
          (T["pop"], dict(z=-0.8)), (T["pop"] + 0.2, dict(z=0.04, _e="out")),
          (T["tongue"], dict(expr="shock", lean=-6)), (T["catch"] + 0.15, dict(expr="grump", lean=0)),
          (T["gulp"], dict(expr="content")), (T["gulp"] + 0.35, dict(expr="grump", look=(-1, 0), rz=-30))]
    def bag_pose(t):
        k = [(0, dict(p=(-0.34, 0.16, 1.02), r=(0, 0, 6), s=(1, 1, 1))),
             (T["hiss50"], dict(s=(1, 1, 1))), (T["hiss50"] + 1.1, dict(s=(0.86, 0.16, 0.6), _e="out")),
             (T["up"], dict(p=(-0.34, 0.16, 1.02), r=(0, 0, 6))), (T["up"] + 0.4, dict(p=(-0.26, 0.10, 1.30), r=(0, 128, 0))),
             (T["catch"] + 0.2, dict(p=(-0.26, 0.10, 1.30), r=(0, 128, 0))), (T["gulp"] + 0.4, dict(p=(-0.36, 0.2, 0.98), r=(0, 0, 8))),
             (6.0, dict(p=(-0.36, 0.2, 0.98), r=(0, 0, 8)))]
        st = track(k, t); sh = H.osc(t, T["up"] + 0.35, T["crumb"] + 0.05, 8, -6, 6)
        if sh is not None:
            st["r"] = (st["r"][0], st["r"][1] + sh, st["r"][2])
        return st
    def upd(t):
        H.apply(b, bk, t, "b", ev, AUD); H.apply(g, gk, t, "p", ev, AUD); bp = bag_pose(t)
        place(bag["root"], Vector(bp["p"]), bp["r"], bp["s"])
        bag["mouth"].hide_render = t < T["rip50"]
        w = 0.56 * bp["s"][0]
        H.reach(b, "L", grip(bag, (-0.30, 0, -0.12)), roll=-10)
        if t < T["rip50"] + 0.3:
            u = K._ease((t - (T["rip50"] - 0.5)) / 0.4) if t < T["rip50"] else 1.0
            hr = grip(bag, (0.30, 0, -0.12)).lerp(grip(bag, (0.12, -0.04, 0.42)), u)
            if t >= T["rip50"]:
                hr = grip(bag, (0.12, -0.04, 0.42)).lerp(grip(bag, (0.30, 0, -0.12)), K._ease((t - T["rip50"]) / 0.3))
        else:
            hr = grip(bag, (0.30, 0, -0.12))
        H.reach(b, "R", hr, roll=10, guess=(60, 10, 40))
        if t < T["rip50"]:
            bag["top"].parent = bag["root"]; bag["top"].location = (0, 0, bag["h"] / 2 + bag["h"] * 0.03); bag["top"].rotation_euler = (0, 0, 0)
        else:
            if not hasattr(upd, "rip0"):
                upd.rip0 = grip(bag, (0, 0, bag["h"] / 2 + 0.01))
            rip_strip(bag, upd.rip0, t, T["rip50"])
        mo = grip(bag, (0, 0, bag["h"] / 2 * bp["s"][2]))
        # the crumb: falls from the bag towards Buddy's open mouth, Grump's tongue grabs it mid-air
        bpy.context.view_layer.update()
        gm = g.face_img and H.wpos(g.neck) + Vector((math.sin(rad(-20)) * 0.25, -math.cos(rad(-20)) * 0.25, 0.10))
        if not hasattr(upd, "c0") and t >= T["crumb"]:
            upd.c0 = grip(bag, (0, 0, bag["h"] / 2))
        if t < T["crumb"]:
            crumb.hide_render = True
        elif t < T["catch"]:
            crumb.hide_render = False; crumb.location = H.ballistic(upd.c0, (0, 0, 0), t - T["crumb"]); crumb.rotation_euler = (rad(900 * t), 0, 0)
        else:
            if not hasattr(upd, "cc"):
                upd.cc = H.ballistic(upd.c0, (0, 0, 0), T["catch"] - T["crumb"])
            u = min(1, (t - T["catch"]) / 0.18); crumb.location = upd.cc.lerp(gm, K._ease(u)); crumb.hide_render = t > T["catch"] + 0.18
        # tongue: out from Grump's mouth to the crumb, then back
        if T["tongue"] <= t < T["catch"] + 0.18:
            tgt = H.ballistic(upd.c0, (0, 0, 0), min(t, T["catch"]) - T["crumb"]) if hasattr(upd, "c0") else gm
            if t < T["catch"]:
                end = gm.lerp(tgt, K._ease((t - T["tongue"]) / (T["catch"] - T["tongue"])))
            else:
                end = crumb.location.copy()
            d = end - gm; L = max(0.01, d.length)
            tongue.hide_render = False; tip.hide_render = False
            tongue.location = gm; tongue.rotation_euler = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler(); tongue.scale = (1, 1, L)
            tip.location = end
        else:
            tongue.hide_render = True; tip.hide_render = True
        # gulp squash
        u = t - T["gulp"]
        k = 1 + 0.12 * math.sin(math.pi * u / 0.25) if 0 <= u <= 0.25 else 1.0
        g.spine.scale = (k, k, 2 - k)
    return upd


H.run({"y2000": shot_y2000, "y2026": shot_y2026, "y2050": shot_y2050}, TL, HERE)

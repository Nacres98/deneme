"""3D render of Boxhead Buddy #05 (Blender/Cycles). Run with the bpy venv:
  /root/.venvs/bpy/bin/python scene3d.py <shot_id> [--still 0.2,0.8] [--pct 50] [--samples 14]
Frames go to build/frames/<shot>/f0000.png. Physics: real gravity (characters ~1.3 m tall), ballistic snowballs / hat / lid / jumps."""
import math, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3])); sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from tools.skit3d import kit as K, sets as Z, lipsync  # noqa: E402
from tools.skit3d.kit import rad, track  # noqa: E402
import timeline as TL  # noqa: E402

G = TL.G; T = TL.T
AUD = str(HERE / "audio" / "gen")
SHOT = {s["id"]: s for s in TL.SHOTS}


def rz_to(src, dst):
    return math.degrees(math.atan2(dst[0] - src[0], -(dst[1] - src[1])))


def hide(o, flag):
    o.hide_render = flag
    for c in o.children_recursive:
        c.hide_render = flag


def wpos(o):
    bpy.context.view_layer.update(); return Vector(o.matrix_world.translation)


def chars():
    b = K.Char("buddy", hat="santa"); p = K.Frog("grump")   # Buddy + Grump the frog (our own sidekick)
    return b, p


def apply(c, keys, t, who, ev, extra=None):
    st = track(keys, t)
    if extra:
        st.update(extra(t, st) or {})
    m = lipsync.mouth(ev, who, t, AUD)
    if m is not None:
        st["mouth"] = m
    c.pose(st, t)
    return st


def osc(t, t0, t1, f, a, b):
    """Alternate between a and b at f Hz inside [t0, t1] (smooth), else None."""
    if not (t0 <= t <= t1):
        return None
    u = 0.5 - 0.5 * math.cos(2 * math.pi * f * (t - t0))
    return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u


class Burst:
    """Snow burst at an impact: lumps fly out on ballistic paths and shrink."""
    def __init__(self, name, n=14, seed=1, size=0.035):
        rnd = random.Random(seed); self.o = []
        for i in range(n):
            ob = K.blob(f"{name}{i}", size * rnd.uniform(0.6, 1.3), bpy.data.materials.get("snow") or K.mat_snow(), noise=0.3, seed=i, sub=1)
            ob.hide_render = True
            self.o.append((ob, Vector((rnd.uniform(-1.3, 1.3), rnd.uniform(-1.3, 1.3), rnd.uniform(0.2, 2.0)))))
        self.t0 = None

    def update(self, t, t0, at):
        for ob, v in self.o:
            u = t - t0
            if u < 0 or u > 0.55:
                ob.hide_render = True; continue
            ob.hide_render = False
            ob.location = at + v * u + Vector((0, 0, -0.5 * G * u * u))
            k = max(0.05, 1 - u / 0.55); ob.scale = (k, k, k)


class Flakes:
    def __init__(self, n=110, seed=3):
        rnd = random.Random(seed); M = K.mat("flake", (255, 255, 255), 0.5, emit=0.5); self.f = []
        for i in range(n):
            o = K.sphere(f"fl{i}", rnd.uniform(0.007, 0.014), M, None, (0, 0, 0), sub=1)
            self.f.append((o, rnd.uniform(-1.6, 1.6), rnd.uniform(0.6, 3.5), rnd.uniform(0, 2.6), rnd.uniform(0.3, 0.6), rnd.uniform(0, 6.3)))

    def update(self, t, cam):
        """Flakes live in a box in front of the camera (camera space: x right, depth, height)."""
        m = cam.matrix_world; right = Vector(m.col[0][:3]); fwd = -Vector(m.col[2][:3])
        for o, x, dep, z, v, ph in self.f:
            zz = (z - v * t) % 2.6 - 1.3
            o.location = m.translation + right * (x + 0.06 * math.sin(1.4 * t + ph)) + fwd * dep + Vector((0, 0, zz))


# ---------------------------------------------------------------- shots
def shot_s1():
    Z.living_room(); b, p = chars(); ev = SHOT["s1"]["ev"]
    cam = K.camera((-0.25, -2.55, 1.05), (-0.25, 1.2, 0.95), 30)
    bpos, ppos = (-0.82, 0.8), (0.36, 0.95)
    bk = [(0, dict(x=bpos[0], y=bpos[1], rz=18, expr="happy", look=(0.3, 0), aL=(0, 10, 15), aR=(0, 10, 15), lL=(0, 0), lR=(0, 0))),
          (0.12, dict(lL=(30, 55), lR=(30, 55), aL=(10, 40, 40), aR=(10, 40, 40), expr="joy")),
          (0.22, dict(lL=(0, 0), lR=(0, 0), aL=(15, 158, 20), aR=(15, 158, 20), _e="out")),
          (1.35, dict(aL=(15, 150, 25), aR=(15, 150, 25))), (1.7, dict(aL=(5, 30, 30), aR=(5, 30, 30), expr="happy"))]
    pk = [(0, dict(x=ppos[0], y=ppos[1], rz=-24, expr="happy", look=(-0.5, 0), aL=(0, 10, 10), aR=(0, 10, 10))),
          (0.5, dict(aL=(70, -25, 35), aR=(70, -25, 35), expr="joy")), (1.5, dict(aL=(70, -25, 35), aR=(70, -25, 35))),
          (1.7, dict(aL=(10, 10, 20), aR=(10, 10, 20)))]
    hop = lambda t: 0.16 * max(0, math.sin(math.pi * min(1, max(0, (t - 0.22) / 0.36))))   # 0.36 s airborne ~ 0.16 m
    def upd(t):
        apply(b, bk, t, "b", ev, lambda t, st: dict(z=hop(t), aL=osc(t, 0.4, 1.3, 2.6, (15, 158, 20), (15, 138, 35)) or st["aL"],
                                                     aR=osc(t, 0.4, 1.3, 2.6, (15, 138, 35), (15, 158, 20)) or st["aR"]))
        apply(p, pk, t, "p", ev, lambda t, st: dict(aL=osc(t, 0.6, 1.5, 4.5, (70, -25, 35), (70, -5, 35)) or st["aL"],
                                                    aR=osc(t, 0.6, 1.5, 4.5, (70, -25, 35), (70, -5, 35)) or st["aR"],
                                                    z=0.05 * max(0, math.sin(math.pi * min(1, max(0, (t - 0.8) / 0.2))))))
        cam.location = Vector((-0.23, -2.45, 1.02)).lerp(Vector((-0.23, -2.2, 1.0)), K._ease(t / 1.7)); K.look_at(cam, (-0.23, 1.2, 0.95))
    return upd


def shot_s2a():
    Z.backyard(); b, p = chars(); ev = SHOT["s2a"]["ev"]; fl = Flakes()
    cam = K.camera((-0.2, -3.45, 1.1), (0.2, 0.6, 0.8), 32)
    bpos, ppos = (0.7, 0.85), (-0.5, -0.95)
    brz, prz = rz_to(bpos, ppos), rz_to(ppos, bpos)
    K.blob("packpile", 0.45, bpy.data.materials["snow"], loc=(1.15, 1.2, 0.0), scale=(1.3, 1.0, 0.45), noise=0.2, seed=5)
    ball = Z.snowball("ball", 0.065); ball.parent = b.hand["R"]; ball.location = (0, -0.02, -0.07)
    fly = Z.snowball("ballfly", 0.065); fly.hide_render = True
    burst = Burst("bu", seed=2)
    tr, tf = T["s2a_rel"], T["s2a_fly"]
    bk = [(0, dict(x=bpos[0], y=bpos[1], rz=brz + 15, lean=38, nod=15, lL=(70, 115), lR=(70, 115), aL=(70, -30, 55), aR=(70, -30, 55), expr="smug", look=(0, 0.8))),
          (0.5, dict(rz=brz + 15, lean=38, lL=(70, 115), lR=(70, 115), aL=(70, -30, 55), aR=(70, -30, 55))),
          (0.7, dict(rz=brz, lean=-8, nod=-5, twist=-35, lL=(5, 10), lR=(0, 0), aR=(165, 18, 75), aL=(80, 15, 10), expr="angry", look=(0.2, -0.1))),
          (tr, dict(twist=-10, aR=(140, 12, 20), _e="in")),
          (tr + 0.12, dict(twist=30, lean=18, aR=(55, 0, 10), aL=(20, 25, 10), lR=(28, 12), _e="out")),
          (tr + 0.4, dict(twist=10, lean=5, aR=(15, -10, 15), aL=(5, 15, 10), lR=(0, 0), expr="smug")),
          (tr + tf + 0.1, dict(expr="joy", aR=(95, 0, 0))), (1.75, dict(aR=(90, -5, 5), lean=-6))]
    pk = [(0, dict(x=ppos[0], y=ppos[1], rz=prz, expr="happy", aL=(0, 10, 15), aR=(0, 10, 15), nod=-4)),
          (tr + tf - 0.01, dict(nod=-4, lean=0, aL=(0, 10, 15), aR=(0, 10, 15), y=ppos[1])),
          (tr + tf + 0.1, dict(nod=-22, tilt=12, lean=-14, aL=(30, 70, 30), aR=(30, 70, 30), y=ppos[1] - 0.12, expr="pain", _e="out")),
          (1.75, dict(nod=-8, tilt=6, lean=-6, aL=(20, 45, 30), aR=(20, 45, 30)))]
    pack = lambda t, st: dict(aL=osc(t, 0.05, 0.5, 4.5, (70, -30, 55), (62, -38, 70)) or st["aL"], aR=osc(t, 0.05, 0.5, 4.5, (70, -30, 55), (62, -38, 70)) or st["aR"])
    # flight: release point from the posed hand, target = Pip's face
    upd_pose = lambda t: (apply(b, bk, t, "b", ev, pack), apply(p, pk, t, "p", ev))
    upd_pose(tr); p0 = wpos(ball)
    upd_pose(tr + tf); face = wpos(p.head) + Vector((math.sin(rad(prz)), -math.cos(rad(prz)), 0)) * 0.24 + Vector((0, 0, 0.05))
    v = (face - p0) / tf; v.z += 0.5 * G * tf
    def upd(t):
        upd_pose(t)
        ball.hide_render = t >= tr
        u = t - tr
        fly.hide_render = not (0 <= u < tf)
        if 0 <= u < tf:
            fly.location = p0 + v * u + Vector((0, 0, -0.5 * G * u * u))
        burst.update(t, tr + tf, face); fl.update(t, cam)
    return upd


def shot_s2b():
    Z.backyard(); b, p = chars(); ev = SHOT["s2b"]["ev"]; fl = Flakes(seed=5)
    cam = K.camera((-1.0, -0.95, 0.62), (0.45, 1.05, 0.78), 33)
    p.root.location = (-3, -5, 0)   # Pip is off camera (the thrower)
    bpos = (0.45, 1.05); brz = rz_to(bpos, (-0.5, -0.95))
    K.blob("fallpile", 0.55, bpy.data.materials["snow"], loc=(0.62, 1.75, 0.0), scale=(1.4, 1.1, 0.6), noise=0.2, seed=9)
    splat = K.blob("splat", 0.12, bpy.data.materials["snow"], b.neck, (0.02, -0.225, 0.24), scale=(1.1, 0.35, 0.95), noise=0.35, seed=4)
    fly = Z.snowball("ballfly2", 0.065); burst = Burst("bu2", seed=3)
    th, tf = T["s2b_hit"], T["s2b_fly"]
    sit = (-0.5 + 0.105 + 0.05)
    bk = [(0, dict(x=bpos[0], y=bpos[1], rz=brz, expr="joy", lean=-8, aL=(45, -25, 95), aR=(45, -25, 95), lL=(0, 0), lR=(0, 0), look=(-0.4, 0))),
          (th - 0.01, dict(x=bpos[0], y=bpos[1], z=0.0, lean=-8, nod=0, aL=(45, -25, 95), aR=(45, -25, 95), lL=(0, 0), lR=(0, 0))),
          (th + 0.08, dict(nod=-25, lean=-20, aL=(40, 80, 40), aR=(40, 80, 40), expr="freeze", _e="out")),
          (th + 0.38, dict(y=bpos[1] + 0.42, z=sit + 0.12, lean=-38, lL=(85, 30), lR=(95, 20), ground=False, aL=(60, 120, 30), aR=(60, 120, 30), _e="in")),
          (th + 0.5, dict(z=sit + 0.1, lean=-30, nod=-10)),
          (1.05, dict(expr="joy", aL=(30, 150, 20), aR=(30, 150, 20), lean=-25)), (1.75, dict(aL=(30, 150, 20), aR=(30, 150, 20)))]
    def extra(t, st):
        d = {}
        if t < th:   # belly laugh bounce
            d["z"] = 0.015 * abs(math.sin(t * 14)); d["lean"] = -8 - 5 * abs(math.sin(t * 14))
        if t >= th - 0.01:
            d["ground"] = t < th + 0.2
        if t > 1.05:   # kicking legs while laughing in the snow
            d["lL"] = osc(t, 1.05, 1.75, 3.5, (80, 25), (100, 10)); d["lR"] = osc(t, 1.05, 1.75, 3.5, (100, 10), (80, 25))
            d["aL"] = osc(t, 1.05, 1.75, 3.0, (30, 150, 20), (30, 130, 40)); d["aR"] = osc(t, 1.05, 1.75, 3.0, (30, 130, 40), (30, 150, 20))
        return d
    apply(b, bk, th, "b", ev, extra)
    face = wpos(b.head) + Vector((math.sin(rad(brz)), -math.cos(rad(brz)), 0)) * 0.2
    p0 = Vector((-0.75, -1.15, 1.0)); v = (face - p0) / tf; v.z += 0.5 * G * tf
    def upd(t):
        apply(b, bk, t, "b", ev, extra)
        splat.hide_render = t < th
        u = t - (th - tf); fly.hide_render = not (0 <= u < tf)
        if 0 <= u < tf:
            fly.location = p0 + v * u + Vector((0, 0, -0.5 * G * u * u))
        burst.update(t, th, face); fl.update(t, cam)
    return upd


def terrain(x, y):
    return Z.hill_z(y) + 0.15 * math.sin(x * 0.7 + y * 0.3) + 0.08 * math.sin(x * 1.9) * math.sin(y * 1.3) + 0.04 * abs(x) ** 1.2


def sled_rig(b, p, ev, name):
    sl = Z.sled(name)
    def place(t, y, x=0.0, bob=0.0):
        z = terrain(x, y) + bob
        pitch = math.atan2(terrain(x, y + 0.3) - terrain(x, y - 0.3), 0.6)
        sl.location = (x, y, z); sl.rotation_euler = (pitch, 0, 0)
        out = []
        for c, dy, dx, who in ((p, -0.22, -0.04, "p"), (b, 0.28, 0.1, "b")):   # Grump sits in front, Buddy kneels behind
            seat = Vector((x + dx, y + dy * math.cos(pitch) - 0.17 * math.sin(pitch), z + dy * math.sin(pitch) + 0.17 * math.cos(pitch)))
            out.append((c, seat, who))
        return out, math.degrees(pitch)
    return sl, place


def rider_pose(c, seat, pitch, t, who, ev, arms):
    kneel = who == "b"   # Buddy kneels behind Grump so both are seen
    st = dict(x=seat.x, y=seat.y, z=seat.z + (0.30 - 0.5 if kneel else c.SEAT - c.HIP), rz=-6 if kneel else 0, ground=False, lean=pitch * 0.6 + 2,
              lL=(10, 100) if kneel else (78 - pitch, 70), lR=(10, 100) if kneel else (78 - pitch, 70),
              expr="joy", aL=arms[0], aR=arms[1], nod=-4)
    m = lipsync.mouth(ev, who, t, AUD)
    if m is not None:
        st["mouth"] = m
    c.pose(st, t)


def shot_s3(which):
    Z.snowhill(); b, p = chars(); ev = SHOT[which]["ev"]; fl = Flakes(seed=8)
    sl, place = sled_rig(b, p, ev, "sled")
    if which == "s3a":
        ypos = lambda t: 9.5 - 2.6 * t - 0.96 * t * t
        cam = K.camera((1.0, 0.4, terrain(1.0, 0.4) + 0.6), (0, 10, 1.5), 34)
    else:
        ypos = lambda t: 42 - 5.6 * t - 0.5 * t * t
        cam = K.camera((0.5, 39, 2), (0, 42, 2.5), 30)
    def upd(t):
        y = ypos(t); bob = 0.025 * math.sin(t * 17) + 0.015 * math.sin(t * 29)
        seats, pitch = place(t, y, 0.0, bob)
        wav = lambda ph: (10, 150 + 14 * math.sin(t * 9 + ph), 20 + 12 * math.sin(t * 9 + ph))
        for c, seat, who in seats:
            arms = (wav(0), wav(math.pi)) if who == "b" else (wav(1.2), wav(1.2 + math.pi))
            rider_pose(c, seat, pitch, t, who, ev, arms)
        if which == "s3a":
            K.look_at(cam, (0.0, y, terrain(0, y) + 0.75))
        else:
            cy = y - 2.3; cam.location = (0.55, cy, terrain(0.55, cy) + 0.8 + 0.6 * bob)
            K.look_at(cam, (0.0, y + 0.1, terrain(0, y) + 0.72))
        fl.update(t, cam)
    return upd


def shot_s4():
    Z.backyard(); b, p = chars(); ev = SHOT["s4"]["ev"]; fl = Flakes(seed=11)
    sm_pos = (0.1, 0.95); root, head, nose = Z.snowman(*sm_pos, rz=-8); root.scale = (0.8, 0.8, 0.8); nose.hide_render = True
    K.blob("smpile", 0.5, bpy.data.materials["snow"], loc=(-0.9, 2.0, 0.0), scale=(1.5, 1.0, 0.5), noise=0.2, seed=12)
    cam = K.camera((0.12, -2.25, 1.0), (0.1, 0.9, 0.82), 29)
    bpos, ppos = (0.68, 0.66), (-0.46, 0.74)   # Buddy pushes in the carrot nose, Grump tosses the top hat
    brz, prz = rz_to(bpos, sm_pos), rz_to(ppos, sm_pos)
    carrot = K.cyl("carrot_h", 0.028, 0.0, 0.16, bpy.data.materials["carrotm"], b.hand["R"], (0, -0.03, -0.05), (rad(90), 0, 0), seg=12)
    hat_h = Z.tophat("hat_h", p.hand["R"], (0, -0.02, -0.05)); hat_h.scale = (0.8, 0.8, 0.8); hat_h.rotation_euler = (rad(-90), 0, 0)
    hat_f = Z.tophat("hat_f"); hat_f.scale = (0.8, 0.8, 0.8)
    tn, tt, tfl, tj = T["s4_nose"], T["s4_toss"], T["s4_fly"], T["s4_jump"]
    bk = [(0, dict(x=bpos[0], y=bpos[1], rz=brz, expr="happy", aL=(0, 10, 15), aR=(20, 10, 60))),
          (tn - 0.25, dict(aR=(40, 5, 70), lean=5)), (tn, dict(aR=(108, 0, 5), lean=14, y=bpos[1] + 0.06, _e="in")),
          (tn + 0.3, dict(aR=(20, 10, 20), lean=0, y=bpos[1])), (tt + tfl, dict(expr="happy")), (tt + tfl + 0.1, dict(expr="joy")),
          (tj - 0.1, dict(lL=(0, 0), lR=(0, 0), aL=(0, 10, 15), aR=(20, 10, 20))), (tj, dict(lL=(35, 65), lR=(35, 65), aL=(0, 40, 40), aR=(0, 40, 40), lean=12)),
          (tj + 0.1, dict(lL=(0, 0), lR=(0, 0), aL=(20, 158, 20), aR=(20, 158, 20), lean=-4, rz=brz + 35, _e="out")),
          (2.75, dict(aL=(20, 142, 25), aR=(20, 142, 25)))]
    pk = [(0, dict(x=ppos[0], y=ppos[1], rz=prz, expr="happy", look=(0.4, -0.6), aL=(10, 15, 20), aR=(40, 10, 70))),
          (0.75, dict(aR=(10, 5, 10), lean=10, lL=(25, 40), lR=(25, 40))),
          (tt, dict(aR=(160, 5, 5), lean=-8, lL=(0, 0), lR=(0, 0), _e="in")),
          (tt + 0.25, dict(aR=(120, 10, 15), expr="joy", look=(0.5, -0.8))),
          (tj - 0.25, dict(lL=(0, 0), lR=(0, 0), aL=(10, 15, 20), aR=(110, 10, 15))),
          (tj - 0.02, dict(lL=(50, 95), lR=(50, 95), aL=(0, 40, 40), aR=(0, 40, 40), lean=20)),
          (tj + 0.08, dict(lL=(0, 0), lR=(0, 0), aL=(15, 165, 15), aR=(15, 165, 15), lean=-8, _e="out")),
          (tj + 0.48, dict(lL=(0, 0), lR=(0, 0))), (tj + 0.56, dict(lL=(45, 85), lR=(45, 85), lean=15)), (tj + 0.78, dict(lL=(0, 0), lR=(0, 0), lean=0)),
          (2.75, dict(aL=(15, 150, 20), aR=(15, 150, 20)))]
    vj = math.sqrt(2 * G * 0.28); tair = 2 * vj / G   # a real frog hop: 0.28 m high, ~0.48 s in the air
    def pextra(t, st):
        u = t - (tj + 0.08)
        return dict(z=max(0.0, vj * u - 0.5 * G * u * u) if 0 <= u <= tair else 0.0)
    def bextra(t, st):
        u = t - (tj + 0.1)
        return dict(z=max(0.0, 1.5 * u - 0.5 * G * u * u) if 0 <= u <= 0.31 else 0.0)
    apply(p, pk, tt, "p", ev, pextra); p0 = wpos(hat_h)
    top = Vector((sm_pos[0], sm_pos[1], 1.59 * 0.8 - 0.005))
    v = (top - p0) / tfl; v.z += 0.5 * G * tfl
    def upd(t):
        apply(b, bk, t, "b", ev, bextra); apply(p, pk, t, "p", ev, pextra)
        carrot.hide_render = t >= tn; nose.hide_render = t < tn
        u = t - tt
        hide(hat_h, u >= 0); hide(hat_f, u < 0)
        if u >= 0:
            uu = min(u, tfl)
            hat_f.location = p0 + v * uu + Vector((0, 0, -0.5 * G * uu * uu))
            hat_f.rotation_euler = (rad(-25) * max(0, 1 - uu / tfl), 0, rad(-360 * uu / tfl))
        fl.update(t, cam)
    return upd


def shot_s5():
    Z.living_room(); b, p = chars(); ev = SHOT["s5"]["ev"]
    cam = K.camera((0.32, -1.1, 0.82), (0.0, 1.0, 0.6), 28)
    groot, lid = Z.gift("gbig", 0.0, 0.62, 0.56, 0.46, 0.42, (200, 30, 40), (240, 190, 50), 0)
    rob = Z.robot("robot", groot, (0, 0, 0.0)); rob.scale = (1.3, 1.3, 1.3)
    bpos, ppos = (0.0, 1.12), (0.82, 1.2)
    tl, tg = T["s5_lid"], T["s5_grab"]
    bk = [(0, dict(x=bpos[0], y=bpos[1], rz=0, lL=(0, 90), lR=(0, 90), expr="happy", look=(0, 0.6), nod=12, aL=(55, -18, 25), aR=(55, -18, 25))),
          (0.38, dict(aL=(62, -18, 15), aR=(62, -18, 15), lean=8)),
          (tl, dict(aL=(120, 30, 10), aR=(120, 30, 10), lean=-8, nod=-6, _e="out")),
          (0.72, dict(expr="shock", look=(0, 0.3), aL=(40, 40, 60), aR=(40, 40, 60), lean=-4)),
          (tg, dict(aL=(62, -22, 15), aR=(62, -22, 15), lean=12, nod=10, expr="happy")),
          (tg + 0.2, dict(aL=(172, -12, 5), aR=(172, -12, 5), lean=-4, nod=-12, lL=(0, 90), lR=(0, 90), expr="joy", look=(0, -0.6))),
          (tg + 0.45, dict(lL=(0, 0), lR=(0, 0))), (2.55, dict(aL=(172, -12, 5), aR=(172, -12, 5)))]
    pk = [(0, dict(x=ppos[0], y=ppos[1], rz=-35, expr="happy", look=(-0.6, 0.3), aL=(0, 10, 15), aR=(0, 10, 15))),
          (0.7, dict(expr="shock", aL=(30, 30, 70), aR=(30, 30, 70))), (1.75, dict(expr="joy", aL=(20, 155, 20), aR=(20, 155, 20))),
          (2.55, dict(aL=(20, 145, 25), aR=(20, 145, 25)))]
    def bextra(t, st):
        u = t - (tg + 0.45)
        return dict(z=0.11 * max(0, math.sin(math.pi * u / 0.3)) if 0 <= u <= 0.3 else 0.0)
    def upd(t):
        apply(b, bk, t, "b", ev, bextra); apply(p, pk, t, "p", ev)
        u = t - tl
        if u < 0:
            lid.location = (0, 0, 0.42); lid.rotation_euler = (0, 0, 0); lid.hide_render = False
        else:
            lid.location = (0.9 * u, -0.25 * u, 0.42 + 2.9 * u - 0.5 * G * u * u); lid.rotation_euler = (rad(-420 * u), rad(200 * u), 0)
            hide(lid, lid.location.z < -0.2)
        ur = t - (tl + 0.08)
        zr = 0.0 if ur < 0 else 0.34 * (1 - math.exp(-7 * ur) * math.cos(16 * ur))
        if t < tg + 0.05:
            rob.parent = groot; rob.location = (0, 0, zr)
        else:
            w = min(1, (t - tg - 0.05) / 0.18)
            hl, hr = wpos(b.hand["L"]), wpos(b.hand["R"])
            mid = (hl + hr) / 2 + Vector((0, -0.04, -0.05)); start = groot.matrix_world @ Vector((0, 0, 0.34))
            rob.parent = None; rob.location = start.lerp(mid, K._ease(w))
    return upd


def shot_s6():
    Z.couch_room(); b, p = chars(); ev = SHOT["s6"]["ev"]
    cam = K.camera((0.05, -1.3, 0.98), (0.02, 1.6, 0.86), 34)
    ph_b = Z.phone("phb"); ph_p = Z.phone("php")
    lb = K.point((0, 0, 0), 2.5, (140, 190, 255), 0.05); lp = K.point((0, 0, 0), 2.5, (140, 190, 255), 0.05)
    base = lambda x, look, c: dict(x=x, y=1.6, z=0.55 + c.SEAT - c.HIP, rz=0, ground=False, lL=(88, 85), lR=(88, 85), aL=(50, 0, 75, -40), aR=(50, 0, 75, -40), nod=24,
                                expr="neutral", look=look)
    taps = {"b": [0.55, 1.25, 2.1], "p": [1.05, 2.55]}
    def tapx(t, who, st):
        k = sum(max(0, 1 - abs(t - x) / 0.08) for x in taps[who])
        a = st["aR"]; return dict(aR=(a[0], a[1], a[2] + 8 * k, a[3]))  # thumb tap
    def upd(t):
        sb = base(-0.45, (0.15, 1), b); sp = base(0.5, (-0.1, 1), p); sp["tilt"] = -6; sp["y"] = 1.55
        sp.update(aL=(95, 0, 10, -25), aR=(95, 0, 10, -25), nod=14)
        sb.update(tapx(t, "b", sb)); sp.update(tapx(t, "p", sp))
        for c, st, who, ph, l in ((b, sb, "b", ph_b, lb), (p, sp, "p", ph_p, lp)):
            m = lipsync.mouth(ev, who, t, AUD)
            if m is not None:
                st["mouth"] = m
            c.pose(st, t)
            hl, hr = wpos(c.hand["L"]), wpos(c.hand["R"])
            mid = (hl + hr) / 2 + Vector((0, -0.03, 0.05)) if who == "b" else wpos(c.spine) + Vector((0, -0.36, 0.22))
            ph.location = mid; ph.rotation_euler = (rad(-120 if who == "b" else -105), 0, 0)
            if who == "p":
                ph.scale = (1.35, 1.35, 1.35)
            l.location = mid + Vector((0, 0.08, 0.12))
        cam.location = Vector((0.05, -1.3, 0.98)).lerp(Vector((0.05, -1.0, 0.95)), K._ease(t / 3.0)); K.look_at(cam, (0.02, 1.6, 0.88))
    return upd


BUILD = {"s1": shot_s1, "s2a": shot_s2a, "s2b": shot_s2b, "s3a": lambda: shot_s3("s3a"), "s3b": lambda: shot_s3("s3b"),
         "s4": shot_s4, "s5": shot_s5, "s6": shot_s6}


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    sid = a[0]; still = None; pct, smp = 50, 14
    if "--still" in a:
        still = [float(x) for x in a[a.index("--still") + 1].split(",")]
    if "--pct" in a:
        pct = int(a[a.index("--pct") + 1])
    if "--samples" in a:
        smp = int(a[a.index("--samples") + 1])
    sc = K.reset(pct, smp); sc.cycles.adaptive_threshold = 0.03
    upd = BUILD[sid]()
    out = HERE / "build" / ("stills" if still else "frames") / sid; out.mkdir(parents=True, exist_ok=True)
    dur = SHOT[sid]["dur"]; n = int(round(dur * 30))
    times = still if still else [i / 30 for i in range(n)]
    for i, t in enumerate(times):
        upd(t)
        sc.render.filepath = str(out / (f"t{t:.2f}.png" if still else f"f{i:04d}.png"))
        if not still and Path(sc.render.filepath).exists():
            continue
        bpy.ops.render.render(write_still=True)
        print(f"[{sid}] {i + 1}/{len(times)}", flush=True)


if __name__ == "__main__":
    main()

"""3D render of Boxhead Buddy #04 "How parents see it vs how I see it" (Blender/Cycles). Run with the bpy venv:
  /root/.venvs/bpy/bin/python scene3d.py <shot> [--still 0.5] [--pct 50] [--samples 14]
Framing from the panel reference: Mom (taller, behind) and Buddy big in frame in the "parents" shots; the imagination shots go
wide and epic (top-down dig site, stormy sea, city chase with punch-in cuts, a T-rex chase at the camera).
Physics: real gravity for the puddle jump, the rock hops and the shark's breach; sand and water bits fly on ballistic arcs."""
import math, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3])); sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
from mathutils import Vector, Euler  # noqa: E402
from tools.skit3d import kit as K, sets as Z, sets2 as Z2, shot as H  # noqa: E402
from tools.skit3d.kit import rad, track  # noqa: E402
import timeline as TL  # noqa: E402

T = TL.T; AUD = str(HERE / "audio" / "gen"); SHOT = {s["id"]: s for s in TL.SHOTS}
G = 9.81


def ev(sid):
    return SHOT[sid]["ev"]


def mom():
    return K.Char("mom", hood=(70, 170, 165), pants=(70, 70, 92), hat="bun", scale=1.3)


def pose(c, st, t, e, who):
    m = H.lipsync.mouth(e, who, t, AUD)
    if m is not None:
        st["mouth"] = m
    c.pose(st, t); return st


def dig_blade(t, hole, pile, depth):
    """Where the shovel tip is: rests above the hole, stabs down into the sand (0.3 s), lifts and swings to the pile (0.25 s),
    tips the sand off there. Returns (tip position, index of the dig being dumped right now or None, digging now?)."""
    rest = hole + Vector((0, -0.05, 0.14)); low = hole + Vector((0, 0, -depth))
    for k, td in enumerate(T["dig"]):
        u = t - (td - 0.3)
        if 0 <= u < 0.3:
            return rest.lerp(low, K._ease(u / 0.3)), None, True
        if 0.3 <= u < 0.55:
            up = low.lerp(pile + Vector((0, 0, 0.12)), K._ease((u - 0.3) / 0.25)); up.z += 0.12 * math.sin(math.pi * (u - 0.3) / 0.25)
            return up, k, False
        if 0.55 <= u < 0.75:
            return (pile + Vector((0, 0, 0.12))).lerp(rest, K._ease((u - 0.55) / 0.2)), None, False
    return rest, None, False


def hold_shovel(b, sh, tip, chest, two_hands=True):
    """Shovel line from the tip back towards the chest; right hand on the grip, left hand lower on the handle (IK)."""
    a = (chest - tip).normalized(); grip = tip + a * Z2.SHOVEL_L
    sh.location = grip; sh.rotation_euler = (-a).to_track_quat("-Z", "Y").to_euler()
    H.reach(b, "R", grip, roll=-20, guess=(70, 10, 40))
    if two_hands:
        H.reach(b, "L", tip + a * (Z2.SHOVEL_L * 0.55), roll=10, guess=(70, 10, 40))


def dig_dirt(name, mat, t, tip, hole, pile, dumps, sprays):
    """Sand comes off the blade at the pile (falls on it) and a little sprays up when the blade stabs in."""
    for k, td in enumerate(T["dig"]):
        dumps[k].update(t, td + 0.2, pile + Vector((0, 0, 0.12)))
        sprays[k].update(t, td - 0.08, hole + Vector((0, 0, 0.02)))


def mk_dirt(name, mat, size, scale=1.0):
    dumps = [H.Debris(f"{name}d{k}", mat, 14, 10 + k, size, 0.25 * scale, (0.0, 0.5), 0.32) for k in range(3)]
    sprays = [H.Debris(f"{name}s{k}", mat, 8, 20 + k, size * 0.7, 0.5 * scale, (0.6, 1.2), 0.35) for k in range(3)]
    return dumps, sprays


# ---------------------------------------------------------------- 1) sandbox  ->  dinosaur dig site
def shot_p1():
    Z2.playground(); b = K.Char("buddy"); m = mom(); e = ev("p1")
    S = bpy.data.materials["sand"]; WET = K.mat("wetsand", (160, 124, 78), 0.95)
    sh = Z2.shovel("shovel"); dumps, sprays = mk_dirt("sd", WET, 0.032)
    HOLE = Vector((0.2, 0.02, Z2.SAND_Z)); PILE = Vector((0.62, 0.12, Z2.SAND_Z))
    pile = K.blob("pile", 0.16, WET, loc=PILE + Vector((0, 0, -0.03)), scale=(1.3, 1, 0.5), noise=0.3, seed=4)
    hole = K.cyl("hole", 0.17, 0.17, 0.006, WET, None, HOLE + Vector((0, 0, 0.004)), seg=24)
    cam = K.camera((0.3, -2.2, 1.4), (0.22, 0.75, 0.62), 30)
    def upd(t):
        st = dict(x=-0.05, y=0.36, z=Z2.SAND_Z, rz=-15, expr="happy", look=(0.3, 0.9), nod=24, lean=20, lL=(0, 90), lR=(0, 90), ground=True)
        pose(b, st, t, e, "b")
        n = sum(1 for td in T["dig"] if t > td + 0.2)
        tip, _, _ = dig_blade(t, HOLE, PILE, 0.05 + 0.02 * n)
        bpy.context.view_layer.update(); chest = b.root.matrix_world @ Vector((0.05, -0.1, 0.62))
        hold_shovel(b, sh, tip, chest)
        dig_dirt("sd", S, t, tip, HOLE, PILE, dumps, sprays)
        k = 0.7 + 0.3 * n; pile.scale = (1.3 * k, 1.0 * k, 0.85 * k); hole.scale = (1 + 0.15 * n, 1 + 0.15 * n, 1)
        ms = dict(x=0.85, y=1.95, rz=-15, expr="happy" if t < 1.0 else "content", look=(-0.6, 0.6), nod=12, aL=(15, 10, 70, -40), aR=(15, 10, 70, -40), tilt=4 * math.sin(t * 2))
        pose(m, ms, t, e, "m")
        cam.location = Vector((0.3, -2.2, 1.4)).lerp(Vector((0.28, -1.95, 1.34)), t / 2.0); K.look_at(cam, (0.22, 0.75, 0.62))
    return upd


def shot_i1():
    Z2.digsite(); b = K.Char("buddy"); e = ev("i1"); bpy.data.objects["skel"].scale = (1.25, 1.25, 1.25)
    D = bpy.data.materials["pitdirt"]; sh = Z2.shovel("shovel", (160, 160, 170)); dumps, sprays = mk_dirt("dt", D, 0.035, 1.5)
    cam = K.camera((0.35, -1.1, 7.6), (0.2, 0.25, 0), 30)
    bp = (-0.85, -0.9)
    def upd(t):
        st = dict(x=bp[0], y=bp[1], z=-0.11, rz=-70, expr="happy" if t < 0.85 else "shock", look=(0.3, 0.9), nod=18, lean=25, lL=(30, 50), lR=(10, 30))
        pose(b, st, t, e, "b")
        bpy.context.view_layer.update()
        HOLE = b.root.matrix_world @ Vector((0.0, -0.5, 0.11)); PILE = b.root.matrix_world @ Vector((0.45, -0.25, 0.11))
        tip, _, _ = dig_blade(t, HOLE, PILE, 0.06)
        hold_shovel(b, sh, tip, b.root.matrix_world @ Vector((0.05, -0.1, 0.72)))
        dig_dirt("dt", D, t, tip, HOLE, PILE, dumps, sprays)
        cam.location = Vector((0.35, -1.1, 7.6)).lerp(Vector((0.3, -0.9, 6.9)), K._ease(t / 2.0)); K.look_at(cam, (0.2, 0.25, 0))
    return upd


# ---------------------------------------------------------------- 2) puddle jump  ->  rock hopping over a shark
PUD = Vector((0.15, 0.3, 0.0))


def shot_p2():
    Z.street(1.6); b = K.Char("buddy"); m = mom(); e = ev("p2")
    W = K.mat("puddle", (90, 100, 115), 0.03, spec=1.0)
    pud = K.blob("puddle", 0.5, W, loc=(PUD.x, PUD.y, 0.0), scale=(1.4, 0.8, 0.012), noise=0.2, seed=6, sub=3)
    splash = H.Debris("spl", K.mat("drop", (200, 215, 235), 0.05), 12, 5, 0.012, 0.8, (0.5, 1.2), 0.45)
    cam = K.camera((0.45, -2.5, 1.05), (0.35, 0.5, 0.62), 30)
    t0, tf = T["takeoff"], T["air"]; vx = 2.4; x_take = PUD.x - 0.75
    vz = G * tf / 2
    def upd(t):
        if t < t0:
            x = x_take - vx * (t0 - t); w = H.walk(t, 1.6, 40, 0.04); z = w.pop("z")
            st = dict(x=x, y=0.3, rz=90, expr="happy", look=(0.6, 0.4), lean=10, **w); st["z"] = z
        elif t < t0 + tf:
            u = t - t0; x = x_take + vx * u; z = vz * u - 0.5 * G * u * u
            st = dict(x=x, y=0.3, z=z, rz=90, expr="joy", lean=5, lL=(55, 70), lR=(-20, 40), aL=(150, 30, 10), aR=(150, 30, 10), ground=False)
        else:
            u = t - t0 - tf; x = x_take + vx * tf + vx * 0.25 * min(1, u / 0.25) * (1 - min(1, u / 0.25) / 2)
            k = max(0, 1 - u / 0.25)
            st = dict(x=x, y=0.3, rz=90 - 60 * K._ease(u / 0.5), expr="joy", lean=12 * k, lL=(30 * k, 60 * k), lR=(30 * k, 60 * k), aL=(150, 40, 10), aR=(150, 40, 10))
        pose(b, st, t, e, "b")
        splash.update(t, t0 + tf, Vector((x_take + vx * tf, 0.3, 0.02)))
        ms = dict(x=1.35, y=1.0, rz=-30, expr="happy" if t < 1.3 else "content", look=(-0.8, 0.3), nod=10, aL=(10, 10, 20), aR=(30, 15, 90, -50))
        pose(m, ms, t, e, "m")
    return upd


R1, R2, R3 = Vector((-0.6, 0.4, 0.27)), Vector((1.0, 0.9, 0.30)), Vector((2.6, 1.4, 0.35))


def hop(p0, p1, u, tf):
    v = H.aim(p0, p1, tf); return H.ballistic(p0, v, u)


def shot_i2():
    sea = Z2.Sea(); b = K.Char("buddy"); e = ev("i2"); sh = Z2.Shark(s=0.9)
    sp1 = H.Debris("sp1", K.mat("foam", (230, 240, 250), 0.3), 24, 7, 0.05, 1.6, (2.0, 4.5), 0.9)
    sp2 = H.Debris("sp2", bpy.data.materials["foam"], 24, 8, 0.05, 1.6, (1.5, 3.5), 0.9)
    cam = K.camera((0.2, -3.3, 1.5), (0.7, 1.0, 0.6), 28)
    tb = T["breach"]; vzs = 6.2; tair = 2 * vzs / G
    s0 = Vector((-0.4, 2.1, -0.6))   # behind the rocks: it snaps just behind Buddy, never through him
    def upd(t):
        sea.update(t, cam)
        h1, h2, tf = T["hop1"], T["hop2"], T["jump_air"]
        if t < h1:
            p = R1; st = dict(expr="happy", lL=(20 * t / h1, 40 * t / h1), lR=(20 * t / h1, 40 * t / h1), lean=10)
        elif t < h1 + tf:
            p = hop(R1, R2, t - h1, tf); st = dict(expr="shock", lL=(50, 80), lR=(10, 40), aL=(160, 40, 10), aR=(160, 40, 10), ground=False, lean=-5)
        elif t < h2:
            p = R2; st = dict(expr="shock", look=(-0.8, 0.3), aL=(90, 50, 20), aR=(90, 50, 20), turn=-30)
        elif t < h2 + tf:
            p = hop(R2, R3, t - h2, tf); st = dict(expr="shock", lL=(50, 80), lR=(10, 40), aL=(160, 40, 10), aR=(160, 40, 10), ground=False)
        else:
            p = R3; st = dict(expr="shock", aL=(120, 40, 20), aR=(120, 40, 20))
        st.update(x=p.x, y=p.y, z=p.z, rz=90); pose(b, st, t, e, "b")
        u = t - tb
        if 0 <= u <= tair:   # breach: ballistic arc between the rocks, nose up then over, jaws snap under Buddy
            loc = s0 + Vector((1.3 * u, 0, vzs * u - 0.5 * G * u * u)); pitch = 70 - 140 * (u / tair)
            jaw = 25 * (1 - K._ease((u - 0.3) / 0.15)) if u < 0.45 else 0
            sh.pose(loc, pitch, -10, jaw); H.hide(sh.root, False)
        else:
            H.hide(sh.root, True)
        sp1.update(t, tb, s0 + Vector((0, 0, 0.3))); sp2.update(t, tb + tair - 0.05, s0 + Vector((1.3 * tair, 0, 0.3)))
        cam.location = Vector((0.2, -3.3, 1.5)).lerp(Vector((0.5, -3.0, 1.45)), t / 2.1); K.look_at(cam, (0.8, 1.0, 0.7))
    return upd


# ---------------------------------------------------------------- 3) ride-on toy car  ->  sports car chase
def shot_p3():
    Z2.home_room(); b = K.Char("buddy"); m = mom(); e = ev("p3"); car = Z2.toy_car()
    cam = K.camera((-0.05, -2.75, 1.3), (-0.1, 0.9, 0.72), 30)
    def upd(t):
        x = 1.2 - 0.85 * t
        car.location = (x, 0.35, 0); car.rotation_euler = (0, 0, rad(4 * math.sin(t * 6)))
        push = math.sin(t * 9)
        st = dict(x=x + 0.12, y=0.35, z=0.38 + b.SEAT - b.HIP, rz=-90, ground=False, expr="joy", look=(0, 0), lL=(70 + 15 * push, 60 + 20 * push), lR=(70 - 15 * push, 60 - 20 * push), lean=8)
        pose(b, st, t, e, "b")
        wheel = car.matrix_world @ Vector((-0.24, 0, 0.42))
        H.reach(b, "L", wheel + Vector((0, 0.1, 0)), roll=10, guess=(60, 5, 40)); H.reach(b, "R", wheel + Vector((0, -0.1, 0)), roll=-10, guess=(60, 5, 40))
        ms = dict(x=-0.62, y=1.25, rz=25, expr="happy" if t < 0.8 else "angry", look=(0.7, 0.5), nod=10, aL=(20, 30, 110, -60), aR=(20, 30, 110, -60))
        if t > 0.8:
            ms.update(lean=6, aR=(60, 10, 30, 0))
        pose(m, ms, t, e, "m")
    return upd


CAR_V = 16.0


def chase(cam_fn, t_base, dur_hint=0.3):
    Z2.city(); b = K.Char("buddy"); car, wheels = Z2.sports_car(); pol, pw, flash = Z2.police_car()
    cam = K.camera((0, -5, 1.2), (0, 0, 1), 32)
    def upd(t):
        T_ = t_base + t; y = 10 + CAR_V * T_
        car.location = (-1.6, y, 0); car.rotation_euler = (0, 0, rad(1.5 * math.sin(T_ * 3)))
        pol.location = (-1.2 + 0.4 * math.sin(T_ * 2), y - 7.0, 0); bpy.context.view_layer.update()
        for w in wheels + pw:
            w.rotation_euler = (rad(90), rad(-CAR_V / 0.33 * T_ * 57.3), 0)
        flash(T_)
        seat = car.matrix_world @ Vector((-0.3, -0.25, 0.55))
        st = dict(x=seat.x, y=seat.y, z=seat.z + b.SEAT - b.HIP, rz=180, ground=False, expr="joy", lL=(85, 80), lR=(85, 80), lean=-6, look=(0, 0))
        pose(b, st, t + t_base, ev("i3b"), "b")
        sw = car.matrix_world @ Vector((-0.3, 0.32, 0.95))
        H.reach(b, "L", sw + Vector((-0.12, 0, 0)), roll=10, guess=(60, 5, 40)); H.reach(b, "R", sw + Vector((0.12, 0, 0)), roll=-10, guess=(60, 5, 40))
        cam_fn(cam, car, pol, b, T_)
    return upd


def shot_i3a():   # wide from the front: the supercar comes at us, police behind
    def c(cam, car, pol, b, T_):
        p = car.matrix_world @ Vector((1.1, 6.0, 0.9)); cam.location = p; K.look_at(cam, car.matrix_world @ Vector((0, -2.5, 0.8)))
    return chase(c, 0.0)


def shot_i3b():   # punch-in on Buddy at the wheel
    def c(cam, car, pol, b, T_):
        cam.location = car.matrix_world @ Vector((-0.1, 1.6, 1.25)); K.look_at(cam, H.wpos(b.head)); cam.data.lens = 40
    return chase(c, 0.3)


def shot_i3c():   # the police car's lights, close
    def c(cam, car, pol, b, T_):
        cam.location = pol.matrix_world @ Vector((1.6, 3.6, 1.1)); K.look_at(cam, pol.matrix_world @ Vector((0, 0.5, 1.1)))
    return chase(c, 0.52)


def shot_i3d():   # low on the front wheel
    def c(cam, car, pol, b, T_):
        cam.location = car.matrix_world @ Vector((1.5, 3.6, 0.45)); K.look_at(cam, car.matrix_world @ Vector((0.1, 0.6, 0.65))); cam.data.lens = 24
    return chase(c, 0.9)


def shot_i3e():   # wide, the car flies past the camera
    def c(cam, car, pol, b, T_):
        cam.location = Vector((1.6, 10 + CAR_V * 1.1 + 8.5, 0.8)); K.look_at(cam, car.matrix_world @ Vector((0, 0, 0.8))); cam.data.lens = 26
    return chase(c, 1.1)


# ---------------------------------------------------------------- 4) toy dinosaur on the rug  ->  running from a T-rex
def shot_p4():
    Z2.home_room(); b = K.Char("buddy"); m = mom(); e = ev("p4")
    Z.couch(0.3, 2.1, 2.4, (150, 150, 140), (90, 150, 60), "hcouch")
    K.block("hrug", (3.2, 2.2, 0.02), K.mat_leaf("hrugm", (70, 140, 50), (110, 180, 80), 80), loc=(0.2, 0.6, 0.01), bevel=0.01)
    dino = Z2.TRex("toy", scale=0.075, col=(90, 180, 70), belly=(200, 230, 140))
    cam = K.camera((0.15, -2.0, 1.15), (0.2, 1.0, 0.62), 30)
    def upd(t):
        lift = K._ease((t - 0.2) / 0.25) - 0.6 * K._ease((t - 1.0) / 0.4)
        st = dict(x=-0.25, y=0.45, z=0.02, rz=25, expr="angry" if 0.25 < t < 0.95 else "joy", look=(0.6, 0.2), lL=(0, 90), lR=(0, 90), lean=6, nod=4)
        pose(b, st, t, e, "b")
        hp = b.root.matrix_world @ Vector((0.18, -0.38, 0.62 + 0.25 * lift))
        H.reach(b, "R", hp, roll=-10, guess=(70, 10, 40)); H.reach(b, "L", hp + Vector((-0.12, 0.02, -0.02)), roll=10, guess=(70, 10, 40))
        dino.pose(0, 0, 0, t * 3, 0.8 if 0.3 < t < 0.9 else 0.1, roar=0.5 if 0.3 < t < 0.9 else 0)
        dino.root.location = H.wpos(b.hand["R"]) + Vector((-0.06, -0.05, -0.05)); dino.root.rotation_euler = (rad(10), rad(10 * math.sin(t * 8)), rad(160))
        sx = 0.3 + 0.35; ms = dict(x=sx, y=1.95, z=0.55 + m.SEAT * 1.3 - m.HIP * 1.3, rz=-12, ground=False, expr="content" if t < 1.0 else "joy", look=(-0.6, 0.5), nod=14,
                                   lL=(88, 85), lR=(88, 85), aL=(30, 10, 80, -40), aR=(30, 10, 80, -40), tilt=6)
        pose(m, ms, t, e, "m")
    return upd


def shot_i4():
    Z2.forest(); b = K.Char("buddy"); e = ev("i4"); rex = Z2.TRex("rex", scale=1.15)
    cam = K.camera((0.3, -1.3, 1.0), (0.0, 5.0, 1.8), 28)
    def upd(t):
        yb = 3.0 - 1.2 * t; w = H.walk(t, 2.3, 50, 0.06); z = w.pop("z")
        st = dict(x=0.1 * math.sin(t * 5), y=yb, rz=0, expr="shock", look=(0, 0), lean=12, **w)
        st.update(aL=(150 + 20 * math.sin(t * 14), 35, 20), aR=(150 - 20 * math.sin(t * 14), 35, 20), z=z)
        pose(b, st, t, e, "b")
        yr = 8.3 - 1.25 * t
        rex.pose(-0.4, yr, 0, t * 2 * math.pi * 0.85, 0.9 if t < 1.1 else 0.5 + 0.4 * math.sin(t * 6), head_pitch=10, roar=1.0 if t < 1.0 else 0.3)
        cam.location = Vector((0.3, -1.3, 1.0)).lerp(Vector((0.28, -1.7, 1.0)), t / 2.0); K.look_at(cam, (0.0, 5.0, 1.75))
    return upd


H.run({"p1": shot_p1, "i1": shot_i1, "p2": shot_p2, "i2": shot_i2, "p3": shot_p3, "i3a": shot_i3a, "i3b": shot_i3b, "i3c": shot_i3c,
       "i3d": shot_i3d, "i3e": shot_i3e, "p4": shot_p4, "i4": shot_i4}, TL, HERE)

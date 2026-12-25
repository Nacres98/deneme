"""28 'mom' + 28 'dad' beats for Boxhead Buddy #06-#12: one family, one house, seven day stories (see plan.py).
Each builder sets the scene up and returns upd(t). Mom is calm, Dad turns the same activity into chaos (our own gags)."""
import math
import random

from mathutils import Vector

from tools.skit3d import props_car as PC, props_ice as PI, family as F, kit as K, sets as Z, sets2 as S2, sets3 as S3, shot as H
from tools.skit3d.family import *  # noqa: F401,F403
from tools.skit3d.family import _trees

SC = {}
V = Vector


def scene(ev, sfx=()):
    """ev: voices [(t, clip, who, dB)]; sfx: [(t, clip, dB)]."""
    def deco(fn):
        SC[fn.__name__] = (fn, list(ev), list(sfx)); return fn
    return deco


def sin(x):
    return math.sin(x)


# ================================================================ 1. MARKET DAY
def _aisle(buddy_in=False):
    store(); c = cart(); return c


@scene([(0.1, "b_ooh", "b", -5), (0.52, "m_uhuh", "m", -5)], [(0.62, "s_box", -10), (1.42, "s_box", -13)])
def shop_m():
    _aisle(); b, p = buddy(), mom(); C = cam((0, -2.0, 1.25), (0, 0.8, 0.95), 28)
    c = bpy.data.objects["cart"]; c.location = (0.0, 0.62, 0)
    candy = pack("candy", (240, 90, 150)); br = broccoli("br"); br.scale = (2.0,) * 3
    bk = [(0, dict(x=-0.62, y=0.5, rz=35, expr="joy", aR=(120, 5, 30))), (0.3, dict(aR=(150, 5, 40))), (0.42, dict(aR=(60, 5, 10), _e="out")), (0.9, dict(expr="happy", look=(.8, .3))), (1.0, dict(expr="shock")), (1.45, dict(expr="sad", look=(.6, -.6), nod=14)), (0.6, dict(aR=(0, 8, 15)))]
    pk = [(0, dict(x=0.62, y=0.98, rz=-28, expr="happy", look=(-.6, -.2))), (0.7, dict(expr="neutral", nod=8)), (1.0, dict(look=(-.6, -.6)))]
    IN = V((-0.05, 0.62, 0.68)); OUT = V((0.95, 1.5, 1.2))
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t)
        if t < 0.4: candy.location = H.wpos(b.hand["R"]) + V((0, 0, .08))
        elif t < 0.72: candy.location = arc((-0.42, .35, 1.2), IN, t, .4, .3); candy.rotation_euler = (t * 9, 0, 0)
        elif t < 0.95: candy.location = IN; H.reach(p, "L", IN + V((.08, 0, .1)))
        elif t < 1.12: candy.location = lerp(IN, (0.4, .75, 1.45), ez(t, .95, 1.12)); H.reach(p, "L", candy.location)
        else: candy.location = arc((0.4, .75, 1.45), OUT + V((.5, .5, -1)), t, 1.12, .5)
        br.location = lerp((.42, .55, 1.25), (0.0, .6, .56), ez(t, 1.15, 1.45)); show(br, t > 1.12)
        H.reach(p, "R", V((.36, .72, .97)) if t < 1.1 else br.location + V((.05, 0, .1)))
    return upd


@scene([(0.05, "d_haha", "d", -4), (0.75, "b_yay2", "b", -4)], [(0.25, "s_sweep", -6)])
def shop_d():
    _aisle(); b, p = buddy(), dad(); C = cam((0, -2.1, 1.35), (0.05, 0.8, 0.95), 28)
    c = bpy.data.objects["cart"]; c.location = (-0.1, .62, 0)
    rnd = random.Random(4); cols = [(230, 80, 70), (250, 190, 60), (90, 170, 220), (240, 90, 150), (200, 120, 210)]
    it = [(pack(f"it{i}", cols[i % 5]), .2 + i * .075, V((rnd.uniform(-.28, .12), .62 + rnd.uniform(-.14, .14), .64 + .065 * (i // 2)))) for i in range(18)]
    bk = [(0, dict(x=-.66, y=.5, rz=35, expr="happy", look=(.8, .3))), (.55, dict(expr="shock", look=(.6, .2))), (.8, dict(expr="joy", **UP))]
    pk = [(0, dict(x=.66, y=.95, rz=-40, expr="happy", twist=30)), (.2, dict(twist=40)), (.45, dict(twist=-10)), (.7, dict(twist=35)), (.95, dict(twist=-10)), (1.2, dict(twist=35)), (1.45, dict(twist=-10)), (.4, dict(expr="joy"))]
    def upd(t):
        act(b, bk, t, lambda t, s: dict(z=.1 * abs(sin(7 * (t - .8))) if t > .8 else 0)); act(p, pk, t); C(t)
        u = .5 + .5 * sin(12 * t); hd = V((.85 - .5 * u, .55 + .1 * u, 1.1 + .1 * u)); H.reach(p, "L", hd); H.reach(p, "R", hd + V((.2, .05, .02)))
        for i, (o, t0, tg) in enumerate(it):
            show(o, t >= t0); o.location = arc((1.25, .7, 1.25 + .1 * (i % 3)), tg, t, t0, .32); k = 1 - seg(t, t0, t0 + .32); o.rotation_euler = (7 * k + i, 5 * k, i)
    return upd


@scene([(0.15, "m_hum", "m", -6), (0.8, "b_sigh", "b", -6)], [(0.0, "s_cart", -14)])
def cart_m():
    c = _aisle(); b, p = buddy(), mom(); C = cam((0.9, -1.9, 1.3), (0, .7, .95), 28, (1.1, -1.9, 1.3), (.2, .7, .95))
    b.root.parent = c
    bk = [(0, dict(x=-.05, y=0, z=seat(.52), rz=62, **SIT, expr="happy", aL=(35, 30, 40), aR=(35, 30, 40))), (.8, dict(expr="sleepy", tilt=8)), (1.2, dict(nod=10))]
    pk = [(0, dict(x=-1.0, y=.7, rz=72, expr="content"))]
    def upd(t):
        x = .3 * t; c.location = (x - .1, .7, 0); act(b, bk, t); act(p, pk, t, lambda t, s: dict(H.walk(t, .8, 16), x=x - .98)); C(t)
        H.reach(p, "L", (x - .6, .9, .97)); H.reach(p, "R", (x - .6, .5, .97))
    return upd


@scene([(0.0, "d_woohoo", "d", -4), (0.15, "b_wheee2", "b", -4)], [(0.95, "s_rolls", -5)])
def cart_d():
    c = _aisle(); b, p = buddy(), dad(); C = cam((0, -2.0, 1.15), (0, 1.0, .95), 27)
    c.rotation_euler = (0, 0, rad(-90)); b.root.parent = c; p.root.parent = c
    W = mat("rollw", (250, 250, 252), .9); rolls = []; rnd = random.Random(2)
    for r in range(4):
        for i in range(5 - r):
            o = cyl(f"rl{r}{i}", .1, .1, .19, W, seg=16); cyl(f"rlh{r}{i}", .035, .035, .192, mat("card", (196, 146, 92), .85), o, seg=10); p0 = V(((i - (4 - r) / 2) * .22, .1, r * .195)); o.location = p0
            rolls.append((o, p0, V((rnd.uniform(-2.6, 2.6), rnd.uniform(-2.8, -1), rnd.uniform(1.5, 4))), rnd.uniform(-9, 9)))
    bk = [(0, dict(x=.05, y=0, z=seat(.52), rz=90, **SIT, expr="joy", **UP))]
    pk = [(0, dict(x=-.62, y=0, z=.12, rz=90, expr="joy", lR=(-35, 25), ground=False, aL=(60, 5, 20), aR=(165, 25, 10)))]
    def upd(t):
        y = 4.0 - 3.3 * min(t, 1.0) ** 1.15 - (.25 * ez(t, 1.0, 1.8)); c.location = (.12 * sin(5 * t), y, 0); c.rotation_euler = (0, 0, rad(-90) + .12 * sin(5 * t + 1))
        act(b, bk, t); act(p, pk, t); C(t, .02 * math.exp(-6 * (t - .95)) if t > .95 else 0)
        for o, p0, v, w in rolls:
            u = t - .95
            if u > 0: o.location = H.ballistic(p0, v, u, .1); o.rotation_euler = (w * min(u, .8), w * .6 * min(u, .8), 0)
    return upd


def _porch():
    outdoor("park", trees=False); house(0, 3.6); block("path", (12, 1.5, .02), mat("pathm", (226, 206, 170), .9), loc=(0, .6, .01), bevel=0)


@scene([(0.1, "b_hup2", "b", -5), (0.62, "m_good", "m", -5)], [(0.0, "s_steps2", -12)])
def carry_m():
    _porch(); b, p = buddy(), mom(); C = cam((0, -2.7, 1.2), (0, .6, .95), 29); bx = box("bx"); bg = box("bg", (.24, .2, .2))
    bk = [(0, dict(rz=48, expr="happy")), (.9, dict(expr="joy"))]; pk = [(0, dict(rz=48, expr="happy")), (.8, dict(turn=-25, look=(-.5, -.5)))]
    def upd(t):
        x = .42 * t - .35; act(b, bk, t, lambda t, s: dict(H.walk(t, 1.1, 22), x=x - .42, y=.5)); act(p, pk, t, lambda t, s: dict(H.walk(t, 1.0, 20), x=x + .42, y=.75)); C(t)
        for c, o, h, w in ((b, bg, .72, .13), (p, bx, .98, .22)):
            r = c.root.matrix_world; bpy.context.view_layer.update(); f = V((sin(rad(48)), -math.cos(rad(48)), 0)); q = c.root.location + f * (.33 * c.S) + V((0, 0, h)); o.location = q; o.rotation_euler = (0, 0, rad(48)); both(c, q + V((0, 0, -.04)), w, tuple(side_of(c)))
    return upd


@scene([(0.05, "d_strong", "d", -4), (0.95, "b_whoa2", "b", -4)], [(0.0, "s_heavy", -8)])
def carry_d():
    _porch(); b, p = buddy(), dad(); C = cam((0.05, -4.1, 1.8), (0.1, .6, 1.82), 29); st = empty("stk"); z = 0
    for i, s in enumerate(((.56, .46, .34), (.5, .42, .32), (.5, .4, .3), (.42, .36, .28))):
        o = box(f"b{i}", s); o.parent = st; o.location = (.03 * (-1) ** i, 0, z + s[2] / 2); o.rotation_euler = (0, 0, .15 * (-1) ** i); z += s[2]
    b.root.parent = st
    bk = [(0, dict(x=0, y=0, z=seat(z), rz=0, **SIT, expr="joy", aL=(10, 120, 20), aR=(10, 150, 20))), (.65, dict(expr="shock"))]
    pk = [(0, dict(rz=15, expr="joy", aL=(20, 60, 120), aR=(172, 6, 6))), (.7, dict(expr="happy"))]
    def upd(t):
        x = .45 * t - .5; act(p, pk, t, lambda t, s: dict({k: v for k, v in H.walk(t, 1.1, 24).items() if k[0] in "lz"}, x=x, y=.6)); st.location = H.wpos(p.hand["R"]) + V((0, 0, .02)); st.rotation_euler = (0, .10 * sin(6.5 * t), 0); act(b, bk, t); C(t)
    return upd


@scene([(0.15, "m_eat2", "m", -5), (1.2, "b_eww", "b", -4)], [(0.55, "s_plate", -10)])
def meal_m():
    S3.kitchen(fridge=False, table_h=.62); b, p = buddy(), mom(); C = cam((0, -1.95, 1.3), (0.02, .5, 1.0), 28); pl = S3.plate("pl", .17); pl.scale = (1.3,) * 3
    for i in range(6): o = broccoli(f"bc{i}", pl); o.location = (.07 * math.cos(i * 1.05), .07 * sin(i * 1.05), .03)
    bk = [(0, dict(x=-.38, y=.68, rz=10, expr="happy", look=(.6, .2), **CHEER)), (.55, dict(look=(.2, -.8))), (.65, dict(**REST)), (.95, dict(expr="sad", nod=12)), (1.35, dict(turn=-22))]
    pk = [(0, dict(x=.42, y=.82, rz=-22, expr="happy", look=(-.5, -.3))), (1.0, dict(expr="joy", tilt=-6))]
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); pl.location = lerp((.3, .3, 1.05), (-.3, .1, .64), ez(t, .05, .55))
        if t < .75: H.reach(p, "L", pl.location + V((.2, .05, 0)))
    return upd


@scene([(0.0, "d_hup", "d", -4), (1.0, "b_mmph", "b", -4), (1.45, "d_laugh2", "d", -6)], [(0.35, "s_flip", -8), (0.98, "s_splat", -3)])
def meal_d():
    S3.kitchen(fridge=False, table_h=.62); b, p = buddy(), dad(); C = cam((0, -2.15, 1.4), (0.02, .5, 1.15), 28); pan = empty("pan"); cyl("pn", .13, .15, .04, mat("panm", (50, 52, 60), .35, metal=.5), pan, seg=28); block("pnh", (.25, .035, .025), mat("ink", (40, 34, 40), .6), pan, (.25, 0, .03), bevel=.008)
    ck = cyl("ck", .15, .15, .025, mat("pancake", (220, 160, 80), .6), seg=30); pl = S3.pancakes("pc", 9); pl.location = (.05, .08, .62); pl.scale = (1.35,) * 3
    bk = [(0, dict(x=-.42, y=.68, rz=14, expr="joy", look=(.6, .3))), (.4, dict(expr="happy", look=(.3, 1), nod=-14)), (.9, dict(nod=0, expr="shock")), (1.0, dict(**CHEER))]
    pk = [(0, dict(x=.45, y=.82, rz=-22, expr="joy")), (.9, dict(expr="shock", look=(-.8, -.4))), (1.45, dict(expr="joy"))]
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); h = 1.12 - .12 * ez(t, .1, .28) + .3 * ez(t, .28, .38) - .18 * ez(t, .4, .6); pan.location = (.22, .32, h); H.reach(p, "L", pan.location + V((.3, 0, .02)))
        bpy.context.view_layer.update(); fc = b.neck.matrix_world @ V((0, -.235, .24))
        if t < .37: ck.location = pan.location + V((0, 0, .035)); ck.rotation_euler = (0, 0, 0)
        elif t < .99: ck.location = arc((.22, .32, 1.33), fc, t, .37, .62); u = seg(t, .37, .99); ck.rotation_euler = (rad(90) * u + 2 * math.pi * u, 0, 0)
        else: ck.location = fc - V((0, 0, .06 * ez(t, 1.1, 1.8))); ck.rotation_euler = (rad(90) + b.neck.rotation_euler.x, 0, rad(14))
    return upd


# ================================================================ 2. PARK DAY
_G = {}
def grab(c, side, p, t, out=0.0):
    """reach() that starts from the previous frame's arm pose, so elbows never jump between solutions."""
    k = c.root.name + side; g = _G.get(k) if t > 0 else None; r = H.reach(c, side, p, prefer_out=g[1] if g and out is None else (out or 0), **(dict(guess=g[:3]) if g else {})); _G[k] = r


def _drive(p, speed, bk, pk, hump_t=None, steer=lambda t: 0.0, C=None):
    """Both sit inside a closed family car (belts on). The body rides on its springs; the hump lifts the front axle first, then the rear."""
    HY = PC.AX_F - speed * hump_t if hump_t else None; mv = PC.road(hump_at=HY); car = PC.Car(); z = PC.hump(HY) if hump_t else lambda y: 0.0
    R = PC.ride(speed, lambda d, y: z(y - d), steer, rough=.004 if speed < 8 else .010); b = buddy(); C = C or cam((-.45, -6.0, 1.75), (.02, .1, 1.38), 42)
    b.root.parent = car.body; p.root.parent = car.body; PC.belt(b, -1); PC.belt(p, 1); S = dict(lL=(84, 62), lR=(84, 62), ground=False)
    B0 = dict(x=-.42, y=PC.SEAT_Y + .06, z=seat(PC.SEAT_Z + .07), rz=0, **S); P0 = dict(x=.42, y=PC.SEAT_Y + .06, z=seat(PC.SEAT_Z - .06, p.S), rz=0, **S)
    block("boost", (.5, .46, .08), mat("boostm", (80, 140, 210), .8), car.body, (-.42, PC.SEAT_Y, PC.SEAT_Z + .035), bevel=.03)
    bk = [(0, dict(B0, **bk[0][1]))] + bk[1:]; pk = [(0, dict(P0, **pk[0][1]))] + pk[1:]
    def upd(t):
        r = R(t); st = steer(t); mv.location = (0, r["dist"], 0); car.set(r["dist"], r["heave"], r["pitch"], r["roll"], st, r["zf"], r["zr"], r["swing"]); q = r["seat"]; n = -r["pitch"] * 160
        act(b, bk, t, lambda t, s: dict(z=B0["z"] + max(q, -.03) * 1.25, nod=s.get("nod", 0) + n * 1.2, side=-r["roll"] * 90)); act(p, pk, t, lambda t, s: dict(z=P0["z"] + max(q, -.03), nod=s.get("nod", 0) + n, side=-r["roll"] * 90)); C(t); bpy.context.view_layer.update()
        for h, a in (("L", 200), ("R", -20)): grab(p, h, car.wheel.matrix_world @ V((.185 * math.cos(rad(a)), .185 * math.sin(rad(a)), .03)), t)
    return upd


@scene([(0.2, "m_hum", "m", -6), (0.95, "b_yawn", "b", -5)], [(0.0, "s_carslow", -14)])
def car_m():
    return _drive(mom(), 4.5, [(0, dict(expr="neutral", look=(-.5, 0))), (.7, dict(expr="sleepy", tilt=9)), (1.0, dict(nod=10))], [(0, dict(expr="content")), (.9, dict(expr="happy", look=(-.3, 0)))], steer=lambda t: .06 * sin(2.2 * t))


@scene([(0.0, "d_yeehaw", "d", -4), (0.72, "b_scream2", "b", -5)], [(0.0, "s_carfast", -9), (0.62, "s_thump", -9)])
def car_d():
    """Dad takes the speed hump far too fast: nose up, everyone floats against the belts, then the springs settle."""
    return _drive(dad(), 15.0, [(0, dict(expr="worried", look=(.2, 0), aL=(48, 14, 60), aR=(48, 14, 60))), (.6, dict(expr="shock")), (.66, dict()), (.86, dict(aL=(150, 14, 25), aR=(150, 14, 25), _e="out")), (1.3, dict(aL=(120, 16, 50), aR=(120, 16, 50))), (1.35, dict(expr="joy"))], [(0, dict(expr="joy")), (.62, dict(expr="shock")), (1.0, dict(expr="joy"))], hump_t=.6, steer=lambda t: .16 * sin(4.2 * t))


def _swing(d, C, t2=None):
    outdoor("park"); pv = swing(.15, .7); b = buddy(); b.root.parent = pv
    return pv, b, dict(x=0, y=0, z=-1.78 + seat(0), rz=90, **SIT, aL=(35, 32, 105), aR=(35, 32, 105))


@scene([(0.25, "b_giggle2", "b", -4), (1.0, "m_wee", "m", -5)])
def swing_m():
    pv, b, B0 = _swing(0, 0); p = mom(); C = cam((-.1, -3.2, 1.25), (-.12, .7, 1.12), 31)
    bk = [(0, dict(B0, expr="happy", turn=-35)), (.5, dict(expr="joy"))]; pk = [(0, dict(x=-1.0, y=.72, rz=68, expr="happy", **FWD)), (.35, dict(aL=(85, 0, 5), aR=(85, 0, 5), lean=8)), (.9, dict(lean=0, aL=(45, 0, 40), aR=(45, 0, 40))), (1.0, dict(expr="joy")), (1.7, dict(aL=(80, 0, 5), aR=(80, 0, 5)))]
    def upd(t): pv.rotation_euler = (0, rad(11 * math.cos(2.42 * t + .1)), 0); act(b, bk, t); act(p, pk, t); C(t)
    return upd


@scene([(0.0, "d_push", "d", -4), (0.5, "b_spinscream", "b", -4)], [(0.4, "s_spinwhoosh", -8)])
def swing_d():
    pv, b, B0 = _swing(0, 0); p = dad(); C = cam((-.1, -4.6, 1.9), (-.05, .7, 1.75), 30, (-.45, -6.6, 2.3), (-.4, .7, 2.25), .75)
    bk = [(0, dict(B0, expr="happy", turn=-35)), (.42, dict(expr="shock"))]; pk = [(0, dict(x=-1.15, y=.72, rz=68, expr="joy", aL=(60, 0, 60), aR=(60, 0, 60), lean=-10)), (.3, dict(lean=-14)), (.42, dict(lean=18, aL=(95, 0, 0), aR=(95, 0, 0), _e="out")), (.9, dict(lean=0, x=-2.45, look=(.8, 1), nod=-12, aL=(-25, 45, 95), aR=(-25, 45, 95)))]
    def upd(t):
        a = 14 + 4 * ez(t, 0, .3) if t < .36 else 18 - 760 * (seg(t, .36, 1.8) ** 1.05); pv.rotation_euler = (0, rad(a), 0); act(b, bk, t); act(p, pk, t); C(t)
    return upd


@scene([(0.15, "b_hehe2", "b", -4), (1.0, "m_wee", "m", -5)], [(0.85, "s_creak", -14)])
def see_m():
    outdoor("park"); pv = seesaw(0, .7); b, p = buddy(), mom(); C = cam((0, -4.2, 1.2), (0, .7, 1.0), 30); b.root.parent = pv; p.root.parent = pv
    S = dict(lL=(75, 60), lR=(75, 60), ground=False); bk = [(0, dict(x=-1.22, y=0, z=seat(.035), rz=70, turn=-38, expr="happy", **S)), (.4, dict(expr="joy"))]; pk = [(0, dict(x=1.2, y=0, z=seat(.035, p.S), rz=-70, turn=38, expr="happy", **S)), (.9, dict(expr="joy"))]
    def upd(t):
        pv.rotation_euler = (0, rad(9 * math.cos(2 * math.pi * t / 1.8)), 0); act(b, bk, t); act(p, pk, t); C(t); bpy.context.view_layer.update()
        for c, s in ((b, -1), (p, 1)):
            for h, q in (("L", -.1 * s), ("R", .1 * s)): H.reach(c, h, pv.matrix_world @ V((s * .85, q, .34)))
    return upd


@scene([(0.0, "d_ahh", "d", -5), (0.42, "b_yelp", "b", -4), (1.2, "d_munch", "d", -7)], [(0.36, "s_thump", -4)])
def see_d():
    outdoor("park"); pv = seesaw(0, .7); b, p = buddy(), dad(); C = cam((0, -4.2, 1.4), (0, .7, 1.2), 30); b.root.parent = pv; sw, _ = S3.layer("sand", "bread"); sw.scale = (1, 1, 2)
    S = dict(lL=(75, 60), lR=(75, 60), ground=False); bk = [(0, dict(x=-1.22, y=0, z=seat(.035), rz=70, turn=-38, expr="happy", **S)), (.38, dict(expr="shock")), (1.0, dict(expr="worried", look=(.3, -.6), nod=8))]
    pk = [(0, dict(x=1.22, y=.7, rz=-60, expr="happy", ground=False, lL=(0, 0), lR=(0, 0))), (.34, dict(rz=-35, lL=(80, 40), lR=(80, 40), _e="in")), (.75, dict(expr="content")), (1.15, dict(aR=(95, -25, 95)))]
    def upd(t):
        a = -14 + 0 * t if t < .22 else -14 + 32 * seg(t, .22, .36) ** 2; a += (3 * math.exp(-5 * (t - .36)) * sin(22 * (t - .36)) if t > .36 else 0); pv.rotation_euler = (0, rad(a), 0)
        kick = 16 * sin(9 * t) if t > .8 else 0; act(b, bk, t, lambda t, s: dict(z=seat(.035) + hop(t, .36, .34), lL=(75 + kick, 40 - kick), lR=(75 - kick, 40 + kick)))
        tz = .55 - 1.22 * sin(rad(a)) + .04; act(p, pk, t, lambda t, s: dict(z=.12 + (seat(tz, p.S) - .12) * ez(t, .0, .34) if t < .36 else seat(tz, p.S))); C(t, .03 * math.exp(-8 * (t - .36)) if t > .36 else 0)
        if t < 1.0: H.reach(p, "R", V((1.0, .3, .95)))
        sw.location = H.wpos(p.hand["R"]) + V((0, -.03, .06)); sw.rotation_euler = (rad(70), 0, 0); bpy.context.view_layer.update()
        for h, q in (("L", .1), ("R", -.1)): H.reach(b, h, pv.matrix_world @ V((-.85, q, .34)))
    return upd


def _lake():
    sky(); w = Water(); block("shore", (60, 6, .6), S2.mat_grass(), loc=(0, 18, .1), bevel=.2); _trees([(-5, 17), (-2.5, 18), (0, 17), (2.6, 18), (5, 17)], h=5); return w, boat()


def _boatpose(b, p):
    T = dict(lL=(88, 115), lR=(88, 115), ground=False); return dict(x=-.6, y=.06, z=seat(.33), rz=48, **T), dict(x=.42, y=.1, z=seat(.33, p.S), rz=48, **T)


@scene([(0.6, "m_gotit", "m", -5), (1.15, "b_yay3", "b", -4)], [(0.5, "s_plip", -8)])
def fish_m():
    w, bo = _lake(); b, p = buddy(), mom(); C = cam((.4, -3.5, 1.35), (.36, .7, 1.05), 29); b.root.parent = bo; p.root.parent = bo; B, P = _boatpose(b, p); r = rod(); ln = line("ln"); f = fish("fi", 1.15)
    bk = [(0, dict(B, expr="happy", look=(.8, 0))), (.7, dict(expr="joy")), (.9, dict(**CHEER))]; pk = [(0, dict(P, expr="happy", look=(.5, -.4))), (.6, dict(expr="joy"))]
    def upd(t):
        w.update(t); bo.location = (0, .7, .03 * sin(2 * t)); bo.rotation_euler = (.02 * sin(2.2 * t), .015 * sin(1.7 * t), 0); act(b, bk, t); act(p, pk, t); C(t)
        a = rad(34 - 16 * ez(t, .4, .75)); r.location = (.72, .42, .98); r.rotation_euler = (0, a, rad(-20)); H.reach(p, "L", (.72, .42, .9)); H.reach(p, "R", (.7, .44, .8)); bpy.context.view_layer.update(); tip = r.matrix_world @ V((0, 0, 1.43))
        fp = V((tip.x + .02, tip.y, -.25 + (tip.z - .42 + .25) * ez(t, .45, .85))); ln(tip, fp + V((0, 0, .1))); f.location = fp; f.rotation_euler = (0, rad(-90) + .3 * sin(16 * t), 0)
    return upd


@scene([(0.0, "d_grr", "d", -4), (0.65, "b_scream3", "b", -4), (0.75, "d_whoa", "d", -6)], [(0.6, "s_boatzoom", -5)])
def fish_d():
    w, bo = _lake(); b, p = buddy(), dad(); C = cam((.4, -3.7, 1.4), (.38, .7, 1.05), 28); b.root.parent = bo; p.root.parent = bo; B, P = _boatpose(b, p); r = rod(); ln = line("ln"); D = [H.Debris(f"sp{i}", mat("spray", (235, 248, 255), .3), 12, i, .05, 1.6, (1.0, 3.2), .55) for i in range(5)]
    bk = [(0, dict(B, expr="happy", look=(.8, 0))), (.55, dict(expr="shock")), (.62, dict(**UP))]; pk = [(0, dict(P, expr="angry", lean=-10)), (.55, dict(expr="shock", lean=16, _e="snap"))]
    def upd(t):
        u = max(0, t - .6); dx = 1.3 * u * u; w.update(t + 3 * u); bo.location = (min(dx, .5) if t < 1.25 else .5 + 4.5 * (t - 1.25) ** 1.6, .7, .03 * sin(3 * t) + .1 * ez(t, .6, .9)); bo.rotation_euler = (.03 * sin(9 * t), rad(-13) * ez(t, .58, .85), 0); act(b, bk, t); act(p, pk, t); C(t, .012 if t > .6 else 0)
        m = bo.matrix_world; bpy.context.view_layer.update(); g = m @ V((.74, -.28, 1.0)); r.location = g; r.rotation_euler = (0, rad(62 + 6 * sin(20 * t)), rad(-10)); H.reach(p, "L", g + V((0, 0, -.08))); H.reach(p, "R", g + V((-.05, .03, -.18))); bpy.context.view_layer.update(); tip = r.matrix_world @ V((0, 0, 1.43)); ln(tip, (tip.x + 1.5, .2, -.1))
        for i, d in enumerate(D): d.update(t, .6 + i * .22, bo.location + V((1.2, -.3, .05)))
    return upd


# ================================================================ 3. BEACH DAY
def _pool():
    sky(); w = Water(amp=.035, col=(60, 185, 215)); block("isl", (14, 4, .5), S2.mat_noise("sandb", (222, 186, 128), (240, 210, 156), 30, .95, .4), loc=(2, 16, .1), bevel=.2)
    for x in (-1.5, 1.2, 4): palm(x, 15.5)
    return w


def palm(x, y, h=4):
    for i in range(7): cyl(f"pa{x}{i}", .16 - .01 * i, .13 - .01 * i, h / 7 + .02, mat("palmt", (170, 120, 76), .9), None, (x + .05 * i * i * .4, y, i * h / 7), seg=10)
    for i in range(8):
        a = i * .785; block(f"pal{x}{i}", (1.5, .34, .03), mat("palml", (70, 160, 80), .6), loc=(x + .72 + .62 * math.cos(a), y + .62 * sin(a), h - .12), rot=(0, rad(24), a), bevel=.01, seg=1)


@scene([(0.3, "b_giggle3", "b", -4), (1.0, "m_wee2", "m", -5)], [(0.0, "s_lap", -12)])
def pool_m():
    w = _pool(); b, p = buddy(), mom(); C = cam((0, -2.5, 1.1), (0, .6, .5), 30); rg = ring("rg"); bk = [(0, dict(x=-.35, y=.4, rz=18, expr="happy", aL=(30, 75, 30), aR=(30, 75, 30), ground=False)), (.3, dict(expr="joy"))]; pk = [(0, dict(x=.48, y=.65, rz=-30, expr="happy", ground=False, look=(-.5, -.4)))]
    def upd(t): w.update(t); z = w.h(-.35, .4, t) + .03 * sin(3.4 * t); act(b, bk, t, lambda t, s: dict(z=-.62 + z, tilt=5 * sin(3.4 * t))); act(p, pk, t, lambda t, s: dict(z=-.95)); rg.location = (-.35, .4, .05 + z); rg.rotation_euler = (.05 * sin(3 * t), .05 * sin(2.4 * t), t * .15); H.reach(p, "L", rg.location + V((.4, .05, .08))); H.reach(p, "R", rg.location + V((.33, .3, .1))); C(t)
    return upd


@scene([(0.0, "d_cannon", "d", -3), (0.85, "b_scream4", "b", -4)], [(0.72, "s_bigsplash", -1)])
def pool_d():
    w = _pool(); b, p = buddy(), dad(); C = cam((0, -3.6, 1.7), (0, .8, 1.25), 29); rg = ring("rg"); w.rip = (.55, 1.0, .72, .5)
    D = [H.Debris(f"sp{i}", mat("spray", (225, 246, 255), .3), 26, i, .075, 2.0, (2.5, 6.5), 1.0) for i in range(3)]; col = blob("wc", .5, mat("spray", (225, 246, 255), .3), scale=(1, 1, 2.2), noise=.35, seed=3)
    bk = [(0, dict(x=-.42, y=.4, rz=18, expr="happy", look=(.6, .8), aL=(30, 75, 30), aR=(30, 75, 30), ground=False)), (.5, dict(expr="shock")), (.8, dict(**UP)), (1.45, dict(expr="joy"))]; pk = [(0, dict(rz=-35, expr="joy", lL=(125, 130), lR=(125, 130), aL=(65, -5, 60), aR=(65, -5, 60), ground=False, lean=15))]
    def upd(t):
        w.update(t); q = arc((1.5, 1.4, 2.6), (.55, 1.0, -.9), t, 0, .8); up2 = ez(t, 1.25, 1.55); act(p, pk, t, lambda t, s: dict(x=q.x, y=q.y, z=q.z) if t < .82 else dict(x=.62, y=1.0, z=-1.9 + .95 * up2, lean=0, **CHEER)); show(p.root, t < .8 or t > 1.25)
        up = hop(t, .76, .92) * 1.05; z = w.h(-.42, .4, t); act(b, bk, t, lambda t, s: dict(z=-.62 + z + up, side=14 * sin(7 * max(0, t - .76)) * (t < 1.68))); rg.location = (-.42, .4, .05 + z + up); rg.rotation_euler = (.3 * min(up, 1), .2 * min(up, 1), t)
        for d in D: d.update(t, .73, (.55, 1.0, 0))
        k = ez(t, .7, .88) * (1 - ez(t, 1.0, 1.35)); show(col, k > .02); col.location = (.55, 1.0, .2); col.scale = (k + .01,) * 3; C(t, .03 * math.exp(-5 * (t - .74)) if t > .74 else 0)
    return upd


KN = dict(lL=(80, 150), lR=(80, 150))   # kneeling / sitting on the heels


@scene([(0.75, "m_tada", "m", -5), (0.95, "b_yay4", "b", -4)], [(0.45, "s_sandpat", -9)])
def castle_m():
    outdoor("beach"); top = pillar_castle(0, .15); b, p = buddy(), mom(); C = cam((0, -1.9, .95), (0, .4, .62), 29); fl = flag("fl", (0, 0, 0)); bk = [(0, dict(x=-.5, y=.35, rz=38, expr="happy", look=(.5, -.6), nod=10, **KN)), (.75, dict(expr="joy")), (.9, dict(**CHEER))]; pk = [(0, dict(x=.52, y=.5, rz=-32, expr="happy", look=(-.5, -.6), nod=8, **KN)), (.75, dict(expr="joy"))]
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); fl.location = lerp((.18, .1, .85), top, ez(t, .1, .5)); fl.rotation_euler = (0, 0, .1 * sin(8 * t))
        if t < .7: H.reach(p, "L", fl.location + V((.03, 0, .12)))
    return upd


@scene([(0.1, "d_proud", "d", -4), (0.8, "b_king", "b", -3)], [(0.0, "s_reveal", -10)])
def castle_d():
    outdoor("beach"); top = pillar_castle(-.1, .9, True); b, p = buddy(), dad(); C = cam((-.1, -.95, .5), (-.1, .8, .02), 28, (.14, -3.7, 1.7), (.1, .8, 1.25), .6); crown(b.neck); bk = [(0, dict(x=top.x, y=top.y, z=top.z, rz=0, expr="smug", **HIPS)), (.75, dict(expr="joy", aR=(165, 18, 10))), (1.2, dict(aR=(165, 40, 10))), (1.6, dict(aR=(165, 5, 10)))]; pk = [(0, dict(x=1.28, y=.4, rz=-18, expr="joy", aL=(60, 75, 5), aR=(-25, 45, 95)))]
    def upd(t): act(b, bk, t); act(p, pk, t); C(t)
    return upd


def _mound(b, x, y, head=True):
    M = S2.mat_noise("castm", (214, 174, 114), (234, 198, 140), 30, .95, .4); return M


@scene([(0.15, "b_tickle", "b", -4), (1.05, "m_allset", "m", -5)], [(0.35, "s_sandpat", -9), (0.8, "s_sandpat", -11)])
def bury_m():
    outdoor("beach"); b, p = buddy(), mom(); C = cam((-.05, -2.4, 1.4), (-.08, .5, .55), 28); L = lie(b, -.35, .3, .02, 90); M = _mound(b, 0, 0); mo = blob("mo", .3, M, None, (.18, .3, .14), (1.75, 1.05, 1.05), .12, 3); bk = [(0, dict(L, expr="joy", nod=30)), (1.2, dict(expr="happy"))]; pk = [(0, dict(x=.4, y=.95, rz=-10, expr="happy", look=(-.4, -.7), nod=16, lean=14, **KN)), (1.0, dict(expr="joy"))]
    b.lie.rotation_euler = (rad(-90), rad(-42), rad(90))
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); k = 1 - .06 * max(0, sin(7 * t)); mo.scale = (1 / k, 1, k)
        H.reach(p, "L", (.1, .35, .42 + .12 * max(0, sin(7 * t + 3.1)))); H.reach(p, "R", (.42, .35, .38 + .12 * max(0, sin(7 * t))))
    return upd


@scene([(0.1, "d_flex", "d", -4), (0.8, "b_grr", "b", -3)])
def bury_d():
    """Dad sculpts Buddy a giant body-builder body out of sand."""
    outdoor("beach"); b, p = buddy(), dad(); M = _mound(b, 0, 0); C = cam((0, -2.5, 1.15), (0, .7, .85), 30, (.18, -3.3, 1.3), (.22, .7, .98), .9); X, Y = -.3, .9
    b.root.location = (X, Y, 0)
    blob("ch", .36, M, None, (X, Y + .08, .52), (1.35, .8, 1.0), .05, 1)
    for s in (-1, 1):
        blob(f"pe{s}", .19, M, None, (X + s * .2, Y - .2, .72), (1.1, .6, .8), .05, 2); blob(f"sh{s}", .2, M, None, (X + s * .56, Y, .74), noise=.05); blob(f"bi{s}", .17, M, None, (X + s * .84, Y - .02, .78), (1.25, 1, 1), .05); blob(f"fa{s}", .13, M, None, (X + s * .98, Y - .02, 1.02), (.85, .85, 1.5), .05); blob(f"fi{s}", .13, M, None, (X + s * .95, Y - .02, 1.24), noise=.08); blob(f"th{s}", .24, M, None, (X + s * .24, Y - .05, .1), (1, 1, .9), .05)
        for k in range(3): blob(f"ab{s}{k}", .085, M, None, (X + s * .09, Y - .23, .28 + k * .13), (1.05, .5, .75), .04)
    bk = [(0, dict(x=X, y=Y + .1, z=-.04, rz=0, expr="happy", look=(.4, 0), aL=(0, 0, 0), aR=(0, 0, 0))), (.7, dict(expr="angry")), (1.5, dict(expr="smug"))]; pk = [(0, dict(x=1.12, y=.85, rz=-12, expr="joy", aL=(10, 85, 95, 90), aR=(10, 85, 95, 90)))]
    def upd(t): act(b, bk, t); act(p, pk, t, lambda t, s: dict(crouch=0, z=.0, lL=(10 + 8 * sin(9 * t), 20 + 16 * sin(9 * t)), lR=(10 + 8 * sin(9 * t), 20 + 16 * sin(9 * t)))); C(t)
    return upd


def _stand():
    outdoor("beach")


@scene([(0.2, "m_one", "m", -5), (1.05, "b_aww2", "b", -5)], [(0.62, "s_plopsmall", -9)])
def ice_m():
    _stand(); b, p = buddy(), mom(); C = cam((0, -2.0, 1.2), (.04, .5, 1.0), 31); co = PI.cone("co"); co.scale = (1.7,) * 3; sc = PI.scoop("sc", 1, .066); tl = PI.scooper("tl", .078)
    bk = [(0, dict(x=-.44, y=.42, rz=8, expr="joy", look=(.5, 0))), (.6, dict(look=(.5, -.5), expr="happy")), (1.05, dict(expr="sad", nod=8, look=(.5, -.6)))]; pk = [(0, dict(x=.47, y=.63, rz=-25, expr="happy", look=(-.5, -.3)))]; T = V((-.12, .19, .86)); TOP = T + V((0, 0, .047))
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); co.location = T; H.reach(b, "R", T + V((.02, -.085, -.12))); a = ez(t, .05, .5); up = ez(t, .72, 1.05)
        s0 = lerp((.16, .12, 1.18), TOP + V((0, 0, .085)), a); q = s0 + V((.10, 0, -.02)) * up; tl.location = q + V((0, 0, .012)); tl.rotation_euler = (0, rad(-12 - 22 * up), rad(62)); bpy.context.view_layer.update(); grab(p, "L", tl.matrix_world @ V((.2, 0, .02)), t, None)
        dz = 4.9 * max(0, t - .55) ** 2; z = max(TOP.z, s0.z - dz); ld = .55 + math.sqrt(.085 / 4.9); k = .10 * math.exp(-9 * (t - ld)) * math.cos(24 * (t - ld)) if t > ld else 0; sc.location = (s0.x, s0.y, z - .066 * k * .6); sc.scale = (1 + .6 * k, 1 + .6 * k, 1 - k); sc.rotation_euler = (0, 0, .6)
    return upd


@scene([(0.0, "d_more", "d", -4), (0.65, "b_wow2", "b", -4)], [(0.32 + .13 * i, "s_plopsmall", -11) for i in range(0, 11, 2)])
def ice_d():
    _stand(); b, p = buddy(), dad(); C = cam((0, -2.05, 1.3), (0, .5, 1.07), 29, (0, -2.7, 1.6), (0, .5, 1.46), 1.7); co = PI.cone("co"); co.scale = (1.8,) * 3; N, R = 11, .088; STEP = .118; S = [PI.scoop(f"s{i}", i, R * (1 - .012 * i), first=i == 0) for i in range(N)]; top = PI.topping("top", R * .88); tl = PI.scooper("tl", .096); tb = PI.tub("tb"); tb.scale = (1.25,) * 3
    bk = [(0, dict(x=-.46, y=.42, rz=8, expr="joy", look=(.5, 0))), (.6, dict(expr="shock", look=(.4, 1), nod=-8)), (1.4, dict(nod=-16))]; T = V((-.13, .19, .84)); Z0 = T.z + .055; pk = [(0, dict(x=.52, y=.5, rz=-10, expr="joy", look=(-.4, -.3))), (1.3, dict(nod=-10, look=(-.5, .8)))]; PR, TF = .13, .22; TB = V((.60, .06, .86)); LAST = .1 + (N - 1) * PR
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); lean = lambda i: .0011 * i * i * sin(5.2 * t) * seg(t, .5, 1.3); co.location = T; H.reach(b, "R", T + V((.02, -.09, -.13))); tb.location = TB; H.reach(p, "R", TB + V((.2, .05, .1)))
        c = ((t - .1) / PR) % 1 if t < LAST + .02 else 0; dip = .5 - .5 * math.cos(2 * math.pi * c); hd = lerp((.26, .10, 1.24), (.43, .06, 1.17), dip); hd = lerp(hd, (.30, .06, 1.12), ez(t, LAST + .06, LAST + .3)); tl.location = hd; tl.rotation_euler = (0, rad(-25 + 45 * dip), rad(62)); bpy.context.view_layer.update(); grab(p, "L", tl.matrix_world @ V((.22, 0, .02)), t)
        for i, o in enumerate(S):
            t0 = .1 + i * PR; show(o, t >= t0 - .03); E = V((T.x + lean(i), T.y, Z0 + i * STEP * (1 - .006 * i))); o.location = hd + V((0, 0, -.02)) if t < t0 else arc((.26, .10, 1.24), E, t, t0, TF); u = t - t0 - TF; k = .16 * math.exp(-10 * u) * math.cos(26 * u) if u > 0 else 0
            if u > 0: o.location = E - V((0, 0, .5 * k * R))
            o.scale = (1 + .5 * k, 1 + .5 * k, 1 - k); o.rotation_euler = (0, 3.2 * max(0, 1 - seg(t, t0, t0 + TF)) if t >= t0 else 0, i * 1.9)
        for q in range(5):   # the melt only starts running once the first scoop sits on the cone
            for h in range(7): bpy.data.objects[f"s0d{q}{h}"].scale = (max(.001, ez(t, .38 + .13 * h, .52 + .13 * h)),) * 3
        L = S[-1]; top.location = L.location; top.rotation_euler = L.rotation_euler; top.scale = L.scale; show(top, t >= LAST - .03)
    return upd


# ================================================================ 4. SPORTS DAY
def _bike(p):
    outdoor("park"); block("pth", (30, 1.6, .02), mat("pathm", (226, 206, 170), .9), loc=(0, .6, .01), bevel=0); bk, wh = bike(); b = buddy(); b.root.parent = bk; return bk, wh, b, dict(x=-.14, y=0, z=seat(.53), rz=90, ground=False)


def _pedal(bk, wh, b, x):
    a = x / .22
    for w in wh: w.rotation_euler = (0, a, 0)
    bpy.context.view_layer.update()
    for s, q in (("L", .2), ("R", -.2)): H.reach(b, s, bk.matrix_world @ V((.25, q, .82)))
    return dict(lL=(62 + 22 * sin(a * .6), 75 + 15 * sin(a * .6 + 1)), lR=(62 - 22 * sin(a * .6), 75 - 15 * sin(a * .6 + 1)))


@scene([(0.15, "m_slow", "m", -5), (0.95, "b_giggle2", "b", -5)])
def bike_m():
    p = mom(); bi, wh, b, B0 = _bike(p); C = cam((-.1, -2.7, 1.15), (0, .6, .95), 30, (.35, -2.7, 1.15), (.45, .6, .95)); bk = [(0, dict(B0, expr="happy", turn=-30)), (.9, dict(expr="joy"))]; pk = [(0, dict(rz=62, expr="happy", look=(.4, -.3)))]
    def upd(t):
        x = -.05 + .34 * t; bi.location = (x + .15, .6, 0); l = _pedal(bi, wh, b, x); act(b, bk, t, lambda t, s: l); _pedal(bi, wh, b, x); act(p, pk, t, lambda t, s: dict({k: v for k, v in H.walk(t, .8, 16).items() if k[0] in "lz"}, x=x - .62, y=.85)); H.reach(p, "R", (x - .08, .42, .72)); H.reach(p, "L", (x + .12, .78, 1.0)); C(t)
    return upd


@scene([(0.0, "d_go", "d", -4), (0.5, "b_scream2", "b", -4)], [(0.42, "s_zoom", -7)])
def bike_d():
    """One push from Dad and Buddy shoots away towards us, faster than he can steer."""
    p = dad(); bi, wh, b, B0 = _bike(p); C = cam((0, -3.0, 1.2), (0, 1.6, 1.0), 28); bi.rotation_euler = (0, 0, rad(-90)); bk = [(0, dict(B0, expr="happy", turn=0)), (.45, dict(expr="shock", _e="snap"))]; pk = [(0, dict(x=0.05, y=3.3, rz=0, expr="joy", aL=(70, 0, 50), aR=(70, 0, 50), lean=-6)), (.32, dict(lean=-10)), (.45, dict(lean=22, aL=(95, 0, 0), aR=(95, 0, 0), _e="out")), (.95, dict(lean=0, aL=(20, 8, 15), aR=(170, 14, 10))), (1.35, dict(aR=(170, 35, 10))), (1.7, dict(aR=(170, 5, 10)))]
    def upd(t):
        u = max(0, t - .42); d = 2.3 * u ** .9 if u else 0; y = 2.65 - d; x = -.32 * sin(5 * u) * min(1, u * 2); bi.location = (x, y, 0); bi.rotation_euler = (rad(10 * sin(9 * u)) * (u > 0), 0, rad(-90 + 14 * sin(9 * u))); l = _pedal(bi, wh, b, d); act(b, bk, t, lambda t, s: l); _pedal(bi, wh, b, d); act(p, pk, t); C(t, .006 if u else 0)
    return upd


def _court():
    outdoor("court"); hoop(.75, 1.3, 1.9); 
    for s in (-1, 1): block(f"ct{s}", (.06, 6, .01), mat("white", (248, 248, 246), .5), loc=(s * 1.9, 0, .005), bevel=0, seg=1)
    torus("ctc", 1.3, .03, mat("white", (248, 248, 246), .5), None, (.4, .6, 0), seg=48, rseg=4)


@scene([(0.15, "b_hup2", "b", -5), (1.15, "m_yay", "m", -4)], [(1.02, "s_swish2", -5)])
def hoop_m():
    _court(); b, p = buddy(), mom(); C = cam((0, -3.0, 1.45), (.05, .8, 1.28), 29); bl = ball("bl", .13, "basket"); bk = [(0, dict(x=-.6, y=.35, rz=48, expr="happy", look=(.6, .6), nod=-8, lL=(28, 56), lR=(28, 56))), (.25, dict(lL=(34, 66), lR=(34, 66))), (.38, dict(lL=(0, 0), lR=(0, 0), _e="out")), (1.05, dict(expr="joy")), (1.15, dict(**CHEER))]; pk = [(0, dict(x=.05, y=1.45, rz=0, expr="happy", look=(-.4, 0), aL=(70, -10, 70), aR=(70, -10, 70))), (1.05, dict(expr="joy"))]; R = V((.75, 1.3, 1.9))
    def upd(t):
        act(b, bk, t, lambda t, s: dict(z=hop(t, .4, .3))); clap = 10 * abs(sin(16 * t)) if t > 1.05 else 0; act(p, pk, t, lambda t, s: dict(aL=(75, -4 - clap, 60), aR=(75, -4 - clap, 60))); C(t); h = V((-.42, .15, .95 + .65 * ez(t, .22, .44)))
        if t < .46: bl.location = h; both(b, h, .12, tuple(side_of(b)))
        elif t < 1.08: bl.location = arc((-.42, .15, 1.62), R + V((0, 0, .05)), t, .46, .62)
        else: bl.location = V((R.x, R.y, max(.13, R.z + .05 - 1.2 * (t - 1.08) - 4.9 * (t - 1.08) ** 2)))
    return upd


@scene([(0.0, "d_hup", "d", -4), (0.72, "b_rawr2", "b", -3)], [(0.8, "s_dunk", -3)])
def hoop_d():
    """Dad is the elevator: he throws Buddy up for a slam dunk, and Buddy stays hanging on the rim."""
    _court(); b, p = buddy(), dad(); C = cam((.1, -3.0, 1.5), (.35, .8, 1.3), 29, (.1, -3.3, 1.75), (.45, .8, 1.62), .8); bl = ball("bl", .13, "basket"); R = V((.75, 1.3, 1.9)); bk = [(0, dict(rz=20, expr="happy", ground=False)), (.35, dict(expr="joy")), (.78, dict(expr="chomp")), (1.1, dict(expr="joy"))]; pk = [(0, dict(x=-.25, y=.95, rz=30, expr="joy", lL=(25, 50), lR=(25, 50))), (.3, dict(lL=(30, 60), lR=(30, 60))), (.45, dict(lL=(0, 0), lR=(0, 0), _e="out")), (1.0, dict(aL=(20, 145, 25), aR=(20, 145, 25)))]
    H0 = V((.05, .6, .75)); TOP = V((.72, .98, .48 + .3))
    def upd(t):
        act(p, pk, t); q = V((.05, .6, .42)) + V((0, 0, .5 * ez(t, .2, .45))) if t < .45 else lerp((.05, .6, .92), (.74, 1.0, .74), ez(t, .45, .78)) + V((0, 0, .55 * sin(math.pi * seg(t, .45, .82)))); sw = 14 * sin(6 * (t - .8)) * math.exp(-1.2 * (t - .8)) if t > .8 else 0
        act(b, bk, t, lambda t, s: dict(x=q.x, y=q.y, z=q.z, lL=(20 + sw * 1.5, 25), lR=(10 + sw * 1.5, 35), side=sw * .3))
        if t < .5:
            H.reach(p, "L", q + V((-.22, .1, .75))); H.reach(p, "R", q + V((.22, .1, .75)))
        if t < .82:
            h = q + V((.05, -.05, 1.5)); bl.location = h; both(b, h, .12, tuple(side_of(b)))
        else:
            bl.location = V((R.x, R.y, max(.13, 1.8 - 2.5 * (t - .82) - 4.9 * (t - .82) ** 2))); H.reach(b, "L", R + V((-.2, -.14, .0))); H.reach(b, "R", R + V((.2, -.14, .0)))
        C(t, .03 * math.exp(-7 * (t - .8)) if t > .8 else 0)
    return upd


def _field(win=False):
    outdoor("park", trees=not win); return house(.9, 4.2) if win else None


@scene([(0.1, "m_ready", "m", -5), (1.0, "b_yay2", "b", -4)], [(0.86, "s_batsoft", -6)])
def bat_m():
    _field(); b, p = buddy(), mom(); C = cam((0, -2.9, 1.3), (0, .8, .98), 29); bt = bat("bt"); bl = ball("bl", .06, "base"); bk = [(0, dict(x=-.55, y=.6, rz=40, expr="happy", look=(.8, 0), twist=25, turn=-32)), (.72, dict(twist=35, turn=-42)), (.92, dict(twist=-45, turn=20, _e="out")), (1.0, dict(expr="joy"))]; pk = [(0, dict(x=.72, y=.9, rz=-50, expr="happy", look=(-.7, 0), aL=(-30, 10, 10))), (.35, dict(aL=(-40, 10, 10))), (.52, dict(aL=(60, 5, 5))), (1.0, dict(expr="joy", **CHEER))]; HIT = V((-.12, .3, .8))
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); bat_hold(b, bt, t, .72, .9)
        if t < .5: bl.location = H.wpos(p.hand["L"])
        elif t < .87: bl.location = arc((.45, .55, .85), HIT, t, .5, .37)
        else: bl.location = H.ballistic(HIT, V((1.1, -.2, 2.6)), t - .87, .06)
    return upd


def bat_hold(b, bt, t, t0, t1):
    """Two-handed bat: cocked over the shoulder, then a flat swing through the ball."""
    u = ez(t, t0, t1); bpy.context.view_layer.update(); m = b.spine.matrix_world; g = m @ V((.12 * (1 - u) - .02, -.34, .3 - .05 * u)); d = (m.to_3x3() @ V((.45, .45, .9)).lerp(V((-.35, -1, .05)), u)).normalized(); bt.location = g; bt.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); H.reach(b, "R", g + d * .04); H.reach(b, "L", g - d * .06)


@scene([(0.0, "d_ready", "d", -5), (0.98, "b_uhoh2", "b", -4), (1.35, "d_whistle", "d", -7)], [(0.4, "s_bathard", -3), (0.86, "s_glass", -2)])
def bat_d():
    """Buddy's best hit ever goes through the window. Dad and Buddy both point at Grump."""
    w = _field(True); b, p, g = buddy(), dad(), grump(); C = cam((0, -3.0, 1.35), (.05, .9, 1.12), 29); bt = bat("bt"); bl = ball("bl", .06, "base"); HIT = V((-.2, .35, .85)); WN = V((.3, 3.98, 1.75))
    cr = empty("crk", None, WN + V((0, -.03, 0))); block("crh", (.5, .01, .5), mat("dark", (24, 30, 44), .9), cr, rot=(0, rad(20), 0), bevel=0, seg=1)
    for i in range(9): block(f"crl{i}", (.55, .012, .02), mat("white", (248, 248, 246), .5), cr, (.3 * math.cos(i * .7), -.004, .3 * sin(i * .7)), rot=(0, -i * .7, 0), bevel=0, seg=1)
    D = H.Debris("gls", mat("shard", (220, 240, 250), .1), 16, 4, .05, 1.4, (.2, 1.8), .9)
    bk = [(0, dict(x=-.62, y=.65, rz=40, expr="angry", look=(.8, 0), twist=35, turn=-42)), (.28, dict(twist=40, turn=-46)), (.42, dict(twist=-50, turn=20, _e="out")), (.5, dict(expr="joy")), (.88, dict(expr="shock", turn=30)), (1.3, dict(expr="whistle", rz=0, twist=0, turn=0, look=(-.8, .5)))]; pk = [(0, dict(x=.75, y=1.0, rz=-50, expr="happy", aL=(60, 5, 5))), (.5, dict(expr="joy", turn=40)), (.88, dict(expr="shock")), (1.3, dict(rz=0, turn=0, expr="whistle", look=(.8, .5)))]; gk = [(0, dict(x=.08, y=1.0, rz=0, expr="neutral")), (1.35, dict(expr="shock"))]
    def upd(t):
        act(b, bk, t); act(p, pk, t); act(g, gk, t); C(t); 
        if t < 1.25: bat_hold(b, bt, t, .28, .4)
        else: bt.location = (.05, .35, .05); bt.rotation_euler = (0, rad(90), .3); H.reach(b, "R", (-.2, .75, .72)); H.reach(p, "L", (.36, .85, .75))
        if t < .4: bl.location = lerp((.5, .6, .95), HIT, seg(t, 0, .4))
        else: bl.location = arc(HIT, WN, t, .4, .46); show(bl, t < .86)
        show(cr, t >= .86); D.update(t, .86, WN + V((0, -.1, 0)))
    return upd


@scene([(0.1, "m_kick", "m", -5), (0.95, "b_gotit", "b", -4)], [(0.42, "s_kicksoft", -7)])
def goal_m():
    outdoor("park"); goal(.1, 1.9); b, p = buddy(), mom(); C = cam((0, -3.3, 1.35), (0, .8, .95), 29); bl = ball("bl", .13, "soccer"); bk = [(0, dict(x=.2, y=1.55, rz=0, expr="happy", lL=(15, 30), lR=(15, 30), aL=(40, 40, 20), aR=(40, 40, 20))), (.9, dict(lL=(30, 60), lR=(30, 60))), (1.0, dict(expr="joy")), (1.2, dict(lL=(0, 0), lR=(0, 0)))]; pk = [(0, dict(x=-.62, y=-.2, rz=150, expr="happy", lR=(-30, 30))), (.42, dict(lR=(35, 5), _e="in")), (.8, dict(lR=(0, 0))), (1.1, dict(**CHEER, expr="joy"))]
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); u = seg(t, .4, .95); q = lerp((-.35, .15, .13), (.2, 1.25, .13), u) if t < .97 else V((.2, 1.25, .13)); q.z += .9 * ez(t, 1.0, 1.35) + 0; bl.location = q; bl.rotation_euler = (-u * 7, 0, 0)
        if t > .85: both(b, q, .12)
    return upd


@scene([(0.0, "d_ready", "d", -5), (0.62, "d_oof", "d", -3), (1.35, "b_huh2", "b", -4)], [(0.4, "s_swingair", -8), (0.72, "s_thump", -4)])
def goal_d():
    """Dad's super shot misses the ball: his shoe flies into Buddy's hands and he lands flat on his back."""
    outdoor("park"); goal(.1, 1.9); b, p = buddy(), dad(); C = cam((.05, -3.6, 2.0), (0, .6, .8), 28); bl = ball("bl", .13, "soccer"); bl.location = (-.12, .35, .13); sh = empty("shoe"); block("sha", (.27, .38, .12), mat("shoe", (238, 238, 244), .5), sh, bevel=.05); block("shb", (.275, .385, .035), mat("sole", (90, 90, 100), .6), sh, (0, 0, -.05), bevel=.012)
    e = empty("fall", None, (-.42, -.1, 0)); p.root.parent = e; e.rotation_euler = (0, 0, rad(168)); bk = [(0, dict(x=.25, y=1.55, rz=0, expr="happy", lL=(15, 30), lR=(15, 30), aL=(40, 40, 20), aR=(40, 40, 20))), (.45, dict(expr="shock", look=(0, .7))), (1.1, dict(look=(0, -.6), lL=(0, 0), lR=(0, 0))), (1.35, dict(expr="worried", tilt=12))]
    pk = [(0, dict(x=0, y=0, rz=0, expr="angry", lR=(-45, 45), lean=8)), (.28, dict(lR=(-55, 60))), (.42, dict(lR=(95, 0), lean=-10, _e="in")), (.7, dict(lL=(85, 5), lR=(95, 5), aL=(150, 40, 10), aR=(150, 40, 10), expr="shock", ground=False)), (.42, dict(ground=False)), (1.1, dict(expr="pain")), (1.3, dict(lL=(30, 40), lR=(50, 60)))]
    P1 = V((.25, 1.2, .95))
    def upd(t):
        act(b, bk, t); u = seg(t, .4, .72); act(p, pk, t); e.rotation_euler = (rad(-88 * u * u), 0, rad(168)); e.location = V((-.42, .12 - .1, .24 * sin(math.pi * u) + .2 * u)); C(t, .03 * math.exp(-7 * (t - .72)) if t > .72 else 0)
        for n in ("dad_shoeR", "dad_soleR"): bpy.data.objects[n].hide_render = t > .43
        show(sh, t > .43); sh.location = arc((-.3, .5, .9), P1, t, .43, .72); k = seg(t, .43, 1.15); sh.rotation_euler = (12.6 * k, 0, 0)
        if t > 1.0: both(b, P1, .15)
    return upd


# ================================================================ 5. AFTER SCHOOL
@scene([(0.1, "m_whatis", "m", -4), (1.05, "b_gulp2", "b", -5)])
def report_m():
    living(); b, p = buddy(), mom(); C = cam((0, -2.4, 1.3), (0, .4, 1.05), 29); pa = paper("pa", "C"); pa.scale = (1.25,) * 3; bk = [(0, dict(x=-.5, y=.4, rz=28, expr="worried", look=(.7, .5), aL=(-20, 0, 30), aR=(-20, 0, 30))), (.8, dict(expr="sad", look=(.1, -.8), nod=16))]; pk = [(0, dict(x=.45, y=.5, rz=-24, expr="angry", look=(-.5, -.4), aR=(-25, 45, 95))), (.9, dict(lean=8, nod=8))]
    def upd(t): act(b, bk, t); act(p, pk, t); C(t); pa.location = (.02, .12, 1.12 + .02 * sin(14 * t) * (t < .8)); pa.rotation_euler = (0, 0, rad(-6)); H.reach(p, "L", (.22, .14, 1.05))
    return upd


@scene([(0.1, "d_hmm2", "d", -5), (1.02, "d_haha", "d", -4), (1.12, "b_yay2", "b", -5)], [(1.05, "s_highfive", -4)])
def report_d():
    """Dad looks at the C, pulls out his own old report (a D) and they high-five."""
    living(); b, p = buddy(), dad(); C = cam((0, -2.4, 1.3), (0, .4, 1.08), 29); pa = paper("pa", "C"); pb = paper("pb", "D"); pa.scale = pb.scale = (1.25,) * 3; bk = [(0, dict(x=-.5, y=.4, rz=28, expr="worried", look=(.7, .5))), (.6, dict(expr="shock", look=(.9, .2))), (.95, dict(expr="joy"))]; pk = [(0, dict(x=.48, y=.5, rz=-24, expr="neutral", look=(-.5, -.4))), (.45, dict(expr="smug")), (.95, dict(expr="joy"))]
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); a = ez(t, .85, 1.02); pa.location = lerp((.05, .1, 1.12), (.1, .05, .74), a); u = ez(t, .38, .6); show(pb, t > .38); pb.location = lerp((.9, .6, .8), (.62, .08, 1.12), u); pb.rotation_euler = (0, 0, rad(-6)); H.reach(p, "R", pb.location + V((.12, .05, -.18)))
        HF = V((-.06, .28, 1.42)); 
        if t < .85: H.reach(p, "L", pa.location + V((.2, .03, -.05)))
        else: H.reach(p, "L", lerp((.25, .13, 1.07), HF + V((.05, 0, 0)), a)); H.reach(b, "R", lerp((-.2, .2, .7), HF - V((.05, 0, .02)), a)); show(pa, False)
    return upd


def _couch(pw, bx=-.42, px=.42):
    living(snow=False); y = 1.28; return dict(x=bx, y=y, z=seat(COUCH), rz=0, **SIT), dict(x=px, y=y, z=seat(COUCH, pw.S), rz=0, **SIT)


@scene([(0.0, "m_sob", "m", -5), (0.95, "b_itsok", "b", -5)])
def sad_m():
    b, p = buddy(), mom(); B, P = _couch(p); C = cam((0, -1.55, 1.3), (0, 1.1, 1.02), 28); bk = [(0, dict(B, expr="worried", look=(.8, .2), turn=25)), (.75, dict(x=-.42, side=0)), (1.05, dict(x=-.16, side=12, turn=18, expr="content"))]; pk = [(0, dict(P, expr="sad", nod=18, aL=(70, -18, 115), aR=(70, -18, 115))), (1.15, dict(nod=4, expr="content", tilt=-10))]
    def upd(t):
        act(b, bk, t); act(p, pk, t, lambda t, s: dict(lean=3 * sin(15 * t) if t < .9 else 0)); C(t)
        if t > .8: H.reach(b, "R", lerp((-.05, .95, 1.0), (.3, .95, 1.12), ez(t, .8, 1.1))); H.reach(b, "L", lerp((-.4, .95, .9), (.15, .9, 1.0), ez(t, .8, 1.1)))
    return upd


@scene([(0.0, "d_sob", "d", -4), (0.72, "p_ribbit2", "p", -4), (1.2, "d_aww", "d", -5)], [(0.62, "s_plopsmall", -7)])
def sad_d():
    """Buddy's fix for a sad Dad: put the frog on his head."""
    b, p, g = buddy(), dad(), grump(); B, P = _couch(p); block("stool", (.5, .46, .18), K.mat_wood("dtable", (190, 130, 78), 5, (1, 14, 1)), loc=(-.5, .93, .09), bevel=.02); C = cam((0, -1.75, 1.45), (0.05, 1.1, 1.22), 28); bk = [(0, dict(x=-.5, y=.95, rz=55, expr="worried", look=(.7, .3))), (.7, dict(expr="happy")), (1.1, dict(expr="joy"))]; pk = [(0, dict(P, expr="sad", nod=18, aL=(70, -18, 115), aR=(70, -18, 115))), (.62, dict(expr="shock", nod=0)), (.72, dict(aL=(20, 8, 40), aR=(20, 8, 40), look=(0, 1))), (1.15, dict(expr="joy"))]; gk = [(0, dict(expr="neutral", rz=0, ground=False, lL=(80, 30), lR=(80, 30)))]; g.S = .62
    def upd(t):
        act(b, bk, t, lambda t, s: dict(z=.18)); act(p, pk, t, lambda t, s: dict(lean=4 * sin(13 * t) if t < .6 else 0)); C(t); bpy.context.view_layer.update(); top = p.neck.matrix_world @ V((0, 0, .5)); q = lerp((-.12, .72, 1.05), top + V((0, 0, .1)), ez(t, .1, .52)) if t < .55 else V(top) + V((0, 0, .1 * (1 - ez(t, .55, .64)))); act(g, gk, t, lambda t, s: dict(x=q.x, y=q.y, z=q.z - .13))
        if t < .7: H.reach(b, "L", q + V((-.2, -.05, .1))); H.reach(b, "R", q + V((-.05, -.17, .1)))
    return upd


@scene([(0.1, "m_which", "m", -5), (1.0, "b_sigh", "b", -5)], [(0.0, "s_pads", -14)])
def game_m():
    b, p = buddy(), mom(); B, P = _couch(p); C = cam((0, -1.6, 1.3), (0, 1.1, 1.0), 28); a1, a2 = pad("a1"), pad("a2"); bk = [(0, dict(B, expr="happy", look=(0, 0))), (.6, dict(turn=30, look=(.8, -.3), expr="neutral")), (1.0, dict(expr="sleepy")), (1.15, dict(nod=14))]; pk = [(0, dict(P, expr="worried", look=(-.2, -.8), nod=12)), (.9, dict(tilt=-12)), (1.4, dict(tilt=10))]
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); q = V((-.42, .78, .86)); a1.location = q; both(b, q, .1); r = V((.42, .72, 1.02)); a2.location = r; a2.rotation_euler = (rad(180 + 60), 0, rad(40 * sin(3.4 * t))); both(p, r, .11)
    return upd


@scene([(0.0, "d_mash", "d", -5), (0.95, "d_win", "d", -3), (1.25, "b_huh2", "b", -6)], [(0.0, "s_pads", -8), (0.95, "s_wingame", -9)])
def game_d():
    """Dad takes it far too seriously, wins against his own kid and does a victory dance on the couch."""
    b, p = buddy(), dad(); B, P = _couch(p); C = cam((0, -1.9, 1.35), (0, 1.1, 1.15), 28); a1, a2 = pad("a1"), pad("a2"); bk = [(0, dict(B, expr="angry", look=(0, 0))), (.95, dict(expr="shock", turn=25, look=(.8, .4))), (1.45, dict(expr="sad"))]; pk = [(0, dict(P, expr="angry")), (.9, dict(expr="angry")), (.95, dict(expr="joy"))]
    def upd(t):
        s = .03 * sin(26 * t); act(b, bk, t, lambda t, k: dict(side=6 * sin(9 * t) if t < .95 else 0)); q = V((-.42, .78, .9 + (s if t < .95 else 0))); a1.location = q; both(b, q, .1)
        if t < .95: act(p, pk, t, lambda t, k: dict(side=9 * sin(8 * t))); r = V((.42, .72, 1.05 - s)); a2.location = r; both(p, r, .11)
        else:
            u = ez(t, .95, 1.15); act(p, pk, t, lambda t, k: dict(y=1.28 - .55 * u, z=seat(COUCH, p.S) * (1 - u) + .1 * abs(sin(9 * t)) * u, lL=(88 * (1 - u), 88 * (1 - u)), lR=(88 * (1 - u), 88 * (1 - u)), ground=u > .95, side=10 * sin(9 * t) * u, aL=(30, 140, 20), aR=(30, 140, 20))); a2.location = H.wpos(p.hand["R"])
        C(t)
    return upd


BC = ((0, -1.75, 2.35), (0, .75, .55), 28)   # camera over the foot of the bed


@scene([(0.15, "m_night", "m", -5), (1.2, "b_mmm2", "b", -6)])
def tuck_m():
    bedroom(); b, p = buddy(), mom(); C = cam(*BC); L = lie(b, -.3, .95, BED); bl = blanket("bk", 1.1, 1.5, .26); bk = [(0, dict(L, expr="happy", look=(.5, .2), nod=20)), (.9, dict(expr="content"))]; pk = [(0, dict(x=.72, y=1.15, rz=-42, expr="happy", lean=8, look=(-.6, -.6), nod=10)), (.9, dict(expr="content", lean=16))]
    def upd(t): act(b, bk, t); act(p, pk, t); C(t); y = -.35 + .55 * ez(t, .1, .7); bl.location = (-.3, y, BED + .22); H.reach(p, "L", (.12, y + .66, BED + .38)); H.reach(p, "R", (.3, y + .5, BED + .34))
    return upd


@scene([(0.0, "d_roll", "d", -4), (0.35, "b_giggle3", "b", -4)], [(0.15, "s_blanket", -7)])
def tuck_d():
    """Dad's method: the blanket burrito."""
    bedroom(); b, p = buddy(), dad(); C = cam((0, -1.9, 2.3), (0, .7, .62), 28); r = empty("roll"); bu = cyl("bu", .3, .27, .98, mat("blank", (76, 120, 205), .95), r, (0, 0, -.62), seg=28)
    for k in range(4): torus(f"bur{k}", .295 - .006 * k, .022, mat("blank2", (250, 240, 215), .95), r, (0, 0, -.5 + .27 * k), seg=30, rseg=8)
    torus("bue", .27, .06, mat("blank2", (250, 240, 215), .95), r, (0, 0, .36), seg=30, rseg=10); e = empty("be"); e.rotation_euler = (rad(-90), 0, rad(90)); r.parent = e; b.root.parent = r
    for q in "LR":
        for o in b.arm[q].children_recursive: o.hide_render = True
    bk = [(0, dict(x=0, y=0, z=-.62, ground=False, expr="joy", aL=(0, 0, 0), aR=(0, 0, 0))), (.9, dict(expr="shock")), (1.2, dict(expr="joy"))]; pk = [(0, dict(x=.72, y=1.35, rz=-28, expr="joy", lean=14, look=(-.5, -.6), nod=10)), (1.2, dict(lean=2, nod=4)), (1.3, dict(**CHEER))]
    def upd(t):
        u = ez(t, .08, 1.15); y = 1.15 - .72 * u; e.location = (-.12, y, BED + .33 + .03 * abs(sin(9 * t)) * (t < 1.15)); r.rotation_euler = (0, 0, 2 * math.pi * u + rad(-48)); act(b, bk, t); act(p, pk, t, lambda t, s: dict(y=1.4 - .3 * u)); C(t)
        if t < 1.2: k = .1 * sin(18 * t); H.reach(p, "L", (.0, y + .22, BED + .58 + k)); H.reach(p, "R", (.3, y + .22, BED + .58 - k))
    return upd


# ================================================================ 6. A DAY AT HOME
def _tbl():
    living(couch=False); block("tt", (2.3, .95, .07), K.mat_wood("dtable", (190, 130, 78), 5, (1, 14, 1)), loc=(0, 0, .67), bevel=.012, seg=2); block("te", (2.2, .05, .64), K.mat_wood("dtable2", (160, 104, 58), 5, (14, 1, 1)), loc=(0, -.44, .32), bevel=.01, seg=1); return .705


@scene([(0.1, "b_brokeaww", "b", -5), (0.95, "m_allbetter", "m", -5)])
def fix_m():
    h = _tbl(); b, p = buddy(), mom(); C = cam((0, -2.0, 1.4), (0, .45, 1.03), 28); rb = Z.robot("rb"); rb.scale = (1.35,) * 3; arm = bpy.data.objects["rb_a1"]; ba = block("ba", (.13, .13, .06), mat("bandm", (250, 214, 190), .8), rb, (.1, 0, .16), bevel=.012); block("bah", (.1, .135, .035), mat("sws", (220, 80, 70), .5), ba, bevel=.005, seg=1); bk = [(0, dict(x=-.45, y=.62, rz=22, expr="sad", look=(.5, -.6))), (.95, dict(expr="joy")), (1.0, dict(**CHEER))]; pk = [(0, dict(x=.45, y=.68, rz=-22, expr="happy", look=(-.5, -.6), nod=10)), (.95, dict(expr="joy"))]; Q = V((0, .1, h))
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); rb.location = Q; u = ez(t, .1, .5); arm.location = lerp((.24, -.05, -.0 + .05), (.1, 0, .13), u); arm.rotation_euler = (0, rad(80 * (1 - u)), 0); show(ba, t > .62); k = 1 + .25 * max(0, 1 - (t - .62) / .15) if t > .62 else 1; ba.scale = (k,) * 3
        if t < .9: H.reach(p, "L", Q + V((.2 + .12 * (1 - u), -.03, .2))); H.reach(p, "R", Q + V((.27, .05, .2)))
        if t < .95: H.reach(b, "R", Q + V((-.17, 0, .15)))
    return upd


@scene([(0.0, "d_fixit", "d", -4), (1.12, "b_whoa2", "b", -4)], [(0.22, "s_hammer", -4), (0.5, "s_hammer", -4), (0.78, "s_hammer", -3), (1.0, "s_rocket", -4)])
def fix_d():
    """Dad 'repairs' it with a hammer: the robot now has a rocket engine and leaves."""
    h = _tbl(); b, p = buddy(), dad(); C = cam((0, -2.2, 1.45), (0, .45, 1.1), 28, (0, -2.3, 1.5), (0, .45, 1.35), 1.6); rb = Z.robot("rb"); rb.scale = (1.35,) * 3; fl = cyl("fl", .0, .045, .16, mat("fire", (255, 170, 50), .5, emit=9), rb, (0, 0, -.16), seg=12); fl2 = cyl("fl2", 0, .024, .1, mat("fire2", (255, 245, 190), .5, emit=14), rb, (0, 0, -.1), seg=10); hm = empty("hm"); cyl("hmh", .018, .018, .34, mat("corkm", (190, 140, 90), .8), hm, (0, 0, -.06), seg=10); block("hmb", (.2, .085, .085), mat("cartm", (190, 196, 204), .25, metal=.8), hm, (0, 0, .28), bevel=.012); D = H.Debris("smk", mat("smoke", (240, 240, 240), .9), 22, 3, .07, 1.0, (.1, 1.0), .7)
    bk = [(0, dict(x=-.45, y=.62, rz=22, expr="worried", look=(.5, -.6))), (1.0, dict(expr="shock", look=(.4, 1), _e="snap")), (1.15, dict(nod=-18))]; pk = [(0, dict(x=.47, y=.68, rz=-22, expr="happy", look=(-.5, -.6), nod=10)), (1.0, dict(expr="shock", look=(-.4, 1))), (1.15, dict(nod=-18))]; Q = V((0, .1, h))
    def upd(t):
        act(b, bk, t); act(p, pk, t); u = max(0, t - 1.0); z = 2.6 * u * u; j = max(0, 1 - abs(((t - .22) % .28)) / .06) if .2 < t < .95 else 0; rb.location = Q + V((.05 * sin(20 * u) * u, 0, z + .03 * j)); rb.rotation_euler = (0, 0, 3 * u); show(fl, u > 0); show(fl2, u > 0); fl.scale = fl2.scale = (1, 1, 1 + .4 * sin(60 * t)); D.update(t, 1.0, Q + V((0, 0, .05)))
        hh = .22 + .36 * (.5 + .5 * math.cos(2 * math.pi * (t - .22) / .28 + math.pi)) if t < 1 else .5; hp = V((.3, .02, h + .3 + hh * .5)); hm.location = hp; hm.rotation_euler = (0, rad(-100 + 70 * min(1, (hh - .22) / .36)) if t < 1 else rad(-20), 0); H.reach(p, "L", hp); C(t, .02 * j)
    return upd


@scene([(0.1, "m_whereis", "m", -5), (1.0, "b_hehe2", "b", -5)])
def hide_m():
    """Buddy 'hides' behind a skinny plant; Mom plays along."""
    living(couch=False); b, p = buddy(), mom(); C = cam((0, -2.7, 1.25), (0, .7, 1.0), 29); plant(-.5, .55, .95); bk = [(0, dict(x=-.5, y=.85, rz=5, expr="smug", aL=(5, 0, 0), aR=(5, 0, 0), look=(.8, 0))), (.95, dict(expr="joy"))]; pk = [(0, dict(x=.55, y=.75, rz=25, expr="happy", look=(.8, .4), aL=(70, -12, 120), aR=(20, -10, 80))), (.5, dict(turn=25)), (1.0, dict(turn=-30, look=(-.8, 0))), (1.3, dict(expr="joy"))]
    def upd(t): act(b, bk, t); act(p, pk, t); C(t)
    return upd


@scene([(0.1, "b_dad", "b", -4), (1.3, "d_snicker", "d", -5)])
def hide_d():
    """Dad's perfect hiding place: he IS the floor lamp."""
    living(couch=False); b, p = buddy(), dad(); C = cam((0, -2.8, 1.35), (0, .8, 1.12), 29); sh = cyl("shd", .43, .335, .44, mat("shade", (255, 226, 160), .8, emit=.9), p.neck, (0, 0, .1), seg=30); torus("sht", .43, .015, mat("gold", (240, 195, 60), .2, metal=.8), p.neck, (0, 0, .1), seg=30, rseg=6); bk = [(0, dict(x=-.75, y=.45, rz=40, expr="worried", aL=(20, 20, 70), aR=(100, -8, 100), turn=-20, look=(-.6, .2))), (.5, dict(turn=30, look=(.8, .3))), (.95, dict(turn=-10, rz=10)), (1.15, dict(expr="neutral", look=(.0, .0)))]; pk = [(0, dict(x=.6, y=1.35, rz=-10, expr="content", aL=(0, 3, 0), aR=(0, 3, 0), nod=0))]
    def upd(t): act(b, bk, t, lambda t, s: dict({k: v for k, v in H.walk(t, 1.1, 18).items() if k[0] in "l"} if t < .95 else {}, x=-.75 + .42 * min(t, .95))); act(p, pk, t, lambda t, s: dict(side=1.6 * sin(24 * t) if t > 1.3 else 0)); C(t)
    return upd


def _toys(n=8):
    C = [(230, 80, 70), (250, 190, 60), (90, 170, 220), (120, 190, 90), (200, 120, 210)]; r = []
    for i in range(n): r.append(ball(f"ty{i}", .08, ("base", "soccer", "basket")[i % 3]) if i % 3 == 0 else block(f"ty{i}", (.13, .13, .13), mat(f"tb{i % 5}", C[i % 5], .5), bevel=.02))
    return r


@scene([(0.2, "m_good", "m", -5), (0.95, "b_hup2", "b", -5)], [(0.42, "s_box", -10), (0.95, "s_box", -10), (1.48, "s_box", -10)])
def clean_m():
    living(cy=1.9); b, p = buddy(), mom(); C = cam((0, -2.1, 1.3), (0, .4, .68), 28); bx = empty("tbx", None, (0, .3, 0)); M = mat("tbm", (110, 190, 200), .5)
    for d, l in (((.56, .03, .34), (0, -.2, .17)), ((.56, .03, .34), (0, .2, .17)), ((.03, .4, .34), (-.27, 0, .17)), ((.03, .4, .34), (.27, 0, .17)), ((.56, .4, .02), (0, 0, .02))): block(f"tb{l}", d, M, bx, l, bevel=.01, seg=1)
    T = _toys(9); bk = [(0, dict(x=-.62, y=.5, rz=40, expr="happy", look=(.5, -.6), nod=8, **KN)), (1.0, dict(expr="joy"))]; pk = [(0, dict(x=.62, y=.62, rz=-38, expr="happy", look=(-.5, -.6), nod=8, **KN))]; mv = [(0, .15, "L"), (1, .68, "R"), (2, 1.2, "L")]
    for i, o in enumerate(T[3:]): o.location = [(-.12, .28, .3), (.12, .36, .3), (0, .22, .33), (-.75, -.15, .07), (.7, -.1, .07), (.45, -.35, .07)][i]
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); H.reach(p, "L", (.4, .2, .5 + .1 * sin(6 * t))); H.reach(b, "R", (-.4, .15, .45 + .1 * sin(6 * t + 2)))
        for i, t0, s in mv:
            a = V((.42, .1, .55)) if s == "L" else V((-.4, .1, .5)); T[i].location = arc(a, (.1 * (i - 1), .3, .36), t, t0, .3); T[i].rotation_euler = (t * 4 if t < t0 + .3 else 1, 0, 0)
            if t0 - .18 < t < t0: H.reach(p if s == "L" else b, s, a)
            show(T[i], t > t0 - .18)
    return upd


@scene([(0.1, "d_easy", "d", -4), (1.15, "b_hehe2", "b", -5)], [(0.25, "s_broom", -6)])
def clean_d():
    """Dad sweeps the whole mess under the rug. Done."""
    living(cy=1.9); b, p = buddy(), dad(); C = cam((0, -2.3, 1.35), (0, .4, .78), 28); T = _toys(10); br = broom("br"); rnd = random.Random(5); Rm = mat("rugb2", (240, 170, 80), .95); rug = S2.grid("rugz", 1.35, 1.0, 50, 36, lambda x, y: 0, Rm, (-.42, -.05, .045)); v0 = [v.co.copy() for v in rug.data.vertices]; P0 = [V((.35 + rnd.uniform(-.25, .55), -.1 + rnd.uniform(-.28, .28), .08)) for _ in T]
    bk = [(0, dict(x=-.62, y=.85, rz=18, expr="worried", look=(.5, -.7))), (.8, dict(expr="shock")), (1.15, dict(expr="smug", look=(.6, .2)))]; pk = [(0, dict(x=.7, y=.62, rz=-45, expr="happy", lean=12, look=(-.4, -.6))), (1.1, dict(lean=0, expr="whistle", rz=-10, look=(.6, .6)))]
    def upd(t):
        act(b, bk, t); act(p, pk, t); u = ez(t, .15, .95); fx = .95 - 1.15 * u; C(t); h = .34 * ez(t, .45, 1.0)
        for v, c in zip(rug.data.vertices, v0): r2 = (c.x / .42) ** 2 + (c.y / .33) ** 2; v.co.z = h * math.exp(-r2) * (1 + .22 * sin(11 * c.x) * sin(9 * c.y + 1))
        rug.data.update()
        for o, q in zip(T, P0): o.location = (min(q.x, fx - .16) if t < .95 else -.4, q.y, .08); o.rotation_euler = (0, -3 * (q.x - min(q.x, fx - .16)), 0); show(o, o.location.x > .24 and t < .9)
        bl = V((max(fx, .28), -.05, .0)) if t < 1.05 else V((.5, .1, 0)); br.location = bl; br.rotation_euler = (rad(-18), rad(18), rad(90)) if t < 1.05 else (0, 0, .3); bpy.context.view_layer.update(); m = br.matrix_world; H.reach(p, "L", m @ V((0, 0, .85))); H.reach(p, "R", m @ V((0, 0, 1.1)))
    return upd


def _movie(p):
    living(night=True, cy=1.5); 
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.data.energy *= .45
    bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .28; tv = K.area((0, -2.6, 1.2), (0, 1.2, .9), 70, 1.4, (150, 190, 255)); y = 1.28
    return tv, dict(x=-.42, y=y, z=seat(COUCH), rz=0, **SIT), dict(x=.42, y=y, z=seat(COUCH, p.S), rz=0, **SIT)


def popcorn():
    o = empty("pop"); cyl("popb", .09, .12, .18, mat("popr", (225, 70, 70), .6), o, seg=20)
    for i in range(6): a = i * 1.047; block(f"pops{i}", (.03, .012, .18), mat("white", (248, 248, 246), .5), o, (.107 * math.cos(a), .107 * sin(a), .09), rot=(0, 0, a + 1.57), bevel=0, seg=1)
    for i in range(14): blob(f"popc{i}", .032, mat("popy", (255, 240, 190), .8), o, (.07 * math.cos(i * 2.4) * (i % 3) / 2, .07 * sin(i * 2.4) * (i % 3) / 2, .19 + .02 * (i % 2)), noise=.4, seed=i, sub=1)
    return o


@scene([(0.0, "m_sob2", "m", -4), (1.05, "b_huh2", "b", -6)])
def movie_m():
    b, p = buddy(), mom(); tv, B, P = _movie(p); C = cam((0, -1.55, 1.3), (0, 1.1, 1.02), 28); pc = popcorn(); ti = blob("ti", .08, mat("white", (248, 248, 246), .5), noise=.5, sub=2); bk = [(0, dict(B, expr="happy")), (.7, dict(turn=30, look=(.8, .2), expr="worried"))]; pk = [(0, dict(P, expr="sad", tilt=8)), (.9, dict(nod=8))]
    def upd(t):
        tv.data.energy = 70 + 16 * sin(5 * t); act(b, bk, t); act(p, pk, t, lambda t, s: dict(lean=3 * sin(14 * t))); C(t); q = V((-.42, .8, .8)); pc.location = q; both(b, q + V((0, 0, .08)), .12); bpy.context.view_layer.update(); f = p.neck.matrix_world @ V((.12, -.3, .12)); ti.location = f + V((0, 0, .015 * sin(14 * t))); H.reach(p, "R", ti.location); 
    return upd


@scene([(0.0, "d_scared", "d", -3), (1.15, "b_munch", "b", -5)])
def movie_d():
    """Scary movie: Dad hides behind the pillow, Buddy calmly eats popcorn."""
    b, p = buddy(), dad(); tv, B, P = _movie(p); C = cam((0, -1.6, 1.3), (0, 1.1, 1.02), 28); pc = popcorn(); pi = block("pi", (.56, .16, .46), mat("pilx", (250, 200, 80), .9), bevel=.07); bk = [(0, dict(B, expr="neutral")), (.75, dict(turn=25, look=(.8, .1), expr="smug")), (1.3, dict(turn=0, look=(0, 0)))]; pk = [(0, dict(P, expr="shock", lL=(100, 105), lR=(100, 105))), (1.0, dict(x=.42)), (.5, dict(expr="freeze"))]
    def upd(t):
        j = .018 * sin(45 * t); tv.data.energy = 60 + 70 * (sin(17 * t) > .2); act(b, bk, t); act(p, pk, t, lambda t, s: dict(x=.42 + j, side=4)); C(t); q = V((-.42, .8, .8)); pc.location = q; H.reach(b, "L", q + V((-.12, 0, .08))); u = .5 - .5 * math.cos(2 * math.pi * 1.15 * t); H.reach(b, "R", lerp(q + V((.05, 0, .24)), (-.36, .93, 1.14), u))
        z = 1.12 + .2 * ez(t, 0, .25) - .17 * ez(t, .8, .95) + .17 * ez(t, 1.25, 1.35); pi.location = (.42 + j, .74, z); pi.rotation_euler = (0, .06, 0); both(p, pi.location, .29)
    return upd


# ================================================================ 7. SNOW DAY
def _snow():
    outdoor("snow")


@scene([(0.55, "b_oof2", "b", -4), (1.0, "m_laugh2", "m", -5)], [(0.52, "s_snowpuff", -5)])
def snow_m():
    _snow(); b, p = buddy(), mom(); C = cam((0, -2.7, 1.25), (0, .6, .95), 29); s = Z.snowball("sb1", .09); D = H.Debris("pf", bpy.data.materials["snow"], 12, 2, .035, 1.0, (.2, 1.4), .5); bk = [(0, dict(x=-.62, y=.55, rz=52, expr="happy", look=(.8, 0), **CHEER)), (.55, dict(expr="shock", lean=10)), (.8, dict(expr="joy", lean=0)), (.9, dict(aL=(60, -10, 90), aR=(60, -10, 90)))]; pk = [(0, dict(x=.62, y=.7, rz=-52, expr="happy", aL=(-20, 10, 10))), (.16, dict(aL=(-30, 10, 10))), (.3, dict(aL=(75, 5, 5), _e="out")), (.9, dict(expr="joy", aL=(60, -10, 90), aR=(60, -10, 90)))]; HT = V((-.42, .42, .8))
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); show(s, t < .54); s.location = H.wpos(p.hand["L"]) if t < .22 else arc((.38, .5, 1.1), HT, t, .22, .32); D.update(t, .54, HT)
    return upd


@scene([(0.0, "d_attack", "d", -3), (1.2, "b_brr", "b", -4)], [(0.32 + .15 * i, "s_snowpuff", -7 + i) for i in range(6)])
def snow_d():
    """Dad's snowball machine gun turns Buddy into a snowman."""
    _snow(); b, p = buddy(), dad(); C = cam((0, -2.8, 1.3), (0, .6, .98), 29); N = 12; rnd = random.Random(3); S = [Z.snowball(f"s{i}", .1) for i in range(N)]; Sm = bpy.data.materials["snow"]; TG = [V((-.5 + rnd.uniform(-.18, .18), .38, .45 + .08 * i)) for i in range(N)]; D = [H.Debris(f"d{i}", Sm, 7, i, .035, 1.2, (.2, 1.5), .45) for i in range(N)]
    cv = [blob("c0", .4, Sm, None, (-.62, .55, .3), (1, .95, .95), .06, 1), blob("c1", .33, Sm, None, (-.62, .55, .78), (1.05, .95, .85), .06, 2)] + [blob(f"cc{i}", .15, Sm, None, (-.62 + .16 * (i - 1), .57, 1.36), (1.2, 1.3, .6), .2, i) for i in range(3)]; cr = cyl("crt", .045, 0, .24, mat("carrot", (245, 120, 30), .5), None, seg=12)
    bk = [(0, dict(x=-.62, y=.55, rz=22, expr="happy", look=(.8, 0))), (.3, dict(expr="shock", aL=(60, 40, 60), aR=(60, 40, 60))), (.95, dict(aL=(5, 95, 5), aR=(5, 95, 5))), (1.2, dict(expr="freeze"))]; pk = [(0, dict(x=.66, y=.7, rz=-50, expr="joy", lean=6))]
    def upd(t):
        act(b, bk, t, lambda t, s: dict(tilt=6 * sin(20 * t) if .35 < t < 1.15 else (2.5 * sin(40 * t) if t > 1.2 else 0))); act(p, pk, t); a = 2 * math.pi * t / .19
        if t < 1.15: H.reach(p, "L", (.45, .45, 1.25 + .25 * sin(a))); H.reach(p, "R", (.62, .32, 1.25 - .25 * sin(a)))
        for i, o in enumerate(S): t0 = .08 + i * .085; show(o, t0 <= t < t0 + .26); o.location = arc((.42, .45, 1.3), TG[i], t, t0, .26); D[i].update(t, t0 + .26, TG[i])
        for i, o in enumerate(cv): k = ez(t, .35 + i * .15, .75 + i * .15); show(o, k > .02); o.scale = (max(.01, k),) * 3
        show(cr, t > 1.18); bpy.context.view_layer.update(); m = b.neck.matrix_world; cr.location = m @ V((0, -.21, .215)); cr.rotation_euler = (rad(90), 0, rad(22)); C(t)
    return upd


BR = [(230, 80, 70), (250, 190, 60), (90, 170, 220), (120, 190, 90)]


def brick(n, i, w=.2):
    o = block(n, (w, .1, .09), mat(f"brk{i % 4}", BR[i % 4], .35), bevel=.008, seg=2)
    for k in range(int(w / .1)): cyl(f"{n}s{k}", .03, .03, .025, mat(f"brk{i % 4}", BR[i % 4], .35), o, (-w / 2 + .05 + k * .1, 0, .045), seg=14)
    return o


@scene([(0.25, "m_careful", "m", -5), (0.95, "b_yay4", "b", -5)], [(0.62, "s_click", -6)])
def brick_m():
    h = _tbl(); b, p = buddy(), mom(); C = cam((0, -1.95, 1.4), (0, .45, 1.03), 28); n = 0
    for z in range(4):
        for x in range(3 if z < 3 else 2): o = brick(f"k{n}", n + z); o.location = (-.21 + x * .21 + (.1 if z == 3 else 0) + .0, .05, h + .045 + z * .092); n += 1
    for i in range(5): o = brick(f"l{i}", i, .1 if i % 2 else .2); o.location = (-.75 + i * .38, -.28 + .05 * (i % 2), h + .045); o.rotation_euler = (0, 0, i)
    tp = brick("tp", 0); bk = [(0, dict(x=-.5, y=.66, rz=26, expr="happy", look=(.5, -.3))), (.95, dict(expr="joy")), (1.0, dict(**CHEER))]; pk = [(0, dict(x=.5, y=.7, rz=-26, expr="happy", look=(-.5, -.4), nod=8)), (.95, dict(expr="joy"))]
    def upd(t):
        act(b, bk, t); act(p, pk, t); C(t); tp.location = lerp((.3, .05, 1.3), (0, .05, h + .045 + 4 * .092), ez(t, .1, .62))
        if t < .8: H.reach(p, "L", tp.location + V((.09, .02, .06)))
    return upd


@scene([(0.0, "d_lala", "d", -6), (0.6, "d_ouch", "d", -2), (1.35, "b_oops", "b", -5)], [(0.52, "s_click", -4)])
def brick_d():
    """Dad finds the one brick on the floor. With his foot."""
    living(couch=False); b, p = buddy(), dad(); C = cam((0, -2.7, 1.2), (0, .5, .95), 29)
    for i in range(9): o = brick(f"f{i}", i, .2 if i % 2 else .1); o.location = [(-.75, -.1), (-.5, -.25), (-.9, .1), (.02, .22), (.75, -.2), (.5, -.35), (-.2, -.4), (.95, .1), (-.55, .15)][i] + (.045,); o.rotation_euler = (0, 0, i * 1.3)
    for n in ("dad_shoeL", "dad_soleL"): bpy.data.objects[n].hide_render = True
    ft = block("ft", (.17, .26, .1), mat("sock", (240, 200, 90), .9), p.knee["L"], (0, -.03, -.215), bevel=.04)
    bk = [(0, dict(x=-.72, y=.85, rz=30, expr="happy", look=(.7, .2))), (.55, dict(expr="shock")), (1.35, dict(expr="worried", aL=(80, -25, 125), aR=(80, -25, 125)))]; pk = [(0, dict(rz=-62, expr="happy")), (.54, dict(expr="shock", _e="snap")), (.75, dict(rz=-10, expr="pain")), (1.25, dict(expr="chomp"))]
    def upd(t):
        act(b, bk, t)
        if t < .54: act(p, pk, t, lambda t, s: dict(H.walk(t + .1, 1.0, 24), x=.75 - 1.05 * t, y=.4))
        else: act(p, pk, t, lambda t, s: dict(x=.2 + .1 * sin(8 * t), y=.4, z=.16 * abs(sin(10 * (t - .54))), lL=(80, 120), lR=(0, 0), side=5 * sin(10 * t), aL=(50, 0, 40), aR=(50, 0, 40))); bpy.context.view_layer.update(); f = H.wpos(ft); H.reach(p, "L", f + V((-.08, -.04, 0))); H.reach(p, "R", f + V((.1, -.04, 0)))
        C(t)
    return upd


@scene([(0.1, "m_lala", "m", -5), (0.95, "b_giggle2", "b", -5)])
def dance_m():
    living(cy=1.9, snow=True); b, p = buddy(), mom(); C = cam((0, -2.5, 1.25), (0, .4, .98), 29); bk = [(0, dict(rz=50, expr="happy", look=(.5, .4))), (.9, dict(expr="joy"))]; pk = [(0, dict(rz=-50, expr="happy", look=(-.5, -.3))), (.9, dict(expr="joy"))]
    def upd(t):
        s = sin(2 * math.pi * t / 1.8); act(b, bk, t, lambda t, k: dict(x=-.45 + .1 * s, y=.4, side=5 * s, tilt=6 * s, z=.03 * abs(s))); act(p, pk, t, lambda t, k: dict(x=.42 + .1 * s, y=.5, side=5 * s, tilt=5 * s, z=.03 * abs(s))); C(t)
        for q in (-.14, .14): m = V((-.04 + .1 * s, .3 + q * .9, .95 + .05 * sin(5 * t + q * 9))); H.reach(b, "L" if q > 0 else "R", m); H.reach(p, "R" if q > 0 else "L", m)
    return upd


@scene([(0.0, "d_spin", "d", -4), (0.35, "b_wheee2", "b", -3)], [(0.3, "s_spinwhoosh", -9)])
def dance_d():
    """Airplane spin: Buddy flies in circles, held by the hands."""
    living(cy=2.0, snow=True); b, p = buddy(), dad(); C = cam((0, -3.7, 1.75), (0, .55, 1.05), 28); pv = empty("pv", None, (0, .55, 0)); p.root.parent = pv; e = empty("fly", pv); b.root.parent = e; bk = [(0, dict(expr="joy", x=0, y=0, z=0, ground=False)), (.8, dict(expr="chomp")), (1.4, dict(expr="joy"))]; pk = [(0, dict(x=0, y=0, rz=0, expr="joy", lean=-12))]
    def upd(t):
        a = -20 + 820 * (t / 1.8) ** 1.25; pv.rotation_euler = (0, 0, rad(a)); u = ez(t, 0, .45); r = .62 + .1 * u; e.location = (0, -r, .15 + .95 * u); e.rotation_euler = (rad(-78 * u), 0, 0)   # head towards Dad, belly down
        act(p, pk, t); act(b, bk, t, lambda t, s: dict(rz=180, y=-.95 * u * 0, z=-1.36 * u + (0 if u else 0), lL=(10 * sin(12 * t), 10), lR=(-10 * sin(12 * t), 10))); bpy.context.view_layer.update(); m = pv.matrix_world
        for q, x in (("L", -.2), ("R", .2)): g = m @ V((x, -.52, 1.12)); H.reach(p, q, g); H.reach(b, "R" if q == "L" else "L", g)
        C(t)
    return upd


@scene([(0.0, "m_read", "m", -6), (1.0, "b_sleepy", "b", -6)])
def sleep_m():
    bedroom(); b, p = buddy(), mom(); C = cam(*BC); L = lie(b, -.42, 1.0, BED); P = lie(p, .28, .85, BED); bl = blanket("bk", 1.7, 1.35, .34, (-.02, .12, BED + .25)); bk = [(0, dict(L, expr="sleepy", turn=-18, nod=8)), (1.0, dict(expr="content"))]; pk = [(0, dict(P, expr="content", turn=22, nod=8, aL=(60, 30, 40)))]
    for c in ("buddy", "mom"):
        for q in ("shoeL", "shoeR", "soleL", "soleR"): bpy.data.objects[f"{c}_{q}"].hide_render = True
    def upd(t): act(b, bk, t); act(p, pk, t); bl.scale = (1, 1, 1 + .06 * sin(3.2 * t)); H.reach(p, "L", (-.4, .62, BED + .42)); C(t)
    return upd


@scene([(0.0, "d_snore", "d", -2), (1.28, "b_yelp", "b", -4)], [(1.72, "s_thump", -3)])
def sleep_d():
    """Dad takes the whole bed; one roll and Buddy is on the floor."""
    bedroom(); b, p = buddy(), dad(); C = cam((-.3, -2.3, 2.3), (-.32, .6, .55), 27, (-.55, -2.3, 2.2), (-.6, .6, .5), 1.7); L = lie(b, -.78, .95, BED); P = lie(p, .32, .9, BED, -14); bl = blanket("bk", 1.0, 1.0, .26, (.5, .0, BED + .24)); bk = [(0, dict(L, expr="angry", look=(.6, 0), aL=(0, 0, 0), aR=(0, 0, 0))), (.8, dict(expr="worried")), (1.26, dict(expr="shock", _e="snap")), (1.3, dict(aL=(60, 60, 20), aR=(60, 60, 20), lL=(40, 40), lR=(20, 30)))]; pk = [(0, dict(P, expr="sleepy", aL=(20, 95, 15), aR=(40, 120, 10), lL=(0, 0, 25), lR=(0, 0, 30)))]
    for q in ("shoeR", "soleR"): bpy.data.objects["dad_" + q].hide_render = True
    e = p.lie; x0 = e.location.x; f0 = b.lie.location.copy()
    def upd(t):
        s = sin(2 * math.pi * t / 1.25); act(p, pk, t, lambda t, k: dict(mouth=(max(0, s) * .8, .7) if t > .2 else None) if False else {}); bl.scale = (1, 1, 1 + .22 * max(0, s)); u = ez(t, 1.0, 1.32); e.location.x = x0 - .3 * u; e.rotation_euler = (rad(-90), rad(0), rad(-14 + 16 * u)); act(b, bk, t); g = max(0, t - 1.26); q = V(f0); q.x -= .25 * u + .9 * min(g, .42); q.z = max(.16, f0.z - 4.9 * g * g); b.lie.location = q; b.lie.rotation_euler = (rad(-90), 0, rad(35 * min(1, g / .4))); C(t, .03 * math.exp(-7 * (t - 1.72)) if t > 1.72 else 0)
    return upd

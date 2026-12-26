"""Family stories #13-#16 (see plan.STORIES): Kids Were the Parents, 5 Minutes Before Mom Gets Home, When Mom Leaves, When I Was a Kid.
Same family, house and builder style as scenes.py; every beat builds its set and returns upd(t)."""
import math
import random

import bpy
from mathutils import Vector

from scenes import *  # noqa: F401,F403
from scenes import SC, V, _couch, grab, popcorn, scene, sin  # noqa: F401
from tools.skit3d import props_car as PC, props_home as PH, props_ice as PI, kit as K, sets as Z, sets2 as S2, sets3 as S3, shot as H
from tools.skit3d.family import *  # noqa: F401,F403

cos = math.cos
FOLD = dict(aL=(52, -34, 100), aR=(46, -34, 104))


def hold(c, side, o, grip, move=()):
    """Reach for the grip point of prop o (offset from its origin); whatever the arm cannot reach moves the prop, so it always sits in the hand."""
    p = o.location + V(grip); H.reach(c, side, p); bpy.context.view_layer.update(); d = c.hand[side].matrix_world.translation - p; o.location += d
    for q in move: q.location += d
    bpy.context.view_layer.update(); return d


def boss():
    """Buddy as the grown-up: Dad's moustache and a tie."""
    c = K.Char("buddy", stache=(58, 40, 30)); c.v = "b"; PH.tie(c); return c


def kid_dad():
    c = dad(); c.prop = PH.cap(c); return c


def kid_mom():
    c = mom(); PH.bow(c); return c


def spin(c, t, w=9):
    c.prop.rotation_euler.z = w * t


# ================================================================ 13. IF KIDS WERE THE PARENTS
@scene([(0.0, "d_candy", "d", -3), (1.3, "b_nono", "b", -3)], [(0.05, "s_kick", -10), (1.15, "s_kick", -14)])
def kp_store():
    """Dad throws a tantrum on the supermarket floor; Buddy, hands on hips, does not give in."""
    store(); b, p = boss(), kid_dad(); C = cam((0, -2.25, 1.35), (.02, .5, .86), 28); T = PH.Tears(p); cd = pack("cd", (240, 90, 150), (.2, .13, .3)); q = cart(); q.location = (-.35, 1.75, 0)
    bk = [(0, dict(x=-.58, y=.45, rz=30, expr="angry", look=(.6, -.5), **HIPS)), (1.15, dict(aR=(-25, 45, 95), lean=0)), (1.32, dict(aR=(82, 6, 12), lean=8, _e="out")), (2.3, dict(aR=(82, 6, 12)))]
    P0 = dict(x=.38, y=.55, z=seat(0, p.S), rz=-14, ground=False); pk = [(0, dict(P0, expr="sad", nod=-10)), (1.4, dict(nod=4))]
    def upd(t):
        k = sin(17 * t); a = abs(sin(8.5 * t)); act(b, bk, t, lambda t, s: dict(turn=13 * sin(9 * t) if t > 1.3 else 0)); act(p, pk, t, lambda t, s: dict(lL=(88 + 24 * max(0, k), 14 + 24 * max(0, k), 14), lR=(88 + 24 * max(0, -k), 14 + 24 * max(0, -k), 14), aL=(35 + 75 * a, 40, 30), aR=(35 + 75 * (1 - a), 40, 30), side=5 * sin(8.5 * t)))
        spin(p, t); T.update(t); cd.location = (.02, .28, .15); C(t)
    return upd


@scene([(0.0, "b_airplane", "b", -3), (1.42, "m_yucky", "m", -3)], [])
def kp_broc():
    """Broccoli airplane: Mom, arms folded, turns away every time it lands."""
    S3.kitchen(fridge=False, table_h=.62); b, p = boss(), kid_mom(); C = cam((0, -2.05, 1.5), (.02, .5, 1.18), 28); fk = PH.utensil("fk", "fork", 1.25); br = broccoli("br", fk); br.location = (0, 0, .235); br.scale = (1.5,) * 3; pl = S3.plate("pl", .17); pl.location = (.32, .06, .63); pl.scale = (1.2,) * 3
    for i in range(5): o = broccoli(f"bc{i}", pl); o.location = (.075 * cos(i * 1.26), .075 * sin(i * 1.26), .03); o.scale = (.9,) * 3
    bk = [(0, dict(x=-.40, y=.60, z=.30, rz=30, expr="happy", ground=False, look=(.7, .3), aL=(-25, 45, 95))), (1.45, dict(expr="angry"))]
    pk = [(0, dict(x=.42, y=.86, rz=-16, expr="angry", look=(-.6, 0), nod=-4, **FOLD)), (.55, dict(turn=0)), (.85, dict(turn=42, look=(.6, .2), nod=-3)), (1.5, dict(turn=42)), (1.7, dict(turn=-42, look=(-.6, .2)))]
    def upd(t):
        act(b, bk, t); act(p, pk, t, lambda t, s: dict(tilt=5 * sin(16 * t) if t > 1.45 else 0)); u = ez(t, 0, .85); w = ez(t, 1.35, 1.7); a = 2 * math.pi * 1.0 * u
        g = lerp((-.34, .30, 1.10), (-.12, .32, 1.16), u) + V((.05 * sin(a), 0, .11 * sin(a))); g = lerp(g, (-.10, .34, 1.22), w) + V((0, 0, .02 * sin(13 * t))); fk.location = g; fk.rotation_euler = (rad(-14), rad(62 - 34 * cos(a) * (1 - u) + 6 * sin(13 * t)), 0); hold(b, "R", fk, (0, .03, -.02)); C(t)
    return upd


@scene([(0.0, "d_sorry", "d", -3), (1.02, "b_disap", "b", -3)], [(0.05, "s_flip", -16)])
def kp_work():
    """Dad brings home a bad WORK report. The look on Buddy's face."""
    living(); b, p = boss(), kid_dad(); C = cam((0, -2.35, 1.35), (0, .4, 1.06), 29); pa = PH.sheet_card("pa", "WORK REPORT", "F"); pa.scale = (1.25,) * 3
    bk = [(0, dict(x=-.52, y=.42, rz=30, expr="happy", look=(.7, .2), **HIPS)), (.5, dict(expr="shock", look=(.6, .2))), (.98, dict(expr="angry", aR=(-25, 45, 95), lean=0, look=(.7, .5))), (1.12, dict(aR=(88, 4, 14), lean=8, _e="out"))]
    pk = [(0, dict(x=.5, y=.52, rz=-20, expr="worried", look=(-.4, -.5), nod=10)), (1.1, dict(expr="sad", nod=10)), (1.45, dict(nod=26, look=(-.3, -1)))]
    def upd(t):
        act(b, bk, t, lambda t, s: dict(turn=11 * sin(8 * t) if t > 1.05 else 0)); act(p, pk, t, lambda t, s: dict(side=2.5 * sin(5 * t))); spin(p, t, 2.5 * max(0, 1.2 - t)); u = ez(t, 0, .4); pa.location = lerp((.16, .10, 1.0), (.10, .10, 1.06), u); pa.rotation_euler = (rad(-6), 0, rad(-7)); hold(p, "L", pa, (.12, .04, -.20)); grab(p, "R", pa.location + V((.24, .05, -.10)), t, None); C(t)
    return upd


@scene([(0.0, "m_giggle", "m", -8), (0.0, "d_haha", "d", -7), (0.78, "b_bedtime", "b", -2)], [(0.0, "s_spring", -8)])
def kp_bed():
    """9 pm. The parents bounce on the bed; Buddy ends it."""
    bedroom(); b, p, m = boss(), kid_dad(), kid_mom(); C = cam((0, -3.15, 1.75), (0, .5, 1.22), 27)
    bk = [(0, dict(x=-.62, y=-1.2, rz=58, expr="angry", look=(.7, .5), **HIPS)), (.72, dict(aR=(-25, 45, 95), rz=58)), (.86, dict(aR=(100, 10, 5), rz=40, _e="out"))]
    A = .40; per = 2 * math.sqrt(2 * A / 9.81)   # honest bounce height and rhythm
    pk = [(0, dict(x=.5, y=.62, rz=-8, expr="joy")), (.92, dict(expr="shock", look=(-.6, -.6))), (1.55, dict(expr="sad"))]; mk = [(0, dict(x=-.42, y=.95, rz=8, expr="joy")), (.92, dict(expr="shock", look=(0, -.8))), (1.55, dict(expr="sad"))]
    def bounce(t, ph, stop):
        n = math.floor((stop + ph) / per); te = (n + 1) * per - ph
        if t < te: u = (t + ph) % per; return 9.81 * .5 * u * (per - u), 1
        return 0, max(0, 1 - (t - te) / .25)
    def upd(t):
        for c, ks, ph in ((p, pk, 0.0), (m, mk, per / 2)):
            z, j = bounce(t, ph, .75); q = min(1, z / .2); sq = (1 - q) * 30 * j
            act(c, ks, t, lambda t, s: dict(z=BED + z, lL=(12 + sq * .5 + 14 * q * j, 24 + sq + 20 * q * j), lR=(12 + sq * .5 + 14 * q * j, 24 + sq + 20 * q * j), ground=False, aL=(20, 60 + 85 * q * j, 25), aR=(20, 60 + 85 * q * j, 25)) if j > 0 else dict(z=BED, ground=False, aL=(5, 5, 10), aR=(5, 5, 10), nod=14))
        spin(p, t, 14); act(b, bk, t); C(t)
    return upd


@scene([(0.0, "d_snicker", "d", -6), (0.35, "m_giggle", "m", -7), (1.4, "b_grr", "b", -4)], [(0.0, "s_pads", -12)])
def kp_game():
    """Lights out... and two giggling parents under a blanket with a game."""
    bedroom(); PH.nightify(.10, .22); p, m, b = kid_dad(), kid_mom(), boss(); C = cam((0, -2.35, 1.75), (0, .55, 1.12), 28)
    M = mat("blank", (76, 120, 205), .95); PH.tent("tt", 0, -.05, 1.35, 1.06, .52, 2.18, M); a1, a2 = pad("a1"), pad("a2"); L = K.area((0, -.25, .95), (0, .6, 1.35), 20, .7, (150, 200, 255)); L2 = K.area((0, -.1, 1.75), (0, .5, 1.0), 7, .5, (190, 170, 255)); hall = K.area((-.4, -2.2, 2.2), (-.3, -.9, .9), 26, .7, (255, 226, 180))
    P = dict(x=.44, y=.62, z=seat(BED, p.S), rz=-10, **SIT); Q = dict(x=-.46, y=.62, z=seat(BED, m.S), rz=10, **SIT); P["lL"] = P["lR"] = Q["lL"] = Q["lR"] = (92, 100)
    pk = [(0, dict(P, expr="joy", look=(-.2, -.5), nod=8)), (1.38, dict(expr="shock", look=(-.5, -.5), nod=0))]; mk = [(0, dict(Q, expr="joy", look=(.2, -.5), nod=8)), (1.38, dict(expr="shock", look=(0, -.5), nod=0))]
    bk = [(0, dict(x=-.02, y=-1.02, rz=0, expr="angry", look=(0, 0), **HIPS))]
    def upd(t):
        f = 1 - ez(t, 1.36, 1.5); act(p, pk, t, lambda t, s: dict(side=5 * sin(8 * t) * f)); act(m, mk, t, lambda t, s: dict(side=5 * sin(8 * t + 1.6) * f)); spin(p, t, 3); L.data.energy = 20 + 9 * sin(13 * t) * f + 4 * sin(29 * t) * f
        q = V((.4, .1, .98 + .012 * sin(31 * t) * f)); a1.location = q; both(p, q, .11); q = V((-.42, .12, .96 - .012 * sin(27 * t) * f)); a2.location = q; both(m, q, .11)
        act(b, bk, t, lambda t, s: dict(z=-1.5 + 1.28 * ez(t, 1.12, 1.4), ground=False)); show(b.root, t > 1.1); hall.data.energy = 26 * ez(t, 1.1, 1.35); C(t)
    return upd


@scene([(0.0, "b_snorefake", "b", -8), (0.75, "m_aww", "m", -4), (1.6, "d_night", "d", -5)], [(0.35, "s_blanket", -12)])
def kp_end():
    """Being the grown-up is tiring: Buddy is out cold and the parents tuck him in."""
    living(night=True, cy=1.35); PH.nightify(.42, .5, (1, .86, .68)); b, p, m = boss(), dad(), mom(); C = cam((0, -2.6, 2.1), (0, .95, .98), 28, (0, -2.35, 2.05), (0, .95, .96), 2.8); K.area((0, -1.2, 2.3), (0, 1.0, .7), 60, 1.2, (255, 220, 170))
    L = lie(b, .14, 1.02, COUCH, 90); pil = block("pil", (.36, .5, .16), mat("pilx", (250, 200, 80), .9), loc=(-.50, 1.05, COUCH + .08), bevel=.07); bl = blanket("bk", .92, .8, .3)
    bk = [(0, dict(L, expr="sleepy", turn=-48, nod=6, aL=(6, 4, 0), aR=(6, 4, 0)))]; pk = [(0, dict(x=.96, y=.52, rz=-50, expr="content", lean=16, nod=8)), (1.6, dict(tilt=6))]; mk = [(0, dict(x=-1.06, y=.55, rz=44, expr="happy", look=(.5, -.6), lean=6, nod=10)), (.7, dict(expr="content", tilt=-10, aL=(70, -20, 118), aR=(70, -20, 118), _e="out")), (.35, dict(**REST))]
    for q in ("shoeL", "shoeR", "soleL", "soleR"): bpy.data.objects["buddy_" + q].hide_render = True
    def upd(t):
        act(b, bk, t, lambda t, s: dict(mouth=(.28 * max(0, sin(4.2 * t)), .5))); act(p, pk, t); act(m, mk, t); u = ez(t, .2, 1.05); x = lerp((.47, .98, COUCH + .33), (.32, .99, COUCH + .22), u); bl.location = x; bl.scale = (1, 1, 1 + .07 * sin(4.2 * t)); grab(p, "L", x + V((.14, -.28, .12)), t, None); grab(p, "R", x + V((.42, -.26, .10)), t, None); C(t)
    return upd


# ================================================================ 14. 5 MINUTES BEFORE MOM GETS HOME
def _mess(seed=3, n=22, x=(-1.5, 1.5), y=(-.55, .75), skip=()):
    """Toys and stuff all over the living room floor."""
    rnd = random.Random(seed); J = PH.junk(n, seed); P = []
    for o, r in J:
        for _ in range(400):
            q = V((rnd.uniform(*x), rnd.uniform(*y), r * .92))
            if all((q - a).length > r + b + .02 for a, b in P) and all(math.hypot(q.x - sx, q.y - sy) > sr + r for sx, sy, sr in skip): break
        P.append((q, r)); o.location = q; o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        if o.name.startswith("jk") and int(o.name[2:]) % 7 == 3: o.location.z = .03
        if int(o.name[2:]) % 7 == 4: o.rotation_euler.x = rad(80); o.location.z = .06
    return J


def mom_phone(name="ph"):
    o = empty(name); block(name + "b", (.2, .02, .38), mat("phoneb", (40, 42, 54), .3), o, bevel=.02)
    from tools.skit.draw import F
    def paint(d, im):
        d.rounded_rectangle((0, 0, 299, 599), 30, fill=(90, 200, 150, 255)); d.ellipse((70, 90, 230, 250), fill=(255, 255, 255, 255)); d.ellipse((112, 110, 188, 186), fill=(120, 64, 34, 255)); d.pieslice((90, 180, 210, 300), 180, 360, fill=(70, 170, 165, 255)); d.text((150, 330), "MOM", font=F(86), fill=(255, 255, 255, 255), anchor="mm"); d.text((150, 420), "Home in", font=F(48), fill=(255, 255, 255, 255), anchor="mm"); d.text((150, 490), "5 min!", font=F(66), fill=(255, 245, 120, 255), anchor="mm")
    t = Z._tex_plane(name + "s", Z._img(name + "i", 300, 600, paint), .18, .36, o, (0, -.0115, 0)); m = t.data.materials[0].node_tree; P = m.nodes["Principled BSDF"]; tx = [n for n in m.nodes if n.type == "TEX_IMAGE"][0]; m.links.new(tx.outputs["Color"], P.inputs["Emission Color"]); P.inputs["Emission Strength"].default_value = .7; return o


@scene([(0.0, "d_momcoming2", "d", 0), (0.55, "b_scream3", "b", -8)], [(0.0, "s_buzz", -20), (0.3, "s_popburst", -9)])
def fm_call():
    """Frame 1 is already the problem: the phone says MOM, both are in shock, the popcorn flies."""
    b, p = buddy(), dad(); B, P = _couch(p); _mess(3, 24, (-1.35, 1.35), (-.75, .62), ((0, .75, .3),)); C = cam((0, -1.86, 1.5), (0, .95, 1.04), 28, (0, -1.6, 1.47), (0, .95, 1.1), 1.0); ph = mom_phone(); ph.scale = (1.5,) * 3; pc = popcorn(); T0 = .3; rnd = random.Random(6)
    bk = [(0, dict(B, turn=20, look=(.7, .2), expr="shock")), (.62, dict(turn=0, look=(0, .3))), (1.1, dict(expr="freeze"))]; pk = [(0, dict(P, expr="shock", look=(-.3, -.1))), (.6, dict(turn=-16, look=(-.7, -.2))), (1.0, dict(expr="shock"))]
    M = mat("popy", (255, 240, 190), .8); F0 = [(blob(f"fly{i}", .036, M, noise=.4, seed=i, sub=2), V((-.42 + rnd.uniform(-.07, .07), .78 + rnd.uniform(-.06, .06), 1.0)), V((rnd.uniform(-.85, .75), rnd.uniform(-1.0, -.1), rnd.uniform(1.8, 3.5))), rnd.uniform(0, .08)) for i in range(34)]
    def upd(t):
        up = ez(t, T0 - .08, T0 + .12); sh = 3 * sin(38 * t); act(b, bk, t, lambda t, s: dict(side=sh * .5)); act(p, pk, t, lambda t, s: dict(side=-sh * .5)); q = V((-.42, .8, .8 + .2 * up - .08 * ez(t, T0 + .12, T0 + .4))); pc.location = q; pc.rotation_euler = (rad(-16 * up), 0, 0); both(b, q + V((0, 0, .08)), .12)
        for o, p0, v, d in F0:
            u = t - T0 - d; show(o, u > 0); x = p0 + v * max(0, u) + V((0, 0, -4.9 * max(0, u) ** 2)); x.z = max(x.z, .05); o.location = x; o.rotation_euler = (7 * u, 5 * u, 3 * u)
        ph.location = V((.06 + .008 * sin(90 * t) * (t < .5), .84, 1.13)); ph.rotation_euler = (rad(-4), 0, rad(6)); hold(p, "L", ph, (.10, .04, -.12)); C(t, .018 * math.exp(-5 * t))
    return upd


@scene([(0.0, "d_hide2", "d", 0), (0.5, "b_scream2", "b", -9)], [(0.0, "s_steps2", -13)])
def fm_run():
    """Pure panic: both run in circles."""
    living(cy=1.75); b, p = buddy(), dad(); _mess(5, 22, (-1.5, 1.5), (-.85, -.05)); C = cam((0, -2.55, 1.4), (0, .5, .98), 28)
    def loop(t, ph, w, rx, ry):
        a = w * t + ph; return rx * cos(a), .72 + ry * sin(a), math.degrees(math.atan2(ry * cos(a) * w, -rx * sin(a) * w)) + 90
    def upd(t):
        for c, ph, w, e, f in ((p, .3, 3.9, "shock", 1.6), (b, .3 + math.pi, 3.9, "shock", 2.0)):
            x, y, a = loop(t, ph, w, .8, .42); wk = H.walk(t, f, 42, .06); act(c, [(0, dict(expr=e))], t, lambda t, s: dict(wk, x=x, y=y, rz=a, turn=max(-62, min(62, -((a + 180) % 360 - 180))), aL=(16 * sin(23 * t), 138, 22), aR=(-16 * sin(23 * t), 138, 22), lean=8))
        C(t, .008)
    return upd


def _closet(x=0.0, open_=0.0):
    living(couch=False); D = PH.wardrobe(x, 1.78); D[0].rotation_euler.z = -open_; D[1].rotation_euler.z = open_; return D


@scene([(0.0, "d_hurry", "d", -2), (1.35, "b_hup2", "b", -5)], [(0.12, "s_toss", -6), (0.9, "s_toss", -7)])
def fm_throw():
    """Everything flies off the floor into one closet."""
    _closet(0, rad(108)); b, p = buddy(), dad(); C = cam((0, -2.75, 1.5), (0, .75, .98), 28); J = PH.junk(30, 8); rnd = random.Random(2); F0 = []; P = []
    for i, (o, r) in enumerate(J):
        h = i % 2; t0 = .12 + i * .06; s = -1 if h == 0 else 1
        for _ in range(300):
            q = V((s * rnd.uniform(.05, .95), rnd.uniform(-.75, .1), r * .92))
            if all((q - a).length > r + e for a, e in P): break
        P.append((q, r)); F0.append((o, r, t0, h, q, V((rnd.uniform(-.55, .55), 1.78 + rnd.uniform(-.12, .1), .1 + r + .24 * (i // 6)))))
    bk = [(0, dict(x=.74, y=.42, rz=-112, turn=58, expr="worried", lean=6))]; pk = [(0, dict(x=-.76, y=.5, rz=112, turn=-58, expr="shock", lean=6))]
    def upd(t):
        for c, ks, d in ((p, pk, 0), (b, bk, .06)):
            u = ((t - .12 - d) / .12) % 1; w = .5 - .5 * cos(2 * math.pi * u); act(c, ks, t, lambda t, s: dict(aL=(30 + 90 * w, 8, 40 - 30 * w), aR=(30 + 90 * (1 - w), 8, 10 + 30 * w), twist=14 * sin(2 * math.pi * u), z=.02 * w))
        for o, r, t0, h, q, tg in F0:
            s = V((-.42, .55, 1.2)) if h == 0 else V((.46, .5, .9))
            if t < t0: o.location = lerp(q, s, ez(t, t0 - .16, t0)); o.rotation_euler = (0, 0, r * 60)
            else: o.location = arc(s, tg, t, t0, .34); k = seg(t, t0, t0 + .34); o.rotation_euler = (6 * k, 4 * k, r * 60)
        C(t)
    return upd


@scene([(0.0, "d_push", "d", -1), (0.3, "b_grr", "b", -8)], [(1.42, "s_box", -4)])
def fm_push():
    """The doors do not want to close."""
    D = _closet(0, 0); b, p = buddy(), dad(); C = cam((0, -2.3, 1.4), (0, .85, 1.02), 28); J = PH.junk(18, 9); rnd = random.Random(7)
    for i, (o, r) in enumerate(J): o.location = (rnd.uniform(-.55, .55), 1.56 + rnd.uniform(0, .1), .18 + .105 * i); o.rotation_euler = (i, i * 2, i * 3)
    bk = [(0, dict(x=.4, rz=12, expr="angry", lean=-16)), (1.44, dict(expr="joy", lean=-4))]; pk = [(0, dict(x=-.4, rz=-10, expr="pain", lean=-17)), (1.44, dict(expr="joy", lean=-4))]
    def upd(t):
        a = rad(27) * (1 - ez(t, .1, 1.42)) + rad(5) * abs(sin(15 * t)) * (t < 1.4); D[0].rotation_euler.z = -a; D[1].rotation_euler.z = a; g = .36 * sin(a); L = 34 * (1 - ez(t, 1.36, 1.6))
        for c, ks, s in ((p, pk, 1), (b, bk, -1)): y = 1.23 - g - .02 * c.S - .15 * c.S; act(c, ks, t, lambda t, k: dict(y=y - .28 * L / 34, lL=(L + 4 * sin(20 * t), 8), lR=(L - 4 * sin(20 * t), 8), aL=(-28, 26, 12), aR=(-28, 26, 12), tilt=4 * sin(22 * t) * (t < 1.4)))
        for i, (o, r) in enumerate(J): show(o, a > rad(3)); 
        C(t, .006 if t < 1.4 else .03 * math.exp(-9 * (t - 1.42)))
    return upd


CX = -.14   # closet centre in the last two beats
PO = dict(d=(-.70, .46, 6), b=(.06, .40, 4), m=(.84, .20, -44))


def _final():
    D = _closet(CX, 0); return D, buddy(), dad(), mom()


@scene([(0.0, "d_whistle", "d", -9), (0.72, "m_clean", "m", -2)], [(0.05, "s_dooropen", -8), (1.95, "s_creak", -8)])
def fm_pose():
    """00:00. Spotless room, two very innocent people. The closet disagrees."""
    D, b, p, m = _final(); C = cam((.05, -2.95, 1.5), (.06, .4, 1.04), 28)
    bk = [(0, dict(x=PO["b"][0], y=PO["b"][1], rz=PO["b"][2], expr="joy", aL=(-24, 6, 30), aR=(-24, 6, 30))), (.4, dict(turn=0)), (.7, dict(turn=18)), (1.9, dict(expr="worried", turn=0, look=(-.8, .2)))]; pk = [(0, dict(x=PO["d"][0], y=PO["d"][1], rz=PO["d"][2], expr="whistle", look=(.5, .8), aL=(-24, 6, 30), aR=(-24, 6, 30))), (.75, dict(expr="joy", turn=16)), (1.95, dict(expr="worried", turn=8, look=(.8, 0)))]
    mk = [(0, dict(x=1.6, y=.2, rz=-70, expr="happy", look=(-.5, 0))), (.65, dict(x=PO["m"][0], y=PO["m"][1], rz=-46)), (.72, dict(expr="joy", aL=(60, -14, 120), aR=(60, -14, 120), _e="out")), (.55, dict(aL=(0, 8, 15), aR=(0, 8, 15)))]
    SW = [(sphere(f"sw{i}", .026, mat("tear", (130, 205, 255), .05, spec=1.0), sub=2), c, s) for i, (c, s) in enumerate(((p, 1), (b, 1)))]
    def upd(t):
        w = H.walk(t, 1.5, 24) if t < .62 else {}; act(b, bk, t); act(p, pk, t, lambda t, s: dict(tilt=5 * sin(7 * t) if t < .75 else 0)); act(m, mk, t, lambda t, s: {k: v for k, v in w.items() if k[0] == "l" or k == "z"})
        k = ez(t, 1.6, 2.3); a = k * (rad(3.2) + rad(2.4) * abs(sin(19 * t))); D[0].rotation_euler.z = -a; D[1].rotation_euler.z = a * .7; bpy.context.view_layer.update()
        for o, c, s in SW: u = seg(t, 1.5, 2.6); show(o, t > 1.5); o.location = c.neck.matrix_world @ V((s * .175, -.215, .40 - .24 * u))
        C(t)
    return upd


@scene([(0.02, "d_panic", "d", -5), (0.32, "m_gasp", "m", -3), (1.45, "m_boys", "m", 0), (2.3, "b_oops", "b", -2)], [(0.0, "s_burst", -1), (0.1, "s_tumble", -3), (2.42, "s_plopsmall", -7)])
def fm_burst():
    """Boom."""
    D, b, p, m = _final(); C = cam((.05, -2.95, 1.5), (.06, .4, 1.04), 28, (.05, -2.8, 1.5), (.06, .4, .98), 2.8); J = PH.junk(92, 12); rnd = random.Random(5); W = (CX - .70, CX + .70, 1.50, 2.06)
    p0 = [(CX + rnd.uniform(-.55, .55), 1.52 + rnd.uniform(.14, .42), .15 + .02 * i) for i in range(len(J))]; f = PH.simulate([r for _, r in J], p0, [(0, 0, 0)] * len(J), 3.2, W, [(PO["d"][0], PO["d"][1], .21, 1.3), (PO["b"][0], PO["b"][1], .18, 1.0), (PO["m"][0], PO["m"][1], .24, 1.8)], push=5.6)
    hat = PH.junk(1, 1)[0][0]; hat.name = "last"
    bk = [(0, dict(x=PO["b"][0], y=PO["b"][1], rz=PO["b"][2], expr="shock", aL=(-24, 6, 30), aR=(-24, 6, 30))), (.1, dict(lean=0)), (.3, dict(lean=17, aL=(120, 40, 25), aR=(120, 40, 25), _e="out")), (.8, dict(lean=4)), (1.0, dict(aL=(60, 30, 40), aR=(60, 30, 40), expr="freeze")), (1.8, dict(expr="worried", turn=26, look=(.7, .3)))]
    pk = [(0, dict(x=PO["d"][0], y=PO["d"][1], rz=PO["d"][2], expr="shock", aL=(-24, 6, 30), aR=(-24, 6, 30))), (.1, dict(lean=0)), (.32, dict(lean=15, aL=(120, 40, 25), aR=(120, 40, 25), _e="out")), (.8, dict(lean=3)), (1.0, dict(aL=(60, 30, 40), aR=(60, 30, 40), expr="freeze")), (2.45, dict(expr="content", nod=5))]
    mk = [(0, dict(x=PO["m"][0], y=PO["m"][1], rz=-46, expr="joy", aL=(60, -14, 120), aR=(60, -14, 120))), (.06, dict(expr="shock")), (.3, dict(aL=(30, 40, 60), aR=(30, 40, 60), lean=-8, _e="out")), (1.2, dict(expr="neutral", lean=0, look=(-.5, 0), aL=(30, 40, 60), aR=(30, 40, 60))), (1.5, dict(aL=(-25, 45, 95), aR=(-25, 45, 95), expr="angry"))]
    def upd(t):
        a = rad(118) * (1 - (1 - seg(t, 0, .2)) ** 2) - rad(14) * ez(t, .2, .55); D[0].rotation_euler.z = -a; D[1].rotation_euler.z = a; act(b, bk, t); act(p, pk, t); act(m, mk, t)
        for i, (o, r) in enumerate(J): q, u = f(i, t); o.location = q; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = u
        bpy.context.view_layer.update(); top = p.neck.matrix_world @ V((0, 0, .47)); g = t - 2.42; hat.location = top + V((0, 0, .11 + (4.9 * g * g if g < 0 else .05 * abs(sin(14 * g)) * math.exp(-7 * g)))); show(hat, t > 1.9); C(t, .05 * math.exp(-6 * t))
    return upd


# ================================================================ 15. WHEN MOM LEAVES THE HOUSE
def bowl_mountain(name, n=16, r=.115):
    """A serving bowl piled with scoops of ice cream."""
    o = empty(name); cyl(name + "b", .16, .33, .17, mat("bwl", (90, 190, 210), .25), o, seg=40); torus(name + "r", .33, .014, mat("white", (248, 248, 246), .5), o, (0, 0, .17), seg=44, rseg=8); rings = [(7, .225, .2), (5, .15, .34), (3, .08, .47), (1, 0, .59)]; k = 0
    for c, R, z in rings:
        for i in range(c): a = i * 2 * math.pi / c + z * 5; s = PI.scoop(f"{name}s{k}", k, r); s.parent = o; s.location = (R * cos(a), R * sin(a), z); s.rotation_euler = (0, 0, k * 1.7); k += 1
    t = PI.topping(name + "t", r); t.parent = o; t.location = (0, 0, .59); return o


@scene([(0.12, "d_veggies", "d", -3)], [(0.05, "s_plate", -12)])
def ml_dinner_m():
    """With Mom watching: broccoli, straight backs."""
    S3.kitchen(fridge=False, table_h=.62); b, p, m = buddy(), dad(), mom(); C = cam((0, -2.15, 1.45), (0, .5, 1.1), 28)
    for x in (-.12, .5):
        pl = S3.plate(f"pl{x}", .15); pl.location = (x, -.02, .63); pl.scale = (1.2,) * 3
        for i in range(4): o = broccoli(f"bc{x}{i}", pl); o.location = (.06 * cos(i * 1.57), .06 * sin(i * 1.57), .03)
    fk = PH.utensil("fk", "fork", 1.1); br = broccoli("br", fk); br.location = (0, 0, .22); br.scale = (1.1,) * 3; bk = [(0, dict(x=-.1, y=.62, rz=6, expr="neutral", look=(.4, -.4))), (1.0, dict(expr="sad", look=(0, -.7)))]; pk = [(0, dict(x=.54, y=.8, rz=-10, expr="happy", look=(-.4, .2), aR=(10, 6, 40)))]; mk = [(0, dict(x=-.72, y=1.0, rz=22, expr="content", nod=0, **FOLD)), (.5, dict(nod=12)), (.8, dict(nod=0)), (1.1, dict(nod=12)), (1.4, dict(nod=0))]
    def upd(t): act(b, bk, t); act(p, pk, t); act(m, mk, t); g = V((.36, .28, 1.12 + .03 * sin(5 * t))); fk.location = g; fk.rotation_euler = (rad(-8), rad(-10), 0); H.reach(p, "L", g + V((.03, .03, 0))); C(t)
    return upd


@scene([(0.0, "d_dinner", "d", -1), (0.85, "b_munch", "b", -4), (1.05, "d_munch", "d", -5)], [(0.02, "s_thump", -7)])
def ml_dinner_d():
    """Mom is out: dinner is a mountain of ice cream."""
    S3.kitchen(fridge=False, table_h=.62); b, p = buddy(), dad(); C = cam((0, -2.15, 1.5), (0, .5, 1.16), 28); bw = bowl_mountain("bw"); s1, s2 = PH.utensil("s1", "spoon", 1.4), PH.utensil("s2", "spoon", 1.5); g1, g2 = PI.scoop("g1", 0, .045), PI.scoop("g2", 3, .05); sm = [blob(f"sm{i}", .04, mat("cream", (255, 246, 226), .5), noise=.3, seed=i, sub=2) for i in range(4)]
    bk = [(0, dict(x=-.52, y=.62, z=.12, ground=False, rz=26, expr="joy")), (.7, dict(expr="joy"))]; pk = [(0, dict(x=.54, y=.78, rz=-24, expr="joy"))]
    def bite(c, sp, gl, src, t, ph, side):
        u = ((t - .55 + ph) / .52) % 1 if t > .55 else 0; k = (.5 - .5 * cos(2 * math.pi * u)) * ez(t, .5, .8); bpy.context.view_layer.update(); mo = c.neck.matrix_world @ V((0, -.27, .15)); a = lerp(src, mo, k); d = (mo - V(src)).normalized(); g = a - V((0, 0, .11)) - d * .12 + V((side * .1, 0, 0)); sp.location = g; sp.rotation_euler = (a - g).to_track_quat("Z", "Y").to_euler(); gl.location = a + V((0, 0, .02)); show(gl, t > .55 and .12 < u < .56); hold(c, "R" if side < 0 else "L", sp, (0, 0, 0), (gl,)); return k
    def upd(t):
        z = max(0, .5 - 4.9 * t * t); h = .03 * math.exp(-9 * max(0, t - .32)) * abs(sin(22 * (t - .32))) if t > .32 else 0; bw.location = (0, .06, .63 + z * .5 + h); act(b, bk, t, lambda t, s: dict(mouth=(.75 * (.5 + .5 * cos(2 * math.pi * (t - .55) / .52 + 3.1)), .9) if t > .85 else None) if t > .85 else {}); act(p, pk, t); bite(b, s1, g1, (-.24, .20, .98), t, 0, -1); bite(p, s2, g2, (.26, .22, 1.08), t, .26, 1)
        for i, (o, c) in enumerate(zip(sm, (b, p, b, p))): show(o, t > .95 + .3 * i); o.location = c.neck.matrix_world @ V(((-.09, .1, .11, -.08)[i], -.215, (.12, .1, .17, .2)[i])); o.scale = (1.2, .5, .8)
        C(t, .02 * math.exp(-8 * max(0, t - .3)) if t > .3 else 0)
    return upd


@scene([(0.05, "d_once", "d", -3), (1.25, "b_yawn", "b", -8)], [])
def ml_book_m():
    """With Mom watching: quiet reading time."""
    b, p, m = buddy(), dad(), mom(); y = 1.28; living(); C = cam((0, -1.95, 1.42), (0, 1.0, 1.02), 28); bo = empty("bo"); Cv = mat("bkc", (200, 70, 80), .6); Pg = mat("white", (248, 248, 246), .5)
    for s in (-1, 1): block(f"boc{s}", (.24, .015, .32), Cv, bo, (s * .115, .01 - .0 * s, 0), rot=(0, 0, rad(s * 14)), bevel=.004, seg=1); block(f"bop{s}", (.22, .02, .3), Pg, bo, (s * .113, .024, 0), rot=(0, 0, rad(s * 14)), bevel=.004, seg=1)
    block("bost", (.13, .004, .13), mat("starc", (250, 210, 80), .5), bo, (.115, -.012, .02), rot=(0, rad(45), rad(14)), bevel=0, seg=1)
    bk = [(0, dict(x=.0, y=y, z=seat(COUCH), rz=0, **SIT, expr="neutral", turn=20, look=(.5, -.2))), (1.2, dict(expr="sleepy", tilt=8))]; pk = [(0, dict(x=.68, y=y, z=seat(COUCH, p.S), rz=-8, **SIT, expr="content", nod=8))]; mk = [(0, dict(x=-.72, y=y, z=seat(COUCH, m.S), rz=12, **SIT, expr="content", tilt=-5)), (.8, dict(tilt=5)), (1.6, dict(tilt=-5))]; cu = cyl("cup", .05, .06, .11, mat("cupm", (250, 220, 120), .3), seg=20)
    def upd(t): act(b, bk, t); act(p, pk, t); act(m, mk, t); q = V((.64, .76, 1.0)); bo.location = q; bo.rotation_euler = (rad(12), 0, 0); both(p, q + V((0, .03, -.08)), .19); c = V((-.62, .78, 1.04 + .03 * ez(t, .4, 1.0))); cu.location = c - V((0, 0, .05)); both(m, c, .07); C(t)
    return upd


@scene([(0.0, "d_woohoo", "d", -1), (0.35, "b_wheee2", "b", -3)], [(0.05, "s_stairs", -4), (1.0, "s_stairs", -8)])
def ml_slide_d():
    """Mom is out: the stairs are a slide."""
    th = PH.stairs(); b, p = buddy(), dad(); C = cam((0, -1.5, 1.5), (0, 1.9, 1.75), 27, (0, -3.3, 1.3), (0, .2, 1.0), 1.5); mt = PH.mattress("mt", 1.0, 1.5); b.root.parent = mt; p.root.parent = mt; pl = block("cus", (.4, .3, .14), mat("pilx", (250, 200, 80), .9), bevel=.06)
    a = 9.81 * (math.sin(th) - .28 * math.cos(th)); S0 = 3.05; bk = [(0, dict(x=0, y=-.32, z=seat(.17), rz=0, expr="joy", lL=(80, 30, 12), lR=(80, 30, 12), ground=False, aL=(95, 78, 12), aR=(95, 78, 12)))]; pk = [(0, dict(x=0, y=.28, z=seat(.17, p.S), rz=0, expr="joy", lL=(78, 34, 26), lR=(78, 34, 26), ground=False, aL=(70, 110, 12), aR=(70, 110, 12)))]
    def upd(t):
        s = S0 - .8 * t - .5 * a * t * t; v = .8 + a * t; tl = 0
        if s >= .0: y, z, pt = s * cos(th), s * sin(th) + .2, th
        else:
            v0 = math.sqrt(.8 ** 2 + 2 * a * S0); tl = (-.8 + v0) / a; u = t - tl; y = -(v0 * u - .5 * 6.5 * u * u); z = .03 + .17 * math.exp(-9 * u); pt = th * math.exp(-9 * u)
        bump = .018 * abs(sin(math.pi * s / .36)) if s > 0 else 0; mt.location = (0, y, z + bump); mt.rotation_euler = (pt, 0, .03 * sin(9 * t)); act(b, bk, t, lambda t, k: dict(side=5 * sin(11 * t), lean=-pt * 34)); act(p, pk, t, lambda t, k: dict(side=-5 * sin(11 * t + .6), lean=-pt * 30)); pl.location = arc((.2, 3.1, 2.8), (.55, .4, .6), t, .15, .9) if t < 1.05 else V((.55, .4 - .5 * min(.4, t - 1.05), .45)); pl.rotation_euler = (5 * min(t, 1.05), 3 * min(t, 1.05), 0); C(t, .012)
    return upd


@scene([(0.1, "d_night", "d", -2)], [(1.12, "s_click", -5)])
def ml_night_m():
    """With Mom watching: lights out at eight."""
    bedroom(); b, p, m = buddy(), dad(), mom(); C = cam((0, -2.35, 2.25), (0, .7, .8), 27); L = lie(b, -.1, .95, BED); bl = blanket("bk", 1.1, 1.5, .26, (-.1, .2, BED + .22)); lp = empty("lamp", None, (.0, 0, 0)); bk = [(0, dict(L, expr="happy", look=(.5, .2), nod=20)), (1.1, dict(expr="content"))]; pk = [(0, dict(x=.92, y=1.05, rz=-46, expr="content", lean=10, nod=10))]; mk = [(0, dict(x=-1.12, y=1.0, rz=48, expr="content", nod=8, **FOLD)), (.7, dict(nod=16)), (1.0, dict(nod=6))]
    G = K.area((.3, -1.4, 2.6), (0, .8, .5), 90, 1.0, (255, 220, 160)); E = [(o, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"]
    def upd(t):
        act(b, bk, t); act(p, pk, t); act(m, mk, t); H.reach(p, "L", (.3, .82, BED + .42)); k = 1 if t < 1.14 else .22
        for o, e in E: o.data.energy = e * k
        C(t)
    return upd


@scene([(0.0, "d_yeehaw", "d", -2), (0.3, "b_yay2", "b", -4)], [(0.0, "s_spring", -5), (0.95, "s_spring", -6)])
def ml_jump_d():
    """Mom is out: the bed is a trampoline."""
    bedroom(); b, p = buddy(), dad(); C = cam((0, -3.0, 1.7), (0, .5, 1.32), 27); A = .55; per = 2 * math.sqrt(2 * A / 9.81); fe = [(block(f"fe{i}", (.05, .012, .11), mat("feath", (252, 252, 250), .9), bevel=.005, seg=1), random.Random(i)) for i in range(26)]; Q = [(o, r.uniform(-1.1, 1.1), r.uniform(-.3, 1.0), r.uniform(1.3, 2.7), r.uniform(0, 6)) for o, r in fe]; pi = [block(f"pw{i}", (.42, .15, .32), mat(f"pilw{i}", PH.COL[1 + i], .95), bevel=.07) for i in range(2)]
    def upd(t):
        for c, x, y, ph, rz, pw in ((p, .46, .75, .05, -14, pi[0]), (b, -.48, .4, .05 + per / 2, 16, pi[1])):
            u = (t + ph) % per; z = 9.81 * .5 * u * (per - u); q = min(1, z / .22); act(c, [(0, dict(x=x, y=y, rz=rz, expr="joy"))], t, lambda t, s: dict(z=BED + z - .05 * (1 - q), ground=False, lL=(20 + 35 * q, 45 + 35 * q, 10 * q), lR=(20 + 35 * q, 45 + 35 * q, 10 * q), aL=(120 + 45 * q, 30, 12), aR=(120 + 45 * q, 30, 12), side=6 * sin(6 * t + ph))); pw.location = H.wpos(c.hand["L" if x > 0 else "R"]) + V((0, 0, .14)); pw.rotation_euler = (0, .3 * sin(9 * t), 0)
        for o, x, y, z, a in Q: o.location = (x + .12 * sin(3 * t + a), y, max(BED + .02, z - .42 * t)); o.rotation_euler = (1.2 * sin(3 * t + a), a + t, a)
        C(t)
    return upd


@scene([(0.0, "d_lala", "d", -4), (0.92, "m_keys", "m", -1), (2.45, "d_gulp", "d", -1)], [(0.82, "s_dooropen", -4), (2.12, "s_splat", -7)])
def ml_end():
    """The party of the year. Mom forgot her keys."""
    living(couch=False); b, p, m = buddy(), dad(), mom(); C = cam((0, -2.6, 1.42), (0, .9, 1.06), 28); X = -.94
    block("dfr", (1.02, .06, 2.16), mat("white", (248, 248, 246), .5), loc=(X, 2.385, 1.08), bevel=.01); block("dout", (.9, .02, 2.06), mat("doutm", (255, 236, 190), .5, emit=1.3), loc=(X, 2.35, 1.03), bevel=0); dr = empty("dh", None, (X - .45, 2.33, 0)); block("dd", (.9, .05, 2.06), mat("hsdm", (200, 70, 60), .5), dr, (.45, 0, 1.03), bevel=.015); sphere("ddk", .035, mat("gold", (230, 190, 70), .2, metal=.8), dr, (.82, -.05, 1.0), sub=2); m.root.location.z = 0
    _mess(7, 14, (-1.4, 1.4), (-.75, .1)); co = PI.cone("co"); co.scale = (1.7,) * 3; sc = [PI.scoop(f"sc{i}", i, .075) for i in range(3)]; cr = crown(b.neck); tw = [block(f"cf{i}", (.035, .006, .035), mat(f"cf{i % 5}", PH.COL[i % 5], .5), bevel=0, seg=1) for i in range(44)]; rnd = random.Random(3); CF = [(o, rnd.uniform(-1.3, 1.3), rnd.uniform(-.5, 1.8), rnd.uniform(1.0, 3.2), rnd.uniform(0, 6)) for o in tw]
    bk = [(0, dict(x=-.02, y=.42, rz=6, expr="joy")), (1.0, dict(expr="shock", look=(-.5, 0))), (1.35, dict(turn=-28))]; pk = [(0, dict(x=.68, y=.6, rz=-8, expr="joy")), (1.0, dict(expr="shock", look=(-.8, 0), turn=0)), (1.4, dict(turn=-34)), (2.4, dict(expr="worried"))]
    mk = [(0, dict(x=X + .06, y=2.2, rz=16, expr="happy", aR=(35, 20, 90))), (1.0, dict(y=2.0)), (1.45, dict(expr="happy")), (1.95, dict(expr="shock", aR=(35, 20, 90))), (2.3, dict(aL=(-25, 45, 95), aR=(-25, 45, 95))), (2.5, dict(expr="angry"))]
    def upd(t):
        d = 1 if t < 1.0 else 0; s = sin(11 * t); dance = lambda c, q: dict(side=11 * s * q, z=.07 * abs(s), lL=(14 * max(0, s), 26 * max(0, s)), lR=(14 * max(0, -s), 26 * max(0, -s))) if d else {}
        act(b, bk, t, lambda t, k: dict(dance(b, 1), aL=(20, 120 + 25 * s if d else 60, 25), aR=(20, 120 - 25 * s if d else 60, 25))); act(p, pk, t, lambda t, k: dict(dance(p, -1), aR=(20, 120 + 25 * s if d else 40, 25))); act(m, mk, t); dr.rotation_euler.z = -rad(96) * ez(t, .8, 1.05); show(m.root, t > .84)
        g = V((.40, .18, 1.12 + (.05 * abs(s) if d else 0))); co.location = g + V((0, 0, .06)); H.reach(p, "L", g + V((.02, -.05, -.1)))
        for i, o in enumerate(sc):
            q = g + V((0, 0, .10 + .115 * i))
            if i == 2 and t > 1.65: u = t - 1.65; q = V((g.x - .25 * u, g.y - .1 * u, max(.05, g.z + .33 - 4.9 * u * u))); o.scale = (1.35, 1.35, .55) if q.z < .06 else (1, 1, 1)
            o.location = q
        for o, x, y, z, a in CF: o.location = (x + .1 * sin(3 * t + a), y, max(.012, z - .55 * t)); o.rotation_euler = (2 * sin(4 * t + a), a + 2 * t, a) if o.location.z > .02 else (0, 0, a)
        C(t)
    return upd


# ================================================================ 16. WHEN I WAS A KID
@scene([(0.0, "b_huh2", "b", -5), (1.62, "b_gotcha", "b", -1), (2.05, "p_ribbit2", "p", -3)], [(1.12, "s_fridgeshut", -4), (1.5, "s_fridge", -2)])
def wk_fridge():
    """Does the light really go off? Close it slowly... yank it open: Grump works in there."""
    S3.kitchen(fridge=False); PH.nightify(.22, .22, (.7, .8, 1)); b = buddy(); g = grump(); D, L = PH.fridge(.42, .74); C = cam((-.12, -2.2, 1.3), (.06, .45, .98), 28); lb = empty("lb"); sphere("lbb", .06, mat("bulb", (255, 236, 150), .3, emit=3.0), lb, (0, 0, .07), sub=3); cyl("lbs", .03, .026, .05, mat("chrome", (215, 220, 226), .15, metal=.9), lb, (0, 0, -.01), seg=16); sh = [bpy.data.objects[n] for n in bpy.data.objects.keys() if n.startswith("frc1") or n.startswith("frl1") or n.startswith("frc0") or n.startswith("frl0")]; sh2 = [bpy.data.objects["frsh0.5"], bpy.data.objects["frsh0.98"]]
    bk = [(0, dict(x=-.42, y=.02, rz=62, turn=-22, expr="neutral", look=(.7, 0), lean=0)), (.5, dict(lean=6)), (1.0, dict(lean=20, tilt=14, x=-.36, expr="neutral", look=(.9, 0))), (1.42, dict(lean=16, tilt=8)), (1.6, dict(lean=-4, tilt=0, x=-.5, expr="joy", _e="out")), (2.0, dict(expr="shock"))]; gk = [(0, dict(x=.42, y=.74, z=.1, rz=-14, expr="happy", ground=True)), (1.62, dict(expr="shock", look=(-.6, 0)))]
    def upd(t):
        a = rad(100) - rad(99) * ez(t, .1, 1.12) + rad(108) * (1 - (1 - seg(t, 1.5, 1.68)) ** 2); D.rotation_euler.z = a; o = min(1, a / rad(16)); L(o if t < 1.5 or t > 1.52 else .2); act(b, bk, t); act(g, gk, t); f = t > 1.3
        show(g.root, f); show(lb, f)
        for q in sh + sh2: q.hide_render = f
        lb.location = (.26, .48, .72 + .012 * sin(30 * t)); H.reach(g, "L", (.26, .50, .68)); hx = V((.42 + .475 - .85 * cos(a), .365 - .85 * sin(a) - .1, 1.02)); 
        if (hx - V((-.2, .24, .9))).length < .62: H.reach(b, "R", hx)
        C(t)
    return upd


@scene([(0.08, "b_gogo", "b", -2), (1.32, "b_iwon", "b", -1)], [(0.0, "s_rainwin", -8)])
def wk_rain():
    """Raindrop racing on the car window."""
    K.world_flat((120, 140, 165), .55); b = buddy(); C = cam((0, -1.72, 1.34), (0, .4, 1.27), 29); R = mat("carpaint2", (240, 84, 66), .5); Bk = mat("trimk", (28, 29, 33), .5); In = mat("carint", (196, 170, 138), .85); W, HZ0, HZ1 = .60, .60, 1.96; block("dr", (3, .1, .9), R, loc=(0, -.05, HZ0 - .47), bevel=.03); block("dt", (3, .1, 1.2), R, loc=(0, -.05, HZ1 + .62), bevel=.03)
    for s in (-1, 1): block(f"ds{s}", (.9, .1, 1.2), R, loc=(s * (W + .45), -.05, (HZ0 + HZ1) / 2), bevel=.03); block(f"dg{s}", (.03, .03, HZ1 - HZ0), Bk, loc=(s * W, -.1, (HZ0 + HZ1) / 2), bevel=.01)
    for z in (HZ0, HZ1): block(f"dh{z}", (2 * W, .03, .03), Bk, loc=(0, -.1, z), bevel=.01)
    block("seatb", (.8, .16, 1.0), In, loc=(.1, 1.0, 1.0), bevel=.06); block("inb", (3, .05, 2.4), mat("carint2", (120, 112, 120), .8), loc=(0, 1.5, 1.2), bevel=0); PH.K.area((-1.6, -2.4, 3.4), (0, 0, 1.0), 120, 1.6, (225, 235, 255)); PH.K.area((0, .42, 2.3), (0, .8, 1.0), 30, .7, (255, 236, 214)); PH.K.area((-.9, .2, 1.4), (0, 1.0, 1.2), 14, .6, (255, 236, 214)); PC.pane("gls", [(-W, -.06, HZ0), (W, -.06, HZ0), (W, -.06, HZ1), (-W, -.06, HZ1)], PC.glass("wgl", (225, 238, 246), .06), None)
    block("hnd", (.26, .05, .05), mat("chrome", (215, 220, 226), .15, metal=.9), loc=(.38, -.13, .42), bevel=.02); block("hndb", (.3, .02, .1), Bk, loc=(.38, -.105, .42), bevel=.01)
    M = PC.glass("drop", (190, 226, 250), .34); M2 = mat("dropb", (120, 200, 255), .05, spec=1.0); M3 = mat("dropr", (255, 150, 170), .05, spec=1.0); rnd = random.Random(6)
    for i in range(110): x, z = rnd.uniform(-W + .04, W - .04), rnd.uniform(HZ0 + .04, HZ1 - .03); r = rnd.uniform(.006, .016); blob(f"rd{i}", r, M, None, (x, -.068, z), (1, .5, 1.25), .1, i, 2)
    dn = [(empty("da"), -.3, M2), (empty("db"), .3, M3)]; TR = []
    for k, (e, x, m) in enumerate(dn): sphere(f"dn{k}", .042, m, e, scale=(1, .55, 1.2), sub=3); cyl(f"dc{k}", .04, .004, .08, m, e, (0, 0, .024), seg=18); TR.append(blob(f"tr{k}", .5, M, None, noise=0, sub=3))
    block("fin", (2 * W, .012, .02), mat("white", (248, 248, 246), .5), loc=(0, -.082, HZ0 + .05), bevel=0, seg=1)
    for i in range(20): block(f"fc{i}", (W / 10, .014, .02), mat("ink", (40, 34, 40), .6) if i % 2 else mat("white", (248, 248, 246), .5), loc=(-W + (i + .5) * W / 10, -.084, HZ0 + .035), bevel=0, seg=1)
    za = lambda t: 1.84 - .44 * ez(t, .0, .5) - .16 * ez(t, .5, .9) - .56 * ez(t, .9, 1.28); zb = lambda t: 1.84 - .24 * ez(t, .0, .45) - .56 * ez(t, .4, .85) - .16 * ez(t, .9, 1.5)
    bk = [(0, dict(x=0, y=.42, z=-.02, rz=0, expr="shock", look=(-.6, .4), nod=6, aL=(125, -8, 118), aR=(125, -8, 118))), (.5, dict(look=(.7, 0), turn=6)), (.95, dict(look=(-.7, -.4), turn=-8)), (1.3, dict(expr="joy", turn=0, look=(0, 0), nod=-6)), (1.28, dict(aL=(125, -8, 118), aR=(125, -8, 118))), (1.45, dict(aL=(150, 14, 45), aR=(150, 14, 45), _e="out"))]
    def upd(t):
        act(b, bk, t, lambda t, s: dict(z=.10 + (.05 * abs(sin(9 * (t - 1.3))) if t > 1.3 else .012 * abs(sin(12 * t)))))
        for (e, x, m), z, tr in zip(dn, (za(t), zb(t)), TR): xx = x + .03 * sin(14 * z); e.location = (xx, -.085, z); L = 1.88 - z; tr.location = (x, -.064, z + L / 2); tr.scale = (.035, .006, max(.01, L))
        C(t)
    return upd


@scene([(0.12, "b_hup2", "b", -5), (0.86, "b_hup2", "b", -5), (1.62, "b_whoa2", "b", -2)], [(0.42, "s_pat", -9), (0.8, "s_pat", -9), (1.18, "s_pat", -9), (1.98, "s_pat", -6)])
def wk_tiles():
    """Only the red tiles are safe."""
    outdoor("park"); g = .46; block("tund", (6, 9.4, .05), mat("tlu", (176, 168, 156), .9), loc=(0, 1.7, .02), bevel=0); Rd, Wh = mat("tlr", (232, 84, 72), .6), mat("tlw", (240, 234, 220), .6); LV = [(1, 6), (0, 4), (1, 3), (0, 1), (0, 0)]
    red = lambda i, j: (i + j * 2) % 5 in (0,) or (i, j) in LV
    for j in range(-6, 14):
        for i in range(-6, 7): block(f"t{i}_{j}", (g - .02, g - .02, .06), Rd if (i, j) in LV or ((i * 3 + j * 5) % 7 == 0 and abs(i) > 1) else Wh, loc=(i * g, j * g, .03), bevel=.012, seg=2)
    b = buddy(); C = cam((.4, -.1, 1.9), (.12, 2.6, .72), 28, (.12, -2.75, 1.75), (.03, .0, .78), 2.0); pt = [V((i * g, j * g, .06)) for i, j in LV]; T = [(.10, .42), (.50, .80), (.88, 1.18), (1.42, 1.98)]
    def upd(t):
        q, air, k = pt[0], 0, 0
        for n, (a, e) in enumerate(T):
            if t >= e: q, k = pt[n + 1], n + 1
            elif t >= a: u = t - a; q = arc(pt[n], pt[n + 1], t, a, e - a); air = math.sin(math.pi * u / (e - a)); break
        last = seg(t, 1.98, 2.1); wob = sin(13 * (t - 1.98)) * math.exp(-1.2 * (t - 1.98)) if t > 1.98 else 0; ant = max(0, 1 - abs(t - 1.34) / .12) if t < 1.98 else 0
        ex = "joy" if t < 1.2 else ("shock" if t < 2.02 else ("worried" if t < 2.25 else "joy"))
        act(b, [(0, dict(expr=ex, look=(0, -.7)))], t, lambda t, s: dict(x=q.x, y=q.y, z=q.z, ground=air == 0, rz=8 * sin(3 * t), aL=(20 + 70 * air, 60 + 55 * air + 30 * wob, 15), aR=(20 + 70 * air, 60 + 55 * air - 30 * wob, 15), lL=(50 * air + 34 * ant, 70 * air + 68 * ant), lR=((18 * air + 34 * ant) if k < 3 else 62, (60 * air + 68 * ant) if k < 3 else 100), side=9 * wob, lean=10 * air + 14 * ant)); C(t)
    return upd


@scene([(0.1, "b_king", "b", -2), (1.35, "p_ribbit2", "p", -3)], [(0.0, "s_blanket", -13)])
def wk_fort():
    """The pillow castle, its king and its guard."""
    living(couch=False, night=True); PH.nightify(.30, .4, (.9, .85, 1)); b, g = buddy(), grump(); C = cam((0, -2.35, 1.3), (-.02, .6, .9), 28); M = mat("fortb", (250, 190, 90), .95); PH.tent("ft", -.22, .15, 1.55, .92, .02, 1.72, M, 3)
    for i, (x, y, z, c, r) in enumerate(((-1.12, .12, .2, 0, 0), (-1.12, .12, .58, 2, 4), (.72, .12, .2, 3, 0), (.72, .12, .58, 1, -5), (-1.1, .1, .95, 4, -4), (.7, .1, .96, 5, 6))): block(f"fp{i}", (.52, .24, .38), mat(f"pil{PH.COL[c]}", PH.COL[c], .95), loc=(x, y, z), rot=(0, rad(r), 0), bevel=.09, seg=4)
    for i in range(15): q = -1 + 2 * i / 14; sphere(f"fl{i}", .024, mat("fairy", (255, 226, 140), .3, emit=7), None, (-.22 + q * .92, .10, .04 + 1.70 * (1 - abs(q) ** 3) + .03), sub=2)
    flag("ff", (-.22, .5, 1.70)); K.area((-.22, -.1, 1.45), (-.22, .9, .8), 26, .5, (255, 214, 140)); crown(b.neck); fl = empty("fls"); cyl("fla", .03, .03, .16, mat("ink", (40, 34, 40), .6), fl, seg=16); cyl("flb", .03, .05, .05, mat("cartr", (230, 80, 70), .5), fl, (0, 0, .16), seg=18); cyl("flc", .043, .043, .008, mat("bulb", (255, 236, 150), .3, emit=3.0), fl, (0, 0, .208), seg=18)
    pot = empty("pot", g.neck, (0, .02, .33)); cyl("potb", .27, .25, .17, mat("potk", (150, 160, 175), .3, metal=.7), pot, seg=30); cyl("poth", .018, .018, .24, mat("ink", (40, 34, 40), .6), pot, (.26, 0, .05), rot=(0, rad(90), 0), seg=10); sp = PH.utensil("sp", "spoon", 2.6)
    bk = [(0, dict(x=-.22, y=.62, rz=0, expr="joy", aL=(-25, 45, 95))), (1.4, dict(expr="happy", turn=24, look=(.7, -.4)))]; gk = [(0, dict(x=.50, y=-.30, rz=-12, expr="neutral")), (1.3, dict(expr="happy")), (1.38, dict(z=0)), (1.5, dict(z=.09)), (1.62, dict(z=0))]
    def upd(t): act(b, bk, t); act(g, gk, t); q = V((.10, .32, 1.10 + .03 * sin(6 * t))); fl.location = q - V((0, 0, .04)); fl.rotation_euler = (0, .15 * sin(4 * t), 0); H.reach(b, "R", q); s = V((.20, -.46, .40)); sp.location = s; H.reach(g, "L", s); C(t)
    return upd


def _night_car(p):
    """Family car rolling to a stop at home, evening."""
    mv = PC.road(); PH.nightify(.16, .20); car = PC.Car(); b = buddy(); b.root.parent = car.body; p.root.parent = car.body; PC.belt(b, -1); PC.belt(p, 1); block("boost", (.5, .46, .08), mat("boostm", (80, 140, 210), .8), car.body, (-.42, PC.SEAT_Y, PC.SEAT_Z + .035), bevel=.03)
    for n in ("cfill-0.45", "cfill0.45"): bpy.data.objects[n].data.energy = 15; bpy.data.objects[n].data.color = (1, .84, .62)
    S = dict(lL=(84, 62), lR=(84, 62), ground=False); return mv, car, b, dict(x=-.42, y=PC.SEAT_Y + .06, z=seat(PC.SEAT_Z + .07), rz=0, **S), dict(x=.42, y=PC.SEAT_Y + .06, z=seat(PC.SEAT_Z - .06, p.S), rz=0, **S)


@scene([(0.05, "d_home", "d", -2), (1.02, "b_snorefake", "b", -2)], [(0.0, "s_carslow", -15)])
def wk_car():
    """Almost home: time to 'fall asleep'."""
    p = dad(); mv, car, b, B, P = _night_car(p); C = cam((-.12, -3.6, 1.75), (-.02, .1, 1.42), 44)
    bk = [(0, dict(B, expr="happy", look=(.5, 0))), (.55, dict(expr="shock", look=(.8, .1))), (.9, dict(expr="sleepy", tilt=0, nod=0)), (1.05, dict(tilt=17, nod=13, _e="out")), (1.95, dict(expr="smug", look=(.7, 0)))]; pk = [(0, dict(P, expr="happy")), (1.1, dict(turn=0)), (1.35, dict(turn=-32, look=(-.6, -.2), expr="content"))]
    def upd(t):
        u = min(t, .9); d = 3.2 * (u - u * u / 1.8); mv.location = (0, d, 0); br = .012 * math.exp(-5 * (t - .9)) * sin(16 * (t - .9)) if t > .9 else 0; car.set(d, 0, .010 * seg(t, 0, .4) * (t < .9) + br, 0, 0, 0, 0, (.25 * br * 20, 0)); act(b, bk, t); act(p, pk, t); bpy.context.view_layer.update()
        for h, a in (("L", 200), ("R", -20)): grab(p, h, car.wheel.matrix_world @ V((.185 * cos(rad(a)), .185 * sin(rad(a)), .03)), t)
        C(t)
    return upd


@scene([(0.0, "b_snorefake", "b", -6), (1.32, "b_hehe2", "b", -2)], [(0.0, "s_steps2", -16)])
def wk_carry():
    """...so Dad carries you in. (Dad knows.)"""
    outdoor("park", trees=False); w = house(.0, 3.6); PH.nightify(.15, .20); w.data.materials.clear(); w.data.materials.append(mat("warmw", (255, 214, 130), .5, emit=2.2)); b, p = buddy(), dad(); C = cam((-.05, -2.45, 1.5), (-.05, .5, 1.22), 28, (-.06, -2.85, 1.5), (-.06, .2, 1.2), 2.6); K.area((-1.2, -2.0, 2.6), (0, .4, 1.2), 95, 1.4, (255, 224, 180)); K.area((1.5, 2.6, 2.4), (0, .6, 1.4), 60, 1.0, (255, 196, 120)); rnd = random.Random(8)
    for i in range(26): sphere(f"star{i}", .09, mat("starm", (255, 250, 225), .5, emit=3), None, (rnd.uniform(-14, 14), 40, rnd.uniform(12, 30)), sub=1)
    cyl("pathw", 1.1, 1.1, .02, mat("pathm", (226, 206, 170), .9), None, (0, .6, 0), seg=40); e = lie(b, 0, 0, 0, 90); mv = b.lie; bk = [(0, dict(e, expr="sleepy", turn=-58, nod=10, aL=(6, 0, 0), aR=(50, -10, 60), lL=(52, 62), lR=(46, 58))), (1.25, dict(expr="smug", look=(.3, 0))), (1.32, dict(expr="joy")), (2.1, dict(expr="content"))]; pk = [(0, dict(x=.06, rz=0, expr="content", nod=8)), (1.7, dict(expr="lucky", look=(-.3, -.3), nod=4, tilt=-5))]
    def upd(t):
        y = 1.15 - .5 * t; k = H.walk(t, 1.0, 16, .018); act(p, pk, t, lambda t, s: dict({a: v for a, v in k.items() if a[0] == "l"}, y=y, z=k["z"])); z = 1.02 + k["z"]; mv.location = (-.04, y - .40, z); act(b, bk, t); H.reach(p, "R", (.34, y - .42, z - .10)); H.reach(p, "L", (-.34, y - .42, z - .08)); C(t)
    return upd

"""#14 v3 "5 Minutes Before Mom Gets Home": Buddy alone, one job per shot, everything goes under the couch cushion, and then Mom sits down.
Structure learned from the user's reference (research/ref_mom_10_minutes.md); room, props, gags and ending are ours. Runs with render.py --look."""
import math
import random

import bpy
from mathutils import Euler, Vector

import look as LOOK
from scenes import SC, V, both, popcorn, scene, sin  # noqa: F401
from scenes2 import hold
from tools.skit3d import kit as K, props_car as PC, props_home as PH, sets as Z, shot as H
from tools.skit3d.family import *  # noqa: F401,F403
from tools.skit3d.family import _trees

cos = math.cos; CY = 1.75; TY, TH = .32, .46      # couch y; coffee table y and height
SY = 1.53                                         # where people sit
WX, WZ = -1.70, 1.10                              # crayon drawing on the wall
upd_view = lambda: bpy.context.view_layer.update()


# ---------------------------------------------------------------- the room and its things
def home(frame=False, mess=True, door=False):
    """One living room for every shot, with side walls and a door on the left. frame: the picture already hides the drawing."""
    living(cy=CY); empty("mhome"); W = bpy.data.materials["wlm"]; Wh = mat("white", (248, 248, 246), .5)
    block("wr", (.2, 9, 5), W, loc=(2.75, -2, 2.5), bevel=0); block("wl1", (.2, 1.35, 5), W, loc=(-2.7, 1.72, 2.5), bevel=0); block("wl2", (.2, 6, 5), W, loc=(-2.7, -2.95, 2.5), bevel=0); block("wl3", (.2, 1.02, 2.8), W, loc=(-2.7, .55, 3.58), bevel=0)
    block("skr", (.05, 9, .14), Wh, loc=(2.63, -2, .07), bevel=.01, seg=1); block("skl", (.05, 1.3, .14), Wh, loc=(-2.58, 1.72, .07), bevel=.01, seg=1); block("ceil", (14, 12, .1), Wh, loc=(0, -1, 3.35), bevel=0)
    for y in (.05, 1.05): block(f"dj{y}", (.27, .08, 2.12), Wh, loc=(-2.7, y, 1.06), bevel=.01, seg=1)
    block("djt", (.28, 1.10, .09), Wh, loc=(-2.7, .55, 2.17), bevel=.01, seg=1); h = empty("dhinge", None, (-2.62, 1.0, 0)); D = mat("mhdoor", (120, 76, 48), .5)
    block("dleaf", (.05, .9, 2.06), D, h, (0, -.45, 1.04), bevel=.01, seg=1)
    for z in (.55, 1.5): block(f"dpan{z}", (.012, .6, .7), mat("dpanm", (96, 58, 36), .5), h, (.028, -.45, z), bevel=.01, seg=1)
    sphere("dknob", .04, mat("gold", (230, 190, 70), .2, metal=.8), h, (.07, -.82, 1.0)); block("hallw", (.1, 5, 3.4), W, loc=(-4.3, .5, 1.7), bevel=0); K.point((-3.5, .3, 2.6), 60, (255, 236, 205), .25)
    LOOK.model("modern_wooden_cabinet", (2.38, .2, 0), .72, -90); LOOK.model("potted_plant_04", (2.34, .75, .49), 1.2); LOOK.model("hanging_picture_frame_02", (2.62, .2, 1.45), 1.5, -90); LOOK.model("wicker_basket_01", (2.3, 1.75, 0), 1.6, 15)
    table(); crayon()
    if frame: f = pic_frame(); f.location = (WX, 2.36, WZ + .02); f.rotation_euler = (0, rad(3), 0)
    return h


def table():
    T = mat("dtable", (190, 128, 78), .4); block("ctop", (1.15, .5, .05), T, loc=(0, TY, TH - .025), bevel=.015)
    for x in (-.5, .5):
        for y in (-.19, .19): block(f"cl{x}{y}", (.05, .05, TH - .05), T, loc=(x, TY + y, (TH - .05) / 2), bevel=.008, seg=1)


def crayon():
    from tools.skit.draw import F
    def paint(d, im):
        R, B, Y, G = (214, 40, 50, 255), (40, 90, 210, 255), (244, 176, 20, 255), (40, 150, 70, 255); rn = random.Random(3)
        wob = lambda pts, c, w: [d.line([(x + rn.uniform(-3, 3), y + rn.uniform(-3, 3)) for x, y in pts], fill=c, width=w, joint="curve") for _ in range(3)]
        circ = lambda x, y, r: [(x + r * cos(a / 12 * math.pi), y + r * sin(a / 12 * math.pi)) for a in range(26)]
        wob(circ(480, 100, 52), Y, 11); [wob([(480 + 66 * cos(a), 100 + 66 * sin(a)), (480 + 96 * cos(a), 100 + 96 * sin(a))], Y, 9) for a in [k * .785 for k in range(8)]]
        wob([(110, 60), (230, 60), (230, 170), (110, 170), (110, 60)], R, 11); wob([(170, 170), (170, 290)], R, 11); wob([(90, 215), (250, 215)], R, 10); wob([(170, 290), (120, 350)], R, 10); wob([(170, 290), (220, 350)], R, 10); wob([(142, 100), (144, 112)], B, 12); wob([(196, 100), (198, 112)], B, 12); wob([(140, 136), (170, 150), (202, 134)], B, 9)
        wob([(290, 340), (330, 316), (370, 340), (410, 316), (450, 340), (490, 316), (560, 340)], G, 10); d.text((320, 425), "BUDDY WAS HERE", font=F(66), fill=(252, 250, 240, 255), anchor="mm")
    Z._tex_plane("crayon", Z._img("crayoni", 640, 480, paint), 0.76, .57, None, (WX, 2.396, WZ), rough=.9)


def pic_frame():
    def paint(d, im):
        d.rectangle((0, 0, 600, 480), fill=(176, 212, 226, 255)); d.ellipse((400, 60, 490, 150), fill=(250, 214, 110, 255)); d.polygon([(0, 330), (170, 150), (330, 330)], fill=(110, 140, 150, 255)); d.polygon([(200, 340), (400, 190), (600, 340)], fill=(86, 120, 128, 255)); d.rectangle((0, 320, 600, 480), fill=(120, 160, 96, 255))
    o = empty("frame"); block("frb", (.90, .035, .70), mat("picf", (120, 80, 50), .5), o, bevel=.012); block("frm", (.82, .01, .62), mat("white", (248, 248, 246), .5), o, (0, -.016, 0), bevel=0, seg=1); Z._tex_plane("fri", Z._img("frii", 600, 480, paint), .66, .5, o, (0, -.0225, 0)); return o


def sock(name, c=(250, 250, 250), s=(220, 60, 60)):
    """Tube sock lying flat, two stripes at the cuff; the cuff is at the origin and the toe points to -Y, then sideways."""
    o = empty(name); A, B = mat(f"sk{c}", c, .95), mat(f"sk{s}", s, .95); block(name + "l", (.085, .20, .042), A, o, (0, -.10, 0), bevel=.02, seg=4); block(name + "f", (.17, .085, .046), A, o, (.045, -.215, 0), rot=(0, 0, rad(-8)), bevel=.021, seg=4)
    for y in (-.012, -.052): block(f"{name}s{y}", (.091, .022, .048), B, o, (0, y, 0), bevel=.01, seg=3)
    block(name + "t", (.05, .088, .049), B, o, (.112, -.224, 0), rot=(0, 0, rad(-8)), bevel=.022, seg=4); block(name + "h", (.05, .06, .049), B, o, (-.022, -.232, 0), rot=(0, 0, rad(40)), bevel=.02, seg=4); return o


def shirt(name, k=0):
    o = blob(name, .13, mat("mhshirt2" if k else "mhshirt", (200, 80, 70) if k else (70, 120, 160), .95), noise=.35, seed=3 + k, scale=(1.35, 1.0, .5), sub=3); return o


def teddy(name="td"):
    M = mat("teddy", (176, 122, 76), .95); o = blob(name, .095, M, noise=.08, sub=3); h = blob(name + "h", .075, M, o, (0, 0, .13), noise=.06, sub=3)
    for s in (-1, 1):
        for q, r, p in (("e", .028, (s * .055, 0, .19)), ("l", .046, (s * .07, -.05, -.06)), ("a", .036, (s * .1, -.02, .04))): sphere(f"{name}{q}{s}", r, M, o, p, sub=2)
        sphere(f"{name}y{s}", .011, mat("pupil", (25, 25, 30), .15), o, (s * .028, -.07, .145), sub=2)
    sphere(name + "n", .026, mat("teddyn", (230, 196, 150), .9), o, (0, -.068, .12), sub=2); return o


def things():
    """The nine things Buddy picks up: (object, radius). The same ones come back at the end."""
    a = [(shirt("t0"), .12), (F_ball("t1", "soccer"), .105), (teddy("t2"), .12), (shirt("t3", 1), .12), (block("t4", (.16, .16, .16), mat("tb1", (60, 140, 210), .5), bevel=.025), .1), (sock("t5"), .08), (box("t6", (.24, .2, .17)), .125), (F_ball("t7", "basket"), .115), (sock("t8", (250, 214, 90), (60, 120, 190)), .08)]
    return a


def F_ball(n, k): return ball(n, .11, k)


def pizza(name="pz"):
    """Open take-away box with two slices left (no brand)."""
    o = empty(name); C = mat("card", (196, 146, 92), .85); block(name + "b", (.34, .34, .035), C, o, (0, 0, .018), bevel=.004, seg=1)
    for k in range(4): a = k * math.pi / 2; block(f"{name}w{k}", (.34, .012, .05), C, o, (.166 * cos(a), .166 * sin(a), .03), rot=(0, 0, a + math.pi / 2), bevel=.003, seg=1)
    for i, a in enumerate((20, 75)):
        me = bpy.data.meshes.new(f"{name}s{i}"); r = .15; p = [(0, 0), (r * cos(rad(a)), r * sin(rad(a))), (r * cos(rad(a + 40)), r * sin(rad(a + 40)))]; me.from_pydata([(x, y, z) for z in (0, .014) for x, y in p], [], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]); K._obj(f"{name}s{i}", me, o, (-.03, -.05, .038), material=mat("cheese", (246, 190, 70), .5))
        for q in (.4, .75): cyl(f"{name}p{i}{q}", .018, .018, .006, mat("pepp", (178, 44, 34), .5), o, (-.03 + r * q * cos(rad(a + 20)), -.05 + r * q * sin(rad(a + 20)), .052), seg=16)
    return o


def cup(name, c=(230, 70, 60)):
    o = empty(name); cyl(name + "c", .034, .046, .12, mat(f"cup{c}", c, .4), o, seg=24); cyl(name + "r", .048, .048, .008, mat("white", (248, 248, 246), .5), o, (0, 0, .117), seg=24); cyl(name + "s", .005, .005, .1, mat("white", (248, 248, 246), .5), o, (.01, 0, .12), rot=(rad(8), rad(12), 0), seg=8); return o


def bag(name="bag"):
    """Black bin bag held by its open rim; origin at the rim."""
    M = mat("bagm", (22, 22, 26), .22, spec=.8); o = empty(name); b = blob(name + "b", .2, M, o, (0, 0, -.27), scale=(1, .9, 1.15), noise=.22, seed=4, sub=4); cyl(name + "n", .12, .15, .13, M, o, (0, 0, -.12), seg=28); torus(name + "r", .15, .016, M, o, (0, 0, 0), seg=30, rseg=8); cyl(name + "i", .14, .14, .004, mat("bagin", (6, 6, 8), .9), o, (0, 0, -.012), seg=28); o["b"] = 1; return o, b


def cheeks(c):
    """Stuffed cheeks: two bumps on the head."""
    return [sphere(f"{c.name}ck{s}", .088, mat("skin", K.SKIN, .45), c.neck, (s * .135, -.175, .135), scale=(1, .9, .92), sub=4) for s in (-1, 1)]


def puff(ck, k): [setattr(o, "scale", (max(.01, k),) * 3) or show(o, k > .05) for o in ck]


def cushions(open0=0.0, lump0=0.0, lump1=0.0, tilt=0.0, fly=None):
    """Seat cushions of the couch: 0 (left) can open on its back edge (deg) or ride up on what is under it (m)."""
    for i, l in enumerate((lump0, lump1)):
        o = bpy.data.objects[f"couch_seat{i}"]; a = rad(open0) if i == 0 else 0
        o.location = ((i - .5) * 1.2, .35 - .39 * cos(a), .5 + .39 * sin(a) + l); o.rotation_euler = (-a + tilt * l, .35 * l * (1 if i else -1), 0)


def lie_flat(o, x, y, z, rz=0): o.location = (x, y, z); o.rotation_euler = (0, 0, rad(rz))


def scatter(T, spots):
    for (o, r), (x, y, a) in zip(T, spots): lie_flat(o, x, y, {5: .03, 8: .03, 0: .045, 3: .045}.get(int(o.name[1:]), r * .95), a)


SPOTS = [(1.02, .75, 20), (.62, .72, 0), (.95, .3, 160), (.72, -.02, 70), (1.12, -.2, 30), (.70, -.42, 200), (1.02, -.62, 12), (.62, -.80, 0), (.95, -.95, 100)]


def table_mess():
    P = pizza(); lie_flat(P, .02, TY, TH, 4); I = [(P, .19), (cup("c1"), .06), (Z.can("cn1", (40, 110, 220)), .05), (cup("c2", (60, 150, 90)), .06), (blob("nap", .05, mat("white", (248, 248, 246), .5), noise=.5, seed=5, sub=2), .05), (Z.can("cn2", (230, 90, 40)), .05)]
    for (o, r), (x, y) in zip(I[1:], ((.32, TY - .1), (.42, TY + .08), (-.28, TY + .1), (-.36, TY - .1), (.27, TY + .13))): lie_flat(o, x, y, TH + (.03 if o.name == "nap" else 0))
    return I


def phone(name="mp", clean=True):
    """Our own phone (no brand): dark glass back with one lens. The screen (lock screen with Mom's message) faces -Y."""
    from tools.skit.draw import F
    o = empty(name); block(name + "b", (.2, .02, .4), mat("phoneb", (30, 32, 42), .18, spec=.8), o, bevel=.03, seg=5)
    for z in (.14, .085): cyl(f"{name}c{z}", .02, .02, .008, mat("lens", (12, 12, 16), .05, spec=1), o, (.055, .009, z), rot=(rad(-90), 0, 0), seg=24)
    def paint(d, im):
        for y in range(1200): u = y / 1200; d.line((0, y, 600, y), fill=(int(46 + 190 * u), int(60 + 60 * u), int(150 - 20 * u), 255))
        d.ellipse((-160, 760, 420, 1340), fill=(255, 158, 84, 255)); d.ellipse((280, 880, 760, 1360), fill=(250, 110, 100, 255)); W = (255, 255, 255, 255); d.text((300, 330), "4:55", font=F(190), fill=W, anchor="mm"); d.text((300, 205), "Friday", font=F(50), fill=W, anchor="mm")
        d.rounded_rectangle((26, 490, 574, 750), 46, fill=(255, 250, 244, 255)); d.ellipse((52, 556, 178, 682), fill=(70, 170, 165, 255)); d.ellipse((86, 578, 144, 636), fill=(250, 226, 200, 255)); d.pieslice((66, 630, 164, 740), 180, 360, fill=(120, 64, 34, 255)); d.text((204, 550), "MOM", font=F(58), fill=(30, 30, 40, 255), anchor="lm"); d.text((204, 626), "Home in", font=F(56), fill=(30, 30, 40, 255), anchor="lm"); d.text((204, 696), "5 min!", font=F(66), fill=(214, 40, 50, 255), anchor="lm")
        x, y, r = 470, 696, 22; d.ellipse((x - 2 * r, y - r * 1.5, x, y + r * .5), fill=(230, 50, 70, 255)); d.ellipse((x, y - r * 1.5, x + 2 * r, y + r * .5), fill=(230, 50, 70, 255)); d.polygon([(x - 1.85 * r, y), (x + 1.85 * r, y), (x, y + 2 * r)], fill=(230, 50, 70, 255))
    t = Z._tex_plane(name + "s", Z._img(name + "i", 600, 1200, paint), .184, .372, o, (0, -.0112, 0)); m = t.data.materials[0].node_tree; P = m.nodes["Principled BSDF"]; tx = [n for n in m.nodes if n.type == "TEX_IMAGE"][0]; m.links.new(tx.outputs["Color"], P.inputs["Emission Color"]); P.inputs["Emission Strength"].default_value = .4; return o


def fcam(loc, tgt, lens=28, roll=0.0):
    """Free camera: loc and tgt are functions of t (or fixed points)."""
    f = lambda v, t: V(v(t)) if callable(v) else V(v); o = K.camera(f(loc, 0), f(tgt, 0), lens)
    def upd(t, shake=0.0):
        o.location = f(loc, t) + V((sin(71 * t), 0, sin(93 * t))) * shake; K.look_at(o, f(tgt, t) + V((sin(71 * t), 0, sin(93 * t))) * shake * .5)
        if roll: o.rotation_euler.rotate_axis("Z", rad(roll))
        F["d"] = None
    F = {}; return upd


def run_to(t, a, b, t0, t1, sp=2.4):
    """Walk cycle fields while moving a -> b between t0 and t1."""
    u = seg(t, t0, t1); p = V((*a, 0)).lerp(V((*b, 0)), u); w = H.walk(t, sp, 40, .05) if 0 < u < 1 else {}; return p, w


FOC, ZOOM = {}, {}


def focus(n, p, z=1.0): FOC[n] = p; ZOOM[n] = z; LOOK.FOC[n] = p; LOOK.ZOOM[n] = z


# ---------------------------------------------------------------- the shots
focus("mh_bored", (-.8, 1.5, 1.0))
@scene([(0.12, "b_sigh", "b", -10), (1.62, "b_yelp", "b", -4)], [(0.5, "s_buzz", -14), (0.8, "s_grab", -16)])
def mh_bored():
    """From above: bored on the couch. The phone buzzes, one look, and the face falls apart."""
    home(); b = buddy(); L = lie(b, -.36, 1.5, COUCH + .02, 90); ph = phone(); pc = popcorn(); lie_flat(pc, -.52, .98, .02); c = K.camera((-.7, 1.5, 2.1), (-.7, 1.5, 0), 30)
    bk = [(0, dict(L, expr="bored", look=(-.4, .2), tilt=9, turn=0, nod=-4, aL=(15, 30, 20), aR=(20, 25, 70))), (.5, dict(look=(-.4, .2))), (.62, dict(look=(.9, .3), turn=10)), (.95, dict(aR=(20, 25, 70), turn=10, look=(.9, .3))), (1.2, dict(look=(.8, .1), turn=14)), (1.42, dict(expr="bored")), (1.5, dict(expr="pain", nod=-4)), (1.62, dict(expr="shock", nod=22, look=(.7, 0), _e="out"))]
    def upd(t):
        u = ez(t, .78, 1.15); k = ez(t, 1.6, 1.72); act(b, bk, t); ph.location = lerp((-.42, 1.87, COUCH + .12), (-.62, 1.80, 1.20 + .03 * k), u); ph.rotation_euler = Euler((rad(90 - 24 * u), 0, rad(90 - 16 * u)), "XYZ"); ph.scale = (.9,) * 3; ph.location.x += .006 * sin(95 * t) if .5 < t < .95 else 0
        if u > .02: H.reach(b, "R", ph.location + V((.16, .0, -.02)))
        c.location = V((-.70, 1.50, 2.12 - .12 * k)) + V((sin(70 * t), sin(90 * t), 0)) * .012 * math.exp(-6 * max(0, t - 1.6)) * (t > 1.6); c.rotation_euler = (0, 0, rad(90 + 13))
    return upd


focus("mh_msg", (0, 0, 1.2))
@scene([], [(0.0, "s_pop", -4)])
def mh_msg():
    """The message, big."""
    home(); b = buddy(); ph = phone(); ph.location = (-.5, .6, 1.2); C = fcam(lambda t: (-.5 + .01 * t, .09 - .03 * ez(t, 0, .9), 1.2), (-.5, .6, 1.2), 30); h = block("thumb", (.075, .06, .16), mat("skin", K.SKIN, .45), None, (-.385, .575, 1.08), rot=(0, rad(-24), 0), bevel=.03, seg=5)
    def upd(t):
        act(b, [(0, dict(x=-.5, y=3.5))], t); s = .003 * sin(60 * t); ph.location = (-.5 + s, .6, 1.2); ph.rotation_euler = (rad(4), rad(4), rad(-3)); C(t)
    return upd


focus("mh_up", (-.5, 1.4, 1.1))
@scene([(0.62, "b_uhoh2", "b", -6)], [(0.0, "s_spring", -9), (0.3, "s_swish2", -15)])
def mh_up():
    """Bolt upright. Look left, look right: the mess."""
    home(); b = buddy(); T = things(); scatter(T, [(-1.0, .2, 20), (.86, .25, 0), (-.95, .72, 200), (.95, .75, 70), (-.72, -.12, 30), (.78, -.1, 200), (1.15, -.15, 12), (-1.2, -.25, 0), (-.25, -.12, 100)]); table_mess(); pc = popcorn(); lie_flat(pc, .1, 1.45, COUCH + .02); C = fcam(lambda t: (-.05 - .1 * ez(t, .3, 1.2), -1.15, 1.02), (-.30, 1.2, .86), 26)
    bk = [(0, dict(SIT, x=-.5, y=SY, z=seat(COUCH), lean=-24, expr="shock", nod=-10, aL=(40, 30, 40), aR=(40, 30, 40))), (.16, dict(lean=10, nod=4, _e="out")), (.28, dict(lean=4, turn=0, look=(0, -.2))), (.42, dict(turn=38, look=(.9, -.4), aL=(20, 14, 40), aR=(20, 14, 40))), (.62, dict(turn=38)), (.78, dict(turn=-38, look=(-.9, -.4))), (.98, dict(turn=-36, lean=4)), (1.12, dict(turn=0, lean=26, look=(0, 0), aL=(-40, 20, 30), aR=(-40, 20, 30)))]
    def upd(t):
        hopz = .10 * math.sin(math.pi * seg(t, 0, .2)); act(b, bk, t, lambda t, s: dict(z=s["z"] + hopz)); cushions(0, .02 * sin(30 * t) * math.exp(-9 * t)); C(t)
    return upd


focus("mh_table", (0, .5, .8))
@scene([(0.72, "b_hup2", "b", -11)], [(0.0, "s_steps2", -10), (0.60, "s_canfall", 1), (1.2, "s_bag", 0)])
def mh_table():
    """Empty frame; he runs in with a bin bag and sweeps the table with one arm."""
    home(); b = buddy(); I = table_mess(); g, gb = bag(); C = fcam((-.06, -1.34, 1.0), lambda t: (-.06 - .16 * ez(t, .5, 1.2), .5, .66), 27); st = [(o, r, V(o.location), {}) for o, r in I]; Y = .86
    x = lambda t: 1.75 - 1.18 * ez(t, .0, .46) - .98 * ez(t, .56, 1.14) - 1.5 * (seg(t, 1.38, 1.8) ** 1.5)
    bk = [(0, dict(y=Y, rz=-52, expr="worried", lean=12, look=(-.6, -.5))), (.46, dict(rz=0, lean=30, turn=-18)), (.56, dict(expr="angry", lean=32)), (1.12, dict(lean=34, expr="angry")), (1.3, dict(lean=6, expr="worried", rz=-20, nod=0)), (1.45, dict(rz=-74, lean=16))]
    def upd(t):
        w = H.walk(t, 2.6, 40, .05) if (t < .46 or t > 1.38) else H.walk(t, 1.5, 16, .0); X = x(t); act(b, bk, t, lambda t, s: dict({k: v for k, v in w.items() if k[0] == "l" or k == "z"}, x=X, aL=(40, 20, 40), aR=(30, 12, 50)))
        bk_ = ez(t, .30, .54); bagp = V(((X - .38) * (1 - bk_) - .74 * bk_, .80 - (.80 - TY - .14) * ez(t, .44, .56), TH + .02)) if t < 1.24 else V((X - .34, .62, .66 + .08 * ez(t, 1.24, 1.4))); g.location = bagp; full = ez(t, .7, 1.2); gb.scale = (.72 + .4 * full, .66 + .36 * full, .9 + .3 * full); H.reach(b, "L", bagp + V((.13, .06, .02)))
        hx = X + .06 - .24 * ez(t, .7, 1.14)
        if .4 < t < 1.26: H.reach(b, "R", (hx, TY + .16, TH + .12), guess=(60, -10, 20))
        for o, r, p0, m in st:
            edge = hx - .06 - r; n = p0.x
            if t > .5: n = min(p0.x, max(edge, -9))
            if n < -.60 and "t" not in m: m["t"] = t
            if n < -.60:
                k = max(0, (-.60 - n)); show(o, k < .17 and t < 1.22); o.location = (n - .02, lerp((0, p0.y, 0), (0, TY + .14, 0), min(1, k / .1)).y, p0.z - 6 * k * k); o.rotation_euler.y = -5 * k
            else: show(o, True); o.location = (n, p0.y, p0.z); o.rotation_euler.y = .06 * sin(40 * n) * (n != p0.x)
        C(t)
    return upd


def carry(b, T, slots, got):
    """Things in his arms: got(i) 0..1 lifts thing i from the floor into its slot in front of his chest."""
    upd_view(); M = b.spine.matrix_world
    for i, ((o, r), s) in enumerate(zip(T, slots)):
        u = got(i)
        if u > 0: q = M @ V(s); p0 = o["p0"] if "p0" in o else tuple(o.location); o["p0"] = p0; o.location = V(p0).lerp(q, u) + V((0, 0, .15 * math.sin(math.pi * u))); o.rotation_euler = (.5 * i * u, .3 * i * u, i + b.root.rotation_euler.z * u)


SLOT = [(-.12, -.27, .06), (.13, -.28, .07), (0, -.33, .20), (-.16, -.28, .27), (.16, -.29, .29), (0, -.36, .37), (-.07, -.31, .47), (.12, -.31, .56), (-.05, -.33, .68)]


focus("mh_floor", (.8, .0, .7))
@scene([(1.12, "b_mmph", "b", -11)], [(0.05, "s_steps2", -11), (0.12, "s_grab", -5), (0.7, "s_grab", -5)])
def mh_floor():
    """Floor level: he comes at the camera picking everything up, until the pile has no face."""
    home(); b = buddy(); T = things(); scatter(T, SPOTS); C = fcam(lambda t: (.72, -2.1, .42), lambda t: (.78, .3, .66 + .06 * ez(t, .5, 1.2)), 24); at = [.12 + .125 * i for i in range(9)]
    def upd(t):
        y = 1.02 - 1.42 * seg(t, 0, 1.25); u = seg(t, 1.42, 1.8) ** 1.4; k = abs(sin(math.pi * (t - .12) / .25)) * (t < 1.2); w = H.walk(t, 2.2, 32, .04) if t < 1.25 or t > 1.42 else {}
        act(b, [(0, dict(expr="worried", look=(0, -.7))), (.9, dict(expr="worried", look=(0, 0))), (1.42, dict(rz=0)), (1.55, dict(rz=-82))], t, lambda t, s: dict({a: v for a, v in w.items() if a[0] == "l"}, x=.85 - 2.4 * u, y=y, lean=(14 + 22 * k) * (1 - ez(t, 1.15, 1.3)) - 8 * ez(t, 1.15, 1.35), nod=-6, crouch=0))
        n = sum(t > a for a in at); upd_view(); both(b, b.spine.matrix_world @ V((0, -.30, .10)), .20, axis=(cos(b.root.rotation_euler.z), math.sin(b.root.rotation_euler.z), 0)); carry(b, T, SLOT, lambda i: ez(t, at[i], at[i] + .13)); C(t, .006 * (t > 1.2))
    return upd


focus("mh_stuff", (-.55, 1.2, .8))
@scene([(0.62, "b_grr", "b", -12), (1.12, "b_hup2", "b", -8)], [(0.0, "s_steps2", -13), (0.12, "s_swish2", -12), (0.32, "s_toss", -8), (0.86, "s_thump", -7), (1.24, "s_spring", -3)])
def mh_stuff():
    """Everything under the couch cushion. It does not want to lie flat, so he lands on it."""
    home(); b = buddy(); T = things(); C = fcam((.62, .02, 1.62), lambda t: (-.58, 1.36, .70 + .14 * ez(t, 1.0, 1.25)), 26); X = -.58; rnd = random.Random(4); tg = [V((X + rnd.uniform(-.38, .38), 1.55 + rnd.uniform(-.12, .2), .5)) for _ in T]; rel = {}
    def upd(t):
        J = seg(t, 1.0, 1.24); jy = lerp((0, .92, 0), (0, SY - .02, 0), J).y; op = 62 * ez(t, .1, .3) * (1 - ez(t, .74, .86)); lm = .15 * ez(t, .3, .8)
        if t > 1.24: q = t - 1.24; lm = .035 + .10 * math.exp(-5.5 * q) * cos(17 * q) * (1 if q > .03 else 1)
        base = seat(COUCH) + lm
        if t < 1.0: act(b, [(0, dict(x=X + .1, y=.55, rz=172, lean=4, expr="worried")), (.14, dict(x=X, y=.92, _e="lin")), (.3, dict(lean=26, rz=180)), (.7, dict(lean=40)), (.86, dict(lean=34)), (1.0, dict(lean=0, lL=(24, 48), lR=(24, 48)))], t, lambda t, s: H.walk(t, 2.4, 36, .04) if t < .14 else {})
        else: act(b, [(1.0, dict(SIT, x=X, expr="angry")), (1.24, dict(expr="pain")), (1.5, dict(expr="worried", look=(0, -.9))), (1.72, dict(expr="content"))], t, lambda t, s: dict(y=jy, rz=180 + 180 * ez(t, 1.0, 1.2), z=(base * J + .42 * math.sin(math.pi * J) * (J < 1)), lL=(88 * J, 88 * J), lR=(88 * J, 88 * J), aL=(20 + 90 * (1 - ez(t, 1.24, 1.5)), 40, 20), aR=(20 + 90 * (1 - ez(t, 1.24, 1.5)), 40, 20)))
        upd_view()
        for i, (o, r) in enumerate(T):
            q = b.spine.matrix_world @ V(SLOT[i]); t0 = .30 + .035 * i
            if t < t0: o.location = q; rel[i] = q; show(o, True)
            else: o.location = arc(rel.get(i, V((X, .8, .95))), tg[i], t, t0, .2); show(o, t < .84)
            o.rotation_euler = (i, i * 2 + 6 * seg(t, t0, t0 + .2), i)
        if t < .12: both(b, b.spine.matrix_world @ V((0, -.3, .1)), .2, axis=(-1, 0, 0))
        elif t < .95:
            a = rad(op); H.reach(b, "R", (X + .28, CY + .35 - .74 * cos(a), .5 + .74 * sin(a) + lm)); u = ((t - .3) / .14) % 1 if t < .74 else 1; H.reach(b, "L", (X - .12, 1.12 + .2 * u, .78 - .1 * u) if t < .74 else (X - .24, CY + .35 - .74 * cos(a), .5 + .74 * sin(a) + lm + .04))
        cushions(op, lm); C(t, .012 * math.exp(-8 * (t - 1.24)) if t > 1.24 else 0)
    return upd


focus("mh_gulp", (.5, .3, 1.2))
@scene([], [(0.05, "s_swish2", -14), (0.34, "s_popfall", 0), (0.78, "s_gulp", -4), (1.15, "s_chewfull", -5)])
def mh_gulp():
    """Last of the popcorn: the whole bucket at once."""
    home(); b = buddy(); ck = cheeks(b); pc = popcorn(); pc.scale = (1.25,) * 3; C = fcam((.52, -1.02, 1.2), lambda t: (.52, .5, 1.12 - .03 * ez(t, .9, 1.2)), 30); X, Y = .5, .62; M = mat("popy", (255, 240, 190), .8); rnd = random.Random(2); FP = [(blob(f"fly{i}", .03, M, noise=.4, seed=i, sub=2), rnd.uniform(.5, .95), V((rnd.uniform(-.7, .7), rnd.uniform(-.8, -.2), rnd.uniform(.2, 1.1)))) for i in range(20)]
    bk = [(0, dict(x=X, y=Y, z=-.75, expr="shock", look=(0, -.9), nod=8)), (.16, dict(z=0, _e="out")), (.3, dict(expr="chomp", nod=6)), (.44, dict(nod=-24, lean=-10, expr="chomp")), (.98, dict(nod=-26, lean=-12)), (1.1, dict(nod=4, lean=2, expr="full", look=(0, 0))), (1.36, dict(turn=-24, look=(-1, 0))), (1.55, dict(turn=0, look=(0, 0))), (1.8, dict(turn=30, look=(1, 0)))]
    def upd(t):
        ch = 1.8 * sin(26 * t) * (t > 1.1); act(b, bk, t, lambda t, s: dict(nod=s["nod"] + ch, lL=(55 * (1 - ez(t, 0, .2)), 70 * (1 - ez(t, 0, .2))), lR=(55 * (1 - ez(t, 0, .2)), 70 * (1 - ez(t, 0, .2))))); upd_view(); u = ez(t, .28, .46) * (1 - ez(t, .98, 1.12)); m = b.neck.matrix_world @ V((0, -.23, .15)); f = b.spine.matrix_world @ V((0, -.38, .22))
        a = rad(118 * u); d = V((0, -math.sin(a), 0)) + V((0, 0, 0)); top = V((0, sin(a), cos(a))) * .235; p1 = m - top + V((0, -.02, .03)); pc.location = f.lerp(p1, u); pc.rotation_euler = (-a, 0, 0)
        for o in pc.children:
            if o.name.startswith("popc"): show(o, t < .62)
        both(b, pc.location + V((0, sin(a), cos(a))) * .11, .135); puff(ck, .3 + .7 * ez(t, .5, .95) if t > .5 else 0)
        for o, t0, v in FP: q = t - t0; show(o, q > 0); o.location = m + V((0, -.06, .02)) + v * max(0, q) + V((0, 0, -4.9 * max(0, q) ** 2))
        C(t)
    return upd


focus("mh_wall", (-1.8, 2.1, 1.1))
@scene([], [(0.18, "s_steps2", -11), (0.42, "b_mmph", -10), (0.68, "s_swish2", -14), (0.80, "s_hang", 0), (1.10, "s_creaksoft", -3)])
def mh_wall():
    """BUDDY WAS HERE, in crayon. Not any more."""
    home(); b = buddy(); ck = cheeks(b); f = pic_frame(); C = fcam(lambda t: (-1.86, .42 + .10 * ez(t, 0, .4) - .26 * ez(t, .9, 1.3), 1.10), (-1.80, 2.4, 1.06), 27)
    bk = [(0, dict(x=-2.75, y=1.80, rz=20, turn=20, expr="fullshock", look=(.9, 0), lean=8)), (.30, dict(x=-2.75)), (.46, dict(x=-2.26, lean=0, _e="out")), (.62, dict(rz=20, x=-2.26, turn=30)), (.78, dict(rz=66, x=-2.20, turn=20)), (1.0, dict(rz=66, turn=20, expr="fullshock")), (1.16, dict(rz=6, turn=0, look=(0, 0), expr="full")), (1.34, dict(turn=0, tilt=0)), (1.5, dict(turn=16, tilt=6, look=(.8, 0)))]
    def upd(t):
        act(b, bk, t, lambda t, s: {k: v for k, v in H.walk(t, 2.6, 24, .03).items() if k[0] == "l"} if .3 < t < .46 else {}); puff(ck, 1); upd_view(); u = ez(t, .64, .80); W = V((WX, 2.355, WZ + .01)); r = b.root.rotation_euler.z; f0 = b.spine.matrix_world @ V((.02, -.32, .02)); f.location = f0.lerp(W, u) + V((0, -.10 * math.sin(math.pi * u), 0)); til = 14 * math.exp(-5 * max(0, t - 1.05)) * cos(16 * max(0, t - 1.05)) * (t > 1.05) + 3 * (t > .8); f.rotation_euler = (0, rad(til), r * (1 - ez(t, .58, .76)))
        if t < .64: both(b, f.location + V((0, -.03, -.06)), .42, axis=(cos(r), math.sin(r), 0))
        elif t < 1.05: H.reach(b, "L", f.location + V((-.30, -.06, .02))); H.reach(b, "R", f.location + V((-.42, -.06, -.12)))
        C(t, .008 * math.exp(-9 * (t - .80)) if t > .80 else 0)
    return upd


focus("mh_window", (0, .7, 1.2))
@scene([], [(0.0, "s_carin", -10), (0.45, "s_honk", -6), (0.76, "b_mmph", -8)])
def mh_window():
    """Over his shoulder: Mom's car rolls into the driveway. He turns around."""
    K.world_sky((70, 140, 230), (200, 225, 245), 1.1); K.sun((50, 0, -30), 3.6, 3); K.area((-1.2, -1.7, 2.6), (0, .6, 1.1), 130, 1.4, (255, 240, 220)); W = mat("wlwin", (92, 138, 158), .95); Wh = mat("white", (248, 248, 246), .5); block("wfl", (6, 5, .1), mat("flw", (200, 160, 110), .5), loc=(0, -1.4, -.05), bevel=0); block("wsk", (5, .05, .14), Wh, loc=(0, 1.085, .07), bevel=.01, seg=1); w, z0, z1 = .78, .82, 2.05
    for n, d, l in (("a", (2 * w, .2, z0), (0, 1.2, z0 / 2)), ("b", (2 * w, .2, 2), (0, 1.2, z1 + 1)), ("c", (2, .2, 4), (-w - 1, 1.2, 2)), ("d", (2, .2, 4), (w + 1, 1.2, 2))): block("ww" + n, d, W, loc=l, bevel=0)
    for n, d, l in (("a", (2 * w + .16, .28, .07), (0, 1.18, z0)), ("b", (2 * w + .16, .26, .07), (0, 1.18, z1)), ("c", (.07, .26, z1 - z0), (-w, 1.18, (z0 + z1) / 2)), ("d", (.07, .26, z1 - z0), (w, 1.18, (z0 + z1) / 2)), ("e", (.035, .06, z1 - z0), (0, 1.24, (z0 + z1) / 2)), ("f", (2 * w, .06, .035), (0, 1.24, 1.55))): block("wn" + n, d, Wh, loc=l, bevel=.01, seg=1)
    for s in (-1, 1):
        for k in range(3): block(f"wc{s}{k}", (.1, .07, 1.6), mat("curt", (240, 170, 70), .9), loc=(s * (w + .02 + .09 * k), 1.02 - .03 * (k % 2), 1.45), bevel=.03)
    from tools.skit3d import sets2 as S2
    block("ground", (60, 40, .2), S2.mat_grass(), loc=(0, 22, -.1), bevel=0); block("drive", (3.0, 24, .04), S2.mat_noise("asph2", (150, 148, 144), (168, 166, 160), 30, .9, .2), loc=(.55, 13.4, .01), bevel=0); _trees([(-4.5, 14), (5.6, 15), (-8, 17), (8.5, 19), (2.8, 24), (-1.5, 25)]); car = PC.Car((60, 150, 170))
    for o in car.root.children_recursive:
        if o.name.startswith(("cbask", "cmat", "cstr", "crk", "crx", "cfill")): o.hide_render = True
        if o.name == "cplate": o.hide_render = True
    m = mom(); m.root.parent = car.body; b = buddy(); ck = cheeks(b); C = fcam(lambda t: (-.42, -1.35 + .06 * t, 1.36), (.02, 1.2, 1.24), 27)
    bk = [(0, dict(x=-.24, y=.72, rz=176, z=0, lean=10, turn=0, expr="full")), (.62, dict(rz=176, turn=0, lean=12)), (.78, dict(turn=0, rz=20, lean=-4, expr="fullshock", look=(0, 0), _e="out")), (1.0, dict(rz=8))]
    def upd(t):
        puff(ck, 1); act(b, bk, t, lambda t, s: dict(aL=(60, 14, 60), aR=(60, 14, 60)) if t < .66 else dict(aL=(20, 100, 60), aR=(20, 100, 60), side=1.5 * sin(40 * t))); d = 1.5 * (1 - ez(t, -.35, .72)); car.set(-d, 0, .025 * math.exp(-8 * max(0, t - .6)) * (t > .55), 0, 0, 0, 0); car.root.location = (.75, 6.6 + d, .03); act(m, [(0, dict(SIT, x=.42, y=PC.SEAT_Y, z=seat(PC.SEAT_Z, m.S), rz=0, expr="happy", aL=(70, 0, 30), aR=(70, 0, 30)))], t); C(t)
    return upd


focus("mh_leg", (-.5, 1.25, .6))
@scene([], [(0.0, "s_stretch", -9), (0.34, "s_steps2", -12), (0.64, "s_stretch", -8), (0.96, "s_plopsmall", -4), (1.20, "s_plopsmall", -1), (1.32, "b_mmph", -11), (1.72, "s_spring", -8)])
def mh_leg():
    """The teddy still sticks out. Push it in here, and a sock comes out there."""
    home(frame=True); b = buddy(); ck = cheeks(b); td = teddy("tdx"); td.scale = (1.45,) * 3; td.rotation_mode = "ZYX"; sk = sock("skx"); sk.scale = (1.5,) * 3
    C = fcam(lambda t: (-.86 + .50 * ez(t, 1.1, 1.4), .30 - .62 * ez(t, .30, .62) - .34 * ez(t, 1.1, 1.4), .84 + .2 * ez(t, .3, .62)), lambda t: (-.70 + .24 * ez(t, .32, .6) + .34 * ez(t, 1.1, 1.4), 1.36, .54 + .30 * ez(t, .32, .62)), 27)
    bk = [(0, dict(x=.75, y=1.0, rz=130, expr="full")), (.32, dict(x=.75)), (.54, dict(x=-.38, y=.96, rz=130, lean=26, turn=0, _e="out")), (.95, dict(lean=40, x=-.42)), (1.1, dict(lean=26, rz=130, turn=0)), (1.28, dict(lean=4, rz=24, turn=30, expr="fullshock", look=(1, -.8))), (1.5, dict(x=-.20, y=1.05, rz=24, z=0, turn=30)), (1.74, dict(x=.42, y=SY, rz=0, turn=0, z=seat(COUCH), lean=0)), (1.76, dict(expr="full", look=(0, 0)))]
    def upd(t):
        s = ez(t, 1.5, 1.74); act(b, bk, t, lambda t, q: dict({"lL": (88 * s, 88 * s), "lR": (88 * s, 88 * s), "z": q.get("z", 0) + .25 * math.sin(math.pi * s), "ground": s == 0} | ({a: v for a, v in H.walk(t, 2.6, 36, .0).items() if a[0] == "l"} if .3 < t < .55 else {}))); puff(ck, 1)
        i = ez(t, .62, .98); w = sin(9 * t) * (1 - i); td.location = (-.72, 1.25 + .34 * i, .475); td.rotation_euler = (rad(118 - 22 * i + 5 * w), 0, rad(180 + 6 * w)); show(td, i < .98); o = ez(t, 1.2, 1.3) * (1 - ez(t, 1.66, 1.8)); sk.location = (.45, 1.52 - .16 * o, .49); sk.rotation_euler = (rad(24 * o), 0, rad(6)); show(sk, o > .02)
        if .52 < t < 1.12: H.reach(b, "L", td.location + V((.10, -.20, .08))); H.reach(b, "R", td.location + V((.10, -.22, -.02)))
        cushions(0, .05 - .03 * math.exp(-6 * max(0, t - 1.74)) * cos(18 * max(0, t - 1.74)) * (t > 1.74), .06 * o); C(t)
    return upd


focus("mh_door", (-2.5, .5, 1.3))
@scene([(0.42, "m_lala", "m", -10)], [(0.0, "s_dooropen", -2)])
def mh_door():
    """The handle. The door. Mom."""
    h = home(frame=True); m = mom(); C = fcam((-.72, -.55, .86), lambda t: (-2.6, .55, 1.12 + .06 * ez(t, .2, .6)), 27); hb = block("hbag", (.30, .13, .22), mat("hbagm", (196, 60, 70), .4), None, bevel=.05); torus("hbagr", .10, .013, mat("hbagm", (196, 60, 70), .4), hb, (0, 0, .13), (rad(90), 0, 0))
    def upd(t):
        a = 96 * ez(t, .16, .52); h.rotation_euler.z = rad(a); bpy.data.objects["dknob"].rotation_euler.x = .8 * ez(t, 0, .14); act(m, [(0, dict(x=-3.35, y=.5, rz=80, expr="happy", look=(.2, 0), aL=(50, 4, 70), aR=(5, 10, 15))), (.3, dict(x=-3.35)), (.8, dict(x=-2.5, tilt=0)), (1.0, dict(expr="joy", tilt=8))], t, lambda t, s: {k: v for k, v in H.walk(t, 1.6, 22, .02).items() if k[0] == "l"} if .3 < t < .8 else {}); upd_view(); hb.location = m.elbow["L"].matrix_world @ V((0, 0, -.12)) + V((0, 0, -.22)); hb.rotation_euler = (0, 0, m.root.rotation_euler.z + 1.57); C(t)
    return upd


focus("mh_pan", (-.5, 1.4, 1.0))
@scene([], [(0.25, "s_whistle", -10)])
def mh_pan():
    """What Mom sees: one slow pan over a spotless room, ending on an angel."""
    home(frame=True); b = buddy(); ck = cheeks(b); C = fcam((-2.25, -.62, 1.42), lambda t: (lambda a: (-2.25 + 3 * cos(rad(a)), -.62 + 3 * math.sin(rad(a)), 1.42 - .52 * 1))(12 + 39 * ez(t, .12, 1.4)), 25)
    bk = [(0, dict(SIT, x=-.32, y=SY, z=seat(COUCH), rz=-30, aL=(38, -14, 40), aR=(38, -14, 40), expr="full", look=(0, -.2), turn=-8)), (1.5, dict(tilt=0)), (1.65, dict(tilt=10, look=(-.2, 0)))]
    def upd(t): act(b, bk, t); puff(ck, 1); cushions(0, .02); C(t)
    return upd


focus("mh_clean", (-2.0, .4, 1.6))
@scene([(0.05, "m_clean", "m", 0)], [])
def mh_clean():
    """Wow. So clean."""
    home(frame=True); m = mom(); C = fcam(lambda t: (-.42 - .14 * ez(t, 0, 1.6), .16, 1.44), (-1.9, .40, 1.34), 29)
    mk = [(0, dict(x=-1.9, y=.42, rz=76, expr="happy", look=(-.9, 0), turn=-16)), (.18, dict(turn=0, look=(0, .1))), (.5, dict(turn=14, look=(.9, 0))), (.8, dict(turn=0, look=(0, 0), aL=(50, -14, 110), aR=(50, -14, 110))), (1.1, dict(expr="joy", tilt=9))]
    def upd(t): act(m, mk, t); C(t)
    return upd


focus("mh_nono", (-.5, 1.35, 1.15))
@scene([], [(0.16, "b_sigh", -10), (0.62, "s_heels", -4), (1.18, "b_mmph", -7)])
def mh_nono():
    """Phew. Then Mom walks past, towards the couch."""
    home(frame=True); b = buddy(); m = mom(); ck = cheeks(b); C = fcam(lambda t: (-.42, -.12 + .12 * ez(t, 1.1, 1.4), 1.18), (-.46, 1.5, 1.06), 28)
    bk = [(0, dict(SIT, x=-.5, y=SY, z=seat(COUCH), expr="full", look=(0, 0), aL=(38, -14, 40), aR=(38, -14, 40))), (.16, dict(nod=0, lean=0)), (.42, dict(expr="relief", nod=12, lean=-5)), (.8, dict(nod=4)), (.92, dict(expr="full", turn=-16, look=(-.9, .3), nod=0)), (1.2, dict(expr="fullshock", turn=36, look=(1, .2), lean=4)), (1.42, dict(aR=(70, 40, 30), aL=(60, 10, 60)))]
    def upd(t):
        act(b, bk, t, lambda t, s: dict(turn=s.get("turn", 0) + 9 * sin(26 * t) * (t > 1.35))); puff(ck, 1 - .15 * math.sin(math.pi * seg(t, .3, .8))); x = -2.1 + 2.75 * seg(t, .6, 1.55); act(m, [(0, dict(y=.80, rz=84, expr="happy"))], t, lambda t, s: dict(H.walk(t, 1.9, 24, .02), x=x)); cushions(0, .02); C(t)
    return upd


focus("mh_sit", (0, 1.3, 1.0))
@scene([(1.16, "m_gasp", "m", -5)], [(0.0, "s_heels", -8), (0.30, "s_creaksoft", -3), (0.46, "s_rumble", -7), (0.98, "s_couchboom", 6), (1.02, "s_burst", -4), (1.25, "s_tumble", -3), (1.62, "s_plopsmall", -5), (2.05, "s_creaksoft", -6)])
def mh_sit():
    """Mom sits down. The couch gives everything back."""
    home(frame=True); b, m = buddy(), mom(); ck = cheeks(b); C = fcam(lambda t: (.02, -1.98, 1.32), lambda t: (.0, 1.25, .92 + .08 * ez(t, .95, 1.2)), 27); T0 = .98; T = things() + PH.junk(26, 21); rnd = random.Random(11); P = []
    for i, (o, r) in enumerate(T):
        for _ in range(500):
            x, y = rnd.uniform(-1.35, 1.35), rnd.uniform(-.95, .98); onT = abs(x) < .56 and abs(y - TY) < .22; nearT = abs(x) < .60 + r and abs(y - TY) < .28 + r
            if (nearT and not onT) or any((V((x, y, 0)) - V((q[0], q[1], 0))).length < r + e for q, e in P) or (y > .72 and (abs(x + .5) < .42 or abs(x - .52) < .5)): continue
            break
        P.append(((x, y), r)); o["i"] = i
    INF = []
    for i, ((o, r), (q, e)) in enumerate(zip(T, P)):
        top = TH if abs(q[0]) < .56 and abs(q[1] - TY) < .22 else 0; flat = o.name in ("t0", "t3", "t5", "t8"); p1 = V((q[0], q[1], top + (.04 if flat else r * .95))); p0 = V((rnd.uniform(-.95, .95), 1.5 + rnd.uniform(-.1, .1), .5)); INF.append((o, p0, p1, rnd.uniform(.62, 1.05), rnd.uniform(0, .10), rnd.uniform(4, 9), flat))
    hs = sock("hs"); hs.scale = (1.7,) * 3; lt = teddy("lt"); M = mat("popy", (255, 240, 190), .8); SP = [(blob(f"fly{i}", .028, M, noise=.4, seed=i, sub=2), rnd.uniform(0, .05), V((rnd.uniform(-.9, .6), rnd.uniform(-2.2, -.8), rnd.uniform(.3, 1.7)))) for i in range(26)]
    air = .58
    def upd(t):
        s = ez(t, .02, .34); q = t - T0; hp = 4.905 * q * (air - q) if 0 < q < air else 0; low = -.07 * (t > T0 + air / 2); rum = .012 * sin(80 * t) * seg(t, .5, .95) * (t < T0); dip = -.05 * math.exp(-6 * (t - .34)) * cos(14 * (t - .34)) if .34 < t < T0 else 0; zz = .03 + rum + dip
        act(b, [(0, dict(SIT, x=-.5, y=SY, expr="fullshock", look=(1, 0), turn=34, aL=(40, 20, 50), aR=(60, 40, 30))), (.5, dict(turn=20, look=(.6, -.9))), (.9, dict(turn=0, look=(0, .2))), (T0, dict(lean=0, aL=(40, 20, 50), aR=(60, 40, 30))), (1.1, dict(expr="shock", aL=(20, 145, 25), aR=(20, 145, 25), look=(0, 0), _e="out")), (1.6, dict(aL=(30, 20, 30), aR=(30, 20, 30), expr="freeze")), (2.0, dict(expr="freeze", turn=0)), (2.15, dict(turn=30, look=(1, .2), expr="grin"))], t, lambda t, k: dict(z=seat(COUCH) + zz + hp * 1.15 + low, lL=(88 - 40 * (hp > .02), 88), lR=(88 - 30 * (hp > .02), 70), side=10 * sin(9 * q) * (hp > 0)))
        st = 1 - s; act(m, [(0, dict(x=.52, rz=0, expr="happy", aL=(20, 10, 30), aR=(20, 10, 30))), (.4, dict(expr="joy")), (.62, dict(expr="neutral", look=(0, -.9), nod=8)), (.9, dict(expr="worried")), (T0, dict(expr="shock", nod=0, look=(0, 0), aL=(20, 10, 30), aR=(20, 10, 30))), (1.1, dict(aL=(20, 145, 25), aR=(20, 145, 25), _e="out")), (1.62, dict(aL=(36, -8, 50), aR=(36, -8, 50), expr="freeze")), (1.85, dict(expr="neutral", look=(0, 0), turn=0)), (2.1, dict(turn=-34, look=(-.9, -.2), expr="angry"))], t, lambda t, k: dict(y=lerp((0, 1.02, 0), (0, SY, 0), s).y, z=(seat(COUCH, m.S) + zz) * s + hp + low, lL=(88 * s - 34 * (hp > .02), 88 * s), lR=(88 * s - 24 * (hp > .02), 88 * s), lean=26 * math.sin(math.pi * s), side=-8 * sin(9 * q) * (hp > 0), ground=s < .02))
        puff(ck, 1 if t < T0 + .08 else 0)
        for o, p0, p1, tf, d, w, flat in INF:
            u = q - d; show(o, u > 0); o.location = arc(p0, p1, max(0, u), 0, tf); k = max(0, u - tf); f = 1 - seg(u, 0, tf)
            if 0 < k < .22: o.location.z += 4.9 * k * (.22 - k)
            o.rotation_euler = (w * f * (1 if not flat else 1.5), w * .7 * f, w + 3 * f)
        upd_view(); mo = b.neck.matrix_world @ V((0, -.24, .14))
        for o, d, v in SP: u = q - .06 - d; show(o, 0 < u); x = mo * 0 + V((-.5, 1.28, 1.42)) + v * max(0, u) + V((0, 0, -4.9 * max(0, u) ** 2)); x.z = max(x.z, .04); o.location = x
        top = m.neck.matrix_world @ V((.06, -.10, .50)); g = t - 1.72; hs.location = top + V((0, 0, max(0, -g) * 2.6)); hs.rotation_euler = (rad(20), 0, rad(24)); show(hs, t > 1.35); lt.location = V((.52, 1.24, .86 + low)) + V((0, 0, max(0, 1.64 - t) * 3.2)); lt.rotation_euler = (0, 0, .2); show(lt, t > 1.3)
        fl = lambda i: (4.905 * max(0, q) * max(0, .7 + .06 * i - q))
        cushions(0, zz + (0 if t < T0 else fl(0) * .5), zz + (0 if t < T0 else fl(1) * .5)); C(t, .05 * math.exp(-6 * q) if q > 0 else .004 * seg(t, .5, .95))
    return upd

"""#18 "How to fix an office": everybody fights over the temperature, so Buddy (maintenance, never speaks) gives each person a
thermostat of their own. None of them has a wire. Format idea from research/ref_buggyfeatures_2026-12-31.md; story, set and cast are ours.
Beats are called of_*; render.py --look calls finish() here."""
import math

import bpy
from mathutils import Vector

import look as LOOK
from scenes import V, scene, sin
from scenes3 import fcam, focus
from scenes5 import Pip
from tools.skit3d import kit as K, sets as Z, shot as H
from tools.skit3d.family import *  # noqa: F401,F403

HERE_TEX = LOOK.TEX.parent; cos = math.cos; WY = 2.4                      # front of the back wall
HOLD = dict(aL=(35, 5, 75), aR=(35, 5, 75))


# ---------------------------------------------------------------- pictures that can change
class Pic:
    """A painted plane whose picture can be repainted (only when the value changes)."""
    def __init__(s, name, px, size, paint, parent=None, loc=(0, 0, 0), glow=0.0, v=None, rot=(0, 0, 0)):
        s.px, s.paint, s.v = px, paint, v; s.img = Z._img(name, *px, lambda d, im: paint(d, v)); s.o = Z._tex_plane(name + "p", s.img, *size, parent, loc, rot, rough=.5)
        if glow:
            m = s.o.data.materials[0].node_tree; P = m.nodes["Principled BSDF"]; tx = [n for n in m.nodes if n.type == "TEX_IMAGE"][0]; m.links.new(tx.outputs["Color"], P.inputs["Emission Color"]); P.inputs["Emission Strength"].default_value = glow

    def set(s, v):
        if v == s.v: return
        from PIL import Image, ImageDraw
        import numpy as np
        s.v = v; im = Image.new("RGBA", s.px, (0, 0, 0, 0)); s.paint(ImageDraw.Draw(im), v); s.img.pixels.foreach_set((np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM), dtype=np.float32) / 255).ravel()); K.push_image(s.img)


def font(n):
    from tools.skit.draw import F as FF
    return FF(n)


def sign(name, lines, w, h, parent=None, loc=(0, 0, 0), bg=(250, 248, 240), fg=(34, 38, 50), rot=(0, 0, 0)):
    """Flat sign; lines: [(text, size share of the height)]."""
    px = (int(900 * w / max(w, h)), int(900 * h / max(w, h)))
    def paint(d, v):
        d.rectangle((0, 0, *px), fill=bg + (255,)); tot = sum(q for _, q in lines); y = px[1] * (1 - tot) / 2
        for t, q in lines:
            n = int(px[1] * q * .8)
            while n > 12 and font(n).getlength(t) > px[0] * .9: n -= 2
            d.text((px[0] / 2, y + px[1] * q / 2), t, font=font(n), fill=fg + (255,), anchor="mm"); y += px[1] * q
    return Pic(name, px, (w, h), paint, parent, loc, rot=rot)


class Thermo:
    """Wall thermostat, .42 wide. Front faces -Y, back at the origin. Red UP button on the left, blue DOWN on the right."""
    def __init__(s, name, v=70, k=1.0, parent=None, loc=(0, 0, 0)):
        o = s.o = empty(name, parent, loc); o.scale = (k,) * 3; W = mat("thw", (246, 246, 242), .35); D = mat("thd", (52, 56, 66), .4)
        block(name + "c", (.42, .05, .26), W, o, (0, -.026, 0), bevel=.022, seg=4); block(name + "f", (.22, .012, .19), D, o, (0, -.052, 0), bevel=.012)
        def paint(d, q):
            c = (236, 92, 40) if q >= 73 else ((40, 130, 226) if q <= 67 else (44, 168, 96)); d.rounded_rectangle((0, 0, 400, 320), 30, fill=c + (255,)); d.text((205, 165), f"{q}°", font=font(200), fill=(255, 255, 255, 255), anchor="mm")
        s.p = Pic(name + "s", (400, 320), (.2, .16), paint, o, (0, -.0595, 0), .55, v)
        for sx, c, r in ((-1, (226, 52, 44), 0), (1, (36, 116, 224), 180)):
            block(f"{name}b{sx}", (.075, .02, .15), mat(f"thb{sx}", c, .35), o, (sx * .16, -.054, 0), bevel=.012); q = cyl(f"{name}t{sx}", .026, .026, .008, mat("white", (248, 248, 246), .5), o, (sx * .16, -.064, 0), (rad(90), rad(30 + r), 0), seg=3, smooth=False)
        for sx in (-1, 1): block(f"{name}tp{sx}", (.055, .004, .2), mat("tapem", (244, 208, 96), .5), o, (sx * .14, .002, 0), rot=(0, rad(sx * 5), 0), bevel=0, seg=1)
        block(name + "bt", (.13, .003, .09), mat("batd", (206, 206, 200), .5), o, (0, .001, .045), bevel=.002, seg=1); sign(name + "nw", [("NO WIRES", .5), ("NEEDED", .5)], .15, .07, o, (0, .003, -.06), rot=(0, math.pi, math.pi))

    def set(s, v): s.p.set(int(v))


# ---------------------------------------------------------------- cast
def shirt(c, tie=None, collar=(250, 250, 250)):
    """Office clothes on a kit character: no hoodie strings or pocket, a collar and a tie."""
    n = c.name; D = bpy.data.objects; c.bo = dict(l=1.2, g=.5).get(getattr(c, "v", ""), 1.7)   # no blink on the first frames of a shot
    for k in ("pocket", "str-1", "str1", "strt-1", "strt1", "hoodback"): D[f"{n}_{k}"].hide_render = True
    C = mat(f"{n}_col", collar, .8); block(n + "_neckb", (.30, .24, .10), C, c.spine, (0, 0, .43), bevel=.03)
    for sx in (-1, 1): block(f"{n}_cl{sx}", (.13, .03, .08), C, c.spine, (sx * .075, -.145, .395), rot=(0, rad(sx * 24), 0), bevel=.01)
    if tie: T = mat(f"{n}_tie", tie, .6); block(n + "_tk", (.06, .03, .05), T, c.spine, (0, -.156, .375), bevel=.012); block(n + "_tt", (.075, .02, .27), T, c.spine, (0, -.150, .215), bevel=.012)
    return c


def linda(n="linda", col=(236, 178, 60), hair=(196, 84, 40), v="l"):
    mat(n + "_hair", hair, .6); c = K.Char(n, hood=col, pants=(70, 60, 84), hat="bun", scale=1.28, glasses=(40, 36, 50) if v == "l" else None); c.v = v; shirt(c, None, (252, 246, 236))
    bpy.data.objects[n + "_bun"].hide_render = True; M = bpy.data.materials[n + "_hair"]
    for sx in (-1, 1): block(f"{n}_bob{sx}", (.07, .40, .40), M, c.hat, (sx * .222, .03, -.17), bevel=.03)
    block(n + "_bobt", (.47, .46, .10), M, c.hat, (0, .005, .02), bevel=.05, seg=4); return c


def greg(n="greg", col=(150, 200, 236), hair=(226, 178, 88), tie=(200, 60, 60), v="g"):
    mat(n + "_hair", hair, .6); c = K.Char(n, hood=col, pants=(66, 72, 92), hat="dad", scale=1.30); c.v = v; return shirt(c, tie)


def boss():
    mat("boss_hair", (196, 198, 204), .6); c = K.Char("boss", hood=(52, 62, 92), pants=(44, 52, 78), hat="dad", scale=1.38, stache=(170, 172, 180)); c.v = "r"; shirt(c, (170, 44, 60))
    for k in ("haircap", "quiff"): bpy.data.objects["boss_" + k].hide_render = True
    for sx in (-1, 1): block(f"boss_lp{sx}", (.10, .02, .26), mat("boss_lap", (38, 46, 72), .7), c.spine, (sx * .10, -.142, .29), rot=(0, rad(sx * 18), 0), bevel=.01)
    return c


def fixer():
    """Buddy in work clothes: dark overalls over the orange hoodie, cap with a badge."""
    b = buddy(); b.bo = 1.0; O = mat("ovr", (38, 62, 120), .8); Y = mat("badge", (255, 206, 40), .4); sp = b.spine; bpy.data.objects["buddy_pocket"].hide_render = True
    for s in ("str-1", "str1", "strt-1", "strt1"): bpy.data.objects["buddy_" + s].hide_render = True
    block("ov_b", (.30, .03, .24), O, sp, (0, -.146, .19), bevel=.012); block("ov_w", (.485, .295, .12), O, sp, (0, 0, .05), bevel=.03); block("ov_p", (.15, .015, .09), mat("ovr2", (30, 48, 96), .8), sp, (0, -.164, .20), bevel=.008)
    for sx in (-1, 1): block(f"ov_s{sx}", (.05, .30, .02), O, sp, (sx * .125, 0, .425), bevel=.008); block(f"ov_f{sx}", (.05, .025, .14), O, sp, (sx * .125, -.146, .36), bevel=.008); sphere(f"ov_k{sx}", .016, Y, sp, (sx * .125, -.165, .295), sub=2)
    b.hat = empty("buddy_hat", b.neck, (0, 0, .44)); C = mat("capm", (34, 56, 112), .7); block("cap_c", (.445, .445, .13), C, b.hat, (0, 0, .02), bevel=.055, seg=4); block("cap_b", (.32, .19, .025), C, b.hat, (0, -.29, -.02), rot=(rad(7), 0, 0), bevel=.012); block("cap_g", (.13, .012, .08), Y, b.hat, (0, -.226, .035), bevel=.01); return b


def blanket6(c):
    """Red checked blanket round the shoulders; returns the empty that slides down."""
    e = empty(c.name + "_blk", c.spine); R = mat("blkr", (206, 54, 54), .95); S = mat("blks", (250, 226, 200), .95)
    P = [("b", (.66, .07, .66), (0, .18, .14)), ("s1", (.22, .36, .09), (-.29, 0, .455)), ("s2", (.22, .36, .09), (.29, 0, .455)), ("f1", (.17, .055, .42), (-.27, -.185, .25)), ("f2", (.17, .055, .42), (.27, -.185, .25))]
    for n, d, l in P: block(f"bk{n}", d, R, e, l, bevel=.03)
    for x in (-.32, -.22, .22, .32): block(f"bkv{x}", (.022, .06, .425), S, e, (x, -.186, .25), bevel=.004, seg=1)
    for z in (.12, .30): block(f"bkh1{z}", (.172, .06, .022), S, e, (-.27, -.186, z), bevel=.004, seg=1); block(f"bkh2{z}", (.172, .06, .022), S, e, (.27, -.186, z), bevel=.004, seg=1)
    return e


def sweat(c):
    M = mat("sweat", (150, 214, 250), .08, spec=.9); D = [sphere(f"{c.name}_sw{i}", .017, M, c.neck, (x, -.218, z), (1, .5, 1.5), sub=3) for i, (x, z) in enumerate(((-.17, .36), (.15, .39), (.185, .28)))]
    def up(t, on=True):
        for i, o in enumerate(D): u = (t * .45 + i * .37) % 1; o.location.z = (.40, .41, .36)[i] - .24 * u; show(o, on)
    return up


# ---------------------------------------------------------------- set
def room(wall=(255, 234, 192), floor="carpet", ceil=True):
    K.world_flat((226, 228, 232), .85); f = mat("ofl", (96, 108, 124), .95); block("fl", (14, 14, .1), f, loc=(0, 3, -.05), bevel=0); LOOK.photo(f, "poly_wool_herringbone", 1.1, (112, 126, 146), nk=.7) if floor == "carpet" else LOOK.photo(f, "laminate_floor_02", 2.2, rk=.7)
    w = mat("owl", wall, .95); block("wl", (14, .2, 5), w, loc=(0, WY + .1, 2.5), bevel=0); LOOK.photo(w, "white_plaster_02", 2.2, wall, nk=.35); block("sk", (14, .05, .12), mat("white", (248, 248, 246), .5), loc=(0, WY - .02, .06), bevel=.01, seg=1)
    if ceil:
        block("cei", (14, 10, .1), mat("ceil", (236, 238, 238), .9), loc=(0, -1, 3.05), bevel=0)
        for x in (-1.5, 1.5):
            for y in (.2, 1.7): block(f"lp{x}{y}", (1.1, .5, .03), mat("lpm", (255, 250, 240), .5, emit=2.2), loc=(x, y, 2.99), bevel=.01, seg=1)
    K.area((-1.7, -2.3, 2.7), (0, 1.2, 1.0), 150, 1.1, (255, 240, 220)); K.area((2.4, -1.4, 2.3), (0, 1.3, 1.0), 40, 2.0, (214, 228, 255)); K.area((1.4, 1.6, 2.9), (0, 1.2, .9), 34, .8, (255, 230, 196))


def desk(n, x, y, w=1.35, mug=(236, 92, 70), side=-1, screen=True):
    """Office desk, top z .72, person sits behind it (at y + .5) and faces the camera; monitor at the side."""
    T = mat("deskw", (190, 146, 96), .4); M = mat("deskm", (228, 230, 232), .4); block(n + "t", (w, .62, .04), T, loc=(x, y, .70), bevel=.012); block(n + "p", (w - .1, .03, .5), M, loc=(x, y - .2, .43), bevel=.008, seg=1)
    for s in (-1, 1): block(f"{n}l{s}", (.04, .56, .68), M, loc=(x + s * (w / 2 - .05), y, .34), bevel=.008, seg=1)
    if screen:
        e = empty(n + "m", None, (x + side * (w / 2 - .27), y + .05, .72)); e.rotation_euler.z = rad(180 - side * 52); B = mat("monb", (40, 44, 54), .35); block(n + "ms", (.40, .03, .27), B, e, (0, 0, .27), bevel=.012); block(n + "mg", (.36, .004, .23), mat("mong", (120, 190, 240), .2, emit=.5), e, (0, -.017, .27), bevel=0, seg=1); block(n + "mn", (.05, .03, .16), B, e, (0, .02, .08), bevel=.006, seg=1); block(n + "mf", (.2, .14, .015), B, e, (0, .02, .008), bevel=.006, seg=1)
    block(n + "k", (.34, .12, .02), mat("keyb", (236, 238, 240), .5), loc=(x + side * .02, y + .12, .73), bevel=.006, seg=2)
    for i in range(3): block(f"{n}q{i}", (.21, .28, .006), mat("papw", (252, 252, 248), .8), loc=(x - side * (w / 2 - .22), y - .05, .724 + .007 * i), rot=(0, 0, rad(4 * i - 5)), bevel=0, seg=1)


def mug(n, col=(236, 92, 70), steam=False):
    o = empty(n); M = mat(f"mg{col}", col, .25); cyl(n + "b", .042, .045, .10, M, o, (0, 0, -.05), seg=28); cyl(n + "c", .037, .037, .004, mat("coff", (66, 36, 20), .15), o, (0, 0, .047), seg=24); K.torus(n + "h", .028, .008, M, o, (.055, 0, 0), (rad(90), 0, 0), seg=20, rseg=8); return o


def panel(n, x, y, w=1.6, h=1.62, col=(86, 128, 150)):
    F_ = mat("pnf", (206, 210, 214), .4); P = mat("pnl", col, .95); block(n + "p", (w, .05, h - .06), P, loc=(x, y, h / 2 + .02), bevel=.01); block(n + "t", (w + .04, .07, .045), F_, loc=(x, y, h), bevel=.012)
    for s in (-1, 1): block(f"{n}s{s}", (.045, .07, h), F_, loc=(x + s * w / 2, y, h / 2), bevel=.012)


def chair(n, x, y, h=.5, col=(60, 66, 80)):
    C = mat("chr", col, .8); block(n + "s", (.52, .5, .08), C, loc=(x, y, h - .04), bevel=.03); block(n + "b", (.5, .07, .55), C, loc=(x, y + .27, h + .38), bevel=.03); cyl(n + "p", .03, .03, h - .1, mat("cartm", (190, 196, 204), .25, metal=.8), None, (x, y, .05), seg=12)


def fan(n, loc, rz=0):
    o = empty(n, None, loc); o.rotation_euler.z = rad(rz); W = mat("fanw", (244, 246, 248), .35); cyl(n + "f", .09, .08, .025, W, o, seg=28); cyl(n + "p", .014, .014, .16, W, o, (0, 0, .02), seg=12); h = empty(n + "h", o, (0, 0, .27))
    for r in (.12, .08, .04): K.torus(f"{n}c{r}", r, .003, W, h, (0, -.045, 0), (rad(90), 0, 0), seg=32, rseg=6)
    for i in range(6): block(f"{n}w{i}", (.24, .004, .004), W, h, (0, -.046, 0), rot=(0, rad(30 * i), 0), bevel=0, seg=1)
    b = empty(n + "bl", h, (0, -.02, 0)); [block(f"{n}b{i}", (.05, .008, .10), mat("fanb", (90, 170, 220), .4), b, (.055 * sin(rad(120 * i)), 0, .055 * cos(rad(120 * i))), rot=(rad(18), rad(120 * i), 0), bevel=.01) for i in range(3)]; cyl(n + "m", .035, .03, .06, W, h, (0, .05, 0), (rad(90), 0, 0), seg=20)
    def up(t, v=1): b.rotation_euler.y = 37 * t * v
    return up


def drill(n="drl"):
    o = empty(n); Y = mat("dry", (255, 190, 30), .4); D = mat("ink", (40, 34, 40), .6); block(n + "b", (.06, .17, .07), Y, o, (0, -.02, .05), bevel=.018); block(n + "h", (.045, .05, .12), D, o, (0, .02, -.03), bevel=.014); block(n + "t", (.07, .09, .045), Y, o, (0, .01, -.10), bevel=.012); cyl(n + "c", .02, .014, .05, D, o, (0, -.10, .05), (rad(90), 0, 0), seg=14); cyl(n + "i", .005, .005, .07, mat("cartm", (190, 196, 204), .25, metal=.8), o, (0, -.145, .05), (rad(90), 0, 0), seg=8); return o


def carton(n, loc, rz=0):
    o = empty(n, None, loc); o.rotation_euler.z = rad(rz); block(n + "b", (.5, .3, .3), mat("card", (196, 146, 92), .85), o, (0, 0, .15), bevel=.01, seg=2); sign(n + "l", [("THERMOSTATS", .55), ("no wires needed", .3)], .42, .17, o, (0, -.154, .16), (252, 250, 240)); return o


def board(v, loc, title="TEMPERATURE"):
    def paint(d, q):
        d.rounded_rectangle((0, 0, 900, 620), 30, fill=(250, 250, 246, 255)); d.rectangle((0, 0, 900, 200), fill=(210, 48, 44, 255)); d.text((450, 66), title, font=font(88), fill=(255, 255, 255, 255), anchor="mm"); d.text((450, 148), "COMPLAINTS TODAY", font=font(66), fill=(255, 255, 255, 255), anchor="mm"); d.text((450, 410), str(q), font=font(330), fill=(34, 38, 50, 255), anchor="mm")
    block("brd", (.98, .03, .70), mat("brdf", (120, 126, 136), .4), loc=(loc[0], loc[1] + .02, loc[2]), bevel=.012); return Pic("brdi", (900, 620), (.92, .634), paint, None, loc, 0, v)


def shop(n_, bz=.74, title="TEMPERATURE"):
    """Buddy's little workshop: bench in front, tool wall, complaints board, the one real thermostat behind bars."""
    room((190, 212, 186), "wood", False); br = board(n_, (-.66, WY - .05, 2.08), title); T = K.mat_wood("benchw", (176, 122, 74), 5); block("bnt", (2.6, .7, .07), T, loc=(0, .75, bz - .035), bevel=.012); LOOK.photo(T, "oak_veneer_01", 1.3, (176, 122, 74), rot=(0, 1.5708, 0), keep=.6)
    block("bnf", (2.5, .04, .62), mat("bnfm", (70, 96, 118), .5), loc=(0, .50, .36), bevel=.01)
    for i in range(3): block(f"bnd{i}", (.72, .02, .24), mat("bndm", (84, 114, 138), .45), loc=(-.8 + .8 * i, .475, .5), bevel=.012); block(f"bnh{i}", (.2, .03, .025), mat("cartm", (190, 196, 204), .25, metal=.8), loc=(-.8 + .8 * i, .455, .55), bevel=.008)
    r = Thermo("real", 70, 1.0, None, (.62, WY, 1.80)); r.set(70); B = mat("bars", (70, 76, 86), .35, metal=.7)
    for i, bx in enumerate((-.26, -.115, .115, .26)): cyl(f"bar{i}", .008, .008, .36, B, None, (.62 + bx, WY - .13, 1.62), seg=10)
    for z in (1.62, 1.98): block(f"brr{z}", (.56, .14, .018), B, loc=(.62, WY - .07, z), bevel=.004, seg=1)
    block("lock", (.08, .04, .07), mat("gold", (230, 190, 70), .2, metal=.8), loc=(.62, WY - .16, 1.60), bevel=.012); K.torus("lockr", .026, .007, B, None, (.62, WY - .16, 1.645), (rad(90), 0, 0)); sign("rs", [("THE REAL ONE", 1.0)], .56, .11, None, (.62, WY - .01, 2.10), (255, 206, 40))
    P = mat("peg", (206, 172, 126), .8); block("pegb", (1.2, .02, .5), P, loc=(1.75, WY - .01, 1.45), bevel=.004, seg=1)
    return br, r


def phone6(loc):
    R = mat("phr", (214, 46, 44), .3); o = empty("ph6", None, loc); block("ph6b", (.22, .20, .07), R, o, (0, 0, .035), bevel=.02); block("ph6k", (.12, .10, .012), mat("white", (248, 248, 246), .5), o, (0, -.03, .073), bevel=.006); h = empty("ph6h", o, (0, .05, .11)); block("ph6hh", (.25, .045, .04), R, h, bevel=.015); [block(f"ph6e{s}", (.06, .06, .055), R, h, (s * .10, 0, -.015), bevel=.018) for s in (-1, 1)]; return h


def desk_set(who, side):
    """One cubicle for the solo shots."""
    room(); panel("pn", 0, 1.62, 1.9, 1.66); desk("dk", 0, .55, 1.5, side=side); chair("ch", 0, 1.08); LOOK.model("potted_plant_04", (side * -.58, .42, .72), 1.0)


def sitp(**k): return dict(SIT, x=0, y=1.05, z=seat(.5, 1.28), **k)


# ---------------------------------------------------------------- the shots
def _pair():
    room(); th = Thermo("t0", 70, 1.15, None, (0, WY, 1.32)); LOOK.model("potted_plant_02", (1.62, 2.15, 0), 1.6, 20)
    l = linda(); g = greg(); e = blanket6(l); return th, l, g, sweat(g)


focus("of_fight", (0, 2.1, 1.35))
@scene([(.12, "l_cold_2", "l", -3), (1.18, "g_hot_0", "g", -3), (1.98, "l_cold2_0", "l", -3), (2.52, "g_hot2_1", "g", -3)], [(0, "s_ofc", -34)] + [(x, "s_tbeep", -19) for x in (.10, .32, .54, 1.16, 1.36, 1.56, 1.96, 2.16, 2.50, 2.68, 2.86, 3.04)])
def of_fight():
    """The problem in frame one: two people, one thermostat."""
    th, l, g, sw = _pair(); C = fcam(lambda t: (0, -1.55 + .05 * t, 1.5), (0, 2.1, 1.18), 30)
    UPS = (.10, .32, .54, 1.96, 2.16, 2.68, 3.04); DN = (1.16, 1.36, 1.56, 2.50, 2.86); val = [(0, 70), (.10, 72), (.32, 75), (.54, 78), (1.16, 72), (1.36, 66), (1.56, 62), (1.96, 70), (2.16, 78), (2.50, 62), (2.68, 78), (2.86, 62), (3.04, 78)]
    pr = lambda t, L: max([math.exp(-((t - a) / .05) ** 2) for a in L]); bl, br = V((-.185, WY - .09, 1.32)), V((.185, WY - .09, 1.32))
    lk = [(0, dict(x=-.74, y=1.98, rz=48, turn=-14, expr="angry", look=(.7, 0), lean=4)), (1.1, dict(look=(.9, 0), turn=-4)), (1.9, dict(expr="angry")), (2.5, dict(turn=8, look=(1, .1)))]
    gk = [(0, dict(x=.76, y=1.98, rz=-48, turn=0, expr="shock", look=(-.8, 0), lean=4)), (.9, dict(expr="angry", turn=14)), (1.9, dict(expr="angry", turn=2)), (2.45, dict(turn=-8, look=(-1, .1)))]
    def upd(t):
        v = [q for a, q in val if a <= t][-1]; th.set(v); sh = .006 * sin(60 * t); act(l, lk, t, lambda _, s: dict(side=sh * 60, aL=(40, 5, 95))); act(g, gk, t, lambda _, s: dict(aR=(25, 40, 110)))
        H.reach(l, "R", bl + V((-.03, -.12 * (1 - pr(t, UPS)), 0))); H.reach(g, "L", br + V((.03, -.12 * (1 - pr(t, DN)), 0))); sw(t); C(t)
    return upd


focus("of_shout", (0, 1.7, 1.4))
@scene([(.02, "l_maint_1", "l", -4), (.02, "g_maint_1", "g", -4)], [(0, "s_ofc", -34)])
def of_shout():
    th, l, g, sw = _pair(); th.set(70); C = fcam(lambda t: (0, -1.35 + .25 * ez(t, 0, .25), 1.5), (0, 2.0, 1.22), 30)
    def upd(t):
        k = ez(t, 0, .12); q = 2 * sin(38 * t) * k
        act(l, [(0, dict(x=-.60, y=1.75, rz=12, nod=-8, expr="angry", look=(0, 0), lean=8))], t, lambda _, s: dict(tilt=q, aL=(30, 6, 105), aR=(30, 6, 105))); act(g, [(0, dict(x=.62, y=1.75, rz=-12, nod=-8, expr="angry", look=(0, 0), lean=8))], t, lambda _, s: dict(tilt=-q, aL=(30, 6, 105), aR=(30, 6, 105))); sw(t); C(t)
    return upd


focus("of_shop", (0, 1.3, 1.1))
@scene([], [(0, "s_phone", -11), (.18, "s_tick", -12), (1.0, "s_sipc", -14), (2.28, "s_boxdown", -9)])
def of_shop():
    """One more complaint. Buddy finishes his sip, then puts the answer on the bench."""
    br, r = shop(46); b = fixer(); h = phone6((-.62, .72, .74)); m = mug("mg", (250, 250, 246)); bx = carton("bx", (.45, .70, .74), -6); chair("st", 0, 1.38, .5); C = fcam(lambda t: (0, -2.35 + .06 * t, 1.62), (0, 1.5, 1.36), 31)
    bk = [(0, dict(SIT, x=0, y=1.35, z=seat(.5) + .17, expr="bored", look=(0, 0), nod=4)), (.3, dict(look=(0, 0), turn=0)), (.55, dict(look=(-.9, .3), turn=-14)), (.95, dict(look=(-.6, .1), turn=-6)), (1.15, dict(look=(0, 0), turn=0)), (1.75, dict(look=(.5, .5), turn=6)), (2.4, dict(look=(0, 0), turn=0)), (2.7, dict(expr="lucky"))]
    def upd(t):
        br.set(46 if t < .18 else 47); a = max(0, 1 - t / 1.3); h.rotation_euler = (0, .10 * a * sin(70 * t), 0); h.location.z = .11 + .012 * a * abs(sin(35 * t)); act(b, bk, t); sip = ez(t, .75, 1.0) - ez(t, 1.4, 1.7)
        p = lerp((-.20, 1.02, .84), (-.03, 1.045, 1.18), sip); m.location = p; m.rotation_euler = (rad(-28 * sip), 0, 0); H.reach(b, "L", p + V((-.06, .02, 0))); u = ez(t, 1.8, 2.3); bx.location = V((.45, .70, .74)) + V((.25, .30, .16)) * (1 - u) if t > 1.8 else V((.45, .9, -.5)); show(bx, t > 1.8)
        if t > 1.75: H.reach(b, "R", bx.location + V((-.02, .17, .22)))
        C(t)
    return upd


focus("of_inst", (.2, 1.4, 1.2))
@scene([], [(0, "s_ofc", -34), (.15, "s_drill", -15), (1.25, "s_drill", -15), (2.05, "s_press", -10)])
def of_inst():
    """He 'installs' the first one. Watch the drill: it never touches anything."""
    desk_set("l", -1); l = linda(); blanket6(l); b = fixer(); th = Thermo("t1", 70, 1.0, None, (.50, 1.59, 1.34)); d = drill(); block("tool", (.42, .30, .30), mat("tbox", (214, 54, 46), .4), loc=(1.10, 1.18, .15), bevel=.03); C = fcam(lambda t: (.32, -1.75 + .05 * t, 1.55), (.38, 1.3, 1.10), 29)
    lk = [(0, dict(sitp(expr="worried", look=(.9, .1), turn=24, side=0), x=-.18)), (1.9, dict(look=(.9, 0))), (2.2, dict(expr="shock")), (2.6, dict(expr="happy"))]; bk = [(0, dict(x=1.14, y=1.24, z=.30, rz=-118, expr="content", nod=-6)), (2.0, dict(expr="bored")), (2.25, dict(rz=-100)), (2.55, dict(rz=-30, look=(-.6, -.2), expr="lucky"))]
    def upd(t):
        on = (.15 < t < .95) or (1.25 < t < 2.0); act(l, lk, t, lambda _, s: dict(HOLD, side=.5 * sin(55 * t))); act(b, bk, t); j = .004 * sin(90 * t) * on; tip = V((.86, 1.34, 1.33 - .10 * (t > 1.1) + j)); d.location = tip; d.rotation_euler = (0, 0, rad(-90))
        if t < 2.05: H.reach(b, "R", tip + V((.03, -.03, -.03)))
        else: d.location = (1.25, 1.5, -.5); d.rotation_euler = (0, rad(90), 0); H.reach(b, "R", (.74, 1.46, 1.34)) if t < 2.5 else None
        C(t)
    return upd


focus("of_linda", (0, .95, 1.3))
@scene([(.62, "l_better_0", "l", -3), (2.72, "l_hot_1", "l", -3)], [(0, "s_ofc", -34), (.10, "s_tbeep", -17), (.27, "s_tbeep", -17), (.44, "s_tbeep", -17), (1.55, "s_cloth", -14)])
def of_linda():
    desk_set("l", -1); l = linda(); e = blanket6(l); th = Thermo("t1", 70, 1.0, None, (.50, 1.59, 1.34)); C = fcam(lambda t: (.12, -1.55 + .10 * t, 1.5), (.10, 1.2, 1.14), 31); P = V((.35, 1.49, 1.34)); pp = block("fanp", (.20, .004, .27), mat("papw", (252, 252, 248), .8), bevel=0, seg=1)
    lk = [(0, dict(sitp(expr="worried", look=(1, 0), turn=30, twist=20), x=-.12)), (.5, dict(turn=26, twist=14)), (.62, dict(expr="content", turn=4, look=(0, 0), twist=0, nod=0)), (.9, dict(nod=-10)), (2.3, dict(nod=0, expr="content")), (2.5, dict(expr="relief", look=(0, .1))), (4.4, dict(expr="relief"))]
    def upd(t):
        th.set(70 if t < .10 else 73 if t < .27 else 76 if t < .44 else 78); s = act(l, lk, t); u = ez(t, 1.55, 2.0); e.location = (0, .03 * u, -.40 * u); e.scale = (1 + .10 * u, 1 + .15 * u, 1 - .45 * u)
        if t < .62: H.reach(l, "R", P + V((0, -.10 * (1 - max(math.exp(-((t - a) / .05) ** 2) for a in (.10, .27, .44))), 0)))
        else: H.reach(l, "L", (-.32, .72, .78)); H.reach(l, "R", (.12, .72, .78)) if t < 2.45 else None
        f = ez(t, 2.45, 2.75); show(pp, f > .02)
        if f > .02: q = V((.46, .66, .90 + .12 * f)); H.reach(l, "R", q + V((.02, .03, -.10))); pp.location = q + V((0, .0, .06)); pp.rotation_euler = (0, rad(20), rad(24 * sin(17 * t)))
        C(t)
    return upd


focus("of_greg", (0, .95, 1.3))
@scene([(.52, "g_fin_1", "g", -3), (2.30, "g_brr_1", "g", -3)], [(0, "s_fan", -24), (.08, "s_tbeep", -17), (.24, "s_tbeep", -17), (.40, "s_tbeep", -17)])
def of_greg():
    desk_set("g", 1); g = greg(); sw = sweat(g); th = Thermo("t2", 70, 1.0, None, (-.50, 1.59, 1.34)); fu = fan("fn", (-.46, .45, .72), 155); C = fcam(lambda t: (-.12, -1.55 + .10 * t, 1.5), (-.10, 1.2, 1.14), 31); P = V((-.35, 1.49, 1.34))
    gk = [(0, dict(sitp(expr="worried", look=(-1, 0), turn=-30, twist=-20), x=.12)), (.42, dict(turn=-26, twist=-14)), (.56, dict(expr="content", turn=0, look=(0, 0), twist=0, nod=0)), (.85, dict(nod=-12)), (2.0, dict(nod=-4, expr="content")), (2.25, dict(expr="joy", nod=6))]
    def upd(t):
        th.set(70 if t < .08 else 67 if t < .24 else 63 if t < .40 else 60); q = ez(t, 2.05, 2.35); act(g, gk, t, lambda _, s: dict(side=1.6 * sin(62 * t) * q, **(dict(aL=(42 * q + 20, -8 * q + 8, 40 + 80 * q), aR=(42 * q + 20, -8 * q + 8, 40 + 80 * q)) if t > .5 else {})))
        if t < .5: H.reach(g, "L", P + V((0, -.10 * (1 - max(math.exp(-((t - a) / .05) ** 2) for a in (.08, .24, .40))), 0)))
        sw(t, t < 1.3); fu(t); C(t)
    return upd


focus("of_all", (0, 1.6, 1.0), .98)
@scene([], [(0, "s_ofc", -30), (.05, "s_press", -15), (1.0, "b_mmm2", -13)])
def of_all():
    """Peace: six desks, six numbers."""
    room(ceil=False); W = []
    CS = [(-1.02, .75, 78, linda, {}), (0, .75, 64, greg, dict(n="ga", col=(240, 240, 244), hair=(60, 40, 30), tie=(40, 120, 80), v="x")), (1.02, .75, 60, greg, {}), (-1.02, 2.45, 74, greg, dict(n="gb", col=(240, 170, 180), hair=(30, 28, 34), tie=(60, 60, 90), v="x")), (0, 2.45, 81, linda, dict(n="la", col=(130, 190, 140), hair=(50, 34, 30), v="x")), (1.02, 2.45, 68, linda, dict(n="lb", col=(190, 150, 220), hair=(230, 190, 110), v="x"))]
    for o in ("wl", "sk"): bpy.data.objects[o].location.y += 1.9
    for i, (x, y, v, f, k) in enumerate(CS): c = f(**k); panel(f"pn{i}", x, y + 1.0, 1.0, 2.06); desk(f"dk{i}", x, y - .05, .92, side=-1 if x <= 0 else 1); chair(f"ch{i}", x, y + .50); Thermo(f"t{i + 3}", v, .92, None, (x, y + .97, 1.84)).set(v); W.append((c, x, y + .47))
    b = fixer(); block("tool", (.34, .2, .2), mat("tbox", (214, 54, 46), .4), bevel=.025); tb = bpy.data.objects["tool"]; C = fcam(lambda t: (0, -2.9 - .12 * t, 3.75), (0, 1.45, 1.05), 31)
    def upd(t):
        for i, (c, x, y) in enumerate(W): act(c, [(0, dict(SIT, x=x, y=y, z=seat(.5, 1.28), expr="content" if i % 2 else "happy", look=(0, .5)))], t + i * .6, lambda _, s, i=i: dict(side=2 * sin(2.2 * t + i), nod=3 * sin(3 * t + i), aL=(38, 5, 62 + 5 * sin(23 * t + i)), aR=(38, 5, 62 + 5 * sin(23 * t + i + 2))))
        x = -1.2 + .95 * t; w = H.walk(t, 1.5, 30, .03); act(b, [(0, dict(rz=78, expr="content"))], t, lambda _, s: dict(w, x=x, y=-.25, aR=(0, 6, 6), turn=-30)); bpy.context.view_layer.update(); p = b.hand["R"].matrix_world.translation; tb.location = p + V((0, 0, -.10)); tb.rotation_euler = (0, .05 * sin(8 * t), rad(-12)); C(t)
    return upd


def hall():
    room((255, 226, 178)); sign("pst", [("HAPPY", .34), ("OFFICE", .34), ("0 complaints", .2)], .62, .78, None, (.52, WY - .03, 2.02), (255, 214, 70)); block("pstf", (.68, .02, .84), mat("picf", (120, 80, 50), .6), loc=(.52, WY - .01, 2.02), bevel=.01); LOOK.model("potted_plant_02", (-1.15, 2.05, 0), 1.6, 20)


focus("of_boss", (0, 1.2, 1.2))
@scene([(.35, "r_how_1", "r", -3), (3.02, "b_huh2", "b", -13), (3.62, "r_one_0", "r", -4)], [(0, "s_ofc", -34)])
def of_boss():
    hall(); r = boss(); b = fixer(); block("tool", (.34, .2, .2), mat("tbox", (214, 54, 46), .4), loc=(.98, 1.0, .10), rot=(0, 0, rad(12)), bevel=.025); bx = Thermo("t9", 70, .8); C = fcam(lambda t: (0, -2.0 + .22 * ez(t, 3.2, 3.9), 1.42 - .06 * ez(t, 3.2, 3.9)), (.02, 1.2, 1.10), 32)
    rk = [(0, dict(x=-.52, y=1.2, rz=36, expr="happy", look=(.7, .5), nod=12, lean=0, aL=(0, 8, 15), aR=(0, 8, 15))), (2.9, dict(lean=0, look=(.7, .5), turn=0, nod=12)), (3.05, dict(expr="worried")), (3.25, dict(look=(-1, 0), turn=-44)), (3.45, dict(look=(1, 0), turn=20)), (3.6, dict(lean=17, look=(.7, .5), turn=6, nod=6, aL=(-10, 12, 20), aR=(45, 0, 100)))]
    bk = [(0, dict(x=.50, y=1.12, rz=-38, expr="bored", look=(-.5, -.5), nod=-14, turn=0, aL=(0, 8, 15), aR=(0, 8, 15))), (2.92, dict(aL=(0, 8, 15), aR=(0, 8, 15), tilt=0)), (3.1, dict(aL=(10, 38, 95), aR=(10, 38, 95), tilt=8)), (3.45, dict(aL=(10, 38, 95), aR=(10, 38, 95), tilt=8)), (3.7, dict(aL=(0, 8, 15), aR=(0, 8, 15), tilt=0)), (5.0, dict(expr="lucky"))]
    def upd(t):
        act(r, rk, t); act(b, bk, t); u = ez(t, 4.75, 5.05); show(bx.o, u > .02)
        if u > .02: p = lerp((.42, .95, .55), (.10, .86, .92), u); H.reach(b, "R", p); bx.o.location = p + V((0, -.05, .06)); bx.o.rotation_euler = (0, 0, rad(-8))
        C(t)
    return upd


def boss_room():
    room((196, 150, 104), "wood"); W = mat("bwd", (120, 78, 48), .4); block("wain", (14, .04, .95), W, loc=(0, WY - .01, .47), bevel=0); LOOK.photo(W, "walnut_veneer_02", 1.0); w = bpy.data.materials["owl"]; LOOK.photo(w, "white_plaster_02", 2.2, (206, 196, 170), nk=.35); block("wrail", (14, .07, .05), W, loc=(0, WY - .03, .97), bevel=.01)
    LOOK.model("hanging_picture_frame_02", (-.95, WY - .02, 1.75), 1.5, 0); LOOK.model("potted_plant_02", (1.42, 2.1, 0), 1.6, 40)


TZ = 1.30; TX = .12


focus("of_set", (-.1, 2.0, 1.4))
@scene([(.45, "r_perf_0", "r", -3)], [(0, "s_ofc", -36), (.12, "s_tbeep", -17), (1.95, "s_tapeoff", -13)])
def of_set():
    boss_room(); r = boss(); th = Thermo("t9", 70, 1.1, None, (0, 0, 0)); pv = empty("pv", None, (TX - .2, WY, TZ + .12)); th.o.parent = pv; th.o.location = (.2, 0, -.12); C = fcam(lambda t: (-.10, -1.15 + .06 * t, 1.5), (-.20, 2.1, 1.22), 32)
    rk = [(0, dict(x=-.62, y=1.95, rz=52, expr="happy", look=(.8, 0), turn=0, nod=0, aL=(0, 8, 15))), (.35, dict(turn=0, rz=52)), (.6, dict(rz=8, turn=0, look=(0, 0), expr="content", nod=-8)), (2.0, dict(nod=-4)), (2.35, dict(expr="content"))]
    def upd(t):
        th.set(70 if t < .12 else 72); act(r, rk, t, lambda _, s: dict(aR=(0, 8, 12)) if t > .42 else {}); H.reach(r, "R", (TX - .19, WY - .10 - .06 * abs(t - .12), TZ)) if t < .42 else None; u = seg(t, 1.95, 2.7); pv.rotation_euler = (0, rad(26 * u * u + 1.5 * sin(30 * t) * u), 0); C(t)
    return upd


focus("of_fall", (.1, 1.75, .1))
@scene([], [(0, "s_ofc", -36), (.36, "s_plastic", -8)])
def of_fall():
    """It lands face down: two strips of tape, no wires, no hole in the wall."""
    boss_room(); r = boss(); th = Thermo("t9", 72, 1.1); C = fcam(lambda t: (.12 - .02 * t, .55 + .10 * ez(t, .4, 1.7), 1.02 - .06 * t), (.12, 1.80, .14), 42); Z0 = .06
    def upd(t):
        act(r, [(0, dict(x=-.62, y=1.95, rz=8, **HIPS))], t); tf = .38; u = min(t, tf); s = max(0, t - tf); z = Z0 + .5 * G * (tf - u) * (tf + u) + .05 * abs(sin(14 * s)) * math.exp(-9 * s) * (s > 0); q = u / tf; th.o.location = (.14, 2.15 - .35 * q, z); th.o.rotation_euler = (rad(90 * q), rad(26 * (1 - q)), rad(-14 * q)); C(t, .004 * math.exp(-10 * s) * (s > 0))
    return upd


focus("of_still", (0, 2.0, 1.4))
@scene([(2.62, "r_still_2", "r", -3)], [(0, "s_ofc", -36), (1.02, "s_press", -9)])
def of_still():
    boss_room(); r = boss(); b = fixer(); th = Thermo("t9", 72, 1.1); block("tool", (.42, .34, .30), mat("tbox", (214, 54, 46), .4), loc=(.62, 1.92, .15), bevel=.03); C = fcam(lambda t: (.02, -1.25 + .16 * ez(t, 1.7, 2.6), 1.5), (0, 2.1, 1.20), 32)
    rk = [(0, dict(x=-.62, y=1.95, rz=34, expr="shock", look=(.9, .3), turn=6, nod=4, aL=(0, 8, 15), aR=(0, 8, 15))), (.75, dict(look=(.9, .2), turn=8)), (1.05, dict(look=(.8, 0), turn=2)), (1.5, dict(expr="bored", look=(.8, 0), turn=4, rz=34, nod=0)), (1.75, dict(look=(1, -.1), turn=20)), (2.15, dict(look=(1, -.1), turn=20)), (2.45, dict(look=(0, 0), turn=0, rz=6, aL=(0, 8, 15), aR=(0, 8, 15))), (3.3, dict(nod=0)), (3.45, dict(nod=8)), (3.65, dict(nod=0, expr="content"))]
    bk = [(0, dict(x=.62, y=1.90, z=.30, rz=-60, expr="bored", look=(-.6, 0), turn=0)), (1.5, dict(rz=-60, look=(-.6, 0), turn=0)), (1.8, dict(rz=-14, look=(-1, -.3), turn=0)), (2.4, dict(look=(0, 0), turn=0))]
    def upd(t):
        act(r, rk, t); act(b, bk, t); u = ez(t, .25, 1.0); p = lerp((.42, 1.72, 1.02), (TX, WY, TZ), u); th.o.location = p; th.o.rotation_euler = (0, rad(10 * (1 - u) + 2), rad(-25 * (1 - u)))
        if t < 1.5: H.reach(b, "L", p + V((.13, -.10, .02 - .02 * math.exp(-((t - 1.28) / .05) ** 2)))); H.reach(b, "R", p + V((.22, -.06, -.06))) if t < .9 else None
        C(t)
    return upd


focus("of_end", (0, 1.3, 1.1))
@scene([], [(.08, "s_tick", -12), (.75, "s_sipc", -13), (1.75, "s_chick2", -15)])
def of_end():
    """Zero complaints. The only real one never moved. Even Pip has his own."""
    br, r = shop(47); b = fixer(); phone6((-.62, .72, .74)); m = mug("mg", (250, 250, 246)); chair("st", 0, 1.38, .5); p = Pip(1.1); t9 = Thermo("tp", 99, .62, None, (.72, .66, .83)); t9.o.rotation_euler = (rad(-14), 0, rad(-14)); C = fcam(lambda t: (.02, -2.35 + .22 * ez(t, 0, 2.4), 1.62), (.02, 1.5, 1.36), 31)
    bk = [(0, dict(SIT, x=0, y=1.35, z=seat(.5) + .17, expr="content", look=(0, 0), nod=0)), (1.35, dict(expr="content", turn=0)), (1.5, dict(expr="lucky", look=(0, 0), turn=0))]
    def upd(t):
        br.set(47 if t < .08 else 0); act(b, bk, t); s = ez(t, .45, .75) - ez(t, 1.15, 1.45); q = lerp((-.20, 1.02, .84), (-.03, 1.045, 1.18), s); m.location = q; m.rotation_euler = (rad(-28 * s), 0, 0); H.reach(b, "L", q + V((-.06, .02, 0))); H.reach(b, "R", (.22, .98, .78)); k = ez(t, 1.6, 1.8) - ez(t, 2.1, 2.3); p.pose((.42, .70, .74), rz=18 - 10 * k, flap=60 * k * abs(sin(18 * t)), nod=-10 * k, turn=14 * sin(2.2 * t)); C(t)
    return upd


def finish(n):
    """Cloth, skin and desk materials for the office beats, light grade, soft focus."""
    B = bpy.data.materials; sc = bpy.context.scene
    bs = lambda m: [q for q in B[m].node_tree.nodes if q.type == "BSDF_PRINCIPLED"][0]
    CL = dict(buddy_hood=(255, 122, 30), buddy_hood_d=(222, 92, 16), buddy_pants=(38, 62, 120), ovr=(38, 62, 120), capm=(34, 56, 112), linda_hood=(240, 178, 50), linda_hood_d=(206, 146, 34), greg_hood=(150, 202, 240), greg_hood_d=(120, 176, 220), boss_hood=(52, 62, 96), boss_hood_d=(42, 50, 80), blkr=(212, 48, 48), pnl=(86, 134, 158), chr=(60, 66, 80))
    for k, c in CL.items():
        if B.get(k): LOOK.photo(B[k], "rough_linen", .16 if k not in ("pnl", "blkr") else .28, c, nk=.5)
    for k in ("deskw",):
        if B.get(k): LOOK.photo(B[k], "oak_veneer_01", 1.4, (204, 158, 106), rot=(0, 1.5708, 0), keep=.6)
    if B.get("skin"): b = bs("skin"); b.inputs["Base Color"].default_value = LOOK.lin((255, 214, 170)); b.inputs["Roughness"].default_value = .38; b.inputs["Coat Weight"].default_value = .2; b.inputs["Coat Roughness"].default_value = .2
    sc.cycles.diffuse_bounces = 2; sc.cycles.max_bounces = 3
    for m in B:   # glowing screens and lamps: visible, but not sampled as lights (a third faster)
        m.cycles.emission_sampling = "NONE"
    sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .82
    bpy.context.view_layer.update(); H.dof(sc.camera, Vector(LOOK.FOC.get(n, (0, 1.6, 1.0))), 5.0)

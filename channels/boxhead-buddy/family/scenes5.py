"""#17 "How many balloons to fly?": backyard, Buddy in lab coat and goggles, Pip the chick. The balloon counts are real (50, 250,
500, 1000 objects). Own materials: render.py --look calls finish() here instead of look.apply() for beats named bl_*."""
import math
import random

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

import look as LOOK
from scenes import V, scene, sin
from scenes3 import fcam, focus
from scenes4 import mom4
from tools.skit3d import kit as K, shot as H
from tools.skit3d.family import *  # noqa: F401,F403

cos = math.cos; HX, HY, EAVE = 0.0, 4.0, 4.75      # house front centre / plane / height of the walls
WIN = (-1.25, 3.55)                                # upper window (x, z)
R0 = .145                                          # balloon radius
COLS = [(228, 38, 44), (255, 186, 20), (24, 122, 226), (40, 176, 84), (255, 112, 28), (236, 72, 150), (128, 70, 206), (30, 186, 206)]


# ---------------------------------------------------------------- yard and house
def yard():
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; n = w.node_tree; n.nodes.clear(); o = n.nodes.new("ShaderNodeOutputWorld"); b = n.nodes.new("ShaderNodeBackground"); e = n.nodes.new("ShaderNodeTexEnvironment"); m = n.nodes.new("ShaderNodeMapping"); c = n.nodes.new("ShaderNodeTexCoord")
    e.image = bpy.data.images.load(str(LOOK.TEX / "h" / "sky.hdr")); m.inputs["Rotation"].default_value = (0, 0, rad(200)); n.links.new(c.outputs["Generated"], m.inputs[0]); n.links.new(m.outputs[0], e.inputs[0]); n.links.new(e.outputs[0], b.inputs[0]); n.links.new(b.outputs[0], o.inputs[0]); b.inputs["Strength"].default_value = .55
    K.sun((46, 0, -34), 3.6, 1.5, (255, 240, 214))
    g = mat("lawn", (90, 140, 50)); block("ground", (60, 60, .2), g, loc=(0, 10, -.1), bevel=0); LOOK.photo(g, "leafy_grass", 2.6, (104, 150, 52), keep=.55, nk=1)
    # grass blades: one patch, many linked copies
    R = random.Random(3); P, F_ = [], []; S = 1.2
    for _ in range(5200):
        x, y, h, a, l = R.uniform(-S / 2, S / 2), R.uniform(-S / 2, S / 2), R.uniform(.03, .075), R.uniform(0, 6.28), R.uniform(0, .035); dx, dy = .0035 * cos(a), .0035 * sin(a); k = len(P); lx, ly = -sin(a) * l, cos(a) * l
        P += [(x - dx, y - dy, 0), (x + dx, y + dy, 0), (x + dx * .7 + lx * .4, y + dy * .7 + ly * .4, h * .6), (x - dx * .7 + lx * .4, y - dy * .7 + ly * .4, h * .6), (x + lx, y + ly, h)]; F_ += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    me = bpy.data.meshes.new("blades"); me.from_pydata(P, [], F_); gm = mat("blade", (96, 150, 48), .55); t = LOOK.T(gm); oi = t.n("ObjectInfo"); t.out(t.ramp(t.noise(t.map(), 40, 2), (.35, (70, 118, 34)), (.65, (128, 170, 62))), .5); t.b.inputs["Subsurface Weight"].default_value = 0
    for i in range(-4, 5):
        for j in range(-5, 5):
            q = K._obj(f"gr{i}_{j}", me, None, (i * S, .6 + j * S * .75, 0), (0, 0, R.choice((0, 1.5708, 3.1416, 4.712))), gm)
    house2()
    fw = mat("fence", (244, 242, 236), .6); LOOK.photo(fw, "white_planks_clean", 1.0, (246, 244, 238), rot=(0, 1.5708, 0), nk=.6)
    for s in (-1, 1):
        for i in range(24):
            block(f"fc{s}{i}", (.13, .03, 1.25), fw, loc=(s * (3.55 + i * .15), 3.6, .62), bevel=.012, seg=1)
        for z in (.3, .95): block(f"fr{s}{z}", (3.7, .04, .08), fw, loc=(s * 5.3, 3.64, z), bevel=0)
    for i, (x, y, k) in enumerate(((-2.75, 3.55, 1.0), (-2.0, 3.62, .85), (-.5, 3.6, .9), (.15, 3.62, .8), (2.9, 3.55, 1.0))): bush(i, x, y, k)


def bush(i, x, y, k):
    """Round garden bush: a dark core under 1500 small leaves, a few white flowers."""
    lm = mat("bleaf", (70, 130, 50), .5); hm = mat("bhydr", (250, 244, 250), .6)
    if not bpy.data.meshes.get("bushm"):
        t = LOOK.T(lm); t.out(t.ramp(t.noise(t.map(), 14, 3), (.3, (42, 92, 30)), (.7, (104, 160, 58))), .45); R = random.Random(8); P, F_ = [], []
        for _ in range(1900):
            d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); d.z = abs(d.z) * 1.1 - .1; c = Vector((d.x * .42, d.y * .34, d.z * .44 + .12)) * R.uniform(.82, 1.04) * (1 + .10 * sin(d.x * 7) * cos(d.y * 6 + d.z * 5)); q = (d + Vector((R.uniform(-.7, .7), R.uniform(-.7, .7), R.uniform(-.2, .8)))).normalized(); u = q.cross(Vector((R.uniform(-1, 1), R.uniform(-1, 1), .3))).normalized(); v = q.cross(u); l, w = R.uniform(.030, .048), R.uniform(.014, .022); j = len(P)
            P += [c - u * l, c - v * w + q * .004, c + u * l, c + v * w + q * .004]; F_ += [(j, j + 1, j + 2, j + 3)]
        me = bpy.data.meshes.new("bushm"); me.from_pydata(P, [], F_)
    e = empty(f"bu{i}", None, (x, y, 0)); e.scale = (k * 1.1,) * 3; e.rotation_euler.z = i * 1.3; K._obj(f"bul{i}", bpy.data.meshes["bushm"], e, material=lm); K.blob(f"buc{i}", .36, mat("bcore", (24, 50, 18), .9), e, (0, 0, .13), (1, .82, 1), .1, i, 3); R = random.Random(i)
    for g in range(7): a, z = R.uniform(0, 6.28), R.uniform(.15, .5); q = math.sqrt(max(0, 1 - (z / .60) ** 2)); K.blob(f"buf{i}{g}", .045, hm, e, (.41 * q * cos(a), .33 * q * sin(a), z), (1, 1, .8), .35, g, 3)


def house2():
    """Two storeys, pale siding, white trim. The roof is one object group (empty 'roof', origin at the middle of the front eave)."""
    sd = mat("siding", (255, 236, 190), .6); t = LOOK.T(sd); t.out(t.ramp(t.noise(t.map((1.2, 6, 6)), 2.0, 5), (.3, (250, 226, 172)), (.7, (255, 238, 196))), .6); tr = mat("trim", (250, 249, 245), .4); W, D_ = 6.4, 5.0
    def wall(n, x0, x1, z0, z1):   # front siding as overlapping boards, with real shadow lines
        z = z0
        while z < z1 - .01: h = min(.20, z1 - z); block(f"{n}{z:.2f}", (x1 - x0, .03, h + .01), sd, loc=((x0 + x1) / 2, HY + .01, z + h / 2), rot=(rad(-4), 0, 0), bevel=.004, seg=1); z += .20
    wx, wz, ww, wh = *WIN, 1.35, 1.25; a, b, c, d = wx - ww / 2, wx + ww / 2, wz - wh / 2, wz + wh / 2
    wall("w0", -W / 2, W / 2, 0, c); wall("w1", -W / 2, a, c, d); wall("w2", b, W / 2, c, d); wall("w3", -W / 2, W / 2, d, EAVE)
    for s in (-1, 1): block(f"wc{s}", (.14, .10, EAVE), tr, loc=(s * W / 2, HY, EAVE / 2), bevel=.01); block(f"ws{s}", (.1, D_, EAVE), sd, loc=(s * (W / 2 - .05), HY + D_ / 2, EAVE / 2), bevel=0)
    block("wb", (W, .1, EAVE), sd, loc=(0, HY + D_, EAVE / 2), bevel=0); ip = mat("inwall", (226, 168, 120), .9); block("wbi", (W - .2, .02, 2.3), ip, loc=(0, HY + 2.2, EAVE - 1.2), bevel=0); block("wfl", (W - .2, 2.2, .1), mat("infl", (150, 100, 60), .6), loc=(0, HY + 1.2, 2.45), bevel=0); block("wce", (W - .2, 2.2, .04), mat("ince", (244, 238, 226), .9), loc=(0, HY + 1.2, EAVE - .02), bevel=0)
    K.point((wx + .3, HY + .9, 4.35), 55, (255, 214, 160), .15)
    for n, dims, l in (("t", (ww + .28, .15, .14), (wx, HY - .056, d + .075)), ("b", (ww + .36, .2, .08), (wx, HY - .09, c - .04)), ("l", (.13, .12, wh), (a - .06, HY - .05, wz)), ("r", (.13, .12, wh), (b + .06, HY - .05, wz))): block("wt" + n, dims, tr, loc=l, bevel=.012)
    # lower floor: door and a window
    dm = mat("door", (196, 58, 48), .35); block("dr", (1.05, .08, 2.15), dm, loc=(1.35, HY - .04, 1.10), bevel=.02); [block(f"dp{q}{s}", (.36, .03, h), dm, loc=(1.35 + s * .23, HY - .09, z), bevel=.012) for q, z, h in ((0, .55, .7), (1, 1.5, .85)) for s in (-1, 1)]
    for n, dims, l in (("t", (1.4, .15, .14), (1.35, HY - .056, 2.275)), ("l", (.13, .12, 2.2), (.76, HY - .05, 1.1)), ("r", (.13, .12, 2.2), (1.94, HY - .05, 1.1))): block("dt" + n, dims, tr, loc=l, bevel=.012)
    sphere("dk", .04, mat("brass", (220, 176, 80), .2, metal=1), None, (.98, HY - .13, 1.05)); block("step", (1.7, .7, .16), mat("stepm", (190, 186, 178), .8), loc=(1.35, HY - .4, .08), bevel=.02)
    gl = mat("lowglass", (52, 76, 98), .06, spec=.8); block("lg", (1.5, .03, 1.15), gl, loc=(-1.25, HY - .05, 1.5), bevel=0)
    for n, dims, l in (("t", (1.78, .15, .14), (-1.25, HY - .066, 2.15)), ("b", (1.86, .2, .08), (-1.25, HY - .1, .89)), ("l", (.13, .12, 1.17), (-2.07, HY - .06, 1.5)), ("r", (.13, .12, 1.17), (-.43, HY - .06, 1.5)), ("m", (.05, .06, 1.15), (-1.25, HY - .07, 1.5)), ("h", (1.5, .06, .05), (-1.25, HY - .07, 1.5))): block("lt" + n, dims, tr, loc=l, bevel=.01)
    # roof
    r = empty("roof", None, (0, HY - .38, EAVE)); tl = mat("tile", (150, 70, 52), .7); LOOK.photo(tl, "clay_roof_tiles_02", 2.0, rot=(0, 0, 0), nk=1.2); A = 32; L = (D_ / 2 + .38) / cos(rad(A)) + .05
    block("rf", (W + .7, L, .10), tl, r, (0, cos(rad(A)) * L / 2, sin(rad(A)) * L / 2 + .02), rot=(rad(A), 0, 0), bevel=.01); block("rk", (W + .7, L, .10), tl, r, (0, D_ + .76 - cos(rad(A)) * L / 2, sin(rad(A)) * L / 2 + .02), rot=(rad(-A), 0, 0), bevel=.01)
    hg = sin(rad(A)) * L; me = bpy.data.meshes.new("gab"); hd = D_ / 2 + .38
    for s in (-1, 1): m2 = bpy.data.meshes.new("gab"); m2.from_pydata([(s * W / 2, .3, 0), (s * W / 2, 2 * hd - .3, 0), (s * W / 2, hd, hg - .15)], [], [(0, 1, 2)]); K._obj(f"gab{s}", m2, r, material=sd)
    block("fascia", (W + .7, .05, .20), tr, r, (0, .0, -.06), bevel=.01); block("soffit", (W + .7, .42, .03), tr, r, (0, .2, -.14), bevel=0)
    cyl("gutter", .075, .075, W + .7, tr, r, (-(W + .7) / 2, -.09, .0), (0, rad(90), 0), seg=20); block("chim", (.46, .46, 1.5), mat("brk", (150, 70, 50)), r, (.25, 1.15, 1.25), bevel=.01); LOOK.photo(bpy.data.materials["brk"], "brick_wall_10", 1.4); block("chimt", (.58, .58, .1), mat("stepm", (190, 186, 178), .8), r, (.25, 1.15, 2.02), bevel=.015)
    return r


# ---------------------------------------------------------------- cast
def lab(b):
    """White lab coat and safety goggles on Buddy."""
    n = b.name; C = mat("coat", (246, 247, 250), .8); G = mat("gog", (28, 104, 214), .3); St = mat("strap", (30, 32, 38), .7); sp = b.spine
    for sx in (-1, 1):
        block(f"ct_f{sx}", (.165, .035, .46), C, sp, (sx * .163, -.142, .165), rot=(0, 0, rad(sx * 4)), bevel=.014); block(f"ct_s{sx}", (.035, .30, .46), C, sp, (sx * .243, 0, .165), bevel=.014)
        block(f"ct_l{sx}", (.075, .02, .17), C, sp, (sx * .105, -.168, .315), rot=(0, rad(sx * 20), 0), bevel=.008); block(f"ct_p{sx}", (.11, .015, .10), C, sp, (sx * .165, -.166, .03), bevel=.008)
        for z in (.05, .15): cyl(f"ct_b{sx}{z}", .011, .011, .008, mat("btn", (120, 126, 140), .4), sp, (sx * .098, -.166, z), (rad(90), 0, 0), seg=12)
    block("ct_bk", (.50, .035, .52), C, sp, (0, .148, .14), bevel=.014); block("ct_bk2", (.5, .30, .05), C, sp, (0, 0, .40), bevel=.02)
    for k, c in ((-.018, (230, 50, 50)), (.018, (40, 110, 220))): cyl(f"ct_pen{k}", .008, .008, .07, mat(f"pen{c}", c, .3), sp, (.19 + k, -.174, .225), seg=10)
    block("ct_pp", (.10, .015, .085), C, sp, (.19, -.166, .195), bevel=.006)
    for side in "LR":
        for nm in ("ua", "fa"): bpy.data.objects[f"{n}_{nm}{side}"].data.materials[0] = C
        bpy.data.objects[f"{n}_cuff{side}"].data.materials[0] = C
    # goggles: one rounded frame around both eyes, strap round the head
    e = empty("goggles", b.neck, (0, -.222, .287)); w, h, r = .178, .070, .058; pts = []
    for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for a in range(a0, a0 + 91, 15): pts.append((sx * (w - r) + r * cos(rad(a)), sz * (h - r) + r * sin(rad(a))))
    P, F_ = [], []; m = 10; N = len(pts)
    for i, (x, z) in enumerate(pts):
        l = math.hypot(x, z * 1.6); nx, nz = pts[(i + 1) % N][1] - pts[i - 1][1], pts[i - 1][0] - pts[(i + 1) % N][0]; q = math.hypot(nx, nz); nx, nz = nx / q, nz / q
        for j in range(m): a = 2 * math.pi * j / m; P.append((x + nx * .013 * cos(a), .026 * sin(a), z + nz * .013 * cos(a)))
    for i in range(N):
        for j in range(m): F_.append((i * m + j, (i + 1) % N * m + j, (i + 1) % N * m + (j + 1) % m, i * m + (j + 1) % m))
    me = bpy.data.meshes.new("gogf"); me.from_pydata(P, [], F_); K._obj("gogf", me, e, material=G, smooth=True)
    for s in (-1, 1): block(f"gst{s}", (.012, .43, .05), St, b.neck, (s * .213, 0, .287), bevel=.004, seg=1); block(f"gsf{s}", (.05, .012, .05), St, b.neck, (s * .195, -.213, .287), bevel=.004, seg=1)
    block("gsb", (.43, .012, .05), St, b.neck, (0, .213, .287), bevel=.004, seg=1)
    return b


class Pip:
    """Small round chick with goggles pushed up on the forehead. Origin at the feet, faces -Y."""
    def __init__(s, k=1.0):
        Y = mat("pipy", (255, 222, 50), .9); O = mat("pipo", (255, 132, 20), .4); B = mat("pipb", (14, 12, 14), .08); G = mat("gog", (28, 104, 214), .3); W = mat("pipw", (255, 255, 255), .2)
        s.root = empty("pip", None); s.root.scale = (k,) * 3; s.body = empty("pip_b", s.root, (0, 0, .15)); s.tum = sphere("pip_t", .115, Y, s.body, (0, 0, 0), (1, .95, 1), sub=4); s.head = empty("pip_h", s.body, (0, -.01, .10)); s.hd = sphere("pip_hd", .118, Y, s.head, (0, 0, .065), (1.05, 1, .95), sub=4)
        for i, (x, rz) in enumerate(((0, 0), (.018, 24), (-.018, -24))): K.blob(f"pip_tf{i}", .02, Y, s.head, (x, .01, .165), (.6, .6, 1.8), .1, i, 3).rotation_euler = (rad(-10), rad(rz), 0)
        for sx in (-1, 1):
            sphere(f"pip_e{sx}", .029, B, s.head, (sx * .050, -.103, .066), (1, .6, 1.15)); sphere(f"pip_g{sx}", .0095, W, s.head, (sx * .050 + .009, -.121, .079))
            K.torus(f"pip_gg{sx}", .032, .008, G, s.head, (sx * .036, -.082, .146), (rad(55), 0, 0)); sphere(f"pip_gl{sx}", .028, mat("pipgl", (150, 210, 240), .05, spec=.8), s.head, (sx * .036, -.078, .143), (1, .6, .8))
        K.torus("pip_st", .108, .008, mat("strap", (30, 32, 38), .7), s.head, (0, .022, .118), (rad(-20), 0, 0))
        for z, a, q in ((.036, 8, 1), (.026, -12, .75)): cyl(f"pip_bk{z}", .024 * q, .001, .046 * q, O, s.head, (0, -.112, z), (rad(90 + a), 0, 0), seg=16)
        s.wing, s.leg = {}, {}
        for sd, sx in (("L", -1), ("R", 1)):
            e = empty("pip_w" + sd, s.body, (sx * .108, 0, .04)); s.wing[sd] = e; sphere("pip_wm" + sd, .06, Y, e, (sx * .012, .01, -.05), (.35, .8, 1.15), sub=4)
            l = empty("pip_l" + sd, s.body, (sx * .045, 0, -.10)); s.leg[sd] = l; cyl("pip_lg" + sd, .008, .008, .05, O, l, (0, 0, -.05), seg=8)
            for a in (-28, 0, 28): block(f"pip_to{sd}{a}", (.014, .05, .012), O, l, (.02 * sin(rad(a)), -.022, -.048), rot=(0, 0, rad(a)), bevel=.005, seg=2)
        for o in (s.tum, s.hd, *[bpy.data.objects["pip_wm" + q] for q in "LR"]):   # down: short soft hair
            m = o.modifiers.new("h", "PARTICLE_SYSTEM"); p = o.particle_systems[0].settings; p.type = "HAIR"; p.count = 9000 if "wm" not in o.name else 2500; p.hair_length = .0085; p.hair_step = 2; p.brownian_factor = .002; p.root_radius = 1.0; p.tip_radius = .2; p.radius_scale = .0011; p.render_step = 2; p.child_type = "INTERPOLATED"; p.rendered_child_count = 6; p.child_length = 1

    def pose(s, loc, rz=0, flap=0, tilt=0, nod=0, legs=(0, 0), turn=0, lean=0):
        s.root.location = loc; s.root.rotation_euler = (0, rad(tilt), rad(rz)); s.body.rotation_euler = (rad(lean), 0, 0); s.head.rotation_euler = (rad(nod), 0, rad(turn))
        for sd, sx in (("L", -1), ("R", 1)): s.wing[sd].rotation_euler = (0, rad(-sx * flap), 0); s.leg[sd].rotation_euler = (rad(-legs[sd == "R"]), 0, 0)


# ---------------------------------------------------------------- balloons
def pack(n, r, seed=1, sq=.86, it=140):
    """n balloon centres that push each other apart and are pulled to the middle: a real bunch."""
    g = np.random.default_rng(seed); R = r * (n / .60) ** (1 / 3); p = g.normal(size=(n, 3)); p *= (R * g.random((n, 1)) ** (1 / 3)) / np.linalg.norm(p, axis=1, keepdims=True); d0 = 2 * r * .95
    for _ in range(it):
        d = p[:, None] - p[None]; l = np.linalg.norm(d, axis=2) + np.eye(n) * 9; o = np.clip(d0 - l, 0, None); p += .42 * (d * (o / l)[..., None]).sum(1) - .006 * p
    p[:, 2] = np.where(p[:, 2] < 0, p[:, 2] * 1.25, p[:, 2] * .92); return p


class Bunch:
    """n balloons on strings from one ring; ring empty 'bunch' (origin) is moved by the scene."""
    def __init__(s, n, r=R0, gap=.55, seed=1, name="bn"):
        s.e = empty(name, None); s.in_ = empty(name + "i", s.e); p = pack(n, r, seed); zmin = p[:, 2].min(); p[:, 2] += gap - zmin + r; s.top = p[:, 2].max() + r; s.rad = np.abs(p[:, :2]).max() + r; s.p = p
        me = bpy.data.objects.get("bal_src")
        if not me:   # teardrop latex balloon with a knot
            P, F_ = [], []; a, b = 24, 18
            prof = [(0, 1.02)] + [(math.sin(math.pi * k / b) * (1 - .16 * max(0, -cos(math.pi * k / b)) ** 1.5), cos(math.pi * k / b) * (1.02 if k < b / 2 else 1.20)) for k in range(1, b)] + [(.055, -1.215), (.05, -1.25), (.10, -1.32), (.085, -1.34), (0, -1.33)]
            for q, z in prof: P += [(q * cos(2 * math.pi * j / a), q * math.sin(2 * math.pi * j / a), z) for j in range(a)]
            for i in range(len(prof) - 1):
                for j in range(a): F_.append((i * a + j, (i + 1) * a + j, (i + 1) * a + (j + 1) % a, i * a + (j + 1) % a))
            m = bpy.data.meshes.new("bal"); m.from_pydata(P, [], F_); m.validate(); s.mesh = m
        ms = []
        for i, c in enumerate(COLS):
            q = s.mesh.copy(); K_ = mat(f"bal{i}", c, .16); bs = [x for x in K_.node_tree.nodes if x.type == "BSDF_PRINCIPLED"][0]; bs.inputs["Coat Weight"].default_value = .6; bs.inputs["Coat Roughness"].default_value = .05; bs.inputs["Emission Color"].default_value = LOOK.lin(c); bs.inputs["Emission Strength"].default_value = .10; q.materials.append(K_); [setattr(f, "use_smooth", True) for f in q.polygons]; ms.append(q)
        R = random.Random(seed); s.o = []; P, F_ = [], []
        for i, c in enumerate(p):
            o = bpy.data.objects.new(f"{name}{i}", ms[R.randrange(len(ms))]); bpy.context.scene.collection.objects.link(o); o.parent = s.in_; o.location = c; k = r * R.uniform(.92, 1.06); o.scale = (k,) * 3; d = Vector(c).normalized(); o.rotation_euler = Vector((0, 0, 1)).rotation_difference((d + Vector((0, 0, .5))).normalized()).to_euler(); s.o.append(o)
            q = Vector(c) - o.rotation_euler.to_matrix() @ Vector((0, 0, 1.3 * k)); w = .0022
            if n > 60 and i % 3 and c[2] > gap + r * 3: continue
            j = len(P); mid = q * .5 + Vector((q.x, q.y, 0)) * -.10
            for a in (Vector((0, 0, 0)), mid, q): P += [a + Vector((w, 0, 0)), a + Vector((-w * .5, w * .87, 0)), a + Vector((-w * .5, -w * .87, 0))]
            for v in (0, 3): F_ += [(j + v + g, j + v + (g + 1) % 3, j + v + 3 + (g + 1) % 3, j + v + 3 + g) for g in range(3)]
        me = bpy.data.meshes.new("str"); me.from_pydata(P, [], F_); K._obj(name + "str", me, s.in_, material=mat("strg", (240, 240, 240), .6)); K.torus(name + "ring", .035, .009, mat("ringm", (200, 204, 210), .25, metal=1), s.e, (0, 0, 0), (rad(90), 0, 0))


class Rope:
    """Four taut cords from the ring to the coat shoulders."""
    def __init__(s, b): s.b = b; s.c = [cyl(f"rp{i}", .009, .009, 1, mat("rope", (214, 60, 50), .7), None, seg=8) for i in range(4)]
    def set(s, ring):
        bpy.context.view_layer.update(); M = s.b.spine.matrix_world
        for o, (x, y) in zip(s.c, ((-.25, -.10), (.25, -.10), (-.25, .13), (.25, .13))): a = M @ Vector((x, y, .40)); d = Vector(ring) - a; o.location = a; o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler(); o.scale = (1, 1, d.length)


def rig(n, gap=.55, seed=1):
    b = lab(buddy()); u = Bunch(n, gap=gap, seed=seed); r = Rope(b)
    def hang(tilt=(0, 0), up=.42):
        """After posing Buddy: ring above the head, bunch leaning by tilt degrees."""
        bpy.context.view_layer.update(); p = b.neck.matrix_world.translation + V((0, .03, .47 + up)); u.e.location = p; u.in_.rotation_euler = (rad(tilt[0]), rad(tilt[1]), 0); r.set(p); return p
    return b, u, hang


def mom_window():
    """Mom behind the upper window with a mug."""
    m = mom4(); S = m.S; g = empty("mug"); cyl("mugc", .055, .05, .11, mat("mugm", (250, 250, 250), .2), g, (0, 0, 0)); cyl("mugt", .048, .048, .004, mat("tea", (120, 62, 24), .1), g, (0, 0, .107)); K.torus("mugh", .032, .009, mat("mugm", (250, 250, 250), .2), g, (.07, 0, .055), (rad(90), 0, 0)); return m, g


def finish(n):
    B = bpy.data.materials; sc = bpy.context.scene
    def bs(m): return [q for q in B[m].node_tree.nodes if q.type == "BSDF_PRINCIPLED"][0]
    for k, c in (("buddy_hood", (255, 122, 30)), ("buddy_hood_d", (222, 92, 16)), ("mom_hood", (26, 158, 150)), ("mom_hood_d", (16, 122, 118)), ("buddy_pants", (40, 66, 140)), ("coat", (255, 255, 255))):
        if B.get(k): LOOK.photo(B[k], "rough_linen", .16, c, nk=.45)
    if B.get("skin"): b = bs("skin"); b.inputs["Base Color"].default_value = LOOK.lin((255, 214, 170)); b.inputs["Roughness"].default_value = .38; b.inputs["Coat Weight"].default_value = .2; b.inputs["Coat Roughness"].default_value = .2
    if B.get("mom_hair4"): t = LOOK.T(B["mom_hair4"]); g = t.noise(t.map((55, 55, 5)), 1.6, 5, .6); t.out(t.ramp(g, (.30, (74, 28, 12)), (.52, (134, 60, 26)), (.74, (196, 104, 50))), .34); t.bump(g, .5, .006)
    sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .42
    bpy.context.view_layer.update(); H.dof(sc.camera, Vector(LOOK.FOC.get(n, (0, 1.6, 1.0))), 5.6)


# ---------------------------------------------------------------- the shots
def bob(t, a=.03, f=.55, ph=0.0): return a * sin(2 * math.pi * f * t + ph)


def kick(t, a=26, f=2.6, ph=0.0):
    """Legs running in the air."""
    s, c = sin(2 * math.pi * f * t + ph), cos(2 * math.pi * f * t + ph); return dict(lL=(12 + a * s, 34 + 26 * c), lR=(12 - a * s, 34 - 26 * c))


def spring(t, t0, up=.8, over=.10):
    """0 -> 1 with a little overshoot, like something light pulled up."""
    u = t - t0
    return 0.0 if u <= 0 else 1 - math.exp(-3.4 * u / up) * (cos(3.6 * u / up) + .5 * sin(3.6 * u / up))


FLY = dict(ground=False, lL=(28, 40), lR=(-6, 30))


def hook_set(n=250):
    yard(); b, u, hang = rig(n); p = Pip(1.15); C = fcam(lambda t: (.0, -5.3, 1.35), (0, 1.6, 1.80), 40); return b, u, hang, p, C


def on_shoe(b, p, t, sw):
    """Pip hangs from Buddy's right shoe by the wings."""
    s = H.wpos(bpy.data.objects["buddy_shoeR"]); p.pose((s.x + .02 + .05 * sin(sw), s.y - .04, s.z - .47), rz=6 * sin(sw * 1.3), flap=158, tilt=10 * sin(sw), nod=-14, legs=(24 * sin(11 * t), -24 * sin(11 * t)), turn=10 * sin(sw))


@scene([(.10, "b_scream4", "b", -5)], [(0.0, "s_balrub", -13), (.55, "s_chick2", -13)])
def bl_hook():
    """Frame one: already off the ground, Pip hanging from the shoe."""
    b, u, hang, p, C = hook_set()
    def upd(t):
        k = .62 + .42 * ez(t, -.4, 1.3); act(b, [(0, dict(FLY, y=1.6, expr="shock", aL=(30, 100, 20), aR=(30, 100, 20), nod=10, look=(0, -.6))), (.55, dict(expr="joy", look=(0, 0), nod=0))], t + .12, lambda _, s: dict(z=k + bob(t, .03, 1.1), side=5 * sin(5 * t), aL=(30, 100 + 22 * sin(17 * t), 20), aR=(30, 100 - 22 * sin(17 * t), 20), x=.05 * sin(2.4 * t), **kick(t, 28, 3)))
        hang((3 * sin(3 * t), 5 * sin(2.4 * t + .8))); on_shoe(b, p, t, 6 * t); C(t)
    return upd


@scene([(.62, "b_ooh", "b", -7), (1.72, "b_huh2", "b", -9)], [(.42, "s_ropecreak", -13), (1.42, "s_chick", -11)])
def bl_50():
    """Heels, tiptoes, a hand's height... and down again. Pip with one balloon floats past."""
    yard(); b, u, hang = rig(50); p = Pip(1.15); C = fcam((.0, -5.2, 1.35), (0, 1.6, 1.62), 45); q = Bunch(1, gap=.32, seed=4, name="b1")
    bk = [(0, dict(x=-.16, y=1.6, expr="happy", nod=-12, look=(0, .6), aL=(8, 24, 20), aR=(8, 24, 20), ground=False)), (.35, dict(nod=0, look=(0, 0))), (.6, dict(expr="joy", aL=(20, 75, 25), aR=(20, 80, 25))), (1.3, dict(aL=(20, 80, 25), aR=(20, 75, 25))), (1.42, dict(expr="shock", nod=14, look=(0, -.7))), (1.62, dict(aL=(4, 16, 15), aR=(4, 16, 15), nod=6)), (1.72, dict(turn=0)), (1.92, dict(turn=34, look=(.8, .2), nod=-8, expr="shock"))]
    def upd(t):
        z = .20 * ez(t, .38, .85) * (1 - ez(t, 1.18, 1.62)) + bob(t, .008, 2) * (.6 < t < 1.2); k = seg(z, 0, .08)
        act(b, bk, t + .12, lambda _, s: dict(z=z, side=3 * sin(6 * t) * k, lL=(10 * k + 8 * k * sin(9 * t), 24 * k), lR=(4 * k - 8 * k * sin(9 * t), 30 * k))); hang((2 * sin(4 * t), 3 + 3 * sin(3 * t)))
        v = ez(t, .7, 2.6); P = V((1.05 - .52 * v, 1.25, .15 + 1.75 * v + bob(t, .02, 1.4))); p.pose(P, rz=-10, flap=58 + 30 * sin(26 * t), legs=(26 * sin(8 * t), -26 * sin(8 * t)), turn=14, tilt=5 * sin(4 * t)); q.e.location = P + V((0, 0, .40)); C(t)
    return upd


@scene([(.55, "b_giggle3", "b", -7)], [(.05, "s_liftup", -13), (1.75, "s_chick", -14)])
def bl_250():
    """Off the grass for real: fence height and on, running in the air."""
    yard(); b, u, hang = rig(250); p = Pip(1.15); C = fcam(lambda t: (.2, -5.6, 1.35 + .30 * ez(t, .1, 1.6)), lambda t: (.1, 1.6, 2.02 + .32 * ez(t, .1, 1.6)), 40)
    bk = [(0, dict(FLY, y=1.6, expr="shock", nod=12, look=(0, -.7), aL=(20, 60, 20), aR=(20, 60, 20))), (.45, dict(expr="joy", nod=0, look=(0, 0)))]
    def upd(t):
        z = .16 + 1.04 * min(1.08, spring(t, .02, 1.25)) + bob(t, .03, .9); act(b, bk, t + .12, lambda _, s: dict(z=z, x=.10 * sin(2.2 * t), side=6 * sin(3.1 * t), aL=(30, 95 + 30 * sin(12 * t), 25), aR=(30, 95 + 30 * sin(12 * t + 2.4), 25), **kick(t, 40, 2.4)))
        hang((3 * sin(2.6 * t), -6 * sin(2.2 * t + .6))); j = abs(sin(7.5 * t)) * .10 * (t > .5); p.pose((.62, 1.15, .02 + j), rz=24, flap=30 + 60 * abs(sin(15 * t)), nod=-20 - 12 * ez(t, 0, 1), lean=-8); C(t)
    return upd


@scene([(1.12, "m_gasp", "m", -6), (1.50, "b_hehe2", "b", -8)], [(.0, "s_liftup", -17), (1.34, "s_cupclink", -11)])
def bl_500():
    """Past the upper window. Mom looks up from her tea."""
    yard(); b, u, hang = rig(500); m, g = mom_window(); C = fcam((.2, -4.7, 3.2), lambda t: (-.12, 2.4, 3.60 + .35 * ez(t, 0, 1.3)), 32)
    bk = [(0, dict(FLY, expr="joy", nod=-4)), (.95, dict(turn=0, look=(0, 0))), (1.22, dict(turn=-32, look=(-.8, .1), expr="shock")), (1.55, dict(expr="joy")), (1.62, dict(turn=-26)), (2.1, dict(turn=-14))]
    mk = [(0, dict(x=WIN[0], y=HY + .62, z=2.40, rz=6, expr="content", ground=False, nod=8, lean=0)), (.80, dict(expr="happy", look=(.6, 0), nod=4, turn=0)), (1.02, dict(turn=16, look=(.9, .1), nod=0, rz=14)), (1.06, dict(expr="fullshock")), (1.2, dict(lean=4)), (2.3, dict(turn=20, lean=5))]
    def upd(t):
        e = ez(t, -.2, 1.35); z = 1.35 + 1.40 * e + bob(t, .035, .8); act(b, bk, t + .12, lambda _, s: dict(z=z, x=.32 + .06 * sin(2 * t), y=2.0 + .3 * e, side=6 * sin(2.6 * t), aL=(20, 98 + 24 * sin(9 * t) * (t < 1.45) + (55 + 22 * sin(20 * t)) * ez(t, 1.45, 1.65), 20), aR=(12, 70 + 18 * sin(8 * t), 35), **kick(t, 28, 1.9)))
        hang((2 * sin(2 * t), 5 + 4 * sin(2 * t + .7))); act(m, mk, t + .12); k = 1 - ez(t, .62, .86); f = ez(t, 1.24, 1.36)
        g.location = V((WIN[0] + .10, HY + .20, 3.05 - .06 * f)).lerp(V((WIN[0] + .03, HY + .26, 3.36)), k); g.rotation_euler = (rad(26 * k), rad(4 * sin(30 * t) * (1.36 < t < 1.6)), 0); H.reach(m, "R", V(g.location) + V((.03, .08, .05))); C(t)
    return upd


@scene([(.05, "b_scream4", "b", -4), (1.30, "b_grr", "b", -7), (2.12, "b_scream3", "b", -5)], [(.0, "s_airwhoom", -8), (1.12, "s_flap", -9), (1.32, "s_roofcreak", -6), (1.98, "s_roofpop", -3), (2.05, "s_airwhoom", -9)])
def bl_1000():
    """Shoots past the roof, grabs the chimney with both hands... and the whole roof comes along."""
    yard(); b, u, hang = rig(1000, gap=.5); r = bpy.data.objects["roof"]; R0_ = V((0, HY - .38, EAVE)); ch = V((.25, 1.15, 2.05)); T0 = R0_ + ch
    def rise(t): return 0 if t < 1.98 else .85 * spring(t, 1.98, .55) + .55 * max(0, t - 2.2) ** 1.4
    C = fcam(lambda t: (.7, -6.6, 3.4 + 1.0 * ez(t, .1, 1.0)), lambda t: (.12, 3.0 + 1.4 * ez(t, .2, 1.1), 4.9 + 2.35 * ez(t, .05, 1.05) + .55 * ez(t, 2.1, 3.3)), 46)
    def upd(t):
        s = .012 * (seg(t, 1.25, 1.95) ** 2) * (t < 1.98); z = rise(t); r.location = R0_ + V((s * sin(80 * t), 0, abs(s * sin(67 * t)) + z)); a = min(1, z); r.rotation_euler = (rad(2.5 * a + 1.0 * a * sin(3 * t)), rad(5 * a + 2 * a * sin(4.2 * (t - 2))), 0); bpy.context.view_layer.update(); T = r.matrix_world @ ch
        e = ez(t, 0, 1.02); q = ez(t, .45, 1.10); tug = .05 * abs(sin(11 * t)) * (1.25 < t < 1.98) + .06 * ez(t, 1.2, 1.35); P0 = V((.30, 1.6, 2.5)); P = V((P0.x + (T.x - P0.x) * q, P0.y + (T.y + .02 - P0.y) * q, P0.z + (T.z - .27 - P0.z) * e + .55 * sin(math.pi * e) * (e < 1))); P.z += tug
        k = ez(t, .85, 1.12); W = 7 if t > 1.2 else 4; fl = dict(lL=(-20 + 26 * sin(W * t * 1.4), 52, 48 * k), lR=(-14 - 26 * sin(W * t * 1.4), 60, 58 * k)); ex = "shock" if t < 1.2 else "pain" if t < 1.98 else "fullshock"
        act(b, [(0, dict(FLY, expr="shock"))], t + .12, lambda _, st: dict(x=P.x, y=P.y, z=P.z, lean=14 * k, nod=(-4 if t > 1.98 else 10) * k, expr=ex, look=(0, -.6 if 2.15 < t < 2.9 else 0), turn=8 * sin(18 * t) * (1.3 < t < 1.98), aL=(30, 120 + 20 * sin(20 * t), 20), aR=(30, 120 - 20 * sin(20 * t), 20), **fl))
        if k > .02:
            for sd, sx in (("L", -1), ("R", 1)):
                A = (b.arm[sd].rotation_euler.to_quaternion(), b.elbow[sd].rotation_euler.to_quaternion()); H.reach(b, sd, T + V((sx * .25, -.06, -.02)), guess=(20, 5, 20))
                if k < 1: b.arm[sd].rotation_euler = A[0].slerp(b.arm[sd].rotation_euler.to_quaternion(), k).to_euler(); b.elbow[sd].rotation_euler = A[1].slerp(b.elbow[sd].rotation_euler.to_quaternion(), k).to_euler()
        hang((-5 * (1 - q) - 3 + 2 * sin(3 * t), 3 + 3 * sin(2.4 * t))); C(t, .012 * math.exp(-7 * (t - 1.98)) * (t > 1.98))
    return upd


SKY = 38.0


@scene([(.05, "b_king", "b", -4), (1.42, "b_uhoh2", "b", -5)], [(.78, "s_chick", -11), (1.18, "s_balpop", -2), (1.78, "s_balchain", -3), (2.42, "s_chick2", -11)])
def bl_sky():
    """High in the sky, proud. Pip's beak meets one balloon."""
    yard(); b, u, hang = rig(1000, gap=.5); r = bpy.data.objects["roof"]; p = Pip(1.15); q1 = Bunch(1, gap=.32, seed=4, name="b1"); r.location = (0, HY - .38, SKY); r.rotation_euler = (rad(3), rad(5), 0); ch = V((.25, 1.15, 2.05))
    for o in list(bpy.data.objects):
        if o.name.startswith(("ground", "gr", "fc", "fr", "w0", "w1", "w2", "w3", "wc", "ws", "wb", "wf", "wt", "dr", "dp", "dt", "dk", "st", "lg", "lt", "bu")) and not o.name.startswith(("bunch", "buddy")) and o.parent is not r: o.hide_render = True
    C = fcam((1.1, -4.2, SKY + 1.75), (.62, 4.4, SKY + 3.85), 43); bpy.context.view_layer.update(); T0 = r.matrix_world @ ch
    # the balloon Pip touches: the lowest right one near the front
    c0 = max(range(len(u.p)), key=lambda i: u.p[i][0] * 1.0 - u.p[i][1] * .55 - u.p[i][2] * 1.05); H0 = [V(o.location) for o in u.o]; S0 = [o.scale.x for o in u.o]; Q0 = [o.rotation_euler.copy() for o in u.o]; R = random.Random(9); D = [(u.o[c0].location - o.location).length for o in u.o]; mx = max(D); TP = [1.18 if i == c0 else 1.78 + .72 * (d / mx) ** .8 + R.uniform(-.03, .03) for i, d in enumerate(D)]; vel = [V((R.gauss(0, .9), R.gauss(0, .9), R.uniform(-.3, 1.6))) for _ in D]; G_ = V((0, 0, -9.8)); st = bpy.data.objects["bnstr"]
    def upd(t):
        fall = max(0, t - 2.52); dz = -4.9 * fall ** 2 * 1.25; r.location = (0, HY - .38, SKY + bob(t, .05, .6) + dz); r.rotation_euler = (rad(3 + sin(2 * t)), rad(5 + 2 * sin(1.7 * t)), 0); bpy.context.view_layer.update(); T = r.matrix_world @ ch
        look = (0, 0) if t < .75 else (.8, .3) if t < 1.55 else (0, .9) if t < 2.2 else (0, 0); ex = "joy" if t < .9 else "happy" if t < 1.18 else "shock" if t < 1.75 else "fullshock"; tn = 30 * ez(t, .70, .95) * (1 - ez(t, 1.6, 1.8)); nd = -22 * ez(t, 1.62, 1.85) * (1 - ez(t, 2.2, 2.35)); w = ez(t, .1, .3) * (1 - ez(t, 1.2, 1.35))
        act(b, [(0, dict(FLY))], t + .12, lambda _, s: dict(x=T.x, y=T.y + .02, z=T.z - .27, lean=8, expr=ex, look=look, turn=tn, nod=nd, lL=(-20 + 10 * sin(5 * t), 52, 48), lR=(-14 - 10 * sin(5 * t), 60, 58), aR=(-25, 45, 95), aL=(-25, 45, 95)))
        for sd, sx in (("L", -1), ("R", 1)):
            A = (b.arm[sd].rotation_euler.to_quaternion(), b.elbow[sd].rotation_euler.to_quaternion()); H.reach(b, sd, T + V((sx * .25, -.06, -.02)), guess=(20, 5, 20))
            if w > 0: b.arm[sd].rotation_euler = b.arm[sd].rotation_euler.to_quaternion().slerp(A[0], w).to_euler(); b.elbow[sd].rotation_euler = b.elbow[sd].rotation_euler.to_quaternion().slerp(A[1], w).to_euler()
        hang((-3, 3 + 1.5 * sin(1.7 * t))); bpy.context.view_layer.update(); M = u.in_.matrix_world; B0 = M @ H0[c0]
        for i, o in enumerate(u.o):
            a = t - TP[i]
            if a < 0: o.location = H0[i]; o.scale = (S0[i],) * 3; o.rotation_euler = Q0[i]
            else:   # a torn scrap of rubber flies off and falls
                f = min(1, a / .05); o.location = H0[i] + vel[i] * min(a, .22) * 1.3 + G_ * .5 * a * a * .55; o.scale = (S0[i] * .22, S0[i] * .03, S0[i] * .34); o.rotation_euler = (9 * a + i, 7 * a + 2 * i, 5 * a)
        sk = ez(t, 1.95, 2.5); st.scale = (1 - .93 * sk, 1 - .93 * sk, max(.02, 1 - .8 * sk))
        v = ez(t, .15, 1.16); own = 2.44; E = B0 + V((.02, -R0 * .55, -R0 * 1.15)); S1 = E + V((1.5, -.3, -.9)); Pp = S1.lerp(E, v) + V((0, 0, bob(t, .03, 1.3) * (1 - v))); hd = V((0, 0, .15 + .10 + .065)) * 1.15; Lp = Pp - hd + V((.13, 0, 0)); fz = max(0, t - own); Lp.z += dz * 0 - 4.9 * 1.25 * fz ** 2
        p.pose(Lp, rz=-62 * (1 - ez(t, 1.22, 1.38)), flap=(60 + 34 * sin(24 * t)) if t < 1.18 or t > own else 12, nod=-6, legs=(20 * sin(8 * t), -20 * sin(8 * t)) if t < 1.18 or t > own else (0, 0)); q1.e.location = Lp + V((0, .02, .42)); o1 = q1.o[0]; a = t - own; o1.scale = (R0,) * 3 if a < 0 else (R0 * .2, R0 * .03, R0 * .3); bpy.data.objects["b1str"].scale = (1, 1, 1 if a < 0 else .05); C(t)
    return upd


@scene([(.42, "b_wheee2", "b", -5)], [(.0, "s_falldown", -11), (.34, "s_roofland", -2)])
def bl_drop():
    """The roof lands back on the house, then Buddy drops in: the last frame meets the first one."""
    b, u, hang, p, C = hook_set(3); r = bpy.data.objects["roof"]; R0_ = V((0, HY - .38, EAVE)); L = V((0, 0, 0))
    def upd(t):
        a = max(0, .36 - t); s = max(0, t - .36); r.location = R0_ + V((0, 0, 10 * a + 4.9 * a * a + .07 * abs(sin(17 * s)) * math.exp(-9 * s) * (s > 0))); r.rotation_euler = (rad(8 * a), rad(10 * a), 0); d = max(0, 1.12 - t); z = .58 + 5.2 * d + 3.0 * d * d
        act(b, [(0, dict(FLY, y=1.6, expr="fullshock"))], t + .12, lambda _, st: dict(z=z, side=6 * sin(6 * t), aL=(30, 135 + 20 * sin(19 * t), 15), aR=(30, 135 - 20 * sin(19 * t), 15), x=.04 * sin(5 * t), **kick(t + 1.9, 30, 3))); hang((6 * sin(8 * t), 8 * sin(7 * t))); on_shoe(b, p, t, 7 * t + 1); C(t, .03 * math.exp(-8 * s) * (s > 0))
    return upd


focus("bl_hook", (0, 1.5, 1.6)); focus("bl_drop", (0, 1.5, 1.6)); focus("bl_50", (0, 1.5, 1)); focus("bl_250", (0, 1.5, 2)); focus("bl_500", (.3, 2.3, 3.4)); focus("bl_1000", (0, 3.6, 6)); focus("bl_sky", (.25, 4.6, SKY + 3))

"""Shared cast, sets, props and motion helpers for Boxhead Buddy's "Mom vs Dad" day Shorts (#06-#12).
Our own characters and props (kit.py). A scene builder returns upd(t); see channels/boxhead-buddy/family/."""
import math
import random

import bpy
from mathutils import Vector

from tools.skit3d import kit as K, sets as Z, sets2 as S2, sets3 as S3, shot as H
from tools.skit3d.kit import mat, block, sphere, cyl, torus, blob, empty, rad, track

G = 9.81
AUD = None      # set by the runner: folder with the voice clips
EV = []         # voice events of the current shot
WHO = {}        # char name -> voice id


# ---------------------------------------------------------------- cast
def buddy():
    c = K.Char("buddy"); c.v = "b"; return c


def mom():
    c = K.Char("mom", hood=(70, 170, 165), pants=(70, 70, 92), hat="bun", scale=1.28); c.v = "m"; return c


def dad():
    c = K.Char("dad", hood=(70, 110, 190), pants=(60, 62, 72), hat="dad", scale=1.34, stache=(58, 40, 30)); c.v = "d"; return c


def grump():
    c = K.Frog("grump", scarf=False); c.v = "p"; return c


# ---------------------------------------------------------------- motion
REST = dict(aL=(0, 8, 15), aR=(0, 8, 15))
UP = dict(aL=(165, 18, 10), aR=(165, 18, 10))
FWD = dict(aL=(75, 0, 20), aR=(75, 0, 20))
CHEER = dict(aL=(20, 145, 25), aR=(20, 145, 25))
HIPS = dict(aL=(-25, 45, 95), aR=(-25, 45, 95))
SIT = dict(lL=(88, 88), lR=(88, 88), ground=False)


def seat(h, S=1.0):
    """root z that puts the bottom of the thighs on a surface at height h."""
    return h + (0.105 - 0.5) * S


def act(c, keys, t, extra=None):
    return H.apply(c, keys, t, c.v, EV, AUD, extra)


def seg(t, a, b):
    return min(1.0, max(0.0, (t - a) / max(1e-6, b - a)))


def ez(t, a, b):
    return K._ease(seg(t, a, b))


def lerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


def arc(p0, p1, t, t0, tf):
    """Real ballistic flight p0 -> p1, launched at t0, lasting tf."""
    u = min(max(t - t0, 0), tf); return H.ballistic(p0, H.aim(p0, p1, tf), u)


def hop(t, t0, air):
    u = t - t0
    return 0.0 if u <= 0 or u >= air else 0.5 * G * u * (air - u)


def both(c, p, w=0.1, axis=(1, 0, 0), g=(50, 0, 50)):
    """Both hands hold something of half width w at the world point p."""
    a = Vector(axis) * w; p = Vector(p); s = 1 if (H.side_of(c).dot(Vector(axis)) >= 0) else -1
    H.reach(c, "L", p - a * s, guess=g); H.reach(c, "R", p + a * s, guess=g)


def cam(p0, tgt0, lens=30, p1=None, tgt1=None, dur=1.85):
    p1 = p1 or p0; tgt1 = tgt1 or tgt0; p0 = tuple(lerp(tgt0, p0, 1.08)); p1 = tuple(lerp(tgt1, p1, 1.08)); o = K.camera(p0, tgt0, lens)
    def upd(t, shake=0.0):
        u = K._ease(t / dur); s = Vector((math.sin(t * 71), 0, math.sin(t * 93))) * shake
        o.location = lerp(p0, p1, u) + s; K.look_at(o, lerp(tgt0, tgt1, u) + s * 0.5)
    upd.o = o; return upd


def lie(c, x, y, h, rz=0):
    """Lay a character on its back: mover empty; returns pose fields (head towards +y for rz=0)."""
    e = empty(c.name + "_lie", None, (x, y, h + 0.15 * c.S)); e.rotation_euler = (rad(-90), 0, rad(rz)); c.root.parent = e; c.lie = e
    return dict(x=0, y=0, z=-0.75 * c.S, ground=False, idle=0)


def show(o, on):
    H.hide(o, not on)


# ---------------------------------------------------------------- sets
def _trees(pts, seed=60, h=4.5):
    for j, (x, y) in enumerate(pts):
        Z.leafy(x, y, 0, h + (j % 3) * 0.7, seed=seed + j)


def sky():
    """Saturated summer sky with puffy clouds."""
    K.world_sky((50, 130, 235), (120, 190, 250), 1.35); K.sun((48, 0, 32), 4.4, 2.5); C = mat("cloud", (255, 255, 255), 1.0, emit=.75)
    for i, (x, z, r) in enumerate(((-9, 17, 1.9), (6, 20, 2.2), (15, 14, 1.8), (-18, 13, 2.0), (0, 13.5, 1.4))):
        for k in range(4): blob(f"cl{i}{k}", r * (1 - .18 * abs(k - 1.5)), C, loc=(x + (k - 1.5) * r * 1.05, 60, z + .25 * r * (k % 2)), scale=(1.1, .6, .75), noise=.12, seed=i * 5 + k, sub=2)


def outdoor(kind="park", trees=True):
    sky()
    if kind == "park":
        g = S2.mat_grass()
    elif kind == "beach":
        g = S2.mat_noise("sandb", (222, 186, 128), (240, 210, 156), 30, 0.95, 0.4)
    elif kind == "court":
        g = S2.mat_noise("courtm", (196, 104, 74), (206, 114, 82), 40, 0.85, 0.15)
    elif kind == "snow":
        g = K.mat_snow()
    elif kind == "street":
        g = S2.mat_noise("asph2", (96, 98, 106), (112, 114, 120), 40, 0.85, 0.2)
    block("ground", (90, 90, 0.2), g, loc=(0, 10, -0.1), bevel=0)
    if kind == "beach":
        block("sea", (90, 40, 0.05), mat("seab", (40, 150, 200), 0.15), loc=(0, 27, 0.0), bevel=0)
        block("foam", (90, 0.25, 0.06), mat("foamm", (245, 250, 252), 0.6), loc=(0, 7.0, 0.0), bevel=0.02, seg=1)
        for x, c in ((-2.9, (230, 90, 80)), (3.1, (250, 200, 60))):
            cyl(f"um{x}", 0.03, 0.03, 2.2, mat("pole", (240, 240, 240)), None, (x, 5.0, 0), seg=8)
            cyl(f"umt{x}", 1.0, 0.05, 0.45, mat(f"umm{x}", c, 0.7), None, (x, 5.0, 2.0), seg=10, smooth=False)
        return
    if kind == "snow":
        for j, (x, y) in enumerate([(-3.4, 7), (-1.6, 8.5), (.4, 7.4), (2.3, 8.4), (4.2, 7.2)]): Z.pine(x, y, 0, 4.6 + (j % 3) * .8, seed=60 + j, snow=True)
    elif trees:
        _trees([(-3.4, 7), (-1.2, 8.5), (1.3, 7.6), (3.4, 8.2), (5.4, 9.5), (-5.6, 9)])
    if kind in ("park", "court", "snow"):
        W = mat("fencew", (246, 244, 236), 0.6)
        for i in range(-13, 14):
            block(f"pk{i}", (0.14, 0.05, 0.85), W, loc=(i * 0.3, 4.6, 0.43), bevel=0.02, seg=1)
        for z in (0.25, 0.65):
            block(f"pr{z}", (8.2, 0.04, 0.08), W, loc=(0, 4.65, z), bevel=0, seg=1)
    if kind == "snow":
        for i in range(9):
            blob(f"sb{i}", 0.5, bpy.data.materials["snow"], loc=(-3.6 + i * 0.95, 4.2, 0), scale=(1.3, 0.8, 0.5), noise=0.2, seed=i, sub=2)


def house(x=0, y=4.0, col=(240, 214, 170)):
    block("hs", (7, 0.3, 4.2), mat("hsm", col, 0.9), loc=(x, y, 2.1), bevel=0)
    block("hsd", (1.0, 0.1, 2.1), mat("hsdm", (200, 70, 60), 0.5), loc=(x + 1.5, y - 0.18, 1.05), bevel=0.03)
    sphere("hsk", 0.04, mat("gold", (230, 190, 70), 0.2, metal=0.8), None, (x + 1.15, y - 0.27, 1.05), sub=2)
    block("hswf", (1.5, 0.08, 1.3), mat("white", (248, 248, 246), 0.5), loc=(x - 0.6, y - 0.17, 1.75), bevel=0.02)
    w = block("hsw", (1.3, 0.03, 1.1), mat("hswm", (130, 190, 230), 0.1), loc=(x - 0.6, y - 0.21, 1.75), bevel=0)
    for i in range(7):
        blob(f"hb{i}", 0.4, K.mat_leaf("hbm", (50, 120, 50), (100, 170, 80), 30) if i == 0 else bpy.data.materials["hbm"], loc=(x - 3.2 + i * 0.62, y - 0.5, 0.2), noise=0.3, seed=i, sub=2)
    return w


def _room(wall, floor=(176, 126, 84), y=2.4):
    K.world_flat((215, 208, 200), 0.6)
    block("fl", (14, 14, 0.1), K.mat_wood("flw", floor, 4, (1, 10, 1)), loc=(0, 3, -0.05), bevel=0)
    block("wl", (14, 0.2, 5), mat("wlm", wall, 0.95), loc=(0, y + 0.1, 2.5), bevel=0)
    block("sk", (14, 0.05, 0.14), mat("white", (248, 248, 246), 0.5), loc=(0, y - 0.02, 0.07), bevel=0.01, seg=1)
    K.area((-1.6, -2.4, 2.9), (0, 0.8, 0.9), 280, 2.8, (255, 242, 224)); K.area((2.3, -1.2, 2.3), (0, 0.8, 1.0), 110, 2.0, (225, 235, 255))


def window(x, z=1.75, y=2.36, snow=False, night=False):
    col = (30, 40, 90) if night else ((225, 235, 245) if snow else (165, 215, 250))
    block("wf", (1.3, 0.08, 1.2), mat("white", (248, 248, 246), 0.5), loc=(x, y, z), bevel=0.02)
    block("wg", (1.15, 0.02, 1.05), mat("wgm", col, 0.5, emit=0.5 if night else 1.8), loc=(x, y - 0.04, z), bevel=0)
    block("wm1", (0.04, 0.04, 1.05), mat("white", (248, 248, 246)), loc=(x, y - 0.06, z), bevel=0, seg=1)
    block("wm2", (1.15, 0.04, 0.04), mat("white", (248, 248, 246)), loc=(x, y - 0.06, z), bevel=0, seg=1)
    for s in (-1, 1):
        for k in range(3):
            block(f"wc{s}{k}", (0.1, 0.07, 1.55), mat("curt", (240, 170, 70), 0.9), loc=(x + s * (0.72 + 0.09 * k), y - 0.1 - 0.03 * (k % 2), z - 0.05), bevel=0.03)


def picture(x, z, col=(240, 120, 90), y=2.38):
    block(f"pf{x}", (0.62, 0.04, 0.5), mat("picf", (120, 80, 50), 0.6), loc=(x, y, z), bevel=0.01)
    block(f"pi{x}", (0.52, 0.02, 0.4), mat(f"pic{x}", (200, 230, 240), 0.8), loc=(x, y - 0.03, z), bevel=0)
    blob(f"ps{x}", 0.1, mat(f"pis{x}", col, 0.8), loc=(x, y - 0.04, z), scale=(1, 0.1, 1), noise=0.1, sub=2)


def living(couch=True, snow=False, night=False, cy=1.5):
    """The family's living room (sage wall, coral couch, blue rug)."""
    _room((150, 212, 176)); window(1.15, snow=snow, night=night); picture(-0.75, 2.0)
    cyl("rug", 1.6, 1.6, 0.02, mat("rugb", (70, 120, 180), 0.95), None, (0, 0.5, 0), seg=48)
    cyl("rug2", 1.25, 1.25, 0.024, mat("rugc", (240, 228, 200), 0.95), None, (0, 0.5, 0), seg=48)
    if couch:
        Z.couch(0, cy, 2.4, (226, 120, 100), (250, 200, 80))
    plant(-1.75, 1.9)


COUCH = 0.58


def plant(x, y, h=1.0):
    cyl(f"pp{x}", 0.13, 0.17, 0.3, mat("potm", (236, 236, 230), 0.5), None, (x, y, 0), seg=20)
    M = mat("leafm", (70, 150, 80), 0.6)
    for i in range(7):
        a = i * 0.9
        block(f"pl{x}{i}", (0.09, 0.02, 0.55 * h), M, loc=(x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), 0.3 + 0.3 * h), rot=(rad(-22 * math.sin(a)), rad(22 * math.cos(a)), 0), bevel=0.01)


def bedroom(night=True):
    """Buddy's bedroom (lavender wall, star-blue blanket). Bed: x -1.0..1.0, y -0.7..1.6, top z 0.5."""
    mat("shoe", (250, 200, 90), .9); mat("sole", (250, 200, 90), .9); _room((184, 170, 232)); window(1.35, 1.95, night=night); picture(-0.8, 1.95, (250, 190, 60))
    block("bb", (2.1, 2.5, 0.3), K.mat_wood("bedw", (196, 140, 88), 5), loc=(0, 0.6, 0.18), bevel=0.03)
    block("bh", (2.2, 0.12, 1.15), K.mat_wood("bedw2", (180, 122, 74), 5), loc=(0, 1.88, 0.57), bevel=0.05)
    block("bm", (2.0, 2.35, 0.22), mat("matt", (250, 250, 250), 0.9), loc=(0, 0.6, 0.4), bevel=0.07)
    for s in (-1, 1):
        block(f"bp{s}", (0.8, 0.5, 0.16), mat("pilw", (255, 250, 236), 0.9), loc=(s * 0.48, 1.45, 0.58), rot=(rad(12), 0, 0), bevel=0.07)


BED = 0.5


def blanket(name, w, d, h=0.2, loc=(0, 0, 0)):
    o = block(name, (w, d, h), mat("blank", (76, 120, 205), 0.95), None, loc, bevel=0.09, seg=4)
    block(name + "s", (w + 0.01, 0.16, h + 0.012), mat("blank2", (250, 240, 215), 0.95), o, (0, d / 2 - 0.13, 0), bevel=0.09, seg=4)
    return o


def store():
    """Small grocery aisle: shelves with made-up plain packs on both sides and at the back."""
    _room((190, 226, 246), (232, 226, 214), 4.6)
    rnd = random.Random(3); C = [(230, 80, 70), (250, 190, 60), (90, 170, 220), (120, 190, 90), (200, 120, 210), (245, 140, 60)]
    def shelf(n, x, y, w, rz):
        r = empty(n, None, (x, y, 0)); r.rotation_euler = (0, 0, rad(rz)); W = mat("shelfw", (150, 160, 172), 0.5)
        block(n + "b", (w, 0.05, 2.0), W, r, (0, 0.2, 1.0), bevel=0)
        for k, z in enumerate((0.2, 0.75, 1.3, 1.85)):
            block(f"{n}s{k}", (w, 0.42, 0.04), W, r, (0, 0, z), bevel=0, seg=1)
            if k == 3:
                continue
            i, xx = 0, -w / 2 + 0.12
            while xx < w / 2 - 0.08:
                c = C[(i // 3 + k * 2) % 6]; h = 0.26 + 0.1 * ((i // 3 + k) % 2)
                block(f"{n}p{k}{i}", (0.17, 0.16, h), mat(f"pk{c}", c, 0.5), r, (xx, -0.08, z + 0.02 + h / 2), bevel=0.02, seg=1); xx += 0.2; i += 1
    shelf("sl", -1.75, 1.6, 3.4, 90); shelf("sr", 1.75, 1.6, 3.4, -90); shelf("sbk", 0, 4.2, 3.4, 0)
    K.area((0, 1.8, 3.4), (0, 1.5, 0), 160, 2.5, (240, 246, 255)); K.area((0, 2.2, 3.0), (0, 4.4, 2.2), 180, 2.5)


def cart(name="cart"):
    """Shopping cart, 0.9 m long, front faces +X. Basket floor z 0.55, inside 0.7 x 0.44."""
    r = empty(name); M = mat("cartm", (190, 196, 204), 0.25, metal=0.8); Rd = mat("cartr", (230, 80, 70), 0.5)
    block(name + "f", (0.72, 0.46, 0.02), M, r, (0, 0, 0.5), bevel=0, seg=1)
    for z in (0.62, 0.74, 0.86):
        for s in (-1, 1):
            block(f"{name}a{z}{s}", (0.76, 0.014, 0.014), M, r, (0, s * 0.24, z), bevel=0, seg=1)
            block(f"{name}b{z}{s}", (0.014, 0.48, 0.014), M, r, (s * 0.38, 0, z), bevel=0, seg=1)
    for i in range(8):
        for s in (-1, 1):
            block(f"{name}c{i}{s}", (0.01, 0.01, 0.38), M, r, (-0.36 + i * 0.103, s * 0.24, 0.68), bevel=0, seg=1)
    for i in range(5):
        for s in (-1, 1):
            block(f"{name}d{i}{s}", (0.01, 0.01, 0.38), M, r, (s * 0.38, -0.2 + i * 0.1, 0.68), bevel=0, seg=1)
    block(name + "h", (0.05, 0.5, 0.05), Rd, r, (-0.5, 0, 0.95), bevel=0.02)
    for s in (-1, 1):
        block(f"{name}hh{s}", (0.14, 0.02, 0.02), M, r, (-0.44, s * 0.22, 0.91), bevel=0, seg=1)
        block(f"{name}lg{s}", (0.7, 0.025, 0.025), M, r, (0, s * 0.2, 0.17), bevel=0, seg=1)
        for x in (-0.32, 0.32):
            block(f"{name}l{s}{x}", (0.025, 0.025, 0.36), M, r, (x, s * 0.2, 0.33), bevel=0, seg=1)
            cyl(f"{name}w{s}{x}", 0.07, 0.07, 0.04, mat("tire", (30, 30, 32), 0.7), r, (x, s * 0.2 + 0.02, 0.07), (rad(90), 0, 0), seg=16)
    return r


# ---------------------------------------------------------------- props
def pack(name, col, dims=(0.17, 0.12, 0.26), parent=None):
    o = block(name, dims, mat(f"pk{col}", col, 0.5), parent, bevel=0.02, seg=2)
    block(name + "l", (dims[0] * 0.7, 0.004, dims[2] * 0.35), mat("white", (248, 248, 246), 0.5), o, (0, -dims[1] / 2 - 0.001, 0), bevel=0, seg=1)
    return o


def broccoli(name, parent=None):
    o = cyl(name, 0.03, 0.04, 0.09, mat("brs", (170, 205, 120), 0.6), parent, seg=10)
    for i in range(5):
        blob(f"{name}{i}", 0.05, mat("brt", (60, 140, 60), 0.85), o, (0.04 * math.cos(i * 1.26), 0.04 * math.sin(i * 1.26), 0.11), noise=0.4, seed=i, sub=2)
    return o


def box(name, s=(0.42, 0.34, 0.3)):
    o = block(name, s, mat("card", (196, 146, 92), 0.85), bevel=0.012, seg=2)
    block(name + "t", (s[0] + 0.004, 0.06, s[2] + 0.004), mat("tape", (226, 196, 140), 0.5), o, bevel=0.01, seg=1); return o


def ball(name, r, kind):
    if kind == "basket":
        o = sphere(name, r, mat("bbm", (232, 120, 50), 0.6))
        for rot in ((0, 0, 0), (90, 0, 0), (0, 90, 0)):
            torus(f"{name}{rot}", r, r * 0.04, mat("ink", (40, 34, 40), 0.6), o, rot=tuple(rad(v) for v in rot), seg=32, rseg=5)
    elif kind == "soccer":
        o = sphere(name, r, mat("sbw", (250, 250, 250), 0.4))
        for i, d in enumerate([(0, 0, 1), (0, 0, -1), (0.9, 0, 0.45), (-0.9, 0, -0.45), (0.28, 0.85, 0.45), (0.28, -0.85, 0.45), (-0.72, 0.53, 0.45), (-0.72, -0.53, 0.45), (0.72, 0.53, -0.45), (0.72, -0.53, -0.45)]):
            v = Vector(d).normalized(); p = cyl(f"{name}{i}", r * 0.34, r * 0.34, 0.004, mat("sbb", (60, 80, 170), 0.4), o, v * r * 0.955, seg=5, smooth=False)
            p.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    else:
        o = sphere(name, r, mat("bsw", (250, 248, 240), 0.6)); torus(name + "s", r * 0.98, r * 0.06, mat("bsr", (220, 60, 60), 0.6), o, rot=(rad(60), 0, 0), seg=24, rseg=5)
    return o


def bat(name):
    o = empty(name); W = K.mat_wood("batw", (222, 170, 100), 6)
    cyl(name + "a", 0.02, 0.022, 0.25, W, o, (0, 0, -0.06), seg=12); cyl(name + "b", 0.022, 0.045, 0.45, W, o, (0, 0, 0.19), seg=14); return o


def bike(name="bike"):
    """Kid's bike, front faces +X. Saddle top z 0.52, handlebar at (0.3, +-0.2, 0.78). Returns root, wheels."""
    r = empty(name); F = mat("bikef", (70, 190, 170), 0.3); Bk = mat("tire", (30, 30, 32), 0.7); M = mat("cartm", (190, 196, 204), 0.25, metal=0.8); wh = []
    for x in (-0.36, 0.36):
        w = empty(f"{name}w{x}", r, (x, 0, 0.22)); wh.append(w)
        torus(f"{name}t{x}", 0.19, 0.03, Bk, w, rot=(rad(90), 0, 0), seg=28, rseg=8)
        for k in range(4):
            block(f"{name}sp{x}{k}", (0.36, 0.008, 0.008), M, w, rot=(0, rad(45 * k), 0), bevel=0, seg=1)
    def tube(n, a, b, m=F, q=0.02):
        a, b = Vector(a), Vector(b); o = cyl(f"{name}{n}", q, q, (b - a).length, m, r, a, seg=10); o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    tube("1", (-0.36, 0, 0.22), (-0.12, 0, 0.46)); tube("2", (-0.12, 0, 0.44), (0.26, 0, 0.5)); tube("3", (-0.05, 0, 0.18), (0.26, 0, 0.48)); tube("4", (-0.36, 0, 0.22), (-0.05, 0, 0.18))
    tube("5", (-0.05, 0, 0.18), (-0.12, 0, 0.46)); tube("6", (0.36, 0, 0.22), (0.25, 0, 0.78)); tube("7", (0.25, -0.22, 0.78), (0.25, 0.22, 0.78), M, 0.016)
    block(name + "sd", (0.24, 0.15, 0.05), Bk, r, (-0.14, 0, 0.5), bevel=0.02)
    for s in (-1, 1):
        block(f"{name}g{s}", (0.05, 0.1, 0.05), mat("cartr", (230, 80, 70), 0.5), r, (0.25, s * 0.2, 0.78), bevel=0.015)
    return r, wh


def swing(x, y, H0=2.35, L=1.8, w=2.6):
    """Swing frame across x with a seat that swings in the x direction. Returns the pivot empty."""
    F = mat("swf", (240, 180, 60), 0.4)
    for s in (-1, 1):
        for q in (-1, 1):
            a = Vector((x + q * 0.75, y + s * 0.75, 0)); b = Vector((x, y + s * 0.6, H0)); o = cyl(f"sw{s}{q}", 0.05, 0.05, (b - a).length, F, None, a, seg=12); o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    cyl("swb", 0.05, 0.05, 1.3, F, None, (x, y + 0.65, H0), (rad(90), 0, 0), seg=12)
    pv = empty("swpv", None, (x, y, H0))
    for s in (-1, 1):
        cyl(f"swr{s}", 0.012, 0.012, L, mat("rope", (235, 225, 200), 0.8), pv, (0, s * 0.36, -L), seg=6)
    block("sws", (0.3, 0.76, 0.05), mat("sws", (220, 80, 70), 0.5), pv, (0, 0, -L), bevel=0.015);
    return pv


def seesaw(x, y, h=0.55):
    pv = empty("ssp", None, (x, y, h)); cyl("ssb", 0.28, 0.08, h, mat("swf", (240, 180, 60), 0.4), None, (x, y, 0), seg=20)
    block("ssk", (3.0, 0.3, 0.07), mat("ssm", (90, 180, 200), 0.4), pv, bevel=0.02)
    for s in (-1, 1):
        block(f"ssh{s}", (0.04, 0.3, 0.04), mat("sws", (220, 80, 70), 0.5), pv, (s * 0.85, 0, 0.32), bevel=0.01); block(f"ssv{s}", (0.04, 0.04, 0.3), mat("sws", (220, 80, 70), 0.5), pv, (s * 0.85, 0, 0.17), bevel=0.01)
    return pv


def boat(name="boat"):
    """Little rowing boat, bow +X, seat z 0.35 (root at the water line)."""
    r = empty(name); W = K.mat_wood("boatw", (214, 96, 76), 5, (1, 1, 10)); I = K.mat_wood("boati", (220, 170, 110), 5)
    for s in (-1, 1):
        block(f"{name}s{s}", (2.0, 0.07, 0.42), W, r, (-0.1, s * 0.42, 0.14), rot=(rad(s * -10), 0, 0), bevel=0.02)
        block(f"{name}n{s}", (0.68, 0.07, 0.42), W, r, (1.17, s * 0.22, 0.17), rot=(0, 0, rad(-s * 40)), bevel=0.02)
        block(f"{name}r{s}", (2.0, 0.1, 0.05), I, r, (-0.1, s * 0.46, 0.36), bevel=0.02)
    block(name + "b", (0.07, 0.86, 0.42), W, r, (-1.1, 0, 0.14), bevel=0.02); block(name + "f", (2.2, 0.78, 0.05), I, r, (0, 0, 0.02), bevel=0.01)
    for x in (-0.55, 0.5):
        block(f"{name}t{x}", (0.28, 0.8, 0.05), I, r, (x, 0, 0.3), bevel=0.01)
    return r


def rod(name="rod"):
    o = empty(name); cyl(name + "h", 0.02, 0.018, 0.3, mat("corkm", (190, 140, 90), 0.8), o, (0, 0, -0.1), seg=10); cyl(name + "a", 0.012, 0.005, 1.25, mat("ink", (40, 34, 40), 0.6), o, (0, 0, 0.18), seg=8)
    cyl(name + "l", 0.05, 0.05, 0.04, mat("cartm", (190, 196, 204), 0.25, metal=0.8), o, (0, -0.02, 0.1), (rad(90), 0, 0), seg=14); return o


def line(name, m=None, r=0.004):
    """Thin line that can be re-stretched each frame: returns set(a, b)."""
    o = cyl(name, r, r, 1.0, m or mat("linem", (245, 245, 245), 0.6), None, seg=5)
    def put(a, b):
        a, b = Vector(a), Vector(b); d = b - a; o.location = a; o.scale = (1, 1, max(1e-3, d.length)); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    put.o = o; return put


def fish(name, s=1.0, col=(250, 150, 60)):
    o = empty(name); o.scale = (s, s, s); M = mat(f"fish{col}", col, 0.35)
    blob(name + "b", 0.1, M, o, scale=(1.5, 0.6, 0.9), noise=0.02, sub=3); block(name + "t", (0.1, 0.02, 0.16), M, o, (-0.17, 0, 0), rot=(0, rad(45), 0), bevel=0.008)
    for q in (-1, 1):
        sphere(f"{name}e{q}", 0.022, mat("eye_white", (250, 250, 250), 0.25), o, (0.09, q * 0.045, 0.025), sub=2); sphere(f"{name}p{q}", 0.011, mat("pupil", (25, 25, 30), 0.15), o, (0.1, q * 0.062, 0.025), sub=2)
    return o


def hoop(x, y, h=2.0):
    cyl("hpp", 0.06, 0.06, h + 0.5, mat("cartm", (190, 196, 204), 0.25, metal=0.8), None, (x, y + 0.5, 0), seg=12)
    block("hpb", (1.1, 0.05, 0.75), mat("white", (248, 248, 246), 0.5), loc=(x, y + 0.3, h + 0.3), bevel=0.02); block("hpq", (0.42, 0.01, 0.3), mat("cartr", (230, 80, 70), 0.5), loc=(x, y + 0.27, h + 0.22), bevel=0, seg=1)
    block("hpq2", (0.36, 0.012, 0.24), mat("white", (248, 248, 246), 0.5), loc=(x, y + 0.268, h + 0.22), bevel=0, seg=1)
    torus("hpr", 0.24, 0.018, mat("swo", (240, 110, 40), 0.4), None, (x, y, h), seg=28, rseg=8)
    for i in range(10):
        a = i * 0.628; q = line(f"hpn{i}", r=0.007); q((x + 0.24 * math.cos(a), y + 0.24 * math.sin(a), h), (x + 0.14 * math.cos(a + 0.3), y + 0.14 * math.sin(a + 0.3), h - 0.36))


def goal(x, y, w=2.6, h=1.6):
    W = mat("white", (248, 248, 246), 0.5)
    for s in (-1, 1):
        cyl(f"gl{s}", 0.045, 0.045, h, W, None, (x + s * w / 2, y, 0), seg=12)
    cyl("glt", 0.045, 0.045, w, W, None, (x - w / 2, y, h), (0, rad(90), 0), seg=12)
    for i in range(1, 15):
        block(f"gn{i}", (0.01, 0.01, h), W, loc=(x - w / 2 + i * w / 15, y + 0.5, h / 2), bevel=0, seg=1)
    for i in range(1, 9):
        block(f"gm{i}", (w, 0.01, 0.01), W, loc=(x, y + 0.5, i * h / 9), bevel=0, seg=1)


def cone(name, parent=None):
    """Waffle cone, open end at the origin, tip down."""
    o = empty(name, parent); cyl(name + "c", 0.012, 0.055, 0.17, mat("waf", (222, 164, 90), 0.7), o, (0, 0, -0.17), seg=16); return o


def scoop(name, i=0, r=0.07):
    return blob(name, r, mat(f"ice{i % 4}", [(250, 170, 190), (250, 236, 200), (150, 100, 70), (160, 220, 190)][i % 4], 0.45, sss=0.1), scale=(1, 1, 0.82), noise=0.08, seed=i, sub=2)


def paper(name, mark, col=(220, 50, 50)):
    """A test paper with a big hand-drawn grade (readable face towards -Y)."""
    def paint(d, w, h):
        from tools.skit.draw import F
        for k in range(8):
            d.line((40, 190 + k * 34, w - 40, 190 + k * 34), fill=(170, 180, 200, 255), width=5)
        d.ellipse((w / 2 - 100, 18, w / 2 + 100, 210), fill=(255, 255, 255, 255), outline=col + (255,), width=11); d.text((w / 2, 112), mark, font=F(140), fill=col + (255,), anchor="mm")
    from PIL import Image, ImageDraw
    import numpy as np
    w, h = 384, 512; im = Image.new("RGBA", (w, h), (252, 252, 248, 255)); paint(ImageDraw.Draw(im), w, h)
    img = bpy.data.images.new(name, w, h, alpha=True); img.pixels.foreach_set((np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM), dtype=np.float32) / 255).ravel()); img.update()
    o = empty(name); block(name + "b", (0.3, 0.006, 0.4), mat("white", (248, 248, 246), 0.5), o, bevel=0, seg=1)
    me = bpy.data.meshes.new(name + "f"); me.from_pydata([(-0.15, 0, -0.2), (0.15, 0, -0.2), (0.15, 0, 0.2), (-0.15, 0, 0.2)], [], [(0, 1, 2, 3)]); me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        me.uv_layers[0].data[i].uv = c
    K._obj(name + "f", me, o, (0, -0.005, 0), (0, 0, 0), K.mat_image(name + "m", img, 0.8)); return o


def pad(name):
    """Game controller."""
    o = empty(name); M = mat("padm", (245, 245, 250), 0.35); block(name + "b", (0.2, 0.1, 0.045), M, o, bevel=0.02)
    for s in (-1, 1):
        block(f"{name}g{s}", (0.055, 0.12, 0.05), M, o, (s * 0.085, -0.04, -0.01), bevel=0.022); sphere(f"{name}k{s}", 0.015, mat("ink", (40, 34, 40), 0.6), o, (s * 0.045, -0.01, 0.028), sub=2)
    return o


def crown(parent):
    o = torus("crown", 0.17, 0.02, mat("gold", (240, 195, 60), 0.2, metal=0.8), parent, (0, 0, 0.45), seg=30, rseg=6)
    for i in range(7):
        a = i * 0.8976; cyl(f"cr{i}", 0.045, 0.0, 0.13, mat("gold", (240, 195, 60)), o, (0.17 * math.cos(a), 0.17 * math.sin(a), 0), seg=4, smooth=False)
    return o


def pillar_castle(x, y, big=False):
    """Sand castle: a single bucket tower with a flag, or a huge fortress (top platform z 1.0)."""
    M = S2.mat_noise("castm", (206, 164, 104), (228, 190, 130), 30, 0.95, 0.4); D = mat("castd", (130, 92, 56), 0.95)
    def tower(n, px, py, r, h, top=True):
        cyl(n, r * 1.12, r, h, M, None, (px, py, 0), seg=26)
        for i in range(8):
            a = i * 0.785; block(f"{n}m{i}", (r * 0.4, r * 0.4, r * 0.4), M, loc=(px + r * 0.84 * math.cos(a), py + r * 0.84 * math.sin(a), h + r * 0.15), rot=(0, 0, a), bevel=0.01, seg=1)
    if not big:
        tower("ct", x, y, 0.2, 0.32); return Vector((x, y, 0.32))
    block("cw", (1.7, 0.9, 0.62), M, loc=(x, y, 0.31), bevel=0.03); tower("cc", x, y + 0.1, 0.44, 1.0)
    for i, (dx, dy, h) in enumerate(((-0.85, -0.4, 0.85), (0.85, -0.4, 0.85), (-0.85, 0.45, 1.0), (0.85, 0.45, 1.0))):
        tower(f"c{i}", x + dx, y + dy, 0.24, h); cyl(f"cn{i}", 0.27, 0.0, 0.34, M, None, (x + dx, y + dy, h), seg=20); flag(f"cf{i}", (x + dx, y + dy, h + 0.3))
    block("cdr", (0.3, 0.05, 0.36), D, loc=(x, y - 0.45, 0.18), bevel=0.03)
    for i in range(3):
        block(f"cwn{i}", (0.1, 0.05, 0.15), D, loc=(x + (i - 1) * 0.5, y - 0.45, 0.46), bevel=0.02)
    return Vector((x, y + 0.1, 1.0))


def flag(name, loc, parent=None):
    o = empty(name, parent, loc); cyl(name + "p", 0.008, 0.008, 0.3, mat("white", (248, 248, 246), 0.5), o, seg=6); block(name + "f", (0.16, 0.008, 0.1), mat("sws", (220, 80, 70), 0.5), o, (0.085, 0, 0.24), bevel=0, seg=1); return o


def broom(name):
    o = empty(name); cyl(name + "h", 0.015, 0.015, 1.1, mat("corkm", (190, 140, 90), 0.8), o, (0, 0, 0.14), seg=8); block(name + "b", (0.34, 0.1, 0.16), mat("brm", (230, 190, 90), 0.9), o, (0, 0, 0.08), bevel=0.02); return o


def ring(name, r=0.36):
    o = torus(name, r, 0.12, mat("ringm", (250, 120, 130), 0.3), None, seg=36, rseg=12)
    for i in range(6):
        a = i * 1.047; sphere(f"{name}{i}", 0.05, mat("white", (248, 248, 246), 0.5), o, (r * math.cos(a), r * math.sin(a), 0.085), scale=(1, 1, 0.6), sub=2)
    return o


class Water:
    """Sunny water surface with moving waves (centre at y0)."""
    def __init__(self, w=26, d=26, n=70, y0=8, amp=0.04, col=(50, 160, 210)):
        self.amp = amp; self.y0 = y0; self.o = S2.grid("water", w, d, n, n, lambda x, y: 0, mat("wat", col, 0.12, spec=0.8), (0, y0, 0)); self.v = [v.co.copy() for v in self.o.data.vertices]; self.rip = None

    def h(self, x, y, t):
        z = self.amp * (math.sin(2.1 * x + 2.2 * t) + 0.7 * math.sin(1.7 * y - 2.6 * t + x) + 0.4 * math.sin(4.3 * x + 3.1 * y + 3 * t))
        if self.rip and t > self.rip[2]:   # ring wave from a splash
            u = t - self.rip[2]; r = math.hypot(x - self.rip[0], y - self.rip[1]); z += self.rip[3] * math.exp(-1.2 * u) * math.exp(-((r - 2.4 * u) / 0.35) ** 2)
        return z

    def update(self, t):
        for v, c in zip(self.o.data.vertices, self.v):
            v.co.z = self.h(c.x, c.y + self.y0, t)
        self.o.data.update()


def side_of(c):
    a = c.root.matrix_world.to_euler().z; return Vector((math.cos(a), math.sin(a), 0))


H.side_of = side_of

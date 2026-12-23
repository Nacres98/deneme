"""3D sets and props for Boxhead Buddy (built in code: our own models, no downloaded assets)."""
import math
import random

import bpy
from mathutils import Vector

from tools.skit3d import kit as K
from tools.skit3d.kit import rad, block, sphere, cyl, torus, blob, mat, empty


# ---------------------------------------------------------------- trees
def pine(x, y, z=0.0, h=6.0, seed=0, snow=True, parent=None):
    rnd = random.Random(seed)
    G = mat(f"pine{seed % 3}", [(34, 84, 50), (28, 74, 44), (40, 96, 56)][seed % 3], 0.8)
    Sn = K.mat_snow("pine_snow") if snow and "pine_snow" not in bpy.data.materials else bpy.data.materials.get("pine_snow")
    root = empty(f"pine{seed}", parent, (x, y, z))
    cyl(f"ptr{seed}", 0.08 * h / 6, 0.05 * h / 6, h * 0.3, mat("bark", (90, 60, 40), 0.9), root, (0, 0, 0), seg=10)
    n = 6
    for i in range(n):
        u = i / n; r = h * 0.26 * (1 - u * 0.8); zz = h * (0.12 + u * 0.72)
        c = cyl(f"pt{seed}_{i}", r, 0.0, h * 0.30 * (1 - u * 0.35), G, root, (0, 0, zz), (0, 0, rnd.uniform(0, 6.3)), seg=14)
        me = c.data
        for v in me.vertices:   # ragged branch tips
            if v.co.z < 0.01 and (v.co.x or v.co.y):
                k = rnd.uniform(0.8, 1.2); v.co.x *= k; v.co.y *= k; v.co.z -= rnd.uniform(0, 0.12) * h / 6
        if snow and Sn:
            cyl(f"ps{seed}_{i}", r * 0.55, 0.0, h * 0.13 * (1 - u * 0.3), Sn, root, (0, 0, zz + h * 0.15 * (1 - u * 0.35)), seg=12)
    return root


def leafy(x, y, z=0.0, h=5.0, seed=0, cols=((70, 110, 40), (140, 160, 60)), apples=False, parent=None):
    """Deciduous tree: trunk, a few branches, lumpy leaf clumps (and optional red fruit like a garden apple tree)."""
    rnd = random.Random(seed)
    root = empty(f"tree{seed}", parent, (x, y, z))
    B = mat("bark", (90, 60, 40), 0.9); L = K.mat_leaf(f"leaf{seed}", cols[0], cols[1])
    cyl(f"tr{seed}", 0.12 * h / 5, 0.07 * h / 5, h * 0.55, B, root, (0, 0, 0), seg=12)
    for i in range(26):   # many smaller, ragged leaf clumps
        a = rnd.uniform(0, 6.28); rr = rnd.uniform(0.15, 1.0) * h * 0.24; zz = h * rnd.uniform(0.48, 0.96)
        blob(f"lf{seed}_{i}", h * rnd.uniform(0.07, 0.12), L, root, (math.cos(a) * rr, math.sin(a) * rr, zz), (1, 1, 0.8), 0.6, seed * 31 + i, 3)
    for i in range(4):
        a = rnd.uniform(0, 6.28)
        cyl(f"br{seed}_{i}", 0.04 * h / 5, 0.015, h * 0.35, B, root, (0, 0, h * 0.42), (rad(rnd.uniform(30, 55)) * math.cos(a), rad(rnd.uniform(30, 55)) * math.sin(a), 0), seg=8)
    if apples:
        R = mat("apple", (200, 40, 40), 0.35)
        for i in range(14):
            a = rnd.uniform(0, 6.28); rr = h * rnd.uniform(0.15, 0.3)
            sphere(f"ap{seed}_{i}", 0.05, R, root, (math.cos(a) * rr, math.sin(a) * rr, h * rnd.uniform(0.55, 0.85)), sub=2)
    return root


# ---------------------------------------------------------------- backyard
def backyard():
    K.world_sky((40, 110, 225), (165, 205, 245), 1.1)
    K.sun((52, 0, 28), 4.0, 2.5)
    K.block("ground", (80, 80, 0.2), K.mat_snowgrass(snow=0.6), loc=(0, 10, -0.1), bevel=0)
    W = K.mat_wood("fence", (168, 116, 72), 6, (1, 1, 14)); Wd = K.mat_wood("fence_d", (140, 92, 56), 6, (14, 1, 1))
    fy = 4.2
    for i in range(-12, 13):   # vertical boards, lattice on top, rails
        block(f"bd{i}", (0.52, 0.05, 1.55), W, loc=(i * 0.54, fy, 0.78), bevel=0.01, seg=1)
    for zz in (0.25, 1.45):
        block(f"rail{zz}", (13.5, 0.07, 0.10), Wd, loc=(0, fy - 0.05, zz), bevel=0.01, seg=1)
    for i in range(-12, 13, 3):
        block(f"post{i}", (0.12, 0.12, 2.1), Wd, loc=(i * 0.54, fy - 0.07, 1.05), bevel=0.015, seg=1)
    block("latframe", (13.5, 0.06, 0.06), Wd, loc=(0, fy, 2.08), bevel=0.01, seg=1)
    block("latframe2", (13.5, 0.06, 0.06), Wd, loc=(0, fy, 1.6), bevel=0.01, seg=1)
    for i in range(-46, 47):   # diagonal lattice slats
        for sgn in (-1, 1):
            block(f"lat{i}{sgn}", (0.025, 0.03, 0.62), Wd, loc=(i * 0.15, fy + 0.01, 1.84), rot=(0, rad(45 * sgn), 0), bevel=0, seg=1)
    Hg = K.mat_leaf("hedge", (30, 70, 30), (60, 110, 45), 30); Sn = K.mat_snow()
    for i in range(-14, 15):
        blob(f"hedge{i}", 0.55, Hg, loc=(i * 0.5, fy - 0.45, 0.35), scale=(1, 0.8, 0.9), noise=0.3, seed=i + 40)
        if i % 2 == 0:
            blob(f"hsn{i}", 0.35, Sn, loc=(i * 0.5 + 0.1, fy - 0.5, 0.72), scale=(1.2, 0.9, 0.35), noise=0.25, seed=i + 90)
    for j, (x, y) in enumerate([(-6, 12), (-3, 14), (0, 16), (3, 13), (6, 15), (9, 12), (-9, 14), (-1, 22), (5, 22), (-6, 20)]):
        leafy(x, y, 0, 9 + (j % 3) * 2, seed=100 + j, cols=[((60, 100, 40), (120, 150, 60)), ((90, 110, 40), (170, 170, 70)), ((50, 90, 50), (100, 140, 70))][j % 3])
    for j, (x, y) in enumerate([(-11, 10), (-4, 9), (2, 10), (7, 9), (11, 11), (-8, 8)]):
        pine(x, y, 0, 8 + j % 3, seed=200 + j, snow=False)
    leafy(-3.3, 2.6, 0, 4.2, seed=7, apples=True, cols=((70, 120, 40), (150, 180, 70)))
    leafy(3.6, 3.0, 0, 4.6, seed=8, cols=((80, 130, 50), (170, 190, 80)))
    for j, (x, y, s) in enumerate([(-2.0, 3.2, 1.0), (1.4, 3.4, 1.3), (-4.6, 3.3, 0.9), (4.4, 3.5, 1.1)]):   # snow piles by the fence
        blob(f"pile{j}", 0.6 * s, Sn, loc=(x, y, 0.0), scale=(1.4, 0.9, 0.55), noise=0.2, seed=300 + j)


# ---------------------------------------------------------------- snowy hill
SLOPE = math.radians(17)


def hill_z(y):
    return max(0.0, y) * math.tan(SLOPE)


def snowhill():
    K.world_sky((40, 110, 225), (175, 210, 245), 1.1)
    K.sun((45, 0, -40), 4.0, 2.5)
    Sn = K.mat_snow()
    me = bpy.data.meshes.new("hill"); verts, faces = [], []
    nx, ny = 60, 120; rnd = random.Random(3)
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -30 + 60 * i / nx; y = -20 + 140 * j / ny
            z = hill_z(y) + 0.15 * math.sin(x * 0.7 + y * 0.3) + 0.08 * math.sin(x * 1.9) * math.sin(y * 1.3) + 0.04 * abs(x) ** 1.2
            verts.append((x, y, z))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me.from_pydata(verts, [], faces)
    o = K._obj("hill", me, None, (0, 0, 0), (0, 0, 0), Sn, smooth=True)
    rnd = random.Random(5)
    for j in range(46):
        side = -1 if j % 2 else 1; x = side * rnd.uniform(4.2, 16); y = rnd.uniform(-6, 80)
        if j % 4 == 0:
            leafy(x, y, hill_z(y) - 0.1, rnd.uniform(10, 16), seed=400 + j, cols=[((120, 120, 50), (200, 170, 70)), ((70, 110, 50), (140, 160, 70))][j % 2])
        else:
            pine(x, y, hill_z(y) - 0.1, rnd.uniform(6, 12), seed=500 + j)
    for j in range(6):   # far mountains
        cyl(f"mtn{j}", 40, 4, 30 + j * 4, mat("mtn", (190, 205, 230), 0.9), None, (-60 + j * 25, 170, hill_z(80) - 5), seg=7)


# ---------------------------------------------------------------- living room with the Christmas tree
def xmas_tree(x, y, h=2.3):
    root = pine(x, y, 0, h, seed=9, snow=False)
    rnd = random.Random(12)
    cols = [(200, 30, 40), (40, 90, 200), (230, 180, 40), (220, 220, 230), (160, 60, 170)]
    for i in range(36):   # ornaments on the outside of the tiers
        u = rnd.uniform(0.1, 0.85); zz = h * (0.15 + u * 0.75); r = h * 0.25 * (1 - u * 0.85) * 0.95; a = rnd.uniform(0, 6.28)
        c = cols[i % 5]
        sphere(f"orn{i}", 0.045, mat(f"orn{i % 5}", c, 0.15, metal=0.6), root, (math.cos(a) * r, math.sin(a) * r, zz - 0.05), sub=2)
    for i in range(60):   # small warm lights
        u = rnd.uniform(0.05, 0.9); zz = h * (0.15 + u * 0.75); r = h * 0.26 * (1 - u * 0.85); a = rnd.uniform(0, 6.28)
        sphere(f"lt{i}", 0.018, mat(f"bulb{i % 3}", [(255, 210, 120), (255, 120, 100), (140, 200, 255)][i % 3], 0.3, emit=12), root,
               (math.cos(a) * r, math.sin(a) * r, zz - 0.07), sub=1)
    for i in range(5):   # tinsel garland spiral
        torus(f"tin{i}", h * 0.25 * (1 - (0.15 + i * 0.17) * 0.85), 0.012, mat("tinsel", (230, 190, 70), 0.25, metal=0.8), root,
              (0, 0, h * (0.2 + i * 0.14)), (rad(8), rad(-6), 0), seg=40, rseg=6)
    me = bpy.data.meshes.new("star"); vs = [(0, 0, 0)]
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5; rr = 0.14 if k % 2 == 0 else 0.06
        vs.append((rr * math.cos(a), 0, rr * math.sin(a)))
    fs = [(0, 1 + k, 1 + (k + 1) % 10) for k in range(10)]
    me.from_pydata(vs, [], fs)
    st = K._obj("star", me, root, (0, -0.01, h + 0.06), (0, 0, 0), mat("star", (255, 210, 60), 0.3, emit=4))
    sol = st.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.04
    K.point((x, y - 0.5, h * 0.6), 40, (255, 190, 120), 0.3)
    return root


def gift(name, x, y, w=0.4, d=0.4, h=0.32, col=(60, 140, 220), rib=(210, 40, 50), rz=0.0, parent=None):
    root = empty(name, parent, (x, y, 0)); root.rotation_euler = (0, 0, rad(rz))
    C = mat(f"gift_{col}", col, 0.45); R = mat(f"rib_{rib}", rib, 0.3)
    block(f"{name}_box", (w, d, h), C, root, (0, 0, h / 2), bevel=0.012, seg=2)
    block(f"{name}_r1", (0.06, d + 0.005, h + 0.004), R, root, (0, 0, h / 2), bevel=0.003, seg=1)
    block(f"{name}_r2", (w + 0.005, 0.06, h + 0.004), R, root, (0, 0, h / 2), bevel=0.003, seg=1)
    lid = empty(f"{name}_lid", root, (0, 0, h))
    block(f"{name}_lidb", (w + 0.03, d + 0.03, 0.07), C, lid, (0, 0, 0.03), bevel=0.012, seg=2)
    block(f"{name}_lr1", (0.065, d + 0.035, 0.074), R, lid, (0, 0, 0.03), bevel=0.003, seg=1)
    block(f"{name}_lr2", (w + 0.035, 0.065, 0.074), R, lid, (0, 0, 0.03), bevel=0.003, seg=1)
    for sx in (-1, 1):
        torus(f"{name}_bow{sx}", 0.05, 0.018, R, lid, (sx * 0.05, 0, 0.1), (rad(90), rad(sx * 30), 0), seg=20, rseg=8)
    return root, lid


def living_room():
    K.world_flat((40, 40, 60), 0.25)
    F = K.mat_wood("floor", (150, 96, 58), 3, (1, 10, 1))
    block("floor", (14, 14, 0.1), F, loc=(0, 3, -0.05), bevel=0)
    for i in range(-14, 15):   # plank seams
        block(f"seam{i}", (0.008, 14, 0.002), mat("seam", (70, 45, 30), 0.8), loc=(i * 0.24, 3, 0.001), bevel=0)
    Wl = mat("wall", (226, 200, 168), 0.9); Wl2 = mat("wall2", (214, 186, 152), 0.9)
    block("wall", (14, 0.2, 4), Wl, loc=(0, 3.0, 2), bevel=0)
    for i in range(-14, 15):
        block(f"stripe{i}", (0.22, 0.01, 4), Wl2, loc=(i * 0.5, 2.89, 2), bevel=0)
    block("skirting", (14, 0.05, 0.14), mat("skirt", (250, 246, 236), 0.5), loc=(0, 2.88, 0.07), bevel=0.01)
    # window with a snowy night outside
    block("winframe", (1.9, 0.12, 1.7), mat("frame", (245, 242, 235), 0.4), loc=(1.35, 2.88, 1.75), bevel=0.02)
    block("night", (1.7, 0.02, 1.5), mat("night", (20, 40, 90), 0.5, emit=1.3), loc=(1.35, 2.81, 1.75), bevel=0)
    rnd = random.Random(4)
    for i in range(40):
        sphere(f"wfl{i}", 0.012, mat("flake", (255, 255, 255), 0.5, emit=2), None, (1.35 + rnd.uniform(-0.8, 0.8), 2.79, 1.75 + rnd.uniform(-0.7, 0.7)), sub=1)
    block("wmul1", (0.05, 0.06, 1.5), mat("frame", (245, 242, 235)), loc=(1.35, 2.79, 1.75), bevel=0.005)
    block("wmul2", (1.7, 0.06, 0.05), mat("frame", (245, 242, 235)), loc=(1.35, 2.79, 1.75), bevel=0.005)
    Cu = mat("curtain", (170, 24, 36), 0.85)
    for sx in (-1, 1):
        for k in range(5):
            block(f"cur{sx}{k}", (0.09, 0.08, 2.2), Cu, loc=(1.35 + sx * (1.0 + k * 0.08), 2.72 - (k % 2) * 0.05, 1.6), bevel=0.04)
    block("rod", (2.9, 0.04, 0.04), mat("rodm", (120, 90, 60), 0.4, metal=0.5), loc=(1.35, 2.72, 2.72), bevel=0.01)
    # garland with lights on the wall top
    G = mat("garl", (30, 90, 50), 0.8)
    for i in range(60):
        x = -3.5 + i * 0.12; z = 3.15 - 0.18 * math.sin(i * 0.26) ** 2
        blob(f"gl{i}", 0.07, G, loc=(x, 2.82, z), noise=0.4, seed=i, sub=1)
        if i % 3 == 0:
            sphere(f"gb{i}", 0.025, mat(f"bulb{i % 3}", [(255, 210, 120), (255, 120, 100), (140, 200, 255)][i % 3], 0.3, emit=12), None, (x, 2.76, z - 0.06), sub=1)
    # stocking
    S = mat("stock", (200, 30, 40), 0.8)
    block("stk", (0.16, 0.05, 0.36), S, loc=(-1.8, 2.85, 1.6), bevel=0.04)
    block("stkf", (0.22, 0.05, 0.12), S, loc=(-1.75, 2.85, 1.44), bevel=0.04)
    block("stkt", (0.2, 0.06, 0.08), mat("fur", (250, 250, 250), 0.9), loc=(-1.8, 2.84, 1.8), bevel=0.03)
    cyl("rug", 1.5, 1.5, 0.015, mat("rug", (170, 40, 46), 0.95), None, (-0.3, 1.7, 0), seg=48)
    torus("rugtrim", 1.25, 0.012, mat("rugt", (240, 220, 200), 0.9), None, (-0.3, 1.7, 0.012), seg=64, rseg=6)
    xmas_tree(-0.4, 2.1, 2.3)
    gift("g1", -0.95, 1.65, 0.42, 0.4, 0.34, (60, 140, 220), (210, 40, 50), 12)
    gift("g2", 0.15, 1.55, 0.36, 0.36, 0.28, (50, 160, 90), (240, 200, 60), -18)
    gift("g3", -0.45, 1.3, 0.3, 0.3, 0.22, (210, 40, 50), (250, 250, 250), 30)
    gift("g4", 0.45, 1.9, 0.28, 0.28, 0.4, (240, 200, 60), (200, 40, 50), 5)
    K.area((-1.5, -2.5, 3.2), (0, 1.5, 0.8), 260, 3.0, (255, 236, 210))
    K.area((2.5, -1.5, 2.0), (0, 1.5, 0.8), 90, 2.0, (220, 230, 255))


# ---------------------------------------------------------------- couch room (punchline)
def couch_room():
    K.world_flat((200, 205, 215), 0.6)
    block("floorc", (14, 14, 0.1), K.mat_wood("floor2", (150, 110, 80), 3, (1, 10, 1)), loc=(0, 3, -0.05), bevel=0)
    block("rugc", (5, 3.2, 0.02), K.mat_leaf("rugg", (70, 140, 50), (110, 180, 80), 80), loc=(0, 0.3, 0.01), bevel=0.01)
    block("wallc", (14, 0.2, 4), mat("wallc", (196, 196, 200), 0.95), loc=(0, 2.6, 2), bevel=0)
    # window with blinds
    block("bwin", (1.6, 0.06, 1.8), mat("sky_out", (210, 230, 250), 0.5, emit=2.0), loc=(1.6, 2.48, 1.9), bevel=0)
    for i in range(22):
        block(f"slat{i}", (1.62, 0.02, 0.06), mat("slat", (70, 86, 120), 0.5), loc=(1.6, 2.44, 1.05 + i * 0.08), rot=(rad(30), 0, 0), bevel=0.005, seg=1)
    Fb = mat("fabric", (150, 148, 145), 0.95); Fb2 = mat("fabric2", (170, 168, 165), 0.95)
    block("cbase", (2.6, 0.9, 0.42), Fb, loc=(0, 1.7, 0.21), bevel=0.06)
    block("cback", (2.6, 0.25, 0.65), Fb, loc=(0, 2.1, 0.62), bevel=0.08)
    for sx in (-1, 1):
        block(f"carm{sx}", (0.24, 0.95, 0.62), Fb, loc=(sx * 1.36, 1.7, 0.31), bevel=0.08)
        block(f"ccush{sx}", (1.18, 0.75, 0.14), Fb2, loc=(sx * 0.6, 1.62, 0.48), bevel=0.06)
    block("pillow", (0.42, 0.14, 0.38), mat("pill", (60, 140, 80), 0.9), loc=(-1.05, 1.9, 0.72), rot=(rad(-12), 0, rad(10)), bevel=0.07)
    # wreath
    G = mat("garl", (30, 90, 50), 0.8)
    for i in range(24):
        a = i / 24 * 6.28
        blob(f"wr{i}", 0.08, G, loc=(-1.6 + 0.28 * math.cos(a), 2.48, 1.9 + 0.28 * math.sin(a)), noise=0.4, seed=i + 7, sub=1)
        if i % 3 == 0:
            sphere(f"wb{i}", 0.03, mat("orn0", (200, 30, 40), 0.15, metal=0.6), None, (-1.6 + 0.3 * math.cos(a), 2.42, 1.9 + 0.3 * math.sin(a)), sub=2)
    K.sun((50, 0, 20), 2.0, 5)
    K.area((-1.0, -2.0, 2.8), (0, 1.6, 0.8), 220, 3.0)


# ---------------------------------------------------------------- props
def snowball(name, r=0.07):
    return blob(name, r, bpy.data.materials.get("snow") or K.mat_snow(), noise=0.12, seed=hash(name) % 99, sub=2)


def snowman(x, y, rz=0):
    Sn = bpy.data.materials.get("snow") or K.mat_snow()
    root = empty("snowman", None, (x, y, 0)); root.rotation_euler = (0, 0, rad(rz))
    blob("sm1", 0.42, Sn, root, (0, 0, 0.36), (1, 1, 0.88), 0.05, 1)
    blob("sm2", 0.31, Sn, root, (0, 0, 0.92), (1, 1, 0.92), 0.05, 2)
    head = empty("smhead", root, (0, 0, 1.36))
    blob("sm3", 0.23, Sn, head, (0, 0, 0), (1, 1, 1), 0.04, 3)
    Co = mat("coal", (30, 30, 34), 0.4)
    for sx in (-1, 1):
        sphere(f"sme{sx}", 0.035, Co, head, (sx * 0.08, -0.205, 0.06), sub=2)
    for k in range(5):
        u = (k - 2) / 2
        sphere(f"smm{k}", 0.018, Co, head, (u * 0.09, -0.21, -0.07 + abs(u) * 0.03), sub=1)
    for k in range(3):
        sphere(f"smb{k}", 0.03, Co, root, (0, -0.30, 0.82 + k * 0.12), sub=2)
    nose = cyl("carrot", 0.035, 0.0, 0.2, mat("carrotm", (250, 130, 30), 0.5), head, (0, -0.21, 0.0), (rad(90), 0, 0), seg=12)
    R = mat("scarf", (200, 30, 40), 0.9)
    torus("scarf", 0.22, 0.05, R, root, (0, 0, 1.15), (0, 0, 0), seg=28)
    block("scarft", (0.1, 0.04, 0.3), R, root, (0.12, -0.25, 0.98), rot=(rad(8), 0, rad(-8)), bevel=0.02)
    for sx in (-1, 1):   # stick arms
        cyl(f"stick{sx}", 0.018, 0.01, 0.55, mat("bark", (90, 60, 40), 0.9), root, (sx * 0.26, 0, 0.98), (0, rad(sx * 60), 0), seg=6)
    return root, head, nose


def tophat(name, parent=None, loc=(0, 0, 0)):
    root = empty(name, parent, loc); Bk = mat("hatblk", (28, 28, 32), 0.35)
    cyl(f"{name}_brim", 0.2, 0.2, 0.02, Bk, root, (0, 0, 0), seg=32)
    cyl(f"{name}_crown", 0.13, 0.135, 0.24, Bk, root, (0, 0, 0.015), seg=32)
    cyl(f"{name}_band", 0.137, 0.137, 0.05, mat("hatband", (190, 30, 40), 0.4), root, (0, 0, 0.03), seg=32)
    return root


def sled(name):
    root = empty(name); R = mat("sledred", (200, 30, 40), 0.25)
    block(f"{name}_tub", (0.62, 1.15, 0.16), R, root, (0, 0, 0.08), bevel=0.07, seg=4)
    block(f"{name}_seat", (0.52, 0.95, 0.02), mat("sledin", (150, 20, 30), 0.35), root, (0, 0.02, 0.165), bevel=0.01)
    block(f"{name}_nose", (0.6, 0.18, 0.22), R, root, (0, -0.58, 0.13), rot=(rad(-30), 0, 0), bevel=0.07, seg=4)
    torus(f"{name}_rope", 0.2, 0.008, mat("rope", (240, 220, 180), 0.8), root, (0, -0.55, 0.26), (rad(70), 0, 0), seg=24, rseg=6)
    return root


def robot(name, parent=None, loc=(0, 0, 0)):
    root = empty(name, parent, loc); M = mat("robot", (170, 180, 200), 0.3, metal=0.6); M2 = mat("robot2", (120, 128, 140), 0.4, metal=0.5)
    block(f"{name}_b", (0.16, 0.12, 0.15), M, root, (0, 0, 0.13), bevel=0.02)
    block(f"{name}_h", (0.13, 0.11, 0.1), M, root, (0, 0, 0.27), bevel=0.02)
    for sx in (-1, 1):
        sphere(f"{name}_e{sx}", 0.018, mat("roboteye", (80, 200, 255), 0.2, emit=6), root, (sx * 0.03, -0.056, 0.28), sub=2)
        block(f"{name}_l{sx}", (0.05, 0.06, 0.06), M2, root, (sx * 0.045, 0, 0.03), bevel=0.01)
        block(f"{name}_a{sx}", (0.04, 0.04, 0.11), M2, root, (sx * 0.1, 0, 0.13), bevel=0.01)
    cyl(f"{name}_ant", 0.006, 0.006, 0.07, M2, root, (0, 0, 0.32), seg=6)
    sphere(f"{name}_antb", 0.018, mat("robotred", (230, 40, 40), 0.3, emit=3), root, (0, 0, 0.39), sub=2)
    block(f"{name}_chest", (0.07, 0.01, 0.05), mat("robotgold", (240, 190, 50), 0.3, metal=0.7), root, (0, -0.062, 0.14), bevel=0.005)
    return root


def phone(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    root = empty(name, parent, loc); root.rotation_euler = rot
    block(f"{name}_b", (0.16, 0.012, 0.085), mat("phoneb", (40, 42, 54), 0.3), root, (0, 0, 0), bevel=0.008)
    block(f"{name}_s", (0.145, 0.003, 0.072), mat("screen", (130, 190, 255), 0.2, emit=2.5), root, (0, -0.0065, 0), bevel=0.003)
    return root


def snowfall(n=140, box=((-3, 3), (-3.5, 2), (0, 3.2)), seed=2):
    rnd = random.Random(seed); M = mat("flake", (255, 255, 255), 0.5, emit=0.6)
    fl = []
    for i in range(n):
        o = sphere(f"sf{i}", rnd.uniform(0.008, 0.016), M, None, (0, 0, 0), sub=1)
        fl.append((o, rnd.uniform(*box[0]), rnd.uniform(*box[1]), rnd.uniform(*box[2]), rnd.uniform(0.35, 0.7), rnd.uniform(0, 6.3)))
    def update(t, z0=0.0):
        for o, x, y, z, v, ph in fl:
            h = box[2][1] - box[2][0]
            o.location = (x + 0.08 * math.sin(t * 1.3 + ph), y, z0 + box[2][0] + (z - box[2][0] - v * t) % h)
    return update


# ---------------------------------------------------------------- indoor sets (no snow)
def mat_concrete(name="concrete", col=(150, 150, 152)):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, col, 0.85); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 6; n.inputs["Detail"].default_value = 8
    r = nt.nodes.new("ShaderNodeValToRGB"); c = tuple((v / 255) ** 2.2 for v in col)
    r.color_ramp.elements[0].color = (*(v * 0.8 for v in c), 1); r.color_ramp.elements[1].color = (*(min(1, v * 1.15) for v in c), 1)
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    return m


def blinds(x, y, z, w, h, col=(50, 90, 150), name="blinds"):
    S = mat(name, col, 0.5); Fr = mat("winframe", (60, 60, 66), 0.5)
    block(f"{name}_glass", (w, 0.02, h), mat("winlight", (220, 235, 255), 0.5, emit=1.5), loc=(x, y + 0.04, z), bevel=0)
    for i in range(int(h / 0.045)):
        block(f"{name}_sl{i}", (w, 0.03, 0.03), S, loc=(x, y, z - h / 2 + 0.022 + i * 0.045), rot=(rad(25), 0, 0), bevel=0.004, seg=1)
    for sx in (-1, 1):
        block(f"{name}_fr{sx}", (0.06, 0.08, h + 0.08), Fr, loc=(x + sx * (w / 2 + 0.03), y, z), bevel=0.01, seg=1)
    block(f"{name}_frt", (w + 0.12, 0.08, 0.06), Fr, loc=(x, y, z + h / 2 + 0.03), bevel=0.01, seg=1)


def couch(x, y, w=2.4, col=(150, 150, 140), pillow=(90, 150, 60), name="couch", rz=0):
    root = empty(name, None, (x, y, 0)); root.rotation_euler = (0, 0, rad(rz))
    C = mat(f"{name}_m", col, 0.95); Cd = mat(f"{name}_d", tuple(int(v * 0.85) for v in col), 0.95)
    block(f"{name}_base", (w, 0.9, 0.42), Cd, root, (0, 0, 0.21), bevel=0.06)
    for i in range(2):
        block(f"{name}_seat{i}", (w / 2 - 0.04, 0.78, 0.16), C, root, ((i - 0.5) * w / 2, -0.04, 0.5), bevel=0.06)
    block(f"{name}_back", (w, 0.24, 0.62), C, root, (0, 0.34, 0.72), bevel=0.08)
    for sx in (-1, 1):
        block(f"{name}_arm{sx}", (0.22, 0.9, 0.62), C, root, (sx * (w / 2 + 0.06), 0, 0.42), bevel=0.08)
    P = K.mat_leaf(f"{name}_pil", pillow, tuple(min(255, v + 60) for v in pillow), 18)
    block(f"{name}_pillow", (0.42, 0.14, 0.38), P, root, (-w / 2 + 0.38, 0.18, 0.75), rot=(rad(-12), 0, rad(8)), bevel=0.07)
    return root


def table_room(table_h=0.72, table=True):
    """Grey concrete wall, window with blinds, couch behind, a big wooden table in the foreground (like a family room)."""
    K.world_flat((200, 205, 215), 0.6)
    block("floor", (14, 14, 0.1), K.mat_wood("floorw", (150, 110, 80), 6, (1, 10, 1)), loc=(0, 3, -0.05), bevel=0)
    block("wall", (14, 0.2, 5), mat_concrete(), loc=(0, 2.6, 2.5), bevel=0)
    blinds(1.25, 2.48, 1.55, 1.1, 1.5)
    couch(-0.35, 1.9, 2.6)
    if not table:
        K.area((-1.5, -2.0, 2.6), (0, 0.3, 0.9), 260, 2.5, (255, 244, 230)); K.area((2.0, -0.5, 2.2), (0, 0.3, 1.0), 90, 2.0, (220, 230, 255))
        return table_h
    block("table", (2.4, 1.0, 0.07), K.mat_wood("tablew", (176, 112, 60), 5, (1, 14, 1)), loc=(0, -0.05, table_h - 0.035), bevel=0.012, seg=2)
    block("tableedge", (2.4, 0.06, table_h - 0.02), K.mat_wood("tablew2", (150, 92, 48), 5, (14, 1, 1)), loc=(0, -0.53, (table_h - 0.02) / 2), bevel=0.01, seg=1)
    block("tablelip", (2.42, 0.08, 0.05), K.mat_wood("tablew3", (130, 78, 40), 5, (14, 1, 1)), loc=(0, -0.54, table_h - 0.09), bevel=0.01, seg=1)
    K.area((-1.5, -2.0, 2.6), (0, 0.3, 0.9), 260, 2.5, (255, 244, 230))
    K.area((2.0, -0.5, 2.2), (0, 0.3, 1.0), 90, 2.0, (220, 230, 255))
    K.area((0, 1.5, 2.4), (0, 0.4, 1.0), 60, 1.5, (255, 240, 220))
    return table_h


def _label_img(name, text="CRUNCHOS"):
    from PIL import Image, ImageDraw
    import numpy as np
    from tools.skit import draw as d2
    im = Image.new("RGBA", (512, 704), (36, 86, 200, 255)); dd = ImageDraw.Draw(im)
    for i in range(0, 704, 8):   # soft vertical gradient + shine
        dd.line((0, i, 512, i), fill=(36 + i // 30, 86 + i // 24, 200 + min(40, i // 18), 255))
    dd.rectangle((0, 150, 512, 330), fill=(250, 200, 40, 255))
    dd.rectangle((0, 150, 512, 160), fill=(210, 40, 40, 255)); dd.rectangle((0, 320, 512, 330), fill=(210, 40, 40, 255))
    f = d2.F(96); dd.text((256, 240), text, font=f, fill=(220, 40, 40, 255), anchor="mm", stroke_width=8, stroke_fill=(255, 255, 255, 255))
    for cx, cy, r in ((170, 470, 70), (300, 500, 80), (240, 580, 66), (360, 600, 60)):
        dd.ellipse((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), fill=(245, 190, 70, 255), outline=(200, 140, 40, 255), width=6)
    dd.text((256, 670), "ORIGINAL", font=d2.F(40), fill=(255, 255, 255, 255), anchor="mm")
    img = bpy.data.images.new(name, 512, 704, alpha=True)
    a = np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM), dtype=np.float32) / 255.0
    img.pixels.foreach_set(a.ravel()); img.update(); return img


def chip_bag(name, w=0.26, d=0.10, h=0.36):
    """Made-up CRUNCHOS bag: puffy body, printed front, crimped top strip that tears off. Origin at the centre.
    Returns dict(root, body, top, mouth) ; deflate with bag['root'].scale = (sx, sy, sz)."""
    root = empty(name)
    B = mat("bagblue", (36, 86, 200), 0.35, spec=0.8); Cr = mat("bagcrimp", (30, 70, 170), 0.4, spec=0.8)
    body = block(f"{name}_body", (w, d, h), B, root, (0, 0, 0), bevel=min(w, d) * 0.45, seg=4)
    img = _label_img(f"{name}_label"); L = K.mat_image(f"{name}_labm", img, 0.35)
    me = bpy.data.meshes.new(f"{name}_lab"); hw, hh = w * 0.42, h * 0.40
    me.from_pydata([(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(); uv = me.uv_layers[0].data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv[i].uv = c
    K._obj(f"{name}_lab", me, root, (0, -d / 2 - 0.004, -h * 0.02), (0, 0, 0), L)
    top = block(f"{name}_top", (w * 0.98, d * 0.22, h * 0.11), Cr, root, (0, 0, h / 2 + h * 0.03), bevel=0.004, seg=1)
    block(f"{name}_bot", (w * 0.98, d * 0.22, h * 0.08), Cr, root, (0, 0, -h / 2 - h * 0.02), bevel=0.004, seg=1)
    mouth = block(f"{name}_mouth", (w * 0.8, d * 0.5, 0.01), mat("baginside", (20, 20, 26), 0.6), root, (0, 0, h / 2 - 0.004), bevel=0.002, seg=1)
    mouth.hide_render = True
    return dict(root=root, body=body, top=top, mouth=mouth, h=h)


def chip(name, r=0.032, seed=0):
    m = mat("chipm", (236, 180, 70), 0.55)
    o = blob(name, r, m, None, (0, 0, 0), (1, 0.85, 0.22), noise=0.35, seed=seed, sub=2)
    return o


# ---------------------------------------------------------------- street / alley (no snow)
def mat_brick(name="brick", col=(150, 70, 50), mortar=(190, 185, 175), scale=6.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, col, 0.85); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.018
    lin = lambda c: (*((v / 255) ** 2.2 for v in c), 1)
    br.inputs["Color1"].default_value = lin(col); br.inputs["Color2"].default_value = lin(tuple(int(v * 0.8) for v in col))
    br.inputs["Mortar"].default_value = lin(mortar)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); mp.inputs["Rotation"].default_value = (rad(90), 0, 0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    return m


def street(wall_y=1.6, sun_rot=(55, 0, 35)):
    """Sidewalk along a brick wall, a curb and a bit of road; soft daylight."""
    K.world_sky((90, 150, 230), (200, 220, 240), 0.9)
    K.sun(sun_rot, 3.2, 3)
    block("road", (40, 30, 0.1), mat("asphalt", (60, 62, 66), 0.9), loc=(0, -15.6, -0.13), bevel=0)
    block("walk", (40, 2.6, 0.12), mat_concrete("sidewalk", (175, 172, 165)), loc=(0, wall_y - 1.3, -0.06), bevel=0.01, seg=1)
    for i in range(-20, 21):   # pavement joints
        block(f"joint{i}", (0.02, 2.6, 0.005), mat("jointm", (120, 120, 118), 0.9), loc=(i * 1.0, wall_y - 1.3, 0.0), bevel=0, seg=1)
    block("curb", (40, 0.2, 0.18), mat_concrete("curbm", (195, 192, 186)), loc=(0, wall_y - 2.65, -0.06), bevel=0.02, seg=2)
    block("wall", (40, 0.3, 5), mat_brick(), loc=(0, wall_y + 0.15, 2.5), bevel=0)
    block("wallbase", (40, 0.34, 0.25), mat_concrete("wallb", (120, 118, 115)), loc=(0, wall_y + 0.12, 0.12), bevel=0.01, seg=1)
    for x in (-3.2, 3.4):   # dark doorways / windows in the wall
        block(f"door{x}", (1.0, 0.05, 2.0), mat("doorm", (60, 50, 45), 0.6), loc=(x, wall_y - 0.01, 1.0), bevel=0.01, seg=1)
        block(f"win{x}", (1.0, 0.05, 0.8), mat("winm2", (40, 60, 80), 0.2), loc=(x + 1.7, wall_y - 0.01, 2.2), bevel=0.01, seg=1)
    # lamp post and a hydrant-like bollard (generic)
    P = mat("post", (50, 55, 60), 0.4, metal=0.6)
    cyl("lamp", 0.05, 0.04, 3.2, P, None, (-1.6, wall_y - 2.3, 0), seg=12)
    sphere("lampb", 0.12, mat("lampg", (255, 240, 200), 0.3, emit=2), None, (-1.6, wall_y - 2.3, 3.25), sub=2)
    cyl("bollard", 0.09, 0.09, 0.55, mat("bollm", (40, 110, 60), 0.4), None, (1.9, wall_y - 2.3, 0), seg=16)
    sphere("bolltop", 0.095, bpy.data.materials["bollm"], None, (1.9, wall_y - 2.3, 0.55), sub=2)


def _tex_plane(name, img, w, h, parent, loc, rot=(0, 0, 0), rough=0.5):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(); uv = me.uv_layers[0].data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv[i].uv = c
    return K._obj(name, me, parent, loc, rot, K.mat_image(name + "_m", img, rough))


def _img(name, w, h, paint):
    from PIL import Image, ImageDraw
    import numpy as np
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); paint(ImageDraw.Draw(im), im)
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.pixels.foreach_set((np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM), dtype=np.float32) / 255.0).ravel()); img.update(); return img


def can(name, col=(40, 110, 220), parent=None, loc=(0, 0, 0)):
    """Made-up FIZZ soda can (12 oz proportions: 6.6 cm wide, 12.2 cm tall). Origin at the bottom centre."""
    from tools.skit import draw as d2
    root = empty(name, parent, loc)
    Al = mat("alu", (210, 212, 218), 0.25, metal=0.9)
    body = cyl(f"{name}_b", 0.033, 0.033, 0.105, mat(f"canc{col}", col, 0.3, metal=0.3), root, (0, 0, 0.008), seg=24)
    cyl(f"{name}_t", 0.029, 0.026, 0.012, Al, root, (0, 0, 0.113), seg=24); cyl(f"{name}_bt", 0.026, 0.033, 0.008, Al, root, (0, 0, 0), seg=24)
    def paint(dd, im):
        dd.rectangle((0, 0, 256, 128), fill=(*col, 255))
        dd.text((128, 64), "FIZZ", font=d2.F(58), fill=(255, 255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(20, 30, 60, 255))
    _tex_plane(f"{name}_lab", _img(f"{name}_li", 256, 128, paint), 0.05, 0.026, root, (0, -0.0335, 0.062), rough=0.3)
    return root


def vending(name="vend", x=0.0, y=0.0, rz=0.0):
    """Generic red drinks machine: glass front with rows of cans, keypad, PUSH flap. Origin at the floor, front faces -Y."""
    from tools.skit import draw as d2
    root = empty(name, None, (x, y, 0)); root.rotation_euler = (0, 0, rad(rz))
    R = mat("vendred", (200, 30, 36), 0.35); Dk = mat("venddark", (25, 25, 30), 0.4)
    block(f"{name}_body", (0.95, 0.8, 1.40), R, root, (0, 0, 1.15), bevel=0.03)          # upper body (glass + keypad)
    block(f"{name}_base", (0.95, 0.8, 0.22), R, root, (0, 0, 0.11), bevel=0.02)           # under the opening
    block(f"{name}_sideL", (0.065, 0.8, 0.26), R, root, (-0.4425, 0, 0.33), bevel=0.01, seg=1)
    block(f"{name}_sideR", (0.265, 0.8, 0.26), R, root, (0.3425, 0, 0.33), bevel=0.01, seg=1)
    block(f"{name}_inner", (0.62, 0.6, 0.26), Dk, root, (-0.1, 0.1, 0.33), bevel=0, seg=1)
    block(f"{name}_glassbk", (0.62, 0.02, 1.15), mat("vendin", (230, 235, 240), 0.5, emit=0.6), root, (-0.1, 0.05, 1.18), bevel=0)
    rnd = random.Random(2); cols = [(40, 110, 220), (230, 60, 40), (60, 170, 80), (240, 180, 40)]
    for r in range(5):
        block(f"{name}_shelf{r}", (0.62, 0.3, 0.012), mat("shelfm", (120, 120, 125), 0.4, metal=0.5), root, (-0.1, -0.12, 0.66 + r * 0.23), bevel=0, seg=1)
        for c in range(5):
            can(f"{name}_c{r}{c}", cols[(r + c) % 4], root, (-0.36 + c * 0.13, -0.12, 0.67 + r * 0.23))
    glass = block(f"{name}_glass", (0.64, 0.012, 1.18), mat("vglass", (230, 240, 250), 0.05, spec=0.6), root, (-0.1, -0.33, 1.18), bevel=0, seg=1)
    gm = glass.data.materials[0].node_tree.nodes["Principled BSDF"]; gm.inputs["Transmission Weight"].default_value = 1.0; gm.inputs["Alpha"].default_value = 0.25
    block(f"{name}_panel", (0.2, 0.02, 0.5), Dk, root, (0.35, -0.405, 1.3), bevel=0.01)
    for i in range(9):
        block(f"{name}_key{i}", (0.04, 0.012, 0.03), mat("keym", (230, 230, 235), 0.3), root, (0.3 + (i % 3) * 0.05, -0.418, 1.4 - (i // 3) * 0.05), bevel=0.004, seg=1)
    block(f"{name}_coin", (0.08, 0.012, 0.04), mat("coinm", (200, 180, 60), 0.3, metal=0.8), root, (0.35, -0.418, 1.17), bevel=0.004, seg=1)
    block(f"{name}_tray", (0.62, 0.2, 0.02), mat("traym", (60, 60, 66), 0.4), root, (-0.1, -0.30, 0.215), bevel=0.004, seg=1)
    flap = block(f"{name}_flap", (0.58, 0.015, 0.17), mat("flapm", (40, 40, 46), 0.3), root, (-0.1, -0.42, 0.34), bevel=0.005, seg=1)
    def paint(dd, im):
        dd.rectangle((0, 0, 256, 64), fill=(40, 40, 46, 255)); dd.text((128, 32), "PUSH", font=d2.F(40), fill=(255, 255, 255, 255), anchor="mm")
    _tex_plane(f"{name}_push", _img(f"{name}_pi", 256, 64, paint), 0.2, 0.05, root, (-0.1, -0.429, 0.35))
    def paint2(dd, im):
        dd.rectangle((0, 0, 512, 96), fill=(200, 30, 36, 255)); dd.text((256, 48), "FIZZ", font=d2.F(80), fill=(255, 255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(120, 10, 20, 255))
    _tex_plane(f"{name}_logo", _img(f"{name}_lo", 512, 96, paint2), 0.7, 0.13, root, (0, -0.405, 1.92 - 0.12))
    return root


def bottle(name, parent=None, loc=(0, 0, 0)):
    """Clear plastic water bottle (0.5 l: 6.5 cm wide, 21 cm tall), blue cap and label. Origin at the bottom centre."""
    from tools.skit import draw as d2
    root = empty(name, parent, loc)
    Pl = mat("plastic", (235, 245, 255), 0.12, spec=0.6)
    b = Pl.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 0.8; b.inputs["IOR"].default_value = 1.05
    W = mat("water", (200, 225, 255), 0.02); bw = W.node_tree.nodes["Principled BSDF"]; bw.inputs["Transmission Weight"].default_value = 0.85; bw.inputs["IOR"].default_value = 1.1
    cyl(f"{name}_b", 0.0325, 0.0325, 0.15, Pl, root, (0, 0, 0.0), seg=24)
    cyl(f"{name}_w", 0.030, 0.030, 0.06, W, root, (0, 0, 0.003), seg=20)   # a little water left in it (why the flip works)
    cyl(f"{name}_sh", 0.0325, 0.013, 0.045, Pl, root, (0, 0, 0.15), seg=24)
    cyl(f"{name}_cap", 0.015, 0.015, 0.02, mat("capm", (40, 80, 200), 0.3), root, (0, 0, 0.192), seg=16)
    def paint(dd, im):
        dd.rectangle((0, 0, 256, 96), fill=(60, 130, 220, 255)); dd.text((128, 48), "WATER", font=d2.F(46), fill=(255, 255, 255, 255), anchor="mm")
    _tex_plane(f"{name}_lab", _img(f"{name}_li", 256, 96, paint), 0.05, 0.032, root, (0, -0.0335, 0.09), rough=0.4)
    return root


def paperball(name, r=0.035):
    return blob(name, r, mat("paper", (240, 238, 230), 0.8), None, (0, 0, 0), (1, 1, 1), noise=0.45, seed=3, sub=2)


def trash_bin(name, x, y, r=0.17, h=0.42):
    """Open grey metal bin (empty inside, so a ball can drop in)."""
    root = empty(name, None, (x, y, 0)); M = mat("binm", (130, 135, 140), 0.35, metal=0.7)
    o = cyl(f"{name}_out", r * 0.85, r, h, M, root, (0, 0, 0), seg=32)
    mod = o.modifiers.new("sol", "SOLIDIFY"); mod.thickness = 0.008
    me = o.data
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)
    top = [f for f in bm.faces if f.calc_center_median().z > h - 1e-3]
    bmesh.ops.delete(bm, geom=top, context="FACES"); bm.to_mesh(me); bm.free()
    torus(f"{name}_rim", r, 0.01, M, root, (0, 0, h), seg=40, rseg=8)
    cyl(f"{name}_in", r * 0.83, r * 0.83, 0.01, mat("bindark", (30, 30, 34), 0.8), root, (0, 0, 0.02), seg=24)
    return root


def bill(name):
    """A made-up green 10 note (not a real currency design): 15.6 x 6.6 cm."""
    from tools.skit import draw as d2
    root = empty(name)
    def paint(dd, im):
        dd.rectangle((0, 0, 512, 216), fill=(150, 200, 140, 255)); dd.rectangle((8, 8, 504, 208), outline=(60, 110, 60, 255), width=8)
        dd.ellipse((196, 48, 316, 168), fill=(120, 175, 115, 255), outline=(60, 110, 60, 255), width=6)
        for x, y in ((60, 50), (452, 166)):
            dd.text((x, y), "10", font=d2.F(56), fill=(40, 90, 40, 255), anchor="mm")
        dd.text((256, 108), "10", font=d2.F(70), fill=(40, 90, 40, 255), anchor="mm")
    img = _img(f"{name}_i", 512, 216, paint)
    _tex_plane(f"{name}_p", img, 0.156, 0.066, root, (0, 0, 0.001), (rad(-90), 0, 0), rough=0.7)
    return root

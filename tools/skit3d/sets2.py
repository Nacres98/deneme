"""More 3D sets for Boxhead Buddy (#04 "How parents see it vs how I see it"): playground, night dig site with a dinosaur
skeleton, stormy sea with a shark, a living room with a ride-on toy car, a city street chase, a misty forest with a T-rex.
All built in code (our own blocky models, made-up designs, no brands, no downloaded assets)."""
import math
import random

import bpy
from mathutils import Vector, Euler

from tools.skit3d import kit as K, sets as Z
from tools.skit3d.kit import rad, block, sphere, cyl, torus, blob, mat, empty


def mat_noise(name, c0, c1, scale=8.0, rough=0.9, bump=0.4):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, c0, rough); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 10
    r = nt.nodes.new("ShaderNodeValToRGB"); lin = lambda c: (*((v / 255) ** 2.2 for v in c), 1)
    r.color_ramp.elements[0].color = lin(c0); r.color_ramp.elements[1].color = lin(c1)
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def grid(name, w, d, nx, ny, zf, material, loc=(0, 0, 0), smooth=True):
    """Height-field mesh: zf(x, y) -> z."""
    me = bpy.data.meshes.new(name); vs, fs = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -w / 2 + w * i / nx; y = -d / 2 + d * j / ny; vs.append((x, y, zf(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    me.from_pydata(vs, [], fs)
    return K._obj(name, me, None, loc, (0, 0, 0), material, smooth=smooth)


def mat_grass(name="grass"):
    return mat_noise(name, (60, 130, 40), (110, 170, 60), 30, 0.9, 0.6)


# ---------------------------------------------------------------- playground (parents' view of #1)
SAND_Z = 0.12


def playground():
    K.world_sky((80, 150, 235), (200, 225, 245), 1.0); K.sun((50, 0, 30), 3.6, 2.5)
    block("ground", (60, 60, 0.2), mat_grass(), loc=(0, 10, -0.1), bevel=0)
    W = K.mat_wood("boxwood", (170, 120, 70), 6, (14, 1, 1))
    for sx, sy, w, d in ((0, -1.0, 3.2, 0.16), (0, 1.6, 3.2, 0.16), (-1.6, 0.3, 0.16, 2.76), (1.6, 0.3, 0.16, 2.76)):
        block(f"sbx{sx}{sy}", (w, d, 0.22), W, loc=(sx, sy, 0.11), bevel=0.02, seg=2)
    S = mat_noise("sand", (206, 168, 108), (228, 196, 140), 40, 0.95, 0.5)
    grid("sand", 3.1, 2.6, 40, 34, lambda x, y: SAND_Z + 0.015 * math.sin(3 * x) * math.sin(2.3 * y) + 0.01 * math.sin(7 * x + y), S, (0, 0.3, 0))
    # climbing frame + slide (made-up playground)
    R = mat("pgred", (200, 40, 40), 0.4); Yl = mat("pgyel", (240, 190, 40), 0.3); Bl = mat("pgblue", (40, 110, 200), 0.4)
    for x, y in ((-3.6, 2.8), (-2.4, 2.8), (-3.6, 4.0), (-2.4, 4.0)):
        cyl(f"pole{x}{y}", 0.05, 0.05, 2.4, R, None, (x, y, 0), seg=12)
    block("deck", (1.4, 1.4, 0.08), K.mat_wood("deckw", (160, 110, 60), 6), loc=(-3.0, 3.4, 1.3), bevel=0.01)
    block("roof", (1.6, 1.6, 0.1), Bl, loc=(-3.0, 3.4, 2.45), rot=(0, 0, rad(45)), bevel=0.04)
    for i in range(5):
        block(f"rung{i}", (0.06, 1.3, 0.05), R, loc=(-2.4, 3.4, 0.25 + i * 0.25), bevel=0.01, seg=1)
    sl = block("slide", (0.6, 2.3, 0.05), Yl, loc=(-1.7, 3.4, 0.68), rot=(0, rad(-32), 0), bevel=0.02)
    sl.rotation_euler = (rad(0), 0, 0); sl.location = (-3.0 + 0.0, 1.9, 0.68); sl.rotation_euler = (rad(-34), 0, 0)
    for sx in (-1, 1):
        block(f"slrail{sx}", (0.05, 2.3, 0.12), Yl, loc=(-3.0 + sx * 0.3, 1.9, 0.74), rot=(rad(-34), 0, 0), bevel=0.02)
    # swing frame
    for x in (2.6, 4.4):
        for sy in (-1, 1):
            cyl(f"sw{x}{sy}", 0.05, 0.05, 2.3, Bl, None, (x, 3.2 + sy * 0.5, 0), (rad(sy * 12), 0, 0), seg=10)
    cyl("swtop", 0.05, 0.05, 1.9, Bl, None, (2.55, 3.2, 2.25), (0, rad(90), 0), seg=10)
    for x in (3.1, 3.9):
        for dx in (-0.2, 0.2):
            cyl(f"ch{x}{dx}", 0.01, 0.01, 1.6, mat("chain", (160, 160, 165), 0.3, metal=0.9), None, (x + dx, 3.2, 0.6), seg=6)
        block(f"seat{x}", (0.5, 0.2, 0.04), mat("seatm", (30, 30, 34), 0.6), loc=(x, 3.2, 0.6), bevel=0.01)
    for j, (x, y) in enumerate([(-6, 9), (-2, 11), (2, 10), (6, 9), (9, 12), (-9, 11), (0, 15)]):
        Z.leafy(x, y, 0, 6 + j % 3, seed=600 + j)
    for i in range(-12, 13):   # low fence far back
        block(f"pf{i}", (0.08, 0.08, 0.9), K.mat_wood("pfw", (200, 200, 200), 6), loc=(i * 0.7, 7.0, 0.45), bevel=0.01, seg=1)
    block("pfr", (17, 0.06, 0.08), K.mat_wood("pfw2", (210, 210, 210), 6), loc=(0, 6.98, 0.7), bevel=0.01, seg=1)


SHOVEL_S = 1.35
SHOVEL_L = 0.34 * SHOVEL_S   # grip (origin) to the blade tip, along -Z


def shovel(name, col=(220, 40, 40)):
    """Kid's spade: origin at the grip, handle along -Z, scooped blade at the end (tip at z = -SHOVEL_L)."""
    root = empty(name); C = mat(f"{name}_c", col, 0.4)
    cyl(f"{name}_g", 0.022, 0.022, 0.07, C, root, (0, 0, 0.0), seg=10)
    cyl(f"{name}_h", 0.013, 0.013, 0.22, mat("shh", (240, 200, 50), 0.5), root, (0, 0, -0.12), seg=8)
    bl = block(f"{name}_b", (0.11, 0.025, 0.12), C, root, (0, 0.012, -0.28), bevel=0.012); bl.rotation_euler = (rad(-12), 0, 0)
    root.scale = (SHOVEL_S,) * 3
    return root


# ---------------------------------------------------------------- night dig site (Buddy's view of #1)
def bone_mat():
    return mat_noise("bone", (230, 218, 190), (250, 240, 220), 20, 0.6, 0.3)


def dino_skeleton(x=0, y=0, s=1.0, rz=0):
    """A big made-up theropod skeleton lying in the dirt: skull with sockets and teeth, curved spine, ribs, legs, tail."""
    root = empty("skel", None, (x, y, 0.02)); root.rotation_euler = (0, 0, rad(rz)); root.scale = (s, s, s); B = bone_mat()
    pts = []
    for i in range(34):   # spine curve: neck -> back -> long tail
        u = i / 33; px = -2.2 + 5.2 * u; py = 0.6 * math.sin(u * 3.4) - 0.2 * u; pts.append((px, py))
        r = 0.09 * (1 - 0.7 * max(0, u - 0.35) / 0.65) + 0.03
        blob(f"vert{i}", r, B, root, (px, py, r * 0.8), (1.2, 1, 0.8), 0.2, i, 2)
        if 0.12 < u < 0.42:   # ribs
            for sd in (-1, 1):
                for k in range(3):
                    cyl(f"rib{i}{sd}{k}", 0.022, 0.016, 0.22, B, root, (px, py + sd * (0.06 + k * 0.17), 0.05), (rad(sd * -90), 0, rad(sd * -8 * k)), seg=6)
    # skull
    hx, hy = pts[0][0] - 0.45, pts[0][1] - 0.1
    sk = block("skull", (0.75, 0.42, 0.26), B, root, (hx, hy, 0.15), rot=(0, 0, rad(-12)), bevel=0.08)
    D = mat("socket", (40, 30, 24), 0.9)
    for sd in (-1, 1):
        sphere(f"eye{sd}", 0.07, D, root, (hx + 0.12, hy + sd * 0.15, 0.26), sub=2)
    block("nostril", (0.08, 0.16, 0.04), D, root, (hx - 0.3, hy - 0.06, 0.27), bevel=0.02)
    block("jaw", (0.72, 0.32, 0.08), B, root, (hx - 0.05, hy + 0.12, 0.04), rot=(0, 0, rad(-6)), bevel=0.03)
    for k in range(9):
        cyl(f"tooth{k}", 0.018, 0.0, 0.07, B, root, (hx - 0.32 + k * 0.07, hy - 0.2 + k * 0.012, 0.03), (rad(-20), 0, 0), seg=6)
    # legs and small arms
    for (lx, ly, ang, L) in ((0.4, -0.5, -30, 0.9), (0.6, 0.6, 25, 0.85), (-1.3, -0.4, -60, 0.35), (-1.25, 0.5, 70, 0.3)):
        cyl(f"leg{lx}{ly}", 0.06 if L > 0.5 else 0.03, 0.04 if L > 0.5 else 0.02, L, B, root, (lx, ly, 0.05), (rad(90), 0, rad(ang)), seg=8)
        blob(f"foot{lx}{ly}", 0.08 if L > 0.5 else 0.04, B, root, (lx + L * math.sin(rad(-ang)) * 1.0, ly + L * math.cos(rad(ang)) * (1 if ly > 0 else -1), 0.05), (1.4, 1, 0.5), 0.3, 3, 2)
    return root


def digsite():
    K.world_flat((14, 16, 28), 0.3)
    Dt = mat_noise("dirt", (120, 84, 54), (150, 110, 74), 9, 0.95, 0.8)
    Pit = mat_noise("pitdirt", (150, 108, 70), (175, 135, 92), 14, 0.95, 0.6)
    grid("dirtg", 20, 20, 80, 80, lambda x, y: 0.03 * math.sin(x * 1.7) * math.sin(y * 1.3) + (0.0 if (x / 3.6) ** 2 + (y / 2.4) ** 2 > 1 else -0.12), Dt, (0, 0, 0))
    grid("pitfloor", 7.0, 4.6, 50, 40, lambda x, y: -0.11 + 0.01 * math.sin(5 * x) * math.sin(4 * y), Pit, (0, 0, 0))
    dino_skeleton(-0.2, 0.1, 1.0, 8)
    rnd = random.Random(8); Gr = mat("dry", (110, 100, 50), 0.9)
    for i in range(24):   # dry grass tufts around the pit
        a = rnd.uniform(0, 6.28); r = rnd.uniform(1.05, 1.5)
        for k in range(5):
            cyl(f"tuft{i}{k}", 0.008, 0.0, 0.14, Gr, None, (3.6 * r * math.cos(a) + rnd.uniform(-0.05, 0.05), 2.4 * r * math.sin(a), 0), (rad(rnd.uniform(-25, 25)), rad(rnd.uniform(-25, 25)), 0), seg=4)
    M = mat("tripod", (40, 40, 44), 0.5, metal=0.6)
    for i, (x, y) in enumerate([(-3.4, 2.4), (3.2, 2.6), (-3.2, -2.5), (3.4, -2.2)]):
        for k in range(3):
            a = k * 2.09
            cyl(f"tp{i}{k}", 0.02, 0.02, 1.9, M, None, (x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), 0), (rad(9 * math.sin(a)), rad(-9 * math.cos(a)), 0), seg=6)
        block(f"lamp{i}", (0.3, 0.2, 0.22), M, loc=(x, y, 1.95), bevel=0.03)
        block(f"lampg{i}", (0.26, 0.02, 0.18), mat("lampface", (255, 240, 210), 0.3, emit=8), loc=(x, y - 0.1 if y > 0 else y + 0.1, 1.95), bevel=0)
        ld = bpy.data.lights.new(f"spot{i}", "SPOT"); ld.energy = 2200; ld.spot_size = rad(70); ld.spot_blend = 0.6; ld.shadow_soft_size = 0.2
        ld.color = (1.0, 0.92, 0.8)
        o = bpy.data.objects.new(f"spot{i}", ld); bpy.context.scene.collection.objects.link(o); o.location = (x, y, 2.0); K.look_at(o, (0, 0, 0))
    block("crate1", (0.6, 0.4, 0.35), mat("cratem", (30, 30, 34), 0.6), loc=(-1.6, -3.0, 0.17), rot=(0, 0, rad(10)), bevel=0.03)
    block("crate2", (0.5, 0.35, 0.3), mat("cratem", (30, 30, 34), 0.6), loc=(2.4, 3.2, 0.15), rot=(0, 0, rad(-20)), bevel=0.03)


# ---------------------------------------------------------------- living room (parents' view of #3 and #4)
def home_room():
    K.world_flat((200, 205, 215), 0.5)
    block("floor", (14, 14, 0.1), K.mat_wood("hfloor", (150, 100, 60), 3, (1, 10, 1)), loc=(0, 3, -0.05), bevel=0)
    for i in range(-14, 15):
        block(f"hseam{i}", (0.008, 14, 0.002), mat("hseamm", (80, 50, 30), 0.8), loc=(i * 0.22, 3, 0.001), bevel=0, seg=1)
    Wl = mat("hwall", (120, 170, 220), 0.9)
    block("hwall", (14, 0.2, 4), Wl, loc=(0, 3.0, 2), bevel=0)
    block("hwall2", (0.2, 8, 4), Wl, loc=(-3.2, 0, 2), bevel=0)
    block("hskirt", (14, 0.05, 0.12), mat("hsk", (245, 245, 240), 0.5), loc=(0, 2.88, 0.06), bevel=0.01, seg=1)
    D = K.mat_wood("door", (120, 70, 40), 4, (1, 8, 1))
    block("door", (0.95, 0.06, 2.1), D, loc=(-1.6, 2.88, 1.05), bevel=0.02)
    sphere("knob", 0.035, mat("knobm", (220, 180, 60), 0.2, metal=0.9), None, (-1.25, 2.83, 1.0), sub=2)
    block("tvst", (1.4, 0.4, 0.5), K.mat_wood("tvw", (90, 60, 40), 4), loc=(1.3, 2.7, 0.25), bevel=0.02)
    block("tv", (1.3, 0.06, 0.75), mat("tvm", (16, 16, 18), 0.2), loc=(1.3, 2.75, 1.0), bevel=0.02)
    block("tvscr", (1.2, 0.01, 0.66), mat("tvs", (30, 40, 60), 0.1), loc=(1.3, 2.715, 1.0), bevel=0)
    block("spk", (0.18, 0.18, 0.35), mat("spkm", (25, 25, 28), 0.5), loc=(2.2, 2.7, 0.18), bevel=0.02)
    K.area((-1.5, -2.5, 3.0), (0, 1.5, 0.8), 260, 3.0, (255, 244, 230)); K.area((2.5, -1.5, 2.2), (0, 1.5, 0.8), 100, 2.0, (225, 235, 255))


def toy_car(name="toycar"):
    """Ride-on toy car (kid size, ~0.9 m long): blue body, white stripes, chunky wheels. Front faces -X."""
    root = empty(name); B = mat("tcb", (60, 130, 220), 0.3); Wt = mat("tcw", (245, 245, 250), 0.3); Bk = mat("tire", (30, 30, 32), 0.7)
    block(f"{name}_body", (0.95, 0.5, 0.22), B, root, (0, 0, 0.2), bevel=0.08, seg=4)
    block(f"{name}_hood", (0.3, 0.46, 0.08), B, root, (-0.3, 0, 0.33), bevel=0.04)
    for sy in (-0.06, 0.06):
        block(f"{name}_str{sy}", (0.96, 0.05, 0.005), Wt, root, (0, sy, 0.312), bevel=0, seg=1)
    block(f"{name}_seat", (0.3, 0.38, 0.1), mat("tcs", (30, 30, 40), 0.6), root, (0.12, 0, 0.33), bevel=0.03)
    cyl(f"{name}_wheelc", 0.02, 0.02, 0.12, Bk, root, (-0.18, 0, 0.32), (0, rad(-60), 0), seg=8)
    torus(f"{name}_wheel", 0.09, 0.015, Bk, root, (-0.24, 0, 0.42), (0, rad(-60), 0), seg=24, rseg=8)
    for x in (-0.32, 0.32):
        for y in (-0.27, 0.27):
            cyl(f"{name}_w{x}{y}", 0.1, 0.1, 0.07, Bk, root, (x, y - 0.035 * (1 if y > 0 else -1) * -1, 0.1), (rad(90), 0, 0), seg=20)
            cyl(f"{name}_hub{x}{y}", 0.045, 0.045, 0.072, Wt, root, (x, y - 0.035 * (1 if y > 0 else -1) * -1, 0.1), (rad(90), 0, 0), seg=12)
    for y in (-0.15, 0.15):
        sphere(f"{name}_lamp{y}", 0.03, mat("tclamp", (255, 240, 180), 0.2, emit=1), root, (-0.47, y, 0.22), sub=2)
    return root


def toy_dino(name="toydino"):
    return TRex(name, scale=0.07, col=(90, 180, 70), belly=(200, 230, 140)).root


# ---------------------------------------------------------------- city (Buddy's view of #3)
def mat_windows(name, base=(150, 160, 175), win=(60, 80, 110), lit=(255, 220, 150), scale=(6, 12)):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = mat(name, base, 0.6); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.12; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.4
    br.offset = 0.0
    lin = lambda c: (*((v / 255) ** 2.2 for v in c), 1)
    br.inputs["Color1"].default_value = lin(win); br.inputs["Color2"].default_value = lin(tuple(int(v * 0.8) for v in win)); br.inputs["Mortar"].default_value = lin(base)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale[0], scale[0], scale[1])
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    return m


def city():
    K.world_sky((120, 160, 215), (210, 220, 230), 1.5); K.sun((48, 0, 160), 4.2, 2)
    block("croad", (14, 300, 0.1), mat_noise("asph", (52, 54, 58), (70, 72, 76), 30, 0.85, 0.3), loc=(0, 100, -0.05), bevel=0)
    Wl = mat("lane", (240, 240, 235), 0.6); Yl = mat("laney", (240, 190, 40), 0.6)
    for i in range(80):
        block(f"lane{i}", (0.12, 2.0, 0.005), Yl, loc=(0, -10 + i * 4.0, 0.001), bevel=0, seg=1)
        for sx in (-3.5, 3.5):
            block(f"ln{i}{sx}", (0.1, 2.0, 0.005), Wl, loc=(sx * 0.5, -10 + i * 4.0, 0.001), bevel=0, seg=1)
    for k in range(8):   # crosswalk
        block(f"zebra{k}", (0.45, 2.2, 0.006), Wl, loc=(-3.2 + k * 0.9, 8.0, 0.002), bevel=0, seg=1)
    for sx in (-1, 1):
        block(f"cwalk{sx}", (3.0, 300, 0.18), mat_noise("cwm", (170, 168, 162), (190, 188, 182), 20, 0.9, 0.2), loc=(sx * 8.5, 100, 0.09), bevel=0.01, seg=1)
        rnd = random.Random(10 + sx)
        y = -20
        while y < 220:
            w = rnd.uniform(6, 12); h = rnd.uniform(14, 40); d = rnd.uniform(8, 12)
            col = [(150, 160, 175), (180, 170, 150), (120, 130, 150), (200, 195, 185)][rnd.randrange(4)]
            block(f"bld{sx}{int(y)}", (d, w, h), mat_windows(f"bw{col}", col), loc=(sx * (10 + d / 2), y + w / 2, h / 2), bevel=0.05, seg=1)
            y += w + rnd.uniform(0.3, 1.5)
        for i in range(30):
            cyl(f"slp{sx}{i}", 0.07, 0.06, 5.0, mat("pole2", (60, 64, 70), 0.4, metal=0.6), None, (sx * 7.3, -10 + i * 9, 0), seg=10)
            block(f"slh{sx}{i}", (1.2, 0.2, 0.12), mat("pole2", (60, 64, 70), 0.4, metal=0.6), loc=(sx * 6.8, -10 + i * 9, 5.0), bevel=0.02, seg=1)


def _wheel(name, parent, loc, r=0.33, w=0.24):
    o = cyl(name, r, r, w, mat("tire", (30, 30, 32), 0.7), parent, loc, (rad(90), 0, 0), seg=24)
    cyl(name + "_rim", r * 0.62, r * 0.62, w + 0.01, mat("rim", (200, 200, 206), 0.2, metal=0.9), parent, loc, (rad(90), 0, 0), seg=16)
    return o


def sports_car(name="car", col=(210, 30, 30)):
    """Low made-up supercar (4.5 m), open top so the driver shows. Front faces +Y. Origin on the ground at the centre."""
    root = empty(name); P = mat(f"{name}_paint", col, 0.15, metal=0.4, spec=0.8); Bk = mat("carblack", (20, 20, 22), 0.4)
    block(f"{name}_body", (1.95, 4.4, 0.6), P, root, (0, 0, 0.52), bevel=0.22, seg=5)
    block(f"{name}_nose", (1.9, 1.3, 0.3), P, root, (0, 1.6, 0.42), rot=(rad(-6), 0, 0), bevel=0.14, seg=4)
    block(f"{name}_cock", (1.3, 1.4, 0.2), Bk, root, (0, -0.15, 0.8), bevel=0.06)
    gl = block(f"{name}_wind", (1.6, 0.06, 0.45), mat("carglass", (40, 50, 70), 0.05, spec=1.0), root, (0, 0.7, 0.98), rot=(rad(-55), 0, 0), bevel=0.02)
    block(f"{name}_spoil", (1.9, 0.3, 0.05), Bk, root, (0, -2.1, 1.05), bevel=0.02)
    for sx in (-0.7, 0.7):
        block(f"{name}_sp{sx}", (0.05, 0.1, 0.25), Bk, root, (sx, -2.1, 0.9), bevel=0.01, seg=1)
        block(f"{name}_head{sx}", (0.45, 0.06, 0.1), mat("headl", (255, 250, 230), 0.2, emit=4), root, (sx, 2.23, 0.52), bevel=0.02, seg=1)
        block(f"{name}_tail{sx}", (0.5, 0.05, 0.08), mat("taill", (255, 40, 40), 0.3, emit=3), root, (sx, -2.21, 0.65), bevel=0.02, seg=1)
    block(f"{name}_grille", (1.2, 0.05, 0.16), Bk, root, (0, 2.24, 0.34), bevel=0.02, seg=1)
    wheels = [_wheel(f"{name}_wh{x}{y}", root, (x, y, 0.33)) for x in (-0.92, 0.92) for y in (-1.35, 1.4)]
    sw = torus(f"{name}_steer", 0.17, 0.025, Bk, root, (0, 0.35, 0.95), (rad(65), 0, 0), seg=24, rseg=8)
    return root, wheels


def police_car(name="police"):
    """Generic police-style car: white with a dark hood/roof and a red/blue light bar (no real markings). Front faces +Y."""
    root = empty(name); Wt = mat("polw", (240, 242, 246), 0.2, metal=0.2, spec=0.8); Bk = mat("polk", (25, 25, 30), 0.3, metal=0.2)
    block(f"{name}_body", (1.9, 4.8, 0.75), Wt, root, (0, 0, 0.6), bevel=0.2, seg=4)
    block(f"{name}_hood", (1.88, 1.3, 0.1), Bk, root, (0, 1.75, 0.95), bevel=0.05)
    block(f"{name}_cab", (1.6, 2.1, 0.55), mat("polg", (40, 50, 70), 0.05, spec=1.0), root, (0, -0.2, 1.22), bevel=0.15, seg=3)
    block(f"{name}_roof", (1.5, 1.6, 0.06), Bk, root, (0, -0.25, 1.5), bevel=0.03)
    red = block(f"{name}_lr", (0.55, 0.25, 0.12), mat("polred", (255, 30, 30), 0.3, emit=0.5), root, (-0.32, -0.25, 1.6), bevel=0.03)
    blue = block(f"{name}_lb", (0.55, 0.25, 0.12), mat("polblue", (40, 90, 255), 0.3, emit=0.5), root, (0.32, -0.25, 1.6), bevel=0.03)
    for sx in (-0.65, 0.65):
        block(f"{name}_hl{sx}", (0.4, 0.06, 0.12), mat("headl", (255, 250, 230), 0.2, emit=4), root, (sx, 2.41, 0.7), bevel=0.02, seg=1)
    block(f"{name}_bump", (1.95, 0.2, 0.2), Bk, root, (0, 2.42, 0.38), bevel=0.04)
    wheels = [_wheel(f"{name}_wh{x}{y}", root, (x, y, 0.36), 0.36, 0.26) for x in (-0.9, 0.9) for y in (-1.5, 1.5)]
    lr = K.point((0, 0, 0), 0, (255, 40, 40), 0.1); lb = K.point((0, 0, 0), 0, (60, 100, 255), 0.1)
    lr.parent = root; lr.location = (-0.32, -0.25, 1.8); lb.parent = root; lb.location = (0.32, -0.25, 1.8)
    def flash(t):
        on = int(t * 8) % 2 == 0
        red.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12 if on else 0.5
        blue.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.5 if on else 12
        lr.data.energy = 120 if on else 0; lb.data.energy = 0 if on else 120
    return root, wheels, flash


# ---------------------------------------------------------------- stormy sea (Buddy's view of #2)
class Sea:
    """Dark stormy water: a grid whose waves move every frame (sum of travelling sines), rocks, rain in camera space."""
    def __init__(self, w=40, d=40, n=90):
        K.world_sky((30, 40, 62), (90, 104, 130), 1.0)
        ld = bpy.data.lights.new("moon", "SUN"); ld.energy = 2.6; ld.angle = rad(4); ld.color = (0.7, 0.8, 1.0)
        o = bpy.data.objects.new("moon", ld); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (rad(60), 0, rad(-30))
        M = mat("seawater", (26, 60, 110), 0.12, spec=0.8)
        self.o = grid("sea", w, d, n, n, lambda x, y: 0.0, M, (0, 8, 0))
        self.v0 = [v.co.copy() for v in self.o.data.vertices]
        Rk = mat_noise("rock", (70, 72, 76), (110, 112, 118), 6, 0.8, 1.0)
        self.rocks = []
        for i, (x, y, s) in enumerate([(-0.6, 0.4, 0.55), (1.0, 0.9, 0.6), (2.6, 1.4, 0.7), (-2.6, 2.5, 0.9), (3.8, 4.0, 1.0)]):
            self.rocks.append(blob(f"rock{i}", s, Rk, None, (x, y, 0.0), (1.4, 1.1, 0.5), 0.45, 30 + i, 3))
        self.rain = []
        rnd = random.Random(5); Rm = mat("rainm", (200, 210, 230), 0.2, emit=0.6)
        for i in range(160):
            r = cyl(f"rain{i}", 0.003, 0.003, 0.25, Rm, None, (0, 0, 0), (rad(10), 0, 0), seg=4)
            self.rain.append((r, rnd.uniform(-2.5, 2.5), rnd.uniform(1.0, 8.0), rnd.uniform(0, 4), rnd.uniform(8, 11)))

    def h(self, x, y, t):
        return (0.12 * math.sin(0.9 * x + 1.6 * t) + 0.08 * math.sin(1.3 * y - 2.1 * t + 0.5 * x) + 0.04 * math.sin(3.1 * x + 2.7 * y + 3.3 * t))

    def update(self, t, cam):
        for v, c in zip(self.o.data.vertices, self.v0):
            v.co.z = self.h(c.x, c.y + 8, t)
        self.o.data.update()
        m = cam.matrix_world; right = Vector(m.col[0][:3]); fwd = -Vector(m.col[2][:3])
        for r, x, dep, z, v in self.rain:
            zz = (z - v * t) % 4 - 1.5
            r.location = m.translation + right * x + fwd * dep + Vector((0, 0, zz))


class Shark:
    """Blocky grey shark (~3 m) with white belly, fins, tail and a hinged lower jaw with teeth. Nose along +X."""
    def __init__(self, name="shark", s=1.0):
        self.root = empty(name); self.root.scale = (s, s, s)
        Gy = mat("sharkg", (100, 115, 130), 0.4); Wt = mat("sharkw", (230, 232, 236), 0.5); Rd = mat("mouthred", (150, 40, 50), 0.6)
        block(f"{name}_body", (2.0, 0.75, 0.75), Gy, self.root, (0, 0, 0), bevel=0.3, seg=5)
        block(f"{name}_belly", (1.9, 0.6, 0.2), Wt, self.root, (0.05, 0, -0.28), bevel=0.1, seg=3)
        block(f"{name}_snout", (0.8, 0.6, 0.45), Gy, self.root, (1.2, 0, 0.12), bevel=0.2, seg=4)
        block(f"{name}_tailb", (0.9, 0.45, 0.45), Gy, self.root, (-1.3, 0, 0), bevel=0.15, seg=3)
        block(f"{name}_tail1", (0.2, 0.1, 0.8), Gy, self.root, (-1.85, 0, 0.35), rot=(0, rad(-30), 0), bevel=0.05)
        block(f"{name}_tail2", (0.2, 0.1, 0.55), Gy, self.root, (-1.85, 0, -0.3), rot=(0, rad(30), 0), bevel=0.05)
        block(f"{name}_dorsal", (0.5, 0.1, 0.6), Gy, self.root, (-0.1, 0, 0.55), rot=(0, rad(-25), 0), bevel=0.05)
        for sy in (-1, 1):
            block(f"{name}_fin{sy}", (0.45, 0.5, 0.08), Gy, self.root, (0.3, sy * 0.5, -0.25), rot=(rad(sy * 25), rad(-20), 0), bevel=0.04)
            sphere(f"{name}_eye{sy}", 0.05, mat("sharkeye", (10, 10, 12), 0.1), self.root, (1.25, sy * 0.3, 0.25), sub=2)
        block(f"{name}_mouth", (0.6, 0.5, 0.12), Rd, self.root, (1.3, 0, -0.08), bevel=0.04)
        self.jaw = empty(f"{name}_jawp", self.root, (0.9, 0, -0.15))
        block(f"{name}_jaw", (0.75, 0.5, 0.15), Wt, self.jaw, (0.4, 0, -0.05), bevel=0.06)
        T = mat("teeth", (250, 250, 245), 0.3)
        for k in range(7):
            for sy in (-1, 1):
                cyl(f"{name}_tt{k}{sy}", 0.025, 0.0, 0.09, T, self.root, (1.0 + k * 0.08, sy * 0.2, -0.09), (rad(180), 0, 0), seg=5)
                cyl(f"{name}_tb{k}{sy}", 0.025, 0.0, 0.08, T, self.jaw, (0.15 + k * 0.08, sy * 0.2, 0.02), (0, 0, 0), seg=5)

    def pose(self, loc, pitch, yaw, jaw):
        self.root.location = loc; self.root.rotation_euler = Euler((0, rad(-pitch), rad(yaw)), "XYZ"); self.jaw.rotation_euler = (0, rad(jaw), 0)


# ---------------------------------------------------------------- T-rex
class TRex:
    """Blocky T-rex (about 4.2 m tall at the hips x scale): legs with knees that walk, swinging tail, little arms,
    head with a hinged jaw full of teeth. Faces -Y (towards the camera) at rz = 0."""
    def __init__(self, name="trex", scale=1.0, col=(70, 110, 60), belly=(170, 160, 110)):
        self.root = empty(name); self.root.scale = (scale,) * 3; s = 1.0
        G = mat(f"{name}_skin", col, 0.6); Bl = mat(f"{name}_belly", belly, 0.7); Y = mat(f"{name}_eye", (240, 200, 40), 0.2); Bk = mat("pupil", (25, 25, 30), 0.15)
        Rd = mat(f"{name}_mouth", (140, 30, 40), 0.6); Tw = mat("teeth", (250, 250, 245), 0.3)
        self.hips = empty(f"{name}_hips", self.root, (0, 0, 2.2))
        block(f"{name}_body", (1.5, 2.4, 1.5), G, self.hips, (0, 0.1, 0.5), rot=(rad(-25), 0, 0), bevel=0.4, seg=4)
        block(f"{name}_bel", (1.1, 0.2, 1.1), Bl, self.hips, (0, -0.65, 0.45), rot=(rad(-25), 0, 0), bevel=0.2, seg=3)
        self.neck = empty(f"{name}_neck", self.hips, (0, -0.9, 1.3))
        block(f"{name}_neckb", (0.9, 0.9, 1.0), G, self.neck, (0, -0.1, 0.3), rot=(rad(-30), 0, 0), bevel=0.25, seg=3)
        self.head = empty(f"{name}_head", self.neck, (0, -0.3, 0.8))
        block(f"{name}_skull", (1.1, 1.6, 0.7), G, self.head, (0, -0.55, 0.15), bevel=0.25, seg=4)
        block(f"{name}_brow", (1.15, 0.5, 0.15), mat(f"{name}_dk", tuple(int(v * 0.75) for v in col), 0.6), self.head, (0, -0.25, 0.5), bevel=0.06)
        for sx in (-1, 1):
            sphere(f"{name}_eye{sx}", 0.11, Y, self.head, (sx * 0.5, -0.4, 0.38), sub=2)
            sphere(f"{name}_pup{sx}", 0.05, Bk, self.head, (sx * 0.58, -0.45, 0.38), sub=2)
        block(f"{name}_maw", (0.9, 1.3, 0.12), Rd, self.head, (0, -0.65, -0.18), bevel=0.04)
        for k in range(8):
            for sx in (-1, 1):
                cyl(f"{name}_ut{k}{sx}", 0.04, 0.0, 0.16, Tw, self.head, (sx * 0.4, -0.15 - k * 0.15, -0.18), (rad(180), 0, 0), seg=5)
        self.jaw = empty(f"{name}_jaw", self.head, (0, 0.1, -0.2))
        block(f"{name}_jawb", (1.0, 1.4, 0.3), G, self.jaw, (0, -0.65, -0.12), bevel=0.12, seg=3)
        block(f"{name}_tongue", (0.6, 1.0, 0.08), mat(f"{name}_tng", (200, 80, 90), 0.5), self.jaw, (0, -0.6, 0.04), bevel=0.04)
        for k in range(7):
            for sx in (-1, 1):
                cyl(f"{name}_lt{k}{sx}", 0.035, 0.0, 0.14, Tw, self.jaw, (sx * 0.38, -0.25 - k * 0.15, 0.02), (0, 0, 0), seg=5)
        self.tail = []
        prev = self.hips; loc = (0, 1.3, 0.3)
        for i in range(5):
            seg = empty(f"{name}_tail{i}", prev, loc)
            w = 1.0 - i * 0.18
            block(f"{name}_tb{i}", (w, 1.0, w * 0.9), G, seg, (0, 0.45, 0), bevel=w * 0.3, seg=3)
            self.tail.append(seg); prev = seg; loc = (0, 0.9, 0)
        self.arm = {}
        for sx in (-1, 1):
            a = empty(f"{name}_arm{sx}", self.hips, (sx * 0.6, -0.9, 0.7))
            block(f"{name}_ua{sx}", (0.18, 0.18, 0.45), G, a, (0, -0.1, -0.2), rot=(rad(40), 0, 0), bevel=0.06)
            self.arm[sx] = a
        self.leg = {}; self.knee = {}
        for sx in (-1, 1):
            l = empty(f"{name}_leg{sx}", self.hips, (sx * 0.7, 0.2, 0))
            block(f"{name}_thigh{sx}", (0.6, 0.9, 1.3), G, l, (0, 0, -0.45), bevel=0.2, seg=3)
            k = empty(f"{name}_knee{sx}", l, (0, 0, -1.0))
            block(f"{name}_shin{sx}", (0.4, 0.45, 1.05), G, k, (0, 0, -0.45), bevel=0.12, seg=3)
            block(f"{name}_foot{sx}", (0.6, 0.9, 0.2), G, k, (0, -0.25, -1.0), bevel=0.08)
            for c in (-0.2, 0, 0.2):
                cyl(f"{name}_claw{sx}{c}", 0.05, 0.0, 0.2, Tw, k, (c, -0.72, -1.05), (rad(90), 0, 0), seg=5)
            self.leg[sx] = l; self.knee[sx] = k

    def pose(self, x, y, rz, walk_ph, jaw, head_pitch=0, head_yaw=0, roar=0):
        """walk_ph in radians (one stride per 2 pi); jaw 0-1 open; roar lifts the head."""
        self.root.location = (x, y, 0); self.root.rotation_euler = (0, 0, rad(rz))
        s = math.sin(walk_ph); c = math.cos(walk_ph)
        self.hips.location = (0, 0, 2.2 + 0.12 * abs(c) - 0.12); self.hips.rotation_euler = (rad(4 * c), rad(3 * s), rad(4 * s))
        for sx, ph in ((-1, 0), (1, math.pi)):
            ss = math.sin(walk_ph + ph); cc = math.cos(walk_ph + ph)
            self.leg[sx].rotation_euler = (rad(-25 * ss), 0, 0)
            self.knee[sx].rotation_euler = (rad(15 + 30 * max(0, cc)), 0, 0)
        for i, sgm in enumerate(self.tail):
            sgm.rotation_euler = (rad(4), 0, rad(6 * math.sin(walk_ph - i * 0.6)))
        self.neck.rotation_euler = (rad(-10 * roar + 5 * c), 0, rad(head_yaw * 0.5))
        self.head.rotation_euler = (rad(head_pitch - 15 * roar), 0, rad(head_yaw * 0.5))
        self.jaw.rotation_euler = (rad(35 * jaw), 0, 0)
        for sx, a in self.arm.items():
            a.rotation_euler = (rad(10 * math.sin(walk_ph * 2 + sx)), 0, 0)


def forest():
    """Misty forest of tall bare trunks, leaf litter, grey sky."""
    K.world_sky((150, 155, 160), (190, 192, 190), 0.9); K.sun((55, 0, 20), 1.6, 8, (235, 235, 230))
    block("fground", (80, 80, 0.2), mat_noise("litter", (90, 70, 50), (130, 100, 60), 25, 0.95, 0.8), loc=(0, 20, -0.1), bevel=0)
    rnd = random.Random(21)
    for i in range(70):
        x = rnd.uniform(-14, 14); y = rnd.uniform(-2, 45)
        if abs(x) < 2.2 and y < 18:
            continue
        fade = min(1.0, max(0.0, (y - 2) / 40))
        col = tuple(int(a + (b - a) * fade) for a, b in zip((70, 60, 50), (175, 178, 178)))
        h = rnd.uniform(9, 16); B = mat(f"trunk{i % 6}{int(fade * 5)}", col, 0.95)
        cyl(f"trunk{i}", 0.16 + 0.1 * rnd.random(), 0.06, h, B, None, (x, y, 0), (rad(rnd.uniform(-4, 4)), rad(rnd.uniform(-4, 4)), 0), seg=8)
        for k in range(3):
            cyl(f"br{i}{k}", 0.04, 0.01, rnd.uniform(1.5, 3), B, None, (x, y, h * rnd.uniform(0.45, 0.85)), (rad(rnd.uniform(40, 70)), 0, rad(rnd.uniform(0, 360))), seg=5)
    for i in range(10):   # mist cards far away
        block(f"mist{i}", (40, 0.05, 8), _mist_mat(), loc=(0, 8 + i * 4, 4), bevel=0, seg=1)


def _mist_mat():
    m = bpy.data.materials.get("mist")
    if m:
        return m
    m = mat("mist", (200, 202, 204), 1.0); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = 0.12
    return m

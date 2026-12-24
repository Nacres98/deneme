"""Kitchen set and food props for Boxhead Buddy #06 (our own models, built in code)."""
import math
import random

import bpy

from tools.skit3d import kit as K
from tools.skit3d.kit import mat, block, sphere, cyl, torus, blob, empty, rad

CTR_H = 0.92      # kitchen counter top height
CTR_Y = 1.25      # counter front edge (y), counter runs along the back wall


def _tiles(name, c0, c1, scale=6.0):
    """Checker tile material (floor / backsplash)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.35
    ch = nt.nodes.new("ShaderNodeTexChecker"); ch.inputs["Scale"].default_value = scale
    lin = lambda c: tuple((v / 255) ** 2.2 for v in c) + (1,)
    ch.inputs["Color1"].default_value = lin(c0); ch.inputs["Color2"].default_value = lin(c1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], ch.inputs["Vector"]); nt.links.new(ch.outputs["Color"], bs.inputs["Base Color"])
    return m


def kitchen(fridge=True, table_h=None, table_w=2.0):
    """Warm family kitchen: checker floor, cream wall with a tiled backsplash, a counter with cabinets along the back
    wall, upper cabinets, a window over the sink, a tall fridge at the right (its door pivot is returned).
    table_h: also put a dining table (with a cloth) in the foreground at that height."""
    K.world_flat((210, 200, 190), 0.55)
    block("kfloor", (14, 14, 0.1), _tiles("kfloort", (236, 230, 220), (150, 70, 60), 1.4), loc=(0, 3, -0.05), bevel=0)
    Wl = mat("kwall", (246, 228, 190), 0.9)
    block("kwall", (14, 0.2, 4), Wl, loc=(0, 2.0, 2), bevel=0)
    block("kback", (5.2, 0.02, 0.62), _tiles("ksplash", (250, 250, 246), (120, 190, 200), 3.0), loc=(-0.2, 1.89, CTR_H + 0.31), bevel=0)
    Cab = mat("kcab", (226, 192, 122), 0.6); Top = mat("ktop", (235, 232, 226), 0.3); Hd = mat("khandle", (210, 210, 215), 0.2, metal=0.9)
    depth = 1.9 - CTR_Y
    block("kbase", (5.2, depth - 0.04, CTR_H - 0.05), Cab, loc=(-0.2, CTR_Y + depth / 2 + 0.02, (CTR_H - 0.05) / 2), bevel=0.01, seg=1)
    block("ktop", (5.24, depth + 0.04, 0.05), Top, loc=(-0.2, CTR_Y + depth / 2, CTR_H - 0.025), bevel=0.008, seg=2)
    for i in range(7):   # cabinet doors + handles
        x = -2.6 + 0.4 + i * 0.74
        block(f"kdoor{i}", (0.7, 0.02, CTR_H - 0.16), mat("kcab2", (214, 178, 108), 0.6), loc=(x, CTR_Y - 0.005, (CTR_H - 0.05) / 2), bevel=0.01, seg=1)
        block(f"khd{i}", (0.16, 0.025, 0.02), Hd, loc=(x, CTR_Y - 0.03, CTR_H - 0.16), bevel=0.006, seg=1)
    for i in range(6):   # upper cabinets
        x = -2.4 + i * 0.78
        if -0.75 < x < 0.6:
            continue   # window there
        block(f"kup{i}", (0.74, 0.36, 0.72), Cab, loc=(x, 1.72, 2.05), bevel=0.01, seg=1)
        block(f"kuph{i}", (0.02, 0.025, 0.16), Hd, loc=(x + 0.28, 1.53, 1.82), bevel=0.006, seg=1)
    # window with a sunny garden
    block("kwinf", (1.25, 0.08, 1.0), mat("kframe", (250, 250, 248), 0.4), loc=(-0.1, 1.9, 1.85), bevel=0.02)
    block("kwin", (1.1, 0.02, 0.86), mat("ksky", (170, 215, 250), 0.5, emit=2.2), loc=(-0.1, 1.86, 1.85), bevel=0)
    block("kwmul", (0.04, 0.04, 0.86), mat("kframe", (250, 250, 248)), loc=(-0.1, 1.84, 1.85), bevel=0.004, seg=1)
    for k in range(4):
        blob(f"kbush{k}", 0.22, mat("kbushm", (80, 150, 70), 0.8, emit=0.6), loc=(-0.55 + k * 0.32, 1.88, 1.48), noise=0.35, seed=k, sub=2)
    # sink, kettle, a plant, a fruit bowl: kitchen details
    block("ksink", (0.6, 0.4, 0.02), mat("ksinkm", (190, 195, 200), 0.2, metal=0.9), loc=(-0.1, 1.6, CTR_H + 0.002), bevel=0.01, seg=1)
    tap = cyl("ktap", 0.018, 0.018, 0.3, mat("ksinkm", (190, 195, 200)), None, (-0.1, 1.82, CTR_H + 0.15), seg=12)
    cyl("ktapn", 0.015, 0.015, 0.16, mat("ksinkm", (190, 195, 200)), None, (-0.1, 1.75, CTR_H + 0.3), (rad(90), 0, 0), seg=12)
    cyl("kettle", 0.1, 0.08, 0.2, mat("kettlem", (220, 70, 60), 0.3), None, (-1.4, 1.65, CTR_H + 0.1), seg=24)
    cyl("kpot", 0.08, 0.06, 0.12, mat("kpotm", (200, 120, 80), 0.7), None, (0.9, 1.75, CTR_H + 0.06), seg=16)
    for k in range(5):
        blob(f"kleaf{k}", 0.07, mat("kleafm", (60, 140, 60), 0.6), loc=(0.9 + 0.05 * math.cos(k * 1.3), 1.75 + 0.04 * math.sin(k), CTR_H + 0.18 + 0.03 * k % 3),
             noise=0.3, seed=k, sub=1)
    cyl("kbowl", 0.16, 0.1, 0.07, mat("kbowlm", (240, 240, 235), 0.3), None, (-2.0, 1.6, CTR_H + 0.035), seg=24)
    for k, c in enumerate([(220, 40, 40), (250, 200, 40), (240, 130, 30), (90, 170, 60)]):
        sphere(f"kfruit{k}", 0.05, mat(f"kfr{k}", c, 0.4), None, (-2.06 + (k % 2) * 0.1, 1.56 + (k // 2) * 0.08, CTR_H + 0.1), sub=2)
    door = None
    if fridge:
        F = mat("kfridge", (236, 240, 244), 0.25, metal=0.1)
        block("kfr_body", (0.82, 0.72, 2.0), F, loc=(2.25, 1.55, 1.0), bevel=0.04)
        door = empty("kfr_hinge", None, (2.66, 1.19, 0))   # hinge on the right front edge; rotate z to open
        block("kfr_door", (0.82, 0.06, 1.95), F, door, (-0.41, -0.03, 1.0), bevel=0.03)
        block("kfr_hd", (0.03, 0.04, 0.5), Hd, door, (-0.76, -0.08, 1.15), bevel=0.01, seg=1)
        block("kfr_in", (0.72, 0.02, 1.85), mat("kfr_light", (255, 250, 236), 0.4, emit=1.6), loc=(2.25, 1.9, 1.0), bevel=0)
        for k, z in enumerate((0.5, 0.95, 1.4)):
            block(f"kfr_sh{k}", (0.72, 0.6, 0.015), mat("kglass", (230, 240, 245), 0.1), loc=(2.25, 1.55, z), bevel=0)
        for k in range(6):   # food in the fridge
            c = [(220, 60, 50), (250, 210, 80), (120, 190, 80), (240, 240, 230), (240, 150, 60), (150, 90, 200)][k]
            block(f"kfr_f{k}", (0.14, 0.14, 0.18 + 0.06 * (k % 2)), mat(f"kff{k}", c, 0.5), loc=(2.0 + (k % 3) * 0.24, 1.55, (0.6, 1.05)[k // 3] + 0.06), bevel=0.03)
        for k in range(3):   # magnets / a drawing on the door
            block(f"kfr_m{k}", (0.06, 0.012, 0.06), mat(f"kmag{k}", [(230, 60, 60), (60, 150, 230), (250, 200, 40)][k], 0.4), door, (-0.25 - k * 0.15, -0.065, 1.5 + 0.08 * k), bevel=0.01)
    if table_h:
        Tw = K.mat_wood("dtable", (170, 110, 64), 5, (1, 14, 1))
        block("dtop", (table_w + 0.2, 1.0, 0.06), Tw, loc=(0, -0.05, table_h - 0.03), bevel=0.012, seg=2)
        block("dcloth", (table_w, 0.84, 0.008), mat("dclothm", (250, 250, 250), 0.9), loc=(0, -0.05, table_h + 0.004), bevel=0.003, seg=1)
        block("dcloth2", (table_w, 0.12, 0.009), mat("dclothr", (210, 60, 60), 0.9), loc=(0, -0.05, table_h + 0.005), bevel=0.003, seg=1)
        block("dedge", (table_w + 0.2, 0.06, table_h - 0.02), K.mat_wood("dtable2", (140, 88, 48), 5, (14, 1, 1)), loc=(0, -0.53, (table_h - 0.02) / 2), bevel=0.01, seg=1)
    K.area((-1.6, -2.2, 2.8), (0, 0.8, 0.9), 300, 2.8, (255, 240, 220))
    K.area((2.2, -1.0, 2.2), (0, 0.8, 1.0), 110, 2.0, (225, 235, 255))
    K.area((0, 1.2, 2.7), (0, 0.4, 0.8), 90, 1.5, (255, 236, 210))
    return door


# ---------------------------------------------------------------- food
def plate(name, r=0.13, col=(250, 250, 248)):
    o = empty(name)
    cyl(f"{name}_b", r * 0.6, r * 0.6, 0.012, mat("plate", col, 0.25), o, (0, 0, 0.006), seg=32)
    cyl(f"{name}_r", r, r * 0.65, 0.022, mat("plate", col, 0.25), o, (0, 0, 0.016), seg=32)
    torus(f"{name}_t", r, 0.006, mat("plate_rim", (90, 150, 210), 0.3), o, (0, 0, 0.027), seg=40, rseg=6)
    return o


def carrot_slice(name, parent=None):
    o = cyl(name, 0.022, 0.022, 0.008, mat("carrot", (245, 120, 30), 0.5, sss=0.1), parent, (0, 0, 0), seg=20)
    cyl(f"{name}_c", 0.009, 0.009, 0.0085, mat("carrot_c", (250, 170, 70), 0.5), o, (0, 0, 0), seg=12)
    return o


LAYER = {   # sandwich layers: (material colour, thickness, shape)
    "bread": ((232, 186, 120), 0.038, "slice"), "ham": ((235, 130, 140), 0.014, "disc"), "cheese": ((250, 205, 60), 0.01, "sheet"),
    "lettuce": ((110, 190, 70), 0.016, "frill"), "tomato": ((220, 50, 40), 0.016, "disc"), "pickle": ((120, 160, 60), 0.012, "disc"),
}


def layer(name, kind):
    col, th, shape = LAYER[kind]; M = mat(f"food_{kind}", col, 0.55 if kind != "tomato" else 0.3, sss=0.05)
    if shape == "slice":
        o = block(name, (0.2, 0.19, th), mat("food_crust", (176, 112, 50), 0.7), bevel=0.016, seg=3)
        block(f"{name}_in", (0.18, 0.17, th + 0.002), M, o, (0, 0, 0), bevel=0.012, seg=2)
    elif shape == "sheet":
        o = block(name, (0.21, 0.21, th), M, bevel=0.003, seg=1); o.rotation_euler = (0, 0, rad(45))
    elif shape == "frill":
        o = blob(name, 0.12, M, scale=(1.05, 1.0, 0.1), noise=0.45, seed=len(name), sub=2)
    else:
        o = cyl(name, 0.085 if kind != "pickle" else 0.07, 0.085 if kind != "pickle" else 0.07, th, M, None, (0, 0, 0), seg=28)
    return o, th


def turkey(name):
    o = empty(name); B = mat("turkey", (190, 110, 50), 0.35)
    plate(f"{name}_pl", 0.2, (250, 245, 236)).parent = o
    blob(f"{name}_body", 0.13, B, o, (0, 0, 0.1), scale=(1.3, 1.0, 0.8), noise=0.1, seed=3, sub=3)
    for sx in (-1, 1):
        cyl(f"{name}_leg{sx}", 0.04, 0.025, 0.14, B, o, (sx * 0.1, -0.12, 0.12), (rad(-50), rad(sx * 20), 0), seg=12)
        sphere(f"{name}_bone{sx}", 0.02, mat("bone_w", (250, 245, 230), 0.4), o, (sx * 0.12, -0.18, 0.17), sub=2)
    return o


def pancakes(name, n=7):
    o = empty(name); plate(f"{name}_pl", 0.15).parent = o
    for i in range(n):
        cyl(f"{name}_p{i}", 0.11, 0.11, 0.022, mat("pancake", (220, 160, 80), 0.6), o, (0.004 * math.sin(i * 2.1), 0, 0.04 + i * 0.023), seg=28)
    cyl(f"{name}_syrup", 0.08, 0.1, 0.012, mat("syrup", (150, 70, 20), 0.1), o, (0, 0, 0.04 + n * 0.023), seg=24)
    block(f"{name}_butter", (0.04, 0.04, 0.025), mat("butter", (252, 230, 140), 0.4), o, (0, 0, 0.06 + n * 0.023), bevel=0.006)
    return o


def pie(name):
    o = empty(name)
    cyl(f"{name}_tin", 0.15, 0.12, 0.05, mat("pietin", (190, 190, 195), 0.3, metal=0.8), o, (0, 0, 0.025), seg=32)
    cyl(f"{name}_crust", 0.155, 0.155, 0.03, mat("piecrust", (215, 150, 70), 0.6), o, (0, 0, 0.06), seg=32)
    for k in range(4):
        block(f"{name}_lat{k}", (0.29, 0.018, 0.01), mat("piecrust2", (235, 175, 90), 0.6), o, (0, 0, 0.078), rot=(0, 0, rad(45 * k)), bevel=0.004, seg=1)
    return o


def cookies(name, n=6):
    o = empty(name); plate(f"{name}_pl", 0.14).parent = o; rnd = random.Random(5)
    for i in range(n):
        c = cyl(f"{name}_c{i}", 0.045, 0.045, 0.012, mat("cookie", (200, 140, 70), 0.7), o,
                (0.06 * math.cos(i * 1.05) * (i > 0), 0.06 * math.sin(i * 1.05) * (i > 0), 0.035 + 0.012 * (i == 0)), seg=20)
        for k in range(4):
            sphere(f"{name}_ch{i}{k}", 0.008, mat("choc", (70, 40, 25), 0.4), c, (rnd.uniform(-0.025, 0.025), rnd.uniform(-0.025, 0.025), 0.006), sub=1)
    return o


def big_cookie(name):
    o = cyl(name, 0.13, 0.13, 0.025, mat("cookie", (200, 140, 70), 0.7), None, (0, 0, 0), seg=32); rnd = random.Random(9)
    for k in range(10):
        sphere(f"{name}_ch{k}", 0.016, mat("choc", (70, 40, 25), 0.4), o, (rnd.uniform(-0.09, 0.09), rnd.uniform(-0.09, 0.09), 0.012), sub=1)
    return o


def soup(name):
    o = empty(name)
    cyl(f"{name}_pot", 0.13, 0.12, 0.16, mat("souppot", (200, 60, 50), 0.3), o, (0, 0, 0.08), seg=28)
    cyl(f"{name}_s", 0.12, 0.12, 0.005, mat("soupm", (240, 170, 60), 0.2), o, (0, 0, 0.15), seg=28)
    for sx in (-1, 1):
        block(f"{name}_h{sx}", (0.05, 0.03, 0.02), mat("souppot", (200, 60, 50)), o, (sx * 0.15, 0, 0.13), bevel=0.008)
    return o


def cake(name):
    """Three-tier birthday-style cake (the 'one more' dish)."""
    o = empty(name); plate(f"{name}_pl", 0.21).parent = o
    W = mat("icing", (252, 240, 245), 0.4); P = mat("icing_p", (240, 120, 160), 0.4)
    z = 0.03
    for i, (r, h) in enumerate(((0.17, 0.13), (0.12, 0.11), (0.075, 0.09))):
        cyl(f"{name}_t{i}", r, r, h, W if i % 2 == 0 else P, o, (0, 0, z + h / 2), seg=40)
        torus(f"{name}_d{i}", r, 0.014, P if i % 2 == 0 else W, o, (0, 0, z + h), seg=40, rseg=8)
        z += h
    sphere(f"{name}_cherry", 0.03, mat("cherry", (200, 20, 30), 0.2), o, (0, 0, z + 0.025), sub=2)
    return o

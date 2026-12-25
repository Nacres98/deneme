"""Detailed ice cream: pressed waffle cone with a paper sleeve, rough scoops with a skirt, mix-ins, drips, toppings, a metal scooper, a tub."""
import math
import random

import bpy
from mathutils import Vector

from tools.skit3d import kit as K, sets2 as S2
from tools.skit3d.kit import mat, block, sphere, cyl, torus, empty, rad

FLAV = [("straw", (248, 150, 172), (255, 196, 208), (214, 52, 84)), ("vanil", (250, 232, 186), (255, 246, 216), (112, 76, 44)), ("choco", (112, 66, 42), (150, 94, 62), (52, 30, 22)), ("mint", (140, 216, 184), (184, 238, 212), (58, 36, 28))]


def cone(name, parent=None):
    """Waffle cone with a raised diamond grid, rolled rim and a striped paper sleeve. Open end at the origin, tip down."""
    o = empty(name, parent); H, R0, R1, na, nh = .205, .007, .062, 160, 100; vs, fs = [], []
    for j in range(nh + 1):
        v = j / nh
        for i in range(na):
            u = i / na; d = lambda q: abs((q % 1) - .5) * 2; g = max(d(u * 10 + v * 6), d(u * 10 - v * 6)); k = max(0, (g - .74) / .26); r = R0 + (R1 - R0) * v + .0042 * (k * k * (3 - 2 * k)) * min(1, v * 4); a = 2 * math.pi * u; vs.append((r * math.cos(a), r * math.sin(a), -H + H * v))
    for j in range(nh):
        for i in range(na): a, b = j * na + i, j * na + (i + 1) % na; fs.append((a, b, b + na, a + na))
    me = bpy.data.meshes.new(name + "w"); me.from_pydata(vs, [], fs); K._obj(name + "w", me, o, material=S2.mat_noise("waffle", (196, 124, 54), (232, 172, 92), 60, .65, .12), smooth=True)
    torus(name + "rim", R1 + .001, .0055, mat("wafrim", (206, 138, 66), .6), o, (0, 0, -.001), seg=48, rseg=10); cyl(name + "in", R1 - .004, R1 - .004, .004, mat("wafrim", (206, 138, 66), .6), o, (0, 0, -.012), seg=32)
    A, B = mat("slv1", (250, 250, 248), .7), mat("slv2", (238, 92, 124), .7); z0, z1 = -.2, -.09; rr = lambda z: R0 + (R1 - R0) * (z + H) / H + .0065
    for q in range(12):   # sleeve: 12 vertical stripes, zigzag top edge
        a0, a1 = 2 * math.pi * q / 12, 2 * math.pi * (q + 1) / 12; n = 6; v, f = [], []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n; zt = z1 + .014 * (1 - abs(2 * k / n - 1)); v += [(rr(z0) * math.cos(a), rr(z0) * math.sin(a), z0), (rr(zt) * math.cos(a), rr(zt) * math.sin(a), zt)]
            if k: f.append((2 * k - 2, 2 * k, 2 * k + 1, 2 * k - 1))
        me = bpy.data.meshes.new(f"{name}s{q}"); me.from_pydata(v, [], f); K._obj(f"{name}s{q}", me, o, material=A if q % 2 else B, smooth=True)
    return o


def scoop(name, i=0, r=.07, first=False):
    """One scoop: hand-scooped ball with grooves and craters, a ruffled skirt at the bottom and mix-ins. Origin = centre."""
    n, c0, c1, bit = FLAV[i % 4]; rnd = random.Random(40 + i); o = empty(name); M = S2.mat_noise("ice_" + n, c0, c1, 38, .42, .38); M.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .08
    ph = [rnd.uniform(0, 6.28) for _ in range(9)]; import bmesh; me = bpy.data.meshes.new(name + "b"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    for v in bm.verts:
        p = v.co.normalized(); a = math.atan2(p.y, p.x); k = 1 + .025 * math.sin(3 * a + ph[0] + 2 * p.z) + .022 * math.sin(17 * p.z + 1.6 * math.sin(2 * a + ph[1])) * (1 - p.z * p.z) + .014 * math.sin(11 * p.x + ph[2]) * math.sin(12 * p.y + ph[3]) + .010 * math.sin(23 * p.x + ph[4]) * math.sin(25 * p.z + ph[5]) * math.sin(21 * p.y + ph[8])
        sk = math.exp(-((p.z + .52) / .15) ** 2); k += sk * (.17 + .05 * math.sin(7 * a + ph[6]) + .04 * math.sin(12 * a + ph[7])); z = p.z * k * .9; v.co = (p.x * k * r, p.y * k * r, max(z, -.66) * r)
    bm.to_mesh(me); bm.free(); K._obj(name + "b", me, o, material=M, smooth=True); Mb = mat("bit_" + n, bit, .45)
    for q in range({"vanil": 26, "straw": 13, "choco": 12, "mint": 17}[n]):
        z = rnd.uniform(-.25, .92); a = rnd.uniform(0, 6.283); s = math.sqrt(1 - z * z); p = Vector((s * math.cos(a), s * math.sin(a), z * .9)) * r; e = {"vanil": .045, "straw": .10, "choco": .12, "mint": .13}[n] * r
        block(f"{name}m{q}", (e * rnd.uniform(1, 1.9), e, e * .8), Mb, o, p, rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), a), bevel=e * .25, seg=1)
    if first:   # melted runs over the rim
        for q, (a, L) in enumerate(((-1.9, .62), (-1.25, .95), (-.5, .5), (-2.7, .8), (.6, .7))):
            for h in range(7): sphere(f"{name}d{q}{h}", r * (.13 if h < 6 else .17), M, o, (math.cos(a) * r * (1.04 - .11 * h * L / 3), math.sin(a) * r * (1.04 - .11 * h * L / 3), r * (-.55 - L * .13 * h)), sub=2)
    return o


def topping(name, r):
    """Sprinkles + a glossy cherry for the top scoop. Origin = scoop centre."""
    o = empty(name); rnd = random.Random(9); C = [(240, 70, 90), (255, 205, 60), (80, 170, 240), (120, 210, 110), (250, 250, 250)]
    for q in range(34):
        z = rnd.uniform(.35, .97); a = rnd.uniform(0, 6.283); s = math.sqrt(1 - z * z); p = Vector((s * math.cos(a), s * math.sin(a), z * .9)) * r * 1.03; e = cyl(f"{name}s{q}", .035 * r, .035 * r, .2 * r, mat(f"spr{q % 5}", C[q % 5], .35), o, p, seg=8); e.rotation_euler = (rad(90) + rnd.uniform(-.5, .5), 0, rnd.uniform(0, 6))
    sphere(name + "c", .34 * r, mat("cherry", (200, 16, 36), .08, spec=1.0), o, (0, 0, 1.12 * r)); 
    for k in range(6): sphere(f"{name}t{k}", .035 * r, mat("stem", (86, 120, 50), .6), o, (.03 * r * k * k * .4, 0, (1.42 + .13 * k) * r), sub=1)
    return o


def scooper(name, r=.075):
    """Metal ice cream scooper; the bowl (opening down, -Z) is at the origin, the handle runs along +X."""
    import bmesh
    o = empty(name); M = mat("scpm", (150, 156, 168), .28, metal=.75); me = bpy.data.meshes.new(name + "b"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=20, radius=r)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.002], context="VERTS"); bm.to_mesh(me); bm.free(); K._obj(name + "b", me, o, material=M, smooth=True); torus(name + "r", r, .004, M, o, seg=40, rseg=8)
    cyl(name + "n", .012, .012, .1, M, o, (r * .9, 0, r * .25), rot=(0, rad(90), 0), seg=14); cyl(name + "h", .021, .024, .15, mat("scpg", (60, 150, 200), .5), o, (r * .9 + .08, 0, r * .25), rot=(0, rad(90), 0), seg=18); return o


def tub(name, col=(250, 250, 248)):
    """Round 4-flavour tub, open top. Origin = bottom centre, rim at z 0.2."""
    o = empty(name); cyl(name + "a", .135, .16, .2, mat("tubm", col, .5), o, seg=40); torus(name + "r", .16, .009, mat("slv2", (238, 92, 124), .7), o, (0, 0, .2), seg=44, rseg=8)
    for z in (.05, .1): torus(f"{name}s{z}", .137 + .025 * z / .2, .007, mat("slv2", (238, 92, 124), .7), o, (0, 0, z), seg=44, rseg=6)
    for i in range(4): n, c0, c1, _ = FLAV[i]; K.blob(f"{name}f{i}", .075, S2.mat_noise("ice_" + n, c0, c1, 38, .42, .38), o, (.07 * math.cos(.8 + i * 1.571), .07 * math.sin(.8 + i * 1.571), .19), (1, 1, .5), .3, i, 3)
    return o

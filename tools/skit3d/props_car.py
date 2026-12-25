"""Family car with a real cabin (roof, glass, seats, belts, dashboard) + road + a small suspension simulation.
Our own made-up boxy hatchback, no brand. Front faces -Y, origin on the ground between the axles, driver on +X (US)."""
import math

import bpy
from mathutils import Vector

from tools.skit3d import kit as K, sets as Z, sets2 as S2
from tools.skit3d.kit import mat, block, sphere, cyl, torus, empty, rad

R_W = .34                 # wheel radius
AX_F, AX_R = -1.12, 1.28  # axle positions
SEAT_Z, SEAT_Y = .62, .16


def glass(name, tint=(246, 251, 253), refl=.035):
    """Clear car glass: mostly see-through with a thin sky reflection (cheap, no refraction)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
    o, mx, tr, gl = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy")
    tr.inputs["Color"].default_value = (*((c / 255) ** 2.2 for c in tint), 1); gl.inputs["Roughness"].default_value = .03; mx.inputs[0].default_value = refl
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m


def bar(name, a, b, w, d, m, parent, bevel=.02):
    """Square bar from a to b (pillars, straps)."""
    a, b = Vector(a), Vector(b); v = b - a
    return block(name, (w, d, v.length), m, parent, (a + b) / 2, rot=v.to_track_quat("Z", "Y").to_euler(), bevel=bevel)


def pane(name, pts, m, parent):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in pts], [], [tuple(range(len(pts)))]); return K._obj(name, me, parent, material=m)


def plate(name, text, parent, loc):
    from PIL import Image, ImageDraw
    import numpy as np
    from tools.skit.draw import F
    im = Image.new("RGBA", (512, 200), (250, 250, 246, 255)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 503, 191), 26, outline=(40, 70, 150, 255), width=10); d.text((256, 104), text, font=F(112), fill=(40, 70, 150, 255), anchor="mm")
    img = bpy.data.images.new(name, 512, 200, alpha=True); img.pixels.foreach_set((np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM), dtype=np.float32) / 255).ravel()); img.update()
    block(name + "b", (.46, .02, .18), mat("trimk", (28, 29, 33), .5), parent, loc, bevel=.006, seg=1)
    me = bpy.data.meshes.new(name); me.from_pydata([(-.22, 0, -.08), (.22, 0, -.08), (.22, 0, .08), (-.22, 0, .08)], [], [(0, 1, 2, 3)]); me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): me.uv_layers[0].data[i].uv = c
    K._obj(name, me, parent, (loc[0], loc[1] - .013, loc[2]), (0, 0, 0), K.mat_image(name + "m", img, .6))


class Car:
    """root (never moves) > body (heave, pitch, roll) and 4 wheels that stay on the road."""

    def __init__(s, col=(240, 84, 66), top=(250, 244, 230)):
        s.root = empty("car"); s.body = empty("carbody", s.root); B = s.body
        P = mat("carpaint", col, .22, spec=.7); W = mat("cartop", top, .3, spec=.6); Bk = mat("trimk", (28, 29, 33), .5); Ch = mat("chrome", (215, 220, 226), .15, metal=.9); Int = mat("carint", (196, 170, 138), .85); In2 = mat("carint2", (72, 66, 70), .8)
        # lower shell: hollow, so people really sit inside it
        block("cfloor", (1.8, 3.5, .08), Bk, B, (0, .1, .36), bevel=.02)
        for x in (-1, 1):
            block(f"cside{x}", (.1, 2.62, .66), P, B, (x * .95, .46, .70), bevel=.045); block(f"csill{x}", (.12, 2.0, .12), Bk, B, (x * .955, .1, .37), bevel=.03); block(f"ctrim{x}", (.015, 2.5, .05), W, B, (x * 1.0, .46, .78), bevel=.006, seg=1)
            block(f"cinn{x}", (.03, 2.4, .5), Int, B, (x * .885, .5, .74), bevel=.01, seg=1)
            for y in (-.62, .52): block(f"cgap{x}{y}", (.012, .014, .56), Bk, B, (x * 1.0, y, .72), bevel=0, seg=1)
            for y in (.34, 1.12): block(f"chand{x}{y}", (.035, .17, .035), Ch, B, (x * 1.012, y, .9), bevel=.012)
        block("chood", (1.98, 1.02, .56), P, B, (0, -1.33, .70), bevel=.13, seg=5); block("choodtop", (1.5, .8, .06), P, B, (0, -1.3, .985), rot=(rad(3), 0, 0), bevel=.03)
        block("crear", (1.98, .42, .66), P, B, (0, 1.78, .70), bevel=.12, seg=5)
        # nose: grille, round lamps, indicators, bumper, plate
        block("cgrille", (1.0, .05, .2), Bk, B, (0, -1.835, .74), bevel=.03)
        for i in range(4): block(f"cgr{i}", (.94, .02, .014), Ch, B, (0, -1.865, .675 + .043 * i), bevel=.004, seg=1)
        L = mat("lampw", (255, 248, 226), .2, emit=.9); Or = mat("lampo", (255, 150, 40), .3, emit=.25)
        for x in (-1, 1):
            torus(f"clr{x}", .145, .024, Ch, B, (x * .72, -1.835, .77), (rad(90), 0, 0), seg=36, rseg=8); sphere(f"cl{x}", .135, L, B, (x * .72, -1.815, .77), scale=(1, .4, 1)); block(f"cin{x}", (.2, .04, .055), Or, B, (x * .72, -1.83, .565), bevel=.014)
        block("cbump", (2.02, .2, .17), Ch, B, (0, -1.85, .43), bevel=.06, seg=4); block("cbump2", (2.02, .2, .17), Ch, B, (0, 1.98, .45), bevel=.06, seg=4); plate("cplate", "BUDDY", B, (0, -1.965, .46))
        for x in (-1, 1):   # wheel arches
            for i, y in enumerate((AX_F, AX_R)): torus(f"carch{x}{i}", R_W + .05, .045, Bk, B, (x * .96, y, R_W), (0, rad(90), 0), seg=36, rseg=8)
        # greenhouse
        top_z = 2.14; s.G = glass("cglass"); wb, wt = (-.93, -.90, .99), (-.80, -.44, top_z - .06)
        for x in (-1, 1):
            f = lambda p: (p[0] * -x, p[1], p[2])
            bar(f"cA{x}", f(wb), f(wt), .075, .07, P, B); bar(f"cB{x}", (x * .92, .53, .98), (x * .81, .53, top_z - .05), .09, .05, P, B); bar(f"cC{x}", (x * .92, 1.72, .98), (x * .80, 1.5, top_z - .05), .16, .06, P, B)
            pane(f"cgs{x}", [(x * .92, .6, 1.02), (x * .92, 1.64, 1.02), (x * .81, 1.46, top_z - .06), (x * .81, .6, top_z - .06)], s.G, B)
            m = block(f"cmir{x}", (.2, .08, .15), P, B, (x * 1.1, -.62, 1.1), bevel=.035); block(f"cmira{x}", (.1, .04, .04), Bk, B, (x * .98, -.62, 1.06), bevel=.01, seg=1)
        block("croof", (1.72, 2.12, .1), W, B, (0, .54, top_z), bevel=.048, seg=5); block("clining", (1.6, 1.98, .02), mat("lining", (236, 228, 212), .95), B, (0, .54, top_z - .055), bevel=0, seg=1)
        pane("cws", [wb, (-wb[0], wb[1], wb[2]), (-wt[0], wt[1], wt[2]), wt], s.G, B); pane("crw", [(-.9, 1.78, 1.02), (.9, 1.78, 1.02), (.79, 1.52, top_z - .06), (-.79, 1.52, top_z - .06)], s.G, B)
        block("ccowl", (1.84, .1, .05), Bk, B, (0, -.92, .995), bevel=.015)
        for x in (-.42, .3): bar(f"cwip{x}", (x, -.915, 1.03), (x + .46, -.885, 1.065), .02, .014, Bk, B, bevel=0)
        for x in (-1, 1):   # roof rack with the picnic things strapped on
            bar(f"crk{x}", (x * .66, -.2, top_z + .115), (x * .66, 1.35, top_z + .115), .035, .035, Ch, B, bevel=.01)
            for y in (-.12, 1.25): block(f"crkf{x}{y}", (.04, .05, .08), Ch, B, (x * .66, y, top_z + .075), bevel=.008, seg=1)
        for y in (.12, 1.0): bar(f"crx{y}", (-.66, y, top_z + .13), (.66, y, top_z + .13), .035, .03, Ch, B, bevel=.01)
        wk = K.mat_wood("wickm", (190, 134, 76), 14, (1, 1, 10)); block("cbask", (.6, .46, .27), wk, B, (-.27, .5, top_z + .285), bevel=.03); block("cbaskl", (.64, .5, .05), wk, B, (-.27, .5, top_z + .44), bevel=.02)
        rl = cyl("cmat", .12, .12, .8, mat("matr", (70, 150, 215), .9), B, (.4, .1, top_z + .265), rot=(rad(-90), 0, 0), seg=26)
        for y in (.3, .7): torus(f"cmatr{y}", .122, .014, mat("cartop", top, .3), B, (.4, y, top_z + .265), (rad(90), 0, 0), seg=28, rseg=6)
        for x in (-.42, -.12): block(f"cstr{x}", (.035, .54, .37), Bk, B, (x, .5, top_z + .285), bevel=.012)
        # inside
        for x in (-.45, .45):   # soft fill so the faces read through the windscreen
            l = bpy.data.lights.new(f"cfill{x}", "AREA"); l.energy = 9; l.size = .7; l.color = (1, .95, .88); lo = bpy.data.objects.new(f"cfill{x}", l); bpy.context.scene.collection.objects.link(lo); lo.parent = B; lo.location = (x, -.62, 1.9); lo.rotation_euler = (rad(48), 0, 0); lo.visible_camera = False; lo.visible_glossy = False
        block("cdash", (1.74, .3, .2), In2, B, (0, -.66, .93), bevel=.06); block("cdtop", (1.7, .34, .03), Bk, B, (0, -.67, 1.03), bevel=.012); block("cwall", (1.76, .05, .5), Bk, B, (0, -.84, .66), bevel=0, seg=1)
        for x in (-.42, .42):
            block(f"cst{x}", (.66, .62, .17), Int, B, (x, SEAT_Y, SEAT_Z - .085), bevel=.05); block(f"cbk{x}", (.66, .15, .82), Int, B, (x, SEAT_Y + .37, 1.0), rot=(rad(-6), 0, 0), bevel=.06); block(f"chr{x}", (.36, .1, .2), Int, B, (x, SEAT_Y + .43, 1.53), bevel=.045)
        block("cbench", (1.66, .5, .18), Int, B, (0, 1.2, .56), bevel=.05); block("cbenchb", (1.66, .14, .72), Int, B, (0, 1.52, .92), rot=(rad(-8), 0, 0), bevel=.05)
        col_ = empty("ccol", B, (.42, -.125, 1.10)); col_.rotation_euler = (rad(62), 0, 0); s.wheel = empty("cwheel", col_)   # turns about its local Z
        torus("cwhr", .185, .021, Bk, s.wheel, seg=40, rseg=10); cyl("cwhh", .055, .055, .03, In2, s.wheel, (0, 0, -.015))
        for a in (90, 210, 330): block(f"cwhs{a}", (.15, .03, .014), Bk, s.wheel, (.105 * math.cos(rad(a)), .105 * math.sin(rad(a)), 0), rot=(0, 0, rad(a)), bevel=.004, seg=1)
        bar("ccolb", (.42, -.135, 1.09), (.42, -.62, .92), .05, .05, Bk, B)
        block("crvm", (.27, .035, .085), Bk, B, (0, -.42, 1.95), bevel=.018); s.dangle = empty("cdg", B, (0, -.42, 1.905)); bar("cdgs", (0, 0, 0), (0, 0, -.1), .006, .006, W, s.dangle, bevel=0)
        block("cdgt", (.085, .014, .085), mat("dgy", (255, 205, 60), .5), s.dangle, (0, 0, -.135), rot=(0, rad(45), 0), bevel=.012); s.w = []
        for x in (-1, 1):
            for y in (AX_F, AX_R):
                st = empty(f"cs{x}{y}", s.root, (x * .87, y, R_W)); w = empty(f"cw{x}{y}", st); s.w.append((st, w, y)); cyl(f"cty{x}{y}", R_W, R_W, .22, mat("tire", (30, 30, 32), .7), w, (-.11, 0, 0), rot=(0, rad(90), 0), seg=40)
                for q in (-1, 1): torus(f"ctw{x}{y}{q}", R_W - .075, .016, W, w, (q * .108, 0, 0), (0, rad(90), 0), seg=36, rseg=6)
                cyl(f"chub{x}{y}", .2, .2, .235, Ch, w, (-.1175, 0, 0), rot=(0, rad(90), 0), seg=28)
                for k in range(5): block(f"csp{x}{y}{k}", (.246, .035, .13), Bk, w, (0, .11 * math.sin(k * 1.2566), .11 * math.cos(k * 1.2566)), rot=(-k * 1.2566, 0, 0), bevel=.008, seg=1)

    def set(s, dist, heave, pitch, roll, steer, zf, zr, swing=(0, 0)):
        s.body.location = (0, 0, heave); s.body.rotation_euler = (pitch, roll, 0); s.wheel.rotation_euler = (0, 0, steer); s.dangle.rotation_euler = (swing[0], swing[1], 0)
        for st, w, y in s.w: st.location.z = R_W + (zf if y < 0 else zr); st.rotation_euler = (0, 0, steer * .12 if y < 0 else 0); w.rotation_euler = (dist / R_W, 0, 0)


def belt(c, side):
    """Seat belt over the chest; side = -1/+1 is the shoulder towards the door."""
    B = mat("beltm", (46, 48, 56), .7); y = -.185
    bar(f"{c.root.name}_belt", (side * .2, y, .40), (-side * .17, y - .012, .03), .055, .012, B, c.spine, bevel=.003); bar(f"{c.root.name}_beltb", (side * .2, y, .40), (side * .24, .17, .46), .055, .012, B, c.spine, bevel=.003)
    bar(f"{c.root.name}_lap", (-.19, y - .008, .03), (.19, y - .008, .03), .05, .012, B, c.spine, bevel=.003)


def hump(y0, half=1.3, h=.11):
    """Road profile: one smooth speed hump centred at y0 (world, scrolls with the road)."""
    def z(y): u = (y - y0) / half; return h * .5 * (1 + math.cos(math.pi * u)) if abs(u) < 1 else 0.0
    return z


def ride(speed, prof, steer=lambda t: 0.0, dt=1 / 600, T=2.0, fn=1.7, damp=.24, seat_f=2.3, rough=0.0):
    """Quarter-car springs at both axles, loose seats on top, a pendulum charm. prof(dist, y) = road height under the car at y.
    Returns f(t) -> dict(dist, heave, pitch, roll, zf, zr, seat, swing)."""
    out = []; zf = zr = vf = vr = 0.0; s = vs = 0.0; ph = vph = 0.0; ro = vro = 0.0; w = 2 * math.pi * fn; ws = 2 * math.pi * seat_f; base = AX_R - AX_F
    for i in range(int(T / dt) + 1):
        t = i * dt; d = speed * t; ef = prof(d, AX_F) + rough * math.sin(9 * d) * .5; er = prof(d, AX_R) + rough * math.sin(9 * (d + base)) * .5
        af = w * w * (ef - zf) - 2 * damp * w * vf; ar = w * w * (er - zr) - 2 * damp * w * vr; vf += af * dt; vr += ar * dt; zf += vf * dt; zr += vr * dt
        a = af * .55 + ar * .45; as_ = -max(-9.81, min(a, 30)) * .55 - ws * ws * s - 2 * .22 * ws * vs; vs += as_ * dt; s += vs * dt   # body drops, riders lag and float
        if s < -.035: s, vs = -.035, max(0.0, vs)
        lat = steer(t) * speed * .12; aro = 60 * (lat * .012 - ro) - 6 * vro; vro += aro * dt; ro += vro * dt
        aph = -(9.81 + a) / .14 * math.sin(ph) + (af - ar) * .25 - 1.6 * vph; vph += aph * dt; ph += vph * dt
        if i % 20 == 0: out.append(dict(dist=d, heave=zf * AX_R / base - zr * AX_F / base, pitch=math.atan2(zr - zf, base), roll=ro, zf=ef, zr=er, seat=s, swing=(ph, -ro * 3)))
    return lambda t: out[min(len(out) - 1, int(round(t / (20 * dt))))]


def road(x_line=1.75, y0=-40, y1=62, hump_at=None, hump_h=.11):
    """Two-lane road: the car keeps to its own (right-hand) lane. Everything on `mv` scrolls +Y as the car drives to -Y."""
    from tools.skit3d.family import outdoor
    outdoor("street", trees=False); G = S2.mat_grass(); W = mat("white", (248, 248, 246), .5); Y = mat("roady", (250, 200, 50), .6); mv = empty("mv")
    block("gl", (40, 130, .1), G, loc=(-2.35 - 20, 10, .03), bevel=0); block("gr", (40, 130, .1), G, loc=(x_line * 2 + 2.35 + 20, 10, .03), bevel=0)
    for n, x in (("kl", -2.27), ("kr", x_line * 2 + 2.27)): block(n, (.16, 130, .16), mat("kerb", (206, 204, 198), .8), loc=(x, 10, .03), bevel=.02, seg=1)
    block("el", (.09, 130, .006), W, loc=(-1.95, 10, .004), bevel=0, seg=1); block("er", (.09, 130, .006), W, loc=(x_line * 2 + 1.95, 10, .004), bevel=0, seg=1)
    y = y0
    while y < y1: block(f"dash{y:.0f}", (.13, 1.7, .008), Y, mv, (x_line, y, .005), bevel=0, seg=1); y += 4.6
    P = mat("fencew", (246, 244, 236), .6); i = 0; y = y0
    while y < y1:
        for sd, x in ((-1, -4.3), (1, x_line * 2 + 4.3)): Z.leafy(x + sd * (.9 * ((i * 7) % 3)), y + .8 * ((i * 5) % 2), 0, 3.5 + .5 * ((i * 3) % 4), seed=80 + i % 4, parent=mv)
        block(f"fp{i}", (.1, .1, .75), P, mv, (-3.15, y, .38), bevel=.015, seg=1); block(f"fp2{i}", (.1, .1, .75), P, mv, (-3.15, y + 2.1, .38), bevel=.015, seg=1)
        if i % 3 == 1: K.blob(f"rb{i}", .5, S2.mat_grass(), mv, (-3.75, y + 2, .1), (1.2, 1.2, .8), .25, i, 2); K.blob(f"rbr{i}", .55, S2.mat_grass(), mv, (x_line * 2 + 3.3, y + 1, .1), (1.2, 1.2, .8), .25, i + 3, 2)
        i += 1; y += 4.2
    for z in (.32, .6): block(f"frl{z}", (.04, 102, .09), P, mv, (-3.15, 11, z), bevel=0, seg=1)
    if hump_at is not None:   # the visible speed hump, same cosine as hump()
        n, half = 24, 1.3; vs, fs = [], []
        for k in range(n + 1):
            q = -half + 2 * half * k / n; z = hump_h * .5 * (1 + math.cos(math.pi * q / half)) + .004; vs += [(-1.9, q, z), (x_line * 2 + 1.9, q, z)]
            if k: fs.append((2 * k - 2, 2 * k - 1, 2 * k + 1, 2 * k))
        me = bpy.data.meshes.new("hump"); me.from_pydata(vs, [], fs); K._obj("hump", me, mv, (0, hump_at, 0), material=mat("humpm", (150, 74, 62), .8), smooth=True)
        for x in range(-1, 6):
            for q in (-.45, .45): block(f"hs{x}{q}", (.34, .5, .01), W, mv, (-.95 + x * .95, hump_at + q, hump_h * .5 * (1 + math.cos(math.pi * q / half)) + .008), rot=(math.atan(-hump_h * .5 * math.pi / half * math.sin(math.pi * q / half)), 0, 0), bevel=0, seg=1)
    return mv

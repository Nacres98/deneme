"""Sets of The Wrong Floor: the elevator car (doors towards -Y) and the upside-down hotel hall behind them. All built in code."""
import math
import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from tools.skit3d import kit as K
from tools.film3d import actor as A
from tools.film3d.actor import V, put, paint, lin, rad, sm, curve
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[2]; FONT = str(ROOT / "assets/fonts/BigShoulders-Bold.ttf")
W, D, H = 1.05, 1.05, 2.5          # half width, half depth, height of the car
HH = 5.4                            # height of the hall


def hidecam(o, on=True): o.visible_camera = not on


def tex(name, img, rough=.4, metal=0.0, emit=None, coat=0.0):
    """Image material; emit=(rgb) makes the bright parts glow, strength is set per frame through the returned node."""
    bi = bpy.data.images.new(name, *img.size); px = np.asarray(img.convert("RGBA").transpose(Image.FLIP_TOP_BOTTOM), np.float32) / 255; bi.pixels.foreach_set(px.ravel()); bi.pack()
    m = K.mat_image(name, bi, rough); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if emit:
        t = [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"][0]; mx = m.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
        m.node_tree.links.new(t.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (*lin(emit), 1); m.node_tree.links.new(mx.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0
    return m


def glow(m, v): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v


def quad(name, w, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): u.data[i].uv = c
    return K._obj(name, me, parent, loc, rot, m)


def label(t, size=256, fs=150, bg=(16, 14, 12), fg=(255, 244, 220), circle=False):
    im = Image.new("RGB", (size, size), bg); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, fs); d.text((size / 2, size / 2), t, font=f, fill=fg, anchor="mm")
    if circle: d.ellipse((14, 14, size - 14, size - 14), outline=fg, width=9)
    return im


def carpet(w=1024):
    im = Image.new("RGB", (w, w), (104, 22, 30)); d = ImageDraw.Draw(im); n = 6; s = w / n
    for i in range(-1, n + 1):
        for j in range(-1, n + 1):
            x, y = (i + .5 + .5 * (j % 2)) * s, (j + .5) * s
            for k, c in ((.52, (142, 40, 40)), (.40, (84, 14, 24)), (.30, (196, 146, 70)), (.24, (104, 22, 30)), (.10, (196, 146, 70))): r = k * s; d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=c)
    return im


def wood(name="walnut", col=(96, 54, 34)):
    m = K.mat_wood(name, col, 5.0, (1, 1, .14)); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .32; m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = .35; return m


BRASS = lambda: K.mat("brass", (214, 164, 84), .24, metal=1.0)
BRASS2 = lambda: K.mat("brass2", (176, 126, 62), .38, metal=1.0)


class Lift:
    def __init__(s):
        br, b2, wd = BRASS(), BRASS2(), wood(); gr = K.mat("lacq", (24, 74, 66), .28, spec=.6); s.walls = {}
        fl = quad("floor", 2.1, 2.1, tex("carpet", carpet(), .95), None, (0, 0, .001), (rad(-90), 0, 0)); s.floor = fl; K.block("floorb", (2.2, 2.2, .1), b2, loc=(0, 0, -.052), bevel=0)
        for nm, c, rz in (("back", (0, D), 0), ("left", (-W, 0), 90), ("right", (W, 0), -90)):
            e = K.empty("w_" + nm, None, (*c, 0)); e.rotation_euler = (0, 0, rad(rz)); L = [K.block(nm + "bg", (2.1, .05, H), gr, e, (0, .03, H / 2), bevel=0)]
            for i in range(3):
                x = (i - 1) * .69; L += [K.block(f"{nm}w{i}", (.62, .035, .74), wd, e, (x, 0, .52), bevel=.012), K.block(f"{nm}wi{i}", (.46, .03, .56), wd, e, (x, -.014, .52), bevel=.018)]
                for r in (0, 1, 2): L.append(self_arch(f"{nm}a{i}{r}", e, x, .27 - r * .055, 1.12, 2.28 - r * .10, br))
            L += [K.block(nm + "k", (2.1, .05, .12), wd, e, (0, -.004, .06), bevel=.01), K.block(nm + "r1", (2.1, .05, .035), br, e, (0, -.008, .925), bevel=.01), K.block(nm + "r2", (2.1, .05, .03), br, e, (0, -.004, 2.38), bevel=.008)]
            if nm != "left" or True:
                L.append(K.cyl(nm + "rail", .017, .017, 1.86, br, e, (-.93, -.085, 1.02), (0, rad(90), 0)))
                for x in (-.8, 0, .8): L.append(K.cyl(f"{nm}rs{x}", .010, .010, .09, br, e, (x, 0, 1.02), (rad(90), 0, 0), seg=12))
            s.walls[nm] = L
        F = []; e = K.empty("w_front", None, (0, -D, 0)); s.front = e   # front: returns, header, doors
        for sd in (-1, 1): F += [K.block(f"ret{sd}", (.47, .08, H), wd, e, (sd * .815, 0, H / 2), bevel=.01), K.block(f"jam{sd}", (.035, .12, 2.12), br, e, (sd * .58, 0, 1.06), bevel=.01)]
        F += [K.block("head", (1.2, .08, H - 2.1), wd, e, (0, 0, (H + 2.1) / 2), bevel=.01), K.block("headb", (1.2, .12, .035), br, e, (0, 0, 2.11), bevel=.01)]; s.walls["front"] = F
        s.doors = []
        for sd in (-1, 1):
            d = K.empty(f"door{sd}", e, (sd * .29, -.05, 0)); L = [K.block(f"dl{sd}", (.58, .035, 2.1), b2, d, (0, 0, 1.05), bevel=.006)]
            for k in range(7): a = rad(8 + k * 12.3); r = .62 + .5 * (k % 2 == 0); o = K.block(f"dr{sd}{k}", (.016, .012, r), br, d, (-sd * .27 + sd * math.sin(a) * r / 2, .021, .92 + math.cos(a) * r / 2 * .9), (0, sd * a, 0), bevel=.004); L.append(o)
            for z in (.30, .42, .54, .92): L.append(K.block(f"dh{sd}{z}", (.54, .012, .016), br, d, (0, .021, z), bevel=.004))
            s.doors.append((d, sd, L)); s.walls["front"] += L
        cm = K.mat("ceilm", (120, 84, 52), .5); s.lamp = K.mat("lampm", (255, 226, 180), .5, emit=1.0); C = [K.block("ceil", (2.2, 2.2, .06), cm, loc=(0, 0, H + .03), bevel=0)]
        for x in (-.52, .52):
            for y in (-.5, .5): C.append(K.cyl(f"lp{x}{y}", .30, .30, .015, s.lamp, None, (x, y, H - .02), seg=48)); C.append(K.torus(f"lt{x}{y}", .31, .022, br, None, (x, y, H - .012), seg=48))
        s.walls["ceil"] = C
        # display over the door
        s.disp = K.empty("disp", e, (0, .048, 2.30)); s.walls["front"].append(K.block("dispb", (.44, .03, .20), br, s.disp, bevel=.014)); s.nums = {}
        for t in ("7", "6", "5", "4", "3", "2", "1", "L", "-1", "-9", "-47", "-208", "?", "??", "???", "13½"):
            im = Image.new("RGB", (512, 220), (7, 5, 4)); d = ImageDraw.Draw(im); d.text((256, 108), t, font=ImageFont.truetype(FONT, 190), fill=(255, 255, 255), anchor="mm")
            for y in range(0, 220, 7): d.line((0, y, 512, y), fill=(7, 5, 4), width=2)
            m = tex("num" + t, im, .3, emit=(255, 150, 40), coat=.5); glow(m, 5); s.nums[t] = quad("n" + t, .38, .163, m, s.disp, (0, .0165, 0), (0, 0, rad(180))); s.nums[t].hide_render = True; s.walls["front"].append(s.nums[t])
        s.show("7")
        # button panel on the right return, faces +Y (into the car)
        p = K.empty("panel", e, (.80, .044, 1.22)); p.rotation_euler = (0, 0, rad(180)); s.panel = p; q = [K.block("pl", (.29, .016, .82), br, p, bevel=.007), K.block("pl2", (.262, .012, .792), b2, p, (0, -.005, 0), bevel=.006)]
        for x in (-.128, .128):
            for z in (-.39, .39): q.append(K.sphere(f"scr{x}{z}", .006, br, p, (x, -.012, z), (1, .5, 1)))
        s.btn = {}
        for r in range(7):
            for c in (0, 1): s.button(str(13 - 2 * r + c), (-.078 + .156 * c, .10 - r * .066 + .0))
        s.button("L", (0, -.355)); s.button("13½", (0, .10), r=.029, col=(255, 150, 40))
        K.cyl("spk", .070, .070, .006, br, p, (0, -.008, .275), (rad(90), 0, 0), seg=48); hm = K.mat("hole", (6, 5, 5), .9)
        for i in range(5):
            for j in range(max(1, i * 6)): a = 2 * math.pi * j / max(1, i * 6); K.cyl(f"h{i}{j}", .0046, .0046, .002, hm, p, (i * .0128 * math.cos(a), -.0135, .275 + i * .0128 * math.sin(a)), (rad(90), 0, 0), seg=10)
        s.eye = K.mat("spkeye", (255, 60, 30), .4, emit=1.0); K.sphere("spkled", .006, s.eye, p, (.095, -.014, .345))
        def kids(o): return [o] + [q for c in o.children for q in kids(c)]
        s.walls["panel"] = [o for o in kids(p) if o.type == "MESH"]; s.wallset(())
        # lights
        s.L = {}; ar = lambda n, l, t, sz, c: s.L.__setitem__(n, K.area(l, t, 1, sz, c))
        ar("top", (0, .0, H - .06), (0, 0, 0), 1.3, (255, 214, 160)); ar("key", (-.6, -.9, 2.25), (.1, .3, 1.3), .5, (255, 224, 184)); ar("rim", (.75, .95, 2.3), (0, -.2, 1.3), .4, (160, 200, 255)); ar("red", (0, .2, H - .08), (0, 0, 0), .7, (255, 36, 20)); ar("red2", (-.95, .9, 1.9), (.2, -.2, 1.2), .3, (255, 60, 30))
        ar("door", (-.55, -2.3, 2.1), (.05, .4, 1.3), 1.0, (240, 226, 190)); ar("panel", (.62, -.55, 1.75), (.8, -1.05, 1.25), .22, (255, 214, 160)); ar("fill", (0, -1.4, 1.5), (0, .5, 1.3), 1.6, (190, 205, 235)); ar("slit", (0, -.93, 1.05), (0, .5, 1.25), .05, (214, 244, 236)); s.L["slit"].data.shape = "RECTANGLE"; s.L["slit"].data.size_y = 2.0; s.pt = K.point((.8, -.96, 1.32), 0, (255, 140, 40), .03)
        s.lights()

    def button(s, t, xz, r=.0235, col=(255, 190, 90)):
        e = K.empty("bt" + t, s.panel, (xz[0], -.012, xz[1])); br = BRASS(); K.torus("btr" + t, r * 1.12, .0036, br, e if t in ("L", "13½") else s.panel, (0, 0, 0) if t in ("L", "13½") else (xz[0], -.012, xz[1]), (rad(90), 0, 0), seg=36)
        o = K.cyl("btc" + t, r, r * .95, .014, K.mat("btblk", (26, 22, 20), .35), e, (0, 0, 0), (rad(90), 0, 0), seg=36); m = tex("btm" + t, label(t, fs=150 if len(t) < 3 else 116), .55 if t == "13½" else .3, emit=col, coat=0 if t == "13½" else .6); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0 if t == "13½" else .5; me = bpy.data.meshes.new("btf" + t); n = 36
        P = [(r * .93 * math.cos(a), 0, r * .93 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; me.from_pydata(P, [], [tuple(range(n))]); u = me.uv_layers.new()
        for i, (x, _, z) in enumerate(P): u.data[i].uv = (.5 + x / r * .5, .5 + z / r * .5)
        K._obj("btf" + t, me, e, (0, -.0145, 0), material=m); s.btn[t] = (e, m)

    def press(s, t, u, on): e, m = s.btn[t]; e.location.y = -.012 + .007 * u; glow(m, on)

    def show(s, t):
        for k, o in s.nums.items(): o.hide_render = k != t

    def wallset(s, cut):
        """Walls listed in cut are invisible to the camera (it may stand behind them) but still light and shade the scene."""
        for k, L in s.walls.items():
            for o in L: o.visible_camera = k not in cut

    def open(s, u):
        for d, sd, _ in s.doors: d.location.x = sd * (.29 + .555 * u)

    def lights(s, **k):
        v = dict(top=26, key=7, rim=7, red=0, red2=0, door=0, slit=0, panel=1.2, fill=1.5, lamp=2.6, pt=0); v.update(k)
        for n, o in s.L.items(): o.data.energy = v[n]; o.hide_render = v[n] <= 0
        s.pt.data.energy = v["pt"]; s.pt.hide_render = v["pt"] <= 0; glow(s.lamp, v["lamp"])


def self_arch(name, e, x, w, z0, z1, m):
    """Art-deco stepped arch line on a wall panel."""
    a = np.linspace(0, math.pi, 18); P = np.vstack([[(x - w, -.004, z0)], np.stack([x - w * np.cos(a), np.full(18, -.004), z1 - w + w * np.sin(a)], -1), [(x + w, -.004, z0)], ])
    T = A.tube(P, .0065, 8, ref=(0, 1, 0)); g = A.Mesh(name, T.shape[0], 8, m, e).set(T); return g.o


# ------------------------------------------------------------------ the hall
class Guest:
    """Elegant hotel guest without a face, walking on the hall floor (upright in hall space)."""
    def __init__(s, i, par, col, lady, hat, h=1.0):
        s.e = K.empty(f"g{i}", par); s.lady = lady; m = paint("gcoat", .8, bump=.3, sheen=.3); s.i = i; P = [(.05, .20), (.35, .17), (.8, .125), (1.0, .105), (1.2, .145), (1.38, .15), (1.46, .07)] if lady else [(.72, .16), (.85, .155), (1.05, .150), (1.25, .175), (1.42, .185), (1.50, .08)]
        P = np.array(P); z = np.linspace(P[0, 0], P[-1, 0], 30); r = np.interp(z, P[:, 0], P[:, 1]); a = np.linspace(0, 2 * np.pi, 40, endpoint=False); Q = np.array([np.stack([(r[k] + (.012 * np.sin(a * 9) * sm(z[k], .9, .1) if lady else 0)) * np.cos(a), .72 * (r[k] + (.012 * np.sin(a * 9) * sm(z[k], .9, .1) if lady else 0)) * np.sin(a), np.full(40, z[k])], -1) for k in range(30)])
        A.Mesh(f"g{i}b", 30, 40, m, s.e).set(Q).col(lin(col)); sk = K.mat("porc", (238, 226, 214), .28); K.cyl(f"g{i}n", .045, .04, .14, sk, s.e, (0, 0, 1.44)); s.hd = K.empty(f"g{i}h", s.e, (0, 0, 1.68)); K.sphere(f"g{i}hh", .125, sk, s.hd, (0, 0, 0), (.86, .95, 1.12), 4); hm = K.mat(f"ghat{hat}", hat, .5)
        if lady: K.sphere(f"g{i}hr", .13, K.mat("ghair" + str(i % 3), [(40, 26, 22), (190, 140, 70), (110, 40, 26)][i % 3], .4), s.hd, (0, .035, .025), (.95, .95, 1.08), 4); K.cyl(f"g{i}ht", .11, .09, .05, hm, s.hd, (.03, .0, .12), (rad(-10), rad(14), 0)); put(f"g{i}ft", curve([(.09, .02, .16), (.13, .05, .27), (.10, .12, .34)], 10), .014 * np.sin(np.linspace(.3, 3, 10)), hat, m, s.hd, m=8, flat=.3)
        else: K.cyl(f"g{i}br", .185, .185, .012, hm, s.hd, (0, 0, .075), seg=40); K.cyl(f"g{i}cr", .112, .122, .19, hm, s.hd, (0, 0, .08), seg=40); K.torus(f"g{i}bd", .114, .008, K.mat("gband", (150, 40, 40), .5), s.hd, (0, 0, .10))
        s.arm = [A.Mesh(f"g{i}a{k}", 12 + 6, 14, m, s.e).col(lin(col)) for k in (0, 1)]; s.hand = [K.sphere(f"g{i}hd{k}", .04, K.mat("glove", (240, 236, 228), .6), s.e, (0, 0, 0), (.8, .8, 1.2)) for k in (0, 1)]; s.leg = [] if lady else [A.Mesh(f"g{i}l{k}", 12 + 6, 14, m, s.e).col(lin((30, 28, 34))) for k in (0, 1)]; s.sho = [K.sphere(f"g{i}s{k}", .07, K.mat("gsho", (18, 16, 18), .2), s.e, (0, 0, 0), (.7, 1.7, .6)) for k in (0, 1)]

    def set(s, x, y, yaw, ph, look=(0, 0), step=1.0):
        s.e.location = (x, y, .02 * abs(math.sin(ph)) * step); s.e.rotation_euler = (0, 0, rad(yaw)); s.hd.rotation_euler = (rad(-look[1]), 0, rad(look[0]))
        for k, sd in enumerate((-1, 1)):
            w = math.sin(ph) * sd * step; S = V(sd * (.13 if s.lady else .17), 0, 1.38); h = S + V(sd * .08, -.03 + .20 * w, -.60 + .05 * abs(w)); s.arm[k].set(A.tube(curve([S, (S + h) / 2 + V(sd * .035, .04, 0), h], 12), np.linspace(.052, .034, 12), 14)); s.hand[k].location = tuple(h + V(0, 0, -.04))
            f = V(sd * .08, .25 * w, .05 + .08 * max(0, math.cos(ph) * sd) * step); s.sho[k].location = tuple(f + V(0, -.03, 0))
            if s.leg: s.leg[k].set(A.tube(curve([V(sd * .075, 0, .80), (V(sd * .075, 0, .80) + f) / 2 + V(0, -.05, 0), f + V(0, 0, .03)], 12), np.linspace(.082, .056, 12), 14))


def checker():
    im = Image.new("RGB", (1024, 4096), (232, 224, 208)); d = ImageDraw.Draw(im); q = 128
    for i in range(8):
        for j in range(32):
            if (i + j) % 2: d.rectangle((i * q, j * q, i * q + q, j * q + q), fill=(34, 60, 62))
    d.rectangle((342, 0, 682, 4096), fill=(140, 24, 34)); [d.rectangle((a, 0, a + 14, 4096), fill=(206, 158, 80)) for a in (356, 654)]
    for j in range(16): y = j * 256 + 128; d.polygon([(512, y - 84), (590, y), (512, y + 84), (434, y)], outline=(206, 158, 80), width=9)
    return im


class Hall:
    """Built upright in its own space (floor z=0), then turned over so that its ceiling meets the car floor."""
    LEN = 26.0

    def __init__(s, guests=9, hw=3.6):
        r = s.r = K.empty("hall", None, (0, -1.17, HH)); r.rotation_euler = (0, rad(180), 0); br = BRASS(); L = s.LEN; cr = K.mat("plast", (226, 208, 176), .7); tl = K.mat("hteal", (40, 104, 106), .55); wd = wood(); s.hw = hw
        f = quad("hfloor", 2 * hw, L, tex("hcheck", checker(), .16, coat=.4), r, (0, -L / 2, .001), (rad(-90), 0, 0)); K.block("hceil", (2 * hw, L, .1), cr, r, (0, -L / 2, HH + .05), bevel=0); K.block("hend", (2 * hw, .1, HH), tl, r, (0, -L, HH / 2), bevel=0)
        win = K.mat("hwin", (150, 236, 232), .5, emit=3.0)
        for sd in (-1, 1):
            K.block(f"hw{sd}", (.1, L, HH), tl, r, (sd * (hw + .05), -L / 2, HH / 2), bevel=0); K.block(f"hwb{sd}", (.08, L, 1.1), wd, r, (sd * hw, -L / 2, .55), bevel=.01); K.block(f"hwr{sd}", (.14, L, .06), br, r, (sd * hw, -L / 2, 1.13), bevel=.02); K.block(f"hcn{sd}", (.36, L, .3), cr, r, (sd * (hw - .12), -L / 2, HH - .15), bevel=.08)
            for i in range(7):
                y = -1.7 - i * 3.7; K.cyl(f"hc{sd}{i}", .24, .20, HH - .5, cr, r, (sd * (hw - .3), y, .25), seg=28); K.cyl(f"hcb{sd}{i}", .34, .28, .25, br, r, (sd * (hw - .3), y, 0), seg=28); K.cyl(f"hct{sd}{i}", .22, .40, .3, br, r, (sd * (hw - .3), y, HH - .55), seg=28)
                if i < 6:
                    yw = y - 1.85; o = K.block(f"hwn{sd}{i}", (.04, 1.35, 2.0), win, r, (sd * (hw - .01), yw, 2.45), bevel=0); c = K.cyl(f"hwc{sd}{i}", .675, .675, .04, win, r, (sd * (hw + .01) - (.02 if sd > 0 else -.02) - .02, yw, 3.45), (0, rad(90), 0), seg=40)
                    for z in (1.9, 2.6, 3.4): K.block(f"hwm{sd}{i}{z}", (.07, 1.4, .05), br, r, (sd * (hw - .04), yw, z), bevel=.01)
                    for q in (-.7, -.23, .23, .7): K.block(f"hwv{sd}{i}{q}", (.07, .05, 2.3), br, r, (sd * (hw - .04), yw + q, 2.6), bevel=.01)
        for i in range(1, 8): K.block(f"hbm{i}", (2 * hw, .22, .22), wd, r, (0, -1.7 - i * 3.7 + 1.85, HH - .1), bevel=.03)
        s.bulb = K.mat("hbulb", (255, 206, 130), .5, emit=14.0); cry = K.mat("hcry", (255, 236, 200), .08, emit=.5)
        for i in range(4):   # chandeliers
            y = -5.4 - i * 5.6; c = K.empty(f"ch{i}", r, (0, y, HH)); K.cyl(f"chr{i}", .025, .025, 1.0, br, c, (0, 0, -1.0)); K.sphere(f"chs{i}", .10, br, c, (0, 0, -1.05))
            for R, z, n in ((.95, -1.25, 14), (.55, -.95, 9)):
                K.torus(f"cht{i}{R}", R, .024, br, c, (0, 0, z), seg=48)
                for k in range(n): a = 2 * math.pi * k / n; x_, y_ = R * math.cos(a), R * math.sin(a); K.cyl(f"chc{i}{R}{k}", .016, .016, .12, K.mat("hcand", (250, 244, 230), .6), c, (x_, y_, z), seg=8); K.sphere(f"chb{i}{R}{k}", .034, s.bulb, c, (x_, y_, z + .155), (1, 1, 1.5), 2); K.sphere(f"chd{i}{R}{k}", .028, cry, c, (x_, y_, z - .07), (.7, .7, 1.7), 2)
            p = K.point((0, 0, 0), 130, (255, 196, 120), .5); p.parent = c; p.location = (0, 0, -1.3)
        # wall around the car door (on the hall side, up at the ceiling)
        dz = HH - 2.12
        for sd in (-1, 1): K.block(f"hdw{sd}", (hw - .56, .06, HH), tl, r, (sd * (hw + .56) / 2, .0, HH / 2), bevel=0); K.block(f"hdj{sd}", (.10, .10, 2.2), br, r, (sd * .64, -.05, HH - 1.06), bevel=.02)
        K.block("hdb", (1.3, .062, dz), tl, r, (0, 0, dz / 2), bevel=0); K.block("hdl", (1.5, .12, .12), br, r, (0, -.05, dz - .02), bevel=.03)
        cols = [(120, 30, 44), (30, 34, 52), (36, 88, 92), (54, 44, 60), (190, 150, 84), (34, 40, 44), (96, 60, 110), (60, 40, 34), (150, 66, 50)]
        s.G = [Guest(i, r, cols[i % 9], i % 2 == 0, [(210, 170, 90), (22, 20, 24), (230, 224, 210)][i % 3]) for i in range(guests)]; rn = np.random.RandomState(5); s.lane = [(-2.1 + 4.2 * ((i * .618) % 1), -3.6 - 15 * ((i * .37 + .1) % 1), 1 if i % 3 else -1, .75 + .3 * rn.rand(), rn.rand() * 6) for i in range(guests)]

    def set(s, t, still=0.0, look=0.0):
        """still 0..1 freezes the guests, look 0..1 makes them tilt their faces up to the car."""
        for g, (x, y, d, v, ph) in zip(s.G, s.lane):
            yy = y + d * v * t * (1 - still); g.set(x, yy, 180 if d > 0 else 0, ph + 4.6 * v * t * (1 - still), look=(0, 52 * look), step=1 - .9 * still)

    def stage(s, t, still, look):
        """The final tableau: guests stroll below the car, stop dead and tilt their blank faces up to it together."""
        P = [(-1.55, -6.6, 25), (1.45, -6.9, -30), (-2.5, -4.9, 60), (2.35, -4.7, -55), (-.85, -3.9, 15), (.95, -3.5, -10), (-1.9, -2.9, 40), (1.95, -2.7, -45), (.1, -5.2, 5)]
        for i, (g, (x, y, w)) in enumerate(zip(s.G, P)):
            m = t if t < .3 else .3; yw = (180 + w) - (w * .8 if 1 else 0) * still; a = math.radians(yw); g.set(x + math.sin(a) * .8 * (m - .3), y - math.cos(a) * .8 * (m - .3), yw, i * 1.3 + 5 * m, look=(0, 50 * look), step=1 - .85 * still)

    def on(s, v):
        def rec(o): o.hide_render = not v; [rec(c) for c in o.children]
        rec(s.r)

"""#14 v4 "5 Minutes Before Mom Gets Home": the message in the first frame, photo-real things (props.py), rigid-body physics (phys.py),
everything is pushed under the couch by hand, Mom sits down and it all comes back. Runs with render.py --look."""
import math
import random

import bpy
from mathutils import Euler, Matrix, Vector

import look as LOOK
import scenes3 as OLD
from phys import sim
from props import real
from scenes3 import CY, SY, TH, TY, WX, WZ, cheeks, crayon, cushions, fcam, focus, phone, pic_frame, puff, run_to, upd_view  # noqa: F401
from scenes import V, both, scene, sin
from tools.skit3d import kit as K, sets as Z, shot as H
from tools.skit3d.family import *  # noqa: F401,F403

cos = math.cos; TX = .60; YF = 1.32; HZ = .275      # coffee table x; couch front and hinge height of the skirt
PANX = (-.9, -.3, .3, .9)


# ---------------------------------------------------------------- room and cast
def home4(frame=False, crayon_on=True):
    """The scenes3 room; the couch stands on legs with a cloth skirt, the table is moved to the right, glossy wood floor."""
    h = OLD.home(frame=frame); empty("mh4"); D = bpy.data.objects
    for o in list(D):
        if o.name == "ctop" or o.name.startswith("cl") and o.name[2:3] in "-0." and o.type == "MESH": o.location.x += TX
    C = D["couch"]; M, Md = bpy.data.materials["couch_m"], bpy.data.materials["couch_d"]; D["couch_base"].hide_render = True; block("cb4", (2.4, .88, .15), Md, C, (0, 0, .35), bevel=.04)
    for x in (-1.24, 1.24):
        for y in (-.36, .36): cyl(f"cf{x}{y}", .025, .035, .13, mat("lk_wood", (120, 80, 50), .5), C, (x, y, 0), seg=16)
    for i, x in enumerate(PANX):
        e = empty(f"skh{i}", C, (x, YF - CY, HZ + .01)); n = 14; me = bpy.data.meshes.new("skp"); P = []; F_ = []
        for r in range(5):
            for q in range(n + 1): u = q / n; P.append(((u - .5) * .597, -.006 - .010 * abs(sin(u * math.pi * 4)) * (r / 4), -.262 * r / 4))
        for r in range(4):
            for q in range(n): a = r * (n + 1) + q; F_.append((a, a + 1, a + n + 2, a + n + 1))
        me.from_pydata(P, [], F_); o = K._obj(f"skp{i}", me, e, material=Md, smooth=True); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .008
    return h


def skirt(points=(), push=()):
    """Swing the skirt panels inwards over whatever is under the front edge. points: (x, y, z, r)."""
    for i, x in enumerate(PANX):
        a = 0
        for px, py, pz, r in points:
            if abs(px - x) > .29 + r * .8: continue
            for dy, dz in ((-r, 0), (0, r), (r, 0), (-.7 * r, .7 * r), (.7 * r, .7 * r)):
                d, h = py + dy - YF, HZ - (pz + dz)
                if d > 0 and h > -.02 and math.hypot(d, h) < .27: a = max(a, math.degrees(math.atan2(d, max(h, .01))))
        bpy.data.objects[f"skh{i}"].rotation_euler.x = rad(min(a, 86))


def lock(name, pts, w, th, M, parent):
    """One thick lock of hair along a curve, tapered at both ends."""
    n, m = 14, 10; P, F_ = [], []; q = [Vector(p) for p in pts]
    def B(u):
        L = q
        while len(L) > 1: L = [a.lerp(b, u) for a, b in zip(L, L[1:])]
        return L[0]
    for i in range(n + 1):
        u = i / n; c = B(u); T = (B(min(1, u + .02)) - B(max(0, u - .02))).normalized(); out = (c - Vector((0, 0, -.2))); N = (out - T * out.dot(T)).normalized(); S = T.cross(N); k = max(.05, math.sin(math.pi * min(1, .18 + u * .80)) ** .6)
        for j in range(m): a = 2 * math.pi * j / m; P.append(tuple(c + S * (w * k * cos(a)) + N * (th * k * sin(a))))
    for i in range(n):
        for j in range(m): F_.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
    me = bpy.data.meshes.new(name); me.from_pydata(P, [], F_); return K._obj(name, me, parent, material=M, smooth=True)


def mom4():
    """Mom with real-looking hair: swept locks around the face and a bun (our own shape)."""
    m = mom(); h = m.hat; M = mat("mom_hair4", (120, 58, 28), .35)
    for o in list(h.children): o.hide_render = True
    block("mh_cap", (.452, .452, .17), M, h, (0, .004, -.035), bevel=.075, seg=6); block("mh_back", (.45, .10, .40), M, h, (0, .185, -.18), bevel=.05, seg=5); R = random.Random(5); i = 0
    top = lambda x, y: (x, y, .062)
    for s in (-1, 1):
        for y, l in ((-.17, .30), (-.09, .37), (0, .40), (.09, .41), (.17, .41)): i += 1; lock(f"mhl{i}", [top(.03 * s, y * .6), (.27 * s, y, .09), (.262 * s, y - .01, -.12), (.232 * s, y - .02 * R.random(), -l)], .062, .026, M, h)
    for x1, z1, w in ((-.10, -.075, .05), (-.17, -.12, .055), (-.225, -.20, .045)): i += 1; lock(f"mhl{i}", [(.07, -.06, .065), (.03, -.27, .10), (x1 * .7, -.272, -.01), (x1, -.232, z1)], w, .024, M, h)
    for x1, z1, w in ((.15, -.06, .045), (.20, -.13, .05), (.228, -.21, .04)): i += 1; lock(f"mhl{i}", [(.07, -.06, .065), (.10, -.25, .09), (x1 * .9, -.27, .0), (x1, -.232, z1)], w, .024, M, h)
    for k in range(5): i += 1; x = -.18 + .09 * k; lock(f"mhl{i}", [top(x * .4, .05), (x, .27, .08), (x * 1.05, .262, -.14), (x, .235, -.40)], .062, .026, M, h)
    b = empty("mhbun", h, (.0, .05, .155)); sphere("mhb", .092, M, b, sub=4)
    for k in range(7):
        a = k * 2 * math.pi / 7; c = lambda d, r, z: (r * cos(a + d), r * sin(a + d), z); lk = lock(f"mhu{k}", [c(0, .03, .10), c(.5, .13, .085), c(1.1, .135, -.02), c(1.7, .085, -.085)], .042, .022, M, b)
    return m


def finish(n):
    """Materials of the new look, called by render.py after look.apply()."""
    D, B = bpy.data.objects, bpy.data.materials
    for k in ("rug", "rug2"):
        if D.get(k): D[k].hide_render = True
    def gloss(m, coat, cr=.08):
        b = [q for q in B[m].node_tree.nodes if q.type == "BSDF_PRINCIPLED"][0]; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = cr; return b
    if B.get("flw"): LOOK.photo(B["flw"], "laminate_floor_02", 2.4, rk=.62); gloss("flw", .35, .12)
    if B.get("couch_m"): LOOK.photo(B["couch_m"], "rough_linen", .26, (214, 200, 178), nk=1.4); LOOK.photo(B["couch_d"], "rough_linen", .26, (196, 180, 156), nk=1.4)
    if B.get("dtable"): gloss("dtable", .4, .1)
    for k, c in (("buddy_hood", (255, 122, 30)), ("buddy_hood_d", (222, 92, 16)), ("mom_hood", (26, 158, 150)), ("mom_hood_d", (16, 122, 118)), ("buddy_pants", (40, 66, 140)), ("mom_pants", (58, 58, 84))):
        if B.get(k): LOOK.photo(B[k], "rough_linen", .16, c, nk=.55)
    if B.get("skin"): b = gloss("skin", .22, .22); b.inputs["Base Color"].default_value = LOOK.lin((255, 214, 170)); b.inputs["Roughness"].default_value = .38
    if B.get("shoe"): gloss("shoe", .3, .15)
    if B.get("mom_hair4"):
        t = LOOK.T(B["mom_hair4"]); g = t.noise(t.map((55, 55, 5)), 1.6, 5, .6); t.out(t.ramp(g, (.30, (74, 28, 12)), (.52, (134, 60, 26)), (.74, (196, 104, 50))), .34); t.bump(g, .5, .006); gloss("mom_hair4", .25, .2)
    if B.get("mhdoor"): gloss("mhdoor", .3, .12)
    bpy.context.scene.view_settings.exposure = .30


# ---------------------------------------------------------------- things
def table_things():
    """Real things on the coffee table: (empty, location, euler, mass, friction, bounce)."""
    z = TH + .003; return [(real("pizza", "o_pizza", .92), (TX + .02, TY + .02, z), (0, 0, 0), .35, .4, .05), (real("cola", "o_cola"), (TX + .33, TY - .08, z), (0, 0, 10), .06, .35, .2), (real("orange", "o_orange"), (TX + .41, TY + .09, z), (0, 0, -20), .06, .35, .2), (real("lemon", "o_lemon"), (TX - .215, TY - .12, z), (0, 0, 40), .05, .3, .2), (real("chips", "o_chips", .92), (TX - .40, TY - .12, z + .085), (-88, 0, 8), .05, .4, .05), (real("cup", "o_cup", .85), (TX + .30, TY + .05, z), (0, 0, 30), .10, .4, .1)]


FLOOR = [("laundry", .64, (-.62, -.95, 0), (0, 0, 30), .5), ("folded", .82, (-.36, -.30, 0), (0, 0, 20), .4), ("clothes", .62, (-.80, -.42, 0), (0, 0, 70), .3), ("soccer", .92, (-.88, -.05, 0), (0, 20, 0), .25), ("teddy", .80, (-.50, .22, .10), (-90, 0, 24), .25), ("bagfull", .56, (-.26, -.72, 0), (0, 0, -20), .4), ("socko", .85, (-.42, .64, .05), (90, 0, 40), .05), ("chips", .85, (-.95, .38, .075), (-86, 0, -24), .06)]


def floor_things(k=""):
    return [(real(p, f"g{k}_{i}", s), (x, y, z + .004), r, m, .32, .25 if p == "soccer" else .02) for i, (p, s, (x, y, z), r, m) in enumerate(FLOOR)]


PX = -.60


def hands_y(t):
    """Front of his hands while he bulldozes the mess to the couch (both shots use the same run)."""
    return -1.62 + 3.0 * math.sin(math.pi / 2 * seg(t, -.10, 2.55)) ** 1.25 - .24 * math.sin(math.pi * seg(t, 1.98, 2.36)) ** 2 - .42 * ez(t, 2.60, 2.85)


def push():
    I = floor_things(); hand = lambda sx: ((.17, .10, .20), lambda t: ((PX + sx * .23, hands_y(t) - .03, .11), (0, 0, 0)))
    return sim("push", I, [hand(-1), hand(1), ((.34, .05, .15), lambda t: ((PX, hands_y(t) - .10, .09), (0, 0, 0))), ((1.25, .06, .16), lambda t: ((PX, hands_y(t) - .20, .10), (0, 0, 0))), ((.05, 1.0, .16), lambda t: ((PX - .60 + .10 * seg(t, 0, 1.6), hands_y(t) + .30, .10), (0, 0, 0))), ((.05, 1.0, .16), lambda t: ((PX + .60 - .10 * seg(t, 0, 1.6), hands_y(t) + .30, .10), (0, 0, 0)))], [((2.6, .9, .1), (0, 1.78, .325), (0, 0, 0)), ((2.8, .1, .5), (0, 2.28, .25), (0, 0, 0)), ((.1, .9, .5), (-1.27, 1.78, .25), (0, 0, 0)), ((.1, .9, .5), (.32, 1.78, .25), (0, 0, 0))], dur=4.0, pre=12)


def crawl(b, t, extra=None, face="worried"):
    """On his knees behind the pile, arms straight, pushing."""
    y = hands_y(t); v = seg(t, .0, .15) * (1 - ez(t, 2.45, 2.6)); s = sin(2 * math.pi * 2.6 * t) * v
    p = dict(x=PX, y=y - .50, z=-.17 + .02 * abs(s), rz=180, ground=False, lean=60, nod=-34, turn=5 * s, side=3 * s, lL=(20 * s, 88 + 14 * max(0, s)), lR=(-20 * s, 88 + 14 * max(0, -s)), aL=(60, 0, 10), aR=(60, 0, 10), expr=face, look=(0, .1)); p.update(extra or {})
    act(b, [(0, p)], t); upd_view(); H.reach(b, "L", (PX + .23, y - .03, .085), guess=(60, 0, 20)); H.reach(b, "R", (PX - .23, y - .03, .085), guess=(60, 0, 20))


def under(play, extra=()):
    r = {"laundry": .10, "folded": .07, "clothes": .05, "soccer": .097, "teddy": .09, "bagfull": .10, "socko": .05, "chips": .07}
    return [(e.location.x, e.location.y, r[FLOOR[i][0]], r[FLOOR[i][0]]) for i, e in enumerate(play.E)] + list(extra)


def openbag():
    """Big black bin bag standing open: pleated rim, creased shiny plastic."""
    from mathutils import noise as N
    M = mat("bag4", (12, 12, 14), .2, spec=.7); t = LOOK.T(M); n = t.noise(t.map(), 11, 6, .62); t.b.inputs["Base Color"].default_value = LOOK.lin((13, 13, 16)); t.b.inputs["Roughness"].default_value = .24; t.bump(n, .75, .02); t.b.inputs["Coat Weight"].default_value = .4; t.b.inputs["Coat Roughness"].default_value = .1
    nr, na = 70, 260; prof = [(0, .22), (.012, .272), (.07, .285), (.16, .290), (.27, .275), (.35, .255), (.40, .262), (.43, .272), (.415, .284), (.37, .278)]; P, F_ = [], []
    def pr(u):
        x = u * (len(prof) - 1); i = min(int(x), len(prof) - 2); f = x - i; return prof[i][0] + (prof[i + 1][0] - prof[i][0]) * f, prof[i][1] + (prof[i + 1][1] - prof[i][1]) * f
    for i in range(nr + 1):
        z, r = pr(i / nr)
        for j in range(na):
            a = 2 * math.pi * j / na; c, s = cos(a), sin(a); f = .020 * N.noise((c * 4.2, s * 4.2, z * 1.2)) + .024 * (.5 - abs(N.noise((c * 7, s * 7, z * 5 + 7)))) + .020 * (.4 - abs(N.noise((c * 13, s * 13, z * 13)))) + .010 * (.4 - abs(N.noise((c * 26, s * 26, z * 26)))); f *= .6 + 1.0 * min(1, z / .25); P.append(((r + f) * c, (r + f) * .92 * s, z + .05 * N.noise((c * 2.2, s * 2.2, 3)) * (z / .43) ** 2))
    for i in range(nr):
        for j in range(na): F_.append((i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j))
    F_.append(tuple(range(na))[::-1]); me = bpy.data.meshes.new("bag4"); me.from_pydata(P, [], F_); e = empty("bag4e"); K._obj("bag4m", me, e, material=M, smooth=True); return e


# ---------------------------------------------------------------- the shots
def iphone(name="ip"):
    """A modern smartphone like everyone's (no logo): titanium frame, black bezel, pill camera, lock screen with Mom's text. Faces -Y."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    o = empty(name); W, H_ = .206, .4315; ti = mat("ipti", (150, 146, 140), .28, metal=1.0); gl = mat("ipgl", (4, 4, 6), .08, spec=.8)
    block(name + "b", (W, .022, H_), ti, o, bevel=.0108, seg=6); D = bpy.data.objects[name + "b"].data
    def rr(n, w, h, r, d, M, y):
        import bmesh
        P = [(sx * (w / 2 - r) + r * cos(rad(a)), sz * (h / 2 - r) + r * sin(rad(a))) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in range(a0, a0 + 91, 6)]; k = len(P); me = bpy.data.meshes.new(n); me.from_pydata([(x, y, z) for x, z in P] + [(x, y + d, z) for x, z in P], [], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return K._obj(n, me, o, material=M)
    bpy.data.objects.remove(bpy.data.objects[name + "b"]); f = rr(name + "f", W, H_, .034, .022, ti, -.011); m = f.modifiers.new("b", "BEVEL"); m.width = .004; m.segments = 4; m.limit_method = "ANGLE"; bpy.ops.object.select_all(action="DESELECT"); rr(name + "g", W - .007, H_ - .007, .031, .004, gl, -.0122)
    for z, h in ((.115, .030), (.072, .030), (.155, .016)): block(f"{name}k{z}", (.004, .008, h), ti, o, (-W / 2 - .001, 0, z), bevel=.0015, seg=2)
    block(name + "kr", (.004, .008, .05), ti, o, (W / 2 + .001, 0, .085), bevel=.0015, seg=2); w, h = 1200, 2602
    def paint(_, im):
        I = lambda n, z: ImageFont.truetype(f"/usr/share/fonts/opentype/inter/{n}.otf", z); x, y = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))   # our own flowing wallpaper
        A = np.zeros((h, w, 3)); A[:] = (34, 20, 92); lay = [(.30, .10, 1.6, .4, (70, 40, 190), (120, 60, 230)), (.46, .09, 1.3, 2.2, (236, 62, 140), (255, 98, 96)), (.62, .08, 1.7, 4.0, (255, 120, 60), (255, 190, 80)), (.80, .07, 1.2, 1.2, (40, 170, 235), (90, 90, 245))]
        for c, a, fr, ph, c1, c2 in lay:
            e = c + a * np.sin(x * math.pi * fr + ph) + .05 * np.sin(x * 9 * fr / 2 + ph * 2) * .4; k = 1 / (1 + np.exp(-(y - e) * 260)); g = np.clip((y - e) / .22, 0, 1)[..., None]; col = np.array(c1) * (1 - g) + np.array(c2) * g; sh = np.exp(-np.clip(e - y, 0, 1) / .018) * (y < e) * .35; A = A * (1 - sh[..., None]); A = A * (1 - k[..., None]) + col * k[..., None]
        B = Image.fromarray(A.clip(0, 255).astype("uint8")).convert("RGBA"); wh = (255, 255, 255, 255); d = ImageDraw.Draw(B)
        d.text((600, 700), "Friday, June 5", font=I("InterDisplay-SemiBold", 74), fill=wh, anchor="mm"); d.text((600, 890), "4:55", font=I("InterDisplay-SemiBold", 300), fill=wh, anchor="mm")
        bx = (44, 1170, 1156, 1480); m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle(bx, 78, fill=255); fr = Image.blend(B.filter(ImageFilter.GaussianBlur(46)), Image.new("RGBA", (w, h), (250, 246, 250, 255)), .74); so = m.filter(ImageFilter.GaussianBlur(26)).point(lambda v: v * 60 // 255); B.paste((0, 0, 0, 255), (0, 10), so); B.paste(fr, (0, 0), m); d = ImageDraw.Draw(B)
        ic = Image.new("RGBA", (170, 170)); q = ImageDraw.Draw(ic); [q.line((0, r, 170, r), fill=(int(98 - 60 * r / 170), int(236 - 34 * r / 170), int(110 - 50 * r / 170), 255)) for r in range(170)]; q.ellipse((28, 34, 142, 126), fill=wh); q.polygon([(48, 108), (40, 140), (82, 120)], fill=wh); im_ = Image.new("L", (170, 170), 0); ImageDraw.Draw(im_).rounded_rectangle((0, 0, 169, 169), 40, fill=255); B.paste(ic, (84, 1240), im_)
        d.text((292, 1276), "MOM", font=I("Inter-Bold", 76), fill=(12, 12, 16, 255), anchor="lm"); d.text((1108, 1276), "now", font=I("Inter-Regular", 54), fill=(110, 106, 116, 255), anchor="rm"); d.text((292, 1376), "I'll be home in 5 min", font=I("Inter-SemiBold", 76), fill=(18, 18, 24, 255), anchor="lm")
        for cx in (190, 1010): d.ellipse((cx - 75, 2300, cx + 75, 2450), fill=(24, 20, 44, 255))
        d.rounded_rectangle((176, 2340, 204, 2412), 8, fill=wh); d.polygon([(166, 2336), (214, 2336), (204, 2362), (176, 2362)], fill=wh); d.rounded_rectangle((968, 2350, 1052, 2408), 12, fill=wh); d.rectangle((994, 2338, 1026, 2352), fill=wh); d.ellipse((990, 2358, 1030, 2398), fill=(24, 20, 44, 255)); d.rounded_rectangle((400, 2550, 800, 2564), 7, fill=wh)
        d.text((92, 100), "", font=I("Inter-Bold", 50), fill=wh); d.rounded_rectangle((420, 46, 780, 150), 52, fill=(0, 0, 0, 255)); d.ellipse((700, 72, 752, 124), fill=(16, 18, 34, 255)); d.text((210, 98), "4:55", font=I("Inter-Bold", 54), fill=wh, anchor="mm")
        for i in range(4): d.rounded_rectangle((892 + 22 * i, 116 - 13 * (i + 1), 908 + 22 * i, 118), 4, fill=wh)
        d.rounded_rectangle((1010, 74, 1090, 118), 12, outline=wh, width=5); d.rounded_rectangle((1019, 83, 1068, 109), 5, fill=wh); d.rounded_rectangle((1094, 88, 1101, 104), 3, fill=wh)
        c = Image.new("L", (w, h), 0); ImageDraw.Draw(c).rounded_rectangle((0, 0, w - 1, h - 1), 164, fill=255); K_ = Image.new("RGBA", (w, h), (4, 4, 6, 0)); K_.paste(B, (0, 0), c); im.paste(K_)
    t = Z._tex_plane(name + "s", Z._img(name + "i", w, h, paint), W - .013, (W - .013) * h / w, o, (0, -.01245, 0)); m = t.data.materials[0].node_tree; P = m.nodes["Principled BSDF"]; tx = [n for n in m.nodes if n.type == "TEX_IMAGE"][0]; m.links.new(tx.outputs["Color"], P.inputs["Emission Color"]); m.links.new(tx.outputs["Alpha"], P.inputs["Alpha"]); [m.links.remove(l) for l in list(P.inputs["Base Color"].links)]; P.inputs["Base Color"].default_value = (.004, .004, .006, 1); P.inputs["Emission Strength"].default_value = 1.3; P.inputs["Roughness"].default_value = .12; P.inputs["Specular IOR Level"].default_value = .015; return o


focus("m4_msg", (-.5, .6, 1.2))
@scene([], [(0.0, "s_ding", -3), (0.12, "s_buzz", -20)])
def m4_msg():
    """Frame one is the message."""
    home4(); b = buddy(); ph = iphone(); C = fcam(lambda t: (-.5, .235 + .03 * ez(t, 0, .7), 1.2), (-.5, .6, 1.2), 30); block("thumb", (.075, .06, .16), mat("skin", K.SKIN, .45), None, (-.415, .574, 1.045), rot=(0, rad(-24), 0), bevel=.03, seg=6)
    def upd(t):
        act(b, [(0, dict(x=-.5, y=3.5))], t); s = .004 * sin(75 * t) * (t < .5); ph.location = (-.508 + s, .6, 1.182); ph.rotation_euler = (rad(3), rad(3.5), rad(-5)); C(t)
    return upd


focus("m4_face", (-.8, 1.5, 1.0))
@scene([(0.18, "b_yelp", "b", -3)], [(0.10, "s_reveal", -12), (0.48, "s_blanket", -4)])
def m4_face():
    """The face falls apart at once, and he is already getting up."""
    home4(); b = buddy(); L = lie(b, -.36, 1.5, COUCH + .02, 90); ph = phone(); pc = real("pop", "pc", .8); pc.location = (-.62, .96, 0); r = real("remote", "rm"); r.location = (-.30, 1.02, .004); r.rotation_euler = (0, 0, .7); c = K.camera((-.7, 1.5, 2.1), (-.7, 1.5, 0), 30)
    bk = [(0, dict(L, expr="bored", look=(.8, .2), tilt=9, turn=12, nod=-4, aL=(15, 30, 20), aR=(74, 6, 72))), (.10, dict(expr="pain")), (.20, dict(expr="shock", nod=16, look=(.7, 0), turn=12, tilt=9, _e="out")), (.45, dict(look=(.7, 0), turn=12, tilt=9, nod=16)), (.58, dict(look=(0, 0), turn=0, tilt=0, nod=26, aL=(60, 40, 60)))]
    def upd(t):
        k = ez(t, .18, .28); act(b, bk, t); ph.location = V((-.62, 1.79, 1.20 + .03 * k)); ph.rotation_euler = Euler((rad(66), 0, rad(74)), "XYZ"); ph.scale = (.9,) * 3; H.reach(b, "R", ph.location + V((.16, .0, -.02)))
        c.location = V((-.70, 1.50, 2.10 - .16 * k - .10 * ez(t, .5, .9))) + V((sin(70 * t), sin(90 * t), 0)) * .012 * math.exp(-6 * max(0, t - .18)) * (t > .18); c.rotation_euler = (0, 0, rad(103))
    return upd


focus("m4_up", (-.4, 1.3, .9))
@scene([(0.55, "b_uhoh2", "b", -6)], [(0.0, "s_spring", -3), (0.05, "s_thump", -9), (0.26, "s_swish2", -10)])
def m4_up():
    """Bolt upright. Look left, look right: the mess."""
    home4(); b = buddy()
    for e, l, r, *_ in table_things() + floor_things(): e.location = l; e.rotation_euler = [rad(x) for x in r]
    pc = real("pop", "pc", .8); pc.location = (.12, 1.45, COUCH); C = fcam(lambda t: (.04 - .08 * ez(t, .2, 1.1), -1.66, 1.22), (-.04, 1.0, .60), 23)
    bk = [(0, dict(SIT, x=-.5, y=SY, z=seat(COUCH), lean=-24, expr="shock", nod=-10, aL=(40, 30, 40), aR=(40, 30, 40))), (.14, dict(lean=10, nod=4, _e="out")), (.24, dict(lean=4, turn=0, look=(0, -.2))), (.36, dict(turn=38, look=(.9, -.5), aL=(20, 14, 40), aR=(20, 14, 40))), (.55, dict(turn=38)), (.70, dict(turn=-38, look=(-.9, -.6))), (.9, dict(turn=-36, lean=4)), (1.05, dict(turn=0, lean=26, look=(0, 0), aL=(-40, 20, 30), aR=(-40, 20, 30)))]
    def upd(t): act(b, bk, t, lambda t, s: dict(z=s["z"] + .10 * math.sin(math.pi * seg(t, 0, .2)))); cushions(0, .02 * sin(30 * t) * math.exp(-9 * t)); C(t)
    return upd


focus("m4_table", (.3, .45, .7))
@scene([(0.66, "b_hup2", "b", -11)], [(0.0, "s_steps2", -12), (0.46, "s_tabsweep", 0), (1.02, "s_canfall", -5), (1.60, "s_bag", -1)])
def m4_table():
    """He runs in with a bin bag and clears the table with one arm; everything falls in by its own weight."""
    home4(); b = buddy(); bg = openbag(); I = table_things(); BX, BY = TX - .575 - .275, TY + .02; LFT = 1.62; Y = .88
    hx = lambda t: TX + .62 - 1.24 * (.7 * seg(t, .42, 1.46) + .3 * ez(t, .42, 1.46)); ring = [((.16, .012, .44), (BX + .245 * cos(a), BY + .225 * sin(a), .22), (0, 0, math.degrees(a) + 90)) for a in [k * math.pi / 6 for k in range(12)] if cos(a) < .75]
    play = sim("table", I, [((.10, .46, .20), lambda t: ((hx(t), TY + .02, TH + .105 + (.5 if t < .36 else 0)), (0, 0, 0)))], [((1.15, .5, .05), (TX, TY, TH - .026), (0, 0, 0)), ((.03, .5, .40), (TX - .56, TY, .21), (0, 0, 0)), ((1.2, .01, .16), (TX, TY - .215, TH + .05), (0, 0, 0)), ((1.2, .01, .16), (TX, TY + .265, TH + .05), (0, 0, 0)), ((.012, .56, .80), (BX - .27, BY, .82), (0, 0, 0)), *ring], dur=2.2, pre=8)
    C = fcam(lambda t: (.30 - .20 * ez(t, .8, 1.5), -1.36, 1.06), lambda t: (.46 - .40 * ez(t, .62, 1.4), .45, .60), 26); x = lambda t: TX + 1.02 - .67 * ez(t, -.12, .36) - .98 * (.6 * seg(t, .46, 1.42) + .4 * ez(t, .46, 1.42)) - 1.9 * seg(t, 1.74, 2.1) ** 1.5
    bk = [(0, dict(y=Y, rz=-52, expr="worried", lean=12, look=(-.6, -.5))), (.34, dict(rz=0, lean=32, turn=-18)), (.42, dict(expr="angry", lean=36)), (1.42, dict(lean=38, expr="angry", look=(-.7, -.7))), (1.62, dict(lean=14, expr="worried", rz=-30, look=(-.8, -.5))), (1.78, dict(rz=-80, lean=16))]
    def upd(t):
        X = x(t); run = t < .34 or t > 1.72; w = H.walk(t, 2.6, 40, .05) if run else H.walk(t, 1.5, 14, 0); act(b, bk, t, lambda t, s: dict({k: v for k, v in w.items() if k[0] == "l" or k == "z"}, x=X)); play(t)
        lift = V((X - x(1.72), .22 * ez(t, 1.62, 1.8), .16 * ez(t, 1.60, 1.76))) if t > 1.6 else V((0, 0, 0)); lift.x = min(0, lift.x); k0 = 1 - ez(t, -.05, .30); inn = V((k0 * 1.45, .50 * (1 - ez(t, .12, .34)), .10 * k0)); bg.location = V((BX, BY, .002)) + lift + inn; s = 1 + .012 * sin(28 * t) * (1.0 < t < 1.6); bg.scale = (s, s, 1 - .04 * ez(t, 1.6, 1.75))
        if t > 1.52:
            for e, (q, _) in zip(play.E, play.R[46]):
                if math.hypot(q[0] - BX, q[1] - BY) < .27:
                    k = ez(t, 1.52, 1.70); d = V((e.location.x - BX, e.location.y - BY, 0)); e.location.z -= k * max(0, e.location.z - .33); e.location -= d * (k * max(0, 1 - .15 / max(d.length, .01))); e.location += lift
        t > 1.55 and (H.reach(b, "L", bg.location + V((.02, .27, .42))), H.reach(b, "R", bg.location + V((.26, .10, .42))))
        if .34 < t < 1.55: H.reach(b, "R", (hx(t) + .03, TY + .12, TH + .13), guess=(60, -10, 20)); H.reach(b, "L", (hx(t) + .16, TY + .16, TH + .12), guess=(60, -10, 20))
        C(t)
    return upd


focus("m4_push", (-.6, -.2, .4))
@scene([(0.55, "b_grr", "b", -10)], [(0.0, "s_slide", 0)])
def m4_push():
    """Down on his knees: both hands bulldoze the whole mess across the floor."""
    home4(); b = buddy(); play = push(); K.area((-1.6, 1.0, 2.3), (-.6, -.6, .5), 70, 1.2, (255, 240, 222)); block("wfront", (6, .1, 5), bpy.data.materials["wlm"], loc=(0, -3.5, 2.5), bevel=0); block("skf", (6, .05, .14), bpy.data.materials["white"], loc=(0, -3.43, .07), bevel=.01, seg=1); LOOK.model("hanging_picture_frame_02", (-.1, -3.42, 1.35), 2.0, 180); C = fcam(lambda t: (-1.66 + .10 * seg(t, 0, 2), 1.29, .54), lambda t: (-.62, hands_y(t + .3) * .6 - .1, .46 - .10 * seg(t, .6, 1.25)), 24)
    def upd(t): play(t + .3); crawl(b, t + .3, face="worried" if t < .55 else "angry"); skirt(under(play)); C(t, .004)
    return upd


OFF = 1.5
focus("m4_under", (-.6, 1.1, .3))
@scene([(0.55, "b_hup2", "b", -9), (1.26, "b_sigh", "b", -10)], [(0.0, "s_stuffin", -1), (0.86, "s_thump", -7), (1.10, "s_flap", -2)])
def m4_under():
    """In it all goes, under the couch, by hand. The skirt falls shut."""
    home4(); b = buddy(); play = push(); K.area((-2.3, .1, 2.2), (-.6, .9, .4), 60, 1.2, (255, 240, 222)); C = fcam(lambda t: (-2.36, .98 - .40 * ez(t, 1.06, 1.38), .30 + .30 * ez(t, 1.06, 1.38)), lambda t: (-.62, 1.02 - .54 * ez(t, 1.06, 1.38), .44 + .18 * ez(t, 1.06, 1.38)), 27)
    def upd(t):
        T = t + OFF; play(T); y = hands_y(T)
        for e in play.E: e.location.y += ez(t, .45, 1.0) * max(0, 1.56 - e.location.y)
        k = ez(t, 1.08, 1.36); crawl(b, T, dict(lean=60 - 48 * k, nod=-34 + 34 * k, rz=180 + 95 * k, turn=58 * (1 - k), z=-.17, look=(0, 0)), "angry" if t < .9 else ("worried" if t < 1.30 else "relief"))
        if k > .02: act(b, [(0, dict(x=PX, y=y - .50, z=-.17, rz=180 + 95 * k, ground=False, lean=60 - 48 * k, nod=-34 + 40 * k, lL=(0, 88), lR=(0, 88), aL=(62 - 40 * k, 6, 10 + 30 * k), aR=(62 - 40 * k, 6, 10 + 30 * k), expr="worried" if t < 1.30 else "relief"))], t)
        skirt(under(play, [(PX - .23, y - .02, .13, .08), (PX + .23, y - .02, .13, .08)] if k < .3 else ())); C(t, .006 * (t < 1.0))
    return upd


focus("m4_gulp", (.5, .3, 1.2))
@scene([], [(0.02, "s_swish2", -14), (0.30, "s_popfall", 0), (0.72, "s_gulp", -4), (1.10, "s_chewfull", -3), (1.45, "b_mmph", -10)])
def m4_gulp():
    """The last evidence: the whole box of popcorn at once."""
    home4(); b = buddy(); ck = cheeks(b); bx = real("popbox", "pb", 1.12); fl = real("popfill", "pf4", 1.12); fl.parent = bx; X, Y = -.42, .50; C = fcam((X + .02, -1.02, 1.2), lambda t: (X, .5, 1.12 - .03 * ez(t, .9, 1.2)), 30); rnd = random.Random(2)
    FP = [(real(f"kern{i % 3}", f"fl{i}", .95), rnd.uniform(.40, .95), V((rnd.uniform(-.7, .7), rnd.uniform(-.8, -.2), rnd.uniform(.2, 1.1))), rnd.uniform(4, 11)) for i in range(26)]; Hh = .36 * 1.12
    bk = [(0, dict(x=X, y=Y, z=-.75, expr="shock", look=(0, -.9), nod=8)), (.14, dict(z=0, _e="out")), (.24, dict(expr="chomp", nod=6)), (.40, dict(nod=-24, lean=-10, expr="chomp")), (.94, dict(nod=-26, lean=-12)), (1.06, dict(nod=4, lean=2, expr="full", look=(0, 0))), (1.30, dict(turn=-24, look=(-1, 0))), (1.48, dict(turn=0, look=(0, 0))), (1.7, dict(turn=30, look=(1, 0)))]
    def upd(t):
        cr = 1 - ez(t, 0, .18); act(b, bk, t, lambda t, s: dict(nod=s["nod"] + 1.8 * sin(26 * t) * (t > 1.06), lL=(55 * cr, 70 * cr), lR=(55 * cr, 70 * cr))); upd_view(); u = ez(t, .24, .42) * (1 - ez(t, .94, 1.08)); m = b.neck.matrix_world @ V((0, -.23, .15)); f = b.spine.matrix_world @ V((0, -.40, .12))
        a = rad(116 * u); ax = V((0, sin(a), cos(a))); bx.location = f.lerp(m - ax * Hh + V((0, -.02, .045)), u); bx.rotation_euler = (-a, 0, 0); fl.location = (0, 0, -.16 * ez(t, .40, .72)); show(fl, t < .74)
        both(b, bx.location + ax * .15, .112); puff(ck, .3 + .7 * ez(t, .5, .9) if t > .46 else 0)
        for o, t0, v, w in FP: q = max(0, t - t0); show(o, t > t0); o.location = m + V((0, -.06, .02)) + v * q + V((0, 0, -4.9 * q * q)); o.rotation_euler = (w * q, w * q * .7, w)
        C(t)
    return upd


focus("m4_wall", (-1.8, 2.1, 1.1))
@scene([], [(0.10, "s_steps2", -11), (0.32, "b_mmph", -10), (0.58, "s_swish2", -14), (0.70, "s_hang", 0), (1.00, "s_creaksoft", -3)])
def m4_wall():
    """BUDDY WAS HERE, in crayon. Not any more."""
    OLD.home = _orig_home; u = _wall3(); empty("mh4"); return lambda t: u(t + .10)


_orig_home = OLD.home; _wall3 = OLD.SC["mh_wall"][0]


focus("m4_window", (0, .7, 1.2))
@scene([], [(0.0, "s_carin", -4), (0.50, "s_honk", -5), (0.72, "b_mmph", -8)])
def m4_window():
    """Over his shoulder: Mom's car pulls up outside. He turns around."""
    w0 = bpy.context.scene.world or bpy.data.worlds.new("w"); bpy.context.scene.world = w0; w0.use_nodes = True; nt = w0.node_tree; nt.nodes.clear(); o_ = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground"); im = nt.nodes.new("ShaderNodeTexEnvironment"); mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord"); im.image = bpy.data.images.load(str(LOOK.TEX / "h" / "stuttgart_suburbs_4k.hdr"), check_existing=True); mp.inputs["Rotation"].default_value = (0, 0, rad(-140)); nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], im.inputs[0]); nt.links.new(im.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o_.inputs[0]); bg.inputs[1].default_value = 3.2
    K.sun((52, 0, -40), 2.2, 6); K.area((-1.2, -1.7, 2.6), (0, .6, 1.1), 130, 1.4, (255, 240, 220)); empty("mh4"); W = mat("wlwin", (92, 138, 158), .95); Wh = mat("white", (248, 248, 246), .5); block("wfl", (6, 5, .1), mat("flw", (200, 160, 110), .5), loc=(0, -1.4, -.05), bevel=0); block("wsk", (5, .05, .14), Wh, loc=(0, 1.085, .07), bevel=.01, seg=1); w, z0, z1 = .86, .74, 2.05
    for n, d, l in (("a", (2 * w, .2, z0), (0, 1.2, z0 / 2)), ("b", (2 * w, .2, 2), (0, 1.2, z1 + 1)), ("c", (2, .2, 4), (-w - 1, 1.2, 2)), ("d", (2, .2, 4), (w + 1, 1.2, 2))): block("ww" + n, d, W, loc=l, bevel=0)
    for n, d, l in (("a", (2 * w + .16, .30, .07), (0, 1.16, z0)), ("b", (2 * w + .16, .26, .07), (0, 1.18, z1)), ("c", (.07, .26, z1 - z0), (-w, 1.18, (z0 + z1) / 2)), ("d", (.07, .26, z1 - z0), (w, 1.18, (z0 + z1) / 2)), ("e", (.035, .06, z1 - z0), (0, 1.24, (z0 + z1) / 2))): block("wn" + n, d, Wh, loc=l, bevel=.01, seg=1)
    for s in (-1, 1):
        for k in range(4): block(f"wc{s}{k}", (.09, .07, 1.7), mat("curt", (240, 230, 214), .9), loc=(s * (w - .02 + .08 * k), 1.02 - .03 * (k % 2), 1.40), bevel=.03)
    car = real("suv", "suv"); sm = car.children[0]
    for q in sm.material_slots:
        if q.material.name.startswith("dust_body"):
            B = [n for n in q.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]; B.inputs["Base Color"].default_value = LOOK.lin((176, 14, 22)); B.inputs["Metallic"].default_value = .35; B.inputs["Roughness"].default_value = .28; B.inputs["Coat Weight"].default_value = 1; B.inputs["Coat Roughness"].default_value = .03
        if "glass" in q.material.name:
            B = [n for n in q.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]; [B.inputs[k].links and q.material.node_tree.links.remove(B.inputs[k].links[0]) for k in ("Alpha", "Base Color", "Roughness")]; B.inputs["Alpha"].default_value = .22; B.inputs["Base Color"].default_value = (.02, .03, .03, 1); B.inputs["Roughness"].default_value = .05
    # soft contact shadow on the photographed street
    def sh(d, im):
        from PIL import Image, ImageDraw, ImageFilter
        L = Image.new("L", im.size, 0); ImageDraw.Draw(L).rounded_rectangle((40, 30, 472, 226), 60, fill=225); im.paste(Image.merge("RGBA", [Image.new("L", im.size, 6)] * 3 + [L.filter(ImageFilter.GaussianBlur(16))]))
    shp = Z._tex_plane("carsh", Z._img("carshi", 512, 256, sh), 5.0, 2.5, car, (0, 0, .012), (rad(-90), 0, 0), rough=1); m = mom4(); m.S = .55; m.root.parent = car; pl = K.point((-.2, -.3, 1.36), 9, (255, 240, 225), .1); pl.parent = car; b = buddy(); ck = cheeks(b); C = fcam(lambda t: (-.44, -1.35 + .06 * t, 1.42), (.05, 1.2, 1.20), 29)
    bk = [(0, dict(x=-.36, y=.72, rz=174, z=0, lean=10, turn=0, expr="full")), (.55, dict(rz=174, turn=0, lean=12)), (.72, dict(turn=0, rz=20, lean=-4, expr="fullshock", look=(0, 0), _e="out")), (1.0, dict(rz=8))]
    def upd(t):
        puff(ck, 1); act(b, bk, t, lambda t, s: dict(aL=(60, 14, 60), aR=(60, 14, 60)) if t < .60 else dict(aL=(20, 100, 60), aR=(20, 100, 60), side=1.5 * sin(40 * t))); d = 4.2 * (1 - ez(t, -.5, .62)); br = math.exp(-7 * max(0, t - .5)) * (t > .5); car.location = (1.05 + d, 5.9, -.16); car.rotation_euler = (0, rad(1.6) * br * cos(14 * (t - .5)), rad(16)); act(m, [(0, dict(SIT, x=.08, y=-.42, z=.50, rz=-62, expr="happy", aL=(70, 0, 30), aR=(70, 0, 30)))], t); C(t)
    return upd


focus("m4_leg", (-.55, 1.25, .35))
@scene([], [(0.0, "s_stretch", -9), (0.26, "s_steps2", -12), (0.60, "s_slide", -5), (0.96, "s_plopsmall", -1), (1.10, "b_mmph", -9)])
def m4_leg():
    """The teddy still sticks out. Push it in here, and a sock comes out there."""
    home4(frame=True); b = buddy(); ck = cheeks(b); td = real("teddy", "tdx", .95); sk = real("socko", "skx", 1.25); X = -.72
    C = fcam(lambda t: (-1.28 + .22 * ez(t, .9, 1.2), -.10 - .58 * ez(t, .22, .55) - .10 * ez(t, .95, 1.2), .52 + .20 * ez(t, .25, .55)), lambda t: (-.72 + .28 * ez(t, .9, 1.2), 1.25, .22 + .24 * ez(t, .22, .55)), 27)
    bk = [(0, dict(x=.55, y=.72, rz=230, expr="full", lean=10)), (.22, dict(x=.55, y=.72)), (.46, dict(x=X + .16, y=.70, rz=190, lean=50, nod=-20, z=-.17, _e="out")), (.60, dict(y=.70, lean=56)), (.86, dict(y=.90, lean=62, rz=188)), (1.0, dict(lean=40, rz=188)), (1.14, dict(lean=6, rz=28, nod=0, expr="fullshock", look=(.6, -.8), y=.84)), (1.3, dict(turn=10))]
    def upd(t):
        kn = ez(t, .26, .46); act(b, bk, t, lambda t, q: {"lL": (22 * sin(18 * t) * (t < .46), 20 + 68 * kn), "lR": (-22 * sin(18 * t) * (t < .46), 20 + 68 * kn), "ground": False, "z": q.get("z", 0)}); puff(ck, 1); i = ez(t, .58, .88); w = sin(9 * t) * (1 - i); td.location = (X, YF + .06 + .46 * i, .115); td.rotation_euler = (rad(-90), 0, rad(180 + 8 + 5 * w)); o = ez(t, .92, 1.04); sk.location = (-.12, YF + .16 - .30 * o, .075); sk.rotation_euler = (rad(90), 0, rad(-60 - 20 * o)); show(sk, o > .01)
        if .48 < t < 1.0: H.reach(b, "L", (X + .10, min(YF + .1, td.location.y - .32), .16)); H.reach(b, "R", (X - .10, min(YF + .1, td.location.y - .32), .16))
        skirt([(X, td.location.y - .22, .11, .10), (X, td.location.y, .11, .10), (-.12, sk.location.y + .05, .05, .05)]); cushions(0, .02); C(t)
    return upd


focus("m4_door", (-2.5, .5, 1.3))
@scene([(0.42, "m_lala", "m", -10)], [(0.0, "s_dooropen", -2)])
def m4_door():
    """The handle. The door. Mom."""
    h = home4(frame=True); m = mom4(); C = fcam((-.72, -.55, .86), lambda t: (-2.6, .55, 1.12 + .06 * ez(t, .2, .6)), 27); hb = block("hbag", (.30, .13, .22), mat("hbagm", (170, 40, 52), .35), None, bevel=.05); torus("hbagr", .10, .013, mat("hbagm", (170, 40, 52), .35), hb, (0, 0, .13), (rad(90), 0, 0)); block("hbagc", (.05, .012, .05), mat("gold", (230, 190, 70), .2, metal=.8), hb, (0, -.068, .04), bevel=.008)
    def upd(t):
        a = 96 * ez(t, .14, .48); h.rotation_euler.z = rad(a); bpy.data.objects["dknob"].rotation_euler.x = .8 * ez(t, 0, .14); act(m, [(0, dict(x=-3.35, y=.5, rz=80, expr="happy", look=(.2, 0), aL=(50, 4, 70), aR=(5, 10, 15))), (.26, dict(x=-3.35)), (.8, dict(x=-2.5, tilt=0)), (1.0, dict(expr="joy", tilt=8))], t, lambda t, s: {k: v for k, v in H.walk(t, 1.6, 22, .02).items() if k[0] == "l"} if .26 < t < .8 else {}); upd_view(); hb.location = m.elbow["L"].matrix_world @ V((0, 0, -.12)) + V((0, 0, -.22)); hb.rotation_euler = (0, 0, m.root.rotation_euler.z); C(t)
    return upd


def tidy():
    """The clean table: one bowl-like plant, the remote and the pad laid out neatly."""
    p = LOOK.model("potted_plant_04", (TX + .18, TY, TH), 1.3); r = real("remote", "rm"); r.location = (TX - .22, TY - .02, TH + .002); r.rotation_euler = (0, 0, .1); return p


focus("m4_pan", (-.5, 1.4, 1.0))
@scene([], [(0.25, "s_whistle", -10), (1.40, "s_creaksoft", -8)])
def m4_pan():
    """What Mom sees: one slow pan over a spotless room, ending on an angel (and one sock)."""
    home4(frame=True); tidy(); b = buddy(); ck = cheeks(b); sk = real("socko", "skx", 1.1); sk.location = (.10, 1.18, .07); sk.rotation_euler = (rad(90), 0, rad(-80)); C = fcam((-2.25, -.62, 1.42), lambda t: (lambda a: (-2.25 + 3 * cos(rad(a)), -.62 + 3 * math.sin(rad(a)), .88))(12 + 38 * ez(t, .1, 1.35)), 25)
    bk = [(0, dict(SIT, x=-.42, y=SY, z=seat(COUCH), rz=-30, aL=(38, -14, 40), aR=(38, -14, 40), expr="full", look=(0, -.2), turn=-8)), (1.4, dict(tilt=0)), (1.55, dict(tilt=10, look=(-.2, 0)))]
    def upd(t): act(b, bk, t); puff(ck, 1); cushions(0, .02); skirt([(.10, 1.36, .05, .05)]); C(t)
    return upd


focus("m4_clean", (-1.75, .4, 1.6))
@scene([(0.05, "m_clean", "m", -2)], [])
def m4_clean():
    """Wow. So clean."""
    home4(frame=True); m = mom4(); C = fcam(lambda t: (-.42 - .14 * ez(t, 0, 1.6), .16, 1.44), (-1.9, .40, 1.34), 29)
    mk = [(0, dict(x=-1.9, y=.42, rz=76, expr="happy", look=(-.9, 0), turn=-16)), (.18, dict(turn=0, look=(0, .1))), (.5, dict(turn=14, look=(.9, 0))), (.8, dict(turn=0, look=(0, 0), aL=(50, -14, 110), aR=(50, -14, 110))), (1.1, dict(expr="joy", tilt=9))]
    def upd(t): act(m, mk, t); C(t)
    return upd


focus("m4_nono", (-.5, 1.35, 1.15))
@scene([], [(0.12, "b_sigh", -10), (0.52, "s_heels", -4), (1.05, "b_mmph", -7)])
def m4_nono():
    """Phew. Then Mom walks past, towards the couch."""
    home4(frame=True); tidy(); b = buddy(); m = mom4(); ck = cheeks(b); C = fcam(lambda t: (-.42, -.12 + .14 * ez(t, 1.0, 1.3), 1.18), (-.46, 1.5, 1.06), 28)
    bk = [(0, dict(SIT, x=-.5, y=SY, z=seat(COUCH), expr="full", look=(0, 0), aL=(38, -14, 40), aR=(38, -14, 40))), (.12, dict(nod=0, lean=0)), (.34, dict(expr="relief", nod=12, lean=-5)), (.68, dict(nod=4)), (.80, dict(expr="full", turn=-16, look=(-.9, .3), nod=0)), (1.05, dict(expr="fullshock", turn=36, look=(1, .2), lean=4)), (1.28, dict(aR=(70, 40, 30), aL=(60, 10, 60)))]
    def upd(t): act(b, bk, t, lambda t, s: dict(turn=s.get("turn", 0) + 9 * sin(26 * t) * (t > 1.2))); puff(ck, 1 - .15 * math.sin(math.pi * seg(t, .3, .8))); act(m, [(0, dict(y=.86, rz=84, expr="happy"))], t, lambda t, s: dict(H.walk(t, 1.9, 24, .02), x=-2.2 + 3.1 * seg(t, .45, 1.35))); cushions(0, .02); C(t)
    return upd


BOOM = [("laundry", .64), ("soccer", .92), ("teddy", .95), ("bagfull", .56), ("chips", .9), ("folded", .8), ("basket", .92), ("clothes", .62), ("socko", 1.0), ("cola", 1.1), ("orange", 1.1), ("socko", .9), ("cup", .8), ("lemon", 1.1), ("pizzabox", .8), ("laundry", .5), ("soccer", .7), ("teddy", .7), ("chips", .8), ("clothes", .5)]
focus("m4_sit", (0, 1.2, .9))
@scene([(1.10, "m_gasp", "m", -5)], [(0.0, "s_heels", -8), (0.28, "s_creaksoft", -3), (0.44, "s_rumble", -7), (0.92, "s_couchboom", 6), (0.96, "s_burst", -4), (1.20, "s_tumble", -3), (1.62, "s_plopsmall", -5), (2.02, "s_creaksoft", -3), (2.40, "s_canfall", -14)])
def m4_sit():
    """Mom sits down. The couch gives everything back."""
    home4(frame=True); tidy(); b, m = buddy(), mom4(); ck = cheeks(b); T0 = .92; R = random.Random(7); I, KK = [], {}
    for i, (p, s) in enumerate(BOOM):
        x = -1.0 + 2.0 * ((i * 7) % len(BOOM)) / (len(BOOM) - 1); ly = 1.12 - .10 * (i % 2); I.append((real(p, f"b_{i}", s), (x, ly, .06 + .05 * (i % 3)), (R.uniform(-90, 90) if p not in ("laundry", "bagfull", "folded", "clothes") else 0, 0, R.uniform(0, 360)), .3, .5, .35 if p in ("soccer", "basket") else .1)); KK[i] = (T0 + .02 + .012 * i, (R.uniform(-.8, .8) - .5 * x, -R.uniform(.7, 1.8), R.uniform(2.4, 4.6)), (R.uniform(-420, 420), R.uniform(-420, 420), R.uniform(-300, 300)))
    play = sim("boom", I, (), [((1.15, .5, .05), (TX, TY, TH - .026), (0, 0, 0)), ((2.7, .9, .55), (0, 1.80, .28), (0, 0, 0)), ((8, .1, 6), (0, -1.15, 3), (0, 0, 0)), ((.1, 8, 6), (-1.25, 0, 3), (0, 0, 0)), ((.1, 8, 6), (1.35, 0, 3), (0, 0, 0))], dur=2.8, kicks=KK)
    C = fcam((.02, -1.98, 1.30), lambda t: (.0, 1.25, .90 + .08 * ez(t, .9, 1.15)), 27); hs = real("socko", "hs", 1.3); SP = [(real(f"kern{i % 3}", f"sp{i}", .9), R.uniform(0, .05), V((R.uniform(-.9, .6), R.uniform(-2.2, -.8), R.uniform(.3, 1.7)))) for i in range(30)]; air = .58
    root = bpy.data.objects["couch"]
    def upd(t):
        s = ez(t, .0, .30); q = t - T0; hp = 4.905 * q * (air - q) if 0 < q < air else 0; rum = .012 * sin(80 * t) * seg(t, .46, .9) * (t < T0); dip = -.05 * math.exp(-6 * (t - .30)) * cos(14 * (t - .30)) if .30 < t < T0 else 0; zz = .03 + rum + dip; jump = 4.905 * q * (.34 - q) if 0 < q < .34 else 0; root.location.z = jump * .8; root.rotation_euler.y = rad(3.0) * sin(20 * q) * math.exp(-5 * q) * (q > 0)
        act(b, [(0, dict(SIT, x=-.5, y=SY, expr="fullshock", look=(1, 0), turn=34, aL=(40, 20, 50), aR=(60, 40, 30))), (.44, dict(turn=20, look=(.6, -.9))), (.84, dict(turn=0, look=(0, .2))), (T0, dict(lean=0, aL=(40, 20, 50), aR=(60, 40, 30))), (T0 + .12, dict(expr="shock", aL=(20, 145, 25), aR=(20, 145, 25), look=(0, 0), _e="out")), (1.52, dict(aL=(30, 20, 30), aR=(30, 20, 30), expr="freeze")), (1.95, dict(expr="freeze", turn=0)), (2.1, dict(turn=30, look=(1, .2), expr="grin"))], t, lambda t, k: dict(z=seat(COUCH) + zz + hp * 1.15, lL=(88 - 40 * (hp > .02), 88), lR=(88 - 30 * (hp > .02), 70), side=10 * sin(9 * q) * (hp > 0)))
        act(m, [(0, dict(x=.46, rz=0, expr="happy", aL=(20, 10, 30), aR=(20, 10, 30))), (.36, dict(expr="joy")), (.56, dict(expr="neutral", look=(0, -.9), nod=8)), (.84, dict(expr="worried")), (T0, dict(expr="shock", nod=0, look=(0, 0), aL=(20, 10, 30), aR=(20, 10, 30))), (T0 + .12, dict(aL=(20, 145, 25), aR=(20, 145, 25), _e="out")), (1.56, dict(aL=(36, -8, 50), aR=(36, -8, 50), expr="freeze")), (1.8, dict(expr="neutral", look=(0, 0), turn=0)), (2.05, dict(turn=-34, look=(-.9, -.2), expr="angry"))], t, lambda t, k: dict(y=lerp((0, 1.02, 0), (0, SY, 0), s).y, z=(seat(COUCH, m.S) + zz) * s + hp, lL=(88 * s - 34 * (hp > .02), 88 * s), lR=(88 * s - 24 * (hp > .02), 88 * s), lean=26 * math.sin(math.pi * s), side=-8 * sin(9 * q) * (hp > 0), ground=s < .02))
        puff(ck, 1 if t < T0 + .08 else 0); play(t)
        for i, e in enumerate(play.E): show(e, t > KK[i][0])
        for o, d, v in SP: u = max(0, q - .06 - d); show(o, u > 0); x = V((-.5, 1.28, 1.42)) + v * u + V((0, 0, -4.9 * u * u)); x.z = max(x.z, .02); o.location = x; o.rotation_euler = (min(u, .8) * 9, min(u, .8) * 7, d * 90)
        upd_view(); top = m.neck.matrix_world @ V((.02, -.06, .55)); g = t - 1.66; hs.location = top + V((0, 0, max(0, -g) * 2.6)); hs.rotation_euler = (rad(82), rad(20), rad(24)); show(hs, t > 1.3)
        fl = lambda i: 4.905 * max(0, q) * max(0, .7 + .06 * i - q); cushions(0, zz + (0 if t < T0 else fl(0) * .5), zz + (0 if t < T0 else fl(1) * .5))
        a = 80 * ez(q, 0, .05) * (1 - ez(q, .30, .6)); [setattr(bpy.data.objects[f"skh{i}"].rotation_euler, "x", rad(-a + 6 * sin(70 * t) * seg(t, .46, .9) * (t < T0))) for i in range(4)]; C(t, .05 * math.exp(-6 * q) if q > 0 else .004 * seg(t, .46, .9))
    return upd

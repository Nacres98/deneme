"""Look test: same family, realistic house (procedural wood, plaster, fabric, stone; daylight contrast; closer camera).
/root/.venvs/bpy/bin/python look.py <scene> <t> <out.png> [old|new] [zoom] [dz]"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from tools.skit3d import family as F, kit as K, shot as H  # noqa: E402
import plan, scenes, scenes2  # noqa: E402,F401


def lin(c): return (*[(v / 255) ** 2.2 for v in c], 1)


class T:
    """Rebuild one material's node tree in place, so every object that uses it changes."""
    def __init__(s, m):
        m.use_nodes = True; s.nt = m.node_tree; s.nt.nodes.clear(); s.o = s.n("OutputMaterial"); s.b = s.n("BsdfPrincipled"); s.l(s.b.outputs[0], s.o.inputs[0]); s.tc = s.n("TexCoord")
    def n(s, k, **kw):
        x = s.nt.nodes.new("ShaderNode" + k); [setattr(x, a, v) for a, v in kw.items()]; return x
    def l(s, a, b): s.nt.links.new(a, b)
    def map(s, sc=(1, 1, 1), rot=(0, 0, 0)):
        m = s.n("Mapping"); m.inputs["Scale"].default_value = sc; m.inputs["Rotation"].default_value = rot; s.l(s.tc.outputs["Object"], m.inputs[0]); return m.outputs[0]
    def noise(s, v, sc, det=6, rough=.6):
        x = s.n("TexNoise"); x.inputs["Scale"].default_value = sc; x.inputs["Detail"].default_value = det; x.inputs["Roughness"].default_value = rough; s.l(v, x.inputs["Vector"]); return x.outputs["Fac"]
    def ramp(s, f, *stops):
        r = s.n("ValToRGB"); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = lin(c)
        s.l(f, r.inputs[0]); return r.outputs[0]
    def mul(s, a, b, f=1.0, mode="MULTIPLY"):
        m = s.n("MixRGB", blend_type=mode); m.inputs[0].default_value = f; s.l(a, m.inputs[1]); s.l(b, m.inputs[2]); return m.outputs[0]
    def bump(s, h, k=.2, d=.01, prev=None):
        b = s.n("Bump"); b.inputs["Strength"].default_value = k; b.inputs["Distance"].default_value = d; s.l(h, b.inputs["Height"]); prev and s.l(prev, b.inputs["Normal"]); s.l(b.outputs[0], s.b.inputs["Normal"]); return b.outputs[0]
    def out(s, col, rough=.5):
        s.l(col, s.b.inputs["Base Color"]); s.b.inputs["Roughness"].default_value = rough


def planks(m, a=(150, 98, 58), b=(196, 142, 92), long=1.6, wide=.16, rough=.32):
    t = T(m); v = t.map(); w = t.map(rot=(0, 0, 1.5708)); br = t.n("TexBrick", offset=.37); br.inputs["Scale"].default_value = 1; br.inputs["Brick Width"].default_value = long; br.inputs["Row Height"].default_value = wide; br.inputs["Mortar Size"].default_value = .0025; br.inputs["Color1"].default_value = lin(a); br.inputs["Color2"].default_value = lin(b); br.inputs["Mortar"].default_value = lin((50, 30, 18)); t.l(w, br.inputs["Vector"])
    g = t.noise(t.map((26, 1.6, 1)), 2.2, 8, .65); grain = t.ramp(g, (.3, (150, 140, 130)), (.62, (255, 255, 255))); t.out(t.mul(br.outputs[0], grain, .75), rough); p = t.bump(g, .10, .004); inv = t.n("Invert"); t.l(br.outputs["Fac"], inv.inputs[1]); t.bump(inv.outputs[0], .5, .004, p)


def plaster(m, c, k=.12):
    t = T(m); n = t.noise(t.map(), 1.3, 3); t.out(t.ramp(n, (.3, tuple(int(v * .93) for v in c)), (.7, c)), .92); t.bump(t.noise(t.map(), 90, 4), k, .003)


def fabric(m, c, sc=170, dark=.62, k=.55):
    t = T(m); wv = [t.n("TexWave", bands_direction=d) for d in ("X", "Z")]; [(setattr(x.inputs["Scale"], "default_value", sc / 6), t.l(t.map(), x.inputs["Vector"])) for x in wv]; h = t.mul(wv[0].outputs[0], wv[1].outputs[0], 1); mot = t.ramp(t.noise(t.map(), 5, 5), (.25, tuple(int(v * (dark + .15)) for v in c)), (.75, c)); fine = t.ramp(t.noise(t.map(), sc, 2), (.2, (170, 170, 170)), (.8, (255, 255, 255))); t.out(t.mul(mot, fine, .8), .95); t.bump(h, k * .4, .003, t.bump(t.noise(t.map(), sc, 2), k, .004)); t.b.inputs["Sheen Weight"].default_value = .4


def carpet(m, c, c2=None):
    t = T(m); f = t.noise(t.map(), 130, 3, .8); mot = t.ramp(t.noise(t.map(), 3.2, 5), (.35, c2 or tuple(int(v * .75) for v in c)), (.65, c)); t.out(t.mul(mot, t.ramp(f, (.3, (185, 185, 185)), (.7, (255, 255, 255))), .9), 1); t.bump(f, 1, .02)


def wood(m, a, b, sc=(1.4, 14, 14), rough=.4):
    t = T(m); g = t.noise(t.map(sc), 1.7, 8, .62); t.out(t.ramp(g, (.28, a), (.72, b)), rough); t.bump(g, .12, .004)


def marble(m):
    t = T(m); n = t.noise(t.map(), 2.4, 12, .72); t.out(t.ramp(n, (.40, (226, 224, 220)), (.485, (150, 148, 148)), (.52, (236, 234, 230))), .16)


def tiles(m, c, w=.2, h=.1, grout=(150, 146, 140), rough=.18):
    t = T(m); br = t.n("TexBrick", offset=.5); x = br.inputs; x["Scale"].default_value = 1; x["Brick Width"].default_value = w; x["Row Height"].default_value = h; x["Mortar Size"].default_value = .003; x["Color1"].default_value = lin(c); x["Color2"].default_value = lin(tuple(int(v * .93) for v in c)); x["Mortar"].default_value = lin(grout); t.l(t.map(rot=(1.5708, 0, 0)), x["Vector"]); t.out(br.outputs[0], rough); inv = t.n("Invert"); t.l(br.outputs["Fac"], inv.inputs[1]); t.bump(inv.outputs[0], .5, .004)


TEX = HERE / "build" / "tex"   # CC0 downloads from polyhaven.com (get_assets.py)


def photo(m, name, size=1.0, tint=None, rot=(0, 0, 0), nk=.8, rk=1.0, keep=.0):
    """Photo-scanned CC0 material, box-projected in metres. tint recolours it (keep = share of its own colour)."""
    t = T(m); v = t.map((1 / size,) * 3, rot); D = TEX / "t" / name
    def im(k, data):
        x = t.n("TexImage", projection="BOX"); x.projection_blend = .15; x.image = bpy.data.images.load(str(D / f"{k}.jpg"), check_existing=True); t.l(v, x.inputs[0])
        if data: x.image.colorspace_settings.name = "Non-Color"
        return x.outputs[0]
    c = im("Diffuse", False)
    if tint:
        h = t.n("HueSaturation"); h.inputs["Saturation"].default_value = keep; t.l(c, h.inputs["Color"]); g = t.n("RGB"); g.outputs[0].default_value = lin(tint); c = t.mul(t.mul(h.outputs[0], g.outputs[0]), g.outputs[0], .35, "MIX")
    t.out(c); r = t.n("Math", operation="MULTIPLY"); r.inputs[1].default_value = rk; t.l(im("Rough", True), r.inputs[0]); t.l(r.outputs[0], t.b.inputs["Roughness"]); n = t.n("NormalMap"); n.inputs["Strength"].default_value = nk; t.l(im("nor_gl", True), n.inputs["Color"]); t.l(n.outputs[0], t.b.inputs["Normal"])


def model(name, loc, scale=1.0, rz=0.0, only=None):
    """Photo-real CC0 prop from polyhaven.com, standing at loc."""
    import math
    B = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(TEX / "m" / name / f"{name}.gltf")); r = K.empty("md_" + name, None, loc); r.scale = (scale,) * 3; r.rotation_euler = (0, 0, math.radians(rz))
    for o in set(bpy.data.objects) - B - {r}:
        if o.parent is None: o.parent = r
        if only and o.type == "MESH" and not any(k in o.name for k in only): o.hide_render = True
    return r


RULES = {"flw": lambda m: photo(m, "laminate_floor_02", 2.0, rk=.8), "wlm": lambda m: photo(m, "white_plaster_02", 2.2, (206, 190, 164), nk=.5), "rugb": lambda m: photo(m, "wool_boucle", .5, (90, 110, 140)), "rugc": lambda m: photo(m, "wool_boucle", .5, (250, 240, 222)),
         "couch_m": lambda m: photo(m, "rough_linen", .28, (104, 122, 132), nk=1.6), "couch_d": lambda m: photo(m, "rough_linen", .28, (88, 106, 116), nk=1.6), "couch_pil": lambda m: photo(m, "rough_linen", .4, (232, 170, 60)), "curt": lambda m: photo(m, "rough_linen", .6, (238, 226, 204)),
         "picf": lambda m: photo(m, "walnut_veneer_02", .8), "lk_wood": lambda m: photo(m, "walnut_veneer_02", 1.0), "card": lambda m: wood(m, (168, 124, 80), (190, 146, 98), (3, 3, 30), .9), "teddy": lambda m: carpet(m, (216, 156, 100)),
         "mhshirt": lambda m: photo(m, "rough_linen", .3, (70, 120, 160)), "mhshirt2": lambda m: photo(m, "rough_linen", .3, (200, 80, 70)), "mhdoor": lambda m: photo(m, "walnut_veneer_02", 1.0, rot=(0, 1.5708, 0)), "wrd": lambda m: photo(m, "oak_veneer_01", 1.1), "wrd2": lambda m: photo(m, "oak_veneer_01", .9), "wrdin": lambda m: photo(m, "walnut_veneer_02", 1.0),
         "kfloort": lambda m: photo(m, "laminate_floor_02", 2.0), "kwall": lambda m: photo(m, "white_plaster_02", 2.2, (214, 196, 164), nk=.5), "ksplash": lambda m: tiles(m, (236, 234, 228)), "kcab": lambda m: photo(m, "oak_veneer_01", 1.1), "kcab2": lambda m: photo(m, "oak_veneer_01", 1.1), "ktop": lambda m: photo(m, "marble_01", 1.2),
         "dtable": lambda m: photo(m, "oak_veneer_01", 1.6, (190, 128, 78), rot=(0, 1.5708, 0), keep=.6), "dtable2": lambda m: photo(m, "oak_veneer_01", 1.6, (190, 128, 78), rot=(0, 1.5708, 0), keep=.6), "dclothm": lambda m: photo(m, "rough_linen", .5, (250, 246, 236)), "dclothr": lambda m: photo(m, "rough_linen", .5, (190, 60, 50))}


def dress(X=-.62):
    """Everyday things on the back wall of the living room: a full bookshelf behind the couch."""
    import random
    R = random.Random(4); W = K.mat("lk_wood", (120, 80, 50))
    for z in (0.02, .5, .96, 1.42, 1.88): K.block(f"lk_s{z}", (.95, .3, .035), W, loc=(X, 2.2, z), bevel=.004, seg=1)
    for sx in (-1, 1): K.block(f"lk_u{sx}", (.035, .3, 1.9), W, loc=(X + sx * .475, 2.2, .95), bevel=.004, seg=1)
    K.block("lk_b", (.95, .02, 1.9), W, loc=(X, 2.34, .95), bevel=0)
    C = [(150, 50, 44), (40, 70, 110), (206, 190, 150), (60, 100, 80), (210, 150, 60), (70, 60, 80), (232, 228, 218)]
    for z in (.5, .96, 1.42):
        x = X - .43
        while x < X + (.12 if z == .96 else .36):
            w, h = R.uniform(.025, .06), R.uniform(.24, .36); c = R.choice(C); K.block(f"lk_bk{z}{x:.2f}", (w, .2, h), K.mat(f"lk{c}", c, .7), loc=(x + w / 2, 2.16, z + .02 + h / 2), rot=(0, R.choice((0, 0, 0, .12)), 0), bevel=.003, seg=1); x += w + .006
    K.cyl("lk_vase", .07, .05, .22, K.mat("lk_v", (180, 96, 70), .4), None, (X + .28, 2.16, 1.09)); K.sphere("lk_globe", .11, K.mat("lk_g", (60, 120, 170), .3), None, (X, 2.16, 2.02))


def realize(extra={}):
    if bpy.data.objects.get("rug"):
        far = bpy.data.objects.get("wrb"); dress(-1.42 if far else -.62); model("potted_plant_02", (1.22, 2.02, .1), 1.75, 40); bpy.data.objects.get("mhome") or model("wicker_basket_01", (-1.75, 1.35, 0), 1.7, 15)
        for o in list(bpy.data.objects):
            if o.name.startswith(("pp-1.75", "pl-1.75", "pf", "pi-", "ps-")): o.hide_render = True
    if bpy.data.objects.get("ktop"):
        Z = bpy.data.objects["ktop"].matrix_world.translation.z + .025; model("pot_enamel_01", (-1.0, 1.62, Z), 1.1, 10); model("potted_plant_04", (.72, 1.6, Z), 1.1); model("ceramic_vase_01", (1.0, 1.66, Z), .8)
        for o in list(bpy.data.objects):
            if o.name.startswith(("kbush", "kleaf", "kpot", "kettle")): o.hide_render = True
    for k, f in {**RULES, **extra}.items():
        m = bpy.data.materials.get(k)
        if m: f(m)
    if bpy.data.objects.get("mhome"): photo(bpy.data.materials["wlm"], "white_plaster_02", 2.2, (132, 178, 200), nk=.5)
    w = bpy.context.scene.world.node_tree
    for n in w.nodes:
        if n.type == "BACKGROUND": n.inputs["Strength"].default_value *= .5
    K.area((2.2, 1.7, 2.7), (0, .6, .9), 60, .8, (255, 214, 160))   # low sun from the window side: rim on heads and shoulders
    A = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "AREA" and o.data.energy > 65]
    for i, o in enumerate(sorted(A, key=lambda o: -o.data.energy)): o.data.energy *= (1.0, .22, .5)[min(i, 2)]; o.data.size *= (.28, 1, 1)[min(i, 2)]
    bpy.context.scene.view_settings.look = "AgX - Medium High Contrast"


ZOOM = dict(fm_call=1.12, fm_run=1.0, fm_throw=1.06, fm_push=1.08, fm_pose=1.03, fm_burst=1.03)
FOC = dict(fm_call=(0, .85, 1.1), fm_run=(0, .5, 1.0), fm_throw=(0, .5, 1.0), fm_push=(0, .9, 1.0), fm_pose=(0, .4, 1.0), fm_burst=(0, .4, 1.0))


def apply(n):
    """Realistic house for a beat (used by render.py --look); call after the builder, before the first upd."""
    realize(); sc = bpy.context.scene; sc.view_settings.exposure = .12; sc.camera.data.lens *= ZOOM.get(n, 1.05); bpy.context.view_layer.update(); H.dof(sc.camera, Vector(FOC.get(n, (0, .6, 1.0))), 3.6)


if __name__ == "__main__":
    n, t, out, how = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]; zoom = float(sys.argv[5]) if len(sys.argv) > 5 else 1; dz = float(sys.argv[6]) if len(sys.argv) > 6 else 0
    sc = K.reset(50, 24 if how == "new" else 10); sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.render.threads_mode = "FIXED"; sc.render.threads = 2; sc.view_settings.exposure = .3 if how == 'old' else .12; fn, ev, _ = scenes.SC[n]; F.EV[:] = ev; F.AUD = str(HERE / "audio" / "gen"); upd = fn(); upd(t)
    print("MATS", sorted(m.name for m in bpy.data.materials))
    if how == "new":
        realize(); c = sc.camera; f = c.matrix_world.to_quaternion() @ Vector((0, 0, -1)); bpy.context.view_layer.update(); c.data.lens *= zoom; c.location.z += dz; H.dof(c, Vector((0, .7, 1.1)), 3.2) if zoom else None
    sc.render.filepath = str(Path(out).resolve()); bpy.ops.render.render(write_still=True)

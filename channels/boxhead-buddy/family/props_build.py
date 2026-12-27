"""Build build/props.blend: realistic everyday things in metres, origin at the centre of the bottom.
Sources: CC BY models from Objaverse 1.0 (credits in props_credits.md) and CC0 models from polyhaven.com; labels painted by us (no real brands).
/root/.venvs/bpy/bin/python props_build.py   (needs build/obj/glb/*.glb, see props_credits.md)"""
import math, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from tools.skit.draw import F
O, M = HERE / "build" / "obj" / "glb", HERE / "build" / "tex" / "m"
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


def load(name, k, h=None, w=None, pick=None, rot=(0, 0, 0), cut=None, mats=None):
    """Import, keep the meshes pick(obj name, centre) accepts, join, scale to height h or width w."""
    B = set(bpy.data.objects); f = O / f"{k}.glb"; bpy.ops.import_scene.gltf(filepath=str(f if f.exists() else M / k / f"{k}.gltf")); N = [o for o in set(bpy.data.objects) - B]; bpy.context.view_layer.update()
    G = [o for o in N if o.type == "MESH"]; ctr = {o: sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8 for o in G}; keep = [o for o in G if (pick is None or pick(o.name, ctr[o])) and (mats is None or any(o.data.materials[0].name.startswith(k) for k in mats))]
    for o in keep: W = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(W); o.matrix_world = Matrix()
    for o in N:
        if o not in keep: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in keep]; bpy.context.view_layer.objects.active = keep[0]
    if len(keep) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name; o.data.transform(Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X"))
    if cut: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if cut(v.co, bm)], context="VERTS"); bm.to_mesh(o.data); bm.free()
    fit(o, h, w); bpy.ops.object.shade_smooth(); return o


def fit(o, h=None, w=None):
    P = np.array([v.co for v in o.data.vertices]); a, b = P.min(0), P.max(0); s = h / (b - a)[2] if h else w / max((b - a)[:2]); o.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, -a[2]))); print("PROP", o.name, [round(float(x) * s, 3) for x in b - a], len(P), flush=True)


def tex(o, slot, im, name):
    """New picture for a material's base colour (the material is copied)."""
    m = o.material_slots[slot].material.copy(); o.material_slots[slot].material = m; im = im.convert("RGBA").transpose(Image.FLIP_TOP_BOTTOM); g = bpy.data.images.new(name, *im.size); g.pixels.foreach_set((np.asarray(im, np.float32) / 255).ravel()); g.pack(); n = [x for x in m.node_tree.nodes if x.type == "TEX_IMAGE"][0]; n.image = g; return m


def bsdf(m, **kw):
    b = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
    for k, v in kw.items():
        i = b.inputs[k.replace("_", " ")]
        for l in list(i.links): m.node_tree.links.remove(l)
        i.default_value = v


def label(word, c, c2, tint=(255, 255, 255)):
    """Can label, upright (1024 x 1024 wraps once round): a wave and a big word, twice."""
    im = Image.new("RGB", (2048, 1024), c); d = ImageDraw.Draw(im)
    for ox in (0, 1024):
        d.polygon([(ox + x, 700 + 70 * math.sin(x / 1024 * 6.283)) for x in range(0, 1025, 16)] + [(ox + x, 780 + 70 * math.sin(x / 1024 * 6.283 + .5)) for x in range(1024, -1, -16)], fill=tint); d.polygon([(ox + x, 800 + 70 * math.sin(x / 1024 * 6.283 + .5)) for x in range(0, 1025, 16)] + [(ox + x, 830 + 70 * math.sin(x / 1024 * 6.283 + .7)) for x in range(1024, -1, -16)], fill=c2)
        L = Image.new("L", (1024, 420), 0); s = 300
        while F(s).getlength(word) > 560: s -= 6
        ImageDraw.Draw(L).text((512, 210), word, font=F(s), fill=255, anchor="mm"); L = L.rotate(7, Image.BICUBIC); sh = L.filter(ImageFilter.MaxFilter(17)); im.paste(Image.new("RGB", L.size, c2), (ox, 230), sh); im.paste(Image.new("RGB", L.size, tint), (ox, 220), L)
        d.text((ox + 512, 900), "330 ml", font=F(44), fill=tint, anchor="mm"); d.text((ox + 512, 150), "ICE COLD", font=F(56), fill=tint, anchor="mm")
    return im


for n, w, c, c2 in (("cola", "COLA", (196, 16, 24), (110, 0, 8)), ("orange", "ORANGE", (246, 128, 10), (190, 70, 0)), ("lemon", "LEMON", (40, 150, 60), (10, 90, 40))):
    o = load(n, "e73064", h=.17, rot=(0, 0, math.pi / 2)); i = [k for k, s in enumerate(o.material_slots) if any(x.type == "TEX_IMAGE" for x in s.material.node_tree.nodes)][0]
    m = tex(o, i, label(w, c, c2).resize((1024, 1024)).transpose(Image.FLIP_TOP_BOTTOM), "lab_" + n); bsdf(m, Metallic=.55, Roughness=.24)
    for k, s in enumerate(o.material_slots):
        if k != i: bsdf(s.material, Metallic=1.0, Roughness=.22)
# chips: keep the photo, new red top with a clear word
im = Image.open(HERE / "build/obj/tx/7116fc_0.jpeg").convert("RGB").transpose(Image.FLIP_TOP_BOTTOM); W, H = im.size; d = ImageDraw.Draw(im); d.rectangle((0, 0, W, int(H * .5)), fill=(206, 20, 26)); d.ellipse((-W * .2, H * .32, W * 1.2, H * .62), fill=(206, 20, 26)); d.ellipse((W * .07, H * .13, W * .93, H * .55), fill=(255, 206, 30)); d.ellipse((W * .10, H * .155, W * .90, H * .525), fill=(178, 10, 18)); s = 400
while F(s).getlength("CHIPS") > W * .70: s -= 4
d.text((W / 2 + 6, H * .33 + 8), "CHIPS", font=F(s), fill=(90, 0, 0), anchor="mm"); d.text((W / 2, H * .33), "CHIPS", font=F(s), fill="white", anchor="mm"); d.text((W / 2, H * .455), "CRUNCHY", font=F(int(s * .32)), fill=(255, 206, 30), anchor="mm")
o = load("chips", "7116fc", h=.34); i = [k for k, q in enumerate(o.material_slots) if any(x.type == "TEX_IMAGE" for x in q.material.node_tree.nodes)][0]; bsdf(tex(o, i, im.transpose(Image.FLIP_TOP_BOTTOM), "lab_chips"), Roughness=.28, Metallic=.15)
# paper cup: the word instead of the maker's sign
im = Image.open(HERE / "build/obj/tx/e2d8e1_0.jpeg").convert("RGB").transpose(Image.FLIP_TOP_BOTTOM); W, H = im.size; d = ImageDraw.Draw(im); red = im.getpixel((int(W * .62), int(H * .25))); d.rectangle((0, int(H * .10), W, int(H * .345)), fill=red)
for x in (.12, .45, .78): d.text((W * x, H * .222), "COLA", font=F(int(W * .11)), fill="white", anchor="mm")
o = load("cup", "e2d8e1", h=.30); bsdf(tex(o, 0, im.transpose(Image.FLIP_TOP_BOTTOM), "lab_cup"), Metallic=0.0, Roughness=.38)
o = load("pizza", "2b251d", w=.36, mats=("Cardboard", "Pizza")); print("pizza mats", [s.material.name for s in o.material_slots])
load("pizzabox", "d68b70", w=.36)
def isbox(n, c): return n.startswith("popcorn-box")
load("pop", "76276a", h=.36, pick=lambda n, c: c.z > .1)
P = bpy.data.objects["pop"]
def part(src, name, ok):
    """Copy of a prop with only the faces of some materials."""
    o = bpy.data.objects[src].copy(); o.data = o.data.copy(); o.name = o.data.name = name; sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not ok(o.material_slots[f.material_index].material.name)], context="FACES"); bm.to_mesh(o.data); bm.free(); return o


print("pop mats", [q.material.name for q in P.material_slots]); BX = P.material_slots[0].material.name if len(P.data.polygons) else ""
MB = [n for n in {q.material.name for q in P.material_slots} if "box" in n.lower() or "Box" in n] or [P.material_slots[0].material.name]
part("pop", "popbox", lambda n: n in MB); part("pop", "popfill", lambda n: n not in MB)
o = load("kern", "76276a", w=.2, pick=lambda n, c: "popcorn3" in n)
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bm.to_mesh(o.data); bm.verts.index_update(); seen, isl = set(), []
for v in bm.verts:
    if v in seen: continue
    st, g = [v], []; seen.add(v)
    while st:
        q = st.pop(); g.append(q)
        for e in q.link_edges:
            w_ = e.other_vert(q)
            if w_ not in seen: seen.add(w_); st.append(w_)
    isl.append(g)
isl.sort(key=len, reverse=True); print("kernels", [len(g) for g in isl[:6]])
for k in range(3):
    ids = {v.index for v in isl[min(k, len(isl) - 1)]}; q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = f"kern{k}"; sc.collection.objects.link(q); b2 = bmesh.new(); b2.from_mesh(q.data); bmesh.ops.delete(b2, geom=[v for v in b2.verts if v.index not in ids], context="VERTS"); b2.to_mesh(q.data); b2.free(); fit(q, w=.05)
load("bagfull", "06b6e2", w=.52); load("teddy", "1b99b2", h=.40); load("socko", "c58796", h=.24); load("soccer", "46c918", h=.21); load("basket", "e3c719", h=.215)
o = load("folded", "07de2b", w=.66); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .042 or v.co.xy.length > .235], context="VERTS"); bm.to_mesh(o.data); bm.free(); fit(o, w=.40)
load("laundry", "145f51", w=.66); load("clothes", "18b6f2", w=.62); load("towel", "c5f9e7", w=.46); load("remote", "292422", w=.24); load("gamepad", "gamepad", w=.40); load("tbag", "trashbag", h=.5); load("suv", "2866ef", w=4.3)
bpy.ops.file.pack_all()
for im in bpy.data.images:
    if max(im.size) > 1024: s = max(im.size); im.scale(1024 * im.size[0] // s, 1024 * im.size[1] // s); im.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / "build" / "props.blend"), compress=False)



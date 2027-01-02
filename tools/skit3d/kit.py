"""Boxhead Buddy 3D kit (Blender / Cycles, run with /root/.venvs/bpy/bin/python).
Our own characters and props built from beveled blocks in code: no game assets, no downloaded models, no brands.
Units are metres, Z up, characters face -Y (towards a camera standing at -Y)."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Vector
from PIL import Image, ImageDraw

from tools.skit import draw as d2

rad = math.radians


# ---------------------------------------------------------------- scene / render
def reset(res_pct=50, samples=16):
    bpy.ops.wm.read_factory_settings(use_empty=True); _PUSHED.clear(); _RETIRED.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.cycles.sample_clamp_indirect = 3.0
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = res_pct
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = "PNG"
    try:
        sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
    except Exception:
        pass
    return sc


def mat(name, col, rough=0.5, emit=0.0, sss=0.0, metal=0.0, spec=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = tuple(v / 255 if max(col) > 1 else v for v in col[:3])
    c = tuple(v ** 2.2 for v in c)   # sRGB -> linear
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emit
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    return m


def _obj(name, me, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), material=None, smooth=False):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if material:
        me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o


def empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.empty_display_size = 0.05
    return o


def block(name, dims, material, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.03, seg=3):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= dims[0]; v.co.y *= dims[1]; v.co.z *= dims[2]
    bm.to_mesh(me); bm.free()
    o = _obj(name, me, parent, loc, rot, material, smooth=True)
    if bevel:
        m = o.modifiers.new("bev", "BEVEL"); m.width = min(bevel, min(dims) * 0.45); m.segments = seg
        m.limit_method = "NONE"; m.harden_normals = True
    return o


def sphere(name, r, material, parent=None, loc=(0, 0, 0), scale=(1, 1, 1), sub=3, rough=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co.x *= scale[0]; v.co.y *= scale[1]; v.co.z *= scale[2]
    bm.to_mesh(me); bm.free()
    return _obj(name, me, parent, loc, (0, 0, 0), material, smooth=True)


def cyl(name, r1, r2, h, material, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=24, smooth=True):
    """Cylinder / cone along Z, base at z=0 (origin at its base centre)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
    bm.to_mesh(me); bm.free()
    return _obj(name, me, parent, loc, rot, material, smooth=smooth)


def torus(name, R, r, material, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=32, rseg=12):
    me = bpy.data.meshes.new(name); verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            verts.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(seg):
        for j in range(rseg):
            a, b = i * rseg + j, ((i + 1) % seg) * rseg + j
            faces.append((a, b, ((i + 1) % seg) * rseg + (j + 1) % rseg, i * rseg + (j + 1) % rseg))
    me.from_pydata(verts, [], faces)
    return _obj(name, me, parent, loc, rot, material, smooth=True)


def blob(name, r, material, parent=None, loc=(0, 0, 0), scale=(1, 1, 1), noise=0.25, seed=0, sub=3):
    """Lumpy sphere (leaf clumps, bushes, snow piles): icosphere with random radial noise."""
    rnd = random.Random(seed)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for v in bm.verts:
        n = v.co.normalized()
        k = 1 + noise * (0.5 * math.sin(3 * n.x + ph[0]) * math.sin(3 * n.y + ph[1]) + 0.3 * math.sin(7 * n.z + ph[2]) * math.sin(6 * n.x + ph[3])
                         + 0.2 * math.sin(13 * n.y + ph[4]) * math.sin(11 * n.z + ph[5]))
        v.co = Vector((v.co.x * k * scale[0], v.co.y * k * scale[1], v.co.z * k * scale[2]))
    bm.to_mesh(me); bm.free()
    return _obj(name, me, parent, loc, (0, 0, 0), material, smooth=True)


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=35):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
    cd.clip_start = 0.05; cd.clip_end = 400
    o = bpy.data.objects.new("cam", cd); bpy.context.scene.collection.objects.link(o)
    o.location = loc; look_at(o, target); bpy.context.scene.camera = o
    return o


def world_sky(top=(70, 140, 230), horizon=(200, 225, 245), strength=1.0):
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; N = nt.nodes; L = nt.links
    bg = N["Background"]; bg.inputs["Strength"].default_value = strength
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); ramp = N.new("ShaderNodeValToRGB")
    L.new(tc.outputs["Generated"], sep.inputs[0]); L.new(sep.outputs["Z"], ramp.inputs["Fac"])
    lin = lambda c: (*[(v / 255) ** 2.2 for v in c], 1)
    ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[0].color = lin(horizon)
    ramp.color_ramp.elements[1].position = 0.85; ramp.color_ramp.elements[1].color = lin(top)
    L.new(ramp.outputs["Color"], bg.inputs["Color"])
    return w


def world_flat(col, strength=1.0):
    w = bpy.data.worlds.new("flat"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*[(v / 255) ** 2.2 for v in col], 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = strength
    return w


def sun(rot=(50, 10, 30), strength=3.5, angle=3, col=(255, 246, 230)):
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = strength; ld.angle = rad(angle)
    ld.color = tuple(v / 255 for v in col)
    o = bpy.data.objects.new("sun", ld); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = tuple(rad(a) for a in rot)
    return o


def area(loc, target, power=300, size=2.0, col=(255, 240, 220)):
    ld = bpy.data.lights.new("area", "AREA"); ld.energy = power; ld.size = size; ld.color = tuple(v / 255 for v in col)
    o = bpy.data.objects.new("area", ld); bpy.context.scene.collection.objects.link(o)
    o.location = loc; look_at(o, target)
    return o


def point(loc, power=30, col=(255, 200, 120), r=0.05):
    ld = bpy.data.lights.new("pt", "POINT"); ld.energy = power; ld.shadow_soft_size = r; ld.color = tuple(v / 255 for v in col)
    o = bpy.data.objects.new("pt", ld); bpy.context.scene.collection.objects.link(o); o.location = loc
    return o


# ---------------------------------------------------------------- materials with texture
def mat_snowgrass(name="snowgrass", snow=0.62, scale=1.6):
    """Snow lying in patches on grass (noise mask), like a light first snowfall."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.65
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 60; nz2.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], nz.inputs["Vector"]); L.new(tc.outputs["Object"], nz2.inputs["Vector"])
    mix = N.new("ShaderNodeMath"); mix.operation = "ADD"
    sc2 = N.new("ShaderNodeMath"); sc2.operation = "MULTIPLY"; sc2.inputs[1].default_value = 0.35
    L.new(nz2.outputs["Fac"], sc2.inputs[0]); L.new(nz.outputs["Fac"], mix.inputs[0]); L.new(sc2.outputs[0], mix.inputs[1])
    ramp = N.new("ShaderNodeValToRGB"); L.new(mix.outputs[0], ramp.inputs["Fac"])
    e = ramp.color_ramp.elements; e[0].position = snow; e[1].position = snow + 0.06
    e[0].color = (0.93, 0.95, 1.0, 1); e[1].color = (0.0, 0.0, 0.0, 1)
    grass = N.new("ShaderNodeValToRGB"); L.new(nz2.outputs["Fac"], grass.inputs["Fac"])
    g = grass.color_ramp.elements; g[0].color = (0.10, 0.20, 0.035, 1); g[1].color = (0.30, 0.42, 0.10, 1)
    mixc = N.new("ShaderNodeMix"); mixc.data_type = "RGBA"
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(ramp.outputs["Color"], N.new("ShaderNodeRGBToBW").inputs[0])
    bw = N[-1]; L.new(bw.outputs[0], inv.inputs[1])
    L.new(inv.outputs[0], mixc.inputs["Factor"])
    mixc.inputs["A"].default_value = (0.93, 0.95, 1.0, 1)
    L.new(grass.outputs["Color"], mixc.inputs["B"])
    L.new(mixc.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    L.new(nz2.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_snow(name="snow"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.86, 0.9, 0.97, 1); b.inputs["Roughness"].default_value = 0.75
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 40; nz.inputs["Detail"].default_value = 6
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
    L.new(nz.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_wood(name, col=(170, 112, 66), scale=8.0, stretch=(1, 12, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    c = [(v / 255) ** 2.2 for v in col]
    ramp.color_ramp.elements[0].color = (*[v * 0.6 for v in c], 1); ramp.color_ramp.elements[1].color = (*c, 1)
    L.new(ramp.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.6
    return m


def mat_image(name, img, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]; tex = N.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = "Cubic"
    L.new(tex.outputs["Color"], b.inputs["Base Color"]); L.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = rough
    return m


def mat_leaf(name, c0, c1, scale=55):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]; nz = N.new("ShaderNodeTexVoronoi"); nz.inputs["Scale"].default_value = scale
    ramp = N.new("ShaderNodeValToRGB"); L.new(nz.outputs["Distance"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].color = (*[(v / 255) ** 2.2 for v in c0], 1); ramp.color_ramp.elements[1].color = (*[(v / 255) ** 2.2 for v in c1], 1)
    L.new(ramp.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.7
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.8
    L.new(nz.outputs["Distance"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    if "Subsurface Weight" in b.inputs:
        b.inputs["Subsurface Weight"].default_value = 0.0
    return m


# ---------------------------------------------------------------- character
SKIN = (250, 226, 196)


_PUSHED = {}; _RETIRED = []   # old copies stay a while: Cycles knows pictures by address, and a freed address can come back as another picture


def push_image(img):
    """Make Cycles re-read an image whose pixels changed. With persistent data on, neither img.update() nor tagging is picked up by
    every Blender version (4.5.18 kept the first face frozen), so the materials get a fresh copy of the picture each time."""
    import numpy as np
    img.update(); old = _PUSHED.get(img.name); old = old and bpy.data.images.get(old); w, h = img.size; a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
    new = bpy.data.images.new(img.name + "_now", w, h, alpha=True); new.colorspace_settings.name = img.colorspace_settings.name; new.pixels.foreach_set(a); new.update()
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image and n.image in (img, old): n.image = new
    _PUSHED[img.name] = new.name
    if old: _RETIRED.append(old.name)
    while len(_RETIRED) > 40: q = bpy.data.images.get(_RETIRED.pop(0)); q and bpy.data.images.remove(q)


def _face_img(name):
    return bpy.data.images.new(name, 512, 512, alpha=True)


def paint_face(img, expr="happy", look=(0, 0), blink=False, mouth=None, cache={}, stache=None):
    key = (img.name, expr, tuple(round(v, 2) for v in look), blink, None if mouth is None else (round(mouth[0], 2), round(mouth[1], 2)))
    if cache.get(img.name) == key:
        return
    cache[img.name] = key
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    d2.face(dd, 256, 206, 3.05, expr, look, blink, mouth)
    if expr in ("happy", "joy", "content", "lucky", "smug"):   # rosy cheeks
        for sx in (-1, 1):
            dd.ellipse((256 + sx * 172 - 36, 300 - 20, 256 + sx * 172 + 36, 300 + 20), fill=(255, 140, 140, 130))
    if stache:   # Dad / Grandpa: a bushy moustache over the top of the mouth (painted, moves with nothing)
        for sx in (-1, 1):
            dd.ellipse((256 + sx * 44 - 52, 286 - 24, 256 + sx * 44 + 52, 286 + 26), fill=stache + (255,))
    a = np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM), dtype=np.float32) / 255.0
    img.pixels.foreach_set(a.ravel())
    push_image(img)


def paint_frog_mouth(img, expr="happy", mouth=None, cache={}):
    key = (expr, None if mouth is None else (round(mouth[0], 2), round(mouth[1], 2)))
    if cache.get(img.name) == key:
        return
    cache[img.name] = key
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); INK = (30, 24, 40, 255); RED = (130, 30, 45, 255)
    cx, cy = 256, 190
    for sx in (-1, 1):   # rosy cheeks
        dd.ellipse((cx + sx * 200 - 44, cy + 10 - 26, cx + sx * 200 + 44, cy + 10 + 26), fill=(255, 140, 150, 150))
    if mouth is not None and mouth[0] >= 0.06:
        op, wd = mouth; hw = (70 + 120 * wd) * (0.75 + 0.3 * op); hh = 20 + 150 * op
        dd.ellipse((cx - hw, cy - hh * 0.35, cx + hw, cy + hh * 0.65), fill=RED, outline=INK, width=12)
        if op > 0.3:
            dd.chord((cx - hw * 0.55, cy + hh * 0.05, cx + hw * 0.55, cy + hh * 0.75), 180, 360, fill=(240, 120, 140, 255))
    elif expr in ("happy", "joy", "content", "lucky") or mouth is not None:
        dd.arc((cx - 190, cy - 150, cx + 190, cy + 60), 25, 155, fill=INK, width=22)
    elif expr in ("shock", "eat"):
        dd.ellipse((cx - 55, cy - 40, cx + 55, cy + 70), fill=RED, outline=INK, width=12)
    elif expr in ("pain", "freeze"):
        dd.line([(cx - 150 + i * 50, cy + (18 if i % 2 else -18)) for i in range(7)], fill=INK, width=18, joint="curve")
    elif expr in ("angry", "sad", "grump", "worried"):
        dd.arc((cx - 150, cy, cx + 150, cy + 150), 205, 335, fill=INK, width=20)
    elif expr == "smug":
        dd.arc((cx - 60, cy - 120, cx + 200, cy + 40), 30, 140, fill=INK, width=20)
    else:
        dd.line((cx - 120, cy + 10, cx + 120, cy + 10), fill=INK, width=18)
    a = np.asarray(im.transpose(Image.FLIP_TOP_BOTTOM), dtype=np.float32) / 255.0
    img.pixels.foreach_set(a.ravel()); push_image(img)


class Char:
    """Blocky kid: hoodie, cube head with a painted face (lip-sync ready), jointed arms and legs."""
    THIGH, SHIN, FOOT = 0.22, 0.20, 0.08
    HIP, SEAT = 0.50, 0.105   # hip height above the root; half thigh thickness (for sitting on a surface)

    def __init__(self, name, hood=(255, 128, 40), pants=(44, 60, 118), hat=None, scale=1.0, stache=None, glasses=None):
        self.name = name; self.S = scale; self.stache = stache
        H = mat(f"{name}_hood", hood, 0.75); Hd = mat(f"{name}_hood_d", tuple(int(v * 0.8) for v in hood), 0.8)
        P = mat(f"{name}_pants", pants, 0.8); S = mat("skin", SKIN, 0.45, sss=0.05); W = mat("shoe", (238, 238, 244), 0.5)
        Sol = mat("sole", (90, 90, 100), 0.6); STR = mat("string", (245, 245, 245), 0.6)
        self.root = empty(f"{name}_root")
        self.hips = empty(f"{name}_hips", self.root, (0, 0, 0.50))
        self.spine = empty(f"{name}_spine", self.hips)
        block(f"{name}_torso", (0.46, 0.27, 0.42), H, self.spine, (0, 0, 0.21), bevel=0.06)
        block(f"{name}_band", (0.47, 0.28, 0.06), Hd, self.spine, (0, 0, 0.03), bevel=0.03)
        block(f"{name}_pocket", (0.28, 0.02, 0.11), Hd, self.spine, (0, -0.137, 0.14), bevel=0.01)
        for sx in (-1, 1):
            cyl(f"{name}_str{sx}", 0.008, 0.008, 0.12, STR, self.spine, (sx * 0.05, -0.14, 0.27), seg=8)
            sphere(f"{name}_strt{sx}", 0.014, STR, self.spine, (sx * 0.05, -0.14, 0.265), sub=2)
        self.neck = empty(f"{name}_neck", self.spine, (0, 0, 0.42))
        block(f"{name}_hoodback", (0.50, 0.30, 0.22), Hd, self.spine, (0, 0.03, 0.43), bevel=0.08)
        self.head = block(f"{name}_head", (0.42, 0.42, 0.42), S, self.neck, (0, 0, 0.23), bevel=0.07, seg=4)
        self.face_img = _face_img(f"{name}_face")
        fm = mat_image(f"{name}_facemat", self.face_img, 0.5)
        me = bpy.data.meshes.new(f"{name}_face"); s = 0.185
        me.from_pydata([(-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(); uv = me.uv_layers[0].data
        for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv[i].uv = c
        self.face = _obj(f"{name}_face", me, self.neck, (0, -0.2112, 0.23), (0, 0, 0), fm)
        self.hat = None
        if hat == "santa":
            R = mat("santa_red", (210, 30, 40), 0.7); Wf = mat("fur", (250, 250, 250), 0.9)
            self.hat = empty(f"{name}_hat", self.neck, (0, 0, 0.44))
            torus(f"{name}_trim", 0.215, 0.05, Wf, self.hat, (0, 0, 0), (0, 0, 0))
            c = cyl(f"{name}_cone", 0.22, 0.03, 0.34, R, self.hat, (0, 0, 0.0), (rad(-8), rad(26), 0))
            sphere(f"{name}_pom", 0.065, Wf, self.hat, (0.17, 0.02, 0.27))
        elif hat in ("bun", "granny"):   # Mom: brown hair cap, side locks and a bun on top (Grandma: the same in grey)
            Hr = mat(f"{name}_hair", (120, 64, 34) if hat == "bun" else (205, 205, 212), 0.7)
            self.hat = empty(f"{name}_hat", self.neck, (0, 0, 0.44))
            block(f"{name}_haircap", (0.45, 0.45, 0.09), Hr, self.hat, (0, 0.0, -0.005), bevel=0.04)
            block(f"{name}_hairback", (0.45, 0.06, 0.34), Hr, self.hat, (0, 0.205, -0.17), bevel=0.03)
            for sx in (-1, 1):
                block(f"{name}_lock{sx}", (0.05, 0.38, 0.26), Hr, self.hat, (sx * 0.215, 0.02, -0.12), bevel=0.02)
            block(f"{name}_fringe", (0.45, 0.05, 0.07), Hr, self.hat, (0, -0.205, -0.045), bevel=0.02)
            sphere(f"{name}_bun", 0.105, Hr, self.hat, (0, 0.04, 0.13), sub=3)
        elif hat == "dad":   # Dad: short dark hair, a little quiff at the front, short sideburns
            Hr = mat(f"{name}_hair", (58, 40, 30), 0.75)
            self.hat = empty(f"{name}_hat", self.neck, (0, 0, 0.44))
            block(f"{name}_haircap", (0.445, 0.445, 0.08), Hr, self.hat, (0, 0.0, -0.015), bevel=0.035)
            block(f"{name}_quiff", (0.22, 0.1, 0.04), Hr, self.hat, (0.05, -0.13, 0.03), rot=(rad(-6), 0, rad(4)), bevel=0.02)
            block(f"{name}_hairback", (0.45, 0.05, 0.14), Hr, self.hat, (0, 0.205, -0.08), bevel=0.02)
            for sx in (-1, 1):
                block(f"{name}_burn{sx}", (0.04, 0.16, 0.12), Hr, self.hat, (sx * 0.212, 0.04, -0.08), bevel=0.015)
        elif hat == "beanie":
            B = mat(f"{name}_beanie", (240, 200, 60), 0.9)
            self.hat = empty(f"{name}_hat", self.neck, (0, 0, 0.42))
            block(f"{name}_bean", (0.45, 0.45, 0.14), B, self.hat, (0, 0, 0.06), bevel=0.06)
            block(f"{name}_beanfold", (0.47, 0.47, 0.06), mat(f"{name}_beanie2", (220, 170, 40), 0.9), self.hat, (0, 0, 0.0), bevel=0.03)
            sphere(f"{name}_bpom", 0.07, B, self.hat, (0, 0, 0.17))
        if glasses:   # round frames in front of the painted eyes (eyes at x +-0.075, z 0.279 on the neck)
            Gf = mat(f"{name}_frames", glasses, 0.3, metal=0.4)
            for sx in (-1, 1):
                torus(f"{name}_lens{sx}", 0.056, 0.009, Gf, self.neck, (sx * 0.078, -0.224, 0.279), (rad(90), 0, 0), seg=28, rseg=6)
                block(f"{name}_temple{sx}", (0.012, 0.2, 0.012), Gf, self.neck, (sx * 0.207, -0.12, 0.29), bevel=0.004, seg=1)
            block(f"{name}_bridge", (0.05, 0.012, 0.012), Gf, self.neck, (0, -0.224, 0.29), bevel=0.004, seg=1)
        self.arm, self.elbow, self.hand, self.leg, self.knee = {}, {}, {}, {}, {}
        for side, sx in (("L", -1), ("R", 1)):
            sh = empty(f"{name}_sh{side}", self.spine, (sx * 0.30, 0, 0.36)); self.arm[side] = sh
            block(f"{name}_ua{side}", (0.14, 0.14, 0.22), H, sh, (0, 0, -0.08), bevel=0.05)
            el = empty(f"{name}_el{side}", sh, (0, 0, -0.18)); self.elbow[side] = el
            block(f"{name}_fa{side}", (0.13, 0.13, 0.18), H, el, (0, 0, -0.07), bevel=0.05)
            block(f"{name}_cuff{side}", (0.135, 0.135, 0.03), Hd, el, (0, 0, -0.155), bevel=0.012)
            block(f"{name}_hand{side}", (0.11, 0.11, 0.10), S, el, (0, 0, -0.21), bevel=0.04)
            self.hand[side] = empty(f"{name}_hd{side}", el, (0, 0, -0.22))
            hp = empty(f"{name}_hp{side}", self.hips, (sx * 0.115, 0, 0)); self.leg[side] = hp
            block(f"{name}_th{side}", (0.19, 0.21, 0.25), P, hp, (0, 0, -0.10), bevel=0.04)
            kn = empty(f"{name}_kn{side}", hp, (0, 0, -0.22)); self.knee[side] = kn
            block(f"{name}_sh_{side}", (0.18, 0.20, 0.17), P, kn, (0, 0, -0.085), bevel=0.04)
            block(f"{name}_shoe{side}", (0.20, 0.28, 0.09), W, kn, (0, -0.035, -0.215), bevel=0.04)
            block(f"{name}_sole{side}", (0.205, 0.285, 0.025), Sol, kn, (0, -0.035, -0.255), bevel=0.01)

    def _face(self, expr, look, blink, mouth):
        paint_face(self.face_img, expr, look, blink, mouth, stache=getattr(self, "stache", None))

    def pose(self, p, t=0.0):
        """p: dict with x, y, z, rz (deg), lean, twist, side, nod, turn, tilt, aL/aR = (fwd, out, elbow, roll),
        lL/lR = (lift, knee), expr, look, mouth, crouch (auto drop so the feet stay on the ground), sit."""
        g = lambda k, dflt: p.get(k, dflt)
        lL, lR = g("lL", (0, 0)), g("lR", (0, 0))
        drop = 0.0
        if g("ground", True):
            ext = lambda l: self.THIGH * math.cos(rad(l[0])) + self.SHIN * math.cos(rad(l[0] - l[1]))
            drop = (self.THIGH + self.SHIN) - max(ext(lL), ext(lR))
        self.hips.location = (0, 0, self.HIP)
        drop *= getattr(self, "S", 1.0); self.root.scale = (getattr(self, "S", 1.0),) * 3
        breathe = 0.006 * math.sin(t * 2.6) * g("idle", 1)
        self.root.location = (g("x", 0), g("y", 0), g("z", 0) - drop)
        self.root.rotation_euler = (0, 0, rad(g("rz", 0)))
        self.spine.rotation_euler = Euler((rad(g("lean", 0)) + breathe, rad(g("side", 0)), rad(g("twist", 0))), "XYZ")
        self.neck.rotation_euler = Euler((rad(g("nod", 0)), rad(g("tilt", 0)), rad(g("turn", 0))), "XYZ")
        for side, sx in (("L", -1), ("R", 1)):
            a = tuple(g("a" + side, (0, 8, 10, 0))) + (0, 0, 0, 0)
            self.arm[side].rotation_euler = Euler((rad(-a[0]), rad(-sx * a[1]), rad(sx * a[3])), "XYZ")
            self.elbow[side].rotation_euler = (rad(-a[2]), 0, 0)
            l = (lL, lR)[side == "R"]
            self.leg[side].rotation_euler = (rad(-l[0]), rad(-sx * (l[2] if len(l) > 2 else 0)), 0)
            self.knee[side].rotation_euler = (rad(l[1]), 0, 0)
        blink = ((t + getattr(self, "bo", 0)) % 2.9) < 0.1 and g("expr", "happy") not in ("shock", "joy", "content", "pain", "bored", "relief", "fullshock")
        self._face(g("expr", "happy"), tuple(g("look", (0, 0))), blink, p.get("mouth"))
        if self.hat is not None:
            self.hat.hide_render = not g("hat", True)


# ---------------------------------------------------------------- keyframe timeline
def _ease(u):
    u = min(1.0, max(0.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)


def track(keys, t):
    """keys: [(t, {field: value}), ...]. Per field: hold the last key at or before t, and move towards the next key that
    has the field (smootherstep; the next key may set '_e': 'lin' | 'in' | 'out' | 'snap'). Strings / bools switch."""
    fields = {}
    for kt, kv in keys:
        for f, v in kv.items():
            if f != "_e":
                fields.setdefault(f, []).append((kt, v, kv.get("_e", "smooth")))
    st = {}
    for f, lst in fields.items():
        lst.sort(key=lambda x: x[0])
        a = None; b = None
        for item in lst:
            if item[0] <= t:
                a = item
            elif b is None:
                b = item
        if a is None:
            st[f] = b[1]; continue
        if b is None or isinstance(b[1], (str, bool)) or b[1] is None or isinstance(a[1], (str, bool)) or a[1] is None:
            st[f] = a[1]; continue
        u = (t - a[0]) / max(1e-6, b[0] - a[0]); e = b[2]
        u = {"lin": u, "in": u * u, "out": 1 - (1 - u) ** 2, "snap": 0.0}.get(e, _ease(u))
        if isinstance(a[1], (int, float)):
            st[f] = a[1] + (b[1] - a[1]) * u
        else:
            st[f] = tuple(x + (y - x) * u for x, y in zip(a[1], b[1]))
    return st


class Frog(Char):
    """Grump the frog (our channel's own sidekick) in 3D: chubby green body, eye domes on top of the head, cream belly,
    red knitted scarf, short arms, flat webbed feet. Same joints and pose keys as Char, so shots can use either."""
    THIGH, SHIN, FOOT = 0.12, 0.10, 0.05
    HIP, SEAT = 0.27, 0.07

    def __init__(self, name="grump", scarf=True):
        self.name = name; self.S = 1.0
        Gm = mat("frog", (110, 190, 80), 0.45, sss=0.05); Gl = mat("frog_l", (150, 214, 110), 0.5); Cr = mat("frog_belly", (246, 238, 196), 0.55)
        Wh = mat("eye_white", (250, 250, 250), 0.25); Bk = mat("pupil", (25, 25, 30), 0.15); R = mat("scarf", (200, 30, 40), 0.9)
        Rw = mat("scarf_w", (245, 245, 245), 0.9)
        self.root = empty(f"{name}_root")
        self.hips = empty(f"{name}_hips", self.root, (0, 0, self.HIP))
        self.spine = empty(f"{name}_spine", self.hips)
        block(f"{name}_body", (0.58, 0.46, 0.44), Gm, self.spine, (0, 0, 0.18), bevel=0.18, seg=5)
        block(f"{name}_belly", (0.40, 0.05, 0.30), Cr, self.spine, (0, -0.215, 0.15), bevel=0.02, seg=3)
        self.neck = empty(f"{name}_neck", self.spine, (0, 0, 0.38))
        self.head = block(f"{name}_head", (0.62, 0.48, 0.30), Gm, self.neck, (0, 0, 0.12), bevel=0.13, seg=5)
        if scarf:
            torus(f"{name}_scarf", 0.27, 0.055, R, self.spine, (0, 0, 0.37), (0, 0, 0), seg=32, rseg=10)
            torus(f"{name}_scarf2", 0.275, 0.02, Rw, self.spine, (0, 0, 0.37), (0, 0, 0), seg=32, rseg=6)
            block(f"{name}_scarft", (0.1, 0.04, 0.22), R, self.spine, (0.14, -0.25, 0.26), rot=(rad(6), 0, rad(-10)), bevel=0.03)
        self.eyes = []
        for sx in (-1, 1):
            dome = sphere(f"{name}_dome{sx}", 0.11, Gm, self.neck, (sx * 0.17, -0.04, 0.29), sub=3)
            ball = sphere(f"{name}_eye{sx}", 0.085, Wh, self.neck, (sx * 0.17, -0.09, 0.31), sub=3)
            pup = sphere(f"{name}_pup{sx}", 0.04, Bk, self.neck, (sx * 0.17, -0.165, 0.31), sub=2)
            lid = sphere(f"{name}_lid{sx}", 0.092, Gm, self.neck, (sx * 0.17, -0.09, 0.31), sub=3)
            line = cyl(f"{name}_lash{sx}", 0.012, 0.012, 0.11, Bk, self.neck, (sx * 0.17 - 0.055, -0.183, 0.30), (0, rad(90), 0), seg=8)
            self.eyes.append((sx, ball, pup, lid, line))
        self.face_img = _face_img(f"{name}_mouth")
        fm = mat_image(f"{name}_mouthmat", self.face_img, 0.5)
        me = bpy.data.meshes.new(f"{name}_mouth"); s = 0.2
        me.from_pydata([(-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(); uv = me.uv_layers[0].data
        for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv[i].uv = c
        _obj(f"{name}_mouth", me, self.neck, (0, -0.2412, 0.10), (0, 0, 0), fm)
        self.hat = None
        self.arm, self.elbow, self.hand, self.leg, self.knee = {}, {}, {}, {}, {}
        for side, sx in (("L", -1), ("R", 1)):
            sh = empty(f"{name}_sh{side}", self.spine, (sx * 0.29, 0, 0.27)); self.arm[side] = sh
            block(f"{name}_ua{side}", (0.11, 0.11, 0.14), Gm, sh, (0, 0, -0.05), bevel=0.05)
            el = empty(f"{name}_el{side}", sh, (0, 0, -0.11)); self.elbow[side] = el
            block(f"{name}_fa{side}", (0.10, 0.10, 0.10), Gm, el, (0, 0, -0.04), bevel=0.045)
            sphere(f"{name}_hand{side}", 0.06, Gl, el, (0, 0, -0.11), scale=(1.1, 0.8, 1), sub=2)
            self.hand[side] = empty(f"{name}_hd{side}", el, (0, 0, -0.13))
            hp = empty(f"{name}_hp{side}", self.hips, (sx * 0.15, 0, 0)); self.leg[side] = hp
            block(f"{name}_th{side}", (0.15, 0.17, 0.15), Gm, hp, (0, 0, -0.05), bevel=0.06)
            kn = empty(f"{name}_kn{side}", hp, (0, 0, -0.12)); self.knee[side] = kn
            block(f"{name}_shin{side}", (0.12, 0.13, 0.10), Gm, kn, (0, 0, -0.04), bevel=0.05)
            block(f"{name}_foot{side}", (0.22, 0.28, 0.05), Gl, kn, (sx * 0.02, -0.06, -0.125), bevel=0.025)

    def _face(self, expr, look, blink, mouth):
        closed = blink or expr in ("joy", "content", "pain", "freeze", "sleepy")
        big = expr == "shock"
        for sx, ball, pup, lid, line in self.eyes:
            k = 1.15 if big else 1.0; ball.scale = (k, k, k)
            pup.scale = (0.75, 0.75, 0.75) if big else (1, 1, 1)
            pup.location = (sx * 0.17 + look[0] * 0.03, -0.165 - (0.012 if big else 0), 0.31 - look[1] * 0.025)
            pup.hide_render = closed; lid.hide_render = not closed; line.hide_render = not closed
            if expr in ("angry", "grump", "neutral") and not closed:   # heavy upper lids
                lid.hide_render = False; lid.location = (sx * 0.17, -0.09, 0.355); lid.scale = (1.02, 1.02, 0.6)
            else:
                lid.location = (sx * 0.17, -0.09, 0.31); lid.scale = (1, 1, 1)
        paint_frog_mouth(self.face_img, expr, mouth)

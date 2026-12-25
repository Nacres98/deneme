"""Shared helpers for 3D skit projects: posing with lip sync, simple physics bits and the frame runner.
A project has timeline.py (TITLE, SHOTS with id/dur/ev/sfx, optional overlay()) and scene3d.py (one builder per shot)
that ends with `shot.run(BUILD, TL, HERE)`. Run: /root/.venvs/bpy/bin/python scene3d.py <shot> [--still t,..] [--pct] [--samples]"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

from tools.skit3d import kit as K, lipsync
from tools.skit3d.kit import track

G = 9.81


def rz_to(src, dst):
    return math.degrees(math.atan2(dst[0] - src[0], -(dst[1] - src[1])))


def hide(o, flag):
    o.hide_render = flag
    for c in o.children_recursive:
        c.hide_render = flag


def wpos(o):
    bpy.context.view_layer.update(); return Vector(o.matrix_world.translation)


def apply(c, keys, t, who, ev, aud, extra=None):
    st = track(keys, t)
    if extra:
        st.update(extra(t, st) or {})
    m = lipsync.mouth(ev, who, t, aud)
    if m is not None:
        st["mouth"] = m
    c.pose(st, t)
    return st


def osc(t, t0, t1, f, a, b):
    """Alternate between a and b at f Hz inside [t0, t1] (smooth), else None."""
    if not (t0 <= t <= t1):
        return None
    u = 0.5 - 0.5 * math.cos(2 * math.pi * f * (t - t0))
    return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u


def ballistic(p0, v0, u, floor=None):
    """Position after u seconds under real gravity; stops at z = floor if given."""
    p = Vector(p0) + Vector(v0) * u + Vector((0, 0, -0.5 * G * u * u))
    if floor is not None and p.z < floor:
        p.z = floor
    return p


def aim(p0, p1, tf):
    """Launch velocity that reaches p1 from p0 in tf seconds under gravity."""
    v = (Vector(p1) - Vector(p0)) / tf; v.z += 0.5 * G * tf; return v


class Debris:
    """Small bits (sand, crumbs, water drops) that burst out on ballistic paths and shrink."""
    def __init__(self, name, material, n=14, seed=1, size=0.03, spread=1.3, up=(0.4, 2.0), life=0.6):
        rnd = random.Random(seed); self.o = []; self.life = life
        for i in range(n):
            ob = K.blob(f"{name}{i}", size * rnd.uniform(0.6, 1.3), material, noise=0.3, seed=i, sub=1)
            ob.hide_render = True
            self.o.append((ob, Vector((rnd.uniform(-spread, spread), rnd.uniform(-spread, spread) * 0.6, rnd.uniform(*up)))))

    def update(self, t, t0, at):
        for ob, v in self.o:
            u = t - t0
            if u < 0 or u > self.life:
                ob.hide_render = True; continue
            ob.hide_render = False
            ob.location = ballistic(at, v, u)
            k = max(0.05, 1 - u / self.life); ob.scale = (k, k, k)


def run(BUILD, TL, HERE):
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    sid = a[0]; still = None; pct, smp = 50, 14
    if "--still" in a:
        still = [float(x) for x in a[a.index("--still") + 1].split(",")]
    if "--pct" in a:
        pct = int(a[a.index("--pct") + 1])
    if "--samples" in a:
        smp = int(a[a.index("--samples") + 1])
    sc = K.reset(pct, smp); sc.cycles.adaptive_threshold = 0.03
    sc.cycles.transmission_bounces = 6; sc.cycles.max_bounces = 8   # clear plastic / glass read as clear, not black
    upd = BUILD[sid]()
    out = Path(HERE) / "build" / ("stills" if still else "frames") / sid; out.mkdir(parents=True, exist_ok=True)
    dur = {s["id"]: s for s in TL.SHOTS}[sid]["dur"]; n = int(round(dur * 30))
    times = still if still else [i / 30 for i in range(n)]
    for i, t in enumerate(times):
        sc.render.filepath = str(out / (f"t{t:.2f}.png" if still else f"f{i:04d}.png"))
        if not still and Path(sc.render.filepath).exists():
            continue
        upd(t)
        bpy.ops.render.render(write_still=True)
        print(f"[{sid}] {i + 1}/{len(times)}", flush=True)


def reach(c, side, target, roll=0.0, guess=(40, 10, 40), prefer_out=0.0):
    """Two-bone IK: set c's arm `side` so its hand empty reaches the world point `target` (call after c.pose()).
    Returns the (fwd, out, elbow, roll) tuple it chose. Real joint limits: elbow 0-150 deg, no backwards bend."""
    from mathutils import Euler, Matrix
    from scipy.optimize import minimize
    sx = -1 if side == "L" else 1
    bpy.context.view_layer.update()
    sh = c.arm[side]; el = c.elbow[side]; hd = c.hand[side]
    base = sh.parent.matrix_world @ Matrix.Translation(sh.location)
    Le = Matrix.Translation(el.location); Lh = Matrix.Translation(hd.location); tg = Vector(target)
    def fk(p):
        f, o, e = p
        m = base @ Euler((math.radians(-f), math.radians(-sx * o), math.radians(sx * roll)), "XYZ").to_matrix().to_4x4() @ Le
        m = m @ Euler((math.radians(-e), 0, 0), "XYZ").to_matrix().to_4x4() @ Lh
        return m.translation
    def cost(p):
        return (fk(p) - tg).length_squared * 100 + 1e-5 * ((p[1] - prefer_out) ** 2 + 0.3 * p[2] ** 2)
    r = minimize(cost, list(guess), method="L-BFGS-B", bounds=[(-70, 185), (-35, 150), (0, 150)], options=dict(eps=0.05))   # FK is float32
    if r.fun > .1:   # stuck in a local minimum (>3 cm off): try other starting poses, keep the best
        for g in ((90, 0, 60), (60, -20, 90), (20, 30, 30), (120, 10, 40)):
            q = minimize(cost, list(g), method="L-BFGS-B", bounds=[(-70, 185), (-35, 150), (0, 150)], options=dict(eps=0.05))
            if q.fun < r.fun: r = q
            if r.fun < .1: break
    f, o, e = r.x
    sh.rotation_euler = Euler((math.radians(-f), math.radians(-sx * o), math.radians(sx * roll)), "XYZ")
    el.rotation_euler = (math.radians(-e), 0, 0)
    return (f, o, e, roll)


def walk(t, speed=1.0, stride=28, bob=0.025):
    """Simple walk cycle (about 2 steps a second at speed 1): leg swing with knee bend, opposite arm swing, a little bob."""
    ph = 2 * math.pi * 1.0 * speed * t; s = math.sin(ph); c = math.cos(ph)
    lL = (stride * s, 10 + 30 * max(0, -c)); lR = (-stride * s, 10 + 30 * max(0, c))
    return dict(lL=lL, lR=lR, aL=(-22 * s, 8, 20), aR=(22 * s, 8, 20), z=bob * abs(math.sin(ph)))


def dof(cam, target, fstop=2.8):
    """Shallow depth of field focused on a world point (close-ups)."""
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = (Vector(target) - cam.location).length

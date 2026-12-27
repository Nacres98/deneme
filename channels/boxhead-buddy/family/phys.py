"""Real rigid-body motion for props (Bullet, inside Blender). sim() runs once per scene, is cached in build/sim and played back by frame,
so every render worker gets exactly the same motion."""
import hashlib, os, pickle
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
DIR = Path(__file__).resolve().parent / "build" / "sim"; FPS = 30


def _hull(o, shrink=.97):
    """Convex hull of a prop's mesh (in the empty's space), centred: (mesh, centre)."""
    m = o.children[0]; P = [m.matrix_local @ v.co for v in m.data.vertices]; P = P[::max(1, len(P) // 1500)]; bm = bmesh.new(); [bm.verts.new(p) for p in P]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in set(r["geom_interior"] + r["geom_unused"]) if isinstance(g, bmesh.types.BMVert)], context="VERTS")
    A = np.array([v.co for v in bm.verts]); c = Vector((A.min(0) + A.max(0)) / 2)
    for v in bm.verts: v.co = (v.co - c) * shrink
    me = bpy.data.meshes.new("hull"); bm.to_mesh(me); bm.free(); return me, c


def _add(me, name):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def _boxme(d):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, "co", Vector((v.co.x * d[0], v.co.y * d[1], v.co.z * d[2]))) for v in bm.verts]; me = bpy.data.meshes.new("bx"); bm.to_mesh(me); bm.free(); return me


def _rb(o, typ, shape, **kw):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(type=typ); b = o.rigid_body; b.collision_shape = shape; b.use_margin = True; b.collision_margin = .004
    for k, v in kw.items(): setattr(b, k, v)


def sim(name, items, movers=(), statics=(), dur=2.0, pre=0, kicks=None):
    """items: (empty, loc, euler deg, mass, friction, bounce); movers: (dims, fn(t) -> (loc, euler)); statics: (dims, loc, euler).
    pre: frames to settle first. kicks: {index: (t0, velocity, spin)} = held until t0, then thrown. Returns play(t) which places the empties."""
    N = int(round(dur * FPS)) + 2; mv = [[fn(max(0, f - pre) / FPS) for f in range(N + pre + 1)] for _, fn in movers]
    key = hashlib.md5(repr((name, [(i[0].name, *i[1:]) for i in items], [d for d, _ in movers], [[tuple(map(lambda q: tuple(round(x, 4) for x in q), k)) for k in m] for m in mv], statics, N, pre, sorted((kicks or {}).items()), 4)).encode()).hexdigest()[:12]
    f = DIR / f"{name}_{key}.pkl"
    if not f.exists():
        sc = bpy.context.scene; sc.render.fps = FPS; bpy.ops.rigidbody.world_add(); W = sc.rigidbody_world; W.substeps_per_frame = 24; W.solver_iterations = 24; W.point_cache.frame_start = 1; W.point_cache.frame_end = N + pre + 5; T = []; C = []
        _f = _add(_boxme((20, 20, 1)), "sfloor"); _f.location = (0, 0, -.5); _rb(_f, "PASSIVE", "BOX", friction=.55); T.append(_f)
        for d, l, r in statics: o = _add(_boxme(d), "sstat"); o.location = l; o.rotation_euler = [np.radians(x) for x in r]; _rb(o, "PASSIVE", "BOX", friction=.4); T.append(o)
        for (d, _), K in zip(movers, mv):
            o = _add(_boxme(d), "smove"); _rb(o, "PASSIVE", "BOX", friction=.35, kinematic=True); T.append(o)
            for i, (l, r) in enumerate(K): o.location = l; o.rotation_euler = [np.radians(x) for x in r]; o.keyframe_insert("location", frame=i + 1); o.keyframe_insert("rotation_euler", frame=i + 1)
            for fc in _curves(o): [setattr(k, "interpolation", "LINEAR") for k in fc.keyframe_points]
        for i, (e, l, r, m, fr, bo) in enumerate(items):
            e.rotation_mode = "QUATERNION"; me, c = _hull(e); o = _add(me, "sitem"); q = Euler([np.radians(x) for x in r]).to_matrix().to_4x4(); M = Matrix.Translation(l) @ q @ Matrix.Translation(c); o.matrix_world = M; _rb(o, "ACTIVE", "CONVEX_HULL", mass=m, friction=fr, restitution=bo, linear_damping=.06, angular_damping=.25); T.append(o); C.append((o, c))
            if kicks and i in kicks:
                t0, v, w = kicks[i]; k0 = int(round(t0 * FPS)) + pre + 1; b = o.rigid_body; b.kinematic = True; p = Vector(M.translation)
                for fr_, d in ((1, 0), (k0, 0), (k0 + 2, 2 / FPS)): o.location = p + Vector(v) * d; o.rotation_euler = Vector(M.to_euler()) + Vector([np.radians(x) for x in w]) * d; o.keyframe_insert("location", frame=fr_); o.keyframe_insert("rotation_euler", frame=fr_)
                for fc in _curves(o): [setattr(k, "interpolation", "LINEAR") for k in fc.keyframe_points]
                b.keyframe_insert("kinematic", frame=k0 + 1); b.kinematic = False; b.keyframe_insert("kinematic", frame=k0 + 2)
        R = []
        for fr_ in range(1, N + pre + 1):
            sc.frame_set(fr_)
            if fr_ > pre: R.append([(tuple((q := o.matrix_world @ Matrix.Translation(-c)).translation), tuple(q.to_quaternion())) for o, c in C])
        bpy.ops.rigidbody.world_remove(); [bpy.data.objects.remove(o) for o in T]; sc.frame_set(0); DIR.mkdir(parents=True, exist_ok=True); tmp = f.with_suffix(f".{os.getpid()}"); tmp.write_bytes(pickle.dumps(R)); tmp.rename(f)
    R = pickle.loads(f.read_bytes()); E = [i[0] for i in items]

    def play(t):
        x = min(max(t * FPS, 0), len(R) - 1.001); k = int(x); u = x - k
        for e, a, b in zip(E, R[k], R[k + 1]): e.rotation_mode = "QUATERNION"; e.location = Vector(a[0]).lerp(b[0], u); e.rotation_quaternion = Quaternion(a[1]).slerp(Quaternion(b[1]), u)
    play.R = R; play.E = E; return play


def _curves(o):
    a = o.animation_data.action
    if hasattr(a, "fcurves") and a.fcurves: return list(a.fcurves)
    return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]

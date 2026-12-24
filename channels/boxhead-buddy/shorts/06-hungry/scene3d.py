"""3D render of Boxhead Buddy #06 "When I'm hungry: Mom vs Dad vs Grandma" (Blender/Cycles). Run with the bpy venv:
  /root/.venvs/bpy/bin/python scene3d.py <m1|m2|d1|d2|g1|g2|g3> [--still 0.5,2] [--pct 50] [--samples 14]
Physics: the plate is handed over with IK hands; Grump's hop, Dad's tossed slices, the falling sandwich tower (a tipping
rigid stack, then free pieces) and the dropped cake follow real gravity; Grandma's dishes slide across the table with
friction (constant deceleration mu*g) and stop where friction stops them."""
import math, random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3])); sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
from tools.skit3d import kit as K, sets3 as S3, shot as H  # noqa: E402
from tools.skit3d.kit import rad, track  # noqa: E402
import timeline as TL  # noqa: E402

T = TL.T; AUD = str(HERE / "audio" / "gen"); SHOT = {s["id"]: s for s in TL.SHOTS}
G = 9.81; TH = 0.62; LZ = 2.3   # dining table height; sandwich layers drawn 1.7x thick (cartoon tower)


def buddy(full=False):
    b = K.Char("buddy")
    if full:   # stuffed belly after Grandma's feast
        K.sphere("buddy_belly", 0.2, bpy.data.materials["buddy_hood"], b.spine, (0, -0.1, 0.17), scale=(1.15, 0.95, 1.0), sub=3)
    return b


def mom():
    return K.Char("mom", hood=(70, 170, 165), pants=(70, 70, 92), hat="bun", scale=1.3)


def dad():
    return K.Char("dad", hood=(70, 110, 190), pants=(60, 62, 72), hat="dad", scale=1.36, stache=(58, 40, 30))


def granny():
    return K.Char("granny", hood=(175, 110, 175), pants=(110, 84, 110), hat="granny", scale=1.2, glasses=(150, 100, 60))


def frog():
    return K.Frog("grump", scarf=False)


def ap(c, keys, t, who, ev, extra=None):
    return H.apply(c, keys, t, who, ev, AUD, extra)


def fwd(c):
    """World unit vector the character faces."""
    a = c.root.rotation_euler.z; return Vector((math.sin(a), -math.cos(a), 0))


def side(c):
    a = c.root.rotation_euler.z; return Vector((math.cos(a), math.sin(a), 0))


def lerp(a, b, u):
    u = K._ease(u); return Vector(a).lerp(Vector(b), u)


def seg(t, t0, t1):
    return min(1.0, max(0.0, (t - t0) / max(1e-6, t1 - t0)))


def frog_mouth(p):
    bpy.context.view_layer.update(); return p.neck.matrix_world @ Vector((0, -0.25, 0.10))


def head_top(c):
    bpy.context.view_layer.update(); return c.head.matrix_world @ Vector((0, 0, 0.215))


# ---------------------------------------------------------------- Mom: one carrot slice
def shot_m1():
    S3.kitchen(fridge=False); b = buddy(); m = mom(); ev = SHOT["m1"]["ev"]
    cam = K.camera((0.02, -1.8, 1.18), (0.02, 0.8, 1.0), 30)
    pl = S3.plate("plate", 0.11); cs = S3.carrot_slice("carrot", pl); cs.location = (0, 0, 0.032)
    bk = [(0, dict(x=-0.36, y=0.6, rz=18, expr="worried", look=(0.5, 0.5), nod=-6)), (0.9, dict(look=(0.4, 0.1))),
          (1.4, dict(look=(0.1, -0.8), nod=14)), (1.65, dict(expr="sad"))]
    mk = [(0, dict(x=0.42, y=0.78, rz=-22, expr="happy", look=(-0.5, -0.5), nod=10)), (0.75, dict(lean=4)), (1.3, dict(lean=10)),
          (1.8, dict(lean=0, expr="joy"))]
    h0, h1 = T["hand"]
    P0 = Vector((0.27, 0.40, 1.02)); P1 = Vector((0.0, 0.33, 0.82)); P2 = Vector((-0.25, 0.33, 0.74))
    def upd(t):
        st = ap(b, bk, t, "b", ev); ap(m, mk, t, "m", ev, lambda t, st: dict(aR=(0, 8, 15)))
        p = P0 if t < h0 else (lerp(P0, P1, seg(t, h0, h1)) if t < h1 else lerp(P1, P2, seg(t, h1, h1 + 0.4)))
        pl.location = p; pl.rotation_euler = (0, 0, rad(10))
        if t < h1 + 0.25:   # Mom holds the plate (left hand under the far rim)
            H.reach(m, "L", p + Vector((0.07, 0.05, -0.012)), guess=(60, 10, 50))
        if t < h1 - 0.05:   # Buddy rubs his rumbling belly
            bf = H.wpos(b.spine) + fwd(b) * 0.16 + Vector((0, 0, 0.14)); r = 0.035 * math.sin(2 * math.pi * 2.4 * t)
            H.reach(b, "L", bf - side(b) * (0.07 - r), guess=(40, -10, 90)); H.reach(b, "R", bf + side(b) * (0.07 + r), guess=(40, -10, 90))
        else:               # ... then takes the plate with both hands
            H.reach(b, "L", p - side(b) * 0.1 + Vector((0, 0, -0.01)), guess=(50, 0, 60)); H.reach(b, "R", p + side(b) * 0.1 + Vector((0, 0, -0.01)), guess=(50, 0, 60))
        cam.location = Vector((0.02, -1.8, 1.18)).lerp(Vector((-0.04, -1.62, 1.14)), K._ease(t / 2.3)); K.look_at(cam, (0.0, 0.8, 1.0))
    return upd


def shot_m2():
    S3.kitchen(fridge=False); b = buddy(); p = frog(); ev = SHOT["m2"]["ev"]
    cam = K.camera((-0.32, -0.8, 1.02), (0.1, 0.32, 0.84), 32)
    pl = S3.plate("plate", 0.11); cs = S3.carrot_slice("carrot", pl); cs.location = (0, 0, 0.032)
    PP = Vector((0.0, 0.27, 0.72)); hs, air = T["hop"]; L = T["lunge"]; xa, xb = 1.15, 0.34
    bk = [(0, dict(x=0, y=0.55, rz=0, expr="sad", look=(0, -0.9), nod=16)), (L + 0.05, dict(expr="sad")),
          (L + 0.12, dict(expr="shock", look=(0.9, -0.3), nod=4, _e="snap")), (1.5, dict(expr="angry", look=(0.8, -0.2)))]
    pk = [(0, dict(x=xa, y=0.26, rz=-90, expr="happy", look=(0, 0), lL=(0, 0), lR=(0, 0))), (hs, dict(lL=(25, 50), lR=(25, 50))),
          (hs + 0.08, dict(lL=(45, 90), lR=(45, 90))), (hs + air, dict(lL=(30, 60), lR=(30, 60))), (hs + air + 0.12, dict(lL=(0, 0), lR=(0, 0))),
          (L - 0.05, dict(lean=0)), (L + 0.08, dict(lean=22, _e="out")), (L + 0.3, dict(lean=0)), (1.45, dict(rz=-90)), (1.8, dict(rz=-40, expr="smug"))]
    def hop(t):
        u = t - hs
        if u <= 0:
            return dict(x=xa, z=0)
        if u >= air:
            return dict(x=xb, z=0)
        return dict(x=xa + (xb - xa) * u / air, z=max(0.0, 0.5 * G * air * u - 0.5 * G * u * u))
    def chew(t, st):
        d = hop(t)
        if L <= t < L + 0.12:
            d["mouth"] = (0.9, 0.8)
        elif L + 0.12 <= t < 1.5:
            d["mouth"] = (0.25 + 0.25 * math.sin(2 * math.pi * 5 * t) ** 2, 0.6)
        return d
    def upd(t):
        ap(b, bk, t, "b", ev); ap(p, pk, t, "p", ev, chew)
        pl.location = PP; H.reach(b, "L", PP + Vector((-0.1, 0, -0.01)), guess=(50, 0, 60)); H.reach(b, "R", PP + Vector((0.1, 0, -0.01)), guess=(50, 0, 60))
        if t < L + 0.1:
            cs.parent = pl; cs.location = (0, 0, 0.032); cs.hide_render = False
        else:   # snatched: the slice rides in Grump's mouth until the gulp
            cs.parent = None; cs.location = frog_mouth(p) + Vector((0, 0, -0.01)); cs.rotation_euler = (rad(70), 0, rad(90)); cs.hide_render = t > 1.55
        cam.location = Vector((-0.32, -0.8, 1.02)).lerp(Vector((-0.28, -0.92, 1.0)), K._ease(t / 2.0)); K.look_at(cam, (0.12, 0.32, 0.84))
    return upd


# ---------------------------------------------------------------- Dad: the sandwich tower
KINDS = ["lettuce", "ham", "cheese", "tomato", "bread", "lettuce", "ham", "cheese", "tomato", "pickle", "ham", "cheese", "lettuce", "bread"]
BASE = Vector((0.12, 1.42, S3.CTR_H + 0.025))   # top of the cutting board


def sandwich():
    block = K.block("board", (0.36, 0.3, 0.025), K.mat_wood("boardw", (200, 150, 96), 8, (1, 6, 1)), loc=(BASE.x, BASE.y, S3.CTR_H + 0.0125), bevel=0.006, seg=2)
    pieces = []; z = BASE.z; rnd = random.Random(3)
    for i, kind in enumerate(["bread"] + KINDS):
        o, th = S3.layer(f"lay{i}", kind); th *= LZ; o.scale = (1, 1, LZ) if kind != "lettuce" else (1, 1, 1.4)
        jit = Vector((rnd.uniform(-0.012, 0.012), rnd.uniform(-0.01, 0.01), 0)) if i else Vector((0, 0, 0))
        pieces.append(dict(o=o, th=th, z=z + th / 2, jit=jit, rz=rnd.uniform(-0.25, 0.25), kind=kind)); z += th
    return block, pieces


def dad_keys():
    k = [(0, dict(x=0.8, y=0.98, rz=-62, expr="joy", look=(-0.4, 0.3), aR=(10, 12, 20), turn=-12))]
    for i in range(T["nlay"]):   # toss rhythm of the left arm: down-back to grab, up-forward to release
        tr = T["toss0"] + i * T["toss_dt"]
        k += [(tr - 0.09, dict(aL=(15, 30, 80))), (tr, dict(aL=(85, 25, 30), _e="out"))]
    k += [(T["toss0"] + T["nlay"] * T["toss_dt"] + 0.2, dict(aL=(20, 15, 30), expr="happy"))]
    return k


def toss_plan(dd):
    """Release point (Dad's left hand at release, from the posed rig) and landing point for every tossed layer."""
    keys = dad_keys(); plan = []
    for i in range(T["nlay"]):
        tr = T["toss0"] + i * T["toss_dt"]; dd.pose(track(keys, tr), tr); bpy.context.view_layer.update()
        plan.append((tr, H.wpos(dd.hand["L"])))
    return keys, plan


def shot_d1():
    door = S3.kitchen(fridge=True); door.rotation_euler = (0, 0, rad(105))
    b = buddy(); dd = dad(); ev = SHOT["d1"]["ev"]; board, pcs = sandwich()
    cam = K.camera((0.18, -1.3, 1.35), (0.15, 1.1, 1.1), 26)
    dk, plan = toss_plan(dd); F = T["flight"]
    bk = [(0, dict(x=-0.44, y=0.86, rz=40, expr="happy", look=(0.6, 0.2), aL=(0, 8, 15), aR=(0, 8, 15))), (1.2, dict(expr="joy", look=(0.6, 0.9))),
          (1.45, dict(aL=(15, 150, 25), aR=(15, 150, 25))), (2.6, dict(look=(0.5, 1.0)))]
    def jump(t, st):
        return dict(z=0.12 * max(0, math.sin(math.pi * min(1, max(0, (t - 1.7) / 0.32)))))
    def upd(t):
        ap(b, bk, t, "b", ev, jump); ap(dd, dk, t, "d", ev)
        for i, pc in enumerate(pcs):
            o = pc["o"]; tgt = Vector((BASE.x, BASE.y, pc["z"])) + pc["jit"]
            if i == 0:
                o.location = tgt; continue
            tr, p0 = plan[i - 1]
            if t < tr - T["toss_dt"] * 0.6:
                o.hide_render = True; continue
            o.hide_render = False
            if t < tr:   # in Dad's hand
                o.location = H.wpos(dd.hand["L"]) + Vector((0, 0, -0.02)); o.rotation_euler = (rad(70), 0, 0); continue
            u = t - tr
            if u < F:
                o.location = H.ballistic(p0, H.aim(p0, tgt, F), u); o.rotation_euler = (rad(70) + (2 * math.pi - rad(70)) * u / F, 0, pc["rz"] * u / F)
            else:
                o.location = tgt; o.rotation_euler = (0, 0, pc["rz"]); k = 1 - 0.25 * max(0, 1 - (u - F) / 0.08)
                o.scale = (1 / math.sqrt(k), 1 / math.sqrt(k), k * (LZ if pc["kind"] != "lettuce" else 1.4))
        zt = 1.08 + 0.32 * K._ease(t / 2.6)
        cam.location = Vector((0.18, -1.3, 1.35)).lerp(Vector((0.16, -1.2, 1.48)), K._ease(t / 2.6)); K.look_at(cam, (0.15, 1.1, zt))
    return upd


def shot_d2():
    door = S3.kitchen(fridge=True); door.rotation_euler = (0, 0, rad(105))
    b = buddy(); dd = dad(); p = frog(); ev = SHOT["d2"]["ev"]; board, pcs = sandwich()
    cam = K.camera((-0.2, -1.3, 1.32), (-0.2, 1.0, 1.08), 26)
    tf = T["fall"]; h = pcs[-1]["z"] - BASE.z; kk = 3 * G / (2 * h)
    # tipping stack: pivot on the left bottom edge, theta'' = (3g / 2h) sin(theta) (slender rigid stack), released at 0.8 rad
    piv = Vector((BASE.x - 0.1, BASE.y, BASE.z)); th, om, dt, ts = 0.07, 0.6, 1 / 600, []
    while th < 0.8:
        om += kk * math.sin(th) * dt; th += om * dt; ts.append((th, om))
    t_rel = tf + len(ts) * dt; th_r, om_r = ts[-1]
    def rot(theta):
        return Matrix.Rotation(-theta, 4, "Y")
    rnd = random.Random(7); free = {}
    bk = [(0, dict(x=-0.44, y=0.86, rz=40, expr="joy", look=(0.6, 1.0), aL=(15, 150, 25), aR=(15, 150, 25))),
          (0.45, dict(expr="worried", aL=(0, 8, 15), aR=(0, 8, 15), look=(0.5, 0.9))), (1.0, dict(expr="shock", look=(0.3, 1.0))),
          (1.3, dict(expr="joy", look=(0, 0.2))), (2.2, dict(expr="joy"))]
    dk = [(0, dict(x=0.8, y=0.98, rz=-62, expr="happy", look=(-0.4, 0.4), turn=-12, aL=(20, 15, 30), aR=(10, 12, 20))),
          (0.8, dict(expr="shock", aL=(30, 60, 140), aR=(30, 60, 140))), (1.6, dict(expr="joy"))]
    pkeys = [(0, dict(x=-1.0, y=0.74, rz=38, expr="happy", look=(0.5, 0.6))), (t_rel, dict(lean=-6)), (t_rel + 0.3, dict(lean=0))]
    hero_b, hero_p = len(pcs) - 1, 9   # top bread -> Buddy's head; a tomato slice -> Grump's mouth
    tb_land, tp_land = t_rel + 0.38, t_rel + 0.3
    def pose_at(c, keys, t):
        c.pose(track(keys, t), t); return head_top(c)
    hb = pose_at(b, bk, tb_land) + Vector((0, 0, pcs[hero_b]["th"] / 2)); pmo = None
    p.pose(track(pkeys, tp_land), tp_land); pmo = frog_mouth(p)
    def tower(t):
        if t < tf:   # wobble about the base centre, amplitude growing
            a = 0.08 * min(1, t / tf) * math.sin(2 * math.pi * 2.6 * t); return Matrix.Translation(BASE) @ Matrix.Rotation(-a, 4, "Y") @ Matrix.Translation(-BASE)
        k = min(len(ts) - 1, int((t - tf) / dt)); theta = ts[k][0] if k >= 0 else 0.07
        return Matrix.Translation(piv) @ rot(theta) @ Matrix.Translation(-piv)
    def ang(t):
        if t < tf:
            return -0.08 * min(1, t / tf) * math.sin(2 * math.pi * 2.6 * t)
        return -ts[min(len(ts) - 1, int((t - tf) / dt))][0]
    def upd(t):
        ap(b, bk, t, "b", ev); ap(dd, dk, t, "d", ev)
        def fr(t, st):
            if tp_land - 0.15 <= t < tp_land + 0.1:
                return dict(mouth=(0.9, 0.8))
            if tp_land + 0.1 <= t < tp_land + 0.6:
                return dict(mouth=(0.2 + 0.25 * math.sin(2 * math.pi * 5 * t) ** 2, 0.6), expr="joy")
        ap(p, pkeys, t, "p", ev, fr)
        for i, pc in enumerate(pcs):
            o = pc["o"]; rest = Vector((BASE.x, BASE.y, pc["z"])) + pc["jit"]
            o.scale = (1, 1, LZ if pc["kind"] != "lettuce" else 1.4)
            if t < t_rel:   # still one (wobbling / tipping) stack
                o.location = tower(t) @ rest; o.rotation_euler = (0, ang(t), pc["rz"]); continue
            if i < 3:       # the bottom three stay on the board
                o.location = rest; o.rotation_euler = (0, 0, pc["rz"]); continue
            if i not in free:   # released: velocity of that point on the rotating stack, plus a little spread
                M0 = tower(t_rel); p0 = M0 @ rest; r = p0 - piv
                v = Vector((-om_r * r.z, rnd.uniform(-0.35, 0.1), om_r * r.x))
                if i == hero_b:
                    v = H.aim(p0, hb, tb_land - t_rel)
                elif i == hero_p:
                    v = H.aim(p0, pmo, tp_land - t_rel)
                free[i] = (p0, v, rnd.uniform(-9, 9))
            p0, v, spin = free[i]; u = t - t_rel
            if i == hero_b and t >= tb_land:   # rides on Buddy's head
                o.location = head_top(b) + Vector((0, 0, pc["th"] / 2)); o.rotation_euler = b.head.matrix_world.to_euler(); continue
            if i == hero_p and t >= tp_land:
                o.hide_render = True; continue
            floor = (S3.CTR_H + pc["th"] / 2) if (p0 + v * u).y > S3.CTR_Y - 0.02 else pc["th"] / 2
            q = H.ballistic(p0, v, u, floor); o.location = q
            o.rotation_euler = (0, -th_r - (spin * u if q.z > floor + 1e-3 else spin * 0.3), pc["rz"])
        cam.location = Vector((-0.2, -1.3, 1.32)).lerp(Vector((-0.25, -1.18, 1.28)), K._ease(t / 2.2)); K.look_at(cam, (-0.23, 1.0, 1.06))
    return upd


# ---------------------------------------------------------------- Grandma: the table that never stops filling
MU = 0.3
DISHES = [("pancakes", 0.25, -0.2), ("pie", -0.28, -0.2), ("turkey", -0.08, 0.18), ("cookies", 0.25, 0.55), ("soup", -0.28, 0.6)]
X0 = 0.8   # where Grandma lets go of each dish


def dish_obj(kind, i):
    o = {"pancakes": S3.pancakes, "pie": S3.pie, "turkey": S3.turkey, "cookies": S3.cookies, "soup": S3.soup}[kind](f"dish{i}")
    return o


def slide_x(t, tp, xe):
    """Dish pushed at tp from X0 with the speed that friction (mu*g) stops exactly at xe."""
    a = MU * G; d = X0 - xe; v0 = math.sqrt(2 * a * d); ts = v0 / a; u = min(max(0.0, t - tp), ts)
    return X0 - (v0 * u - 0.5 * a * u * u), u < ts and t >= tp


def dining(full=False):
    S3.kitchen(fridge=False, table_h=TH, table_w=2.2); b = buddy(full); g = granny()
    objs = [dish_obj(k, i) for i, (k, y, x) in enumerate(DISHES)]
    return b, g, objs


def place_dishes(objs, t, g=None, carry=True):
    """Dish i: carried by Grandma from her side, set down at X0 at its time, then slides to its spot."""
    active = None
    for i, ((kind, y, xe), o) in enumerate(zip(DISHES, objs)):
        tp = T["dishes"][i] + T["carry"]
        if not carry:
            o.location = (xe, y, TH + 0.008); o.hide_render = False; continue
        if t < tp - 0.3:
            o.hide_render = True; continue
        o.hide_render = False
        if t < tp:   # carried in from her right side and set down
            u = seg(t, tp - 0.3, tp); o.location = lerp((1.35, y, 0.95), (X0, y, TH + 0.008), u) + Vector((0, 0, 0.06 * math.sin(math.pi * u)))
            active = o
        else:
            x, moving = slide_x(t, tp, xe); o.location = (x, y, TH + 0.008)
            if t < tp + 0.08:
                active = o
    if g is not None and active is not None:
        p = Vector(active.location); r = 0.14
        H.reach(g, "L", p + Vector((0.02, -r, 0.03)), guess=(60, 10, 40)); H.reach(g, "R", p + Vector((0.02, r, 0.03)), guess=(60, 10, 40))


def shot_g1():
    b, g, objs = dining(); ev = SHOT["g1"]["ev"]
    cam = K.camera((0.65, -1.6, 1.45), (0.55, 0.3, 0.86), 27)
    bk = [(0, dict(x=0.05, y=0.64, rz=0, expr="happy", look=(0.8, -0.6), aL=(0, 8, 15), aR=(0, 8, 15))), (0.6, dict(look=(-0.4, -0.8))),
          (1.0, dict(look=(-0.2, -0.9), expr="joy")), (1.3, dict(aL=(15, 150, 25), aR=(15, 150, 25))), (1.7, dict(look=(0.4, -0.8))),
          (2.2, dict(look=(0.6, -0.8), expr="happy"))]
    gk = [(0, dict(x=1.28, y=-0.02, rz=-90, expr="joy", look=(0, -0.3), turn=-25, aL=(10, 10, 20), aR=(10, 10, 20), lean=8))]
    def upd(t):
        ap(b, bk, t, "b", ev); ap(g, gk, t, "g", ev); place_dishes(objs, t, g)
        cam.location = Vector((0.65, -1.6, 1.45)).lerp(Vector((0.6, -1.5, 1.4)), K._ease(t / 2.6)); K.look_at(cam, (0.55, 0.3, 0.86))
    return upd


def shot_g2():
    b, g, objs = dining(full=True); ev = SHOT["g2"]["ev"]; ck = S3.cake("cake")
    cam = K.camera((0.15, -1.3, 1.3), (0.1, 0.4, 0.9), 30)
    c0 = T["cake"]; c1 = c0 + 0.3; c2 = c1 + math.sqrt(2 * 0.06 / G)   # carried in, let go 6 cm up, lands under gravity
    CP0 = Vector((0.95, 0.2, 1.05)); CP1 = Vector((0.15, 0.3, TH + 0.008 + 0.06)); CP2 = Vector((0.15, 0.3, TH + 0.008))
    bk = [(0, dict(x=0.05, y=0.68, rz=0, expr="content", look=(0, 0), lean=-10)), (0.5, dict(expr="sad", look=(0.6, 0))),
          (0.7, dict(aR=(70, 20, 100, 0))), (1.0, dict(aR=(80, 20, 95, 0))), (c2 + 0.02, dict(expr="shock", look=(0, -0.9), lean=0, _e="snap")),
          (c2 + 0.3, dict(aR=(10, 8, 20)))]
    gk = [(0, dict(x=0.95, y=0.6, rz=-55, expr="joy", look=(-0.6, -0.5), aL=(10, 10, 20), aR=(10, 10, 20)))]
    def upd(t):
        ap(b, bk, t, "b", ev); ap(g, gk, t, "g", ev)
        place_dishes(objs, t, carry=False)
        if t > c2:   # the thump makes every dish hop
            hop = 0.015 * max(0, math.sin(math.pi * min(1, (t - c2) / 0.11)))
            for o in objs:
                o.location.z += hop
        if t < c0:
            ck.hide_render = True
        else:
            ck.hide_render = False
            if t < c1:
                ck.location = lerp(CP0, CP1, seg(t, c0, c1))
            else:
                ck.location = H.ballistic(CP1, (0, 0, 0), t - c1, CP2.z)
            if t < c1 + 0.12:
                p = Vector(ck.location); H.reach(g, "L", p + Vector((-0.02, -0.25, 0.05)), guess=(70, 10, 30)); H.reach(g, "R", p + Vector((0.0, 0.26, 0.05)), guess=(70, 10, 30))
        if t < c2 - 0.05:   # Buddy rubs the stuffed belly with his left hand
            bf = H.wpos(b.spine) + Vector((0, -0.3, 0.17)) + Vector((0.04 * math.sin(2 * math.pi * 2 * t), 0, 0))
            H.reach(b, "L", bf, guess=(40, -10, 90))
        sh = 0.006 * math.sin(2 * math.pi * 25 * t) * max(0, 1 - (t - c2) / 0.25) if t > c2 else 0
        cam.location = Vector((0.15, -1.3, 1.3)) + Vector((0, 0, sh)); K.look_at(cam, (0.1, 0.4, 0.9))
    return upd


def shot_g3():
    b, g, objs = dining(full=True); ev = SHOT["g3"]["ev"]; ck = S3.cake("cake"); ck.location = (0.15, 0.3, TH + 0.008)
    p = frog(); bc = S3.big_cookie("bigcookie")
    cam = K.camera((-2.15, -1.35, 1.0), (-0.6, 0.4, 0.85), 32); H.dof(cam, (-1.28, -0.3, 0.75), 2.4)
    pk = [(0, dict(x=-1.28, y=-0.22, rz=-35, expr="joy", aL=(70, -20, 40), aR=(70, -20, 40))), (0.7, dict(expr="joy"))]
    bk = [(0, dict(x=0.05, y=0.68, rz=-30, expr="content", look=(-0.6, -0.2))), (0.55, dict(expr="worried", look=(-0.9, -0.3), _e="snap"))]
    def chew(t, st):
        return dict(mouth=(0.15 + 0.3 * math.sin(2 * math.pi * 4.5 * t) ** 2, 0.7))
    def upd(t):
        ap(b, bk, t, "b", ev); ap(p, pk, t, "p", ev, chew); place_dishes(objs, t, carry=False)
        m = frog_mouth(p); bc.location = m + Vector((0.0, -0.06, -0.09)); bc.rotation_euler = (rad(75), 0, rad(-20))
        H.reach(p, "L", bc.location + Vector((-0.1, 0.01, 0)), guess=(70, -10, 40)); H.reach(p, "R", bc.location + Vector((0.1, 0.01, 0)), guess=(70, -10, 40))
        if 0.55 <= t < 0.85:   # Buddy's stomach growls again: a little shake
            b.spine.rotation_euler.y += rad(2.5) * math.sin(2 * math.pi * 14 * t)
    return upd


BUILD = dict(m1=shot_m1, m2=shot_m2, d1=shot_d1, d2=shot_d2, g1=shot_g1, g2=shot_g2, g3=shot_g3)

if __name__ == "__main__":
    H.run(BUILD, TL, HERE)

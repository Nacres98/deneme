"""3D render of Boxhead Buddy #03 "When I'm Lucky" (Blender/Cycles). Run with the bpy venv:
  /root/.venvs/bpy/bin/python scene3d.py <shot> [--still 0.5] [--pct 50] [--samples 14]
Each lucky moment = wide shot -> close-up of the object -> smug face close-up (shallow depth of field), like the reference.
Physics: real gravity for the cans, the bottle flip (exactly one turn, lands upright, small damped wobble) and the paper ball."""
import math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3])); sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
from mathutils import Vector, Euler, Matrix  # noqa: E402
from tools.skit3d import kit as K, sets as Z, shot as H  # noqa: E402
from tools.skit3d.kit import rad, track  # noqa: E402
import timeline as TL  # noqa: E402

T = TL.T; AUD = str(HERE / "audio" / "gen"); SHOT = {s["id"]: s for s in TL.SHOTS}
G = 9.81
TH = 0.62


def ev(sid):
    return SHOT[sid]["ev"]


# ---------------------------------------------------------------- 1) vending machine: two cans for one
VM = (0.45, 1.2)           # machine origin (front face at y = 0.8)
KEY = Vector((VM[0] + 0.30, VM[1] - 0.418, 1.30))


def vend_set():
    Z.street(1.6); Z.vending("vend", *VM); return K.Char("buddy")


def shot_v1():
    b = vend_set(); e = ev("v1")
    bp = (0.3, 0.42); rz = H.rz_to(bp, (KEY.x, KEY.y))
    cam = K.camera((1.55, -1.15, 1.05), (0.3, 0.75, 0.95), 30)
    bk = [(0, dict(x=bp[0], y=bp[1], rz=rz, expr="happy", look=(0.6, 0.5), nod=-6)), (T["press"] + 0.15, dict(expr="neutral", look=(0.3, 1), nod=18, lean=6))]
    rest = Vector((bp[0] + 0.25, bp[1] - 0.05, 0.62))
    def upd(t):
        H.apply(b, bk, t, "b", e, AUD)
        u = K._ease((t - (T["press"] - 0.35)) / 0.33) - K._ease((t - (T["press"] + 0.1)) / 0.35)
        H.reach(b, "R", rest.lerp(KEY + Vector((0, -0.04, 0)), u), roll=-20, guess=(90, 10, 20))
        cam.location = Vector((1.55, -1.15, 1.05)).lerp(Vector((1.45, -1.05, 1.03)), t / 1.4); K.look_at(cam, (0.3, 0.75, 0.95))
    return upd


def shot_v2():
    vend_set().root.location = (-3, -3, -5)
    for o in ("vend_flap", "vend_push"):
        bpy.data.objects[o].hide_render = True
    cam = K.camera((VM[0] - 0.12, VM[1] - 1.05, 0.52), (VM[0] - 0.1, VM[1] - 0.3, 0.38), 30); H.dof(cam, (VM[0] - 0.1, VM[1] - 0.4, 0.32), 4)
    cans = [Z.can(f"drop{i}", (40, 110, 220)) for i in range(2)]
    def upd(t):
        for i, c in enumerate(cans):
            t0 = (T["can1"], T["can2"])[i]; u = t - t0
            x = VM[0] - 0.18 + 0.13 * i
            if u < 0:
                H.hide(c, True); continue
            H.hide(c, False)
            if u < T["fall"]:   # drops out of the chute lying on its side (g = 9.81)
                z = 0.405 - 0.5 * G * u * u; tip = 90
            else:
                z = 0.225; tip = 90 + 4 * math.exp(-8 * (u - T["fall"])) * math.sin(30 * (u - T["fall"]))
            c.location = (x - 0.06, VM[1] - 0.33, z + 0.033); c.rotation_euler = (0, rad(tip), rad(8 * i))
        cam.location = Vector((VM[0] - 0.12, VM[1] - 1.05, 0.52)).lerp(Vector((VM[0] - 0.11, VM[1] - 0.95, 0.5)), t / 1.1)
    return upd


def smug(b, cam, e, t, holds, t_end, cam0, cam1, aim, look=(0.5, 0)):
    """The smug close-up: lucky smirk, a slow tilt, eyes slide to the camera, slow push in."""
    keys = [(0, dict(x=0, y=0.3, rz=0, expr="lucky", look=look, tilt=0, nod=2)), (0.5, dict(tilt=-7, look=(0.7, 0.1))), (t_end, dict(tilt=-9, look=(0.8, 0.1)))]
    H.apply(b, keys, t, "b", e, AUD)
    for side, p in holds.items():
        H.reach(b, side, p, roll=-15 if side == "R" else 15, guess=(70, 5, 70))
    cam.location = Vector(cam0).lerp(Vector(cam1), K._ease(t / t_end)); K.look_at(cam, aim)


def shot_v3():
    b = vend_set(); e = ev("v3"); bpy.data.objects["vend"].location = (0.75, 1.15, 0)
    cam = K.camera((0.06, -0.66, 1.13), (0, 0.3, 1.08), 32); H.dof(cam, (0, 0.1, 1.1), 2.4)
    cans = [Z.can(f"held{i}", (40, 110, 220)) for i in range(2)]
    def upd(t):
        smug(b, cam, e, t, {"L": Vector((-0.12, 0.0, 0.82)), "R": Vector((0.12, 0.0, 0.82))}, 1.3, (0.06, -0.66, 1.13), (0.05, -0.56, 1.12), (0, 0.3, 1.04))
        for i, c in enumerate(cans):
            c.location = H.wpos(b.hand["LR"[i]]) + Vector(((-0.03, 0.03)[i], -0.06, -0.05)); c.rotation_euler = (0, 0, rad((-15, 15)[i]))
    return upd


# ---------------------------------------------------------------- 2) bottle flip: one turn, lands upright
LAND = Vector((0.1, -0.08, TH))


def flip_state(u, p0):
    """Bottle pose at u seconds after release: centre on a ballistic arc, one full turn, upright on landing, damped wobble."""
    tf = T["flight"]; c0 = p0 + Vector((0, 0, 0.1)); c1 = LAND + Vector((0, 0, 0.1)); v = H.aim(c0, c1, tf)
    if u < tf:
        c = H.ballistic(c0, v, u); ang = -360 * (u / tf); wob = 0
    else:
        c = c1; ang = 0; w = u - tf; wob = 9 * math.exp(-5 * w) * math.sin(22 * w)
    return c, ang, wob


def place_bottle(bt, c, ang, wob):
    if wob:   # rocking on its bottom edge
        bt.location = LAND; bt.rotation_euler = (rad(wob), 0, 0); return
    R = Euler((rad(ang), 0, 0)).to_matrix()
    bt.location = c - R @ Vector((0, 0, 0.1)); bt.rotation_euler = (rad(ang), 0, 0)


def room(table=True):
    Z.table_room(TH, table); return K.Char("buddy")


def shot_b1():
    b = room(); e = ev("b1"); bt = Z.bottle("bottle")
    cam = K.camera((0.02, -1.55, 1.0), (0.0, 0.4, 0.9), 35)
    bk = [(0, dict(x=0, y=0.42, expr="neutral", look=(0.3, 0.6), nod=8)), (T["toss"], dict(look=(0.2, 0.9), nod=14)),
          (T["toss"] + T["flight"] + 0.05, dict(expr="shock", look=(0.2, 0.9), lean=-5)), (1.27, dict(expr="shock", lean=-6))]
    def hand(t):
        k = [(0, dict(p=(0.30, 0.0, 0.86))), (T["toss"] - 0.18, dict(p=(0.26, -0.02, 0.74))), (T["toss"], dict(p=(0.22, -0.08, 0.98), _e="in")),
             (T["toss"] + 0.3, dict(p=(0.34, 0.02, 0.8)))]
        return Vector(track(k, t)["p"])
    p_rel = hand(T["toss"]) + Vector((0, -0.05, -0.1))
    def upd(t):
        H.apply(b, bk, t, "b", e, AUD); H.reach(b, "R", hand(t), roll=-15, guess=(60, 5, 60))
        H.reach(b, "L", Vector((-0.34, 0.05, TH + 0.06)), roll=10)
        if t < T["toss"]:
            bt.location = H.wpos(b.hand["R"]) + Vector((0, -0.05, -0.1)); bt.rotation_euler = (0, 0, 0)
        else:
            place_bottle(bt, *flip_state(t - T["toss"], p_rel))
    return upd


def shot_b2():
    b = room(); e = ev("b2"); bt = Z.bottle("bottle")
    cam = K.camera((0.24, -0.62, 0.69), (0.1, -0.05, 0.665), 46); H.dof(cam, LAND + Vector((0, 0, 0.1)), 2.8)
    p_rel = Vector((0.22, -0.13, 0.88)); off = T["flight"] - T["land2"]
    bk = [(0, dict(x=0, y=0.42, expr="shock", look=(0.2, 0.9), nod=14, lean=-4))]
    def upd(t):
        H.apply(b, bk, t, "b", e, AUD)
        H.reach(b, "R", Vector((0.34, 0.02, 0.8)), roll=-15); H.reach(b, "L", Vector((-0.34, 0.05, TH + 0.06)), roll=10)
        place_bottle(bt, *flip_state(t + off, p_rel))
        cam.location = Vector((0.24, -0.62, 0.69)).lerp(Vector((0.22, -0.55, 0.685)), t / 1.15); K.look_at(cam, (0.1, -0.05, 0.665))
    return upd


def shot_b3():
    b = room(); e = ev("b3"); bt = Z.bottle("bottle"); bt.location = (0.1, -0.08, TH)
    for o in ("table", "tableedge", "tablelip"):
        bpy.data.objects[o].location.y -= 0.1
    bt.location = (-0.17, -0.2, TH)
    cam = K.camera((0.06, -0.66, 1.13), (0, 0.3, 1.08), 32); H.dof(cam, (0, 0.1, 1.1), 2.4)
    def upd(t):
        smug(b, cam, e, t, {"L": Vector((-0.3, -0.05, TH + 0.06)), "R": Vector((0.3, -0.05, TH + 0.06))}, 1.3, (0.06, -0.66, 1.13), (0.05, -0.56, 1.12), (0, 0.3, 1.04), (-0.6, 0.3))
    return upd


# ---------------------------------------------------------------- 3) paper ball straight into the bin
BIN = (0.85, 0.8)
BTOP = Vector((BIN[0], BIN[1], 0.42 + 0.05))


def ball_pos(u, p0):
    tf = T["fly"]; v = H.aim(p0, BTOP, tf)
    if u < tf:
        return H.ballistic(p0, v, u)
    w = u - tf; return BTOP + Vector((0, 0, -min(0.4, 0.5 * G * w * w + 1.0 * w)))   # drops in (hidden by the bin wall)


def bin_room():
    b = room(False); Z.trash_bin("bin", *BIN); return b


def shot_c1():
    b = bin_room(); e = ev("c1"); ball = Z.paperball("ball")
    bp = (-0.45, 0.45); rz = H.rz_to(bp, BIN)
    cam = K.camera((-0.02, -1.75, 1.0), (-0.02, 0.6, 0.74), 30)
    bk = [(0, dict(x=bp[0], y=bp[1], rz=rz - 50, expr="neutral", look=(0.7, 0.2))), (0.35, dict(rz=rz - 45)),
          (T["throw"], dict(rz=rz - 25, lean=8, twist=-15)), (T["throw"] + 0.3, dict(lean=2, twist=0, look=(0.9, 0.2)))]
    def rh(t):
        k = [(0, dict(p=(0.0, -0.18, 0.92))), (0.3, dict(p=(0.02, -0.16, 0.9))), (T["throw"] - 0.2, dict(p=(0.25, 0.1, 1.15))),
             (T["throw"], dict(p=(0.18, -0.3, 1.2), _e="in")), (T["throw"] + 0.25, dict(p=(0.2, -0.3, 0.8)))]
        p = Vector(track(k, t)["p"]); return b.root.matrix_world @ p
    def upd(t):
        H.apply(b, bk, t, "b", e, AUD)
        hr = rh(t); H.reach(b, "R", hr, roll=-10, guess=(80, 10, 50))
        crump = H.osc(t, 0, 0.32, 9, 0, 1) or 0
        H.reach(b, "L", (b.root.matrix_world @ Vector((-0.02, -0.2, 0.9))) if t < 0.35 else (b.root.matrix_world @ Vector((-0.3, -0.05, 0.6))), roll=10)
        if t < T["throw"]:
            ball.location = H.wpos(b.hand["R"]) + Vector((0, 0, 0.0)); s = 1.25 - 0.25 * min(1, t / 0.32) + 0.05 * crump; ball.scale = (s, s, s)
        else:
            if not hasattr(upd, "p0"):
                upd.p0 = rh(T["throw"])
            ball.location = ball_pos(t - T["throw"], upd.p0); ball.rotation_euler = (rad(400 * t), rad(200 * t), 0)
    return upd


def shot_c2():
    b = bin_room(); e = ev("c2"); ball = Z.paperball("ball")
    b.root.location = (-0.45, 0.45, 0)
    cam = K.camera((BIN[0] - 0.55, BIN[1] - 0.75, 0.62), (BIN[0], BIN[1], 0.36), 32); H.dof(cam, BTOP, 3.2)
    p0 = Vector((-0.3, 0.25, 1.25)); off = T["fly"] - T["drop2"]
    def upd(t):
        b.pose(dict(x=-0.45, y=0.45, rz=60, expr="neutral"), t)
        ball.location = ball_pos(t + off, p0); ball.rotation_euler = (rad(400 * t), rad(200 * t), 0)
        cam.location = Vector((BIN[0] - 0.55, BIN[1] - 0.75, 0.62)).lerp(Vector((BIN[0] - 0.5, BIN[1] - 0.68, 0.6)), t)
    return upd


def shot_c3():
    b = bin_room(); e = ev("c3"); bpy.data.objects["bin"].location = (0.55, 1.1, 0)
    cam = K.camera((0.06, -0.66, 1.13), (0, 0.3, 1.08), 32); H.dof(cam, (0, 0.1, 1.1), 2.4)
    def upd(t):
        smug(b, cam, e, t, {"L": Vector((-0.3, 0.2, 0.55)), "R": Vector((0.32, 0.25, 0.58))}, 1.3, (0.06, -0.66, 1.13), (0.05, -0.56, 1.12), (0, 0.3, 1.04), (0.7, 0.2))
    return upd


# ---------------------------------------------------------------- 4) a note on the sidewalk
STOP = -0.05
NOTE = Vector((STOP + 0.42, 0.25, 0.002))


def walker(t, t_stop):
    x0 = STOP - 0.9 * t_stop
    if t < t_stop:
        x = x0 + 0.9 * t; w = H.walk(t, 1.0)
    else:
        x = STOP; k = max(0, 1 - (t - t_stop) / 0.2); w = H.walk(t_stop, 1.0); w = {kk: (tuple(a * k for a in vv) if isinstance(vv, tuple) else vv * k) for kk, vv in w.items()}
    return x, w


def shot_d1():
    Z.street(1.6); b = K.Char("buddy"); e = ev("d1"); note = Z.bill("note"); note.location = NOTE; note.rotation_euler = (0, 0, rad(20))
    cam = K.camera((0.9, -1.55, 0.95), (0.0, 0.3, 0.7), 30)
    def upd(t):
        x, w = walker(t, T["notice"] - 0.05)
        st = dict(x=x, y=0.25, rz=90, expr="happy", look=(0, 0), **{k: v for k, v in w.items() if k != "z"})
        st["z"] = w["z"]
        if t > T["notice"]:
            u = K._ease((t - T["notice"]) / 0.2); st.update(expr="shock", nod=28 * u, look=(0.0, 0.9 * u), turn=-10 * u)
        m = H.lipsync.mouth(e, "b", t, AUD) if hasattr(H, "lipsync") else None
        if m is not None:
            st["mouth"] = m
        b.pose(st, t)
        K.look_at(cam, (x * 0.6 + 0.1, 0.3, 0.72))
    return upd


def shot_d2():
    Z.street(1.6); b = K.Char("buddy"); note = Z.bill("note"); note.location = NOTE; note.rotation_euler = (0, 0, rad(20))
    cam = K.camera((NOTE.x + 0.5, NOTE.y - 0.4, 0.3), NOTE + Vector((-0.05, 0.05, 0.06)), 32); H.dof(cam, NOTE, 4)
    tp = T["pick"]
    keys = [(0, dict(x=STOP, y=0.25, rz=90, expr="shock", nod=28, look=(0, 0.9))), (tp - 0.3, dict(lean=10, lL=(10, 20), lR=(10, 20))),
            (tp, dict(lean=48, lL=(70, 120), lR=(70, 120), nod=20, expr="happy")), (tp + 0.35, dict(lean=15, lL=(20, 35), lR=(20, 35))), (1.2, dict(lean=5, lL=(5, 10), lR=(5, 10)))]
    def upd(t):
        st = track(keys, t); b.pose(st, t)
        grab = NOTE + Vector((0, 0, 0.05))
        u = K._ease((t - (tp - 0.35)) / 0.35)
        hr = (b.root.matrix_world @ Vector((0.3, 0, 0.6))).lerp(grab, u) if t < tp else grab.lerp(b.root.matrix_world @ Vector((0.25, -0.25, 0.85)), K._ease((t - tp) / 0.5))
        H.reach(b, "R", hr, roll=-20, guess=(80, 10, 20))
        if t >= tp:
            note.location = H.wpos(b.hand["R"]) + Vector((0, 0, -0.06)); note.rotation_euler = (rad(70), 0, rad(90))
    return upd


def shot_d3():
    Z.street(1.6); b = K.Char("buddy"); e = ev("d3"); note = Z.bill("note")
    cam = K.camera((0.06, -0.66, 1.13), (0, 0.3, 1.08), 32); H.dof(cam, (0, 0.1, 1.1), 2.4)
    def upd(t):
        up = Vector((0.2, -0.08, 1.12)).lerp(Vector((0.21, -0.1, 1.16)), K._ease(t / 1.7))
        smug(b, cam, e, t, {"R": up, "L": Vector((-0.3, 0.1, 0.6))}, 1.7, (0.06, -0.66, 1.13), (0.04, -0.54, 1.12), (0.03, 0.3, 1.06))
        note.location = H.wpos(b.hand["R"]) + Vector((0, -0.07, 0.07)); note.rotation_euler = (rad(90 - 8), rad(12 * math.sin(3 * t)), rad(-12))
    return upd


H.run({"v1": shot_v1, "v2": shot_v2, "v3": shot_v3, "b1": shot_b1, "b2": shot_b2, "b3": shot_b3, "c1": shot_c1, "c2": shot_c2, "c3": shot_c3,
       "d1": shot_d1, "d2": shot_d2, "d3": shot_d3}, TL, HERE)

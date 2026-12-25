"""Episode 1, shot by shot: blocking, acting, camera and light. Each shot function gets the local time t and sets the whole scene."""
import math, sys
from pathlib import Path
E = Path(__file__).resolve().parent; H = E.parents[1]; sys.path[:0] = [str(H.parents[1]), str(H)]
import numpy as np
from edit import SHOTS, START, VO_EV   # noqa: E402
from tools.film3d import speech
FPS = 24; AUD = str(E / "audio" / "vo")
S = lambda t, a, b: float((lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a)))))
mix = lambda a, b, u: tuple(np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u)
bump = lambda t, a, w: math.exp(-((t - a) / w) ** 2)


def wob(t, s=0, f=1.0):   # smooth organic noise in -1..1
    return (math.sin(t * 1.7 * f + s * 5.1) + .6 * math.sin(t * 2.9 * f + s * 2.3 + 1) + .35 * math.sin(t * 5.3 * f + s * 7.7)) / 1.95


class Film:
    def __init__(s):
        import bpy, cast, sets; from tools.skit3d import kit as K
        s.bpy, s.K, s.sets = bpy, K, sets; s.lift = sets.Lift(); s.hall = sets.Hall(); s.A = {"max": cast.max_(), "zoe": cast.zoe(), "pic": cast.pickett()}; s.cam = K.camera((0, -3, 1.4), (0, 0, 1.2), 50); s.cam.data.dof.use_dof = True
        # props: phone, pizza box
        s.phone = K.empty("phone"); K.block("ph", (.074, .152, .009), K.mat("phb", (24, 24, 30), .3), s.phone, bevel=.006); s.scr = K.mat("phs", (120, 190, 255), .3, emit=1.6); K.block("phsc", (.066, .140, .002), s.scr, s.phone, (0, 0, -.0048), bevel=.0009)
        s.box = K.empty("box"); cb = K.mat("card", (222, 178, 122), .85); K.block("bx1", (.37, .37, .042), cb, s.box, bevel=.004); K.block("bx2", (.376, .376, .010), cb, s.box, (0, 0, .024), bevel=.003); red = K.mat("cardr", (190, 44, 36), .7); K.cyl("bxl", .10, .10, .0015, red, s.box, (0, 0, .0288), seg=48); K.cyl("bxl2", .082, .082, .0018, cb, s.box, (0, 0, .0290), seg=48)
        for a in (0, 1, 2): K.cyl(f"bxp{a}", .018, .018, .0022, red, s.box, (.04 * math.cos(a * 2.1 + .4), .04 * math.sin(a * 2.1 + .4), .0292), seg=20)
        s.T = 0

    # --- helpers
    def camera(s, pos, tgt, lens=50, roll=0, focus=None, f=2.8, shake=.0, t=0):
        from mathutils import Vector, Quaternion
        p = np.asarray(pos, float) + .0035 * np.array([wob(t, 1, .8), wob(t, 2, .7), wob(t, 3, .9)]) + shake * np.array([wob(t, 4, 9), wob(t, 5, 8), wob(t, 6, 11)]); g = np.asarray(tgt, float) + shake * .6 * np.array([wob(t, 7, 10), 0, wob(t, 8, 9)])
        s.cam.location = p; q = (Vector(g) - Vector(p)).to_track_quat("-Z", "Y"); s.cam.rotation_mode = "QUATERNION"; s.cam.rotation_quaternion = q @ Quaternion((0, 0, 1), math.radians(roll + shake * 40 * wob(t, 9, 7))); s.cam.data.lens = lens; d = s.cam.data.dof
        d.aperture_fstop = f; d.focus_distance = float(np.linalg.norm(np.asarray(focus if focus is not None else tgt, float) - p))

    def act(s, who, loc, yaw=0, look=None, face=None, hk=.72, tilt=0, lean=0, roll=0, twist=0, hands=None, breath=1.0, blink=(), crouch=0, lift=0, shrug=0, feet=None, tremble=0, listen=True):
        a = s.A[who]; T = s.T; sd = {"max": 0, "zoe": 3, "pic": 6}[who]; f = dict(face or {})
        o, w, r = speech.mouth(AUD, VO_EV, who, T); f["open"] = max(f.get("open", 0), o * f.pop("say", 1.0)); f["wide"] = f.get("wide", 1.0) * w; f["round"] = max(f.get("round", 0), r * (o > .02))
        br = math.sin(T * 1.9 + sd) * breath; lean = lean + .5 * br + 1.0 * o; roll = roll + .6 * wob(T, sd, .5); b = f.get("blink", 0)
        per = 2.9 + .4 * sd / 3; ph = (T + sd * .77) % per; b = max(b, bump(ph, .12, .055), *[bump(T - START[s.sid], q, .06) for q in blink]) if f.pop("autoblink", True) else b; f["blink"] = min(1, b)
        hy = hp = ex = ey = 0
        if look is not None:
            hz = loc[2] + lift - crouch + a.hip + a.neckz + a.hs * a.head.c * .9; dx, dy, dz = np.asarray(look, float) - V3(loc[0], loc[1], hz); y = (math.degrees(math.atan2(dx, -dy)) - yaw - twist + 180) % 360 - 180; p = math.degrees(math.atan2(dz, math.hypot(dx, dy))) - lean
            hy = max(-68, min(68, y * hk)); hp = max(-34, min(38, p * hk)); ex = max(-30, min(30, y - hy)); ey = max(-24, min(24, p - hp))
        tr = tremble * .8; f["look"] = (ex + 1.1 * round(wob(T, sd + 1, .9) * 1.6) + tr * wob(T, sd, 14), ey); hd = (hy + 1.6 * wob(T, sd + 2, .6) + tr * wob(T, sd + 9, 16), hp + 1.0 * wob(T, sd + 4, .7) - 3.0 * o, tilt + 1.2 * wob(T, sd + 5, .5))
        a.master.location = (0, 0, 0); a.master.rotation_euler = (0, 0, 0); a.pose(loc, yaw, lean, roll, twist, crouch, hd, hands, feet, shrug + .25 * max(br, 0), f, lift); return a

    def hold_phone(s, up=1.0):
        def h(a):
            w, d = a.w, a.d; p = w((.10, -.24 - .02 * up, .06 + .15 * up)); fd = d((-.35, -.35, .80)); pd = d((-.12, .92, .42)); return {"L": (p, fd, pd, "hold", d((.6, .5, -1)))}
        return h

    def attach(s, o, hand, loc, rot=(0, 0, 0)):
        from mathutils import Matrix, Euler; o.matrix_basis = hand.o.matrix_basis @ Matrix.Translation(loc) @ Euler([math.radians(q) for q in rot]).to_matrix().to_4x4()

    def carry(s, a, dz=0.0, tilt=0.0):
        """Both hands under the pizza box, held against the belly."""
        def h(q):
            w, d = q.w, q.d; c = w((0, -.435, .115 + dz)); s.box.location = tuple(c); s.box.rotation_euler = (math.radians(tilt), 0, math.radians(s.pyaw)); hh = {}
            for sd, k in ((-1, "R"), (1, "L")): hh[k] = (w((sd * .252, -.405, .098 + dz)), d((-sd, -.30, -.10)), d((-sd * .55, -.1, 1)), (.30, .30, .32, .36, .75), d((sd * .9, .35, -1)))   # hands hold the box by its sides, thumbs on top
            return hh
        return h

    def pick(s, loc, yaw=0, **k): s.pyaw = yaw; return s.act("pic", loc, yaw, hands=s.carry(None, k.pop("dz", 0), k.pop("btilt", 0)), **k)

    def frame(s, sid, t):
        s.sid = sid; s.T = START[sid] + t; hall = sid in ("14b", "15", "16", "17", "18", "19", "20", "21"); s.hall.on(hall)
        for a in s.A.values(): a.show(True)
        for o in (s.phone, *s.phone.children, s.box, *s.box.children): o.hide_render = False
        s.A["pic"].cap.location = (0, .004, .014); s.A["pic"].cap.rotation_euler = (0, 0, 0); s.lift.wallset(()); s.lift.open(0); s.lift.lights(); s.lift.show("7"); s.K.glow = None
        for b in s.lift.btn: s.lift.press(b, 0, .0)
        s.lift.press("7", 0, .9); s.lift.btn["L"][0].location.y = -.012; s.sets.glow(s.lift.eye, 1.5); s.scr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.6
        getattr(s, "s" + sid)(t)
        if sid not in ("02", "03", "04", "05", "07"): [setattr(o, "hide_render", True) for o in (s.phone, *s.phone.children)]

    def only(s, *w):
        for k, a in s.A.items(): a.show(k in w)
        if "pic" not in w: [setattr(o, "hide_render", True) for o in (s.box, *s.box.children)]

    BT = (.80, -.9795, 1.32)   # the 13 1/2 button

    def bt(s, out, on, press=0):
        e, m = s.lift.btn["13½"]; s.lift.press("13½", press, on); e.location.y = .012 - .024 * out + .007 * press; e.scale = (.55 + .45 * out,) * 3 if out < 1 else (1, 1, 1); s.lift.lights(pt=on * .22)

    def finger(s, tip, spread=0.0):
        def h(a): return {"R": (V3(*tip) + V3(-.0285, .150 + spread, .012 + .0), (0, -1, -.07), (0, .05, -1), "point", (-.4, .5, -1))}
        return h

    # --- the shots ----------------------------------------------------------
    def s01(s, t):
        s.only("max"); s.bt(S(t, .25, .80), .25 + 1.5 * S(t, .5, 1.1) + .12 * math.sin(t * 5)); s.lift.wallset(("left",)); u = S(t, 0, 3.2); app = S(t, 1.25, 2.3)
        tip = mix((.62, -.84, 1.20), (.796, -.957, 1.314), app) + V3(0, .006 * math.sin(3 * t), .003 * math.sin(5 * t)); fd = V3(.80, -.60, .06); xx = V3(.60, .80, 0)
        s.act("max", (.22, -.60, 0), 58, look=s.BT, face=dict(brow=(.5, 0)), hands={"R": (tip - fd * .152 - xx * .0285, fd, (0, .05, -1), "point", (-.5, -.2, -1))})
        s.camera(mix((.66, -.50, 1.415), (.73, -.60, 1.365), u), mix((.80, -.99, 1.335), (.80, -.99, 1.322), u), 46, focus=s.BT, f=5.0, t=t)

    def s02(s, t):
        s.bt(1, 1.3); s.lift.wallset(("front",)); s.lift.lights(pt=.3, key=11, fill=6); no = S(t, .25, .6); tn = S(t, 1.55, 1.85) - S(t, 2.55, 2.85); g = S(t, 2.75, 3.1)
        hz = (-.36, .02, 1.5); s.act("max", (.36, -.36, 0), 40 - 34 * tn, look=mix(s.BT, (-.55, -1.15, 1.52), tn), face=dict(smile=.1 + .75 * g, skew=.8 * g, brow=(.45 - .1 * tn, 0), browl=.6 * g, lid=(2, 0)), hands=s.finger(mix((.62, -.80, 1.22), (.66, -.80, 1.26), g)))
        look = mix((-.30, -.45, 1.0), (.36, -.36, 1.5), no); a = s.act("zoe", (-.32, .06, 0), 14, look=look, face=dict(brow=(-.1, .75 * S(t, .5, .9)), squint=.45 * S(t, .5, .9), smile=-.25), hands=s.hold_phone(1 - .15 * no), tilt=-4 * S(t, 1.6, 2)); s.attach(s.phone, a.limb["hL"], (0, -.075, -.026))
        s.pick((.02, .72, 0), 4, look=(-.3, -1.5, 1.9), face=dict(brow=(.2, -.2))); s.camera(mix((-.10, -2.36, 1.44), (-.07, -2.22, 1.44), S(t, 0, 3.4)), (.03, 0, 1.36), 42, focus=(-.3, -.05, 1.5), f=2.4, t=t)

    def s03(s, t):
        s.only("max"); p = S(t, .32, .42) - .5 * S(t, .75, .95); s.bt(1, 1.3 + 2.0 * S(t, .40, .5), p); s.lift.wallset(("left",)); d = mix((.80, -.950, 1.318), (.80, -.9785, 1.318), S(t, .15, .42)); s.act("max", (.62, -.52, 0), 24, look=s.BT, hands=s.finger(mix(d, (.79, -.93, 1.315), S(t, .8, 1.1))))
        s.camera((.60 - .01 * t, -.86, 1.385), (.80, -.975, 1.322), 50, focus=s.BT, f=6.3, t=t)

    def s04(s, t):
        s.bt(1, 1.8); s.lift.wallset(("front",)); s.lift.lights(key=13, fill=7); s.act("max", (.52, -.52, 0), 10, look=(-.3, 0, 1.5)); lk = S(t, .15, .32); a = s.act("zoe", (-.24, .0, 0), 12, look=mix((.8, -1, 1.3), (.42, -.75, 1.48), lk), face=dict(brow=(-.25, .35), browl=.9 * S(t, .9, 1.1), squint=.55, smile=-.35, skew=.5), hk=.8, hands=s.hold_phone(.5), blink=(.24,), tilt=3); s.attach(s.phone, a.limb["hL"], (0, -.075, -.026))
        s.pick((-.55, .75, 0), 4, look=(0, -1.5, 1.9)); s.camera(mix((-.02, -1.62, 1.50), (-.03, -1.52, 1.50), S(t, 0, 1.7)), (-.21, 0, 1.475), 66, focus=(-.22, -.14, 1.5), f=1.8, t=t)

    def s05(s, t):
        s.bt(1, 1.4); s.lift.wallset(("front",)); s.lift.lights(key=12, fill=7); v = S(t, .15, .55); pz = S(t, 1.75, 2.1)
        s.act("max", (.44, -.28, 0), 20 + 95 * v, look=(0, .7, 1.7)); a = s.act("zoe", (-.45, -.22, 0), -20 - 90 * v, look=(0, .7, 1.7)); s.phone.location = (0, 0, -5)
        s.pick((.0, .60, 0), 0, look=mix(mix((.3, -.3, 1.45), (-.4, -.3, 1.5), S(t, 1.0, 1.25)), (0, -.2, .9), pz - S(t, 2.9, 3.2)), face=dict(brow=(.75, -.8), smile=.25 * (1 - pz) - .3 * pz), dz=.03 * pz, shrug=.6 * bump(t, .35, .25) + .5 * bump(t, 2.3, .4), tilt=4 * wob(t, 3, .8))
        s.camera(mix((0, -1.98, 1.34), (0, -1.84, 1.38), S(t, 0, 3.7)), (0, .5, 1.49), 48, focus=(0, .42, 1.6), f=2.0, t=t)

    def s06(s, t):
        s.only(); d = S(t, 1.9, 2.5); fl = 1 if t < 1.9 else (0.35 + .65 * (math.sin(t * 47) > .1)) * (1 - d); s.bt(1, 1.6); s.lift.lights(top=26 * fl, key=5 * fl, fill=1.2 * fl, lamp=2.6 * fl, panel=1.4 * (.25 + .75 * fl), red=9 * d, pt=.35, rim=5 * fl); s.sets.glow(s.lift.eye, 4 + 6 * bump(t, .7, .3) + 14 * d); s.lift.wallset(("left",))
        s.camera(mix((.70, -.38, 1.45), (.775, -.72, 1.485), S(t, 0, 3.3)), (.80, -1.0, 1.485), 44, focus=(.80, -.99, 1.49), f=4.0, t=t)

    def jolt(s, t, a=.35): return math.exp(-max(0, t - a) * 2.6) * (t > a)

    def s07(s, t):
        j = s.jolt(t, .30); fl = .5 + .5 * (math.sin(t * 53) * math.sin(t * 17) > -.2); s.lift.wallset(("front", "ceil")); s.lift.lights(top=16 * fl * (1 - .7 * S(t, .3, 1.2)), key=3 * fl, fill=2.5, red=16 * S(t, .3, .5), red2=5 * S(t, .3, .5), lamp=2 * fl); s.bt(1, 2); s.lift.lights
        k = S(t, .28, .42) - .55 * S(t, .7, 1.4); w = lambda q: 11 * j * math.sin(13 * (t - .3) + q); sc = dict(open=.55 * S(t, .3, .4), brow=(.9, -.6), lid=(9, -6), autoblink=False)
        s.act("max", (.40, -.42, 0), 30 - 60 * k, look=(-.3, -.9, 1.75), face=sc, lean=14 * k + w(0), roll=16 * k + w(1), crouch=.13 * k, hands=lambda a: {"R": (a.w((-.42, -.20, .48 + .1 * k)), a.d((-.6, -.4, .8)), a.d((-.5, -.8, 0)), "splay"), "L": (a.w((.44, -.18, .42 + .1 * k)), a.d((.7, -.4, .6)), a.d((.4, -.8, 0)), "splay")}, feet={"R": ((.24, -.36, 0), 20), "L": ((.56, -.52, .10 * bump(t, .5, .15)), 40)})
        a = s.act("zoe", (-.38, -.12, 0), 10, look=(.1, -.9, 1.7), face={**sc, "open": .4 * S(t, .3, .4)}, lean=10 * k + w(2), roll=-14 * k + w(3), crouch=.10 * k, hands=lambda a: {"R": (V3(-.93, -.05, 1.03), (-.2, -1, .1), (-.2, 0, -1), "fist"), "L": (a.w((.36, -.28, .34)), a.d((.5, -.8, .3)), a.d((.2, -.5, -1)), "splay")}); s.phone.location = (-.12 + .1 * k, -.5, .02 + 1.1 * max(0, 1 - ((t - .3) / .45) ** 2) * (t > .3) + (t <= .3) * 1.1); s.phone.rotation_euler = (t * 9 * (t < .75), .3, 1)
        s.pick((.02, .62, 0), 0, look=(0, -.5, 1.0), face={**sc, "round": .8}, lean=-8 * k + w(4), roll=8 * k + w(5), crouch=.08 * k, dz=.10 * k, btilt=8 * j * math.sin(15 * t)); s.camera((-.62, -1.78, 2.22), (.05, .05, .98), 25, roll=7 * j * math.sin(11 * (t - .3)), focus=(0, -.1, 1.2), f=5.6, shake=.055 * j + .006, t=t)

    def s08(s, t):
        s.only(); q = ("7", "6", "5", "4", "3", "2", "1", "L", "-1", "-9", "-47", "-208", "?", "??", "???"); i = min(len(q) - 1, int(len(q) * (S(t, -.2, 1.65) ** .9))); s.lift.show(q[i]); s.lift.lights(top=1.2, key=.6, fill=.8, red=7, red2=1.5, lamp=.12, rim=1); s.lift.wallset(("back",)); y = -1.0
        s.camera(mix((.10, .15, 1.72), (.02, -.28, 1.98), S(t, 0, 1.6)), (0, y, 2.29), 46, focus=(0, y, 2.3), f=3.2, shake=.008, t=t)

    RED = dict(top=1.6, key=2.4, fill=3.2, rim=3, red=10, red2=3.0, lamp=.15, panel=.5)

    def s09(s, t):
        s.lift.wallset(("front", "panel", "right")); s.lift.lights(**{**s.RED, "fill": 26, "key": 8, "top": 4, "pt": 5}); m = t * 7.4; hit = abs(math.sin(m)); tg = V3(.80, -.965, 1.32 - .355 - .1 + .0) + V3(.05 * math.sin(m * .5), 0, .06 + .05 * math.sin(m * .33)); s.lift.press("L", hit > .6, 1.5 * (hit < .5))
        s.act("zoe", (.44, -.36, 0), 30, look=mix((.8, -1.0, 1.05), (.1, .0, 1.5), S(t, 1.05, 1.25) - S(t, 1.75, 1.95)), face=dict(brow=(.35, .55), lid=(8, -4), say=1.25), lean=-13, crouch=.03, hands={"R": (tg + V3(-.03, .155 + .07 * hit, .02), (.05, -1, -.12), (0, .1, -1), "point", (-.6, .4, -1)), "L": ((.96, -.62, 1.42), (.2, -.5, 1), (1, -.2, 0), "splay", (.4, .6, -1))}, tremble=.5, roll=2 * math.sin(m))
        s.act("max", (-.22, .12, 0), 25, look=(.45, -.6, 1.5), face=dict(brow=(.9, -.8), lid=(6, -4), open=.08), tremble=.5); s.pick((.20, .74, 0), 0, look=(.5, -.8, 1.4), face=dict(brow=(.8, -.8), lid=(6, 0)), dz=.04)
        s.camera(mix((.74, -1.72, 1.34), (.70, -1.60, 1.35), S(t, 0, 2.6)), (.27, -.25, 1.40), 36, focus=(.46, -.55, 1.5), f=2.8, shake=.012, t=t)

    def s10(s, t):
        s.only(); s.lift.wallset(("left",)); s.lift.lights(**{**s.RED, "panel": 16, "fill": 10}); u = S(t, .55, 1.35); e, m = s.lift.btn["L"]; s.lift.press("L", 0, 1.4 * (1 - S(t, .1, .45)) * (.5 + .5 * (math.sin(t * 60) > 0))); e.location.y = -.012 + .036 * u; s.camera(mix((.74, -.62, 1.02), (.77, -.70, .95), S(t, 0, 1.6)), (.80, -1.0, .872), 50, focus=(.8, -.98, .865), f=5.0, shake=.002, t=t)

    def s11(s, t):
        s.lift.wallset(("front",)); s.lift.lights(**{**s.RED, "fill": 9, "key": 8, "panel": .3}); lk = S(t, 1.35, 1.6); s.act("zoe", (-.52, .34, 0), 20, look=(.3, -.6, 1.5), face=dict(brow=(.8, -.8), lid=(8, -4)), tremble=.4); s.pick((-.10, .85, 0), 0, look=(0, -1.5, 1.9))
        s.act("max", (.20, .0, 0), 6, look=mix((.62, -1.0, 1.0), (-.02, -1.75, 1.45), lk), face=dict(brow=(.95, -.95), lid=(4 + 8 * lk, -6), smile=-.35, open=.03), hk=.85, tremble=.6, blink=(1.32,)); s.camera(mix((.12, -1.55, 1.42), (.15, -1.42, 1.42), S(t, 0, 2)), (.20, 0, 1.405), 62, focus=(.2, -.14, 1.42), f=1.8, shake=.002, t=t)

    def s12(s, t):
        s.lift.wallset(("front",)); s.lift.lights(**{**s.RED, "fill": 8, "key": 6}); sw = S(t, 1.6, 1.9); s.act("max", (.55, .45, 0), -8, look=(0, .6, 1.7)); s.pick((.03, .50, 0), 2, look=mix((.5, -1.2, 1.5), (0, -1, 2.5), S(t, .1, .35)), face=dict(brow=(1.0, -1.0), lid=(9, -7), smile=-.35), dz=.05, tremble=1.0, blink=(1.75,), shrug=.8, tilt=-5 * sw)
        s.K; s.camera(mix((.05, -1.42, 1.60), (.04, -1.32, 1.60), S(t, 0, 2.3)), (.02, .5, 1.60), 60, focus=(.02, .33, 1.6), f=1.8, shake=.002, t=t)

    def s13(s, t):
        s.lift.wallset(("front",)); s.lift.lights(**{**s.RED, "fill": 10, "key": 9, "red": 12}); q = S(t, 3.15, 3.5); sp = (.5, -.95, 1.6); up = (.1, -1.5, 2.15)
        F = dict(brow=(.8, -.8), lid=(7, -5), smile=-.2); g = S(t, 1.6, 2.4)
        s.act("max", (-.47, .42, 0), 12, look=mix(up, (0, .3, 1.75), q), face={**F, "smile": -.3 - .2 * q}, tremble=.6, shrug=.6); s.act("zoe", (.47, .40, 0), -12, look=mix(up, (0, .3, 1.72), S(t, 3.35, 3.65)), face={**F, "brow": (.5, -.3)}, tremble=.4, hands=lambda a: {"R": (a.w((-.10, -.17, .26)), a.d((.8, -.2, .5)), a.d((0, 1, 0)), "relax"), "L": (a.w((.12, -.19, .20)), a.d((-.8, -.2, .4)), a.d((0, 1, 0)), "relax")})
        s.pick((0, .66, 0), 0, look=mix(up, (0, -1.9, 1.35), S(t, 3.55, 3.8)), face={**F, "brow": (1, -1), "open": .10 * S(t, 3.6, 3.9)}, dz=.06, tremble=.9, shrug=.8); s.camera(mix((0, -1.85, .66), (0, -1.62, .72), S(t, 0, 4.4)), (0, .5, 1.36), 33, focus=(0, .3, 1.5), f=3.5, shake=.004, t=t)

    def s14(s, t):   # sudden stop, silence, ding; a line of light climbs the faces
        j = math.exp(-t * 4.5) * (t > .05); k = S(t, .9, 2.0); L = S(t, 3.0, 4.6); s.lift.wallset(("front",)); s.lift.lights(top=1.4 + 3.5 * k, key=2 + 2 * k, fill=3, red=9 * (1 - k), red2=2 * (1 - k), lamp=.15 + .5 * k, rim=3, slit=6 * L); s.lift.show("13½"); d = (0, -1.2, 1.35)
        F = dict(brow=(.75, -.6), lid=(6, -4)); s.act("max", (-.40, .22, 0), 8, look=mix((-.1, -1, 1.9), d, S(t, 1.2, 1.5)), face={**F, "open": .10 * L}, crouch=.05 * j, lean=-7 * j); s.act("zoe", (.38, .20, 0), -8, look=mix((.1, -1, 1.9), d, S(t, 1.3, 1.6)), face={**F, "brow": (.4, .1), "squint": .4 * L}, crouch=.06 * j, lean=-6 * j)
        s.pick((0, .62, 0), 0, look=mix((0, -1, 2.0), d, S(t, 1.45, 1.8)), face={**F, "brow": (.9, -.9)}, crouch=.05 * j, lean=-5 * j, dz=.04); s.camera(mix((0, -2.05, 1.42), (0, -1.78, 1.46), S(t, .6, 5.0)), (0, .3, 1.42), 44, focus=(0, .1, 1.5), f=3.2, shake=.05 * j, t=t)

    def dusk(s, **k): s.lift.lights(**{**dict(top=2.2, key=0, fill=0, lamp=.35, red=0, rim=2, panel=.5, door=0), **k})

    def s14b(s, t):
        s.only(); s.lift.show("13½"); s.lift.open(.02 + .16 * S(t, .1, 1.9)); s.hall.set(t); s.dusk(top=1.6, slit=0); s.lift.wallset(("back",)); s.camera(mix((0, 1.2, 1.25), (0, .95, 1.27), S(t, 0, 2)), (0, -1.1, 1.30), 40, focus=(0, -1.1, 1.3), f=3.5, t=t)

    def s15(s, t):
        s.lift.show("13½"); s.lift.open(.18 + .82 * S(t, -.3, 2.2)); s.hall.set(t + 1.8); s.dusk(rim=5); s.lift.wallset(("back",)); s.A["pic"].show(False); [setattr(o, "hide_render", True) for o in (s.box, *s.box.children)]; u = S(t, .3, 3.9); up = mix((0, -5, 1.2), (0, -8, 4.6), S(t, 1.0, 2.4))
        s.act("max", (-.50, -.25, 0), 4, look=up); s.act("zoe", (.50, -.32, 0), -4, look=up); s.camera(mix((0, 1.75, 1.0), (0, .12, 1.02), u), mix((0, -4, 1.35), (0, -6.5, 3.75), S(t, .9, 3.3)), 24, focus=(0, -5, 2), f=5.0, t=t)

    def s16(s, t):
        s.lift.open(1); s.hall.set(t + 5.6); s.dusk(door=24, top=5, rim=9, key=5); s.lift.wallset(("front",)); c = s.A["pic"].cap; l = max(0, t - .35); z = .17 * l ** 1.7; c.location = (.012 * math.sin(2 * l), .004 + .02 * l, .014 + z); c.rotation_euler = (.35 * S(t, .4, 1.8), .30 * math.sin(1.4 * l), .5 * l)
        s.pick((.0, .45, 0), 0, look=mix((0, -4, 3.0), (0, .22, 2.05 + z), S(t, .75, 1.05)), face=dict(brow=(1.0, -.8), lid=(9, -6), open=.12 * S(t, .7, 1.0)), hk=.55, dz=.03, blink=(.72,)); s.act("max", (-.55, -.05, 0), 4, look=(0, -5, 3)); s.act("zoe", (.55, -.05, 0), -4, look=(0, -5, 3)); s.camera(mix((0, -1.62, 1.62), (0, -1.50, 1.70), S(t, 0, 2.3)), mix((0, .45, 1.66), (0, .45, 1.78), S(t, .5, 2)), 52, focus=(0, .28, 1.65), f=2.2, t=t)

    def s17(s, t):
        s.lift.open(1); s.hall.set(t + 7.8); s.dusk(door=24, top=5, rim=9, key=5); s.lift.wallset(("front",)); s.pick((-.42, .72, 0), 0, look=(0, -4, 3)); up = (.15, -4.5, 3.6); s.act("zoe", (.38, .42, 0), -6, look=mix(up, (-.1, .0, 1.45), S(t, 1.6, 1.9)), face=dict(brow=(.7, -.6), lid=(6, -4)))
        s.act("max", (-.06, -.05, 0), 2, look=up, hk=.62, face=dict(brow=(1.0, -.55), lid=(10, -6), open=.07, smile=.05, autoblink=False)); s.camera(mix((.02, -1.72, 1.36), (.0, -1.50, 1.36), S(t, 0, 2.3)), (-.04, 0, 1.42), 60, focus=(-.05, -.18, 1.42), f=1.9, t=t)

    def s18(s, t):
        s.only(); s.lift.open(1); s.hall.set(t + 10); s.dusk(top=3); u = S(t, 0, 2.9); p = mix((0, -.9, 1.55), (0, -4.6, 2.75), u); s.camera(p, mix((0, -9, 3.6), (0, -14, 2.9), u), mix((26,), (24,), u)[0], roll=180 * S(t, .45, 2.75), focus=(0, -9, 3), f=8, t=t)

    def s19(s, t):
        s.lift.open(1); hz = S(t, .15, .5); s.hall.stage(t, hz, S(t, .55, .95)); s.dusk(top=14, lamp=2.0, door=14); dn = (0, -5, 4.6)
        for w, x, y, yw in (("max", -.36, -.62, 0), ("zoe", .36, -.60, 0)): s.act(w, (x, y, 0), yw, look=dn, face=dict(open=.2, brow=(1, -.6), lid=(8, -5)))
        s.pick((0, -.15, 0), 0, look=dn, face=dict(open=.2, brow=(1, -.8))); s.camera(mix((.35, -10.2, sets_HH() - 1.55), (.22, -8.9, sets_HH() - 1.7), S(t, 0, 2.6)), (0, -1.2, sets_HH() - 3.05), 27, roll=180, focus=(0, -1.2, 1.2), f=8, t=t)

    def s20(s, t):
        s.lift.open(1); s.hall.set(15); s.dusk(door=22, top=6, key=3, rim=8); s.lift.wallset(("front", "left")); l = lambda a: .20 * max(0, t - a) ** 2.0
        s.act("max", (-.32, -.25, 0), 10, lift=l(.30), feet={"R": ((-.42, -.22, l(.30)), 4, -16 * S(t, .3, .9)), "L": ((-.22, -.30, l(.42)), 18, -24 * S(t, .4, 1.0))}); s.act("zoe", (.30, -.10, 0), -8, lift=l(.45), feet={"R": ((.21, -.14, l(.45)), -14, -20 * S(t, .45, 1)), "L": ((.39, -.06, l(.55)), 0, -14 * S(t, .5, 1))}); s.pick((.02, .55, 0), 0, lift=l(.65))
        s.camera((-.15, -1.75, .20 + .05 * t), (0, 0, .24 + .06 * t), 40, focus=(-.25, -.35, .1), f=3.2, t=t)

    def s21(s, t):
        s.lift.open(1); s.hall.stage(3, 1, 1); s.dusk(top=14, lamp=2.0, door=14); D = [("max", -.30, 0.0, 1), ("zoe", .34, .10, -1), ("pic", .02, .28, 1)]
        for w, x, dl, sg in D:
            q = max(0, t - dl); a = s.A[w]; fz = 1.3 * q + 1.55 * q * q; ff = dict(open=.95, brow=(1, -.7), lid=(12, -8), autoblink=False, look=(0, 0)); arms = lambda a, q=q, sg=sg: {k: (a.w((sd * .50, -.10 + .1 * math.sin(16 * q + sd), a.neckz + .10 + .16 * math.sin(17 * q + sd * 2 + sg))), a.d((sd, -.2, .5)), a.d((0, -1, 0)), "splay") for sd, k in ((-1, "R"), (1, "L"))}
            hw = lambda sd: (x + sd * .16, -.05 + .28 * math.sin(13 * q + sd * 1.6), .12 + .1 * math.cos(13 * q + sd)); s.act(w, (x, 0, 0), 0, look=(x, -3, 1.6), face=ff, hands=arms, feet={"R": (hw(-1), 0, -30), "L": (hw(1), 0, -30)})
            from mathutils import Matrix, Vector; c = Vector((x, 0, .95)); R = Matrix.Rotation(math.radians(-62 * q - 6), 4, "X") @ Matrix.Rotation(math.radians(sg * 26 * q), 4, "Y"); a.master.matrix_basis = Matrix.Translation(Vector((x * (1 + .5 * q), -.75 - 1.5 * q, .95 + fz))) @ R @ Matrix.Translation(-c)
        q = max(0, t - .1); s.box.location = (.55 + .2 * q, -.9 - 1.9 * q, 1.0 + 1.2 * q + 1.9 * q * q); s.box.rotation_euler = (4 * q, 3 * q, 1 + 2 * q); c = s.A["pic"].cap; c.location.z = .10 + .4 * t
        s.camera((.10, -5.6 + .2 * t, sets_HH() - .75), (0, -2.0, 2.25 + .6 * t), 27, roll=180, focus=(0, -2.2, 2.5), f=6.3, shake=.006, t=t)


V3 = lambda *a: np.array(a, float)


def sets_HH():
    import sets; return sets.HH


if __name__ == "__main__":   # /root/.venvs/bpy/bin/python shots.py <shot...|all> [--still .5] [--part k/n] [--pct 50] [--samples 12]
    import time, bpy
    from tools.skit3d import kit as K
    A = sys.argv[1:]; opt = lambda n, d: A[A.index(n) + 1] if n in A else d; ids = []
    for a in A:
        if a.startswith("--"): break
        ids.append(a)
    ids = [x[0] for x in SHOTS if x[0] != "end"] if ids == ["all"] else ids; pk, pn = map(int, opt("--part", "0/1").split("/")); st = opt("--still", None)
    sc = K.reset(int(opt("--pct", 50)), int(opt("--samples", 12))); sc.view_settings.look = "None"; sc.view_settings.exposure = .35; c = sc.cycles; c.adaptive_threshold = .1; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.denoising_prefilter = "FAST"; c.denoising_quality = "BALANCED"; sc.render.threads_mode = "FIXED"; sc.render.threads = 1; sc.render.use_motion_blur = False
    K.world_flat((10, 12, 18), .25); F = Film(); [setattr(m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"], "default_value", 0) for m in bpy.data.materials if m.use_nodes and "Principled BSDF" in m.node_tree.nodes]; D = {x[0]: x[1] for x in SHOTS}; job = []
    for i in ids:
        if st: job += [(i, float(q) * D[i], E / "build" / "stills" / f"{i}_{q}.png") for q in st.split(",")]
        else: job += [(i, n / FPS, E / "build" / opt("--out", "frames") / i / f"f{n:04d}.png") for n in range(0, round(D[i] * FPS), int(opt("--step", 1)))]
    for n, (i, t, f) in enumerate(job):
        if n % pn != pk or (not st and f.exists()): continue
        f.parent.mkdir(parents=True, exist_ok=True); t0 = time.time()
        try: F.frame(i, t)
        except Exception:
            import traceback; print("SHOT", i, traceback.format_exc()[-420:], flush=True)
            if st: continue
            raise
        u = time.time() - t0; sc.render.filepath = str(f); bpy.ops.render.render(write_still=True); print(f"{i} {n} upd {u:.2f} tot {time.time() - t0:.1f}", flush=True)

"""Shared film crew for The Wrong Floor from episode 2 on: actors, hall set, reception, props, light and the render command."""
import math, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[1]), str(H)]
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from tools.film3d import speech
FPS = 24; V3 = lambda *a: np.array(a, float); rad = math.radians
S = lambda t, a, b: float((lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a)))))
mix = lambda a, b, u: tuple(np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u)
bump = lambda t, a, w: math.exp(-((t - a) / w) ** 2)
FT = str(H.parents[1] / "assets/fonts/BigShoulders-Bold.ttf"); HW = str(H.parents[1] / "assets/fonts/HomemadeApple.ttf"); SER = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
DESK = -12.0; TOP = 1.08; SCREEN = -13.3   # reception desk (y), its height, the panel behind it


def wob(t, s=0, f=1.0):
    return (math.sin(t * 1.7 * f + s * 5.1) + .6 * math.sin(t * 2.9 * f + s * 2.3 + 1) + .35 * math.sin(t * 5.3 * f + s * 7.7)) / 1.95


def page(stage):
    """The guest book: old entries that never got a check-out date, and two new names that write themselves (stage 0..1)."""
    im = Image.new("RGB", (1024, 1280), (226, 208, 168)); rn = np.random.RandomState(2); a = np.asarray(im, np.float32) + rn.normal(0, 5, (1280, 1024, 1)); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SER, 40); d.text((512, 62), "GUESTS", font=ImageFont.truetype(SER, 60), fill=(92, 50, 34), anchor="mm")
    for x, t in ((70, "NAME"), (560, "IN"), (770, "OUT")): d.text((x, 118), t, font=f, fill=(120, 74, 50))
    for x in (540, 750): d.line((x, 110, x, 1230), fill=(170, 128, 96), width=3)
    rows = [("Mr. Pickett", "1926"), ("Rose Adler", "1931"), ("E. Whitlock", "1944"), ("Dr. Vale", "1958"), ("The Harmons", "1977"), ("Nora Quill", "1993")]
    for i in range(8): d.line((50, 270 + i * 135, 980, 270 + i * 135), fill=(188, 156, 122), width=3)
    h = ImageFont.truetype(HW, 60)
    for i, (n, y) in enumerate(rows): c = (112, 78, 52); d.text((70, 252 + i * 135), n, font=h, fill=c, anchor="ls"); d.text((566, 252 + i * 135), y, font=h, fill=c, anchor="ls")
    for i, n in enumerate(("Max Adler", "Zoe Adler")):
        L = Image.new("L", im.size); e = ImageDraw.Draw(L); y = 252 + (6 + i) * 135; e.text((70, y), n, font=h, fill=255, anchor="ls"); e.text((566, y), "today", font=h, fill=255, anchor="ls"); u = min(1, max(0, stage * 2 - i)); m = np.asarray(L).copy(); m[:, int(60 + u * 680):] = 0; im.paste((16, 20, 60), (0, 0), Image.fromarray(m))
    return im


def receipt():
    im = Image.new("RGB", (640, 960), (246, 243, 232)); d = ImageDraw.Draw(im); y = 70
    for t, z in (("PIZZA ORDER", 92), ("1 LARGE, NO QUESTIONS", 50), ("- - - - - - - - - - -", 50), ("DELIVER TO", 56), ("FLOOR 13½", 150), ("- - - - - - - - - - -", 50), ("PAID IN FULL", 74), ("1926", 170)): d.text((320, y + z / 2), t, font=ImageFont.truetype(FT, z), fill=(30, 28, 34), anchor="mm"); y += z + 26
    return im


def clockface():
    im = Image.new("RGB", (1024, 1024), (236, 224, 196)); d = ImageDraw.Draw(im); f = ImageFont.truetype(SER, 92); R = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for i in range(60): a = i * math.pi / 30; r = 440 if i % 5 else 420; d.line((512 + r * math.sin(a), 512 - r * math.cos(a), 512 + 470 * math.sin(a), 512 - 470 * math.cos(a)), fill=(40, 30, 26), width=6 if i % 5 else 14)
    for i, t in enumerate(R): a = i * math.pi / 6; d.text((512 + 350 * math.sin(a), 512 - 350 * math.cos(a)), t, font=f, fill=(40, 30, 26), anchor="mm")
    return im


def recolor(o, rgb):
    from tools.film3d.actor import lin
    a = o.data.color_attributes.get("Col") or o.data.attributes["Col"]; n = len(a.data); a.data.foreach_set("color", np.tile(np.array([*lin(rgb), 1.0], np.float32), n))


def uniform(cap):
    """Turns a copy of the delivery cap into the old lift operator's cap."""
    for c in cap.children:
        if 'pep' in c.name: c.scale = (0, 0, 0)
    for c in cap.children: recolor(c, (30, 40, 78) if "crown" in c.name else (18, 18, 24) if "peak" in c.name else (226, 178, 84)) if c.data and ("Col" in c.data.attributes) else None


class Film:
    PHONE = False

    def __init__(s, edit, aud):
        import bpy, cast, sets; from tools.skit3d import kit as K
        s.ed, s.aud, s.bpy, s.K, s.sets = edit, str(aud), bpy, K, sets; s.hall = sets.Hall(); s.hall.r.location = (0, 0, 0); s.hall.r.rotation_euler = (0, 0, 0); s.A = {"max": cast.max_(), "zoe": cast.zoe(), "pic": cast.pickett()}; s.cam = K.camera((0, -3, 1.4), (0, 0, 1.2), 50); s.cam.data.dof.use_dof = True; s.props(cast); s.T = 0
        s.ch = []   # chandeliers: point light and bulbs, switchable one by one
        for i in range(4):
            c = bpy.data.objects[f"ch{i}"]; s.ch.append(([o for o in c.children if o.type == "LIGHT"][0], [o for o in c.children if o.name.startswith("chb")]))
        s.L = {n: K.area((0, 0, 3), (0, 0, 0), 1, z, (255, 224, 184)) for n, z in (("key", .8), ("fill", 2.0), ("rim", .6), ("extra", .4))}

    def props(s, cast):
        K, sets = s.K, s.sets; from tools.film3d.actor import put, curve, paint; br, b2, wd = sets.BRASS(), sets.BRASS2(), sets.wood()
        cb = K.mat("card", (222, 178, 122), .85); red = K.mat("cardr", (190, 44, 36), .7)
        def deco(e, z): K.cyl("bxl", .10, .10, .0015, red, e, (0, 0, z), seg=48); K.cyl("bxl2", .082, .082, .0018, cb, e, (0, 0, z + .0002), seg=48); [K.cyl(f"bxp{a}", .018, .018, .0022, red, e, (.04 * math.cos(a * 2.1 + .4), .04 * math.sin(a * 2.1 + .4), z + .0004), seg=20) for a in (0, 1, 2)]
        s.box = K.empty("box"); K.block("bx1", (.37, .37, .042), cb, s.box, bevel=.004); K.block("bx2", (.376, .376, .010), cb, s.box, (0, 0, .024), bevel=.003); deco(s.box, .0288)
        s.rec = sets.quad("rec", .15, .225, sets.tex("rect", receipt(), .8), s.box, (.0, -.045, .0315), (rad(-90), 0, 0))
        # open box on the desk: tray, hinged lid, the old cap and the key
        o = s.obox = K.empty("obox", None, (0, DESK + .16, TOP + .004)); K.block("ob0", (.40, .40, .006), cb, o, (0, 0, .003), bevel=.001)
        for q in (-1, 1): K.block(f"obx{q}", (.006, .40, .085), cb, o, (q * .197, 0, .045), bevel=.001); K.block(f"oby{q}", (.40, .006, .085), cb, o, (0, q * .197, .045), bevel=.001)
        s.lid = K.empty("lid", o, (0, -.2, .09)); K.block("lid0", (.41, .41, .007), cb, s.lid, (0, .2, .003), bevel=.001); deco(s.lid, .0072); pp = K.mat("tissue", (236, 206, 150), .9); K.block("obp", (.385, .385, .01), pp, o, (0, 0, .012), bevel=.003)
        c = s.ocap = cast.cap_(o, s.A["pic"].head); c.location = (-.045, .03, .000); c.rotation_euler = (0, 0, rad(200)); c.scale = (.92, .92, .80); uniform(c); s.key = K.empty("key", o, (.115, .0, .026)); gd = K.mat("gold", (240, 178, 74), .2, metal=1.0)
        K.torus("ky1", .026, .0062, gd, s.key, (0, .070, 0), seg=36); K.torus("ky1b", .011, .004, gd, s.key, (0, .070, 0), seg=24); K.cyl("ky2", .0055, .0055, .125, gd, s.key, (0, .046, 0), (rad(90), 0, 0), seg=18); K.torus("ky3", .0085, .0035, gd, s.key, (0, .036, 0), (rad(90), 0, 0), seg=18); [K.block(f"ky{i}", (w, .009, .006), gd, s.key, (w / 2, y, 0), bevel=.001) for i, (y, w) in enumerate(((-.068, .032), (-.050, .024), (-.034, .030)))]
        s.gold = K.point((0, 0, 0), 1, (255, 176, 70), .08); s.gold.parent = o; s.gold.location = (0, 0, .10); s.gold.visible_camera = False; s.gold.visible_glossy = False
        # reception desk
        d = s.desk = K.empty("desk", None, (0, DESK, 0)); K.block("dk0", (2.9, .72, TOP - .06), wd, d, (0, 0, (TOP - .06) / 2), bevel=.012); K.block("dk1", (3.05, .84, .06), K.mat("marble", (232, 226, 214), .12), d, (0, 0, TOP - .03), bevel=.012); K.block("dk2", (2.96, .75, .10), br, d, (0, 0, .05), bevel=.01); K.block("dk3", (2.93, .745, .02), br, d, (0, 0, TOP - .12), bevel=.004)
        for i in range(5):
            e = K.empty(f"dka{i}", d, ((i - 2) * .56, .362, 0)); e.rotation_euler = (0, 0, rad(180)); [sets.self_arch(f"dkr{i}{r}", e, 0, .22 - r * .055, .22, .88 - r * .09, br) for r in (0, 1, 2)]
        K.cyl("bl0", .062, .066, .012, wd, d, (-.62, .16, TOP), seg=40); K.sphere("bl1", .052, br, d, (-.62, .16, TOP + .014), (1, 1, .82), 4); K.cyl("bl2", .006, .006, .02, br, d, (-.62, .16, TOP + .052)); K.sphere("bl3", .010, br, d, (-.62, .16, TOP + .074))
        lg = s.lampg = K.mat("lampg", (52, 158, 112), .25, emit=1.0); K.cyl("lm0", .09, .10, .02, br, d, (.72, .02, TOP), seg=40); K.cyl("lm1", .011, .011, .30, br, d, (.72, .02, TOP + .02)); K.cyl("lm2", .115, .055, .10, lg, d, (.72, .02, TOP + .29), seg=40); s.lampp = K.point((0, 0, 0), 1, (255, 206, 140), .05); s.lampp.parent = d; s.lampp.location = (.72, .02, TOP + .25)
        # guest book, readable from the +Y side
        b = s.book = K.empty("book", d, (0, .13, TOP)); b.rotation_euler = (0, 0, rad(180)); lea = K.mat("leather", (92, 34, 30), .5); K.block("bk0", (.66, .44, .014), lea, b, (0, 0, .007), bevel=.005); pg = K.mat("pages", (222, 204, 166), .9)
        for q in (-1, 1): K.block(f"bk{q}", (.31, .41, .022), pg, b, (q * .157, 0, .025), bevel=.008)
        s.pg = [sets.quad(f"pg{i}", .295, .369, sets.tex(f"pgt{i}", page(i / 15), .9), b, (.157, 0, .0368), (rad(-90), 0, 0)) for i in range(16)]; im = Image.new("RGB", (512, 640), (222, 204, 166)); q = ImageDraw.Draw(im); [q.line((50, 90 + i * 34, 450 - 60 * (i % 3 == 2), 90 + i * 34), fill=(168, 138, 104), width=5) for i in range(15)]; sets.quad("pgl", .295, .369, sets.tex("pglt", im, .9), b, (-.157, 0, .0368), (rad(-90), 0, 0))
        # panel behind the desk: portrait, picture lamp, clock
        w = s.screen = K.empty("screen", None, (0, SCREEN, 0)); tl = K.mat("scteal", (26, 66, 66), .4); K.block("sc0", (3.4, .12, 4.7), tl, w, (0, 0, 2.35), bevel=.01); K.block("sc1", (3.5, .16, .16), br, w, (0, 0, 4.7), bevel=.02); [K.block(f"sc{q}", (.14, .18, 4.7), br, w, (q * 1.7, 0, 2.35), bevel=.02) for q in (-1, 1)]; K.block("sc4", (3.4, .15, 1.0), wd, w, (0, 0, .5), bevel=.01)
        for sd in (-1, 1): e = K.empty(f"sca{sd}", w, (sd * 1.12, .064, 0)); e.rotation_euler = (0, 0, rad(180)); [sets.self_arch(f"scr{sd}{r}", e, 0, .34 - r * .07, 1.15, 4.2 - r * .16, br) for r in (0, 1, 2)]
        p = H / "episodes/02-hold-on-to-the-floor/build/portrait.png"; g = s.frame_ = K.empty("pf", w, (0, .075, 2.18)); K.block("pf0", (1.10, .06, 1.38), br, g, bevel=.03); K.block("pf1", (.98, .07, 1.26), b2, g, bevel=.02); im = Image.open(p).convert("RGB") if p.exists() else Image.new("RGB", (720, 940), (90, 70, 50)); sets.quad("pfq", .90, 1.175, sets.tex("pft", im, .5), g, (0, .037, 0), (0, 0, rad(180)))
        pl = Image.new("RGB", (900, 170), (196, 148, 72)); q = ImageDraw.Draw(pl); q.text((450, 62), "MR. PICKETT", font=ImageFont.truetype(FT, 82), fill=(40, 24, 14), anchor="mm"); q.text((450, 130), "ELEVATOR OPERATOR  1926", font=ImageFont.truetype(FT, 46), fill=(40, 24, 14), anchor="mm"); K.block("pfp", (.62, .02, .125), br, g, (0, .03, -.79), bevel=.008); sets.quad("pfn", .60, .113, sets.tex("pfnt", pl, .35, .5), g, (0, .0415, -.79), (0, 0, rad(180)))
        K.cyl("pl0", .022, .022, .5, br, g, (-.25, .17, .80), (0, rad(90), 0)); K.cyl("pl1", .008, .008, .16, br, g, (0, .02, .80), (rad(-90), 0, 0)); s.plamp = K.area((0, SCREEN + .30, 3.02), (0, SCREEN + .08, 2.1), 1, .4, (255, 214, 150))
        k = s.clock = K.empty("clock", w, (0, .075, 3.78)); k.rotation_euler = (0, 0, rad(180)); K.cyl("ck0", .56, .56, .06, br, k, (0, .03, 0), (rad(90), 0, 0), seg=64); K.torus("ck1", .54, .045, br, k, (0, -.03, 0), (rad(90), 0, 0), seg=64); s.ckm = sets.tex("ckf", clockface(), .5, emit=(255, 226, 170)); me = s.bpy.data.meshes.new("ckq"); n = 64
        P = [(.505 * math.cos(a), 0, .505 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; me.from_pydata(P, [], [tuple(range(n))]); u = me.uv_layers.new(); [setattr(u.data[i], "uv", (.5 + x / 1.01, .5 + z / 1.01)) for i, (x, _, z) in enumerate(P)]; K._obj("ckq", me, k, (0, -.034, 0), material=s.ckm)
        bl = K.mat("ckh", (22, 18, 18), .3); s.hh, s.mh = K.empty("ckhh", k, (0, -.044, 0)), K.empty("ckmh", k, (0, -.054, 0)); K.block("ckh1", (.034, .008, .30), bl, s.hh, (0, 0, .12), bevel=.004); K.block("ckm1", (.022, .008, .44), bl, s.mh, (0, 0, .18), bevel=.004); K.cyl("ckc", .03, .03, .03, br, k, (0, -.04, 0), (rad(90), 0, 0))
        # the elevator doorway glowing high up on the entrance wall
        z0 = sets.HH - 2.12; q = s.dq = K.empty("carup", None, (0, 0, z0)); gr = K.mat("lacq", (24, 74, 66), .28, spec=.6); K.block("cu0", (1.3, .06, 2.2), gr, q, (0, 1.62, 1.06), bevel=0); sets.quad("cu1", 1.3, 1.7, sets.tex("cucar", sets.carpet(512), .95), q, (0, .8, 2.115), (rad(90), 0, 0)); K.block("cu2", (1.3, 1.7, .05), K.mat("ceilm", (120, 84, 52), .5), q, (0, .8, -.03), bevel=0)
        for sd in (-1, 1): K.block(f"cu3{sd}", (.05, 1.7, 2.2), wd, q, (sd * .63, .8, 1.06), bevel=0)
        e = K.empty("cuarch", q, (0, 1.585, 2.12)); e.rotation_euler = (0, rad(180), 0); [sets.self_arch(f"cua{r}", e, 0, .46 - r * .09, .45, 1.95 - r * .14, br) for r in (0, 1, 2)]; K.block("cur", (1.3, .03, .04), br, q, (0, 1.58, 1.75), bevel=.005); s.doorm = K.mat("culamp", (255, 226, 180), .5, emit=1.6); K.cyl("cul", .3, .3, .02, s.doorm, q, (0, .9, 0), seg=40)
        s.carl = K.point((0, .55, z0 + .55), 38, (255, 206, 140), .2)

    def mouth(s, who, T): return speech.mouth(s.aud, s.ed.VO_EV, who, T)

    # --- helpers (same acting engine as episode 1)
    def camera(s, pos, tgt, lens=50, roll=0, focus=None, f=2.8, shake=.0, t=0):
        from mathutils import Vector, Quaternion
        p = np.asarray(pos, float) + .0035 * np.array([wob(t, 1, .8), wob(t, 2, .7), wob(t, 3, .9)]) + shake * np.array([wob(t, 4, 9), wob(t, 5, 8), wob(t, 6, 11)]); g = np.asarray(tgt, float) + shake * .6 * np.array([wob(t, 7, 10), 0, wob(t, 8, 9)])
        s.cam.location = p; q = (Vector(g) - Vector(p)).to_track_quat("-Z", "Y"); s.cam.rotation_mode = "QUATERNION"; s.cam.rotation_quaternion = q @ Quaternion((0, 0, 1), math.radians(roll + shake * 40 * wob(t, 9, 7))); s.cam.data.lens = lens; d = s.cam.data.dof
        d.aperture_fstop = f; d.focus_distance = float(np.linalg.norm(np.asarray(focus if focus is not None else tgt, float) - p))

    def act(s, who, loc, yaw=0, look=None, face=None, hk=.72, tilt=0, lean=0, roll=0, twist=0, hands=None, breath=1.0, blink=(), crouch=0, lift=0, shrug=0, feet=None, tremble=0, listen=True):
        a = s.A[who]; T = s.T; sd = {"max": 0, "zoe": 3, "pic": 6}[who]; f = dict(face or {})
        o, w, r = s.mouth(who, T); f["open"] = max(f.get("open", 0), o * f.pop("say", 1.0)); f["wide"] = f.get("wide", 1.0) * w; f["round"] = max(f.get("round", 0), r * (o > .02))
        br = math.sin(T * 1.9 + sd) * breath; lean = lean + .5 * br + 1.0 * o; roll = roll + .6 * wob(T, sd, .5); b = f.get("blink", 0)
        per = 2.9 + .4 * sd / 3; ph = (T + sd * .77) % per; b = max(b, bump(ph, .12, .055), *[bump(T - s.ed.START[s.sid], q, .06) for q in blink]) if f.pop("autoblink", True) else b; f["blink"] = min(1, b)
        hy = hp = ex = ey = 0
        if look is not None:
            hz = loc[2] + lift - crouch + a.hip + a.neckz + a.hs * a.head.c * .9; dx, dy, dz = np.asarray(look, float) - V3(loc[0], loc[1], hz); y = (math.degrees(math.atan2(dx, -dy)) - yaw - twist + 180) % 360 - 180; p = math.degrees(math.atan2(dz, math.hypot(dx, dy))) - lean
            hy = max(-68, min(68, y * hk)); hp = max(-34, min(38, p * hk)); ex = max(-19, min(19, y - hy)); ey = max(-24, min(24, p - hp))
        tr = tremble * .8; f["look"] = (ex + 1.1 * round(wob(T, sd + 1, .9) * 1.6) + tr * wob(T, sd, 14), ey); hd = (hy + 1.6 * wob(T, sd + 2, .6) + tr * wob(T, sd + 9, 16), hp + 1.0 * wob(T, sd + 4, .7) - 3.0 * o, tilt + 1.2 * wob(T, sd + 5, .5))
        a.master.location = (0, 0, 0); a.master.rotation_euler = (0, 0, 0); a.pose(loc, yaw, lean, roll, twist, crouch, hd, hands, feet, shrug + .25 * max(br, 0), f, lift); return a

    def hold_phone(s, up=1.0):
        def h(a):
            w, d = a.w, a.d; p = w((.10, -.24 - .02 * up, .06 + .15 * up)); fd = d((-.35, -.35, .80)); pd = d((-.12, .92, .42)); return {"L": (p, fd, pd, "hold", d((.6, .5, -1)))}
        return h

    def attach(s, o, hand, loc, rot=(0, 0, 0)):
        from mathutils import Matrix, Euler; o.matrix_basis = hand.o.matrix_basis @ Matrix.Translation(loc) @ Euler([math.radians(q) for q in rot]).to_matrix().to_4x4()

    def carry(s, a, dz=0.0, tilt=0.0, flat=False):
        """Both hands under the pizza box, held against the belly. flat: open palms carry it from below, so no fingertip comes through the lid (use it from ep. 3 on)."""
        def h(q):
            w, d = q.w, q.d; c = w((0, -.435, .115 + dz)); s.box.location = tuple(c); s.box.rotation_euler = (math.radians(tilt), 0, math.radians(s.pyaw)); hh = {}
            for sd, k in ((-1, "R"), (1, "L")): hh[k] = (w((sd * .252, -.405, .098 + dz)), d((-sd, -.30, -.10)), d((-sd * .55, -.1, 1)), (.30, .30, .32, .36, .75), d((sd * .9, .35, -1)))   # hands hold the box by its sides, thumbs on top
            if flat: hh = {k: (w((sd * .278, -.42, .025 + dz)), d((-sd, -.25, 0)), d((0, 0, 1)), (.12, .10, .10, .12, .10), d((sd * .9, .35, -1))) for sd, k in ((-1, "R"), (1, "L"))}
            return hh
        return h

    def pick(s, loc, yaw=0, **k): s.pyaw = yaw; return s.act("pic", loc, yaw, hands=s.carry(None, k.pop("dz", 0), k.pop("btilt", 0), k.pop("flat", False)), **k)


    def tree(s, o, on):
        def rec(q): q.hide_render = not on; [rec(c) for c in q.children]
        rec(o)

    def unseen(s, o, v=True):   # invisible to the camera only, still lights and shades
        for q in [o] + list(o.children_recursive): q.visible_camera = not v

    def light(s, **k):
        """key/fill/rim/extra = (pos, target, watts[, colour])"""
        from mathutils import Vector
        for n, o in s.L.items():
            v = k.get(n); o.hide_render = not v
            if v: o.location = v[0]; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(v[1]) - Vector(v[0])).to_track_quat("-Z", "Y"); o.data.energy = v[2]; o.data.color = [(c / 255) ** 2.2 for c in (v[3] if len(v) > 3 else (255, 224, 184))]

    def chand(s, *v):
        for (p, B), e in zip(s.ch, v):
            p.data.energy = 130 * e; p.hide_render = e <= 0
            for b in B: b.hide_render = e < .5
    def night(s, win=.4): s.sets.glow(s.bpy.data.materials["hwin"], win)

    def crowd(s, P, t=0, look=(0, 0), bow=0.0, head=None, step=0.0, ph=0):
        """P = [(x, y, yaw)]; guests beyond the list are hidden. head = world point they face."""
        for i, g in enumerate(s.hall.G):
            s.tree(g.e, i < len(P))
            if i >= len(P): continue
            x, y, w = P[i]; lk = look
            if head is not None: a = (math.degrees(math.atan2(head[0] - x, -(head[1] - y))) - w + 180) % 360 - 180; lk = (max(-80, min(80, a)) * (head[2] if len(head) > 2 else 1), look[1])
            g.set(x, y, w, i * 1.3 + ph, look=lk, step=max(step, .10)); q = bow[i] if hasattr(bow, "__len__") else bow; g.e.rotation_mode = "XYZ"
            if q: from mathutils import Matrix; g.e.rotation_euler = (Matrix.Rotation(rad(w), 3, "Z") @ Matrix.Rotation(rad(36 * q), 3, "X")).to_euler(); g.hd.rotation_euler = (rad(30 * q), 0, 0)

    @staticmethod
    def ring(c, r, n=9, a0=0, squash=1.0):
        P = []
        for i in range(n): a = a0 + 2 * math.pi * i / n; x, y = c[0] + r * math.sin(a), c[1] + r * squash * math.cos(a); P.append((x, y, math.degrees(math.atan2(c[0] - x, -(c[1] - y)))))
        return P

    def tumble(s, who, pos, rx, ry=0, rz=0, h=.95):
        """Put a posed actor (posed at the origin) anywhere in the air, turned around the belly."""
        from mathutils import Matrix, Vector
        s.A[who].master.matrix_basis = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(rad(rz), 4, "Z") @ Matrix.Rotation(rad(rx), 4, "X") @ Matrix.Rotation(rad(ry), 4, "Y") @ Matrix.Translation(-Vector((0, 0, h)))

    def flail(s, t, sg=1, k=1.0):
        return lambda a: {q: (a.w((sd * .50, -.12 + .12 * k * math.sin(15 * t + sd), a.neckz + .06 + .17 * k * math.sin(16 * t + sd * 2 + sg))), a.d((sd, -.2, .5)), a.d((0, -1, 0)), "splay") for sd, q in ((-1, "R"), (1, "L"))}

    def run(s, who, x, y, t, ph=0, v=3.4, yaw=180, face=None, look=None, amp=1.0, **k):
        """Sprint cycle along +Y (yaw 180): returns after posing."""
        w = 2 * math.pi * 1.55 * t + ph; a = s.A[who]; d = V3(math.sin(rad(yaw)), -math.cos(rad(yaw)), 0); sdv = V3(math.cos(rad(yaw)), math.sin(rad(yaw)), 0); feet = {}
        for sd, q in ((-1, "R"), (1, "L")): p = w + (0 if sd < 0 else math.pi); f = V3(x, y, 0) + sdv * sd * .09 + d * (.36 * amp * math.sin(p) - .10); feet[q] = ((f[0], f[1], .015 + .26 * amp * max(0, math.cos(p))), yaw, -34 * max(0, math.cos(p)) + 8 * math.sin(p))
        hands = lambda a: {q: (a.w((sd * (a.sh + .05), -.17 + sd * .22 * math.sin(w), .20 + .07 * sd * math.sin(w))), a.d((-sd * .2, -.6, .75)), a.d((-sd, 0, 0)), "fist", a.d((sd * .5, 1, -.2))) for sd, q in ((-1, "R"), (1, "L"))}
        return s.act(who, (x, y, 0), yaw, look=look, face=face, lean=13, roll=3 * math.sin(w), twist=7 * math.sin(w), crouch=.05 - .035 * abs(math.sin(w)), hands=k.pop("hands", hands), feet=feet, **k)

    def place(s, x, y, z=0.0, yaw=0): s.box.location = (x, y, z); s.box.rotation_euler = (0, 0, rad(yaw))

    def frame(s, sid, t):
        s.sid = sid; s.T = s.ed.START[sid] + t
        for a in s.A.values(): a.show(True); s.unseen(a.master, False)
        s.A["pic"].cap.location = (0, .004, .014); s.A["pic"].cap.rotation_euler = (0, 0, 0)
        for o in (s.box, s.desk, s.screen, s.dq, s.obox): s.tree(o, True); s.unseen(o, False)
        s.tree(s.obox, False); s.gold.hide_render = True; s.rec.hide_render = True; [setattr(p, "hide_render", i != 0) for i, p in enumerate(s.pg)]
        s.chand(1, 1, 1, 1); s.night(3.0); s.carl.data.energy = 85; s.light(); s.plamp.data.energy = 0; s.plamp.hide_render = True; s.lampp.data.energy = 5; s.sets.glow(s.lampg, .5); s.sets.glow(s.ckm, .12); s.time(11, 58); s.crowd([]); s.hall.r.location = (0, 0, 0)
        k = s.key; k.parent = s.obox; k.location = (.115, 0, .026); k.rotation_euler = (0, 0, 0); k.scale = (1, 1, 1); s.tree(k, False)
        getattr(s, "s" + sid)(t)

    def time(s, h, m): s.mh.rotation_euler = (0, rad(m * 6), 0); s.hh.rotation_euler = (0, rad((h % 12) * 30 + m * .5), 0)

    def portrait(s, e): s.plamp.data.energy = 9 * e; s.plamp.hide_render = e <= 0

    def only(s, *w):
        for k, a in s.A.items(): a.show(k in w)
        if "pic" not in w: s.tree(s.box, False)


def main(E, make):
    import bpy
    from tools.skit3d import kit as K
    from tools.film3d.vo import load
    ed = load(E, "edit"); A = sys.argv[1:]; opt = lambda n, d: A[A.index(n) + 1] if n in A else d; ids = []
    for a in A:
        if a.startswith("--"): break
        ids.append(a)
    ids = [x[0] for x in ed.SHOTS if x[0] != "end"] if ids == ["all"] else ids; pk, pn = map(int, opt("--part", "0/1").split("/")); st = opt("--still", None)
    sc = K.reset(int(opt("--pct", 50)), int(opt("--samples", 6))); sc.view_settings.look = "None"; sc.view_settings.exposure = .35; c = sc.cycles; c.adaptive_threshold = .1; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.denoising_prefilter = "FAST"; c.denoising_quality = "BALANCED"; sc.render.threads_mode = "FIXED"; sc.render.threads = 1; sc.render.use_motion_blur = False
    K.world_flat((10, 12, 18), .25); F = make(ed, E / "audio" / "vo"); D = {x[0]: x[1] for x in ed.SHOTS}; job = []
    for m in bpy.data.materials:
        if m.use_nodes and "Principled BSDF" in m.node_tree.nodes: m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0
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
        u = time.time() - t0; tmp = f.with_name("tmp_" + f.name); sc.render.filepath = str(tmp); bpy.ops.render.render(write_still=True); tmp.replace(f); print(f"{i} {n} upd {u:.2f} tot {time.time() - t0:.1f}", flush=True)

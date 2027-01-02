"""#19 "The printer only works when he's here": the office printer obeys Buddy, so Buddy (never speaks) leaves a cardboard Buddy beside it.
In the end it obeys only the cardboard. Own plot; cast, set and grade from scenes6.py (#18). Beats are called pj_*."""
import math

import bpy
from mathutils import Vector

from scenes import V, scene, sin
from scenes3 import fcam, focus
from scenes6 import HERE_TEX as _T, WY, LOOK, Pic, boss, carton, chair, fixer, font, greg, linda, mug, room, shop, sign  # noqa: F401
from tools.skit3d import kit as K, shot as H
from tools.skit3d.family import *  # noqa: F401,F403

ARMS = dict(aL=(0, 8, 15), aR=(0, 8, 15))


class Printer:
    """Office copier, front to -Y: .64 wide, screen on top, paper comes out of the front slot."""
    def __init__(s, x=0.0, y=1.95):
        o = s.o = empty("prn", None, (x, y, 0)); s.x, s.y = x, y; W = mat("prw", (236, 238, 238), .4); D = mat("prd", (74, 82, 96), .45); B = mat("prb", (46, 50, 60), .4); L = mat("prl", (150, 176, 196), .4)
        block("pr_b", (.64, .54, .62), W, o, (0, 0, .35), bevel=.03); block("pr_f", (.60, .46, .06), B, o, (0, 0, .03), bevel=.01)
        for i in range(2): block(f"pr_d{i}", (.56, .02, .22), L if i else W, o, (0, -.275, .20 + .25 * i), bevel=.012); block(f"pr_h{i}", (.20, .02, .03), D, o, (0, -.29, .25 + .25 * i), bevel=.008)
        block("pr_s", (.64, .54, .03), D, o, (0, 0, .665), bevel=.01); block("pr_t", (.64, .40, .20), W, o, (0, .07, .86), bevel=.03); [block(f"pr_c{q}", (.07, .54, .16), W, o, (q * .285, 0, .75), bevel=.02) for q in (-1, 1)]
        block("pr_i", (.50, .10, .12), mat("prk", (18, 20, 26), .7), o, (0, -.10, .75), bevel=.01); block("pr_l", (.60, .38, .05), L, o, (0, .08, .985), bevel=.02)
        h = s.h = empty("pr_hd", o, (0, -.16, 1.02)); h.rotation_euler = (rad(-16), 0, 0); block("pr_hb", (.40, .05, .27), B, h, (0, .03, .12), bevel=.025)
        def paint(d, v):
            ok = v != "jam"; d.rounded_rectangle((0, 0, 600, 390), 40, fill=((38, 170, 92) if ok else (222, 52, 44)) + (255,)); w = (255, 255, 255, 255)
            for q in (-1, 1): d.ellipse((300 + q * 105 - 30, 70, 300 + q * 105 + 30, 130), fill=w); ok or d.line((300 + q * 165, 30, 300 + q * 60, 75), fill=w, width=22)
            d.arc((210, 60, 390, 210), 25, 155, fill=w, width=20) if ok else d.arc((220, 150, 380, 290), 205, 335, fill=w, width=20); d.text((300, 300), "READY" if ok else "JAMMED", font=font(118), fill=w, anchor="mm")
        s.scr = Pic("pr_sc", (600, 390), (.36, .234), paint, h, (0, .002, .12), .7, "jam"); s.pg = [block(f"pr_p{i}", (.30, .40, .005), mat("pap", (253, 253, 250), .8), o, (0, 0, .69), bevel=0, seg=1) for i in range(2)]
        for i, p in enumerate(s.pg): [block(f"pr_pl{i}{k}", (.20 - .05 * (k == 4), .012, .002), mat("papl", (120, 130, 150), .8), p, (-.02 * (k == 4), -.14 + .06 * k, .004), bevel=0, seg=1) for k in range(5)]
        s.st = block("pr_st", (.30, .40, .02), mat("pap", (253, 253, 250), .8), o, (0, -.16, .69), rot=(0, 0, rad(2)), bevel=.002, seg=1)

    def set(s, t, st, pages=(), stack=0):
        """st: [(time, 'jam'|'ok')]; pages: start times of pages that slide out (0.8 s each)."""
        v = [q for a, q in st if a <= t][-1]; a0 = [a for a, q in st if a <= t][-1]; s.scr.set(v); k = .5 + .5 * (v == "jam"); sh = math.exp(-5 * (t - a0)) if a0 > 0 or v == "jam" else 0
        run = any(a <= t < a + .8 for a in pages); s.o.location = (s.x + .010 * sh * sin(70 * t) * (v == "jam") + .0015 * run * sin(90 * t), s.y, 0); s.o.rotation_euler = (0, rad(1.6 * sh * sin(55 * t) * (v == "jam")), 0); n = [a for a in pages if a <= t]
        for i, p in enumerate(s.pg):
            j = len(n) - 1 - i; show(p, j >= 0)
            if j >= 0: u = ez(t, n[j], n[j] + .8); p.location = (.008 * (-1) ** j, .06 - .28 * u, .705 + .006 * (1 - i) + .035 * (1 - u)); p.rotation_euler = (rad(-5 * (1 - u)), 0, rad(3 * (-1) ** j * u))
        show(s.st, stack > 0); s.st.scale = (1, 1, max(.3, stack))

    def slot(s): return V((s.x, s.y - .30, .76))


class Wads:
    """Crumpled pages: shots [(t0, target, flight time)]; they stop where they land. Lying ones are fixed."""
    def __init__(s, pr, shots, lying=()):
        M = mat("wad", (250, 250, 246), .9); s.p = pr.slot(); s.s = shots; s.o = [K.blob(f"wad{i}", .068, M, noise=.42, seed=i, sub=2) for i in range(len(shots))]
        for i, (x, y) in enumerate(lying): K.blob(f"wadl{i}", .062, M, noise=.42, seed=20 + i, sub=2).location = (x, y, .05)

    def up(s, t):
        for o, (t0, q, tf) in zip(s.o, s.s):
            u = t - t0; show(o, u >= 0)
            if u < 0: continue
            v = H.aim(s.p, q, tf); p = H.ballistic(s.p, v, min(u, tf))
            if u > tf:   # hits something (a head or the floor), drops with what is left of its speed
                w = V((-v.x * .18, -.5, .5)) if q[2] > .2 else V((v.x * .25, v.y * .25, .9)); e = u - tf; p = H.ballistic(q, w, min(e, .9), .05)
            o.location = p; o.rotation_euler = (7 * min(u, tf + .4), 4 * min(u, tf + .4), 0)


class Card:
    """Cardboard Buddy: printed front, brown back, .016 thick, folding foot behind. The pivot is the floor line."""
    def __init__(s, x, y, rz=0, star=False):
        o = s.o = empty("crd", None, (x, y, 0)); s.x, s.y, s.rz = x, y, rz; B = _T; w, h = .95, 1.9; z = .86
        im = bpy.data.images.load(str(B / "cutout.png"), check_existing=True); cut_mesh("crd_m", im, w, h, o, z)
        block("crd_f", (.24, .22, .012), mat("card", (186, 138, 88), .9), o, (0, .10, .008), bevel=.002, seg=1); block("crd_g", (.10, .012, .62), mat("card", (186, 138, 88), .9), o, (0, .09, .32), rot=(rad(-14), 0, 0), bevel=.002, seg=1)
        s.star = empty("crd_s", o, (.10, -.022, .92)); Y = mat("gold", (250, 196, 50), .25, metal=.6); cyl("crd_sd", .058, .058, .014, Y, s.star, (0, 0, 0), (rad(90), 0, 0), seg=32); cyl("crd_s5", .036, .036, .006, mat("white", (248, 248, 246), .5), s.star, (0, -.014, 0), (rad(90), 0, 0), seg=5, smooth=False)
        for q in (-1, 1): block(f"crd_r{q}", (.035, .006, .10), mat("rib", (206, 48, 52), .6), s.star, (q * .022, .002, -.085), rot=(0, rad(q * 12), 0), bevel=0, seg=1)
        show(s.star, star)

    def up(s, t, tilt=0.0, wob=0.0, x=None, z=0.0): s.o.location = (s.x if x is None else x, s.y, z); s.o.rotation_euler = (rad(tilt + wob * sin(16 * t)), 0, rad(s.rz))


def cut_mesh(n, im, w, h, parent, z, c=5):
    """Real cut-out: a mesh in the shape of the picture (cells of c pixels), .016 thick, print in front, brown sides and back."""
    import numpy as np
    W, H_ = im.size; A = np.empty(W * H_ * 4, np.float32); im.pixels.foreach_get(A); M = A.reshape(H_, W, 4)[c // 2::c, c // 2::c, 3] > .5; id_ = {}; vs, uv, fs = [], [], []
    def v(i, j):
        if (i, j) not in id_: id_[i, j] = len(vs); vs.append((w * (i * c / W - .5), 0, h * (j * c / H_ - .5))); uv.append((i * c / W, j * c / H_))
        return id_[i, j]
    for j, i in zip(*np.nonzero(M)): fs.append((v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)))
    me = bpy.data.meshes.new(n); me.from_pydata(vs, [], fs); L = me.uv_layers.new().data
    for lp in me.loops: L[lp.index].uv = uv[lp.vertex_index]
    o = K._obj(n, me, parent, (0, -.008, z), (0, 0, 0), K.mat_image(n + "_m", im, .85)); o.data.materials.append(mat("card", (186, 138, 88), .9)); q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .016; q.offset = -1; q.material_offset = 1; q.material_offset_rim = 1; return o


def office(plant=True):
    room(); sign("pst", [("PRINT", .30), ("LESS.", .30), ("SMILE MORE.", .2)], .56, .70, None, (.10, WY - .03, 2.12), (120, 190, 214)); block("pstf", (.62, .02, .76), mat("picf", (120, 80, 50), .6), loc=(.10, WY - .01, 2.12), bevel=.01)
    if plant: LOOK.model("potted_plant_02", (1.62, 2.15, 0), 1.6, 20)


def step(c, t, moves, y):
    """x position and leg keys for short side steps: moves [(t0, t1, x0, x1)]."""
    x = moves[0][2]; w = {}
    for a, b, p, q in moves:
        if t >= a: x = p + (q - p) * ez(t, a, b)
        if a <= t < b: w = H.walk(t, 2.6, 24, .03)
    return dict(w, x=x, y=y)


CARD = (-.64, 1.72)
LY = ((-.35, .95), (.42, 1.12), (.66, .80), (-.02, .72), (-.9, 1.05))

focus("pj_jam", (0, 1.8, 1.2))
@scene([(1.02, "l_hates_1", "l", -3)], [(0, "s_ofc", -34), (0, "s_spit", -12), (.0, "s_jam", -17), (.62, "s_spit", -12), (.70, "s_error", -17), (2.0, "s_jam", -18), (2.30, "s_spit", -12)])
def pj_jam():
    """The problem in frame one: the printer throws the pages back at her."""
    office(); P = Printer(.12); l = linda(); g = greg(); W = Wads(P, [(-.16, (-.55, 1.30, 1.36), .34), (.62, (.62, .72, .05), .55), (2.30, (-.56, 1.36, 1.40), .36)], LY[:3]); C = fcam(lambda t: (0, -1.75 + .10 * t, 1.5), (0, 1.9, 1.08), 29)
    lk = [(0, dict(x=-.62, y=1.55, rz=38, expr="shock", look=(.6, -.3), lean=-3, **ARMS)), (.22, dict(nod=-4)), (.30, dict(nod=-16, lean=-9)), (.62, dict(nod=0, lean=0, expr="angry")), (1.0, dict(turn=0, look=(.8, -.2), expr="angry")), (1.25, dict(rz=14, turn=-6, look=(0, 0), aL=(35, 25, 80), aR=(55, 20, 60))), (2.55, dict(rz=14, turn=6)), (2.68, dict(nod=-14, tilt=-8, expr="shock")), (2.95, dict(nod=0, tilt=0, expr="bored"))]
    gk = [(0, dict(x=.82, y=1.72, rz=-36, expr="worried", look=(-.7, -.2), aL=(38, 5, 80), aR=(38, 5, 80))), (.6, dict(lean=-6)), (1.0, dict(lean=0)), (2.3, dict(lean=-8, expr="shock"))]; ph = block("gph", (.24, .004, .32), mat("papw", (252, 252, 248), .8), bevel=0, seg=1)
    def upd(t):
        P.set(t + 1, [(0, "jam"), (1.62, "jam"), (3.30, "jam")]); act(l, lk, t); act(g, gk, t); q = V((.74, 1.42, 1.02)); ph.location = q; ph.rotation_euler = (rad(-25), 0, rad(-36)); H.reach(g, "L", q + V((-.06, .05, -.08))); H.reach(g, "R", q + V((.10, -.02, -.08))); W.up(t); C(t)
    return upd


focus("pj_shout", (0, 1.7, 1.4))
@scene([(.02, "l_maint_1", "l", -4), (.02, "g_maint_1", "g", -4)], [(0, "s_ofc", -34)])
def pj_shout():
    office(); P = Printer(.05, 2.02); l = linda(); g = greg(); Wads(P, [], LY); C = fcam(lambda t: (0, -1.45 + .25 * ez(t, 0, .25), 1.5), (0, 2.0, 1.20), 30)
    def upd(t):
        P.set(t, [(0, "jam")]); k = ez(t, 0, .12); q = 2 * sin(38 * t) * k
        for c, x, s in ((l, -.64, 1), (g, .72, -1)): act(c, [(0, dict(x=x, y=1.55, rz=12 * s, nod=-8, expr="angry", look=(0, 0), lean=8))], t, lambda _, z, s=s: dict(tilt=q * s, aL=(30, 6, 105), aR=(30, 6, 105)))
        C(t)
    return upd


focus("pj_stand", (0, 1.8, 1.15))
@scene([(2.72, "l_serious_0", "l", -3)], [(0, "s_ofc", -34), (.05, "s_step2", -17), (.75, "s_step2", -18), (1.45, "s_ready", -13), (1.62, "s_print", -15)])
def pj_stand():
    """He does nothing at all. He only stands there."""
    office(); P = Printer(.12); l = linda(); b = fixer(); Wads(P, [], LY[:4]); tb = block("tool", (.34, .2, .2), mat("tbox", (214, 54, 46), .4), bevel=.025); C = fcam(lambda t: (0, -1.85 + .12 * t, 1.5), (0, 1.9, 1.06), 29)
    lk = [(0, dict(x=.76, y=1.62, rz=-34, expr="angry", look=(-.8, 0), turn=-8, aL=(-25, 45, 95), aR=(-25, 45, 95))), (.9, dict(look=(-.9, -.1))), (1.5, dict(expr="shock", look=(-.5, -.5), turn=4, nod=10)), (2.4, dict(look=(-.5, -.5))), (2.62, dict(look=(-1, 0), turn=-10, nod=0, expr="bored"))]
    def upd(t):
        x = -1.75 + (-.62 + 1.75) * seg(t, 0, 1.25); w = H.walk(t, 1.7, 28, .03) if t < 1.25 else {}; P.set(t, [(0, "jam"), (1.45, "ok")], (1.62, 2.75)); act(l, lk, t)
        act(b, [(0, dict(rz=78, expr="content", look=(0, 0), **ARMS)), (1.15, dict(rz=78)), (1.45, dict(rz=4, expr="bored")), (3.0, dict(look=(0, 0))), (3.25, dict(look=(.9, .2), turn=12)), (3.6, dict(look=(0, 0), turn=0))], t, lambda _, s: dict(w, x=x, y=1.60, aL=(0, 6, 6)))
        bpy.context.view_layer.update(); p = b.hand["L"].matrix_world.translation; tb.location = p + V((0, 0, -.10)); C(t)
    return upd


focus("pj_step", (-.2, 1.7, 1.1))
ST = [(0, "ok"), (.78, "jam"), (1.72, "ok"), (2.60, "jam"), (3.42, "ok")]
@scene([(1.05, "b_huh2", "b", -11)], [(0, "s_ofc", -34), (.45, "s_step2", -17), (.78, "s_error", -15), (.86, "s_spit", -12), (1.40, "s_step2", -17), (1.72, "s_ready", -14), (2.25, "s_step2", -17), (2.60, "s_error", -15), (2.68, "s_spit", -12), (3.42, "s_ready", -14), (3.5, "s_print", -18)])
def pj_step():
    """One step away: jam. One step back: fine. Then only his head comes back."""
    office(False); P = Printer(.50); b = fixer(); W = Wads(P, [(.86, (-.60, .85, .05), .5), (2.68, (.62, .75, .05), .5)], LY[1:3]); C = fcam((-.10, -1.35, 1.42), (-.08, 1.9, 1.00), 31); M = [(.45, .85, -.18, -.62), (1.40, 1.78, -.62, -.18), (2.25, 2.65, -.18, -.66)]
    bk = [(0, dict(rz=4, expr="bored", look=(0, 0), **ARMS)), (.85, dict(look=(.8, -.1), turn=0)), (1.05, dict(turn=26, expr="shock", look=(.9, -.1))), (1.4, dict(turn=20)), (1.8, dict(turn=0, look=(.8, 0), expr="bored")), (2.25, dict(look=(.9, 0), turn=10)), (2.7, dict(turn=24, look=(.9, 0))), (3.0, dict(side=0, tilt=0)), (3.38, dict(side=17, tilt=14, turn=10)), (3.75, dict(expr="bored", look=(.8, .0), side=17, tilt=14)), (3.95, dict(look=(0, 0), turn=0, expr="lucky", side=17, tilt=14))]
    def upd(t): P.set(t, ST, (1.82, 3.5)); act(b, bk, t, lambda _, s: step(b, t, M, 1.50)); W.up(t); C(t)
    return upd


focus("pj_shop", (0, 1.3, 1.1))
@scene([(2.25, "b_mmm2", "b", -12)], [(.05, "s_tick", -12), (.55, "s_sipc", -14)])
def pj_shop():
    """A big flat box, a pen and an idea."""
    br, r = shop(31, title="PRINTER"); b = fixer(); m = mug("mg", (250, 250, 246)); chair("st", 0, 1.38, .5); C = fcam(lambda t: (0, -2.35 + .10 * t, 1.62), (0, 1.5, 1.36), 31); K_ = mat("card", (196, 146, 92), .9); o = empty("big", None, (.66, .98, .74)); o.rotation_euler = (rad(-9), 0, rad(-8))
    block("bg", (.62, .05, 1.0), K_, o, (0, 0, .50), bevel=.006, seg=1); block("bgt", (.07, .054, 1.0), mat("tapeb", (214, 178, 120), .5), o, (0, 0, .50), bevel=0, seg=1); sign("bgs", [("PRINTER", .5), ("THIS SIDE UP", .28)], .50, .20, o, (0, -.029, .78), (196, 146, 92), (90, 58, 34)); pen = cyl("pen", .013, .013, .15, mat("ink", (40, 34, 40), .6), None, (0, 0, -1), seg=12)
    bk = [(0, dict(SIT, x=-.10, y=1.35, z=seat(.5) + .17, expr="bored", look=(0, 0), nod=2)), (1.2, dict(look=(0, 0), turn=0)), (1.45, dict(look=(1, .2), turn=26)), (2.05, dict(look=(1, .2), turn=26)), (2.2, dict(expr="lucky", turn=0, look=(0, 0))), (2.9, dict(expr="lucky"))]
    def upd(t):
        br.set(30 if t < .05 else 31); act(b, bk, t); s = ez(t, .30, .6) - ez(t, .95, 1.25); q = lerp((-.34, 1.02, .84), (-.13, 1.045, 1.18), s); m.location = q; m.rotation_euler = (rad(-28 * s), 0, 0); H.reach(b, "L", q + V((-.06, .02, 0))); u = ez(t, 2.0, 2.3)
        if u > .02: p = lerp((.16, 1.0, .80), (.22, .98, 1.20), u); H.reach(b, "R", p); pen.location = p + V((0, -.03, .04)); pen.rotation_euler = (rad(12), rad(8), 0)
        else: H.reach(b, "R", (.16, 1.0, .80))
        C(t)
    return upd


focus("pj_cut", (0, 1.75, 1.15))
@scene([(1.50, "l_works_0", "l", -3)], [(0, "s_ofc", -34), (.34, "s_cardput", -10), (.62, "s_ready", -13), (.80, "s_print", -15), (2.0, "s_print", -17)])
def pj_cut():
    """The same spot, the same face. Only flat."""
    office(); P = Printer(.12); l = linda(); K0 = Card(*CARD, 6); Wads(P, [], LY[1:3]); C = fcam(lambda t: (-.02, -1.75 + .10 * t, 1.5), (0, 1.9, 1.06), 29)
    lk = [(0, dict(x=.76, y=1.62, rz=-30, expr="worried", look=(-1, 0), turn=-4, **ARMS)), (.7, dict(look=(-.6, -.4), nod=8, turn=0)), (1.3, dict(expr="shock")), (1.5, dict(expr="joy", nod=-4, aL=(70, 20, 110), aR=(70, 20, 110))), (2.5, dict(expr="happy", nod=0, aL=(20, 8, 60), aR=(0, 8, 15))), (2.75, dict(look=(-1, 0), turn=-12)), (3.0, dict(aL=(20, 8, 60), aR=(95, 28, 62), nod=0)), (3.15, dict(nod=10)), (3.4, dict(nod=0))]
    def upd(t): u = ez(t, 0, .34); K0.up(t, 0, 5 * math.exp(-5 * max(0, t - .34)) * (t > .34), x=-1.15 + (CARD[0] + 1.15) * u, z=.06 * (1 - u)); P.set(t, [(0, "jam"), (.62, "ok")], (.80, 2.0, 2.95)); act(l, lk, t); C(t)
    return upd


focus("pj_coffee", (-.3, 1.5, 1.15))
@scene([(1.15, "g_thanks_0", "g", -3)], [(0, "s_ofc", -34), (.05, "s_print", -19), (.78, "s_mugput", -11)])
def pj_coffee():
    """They bring him coffee."""
    office(False); P = Printer(.12, 2.05); g = greg(); K0 = Card(-.58, 1.66, 6); block("stl", (.34, .34, .46), mat("deskw", (190, 146, 96), .5), loc=(-.08, 1.34, .23), bevel=.02); [setattr(mug(f"mm{i}", c), "location", p) for i, (c, p) in enumerate((((236, 92, 70), (-.16, 1.42, .51)), ((90, 170, 220), (-.03, 1.45, .51)), ((240, 200, 70), (-.15, 1.26, .51))))]
    m = mug("mg", (250, 250, 246)); C = fcam(lambda t: (.02, -1.75 + .08 * t, 1.5), (.04, 1.8, 1.02), 29)
    gk = [(0, dict(x=.74, y=1.66, rz=-58, expr="happy", look=(-.4, -.5), nod=10, lean=8, **ARMS)), (.8, dict(lean=12, nod=12)), (1.1, dict(lean=0, nod=0, look=(-.9, -.1), expr="content")), (1.5, dict(nod=10)), (1.75, dict(nod=0)), (2.2, dict(look=(-.9, -.1), nod=0)), (2.35, dict(expr="worried", lean=0)), (2.6, dict(lean=10, tilt=8))]
    def upd(t):
        K0.up(t); P.set(t, [(0, "ok")], (.05, 1.3)); act(g, gk, t); u = ez(t, .25, .78); q = lerp((.34, 1.30, .92), (-.01, 1.25, .51), u); m.location = q
        if t < 1.05: H.reach(g, "L", lerp(q + V((.06, -.02, .03)), (.48, 1.34, .8), ez(t, .85, 1.05)))
        C(t)
    return upd


focus("pj_award", (-.2, 1.6, 1.25))
@scene([(.95, "r_emp_1", "r", -3), (3.55, "r_best_0", "r", -4)], [(0, "s_ofc", -34), (.55, "s_press", -12), (2.3, "s_clap", -15)])
def pj_award():
    """Employee of the month. The real one is watching."""
    office(False); K0 = Card(-.20, 1.60, 3); r = boss(); b = fixer(); m = mug("mg", (250, 250, 246)); g = greg(); l = linda(); P = Printer(.40, 2.05); C = fcam(lambda t: (0, -1.95 + .16 * ez(t, 2.6, 3.4), 1.5), (0, 1.8, 1.10), 29)
    rk = [(0, dict(x=-.82, y=1.50, rz=44, expr="happy", look=(.7, -.3), nod=8, lean=5, aL=(0, 8, 15))), (.8, dict(lean=5)), (1.05, dict(lean=0, rz=14, nod=-4, look=(0, 0), expr="happy", aL=(50, 35, 60))), (2.5, dict(aL=(50, 35, 60))), (2.8, dict(rz=36, look=(.9, -.2), aL=(0, 8, 15))), (3.5, dict(nod=0)), (3.7, dict(nod=8, expr="content")), (4.2, dict(nod=0))]
    bk = [(0, dict(x=.92, y=1.32, rz=-30, expr="bored", look=(-.9, .1), turn=-16, aL=(0, 8, 15))), (2.9, dict(turn=-16, look=(-.9, .1))), (3.1, dict(look=(-.9, .1))), (4.35, dict(turn=-10, look=(-.9, .1))), (4.6, dict(turn=14, look=(.2, 0), expr="bored"))]
    def upd(t):
        pat = math.exp(-((t - 3.0) / .05) ** 2) + math.exp(-((t - 3.25) / .05) ** 2); show(K0.star, t > .55); K0.up(t, 0, 2.5 * math.exp(-6 * max(0, t - .55)) * (t > .55) + 2 * math.exp(-5 * max(0, t - 3.0)) * (t > 3.0)); P.set(t, [(0, "ok")]); act(r, rk, t); act(b, bk, t)
        if t < .85: H.reach(r, "R", V((-.13, 1.50 - .10 * max(0, .5 - t), .92)))
        elif 2.75 < t < 3.45: H.reach(r, "R", V((-.40, 1.54, 1.02 + .05 * (1 - pat))))
        cl = .05 + .05 * abs(sin(11 * t)) if 2.3 < t < 3.9 else .07
        for c, x, y, z in ((l, -.52, 2.28, 14), (g, .98, 2.20, -22)):
            act(c, [(0, dict(x=x, y=y, rz=z if c is g else 14, expr="joy" if t > 2.2 else "happy", look=(-.5 if c is g else .5, -.2)))], t); bpy.context.view_layer.update(); h = V((c.root.location.x if hasattr(c, "root") else x, y - .34, 1.12))
            if t > 2.2: H.reach(c, "L", h + V((cl, 0, 0))); H.reach(c, "R", h - V((cl, 0, 0)))
        s = ez(t, 1.5, 1.8) - ez(t, 2.2, 2.5); q = lerp((.72, 1.05, .86), (.80, 1.03, 1.16), s); m.location = q; H.reach(b, "L", q + V((.02, .05, 0))); C(t)
    return upd


focus("pj_fall", (0, 1.55, 1.1))
FL = [(0, "ok"), (.78, "jam"), (1.95, "jam"), (4.02, "ok")]
@scene([(1.62, "b_huh2", "b", -11)], [(0, "s_ofc", -34), (.02, "s_print", -20), (.72, "s_cardfall", -9), (.85, "s_error", -14), (1.18, "s_spit", -11), (2.05, "s_error", -15), (2.12, "s_spit", -12), (3.70, "s_cardput", -11), (4.02, "s_ready", -13), (4.2, "s_print", -15)])
def pj_fall():
    """The cardboard falls, and the real one is no good any more."""
    office(False); P = Printer(.10); K0 = Card(-.66, 1.62, 6, True); b = fixer(); W = Wads(P, [(1.18, (.52, 1.02, 1.28), .32), (2.12, (.50, 1.02, 1.20), .30)]); C = fcam(lambda t: (0, -1.85 + .14 * ez(t, 4.3, 5.4), 1.48), (0, 1.8, 1.00), 29)
    bk = [(0, dict(x=.74, y=1.36, rz=-20, expr="bored", look=(-.9, 0), turn=-10, **ARMS)), (.5, dict(look=(-.9, 0))), (.72, dict(expr="shock", look=(-.9, -.7), nod=8)), (1.15, dict(look=(-.7, -.2), nod=0, turn=-6)), (1.46, dict(nod=0)), (1.54, dict(nod=-16, lean=-7)), (1.85, dict(nod=0, lean=0, expr="bored", look=(-.8, -.1))), (2.36, dict(nod=0)), (2.44, dict(nod=-12, lean=-5)), (2.7, dict(nod=0, lean=0, look=(0, 0), turn=0, rz=4)), (2.95, dict(look=(0, 0), rz=4, lean=0)), (3.1, dict(rz=-70, lean=6, look=(-.3, -.2))), (3.7, dict(rz=-70, lean=6)), (4.05, dict(rz=-16, lean=0, look=(-.8, 0), turn=-4)), (4.85, dict(look=(-.8, 0))), (5.05, dict(look=(0, 0), turn=6, rz=0)), (5.5, dict(expr="bored"))]
    M = [(2.95, 3.25, .74, .02), (4.05, 4.45, .02, .74)]
    def upd(t):
        f = seg(t, .32, .76); dn = f * f; up = ez(t, 3.15, 3.70); K0.up(t, 84 * dn * (1 - up), 4 * math.exp(-5 * max(0, t - 3.7)) * (t > 3.7), z=.03 * dn * (1 - up)); P.set(t, FL, (.02, 4.2)); y = 1.36 - .34 * (ez(t, 2.95, 3.25) - ez(t, 4.05, 4.45)); act(b, bk, t, lambda _, s: step(b, t, M, y))
        if 3.15 < t < 4.0: a = rad(84 * (1 - up)); e = V((-.66 + .24, 1.62 - .95 * sin(a), .95 * math.cos(a) + .03)); H.reach(b, "R", e + V((.02, -.03, 0))); H.reach(b, "L", e + V((.03, -.04, -.14)))
        W.up(t); C(t)
    return upd

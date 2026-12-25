"""Props for the family stories #13-#16: junk that really piles up (small sphere physics), a wardrobe with doors, a hollow fridge,
stairs with a sliding mattress, a tent of blankets, tears, spoon / fork, night light."""
import math
import random

import bpy
from mathutils import Quaternion, Vector

from tools.skit3d import kit as K, sets as Z, sets2 as S2
from tools.skit3d.kit import mat, block, sphere, cyl, torus, blob, empty, rad

V = Vector; sin, cos = math.sin, math.cos


def nightify(k=.3, world=.3, tint=(.62, .72, 1.0)):
    """Turn a day set into evening: dim, bluish lights."""
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.data.energy *= k; o.data.color = tuple(a * b for a, b in zip(o.data.color, tint))
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "BACKGROUND": n.inputs["Strength"].default_value *= world
    m = bpy.data.materials.get("cloud")
    if m: m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .04


# ---------------------------------------------------------------- junk + physics
COL = [(230, 80, 70), (250, 190, 60), (90, 170, 220), (120, 190, 90), (200, 120, 210), (245, 140, 60)]


def junk(n=34, seed=2):
    """n household things as (object, collision radius)."""
    from tools.skit3d import family as F
    rnd = random.Random(seed); R = []
    for i in range(n):
        c = COL[(i * 5 + i // 6) % 6]; k = i % 7; nm = f"jk{i}"
        if k == 0: o = F.ball(nm, .115, ("basket", "soccer", "base")[i // 7 % 3]); r = .115
        elif k == 1: o = block(nm, (.17, .17, .17), mat(f"tb{c}", c, .5), bevel=.025); r = .105
        elif k == 2:
            o = blob(nm, .095, mat("teddy", (176, 122, 76), .95), noise=.08, sub=3); H = blob(nm + "h", .075, mat("teddy", (176, 122, 76), .95), o, (0, 0, .13), noise=.06, sub=3); r = .115
            for s in (-1, 1):
                sphere(f"{nm}e{s}", .028, mat("teddy", (176, 122, 76), .95), o, (s * .055, 0, .19), sub=2); sphere(f"{nm}y{s}", .011, mat("pupil", (25, 25, 30), .15), o, (s * .028, -.07, .145), sub=2); sphere(f"{nm}l{s}", .042, mat("teddy", (176, 122, 76), .95), o, (s * .07, -.05, -.06), sub=2); sphere(f"{nm}a{s}", .036, mat("teddy", (176, 122, 76), .95), o, (s * .1, -.02, .04), sub=2)
            sphere(nm + "n", .026, mat("teddyn", (230, 196, 150), .9), o, (0, -.068, .12), sub=2)
        elif k == 3: o = block(nm, (.21, .16, .055), mat(f"bk{c}", c, .6), bevel=.008); block(nm + "p", (.2, .163, .04), mat("white", (248, 248, 246), .5), o, (.008, 0, 0), bevel=0, seg=1); r = .095
        elif k == 4: o = block(nm, (.26, .1, .22), mat(f"pil{c}", c, .95), bevel=.045, seg=4); r = .115
        elif k == 5: o = F.pack(nm, c, (.15, .1, .22)); r = .1
        else: o = F.box(nm, (.24, .2, .17)); r = .125
        R.append((o, r))
    rnd.shuffle(R); return R


def simulate(rs, p0, v0, T, walls, posts=(), top_z=2.05, front=-1.35, dt=1 / 240, t_open=0.0, pre=1.2, push=3.2, seed=1):
    """Spheres with gravity, bounce, rolling friction and mutual contact. walls = closet inner box (x0, x1, yfront, yback); posts = people as
    (x, y, r, top). The things settle behind closed doors for `pre` s, then burst out at t_open. Returns f(i, t) -> (pos, quat)."""
    import numpy as np
    rnd = np.random.default_rng(seed); N = len(rs); r = np.array(rs); x = np.array(p0, float); v = np.array(v0, float); x0, x1, yf, yb = walls; q = [Quaternion() for _ in range(N)]; ax = [Quaternion((rnd.normal(), rnd.normal(), rnd.normal(), rnd.normal())).normalized() for _ in range(N)]
    fr = []; steps = int((pre + T) / dt); opened = False; ii, jj = np.triu_indices(N, 1); every = round(1 / 60 / dt)
    for s in range(steps + 1):
        t = s * dt - pre
        if t >= t_open and not opened:
            opened = True; v[:, 1] -= push * (.55 + .6 * x[:, 2] / 2.0) * rnd.uniform(.7, 1.15, N); v[:, 0] += rnd.normal(0, .55, N); v[:, 2] += rnd.uniform(.2, 2.7, N)
        if t >= 0 and s % every == 0: fr.append((x.copy(), [a.copy() for a in q]))
        old = x.copy(); v[:, 2] -= 9.81 * dt; x += v * dt; hit = np.zeros(N, bool); vz = v[:, 2].copy()
        for _ in range(5):
            d = x[jj] - x[ii]; L = np.linalg.norm(d, axis=1) + 1e-9; pen = (r[ii] + r[jj]) * .94 - L; m = pen > 0
            if m.any():
                c = (d[m] / L[m, None]) * (pen[m, None] * .5); np.add.at(x, ii[m], -c); np.add.at(x, jj[m], c); hit[ii[m]] = hit[jj[m]] = True
            g = x[:, 2] < r; x[g, 2] = r[g]; hit |= g
            ins = x[:, 1] > yf - .02 if opened else np.ones(N, bool)
            x[ins, 2] = np.minimum(x[ins, 2], top_z - r[ins]); x[:, 1] = np.maximum(x[:, 1], front)
            x[ins, 0] = np.clip(x[ins, 0], x0 + r[ins], x1 - r[ins]); x[:, 1] = np.minimum(x[:, 1], yb - r)
            if not opened: x[:, 1] = np.maximum(x[:, 1], yf + r)
            else:
                w = (~ins) & ((x[:, 0] < x0 + r * 0) | (x[:, 0] > x1)); x[w, 1] = np.minimum(x[w, 1], yf - .03)
            for px, py, pr, top in posts:
                dx, dy = x[:, 0] - px, x[:, 1] - py; D = np.hypot(dx, dy) + 1e-9; w = (D < r + pr) & (x[:, 2] < top); x[w, 0] += dx[w] / D[w] * (r[w] + pr - D[w]); x[w, 1] += dy[w] / D[w] * (r[w] + pr - D[w]); hit |= w
        v = (x - old) / dt; g = x[:, 2] <= r + 1e-4; b = g & (vz < -.9); v[b, 2] = -.28 * vz[b]; v[hit] *= 1 - 1.9 * dt; v[g, :2] *= 1 - 2.6 * dt; np.clip(v, -7, 7, out=v)
        for i in range(N):
            sp = math.hypot(v[i, 0], v[i, 1])
            if sp > .03: q[i] = Quaternion((-v[i, 1] / sp, v[i, 0] / sp, 0), min(.12, sp * dt / r[i])) @ q[i]
    def f(i, t):
        k = min(len(fr) - 1, max(0, t * 60)); a = int(k); b = min(a + 1, len(fr) - 1); u = k - a; return V(fr[a][0][i]).lerp(V(fr[b][0][i]), u), fr[a][1][i].slerp(fr[b][1][i], u) @ ax[i]
    return f


def wardrobe(x, y, w=1.5, d=.62, h=2.15, col=(250, 214, 120)):
    """Tall closet, open front at y - d/2. Doors hang on hinges: set d[0].z = -a / d[1].z = +a (radians) to open."""
    M = mat("wrd", col, .55); In = mat("wrdin", (170, 130, 84), .8); Kn = mat("gold", (230, 190, 70), .2, metal=.8); T = .05
    block("wrb", (w, .03, h), In, loc=(x, y + d / 2, h / 2), bevel=0)
    for s in (-1, 1): block(f"wrs{s}", (T, d, h), M, loc=(x + s * (w / 2), y, h / 2), bevel=.012)
    block("wrt", (w + .1, d + .06, .08), M, loc=(x, y, h), bevel=.02); block("wrf", (w, d, .08), M, loc=(x, y, .04), bevel=.01); D = []
    for s in (-1, 1):
        p = empty(f"wrh{s}", None, (x + s * w / 2, y - d / 2 - .02, 0)); block(f"wrd{s}", (w / 2 - .01, .045, h - .14), M, p, (-s * w / 4, 0, h / 2 + .02), bevel=.015)
        for z in (.3, .72): block(f"wrp{s}{z}", (w / 2 - .16, .012, h * .36), mat("wrd2", tuple(int(c * .9) for c in col), .55), p, (-s * w / 4, -.026, h * z), bevel=.01)
        sphere(f"wrk{s}", .035, Kn, p, (-s * (w / 2 - .09), -.055, h * .5), sub=3); D.append(p)
    return D


# ---------------------------------------------------------------- fridge
def fridge(x, y, w=.95, d=.75, h=2.05):
    """Hollow fridge with shelves, food and its own lamp. Returns (door hinge on the right edge: rotate z by +angle to open, set_light(0..1))."""
    F = mat("frb", (120, 200, 205), .3); In = mat("fri", (246, 250, 252), .4); T = .06; f = y - d / 2
    block("frk", (w, T, h), F, loc=(x, y + d / 2, h / 2), bevel=.02); block("frt", (w, d, T), F, loc=(x, y, h), bevel=.02); block("frf", (w, d, .1), F, loc=(x, y, .05), bevel=.02); block("frin", (w - .1, .02, h - .1), In, loc=(x, y + d / 2 - .04, h / 2), bevel=0)
    for s in (-1, 1): block(f"frs{s}", (T, d, h), F, loc=(x + s * (w / 2 - T / 2), y, h / 2), bevel=.02); block(f"fris{s}", (.012, d - .06, h - .1), In, loc=(x + s * (w / 2 - T - .004), y, h / 2), bevel=0)
    G = mat("frg", (205, 232, 240), .15)
    for z in (.5, .98, 1.5): block(f"frsh{z}", (w - .14, d - .12, .018), G, loc=(x, y, z), bevel=.004, seg=1)
    rnd = random.Random(4)
    for k, z in enumerate((.1, .51, 1.51)):
        for i in range(4):
            c = COL[(i + k * 2) % 6]; hh = rnd.uniform(.14, .28); px = x - w / 2 + .19 + i * .19
            if (i + k) % 3 == 0: cyl(f"frc{k}{i}", .06, .06, hh, mat(f"fd{c}", c, .4), None, (px, y + .05, z), seg=20); cyl(f"frl{k}{i}", .05, .05, .03, mat("white", (248, 248, 246), .5), None, (px, y + .05, z + hh), seg=20)
            else: block(f"frc{k}{i}", (.13, .13, hh), mat(f"fd{c}", c, .5), loc=(px, y + .05, z + hh / 2), bevel=.02)
    p = empty("frh", None, (x + w / 2, f - .01, 0)); block("frd", (w, .07, h - .06), F, p, (-w / 2, -.035, h / 2 + .02), bevel=.03); block("frdi", (w - .12, .02, h - .2), In, p, (-w / 2, .006, h / 2), bevel=.01); block("frhd", (.035, .05, .6), mat("chrome", (215, 220, 226), .15, metal=.9), p, (-w + .1, -.1, 1.02), bevel=.014)
    for i, c in enumerate(COL[:3]): block(f"frm{i}", (.07, .012, .07), mat(f"mg{i}", c, .4), p, (-.28 - .15 * i, -.076, 1.55 + .07 * (i % 2)), bevel=.012)
    A = K.area((x, y - .12, h - .14), (x, y - .7, .7), 60, .5, (255, 244, 214)); A.data.size = .6; B = K.area((x, y - .1, 1.1), (x - .35, y - 1.6, 1.0), 60, .5, (255, 238, 200))
    def light(u): A.data.energy = 60 * u; B.data.energy = 85 * u
    return p, light


# ---------------------------------------------------------------- stairs + mattress
def stairs(n=12, w=1.75, run=.30, rise=.20):
    """Straight carpeted staircase rising away from the camera from y = 0. Returns the slope angle (radians)."""
    K.world_flat((225, 215, 205), .6); Wd = K.mat_wood("stw", (214, 160, 102), 5, (10, 1, 1)); C = mat("stc", (224, 92, 84), .95); block("stfl", (8, 8, .1), K.mat_wood("flw", (176, 126, 84), 4, (1, 10, 1)), loc=(0, -3.5, -.05), bevel=0)
    for i in range(n): block(f"st{i}", (w, run + .04, rise * (i + 1)), Wd, loc=(0, run * (i + .5), rise * (i + 1) / 2), bevel=.012, seg=2); block(f"stcp{i}", (w * .62, run + .05, .012), C, loc=(0, run * (i + .5) - .005, rise * (i + 1) + .004), bevel=.004, seg=1); block(f"stcr{i}", (w * .62, .012, rise), C, loc=(0, run * i - .024, rise * (i + .5)), bevel=.004, seg=1)
    top = n * run; block("sttop", (w, 2, .1), Wd, loc=(0, top + 1, n * rise - .05), bevel=0); W = mat("stwl", (246, 222, 178), .95)
    for s in (-1, 1): block(f"stwl{s}", (.12, 9, 6), W, loc=(s * (w / 2 + .06), 3.1, 3), bevel=0)
    block("stbk", (w + 1, .1, 5), mat("stbk", (150, 206, 214), .95), loc=(0, top + 1.6, n * rise + 2), bevel=0); block("stwn", (.8, .04, .9), mat("wgm", (165, 215, 250), .5, emit=1.8), loc=(0, top + 1.52, n * rise + 1.45), bevel=.01)
    for i, c in enumerate(COL[:4]):
        s = -1 if i % 2 else 1; y = 1.0 + i * .75; block(f"stp{i}", (.03, .42, .36), mat("picf", (120, 80, 50), .6), loc=(s * (w / 2 - .01), y, rise / run * y + 1.35), bevel=.01); block(f"stq{i}", (.036, .34, .28), mat(f"stq{i}", c, .8), loc=(s * (w / 2 - .012), y, rise / run * y + 1.35), bevel=0)
    K.area((0, -2.2, 3.0), (0, 1.2, 1.2), 230, 2.4, (255, 240, 220)); K.area((0, 1.6, 4.2), (0, 2.2, 1.0), 150, 1.6, (255, 244, 230)); return math.atan2(rise, run)


def mattress(name="mt", w=.95, d=1.35):
    o = empty(name); block(name + "b", (w, d, .17), mat("mtw", (250, 250, 250), .9), o, (0, 0, .085), bevel=.06, seg=4)
    for i in range(3): block(f"{name}s{i}", (w + .006, .09, .176), mat("mts", (110, 170, 230), .9), o, (0, -d / 2 + .28 + i * .4, .085), bevel=.05, seg=4)
    return o


# ---------------------------------------------------------------- small things
def tent(name, x, y0, y1, half, z0, z1, m, p=4):
    """Blanket arch over people: open towards the camera, closed at the back."""
    f = lambda q: z0 + (z1 - z0) * (1 - abs(q) ** p); w = 2 * half; o = S2.grid(name, w, y1 - y0, 46, 16, lambda gx, gy: f(gx / half) + .025 * sin(9 * gx + 2) + .02 * sin(7 * gy + gx * 3), m, (x, (y0 + y1) / 2, 0)); n = 30; vs, fs = [], []
    for i in range(n + 1): q = -1 + 2 * i / n; vs += [(x + q * half, y1, z0), (x + q * half, y1, f(q))]
    for i in range(n): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = bpy.data.meshes.new(name + "k"); me.from_pydata(vs, [], fs); K._obj(name + "k", me, None, material=m, smooth=True); return o


class Tears:
    """Cartoon crying: arcs of drops from both eyes (continuous, ballistic)."""
    def __init__(s, c, n=7, r=.024, period=.62):
        M = mat("tear", (130, 205, 255), .05, spec=1.0); s.c = c; s.P = period; s.o = [(blob(f"tr{c.name}{q}{i}", r, M, noise=0, sub=2), q, i / n * period) for q in (-1, 1) for i in range(n)]

    def update(s, t, on=True):
        bpy.context.view_layer.update(); M = s.c.neck.matrix_world
        for o, q, d in s.o:
            u = (t + d) % s.P; o.hide_render = not on; a = M @ V((q * .10, -.225, .27)); v = (M.to_3x3() @ V((q * .75, -.55, .85))) / 1.2; o.location = a + v * u + V((0, 0, -4.9 * u * u)); k = 1 - .5 * u / s.P; o.scale = (k,) * 3


def utensil(name, kind="spoon", s=1.0):
    """Origin at the grip, the working end along +Z."""
    o = empty(name); o.scale = (s,) * 3; M = mat("steel", (200, 206, 216), .25, metal=.75); cyl(name + "h", .011, .009, .2, M, o, (0, 0, -.05), seg=10)
    if kind == "spoon": blob(name + "b", .038, M, o, (0, 0, .185), (1, .4, 1.25), 0, 0, 3)
    else:
        block(name + "b", (.05, .012, .04), M, o, (0, 0, .165), bevel=.008)
        for i in range(3): block(f"{name}t{i}", (.009, .01, .07), M, o, ((i - 1) * .019, 0, .215), bevel=.003, seg=1)
    return o


def cap(c):
    """Kid's propeller cap (Dad as the child). Returns the propeller."""
    h = empty("cap", c.neck, (0, 0, .455)); R, Yl = mat("capr", (230, 70, 70), .6), mat("capy", (250, 205, 60), .6)
    for i in range(6): 
        n = 8; vs, fs = [(0, 0, .15)], []
        for j in range(1, n + 1):
            for k in range(5): a = (i + k / 4) * math.pi / 3; e = j / n * math.pi / 2; vs.append((.225 * sin(e) * cos(a), .225 * sin(e) * sin(a), .15 * cos(e)))
        for k in range(4): fs.append((0, 1 + k, 2 + k))
        for j in range(n - 1):
            for k in range(4): b = 1 + j * 5 + k; fs.append((b, b + 5, b + 6, b + 1))
        me = bpy.data.meshes.new(f"cap{i}"); me.from_pydata(vs, [], fs); K._obj(f"cap{i}", me, h, material=R if i % 2 else Yl, smooth=True)
    cyl("capb", .13, .13, .018, mat("capb", (80, 150, 220), .6), h, (0, -.2, .0), seg=28); cyl("caps", .008, .008, .07, Yl, h, (0, 0, .14), seg=8); p = empty("capp", h, (0, 0, .215))
    for s in (-1, 1): block(f"capq{s}", (.13, .04, .008), mat("capb", (80, 150, 220), .6), p, (s * .068, 0, 0), rot=(rad(s * 18), 0, 0), bevel=.003, seg=1)
    return p


def bow(c):
    """Big pink bow on Mom's bun (Mom as the child)."""
    M = mat("bowm", (250, 120, 170), .6); h = empty("bow", c.neck, (0, -.09, .58)); sphere("bowc", .035, M, h, sub=2)
    for s in (-1, 1): blob(f"bowl{s}", .085, M, h, (s * .095, 0, .01), (1, .45, .85), .05, 1, 3)


def tie(c):
    M = mat("tiem", (200, 40, 50), .6); block("tiek", (.06, .025, .05), M, c.spine, (0, -.15, .36), bevel=.012); block("tieb", (.085, .018, .22), M, c.spine, (0, -.15, .225), bevel=.012); block("tiet", (.06, .018, .06), M, c.spine, (0, -.15, .115), rot=(0, rad(45), 0), bevel=.006)


def sheet_card(name, head, mark, w=.36, h=.46, col=(220, 50, 50)):
    """Paper with a printed heading and a big circled mark (readable towards -Y)."""
    from tools.skit.draw import F
    def paint(d, W, H):
        d.rectangle((0, 0, W, H), fill=(253, 253, 249, 255)); d.text((W / 2, 62), head, font=F(58), fill=(40, 60, 120, 255), anchor="mm")
        for k in range(9): d.line((40, 330 + k * 34, W - 40, 330 + k * 34), fill=(180, 190, 208, 255), width=6)
        d.ellipse((W / 2 - 105, 104, W / 2 + 105, 306), outline=col + (255,), width=13); d.text((W / 2, 206), mark, font=F(150), fill=col + (255,), anchor="mm")
    o = empty(name); block(name + "b", (w, .008, h), mat("white", (248, 248, 246), .5), o, bevel=0, seg=1); Z._tex_plane(name + "f", Z._img(name + "i", 512, 654, lambda d, im: paint(d, 512, 654)), w, h, o, (0, -.0055, 0)); return o

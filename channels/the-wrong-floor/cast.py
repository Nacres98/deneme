"""The cast of The Wrong Floor (our own designs): Max, Zoe and the delivery man Mr. Pickett."""
import math
import numpy as np
from tools.film3d import actor as A
from tools.film3d.actor import V, put, tube, curve, paint, lin, sm, rad
from tools.skit3d import kit as K


def hood(a, col):
    """A folded hood behind the neck, front pocket and drawstrings."""
    n = a.neckz; m = a.mtop; t = np.linspace(-.02, 1.02, 26) * 2 * np.pi - np.pi / 2
    put(a.nm + "_hood", np.stack([.088 * np.cos(t), .012 + .080 * np.sin(t), n - .030 + .030 * np.sin(t)], -1)[1:-1], .026 + .012 * np.sin(t[1:-1]), col, m, a.chest, m=18)
    put(a.nm + "_hood2", curve([(-.085, .06, n - .02), (-.06, .118, n - .055), (0, .135, n - .085), (.06, .118, n - .055), (.085, .06, n - .02)], 20), .038 * np.sin(np.linspace(.5, math.pi - .5, 20)), [v * .93 for v in col], m, a.chest, m=18)
    for sd in (-1, 1):
        put(f"{a.nm}_st{sd}", curve([(sd * .03, -.072, n - .045), (sd * .036, -.104, n - .10), (sd * .034, -.109, n - .17 - .02 * (sd > 0))], 12), .0032, (245, 240, 228), paint(a.nm + "_cord", .7), a.chest, m=8)
    k = np.linspace(-1, 1, 14); P = np.array([[(.085 * x * (1 - .22 * u), -.112 - .003 * math.sin(math.pi * u), -.015 + .10 * u) for x in k] for u in np.linspace(0, 1, 8)]); P[..., 1] += .10 * np.abs(P[..., 0] / .15) ** 2.6
    A.Mesh(a.nm + "_pocket", 8, 14, m, a.chest, closed=False).set(P).col(np.array(lin(col)) * .86)


def max_():
    sk = (240, 186, 150); hair = (74, 44, 28)
    a = A.Actor("max", 1.60, dict(a=.104, b=.110, c=.130, jaw=.74, eye=(.043, .014, .0305), iris=(96, 140, 70), nose=(.0165, -.024), freckles=True, hair=hair, brow=.0085, ear=1.12, lip=(206, 122, 104)), skin=sk, top=(236, 164, 38), pants=(50, 66, 104), shoe=(214, 60, 48), shoulder=.150)
    hood(a, (236, 164, 38)); h = a.head
    h.cap(lambda d: d[..., 2] * 1.0 + d[..., 1] * .72 - .30 - .0 * d[..., 0], thick=.020, vol=lambda d: .012 * d[..., 2])
    rn = np.random.RandomState(3)
    for i in range(15):   # tousled fringe swept to one side, uneven pointed locks
        x = -.92 + 1.84 * i / 14; k = rn.uniform(-1, 1); p = h.at(x * .75, -.55, .90, .010); f = h.at(x * .80 + .20 + .05 * k, -.95,   .60 + .08 * k + .10 * abs(x), .014 + .006 * abs(k)); md = (p + f) / 2 + V(-.004, -.018, .014); h.lock([p, md, f, f + V(.016, -.006, -.016 - .008 * k)], .0215, .45)
    for i in range(46):   # crown tufts
        an = rn.uniform(0, 2 * math.pi); r = rn.uniform(.1, .95); d = V(r * math.sin(an), .15 + .75 * r * math.cos(an), 1.0 - .35 * r); p = h.at(*d, .008); o = A.unit(p); e = p + o * rn.uniform(.018, .036) + V(.022, rn.uniform(-.02, .012), .004); h.lock([p, (p + e) / 2 + o * .010, e], .0165, .55)
    for sd in (-1, 1):
        for j in range(4): p = h.at(sd * .95, .02 + .22 * j, .42, .01); h.lock([p, p + V(sd * .006, .002, -.03), p + V(-sd * .002, -.006, -.062 + .006 * j)], .013, .5)
    return a


def zoe():
    sk = (232, 172, 136); hair = (122, 44, 30)
    a = A.Actor("zoe", 1.68, dict(a=.100, b=.108, c=.130, jaw=.66, eye=(.042, .014, .0310), iris=(60, 120, 150), nose=(.0145, -.022), hair=hair, brow=.0062, lash=1.0, ear=.95, lip=(196, 84, 84), blush=.4), skin=sk, top=(38, 112, 118), pants=(38, 40, 52), shoe=(240, 240, 236), shoulder=.140,
                prof=[(-.09, .122, .098, 0), (-.03, .138, .106, 0), (.08, .126, .096, 0), (.2, .134, .102, -.004), (.363, .150, .098, .002), (.44, .136, .084, .008), (.485, .080, .064, .010), (.502, .056, .052, .008), (.508, .036, .034, .008), (.49, .02, .02, .008)], arm=(.265, .25, .038), leg=.058, hand=.93)
    hood(a, (38, 112, 118)); h = a.head
    h.cap(lambda d: d[..., 2] * .95 + d[..., 1] * .95 - .18 + .26 * np.exp(-((d[..., 0] - .25) / .22) ** 2) * 0, thick=.018, grooves=.0022, ng=34, vol=lambda d: .010 * sm(d[..., 2], .2, 1))
    for i in range(15):   # side-swept fringe from a parting
        u = i / 14; p = h.at(.34 - .1 * u, -.42 - .2 * (1 - u), .95, .014); e = h.at(-.95 + .55 * u, -.72 + .10 * u, .34 + .30 * u, .018); m = h.at(-.35 + .30 * u, -.82, .80, .026); h.lock([p, m, e, e + V(-.006, .006, -.026)], .017, .42)
    for i in range(6):
        u = i / 5; p = h.at(.36, -.50 + .3 * u, .95, .014); e = h.at(.95, -.45 + .35 * u, .36, .016); m = h.at(.72, -.62 + .3 * u, .74, .024); h.lock([p, m, e, e + V(.004, .004, -.03)], .017, .42)
    for sd in (-1, 1):   # face-framing strands
        p = h.at(sd * .9, -.42, .40, .012); h.lock([p, p + V(sd * .006, -.004, -.05), p + V(sd * .002, -.008, -.105), p + V(-sd * .010, -.010, -.145)], .0115, .5)
    b = h.at(0, .86, .62, .014)   # high ponytail
    K.torus("zoe_tie", .022, .009, K.mat("zoe_tie", (245, 196, 60), .5), h.o, tuple(b + V(0, .012, .005)), (rad(62), 0, 0))
    for i in range(26):
        an = i * 2.4; r = .016 * math.sqrt(i / 26); o = V(math.cos(an) * r, 0, math.sin(an) * r); f = 1 + .25 * math.sin(i * 1.7)
        h.lock([b + o * .8, b + V(0, .055, .022) + o * 2.2, b + V(.004, .098, -.055) + o * 2.8, b + V(.0, .092, -.16 * f) + o * 2.4, b + V(-.004, .072, -.225 * f) + o * 1.1], .0165, .6, n=20)
    n = a.neckz   # headphones round the neck
    t = np.linspace(.62, math.pi - .62 + 0, 20) + math.pi; m = K.mat("zoe_hp", (240, 236, 228), .35)
    put("zoe_hpb", np.stack([.098 * np.cos(t - math.pi), .02 + .086 * np.sin(t - math.pi), np.full(20, n + .012)], -1), .008, (240, 236, 228), paint("zoe_hpm", .35), a.chest, m=10)
    for sd in (-1, 1): K.cyl(f"zoe_cup{sd}", .034, .030, .026, m, a.chest, (sd * .074, -.052, n - .012), (rad(78), 0, sd * rad(38))); K.cyl(f"zoe_cud{sd}", .029, .029, .012, K.mat("zoe_hpd", (30, 30, 34), .7), a.chest, (sd * .078, -.046, n - .013), (rad(-102), 0, sd * rad(38)))
    return a


def pickett():
    sk = (226, 164, 128); hair = (92, 74, 60)
    a = A.Actor("pic", 1.84, dict(a=.108, b=.116, c=.150, jaw=.86, eye=(.040, .010, .0265), iris=(110, 84, 52), nose=(.0265, -.022), zm=-.078, hair=hair, brow=.0105, ear=1.3, lip=(186, 108, 94), blush=.5, cheek=.010), skin=sk, top=(196, 44, 40), pants=(44, 44, 50), shoe=(36, 34, 36), sole=(210, 205, 195), shoulder=.172,
                prof=[(-.10, .150, .120, 0), (-.03, .178, .150, -.018), (.06, .186, .172, -.034), (.17, .178, .160, -.026), (.29, .172, .126, -.006), (.48, .176, .106, .004), (.575, .160, .090, .008), (.622, .092, .072, .010), (.640, .062, .058, .008), (.646, .04, .036, .008), (.63, .02, .02, .008)], arm=(.295, .275, .047), leg=.070, hand=1.12)
    n = a.neckz; h = a.head
    for sd in (-1, 1): put(f"pic_col{sd}", curve([(0, .088, n - .004), (sd * .078, .05, n - .004), (sd * .094, -.03, n - .022), (sd * .046, -.112, n - .070)], 16), .017 * np.interp(np.linspace(0, 1, 16), [0, .7, 1], [1, 1, .5]), (250, 214, 90), paint("pic_colm", .85, bump=.4), a.chest, m=12, flat=.6)
    put("pic_zip", [(0, -.104, n - .09), (0, -.137, .34), (0, -.183, .20), (0, -.209, .07), (0, -.170, -.05)], .0042, (245, 220, 120), paint("pic_zipm", .3, metal=.8), a.chest, m=8)
    h.cap(lambda d: d[..., 2] * .5 + d[..., 1] * 1.0 - .12, thick=.012, grooves=.0015)
    for sd in (-1, 1):
        for j in range(3): p = h.at(sd * .98, -.12 + .1 * j, .16, .004); h.lock([p, p + V(sd * .002, -.002, -.03), p + V(0, -.004, -.055)], .010, .5)
    y = lambda x, z: h.front(x, z)   # walrus moustache
    for sd in (-1, 1):
        for i in range(9): u = i / 8; x0, z0 = sd * (.003 + .016 * u), -.048 - .002 * u; x1, z1 = sd * (.012 + .040 * u), -.069 + .004 * u - .006 * (1 - u); h.lock([(x0, y(x0, z0) - .010, z0), ((x0 + x1) / 2, y(x0, z0) - .017, (z0 + z1) / 2 + .003), (x1, y(x1, z1) - .009, z1), (x1 + sd * .004, y(x1, z1) - .004, z1 - .004)], .0092, .8)
    a.cap = cap_(h.o, h); return a


def cap_(parent, h):
    """Delivery cap: red crown, yellow peak, pizza-slice badge. Its own object so it can float away."""
    o = K.empty("pic_cap", parent, (0, .004, .014)); m = paint("pic_capm", .85, bump=.5, bscale=330, sheen=.3); n, k = 26, 60; T, A2 = np.meshgrid(np.linspace(.001, 1.36, n), np.linspace(0, 2 * np.pi, k, endpoint=False), indexing="ij")
    d = np.stack([np.sin(T) * np.sin(A2), -np.sin(T) * np.cos(A2), np.cos(T)], -1); P = h.shell(d, np.full(T.shape, .013)); P[..., 2] = np.maximum(P[..., 2] * .92 + .014, .058 + .010 * d[..., 1]); C = np.array(lin((196, 44, 40))) * (1 - .35 * np.exp(-(np.sin(A2 * 3) / .06) ** 2) * (T > .1))[..., None]; A.Mesh("pic_crown", n, k, m, o).set(P).col(C)
    K.sphere("pic_btn", .008, K.mat("pic_btn", (250, 214, 90), .6), o, (0, 0, float(P[..., 2].max()) + .002), (1, 1, .6))
    u, v = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 24), indexing="ij"); W = .098; R = lambda x: -.116 * np.sqrt(np.clip(1 - (x / .124) ** 2, 0, 1)); x = v * W * (1 - .10 * u ** 2); Y = R(v * W) + .012 - u * .078 * np.sqrt(np.clip(1 - .72 * v ** 2, 0, 1)); Z = .064 - .016 * u - .020 * v ** 2
    top = np.stack([x, Y, Z], -1); G = np.concatenate([top, (top - V(0, 0, .006))[::-1]]); A.Mesh("pic_peak", 24, 24, m, o, closed=False).set(G).col(lin((250, 214, 90)))
    yb = h.front(0, .095) - .024; tr = np.array([[(-.024, 0, .017), (.024, 0, .017)], [(-.012, 0, -.003), (.012, 0, -.003)], [(-.001, 0, -.024), (.001, 0, -.024)]]) + V(0, yb, .101); tr[..., 1] = np.array([[h.front(0, .118)], [h.front(0, .098)], [h.front(0, .077)]]) - .026; A.Mesh("pic_slice", 3, 2, paint("pic_bdg", .5), o, closed=False).set(tr).col(lin((255, 220, 120)))
    for q in ((-.010, .111), (.009, .109), (0, .094)): K.cyl(f"pic_pep{q}", .0042, .0042, .003, K.mat("pic_pep", (170, 40, 30), .5), o, (q[0], h.front(0, q[1]) - .025, q[1]), (rad(90), 0, 0), seg=14)
    return o

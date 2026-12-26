"""Episode 2 "Hold On to the Floor", shot by shot. Hall space: floor z=0, entrance wall y=0, reception at y=-12; yaw 0 faces -Y."""
import sys; from pathlib import Path
E = Path(__file__).resolve().parent; sys.path.insert(0, str(E.parents[1]))
from film import *   # noqa
import film
UP = dict(brow=(.9, -.6), lid=(7, -5)); C = (0, -4.4)   # landing spot


class Ep(film.Film):
    def soft(s, x, y, z=1.5, k=1.0, side=-1):   # portrait light for people who face the camera at -Y
        s.light(key=((x + side * 1.3, y - 1.7, z + 1.0), (x, y, z), 46 * k), fill=((x - side * 1.4, y - 2.0, z + .1), (x, y, z), 16 * k, (170, 200, 235)), rim=((x - side * .9, y + 1.5, z + 1.1), (x, y, z), 50 * k, (190, 225, 255)))

    def s01(s, t):   # falling from the doorway under the ceiling
        for w, x, y, d, sg in (("max", .42, -2.5, .35, 1), ("zoe", -.46, -2.2, 0, -1), ("pic", .02, -3.1, .1, 1)):
            q = t + .15; z = 4.3 - d - 1.25 * q; s.act(w, (0, 0, 0), 0, look=(0, -3, 1.6), face=dict(open=.85, brow=(1, -.7), lid=(12, -8), autoblink=False), hands=s.flail(s.T, sg), feet={"R": ((-.15, -.05 + .26 * math.sin(12 * t), .15), 0, -30), "L": ((.15, -.05 - .26 * math.sin(12 * t), .15), 0, -30)}); s.tumble(w, (x, y - .35 * q, z), 62 + 14 * q, sg * (10 + 12 * q), sg * 8)
        s.place(.75, -3.6, 0); s.box.location.z = 3.3 - 1.2 * t; s.box.rotation_euler = (2 * t + .5, 1.5 * t, 1); s.crowd([(1.6, -6, 160), (-1.7, -7, 200)], look=(0, 40)); s.light(key=((-1.2, -5.5, 2.0), (0, -2.8, 3.0), 70), fill=((1.5, -5.8, 1.5), (0, -2.8, 2.6), 30, (170, 200, 235)))
        s.camera((.25, -6.1, .75 + .10 * t), (0, -2.75, 3.15 - .85 * t), 25, focus=(0, -3.0, 2.8), f=6.3, shake=.02, t=t)

    def s02(s, t):   # the floor rushes up and stops
        s.only(); u = min(1, t / .62); z = 4.6 * (1 - u ** 1.5) + .30; r = math.exp(-max(0, t - .62) * 7) * (t > .62); s.camera((.05, -4.2, z + .05 * r * math.sin(30 * t)), (0, -4.45, 0), 24, roll=-28 * (1 - u), focus=(0, -4.45, 0), f=8, shake=.03 * (t < .62), t=t); s.light(key=((1.5, -3.4, 2), (0, -4.4, 0), 40))

    def s03(s, t):   # hovering a hand above the carpet
        b = .012 * math.sin(2.1 * t); s.crowd([(-2.6, -8.5, 160), (2.4, -9.5, 200)]); lk = S(t, 2.3, 2.6)
        for i, (w, x, y, z, yw) in enumerate((("max", .16, C[1] - .28, .40, 5), ("zoe", .04, C[1] - .42, .98, -4), ("pic", -.06, C[1] - .30, 1.62, 3))):
            s.act(w, (0, 0, 0), 0, look=(1.6, -1.6 + .9 * lk, 1.5 - (.5 if w == "pic" else 0) * lk + (.4 if w == "max" else 0) * lk), face=dict(open=.08, brow=(1, -.8), lid=(12, -8), autoblink=w == "zoe"), hands=lambda a: {q: (a.w((sd * .46, -.20, a.neckz + .02)), a.d((sd * .6, -.5, .5)), a.d((0, -1, 0)), "splay") for sd, q in ((-1, "R"), (1, "L"))}, feet={"R": ((-.12, .10, .16), 0, 30), "L": ((.12, .02, .06), 0, 30)}); s.tumble(w, (x, y, z + b * (1 + .2 * i)), 88, 0, yw, h=.95)
        s.place(.30, C[1] - .30, 2.12 + b); s.box.rotation_euler = (.10, .08, .5); s.light(key=((1.6, -5.6, 2.2), (-.2, C[1] - .4, .4), 60), fill=((1.8, -3.0, .8), (0, C[1] - .4, .4), 20, (170, 200, 235)), rim=((-2.2, -4.6, 2.0), (-.3, C[1] - .4, .4), 60, (190, 225, 255)))
        s.camera(mix((2.95, -4.95, .50), (2.65, -4.95, .46), S(t, 0, 3.1)), (-.1, C[1] - .42, 1.05), 25, focus=(0, C[1] - .4, .45), f=4.5, t=t)

    def s04(s, t):   # thud
        g = max(0, t - .10); zz = {"max": max(.17, .40 - 4.9 * g * g), "zoe": max(.42, .98 - 4.9 * g * g), "pic": max(.70, 1.62 - 4.9 * g * g)}; im = math.exp(-max(0, t - .32) * 6) * (t > .32)
        for w, x, y, yw in (("max", .16, C[1] - .28, 5), ("zoe", .04, C[1] - .42, -4), ("pic", -.06, C[1] - .30, 3)):
            s.act(w, (0, 0, 0), 0, look=(1.6, -1.2, 1.4), face=dict(open=.25 * (t < .4), brow=(.6, -.6), lid=(4, -4), blink=float(S(t, .28, .34)), autoblink=False), hands=lambda a: {q: (a.w((sd * .46, -.20 + .12 * im, a.neckz + .02)), a.d((sd * .6, -.3, .6)), a.d((0, -1, 0)), "splay") for sd, q in ((-1, "R"), (1, "L"))}, feet={"R": ((-.12, .10 - .1 * S(t, .2, .4), .10), 0, 30), "L": ((.12, .02, .06), 0, 30)}); s.tumble(w, (x, y, zz[w] + .02 * im * abs(math.sin(22 * t))), 88, 0, yw)
        s.place(.30, C[1] - .30, 2.12 + .5 * S(t, .2, .9)); s.box.rotation_euler = (3 * S(t, .2, 1), .08, .5 + 2 * t); s.light(key=((1.6, -5.6, 2.2), (-.2, C[1] - .4, .4), 60), fill=((1.8, -3.0, .8), (0, C[1] - .4, .4), 20, (170, 200, 235)), rim=((-2.2, -4.6, 2.0), (-.3, C[1] - .4, .4), 60, (190, 225, 255)))
        s.camera((2.65, -4.95, .46), (-.1, C[1] - .42, 1.05), 25, focus=(0, C[1] - .4, .45), f=4.5, shake=.05 * im, t=t)

    def s05(s, t):   # Pickett stands up under his box
        y = -4.2; dr = min(1, max(0, t / .16)); s.act("zoe", (-.62, y + .75, 0), 6, look=(-.1, y - 2, 1.5), face=dict(brow=(.2, .4), squint=.4)); s.act("max", (.66, y + .80, 0), -6, look=(0, y, 1.5), face=UP)
        s.pick((0, y, 0), 0, look=mix((0, y - .5, .95), (.1, y - 3, 1.7), S(t, 1.6, 1.9)), face=dict(brow=(.7, -.5), smile=.75 * S(t, .9, 1.3)), dz=.05 * (1 - dr) - .03 * bump(t, .22, .08), crouch=.05 * bump(t, .22, .12), blink=(.9,)); s.crowd([(-1.7, y + 3.0, 180), (1.8, y + 2.6, 180)]); s.soft(0, y, 1.6)
        s.camera(mix((.12, y - 2.25, 1.38), (.08, y - 2.05, 1.42), S(t, 0, 2.5)), (0, y, 1.42), 46, focus=(0, y - .15, 1.62), f=2.2, t=t)

    def s06(s, t):   # their elevator hangs from the ceiling, five metres up
        y = -4.3; dq = (0, 0, 4.4); s.act("max", (-.42, y, 0), 176, look=dq); s.act("zoe", (.42, y - .10, 0), 184, look=dq); s.A["pic"].show(False); s.tree(s.box, False); s.sets.glow(s.doorm, 2.2 + .5 * math.sin(t * 23) * (math.sin(t * 7) > .3)); s.light(key=((1.8, -4.0, 2.6), (0, y, 1.4), 26), fill=((0, -1.4, 3.0), (0, 0, 4.2), 60, (255, 214, 160)))
        s.camera(mix((0, y - 2.0, .75), (0, y - 1.7, .95), S(t, 0, 2.4)), mix((0, y + 1, 1.75), (0, 0, 3.15), S(t, .2, 1.8)), 27, focus=mix((0, y, 1.5), (0, 0, 4.4), S(t, .4, 1.3)), f=4.0, t=t)

    def trio(s, y, look, t, F=None, tr=0.0):
        F = F or UP; s.act("max", (-.44, y - .05, 0), 4, look=look, face=F, tremble=tr); s.act("zoe", (.44, y, 0), -4, look=look, face={**F, "brow": (.4, .1)}, tremble=tr * .5); s.pick((0, y + .52, 0), 0, look=look, face={**F, "brow": (.9, -.9)}, dz=.05, tremble=tr)

    def s07(s, t):
        y = -4.2; k = S(t, 2.85, 3.1); a = mix((.3, y - 3, 1.5), (-2.6, y - 2.2, 1.7), k); s.trio(y, mix(mix((-.3, y - .8, 1.5), (.40, y - .6, 1.5), S(t, .2, .5)), a, k), t, dict(brow=(.3 + .6 * k, .1 - .7 * k), lid=(2 + 6 * k, -2 - 3 * k)))
        s.act("zoe", (.44, y, 0), -4, look=mix(mix((-1.6, y - 3, 1.5), (1.6, y - 3, 1.7), S(t, .9, 1.6)), a, k), face=dict(brow=(.35 + .4 * k, .3 - .5 * k), lid=(3 + 5 * k, -2)), hands=lambda q: {"R": (q.w((-.36, -.26, .24)), q.d((-.7, -.6, .25)), q.d((-.1, -.6, -.9)), "splay")}); s.soft(0, y, 1.5)
        s.camera(mix((.05, y - 2.55, 1.36), (.05, y - 2.25, 1.40), S(t, 0, 3.6)), (0, y, 1.36), 40, focus=(.2, y - .1, 1.5), f=2.5, t=t)

    def s08(s, t):   # surrounded
        y = -4.4; s.trio(y, (.5, y - 2, 1.7), t, tr=.5); s.crowd(s.ring((0, y), 1.85, a0=.35), look=(0, 4)); s.light(key=((-1.4, y - 2.4, 3.4), (0, y, 1.0), 60), rim=((1.8, y + 2.2, 3.2), (0, y, 1), 60, (190, 225, 255)))
        s.camera(mix((.6, y - 3.8, 4.25), (.35, y - 3.3, 3.9), S(t, 0, 2.1)), (0, y - .05, .75), 26, roll=-5 + 3 * S(t, 0, 2.1), focus=(0, y, 1.2), f=6.3, t=t)

    def s08b(s, t):   # a face without a face, tilting its head
        y = -4.4; s.only(); s.crowd([(0, y, 0), (.75, y + 1.0, 10), (-.8, y + 1.2, -10)], look=(16 * S(t, .15, .8), -6)); s.hall.G[0].hd.rotation_euler = (rad(4), rad(-20 * S(t, .15, .9)), 0); s.soft(0, y, 1.7, .8); s.camera(mix((.05, y - 1.25, 1.66), (.02, y - .95, 1.68), S(t, 0, 1.3)), (0, y, 1.66), 50, focus=(0, y - .12, 1.68), f=2.2, t=t)

    def s09(s, t):   # over a faceless shoulder
        y = -4.4; s.act("max", (-.22, y, 0), 4, look=(.5, y - 1.7, 1.66), face=dict(brow=(1, -.9), lid=(9, -6)), tremble=.6, shrug=.6); s.act("zoe", (.40, y + .12, 0), -10, look=mix((.5, y - 1.7, 1.66), (-.22, y, 1.45), S(t, 2.3, 2.6)), face=dict(brow=(.4, .1), lid=(4, -3))); s.pick((.06, y + .8, 0), 0, look=(-1.5, y - 2, 1.7), face=dict(brow=(1, -1)), dz=.05)
        P = s.ring((0, y), 2.2, a0=.35); P[0] = (.72, y - 1.30, 150); P[1] = (-1.9, y + 1.9, -140); s.crowd(P); s.soft(-.1, y, 1.5, .9)
        s.camera(mix((.30, y - 2.30, 1.56), (.18, y - 2.05, 1.54), S(t, 0, 3.0)), (.02, y, 1.42), 40, focus=(-.2, y - .15, 1.45), f=2.0, t=t)

    def s10(s, t):
        y = -4.4; k = S(t, .95, 1.15); s.act("max", (-.26, y, 0), 4 + 26 * k, look=mix((.0, y - 1.7, 1.7), (.32, y - .45, 1.55), k), face=dict(brow=(.9, -.4 + .7 * k), lid=(8, -5), browl=.5 * k)); s.act("zoe", (.34, y + .03, 0), -6, look=mix((-.26, y, 1.5), (.0, y - 2.2, 1.6), S(t, .55, .8)), face=dict(brow=(.1, .75), squint=.45), blink=(1.9,)); s.pick((.03, y + .9, 0), 0, look=(1.5, y - 2, 1.7), face=dict(brow=(1, -1)), dz=.05)
        P = s.ring((0, y), 2.3, a0=.35); P[0] = (3, y + 3, 0); s.crowd(P); s.soft(0, y, 1.5); s.camera(mix((.02, y - 1.75, 1.50), (.02, y - 1.62, 1.50), S(t, 0, 2.4)), (.03, y, 1.44), 37, focus=(.0, y - .14, 1.48), f=2.2, t=t)

    def s11(s, t):   # the crowd opens an aisle to the reception
        y = -5.0; u = S(t, .5, 2.2); P0 = [(-.5, -7.4), (.55, -7.7), (-.3, -8.4), (.35, -8.9), (-1.2, -7.6), (1.3, -8.2), (-1.3, -9.0), (1.2, -9.5), (0, -9.7)]; P1 = [(-1.45, -7.2), (1.45, -7.3), (-1.5, -8.2), (1.5, -8.6), (-1.75, -6.4), (1.8, -7.9), (-1.6, -9.3), (1.6, -9.6), (1.65, -6.3)]
        s.crowd([(*mix(a, b, u), (180 + (-90 if b[0] > 0 else 90) * u) if u < 1 else (90 if b[0] > 0 else -90) + 0) if False else (*mix(a, b, u), 180 + (90 if b[0] < 0 else -90) * u) for a, b in zip(P0, P1)], step=.8 * math.sin(math.pi * u), ph=9 * u, look=(0, 2))
        s.act("max", (-.50, y, 0), 2, look=(0, DESK, 1.4)); s.act("zoe", (.50, y - .05, 0), -2, look=(0, DESK, 1.4)); s.A["pic"].show(False); s.tree(s.box, False); g = S(t, 1.2, 2.4); s.lampp.data.energy = 14 * (.3 + .7 * g); s.sets.glow(s.lampg, .5 + 1.5 * g); s.light(key=((0, DESK + 2.4, 3.6), (0, DESK, 1.0), 12 + 60 * g), fill=((1.6, y + 1.5, 2.6), (0, y, 1.4), 24)); s.chand(1, 1, .55, .4)
        s.camera(mix((0, y + 2.0, 1.35), (0, y + 1.1, 1.38), S(t, .2, 4)), mix((0, DESK, 1.15), (0, DESK, 1.30), S(t, 0, 4)), 32, focus=mix((0, y, 1.4), (0, DESK, 1.3), S(t, .6, 1.6)), f=3.2, t=t)

    BK = (-.157, DESK + .13, TOP + .04)   # the written page

    def s12(s, t):   # names write themselves
        s.only(); k = min(15, int(16 * min(1, max(0, (t - .35) / 2.3)))); [setattr(p, "hide_render", i != k) for i, p in enumerate(s.pg)]; u = S(t, .1, 3.0); s.light(key=((.5, DESK + .5, TOP + 1.0), s.BK, 7, (255, 210, 150)), rim=((-.8, DESK - .3, TOP + .8), s.BK, 5, (170, 200, 235))); s.chand(.4, .4, .4, .4)
        s.camera(mix((-.105, DESK + .52, TOP + .50), (-.12, DESK + .44, TOP + .38), u), mix((-.105, DESK + .19, TOP + .04), (-.12, DESK + .235, TOP + .04), u), 38, focus=(-.155, DESK + .23, TOP + .04), f=5.6, t=t)

    def read(s, t, zl, F, ml=None, pl=None):   # the three behind the desk edge, seen from the reception side
        y = DESK + .86; s.unseen(s.screen); b = (-.1, DESK + .15, 1.1); s.act("zoe", (.20, y, 0), 4, look=zl, face=F, lean=9); s.act("max", (-.42, y + .06, 0), -8, look=ml or b, face=dict(brow=(.8, -.7), lid=(5, -4)), lean=7); s.pick((.72, y + .62, 0), -6, look=pl or (-.1, DESK, 1.2), face=dict(brow=(.8, -.7)), dz=.05)
        s.crowd([(-1.3, y + 2.4, 0), (-.45, y + 3.0, 0), (.4, y + 2.7, 0), (1.35, y + 2.3, 0), (-2.0, y + 3.4, 0), (2.1, y + 3.5, 0)]); s.lampp.data.energy = 9; s.sets.glow(s.lampg, 1.6); s.light(key=((-1.0, DESK - .9, 2.3), (0, y, 1.45), 26, (255, 206, 150)), fill=((1.2, DESK - 1.2, 1.7), (0, y, 1.4), 12, (170, 200, 235)), rim=((1.0, y + 1.5, 2.7), (0, y, 1.4), 45, (190, 225, 255)))

    def s13(s, t):
        b = (-.1, DESK + .15, 1.1); s.read(t, mix(b, (-.42, DESK + .9, 1.48), S(t, 1.7, 2.0)), dict(brow=(.35, .15), lid=(4, -2)), ml=mix(b, (.2, DESK + .8, 1.5), S(t, 1.9, 2.2)))
        s.camera(mix((.02, DESK - 1.0, 1.50), (.05, DESK - .84, 1.50), S(t, 0, 2.8)), (-.02, DESK + .9, 1.46), 37, focus=(.18, DESK + .70, 1.5), f=2.0, t=t)

    def s14(s, t):   # the oldest line in the book
        s.only(); [setattr(p, "hide_render", i != 15) for i, p in enumerate(s.pg)]; u = .72 * S(t, 0, 1.6);   # further in cuts the name off
        s.light(key=((.5, DESK + .4, TOP + 1.0), s.BK, 7, (255, 210, 150)), rim=((-.8, DESK - .3, TOP + .8), s.BK, 5, (170, 200, 235))); s.chand(.4, .4, .4, .4)
        s.camera(mix((-.12, DESK + .40, TOP + .44), (-.13, DESK + .22, TOP + .33), u), mix((-.12, DESK + .14, TOP + .04), (-.13, DESK + .045, TOP + .04), u), 41, focus=(-.155, DESK + .03, TOP + .04), f=5.6, t=t)

    def s15(s, t):   # all eyes on Pickett
        y = DESK + 1.1; s.unseen(s.screen); pk = (.05, y + .1, 1.72); up = (0, SCREEN, 2.4); r = S(t, 1.72, 1.95); s.act("zoe", (.55, y - .05, 0), 24, look=mix(pk, up, r), face=dict(brow=(.4, .3), squint=.2)); s.act("max", (-.55, y - .02, 0), -24, look=mix(pk, up, r), face=dict(brow=(.8, -.3), lid=(4, -3))); s.pick((.0, y + .22, 0), 0, look=mix(mix((.55, y - .3, 1.5), (-.55, y - .3, 1.45), S(t, .8, 1.1)), up, r), face=dict(brow=(1, -1), lid=(7, -5), smile=-.3), dz=.05, blink=(.75,), shrug=.7 * S(t, .3, .6))
        s.crowd([(-1.3, y + 2.4, 0), (-.45, y + 3.0, 0), (.5, y + 2.8, 0), (1.35, y + 2.3, 0)]); s.lampp.data.energy = 9; s.light(key=((-1.0, DESK - .9, 2.4), (0, y, 1.5), 32, (255, 206, 150)), fill=((1.2, DESK - 1.0, 1.7), (0, y, 1.4), 14, (170, 200, 235)), rim=((1.0, y + 1.6, 2.8), (0, y, 1.5), 50, (190, 225, 255)), extra=((0, SCREEN + .5, 3.0), (0, y, 1.6), 26 * r, (255, 214, 150)))
        s.camera(mix((0, DESK - 1.15, 1.56), (0, DESK - 1.0, 1.56), S(t, 0, 2.2)), (0, y, 1.50), 34, focus=(0, y + .05, 1.62), f=2.4, t=t)

    def s16(s, t):   # the portrait
        s.only(); f = 1 if t > .22 or math.sin(t * 60) > .3 else .15; s.portrait(f * (.4 + .6 * S(t, 0, .4))); s.chand(.5, .4, .25, .2); s.light(fill=((.8, DESK + 2, 2.2), (0, SCREEN, 2), 14, (170, 200, 235))); u = S(t, .0, 2.8)
        s.camera(mix((0, DESK + 1.7, 1.45), (0, DESK + .15, 2.02), u), mix((0, SCREEN, 1.75), (0, SCREEN, 2.0), u), 40, focus=(0, SCREEN + .1, 2.1), f=5.6, t=t)

    def s17(s, t):
        y = DESK + 1.3; s.unseen(s.screen); s.act("zoe", (.72, y + .40, 0), 10, look=(0, y, 1.7), face=UP); s.act("max", (-.66, y + .40, 0), -10, look=(0, y, 1.7), face=UP); s.pick((0, y, 0), 0, look=mix((0, SCREEN, 2.35), (.2, SCREEN, 1.9), S(t, 1.0, 1.3)), face=dict(brow=(1, -1), lid=(11, -7), smile=-.4), dz=.05, tremble=1.1, shrug=.7, hk=.6); s.crowd([(-1.2, y + 2.4, 0), (.9, y + 2.8, 0)])
        s.light(key=((-.5, SCREEN + .6, 2.9), (0, y, 1.6), 46, (255, 206, 146)), fill=((1.2, DESK - .8, 1.5), (0, y, 1.5), 12, (150, 190, 235)), rim=((1.0, y + 1.5, 2.8), (0, y, 1.6), 50, (190, 225, 255))); s.camera(mix((.03, y - 1.55, 1.60), (.02, y - 1.38, 1.62), S(t, 0, 2.0)), (0, y, 1.61), 58, focus=(0, y - .16, 1.64), f=1.9, t=t)

    def s18(s, t):   # everyone bows
        y = DESK + 1.75; up = (0, SCREEN, 2.3); s.act("max", (-.62, y + .1, 0), 0 - 150 * S(t, .5, .9), look=mix(up, (-1.5, y + 2, 1.5), S(t, .45, .8)), face=UP); s.act("zoe", (.62, y + .05, 0), 150 * S(t, .6, 1.0), look=mix(up, (1.5, y + 2, 1.5), S(t, .55, .9)), face=UP); s.pick((0, y - .05, 0), 0, look=up, dz=.05, tremble=.8)
        P = [(-1.15, y + 1.7, 0), (1.15, y + 1.75, 0), (-.40, y + 2.3, 0), (.45, y + 2.35, 0), (-1.7, y + 2.6, 0), (1.75, y + 2.7, 0), (-1.0, y + 3.2, 0), (1.05, y + 3.3, 0), (.0, y + 3.6, 0)]; s.crowd(P, bow=[S(t, .35 + .05 * (i % 3), 1.15 + .05 * (i % 3)) for i in range(9)]); s.portrait(1); s.chand(.8, .8, .5, .4)
        s.light(key=((0, SCREEN + 1.4, 4.2), (0, y + 1.0, 1.0), 90, (255, 214, 160)), rim=((2.4, y + 4.5, 3.6), (0, y + 1.5, 1), 70, (190, 225, 255))); s.camera(mix((.0, y + 6.2, 3.15), (0, y + 5.3, 2.8), S(t, 0, 3.2)), (0, y - .6, 1.40), 31, focus=(0, y, 1.5), f=5.0, t=t)

    def s19(s, t):   # push into his eyes
        y = DESK + 1.3; s.unseen(s.screen); s.only("pic"); s.tree(s.box, False); s.pick((0, y, 0), 0, look=(0, y - 2, 1.68), face=dict(brow=(1, -1), lid=(13, -9), smile=-.45, open=.12 * S(t, .3, .8), autoblink=False), dz=.05, tremble=1.2, shrug=.8); s.crowd([(-.75, y + 1.5, 0), (.75, y + 1.6, 0), (0, y + 2.6, 0), (-1.6, y + 2.6, 0), (1.6, y + 2.6, 0)], bow=1 - S(t, .25, .8)); s.chand(.5, .5, .3, .2)
        s.light(key=((-.4, y - 1.6, 2.6), (0, y, 1.6), 34, (255, 206, 146)), fill=((1.0, y - 1.6, 1.3), (0, y, 1.5), 12, (150, 190, 235)), rim=((.8, y + 1.5, 2.6), (0, y, 1.6), 60, (190, 225, 255))); s.camera(mix((0, y - 1.75, 1.64), (0, y - 1.05, 1.66), S(t, 0, 1.3) ** .8), (0, y, 1.64), 50, focus=(0, y - .16, 1.66), f=2.2, shake=.004, t=t)


if __name__ == "__main__": film.main(E, Ep)

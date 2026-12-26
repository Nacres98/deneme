"""Episode 3 "Who Ordered the Pizza?", shot by shot. Hall space: floor z=0, entrance wall y=0, reception at y=-12; yaw 0 faces -Y."""
import sys; from pathlib import Path
E = Path(__file__).resolve().parent; sys.path.insert(0, str(E.parents[1]))
from film import *   # noqa
import film
UP = dict(brow=(.9, -.6), lid=(7, -5)); Y = DESK + .98; WARM = (255, 206, 150); COOL = (170, 200, 235)


class Ep(film.Film):
    def back(s, n=6): s.crowd([(-1.3, Y + 2.4, 0), (1.35, Y + 2.3, 0), (-.45, Y + 3.1, 0), (.5, Y + 2.9, 0), (-2.0, Y + 3.4, 0), (2.1, Y + 3.5, 0)][:n], look=(0, 2))

    def desk_light(s, x=0, k=1.0, z=1.5):   # faces seen from behind the desk
        s.unseen(s.screen); s.lampp.data.energy = 9; s.sets.glow(s.lampg, 1.5); s.light(key=((x - 1.0, DESK - .9, 2.4), (x, Y, z), 30 * k, WARM), fill=((x + 1.2, DESK - 1.1, 1.7), (x, Y, z - .1), 13 * k, COOL), rim=((x + 1.0, Y + 1.5, 2.8), (x, Y, z), 48, (190, 225, 255)))

    def s01(s, t):
        s.act("max", (-.10, Y, 0), 4, look=mix((0, SCREEN, 2.3), (.50, Y - .5, 1.70), S(t, .75, 1.0)), face=dict(brow=(1, -.5), lid=(10, -6), browl=.4 * S(t, .8, 1)), lean=4, blink=(.8,)); s.act("zoe", (-.62, Y + .55, 0), -10, look=(.4, Y + .3, 1.7), face=dict(brow=(.4, .3), squint=.2)); s.pick((.58, Y + .45, 0), 6, look=(0, SCREEN, 2.3), face=dict(brow=(1, -1), lid=(8, -5)), dz=.05); s.back(); s.desk_light(-.1)
        s.camera(mix((-.05, Y - 1.75, 1.47), (-.05, Y - 1.58, 1.47), S(t, 0, 1.8)), (-.06, Y, 1.42), 42, focus=(-.1, Y - .15, 1.45), f=2.0, t=t)

    def s02(s, t):
        k = S(t, 1.0, 1.25); s.pick((0, Y + .1, 0), 0, look=mix((-.6, Y - .5, 1.5), (.6, Y - .5, 1.55), k), face=dict(brow=(.95, -.9), lid=(9, -6), smile=-.2), flat=True, dz=.05 + .06 * bump(t, 1.55, .25), shrug=1.0 * S(t, .1, .3), tremble=.7, tilt=4 * math.sin(t * 5)); s.act("max", (-.66, Y + .15, 0), 30, look=(0, Y, 1.7), face=UP); s.act("zoe", (.68, Y + .2, 0), -30, look=(0, Y, 1.7), face=dict(brow=(.1, .5), squint=.4)); s.back(4); s.desk_light(0, 1, 1.6)
        s.camera(mix((0, Y - 1.9, 1.52), (0, Y - 1.75, 1.54), S(t, 0, 2.5)), (0, Y, 1.52), 38, focus=(0, Y - .05, 1.64), f=2.4, t=t)

    def s03(s, t):   # Zoe looks from him down to the box
        k = S(t, 1.15, 1.4); s.pick((-.52, Y + .22, 0), 22, look=mix((.3, Y, 1.55), (-.45, Y - .2, 1.0), S(t, 1.6, 1.9)), face=UP, dz=.05, flat=True); s.act("max", (.66, Y + .62, 0), -10, look=(0, Y, 1.4), face=UP); s.act("zoe", (.16, Y, 0), -24, look=mix((-.5, Y + .15, 1.72), (-.42, Y - .22, 1.05), k), face=dict(brow=(-.1, .65), browl=.9 * S(t, .5, .8), squint=.5, smile=-.2), blink=(1.2,), hands=lambda a: {"R": (mix((.10, Y - .30, .98), (-.10, Y - .33, 1.14), S(t, 1.0, 1.3)), a.d((-.55, -.9, .10)), a.d((-.1, 0, -1)), "point")}); s.back(4); s.desk_light(.05)
        s.camera(mix((.02, Y - 1.65, 1.50), (.0, Y - 1.5, 1.49), S(t, 0, 2.4)), (.03, Y, 1.42), 38, focus=(.14, Y - .15, 1.5), f=2.2, t=t)

    def s04(s, t):   # the receipt
        s.rec.hide_render = False; s.pick((0, Y + .1, 0), 0, look=(0, Y - .3, 1.0), dz=.05, flat=True); s.act("max", (-1.2, Y + .5, 0), 0); s.act("zoe", (1.2, Y + .5, 0), 0); s.light(key=((-.5, Y - .9, 2.0), (0, Y - .33, 1.08), 11, WARM), fill=((.7, Y - .9, 1.7), (0, Y - .33, 1.08), 4, COOL)); s.unseen(s.screen); s.unseen(s.desk); u = S(t, 0, 2.7); c = (0, Y - .355, 1.07)
        s.camera(mix((0, Y - .86, 1.62), (0, Y - .72, 1.52), u), mix((0, Y - .33, 1.07), (0, Y - .375, 1.07), u), 37, focus=c, f=5.0, t=t)

    def s05(s, t):   # his face while he reads the year
        k = S(t, 1.45, 1.75); s.pick((0, Y + .1, 0), 0, look=mix((0, Y - .3, 1.0), (.2, Y - 2, 1.65), k), face=dict(brow=(.6 + .4 * k, -.7), lid=(3 + 7 * k, -4)), dz=.05, flat=True, tremble=.4 + .5 * k); s.act("max", (-.50, Y + .20, 0), 24, look=mix((0, Y - .3, 1.0), (0, Y, 1.75), k), face=UP); s.act("zoe", (.52, Y + .26, 0), -24, look=mix((0, Y - .3, 1.0), (0, Y, 1.75), k), face=dict(brow=(.6, .1))); s.back(4); s.desk_light(0, 1, 1.6); s.rec.hide_render = False
        s.camera(mix((0, Y - 1.75, 1.52), (0, Y - 1.5, 1.56), S(t, 0, 2.6)), (0, Y, 1.55), 38, focus=(0, Y - .05, 1.64), f=2.2, t=t)

    def ondesk(s, op=0.0):
        s.tree(s.box, False); s.tree(s.obox, True); s.gold.visible_camera = False; s.gold.hide_render = op < .02; s.gold.data.energy = 5 * op; s.lid.rotation_euler = (rad(118 * op), 0, 0); s.ocap.scale = (.92, .92, .46 + .34 * op); s.tree(s.book, False)

    def s06(s, t):
        s.ondesk(); y = DESK + .92; b = (0, DESK + .16, 1.12); s.act("max", (-.02, y, 0), 0, look=mix(b, (.4, y - .45, 1.6), S(t, .55, .75) - S(t, 1.1, 1.3)), face=dict(brow=(.5, -.1), lid=(4, -3)), lean=9, hands=lambda a: {"R": (mix((-.17, DESK + .50, 1.19), (-.08, DESK + .46, 1.17), S(t, .7, 1.5)), (.1, -1, -.10), (0, 0, -1), "relax")}); s.act("zoe", (-.56, y + .22, 0), -14, look=b, face=dict(brow=(.5, .1)), lean=6); s.act("pic", (.52, y + .38, 0), 14, look=b, face=dict(brow=(1, -1), lid=(7, -5))); s.back(4); s.desk_light(0)
        s.camera(mix((.04, DESK - .95, 1.44), (.03, DESK - .78, 1.44), S(t, 0, 1.6)), (-.02, y, 1.38), 38, focus=(0, y - .2, 1.42), f=2.4, t=t)

    def s07(s, t):   # the lid opens: no pizza
        op = S(t, .35, 1.75); s.ondesk(op); y = DESK + .92; a = rad(118 * op); hx = (0, DESK + .16 - .2 + .40 * math.cos(a) + .06, TOP + .10 + .40 * math.sin(a)); r = S(t, 1.0, 1.4)
        s.only("max"); s.tree(s.box, False); s.act("max", (.06, DESK + 1.05, 0), 0, look=(0, DESK, 1.1), hands=lambda q: {"R": (mix(hx, (-.35, DESK + .72, 1.05), r), (.2, -1, .2), (0, .25, -1), "grip")}); s.unseen(s.A["max"].master); [setattr(o, "visible_camera", True) for h in ("hR", "aR", "cR") for o in [s.A["max"].limb[h].o] + list(s.A["max"].limb[h].o.children_recursive)]; s.lampp.data.energy = 6; s.light(key=((-.9, DESK + .9, 2.2), (0, DESK + .16, 1.1), 7, WARM), rim=((.9, DESK - .5, 2.0), (0, DESK + .16, 1.1), 10, COOL)); s.chand(.4, .4, .3, .2)
        s.camera(mix((.05, DESK + .92, 1.80), (.0, DESK + .60, 1.70), S(t, .3, 2.8)), mix((0, DESK + .10, 1.16), (.0, DESK + .15, 1.13), S(t, 0, 2.0)), 40, focus=(0, DESK + .18, 1.14), f=4.5, t=t)

    def three(s, t, b, F, op=1.0, k=1.0):
        y = DESK + .90; s.ondesk(op); s.tree(s.obox, False); s.act("max", (-.42, y, 0), -8, look=b, face=F, lean=8); s.act("zoe", (.44, y, 0), 8, look=b, face={**F, "brow": (.5, .2)}, lean=8); s.act("pic", (.0, y + .40, 0), 0, look=b, face={**F, "brow": (1, -1)}, lean=5); s.back(4); s.desk_light(0, .55); s.L["extra"].hide_render = False; s.light(key=((-1.0, DESK - .9, 2.4), (0, y, 1.5), 14, WARM), fill=((1.2, DESK - 1.1, 1.7), (0, y, 1.4), 7, COOL), rim=((1.0, y + 1.5, 2.8), (0, y, 1.5), 48, (190, 225, 255)), extra=((0, DESK + .10, 1.16), (0, y + .1, 1.6), 9 * k, (255, 170, 66)))

    def s08(s, t):
        b = (0, DESK + .16, 1.14); s.three(t, b, dict(brow=(.9, -.4), lid=(7, -5), open=.05)); s.camera(mix((0, DESK - .75, 1.36), (0, DESK - .62, 1.38), S(t, 0, 1.8)), (0, DESK + 1.0, 1.44), 31, focus=(0, DESK + .8, 1.5), f=2.8, t=t)

    def s09(s, t):   # he lifts the key; his hand knows it
        s.three(t, (0, DESK + .2, 1.45), dict(brow=(.7, -.5), lid=(5, -4)), k=.7); y = DESK + .90; u = S(t, .05, .9); p = V3(*mix((.16, DESK + .66, 1.16), (.23, DESK + .64, 1.40), u)); s.act("pic", (0, y + .22, 0), 0, look=tuple(p + V3(-.04, -.12, .0)), face=dict(brow=(.8, -.9), lid=(8, -5)), tremble=.5, hands=lambda a: {"L": (p, (-.35, -1, .25), (-1, .35, 0), (.62, .66, .72, .76, .55), (.8, .3, -1))})
        s.act("max", (-.50, y + .16, 0), -8, look=tuple(p), face=UP); s.act("zoe", (.52, y + .16, 0), 8, look=tuple(p), face=UP); kk = s.key; kk.parent = None; kk.location = tuple(V3(*s.A["pic"].limb["hL"].o.matrix_basis.translation) + V3(-.045, -.105, -.075)); kk.rotation_euler = (rad(90), rad(12 * math.sin(3 * t) * (1 - .5 * u)), rad(-15)); kk.scale = (1.35,) * 3; s.tree(kk, True)
        s.camera(mix((0, DESK - .62, 1.45), (0, DESK - .48, 1.53), S(t, 0, 2.6)), (.0, DESK + .9, 1.55), 34, focus=mix(tuple(p), (0, y, 1.62), S(t, 1.2, 1.7)), f=2.8, t=t)

    def s10(s, t):   # "the children may stay": every blank face turns to the kids
        y = -8.6; k = S(t, .75, 1.0); s.act("max", (-.27, y, 0), 180, look=(0, y + 2, 1.6)); s.act("zoe", (.27, y - .02, 0), 180, look=(0, y + 2, 1.6)); s.A["pic"].show(False); s.tree(s.box, False); P = [(-.95, y + 1.7, -160), (.95, y + 1.75, 165), (-.32, y + 2.1, -170), (.36, y + 2.15, 170), (-1.6, y + 2.3, 150), (1.6, y + 2.4, 200), (-.75, y + 3.0, 175), (.8, y + 3.1, 185), (0, y + 3.3, 180)]
        P = [(a, b, 180 + (0 - 180) * 1 + (c - 180) * (1 - k) * 1.6 + 70 * (1 if a > 0 else -1) * (1 - k)) for a, b, c in P]; s.crowd(P, look=(0, 0)); s.light(key=((-1.2, y - .4, 2.8), (0, y + 2.2, 1.5), 60, WARM), rim=((1.6, y + 4.2, 3.2), (0, y + 1, 1.4), 60, (190, 225, 255))); s.camera(mix((0, y - 1.75, 1.66), (0, y - 1.45, 1.66), S(t, 0, 2.4)), (0, y + 2, 1.50), 34, focus=(0, y + 1.9, 1.6), f=2.8, t=t)

    def s11(s, t):   # Zoe steps in front of her brother
        k = S(t, .0, .35); y = -8.8; s.act("max", (-.24, y + .42, 0), 10, look=(.3, y - 2, 1.7), face=dict(brow=(1, -.9), lid=(8, -5)), tremble=.4); s.act("zoe", (.24 - .16 * k, y, 0), -6, look=(.1, y - 2.2, 1.68), face=dict(brow=(-.45, 1.0), squint=.35, smile=-.35), hk=.8, hands=lambda a: {"R": (a.w((-.40, .02, .16)), a.d((-.6, -.5, .2)), a.d((-.2, 1, 0)), "splay"), "L": (a.w((.36, .00, .14)), a.d((.6, -.4, -.2)), a.d((.2, 1, 0)), "splay")}); s.act("pic", (.52, y + .85, 0), -6, look=(.1, y, 1.6), face=UP); s.crowd([(-1.0, y + 2.6, 180), (1.4, y + 2.8, 180)]); s.light(key=((-1.2, y - 1.6, 2.5), (0, y, 1.5), 46, WARM), fill=((1.3, y - 1.8, 1.6), (0, y, 1.4), 15, COOL), rim=((1.0, y + 1.6, 2.7), (0, y, 1.5), 55, (190, 225, 255)))
        s.camera(mix((.04, y - 1.75, 1.44), (.03, y - 1.52, 1.46), S(t, 0, 2.0)), (.05, y, 1.44), 40, focus=(.08, y - .15, 1.5), f=2.0, t=t)

    def s12(s, t):   # one minute to midnight
        s.only(); tick = min(1, (t * 1.0) % 1 / .08); s.time(11, 59 + .0); s.mh.rotation_euler[1] += rad(1.2 * math.sin(min(1, (t % 1) / .15) * math.pi) * (t % 1 < .15)); s.sets.glow(s.ckm, .35); s.portrait(.25); s.chand(.7, .6, .4, .2); s.light(key=((1.4, SCREEN + 2.4, 3.0), (0, SCREEN, 3.7), 34, WARM)); s.camera(mix((0, SCREEN + 3.0, 1.9), (0, SCREEN + 1.75, 3.15), S(t, 0, 3.3)), mix((0, SCREEN, 3.2), (0, SCREEN, 3.74), S(t, 0, 2.4)), 36, focus=(0, SCREEN + .1, 3.7), f=5.6, t=t)

    def s13(s, t):   # "forgotten": they look at the blank guests, and understand
        y = DESK + 1.5; c = (0, SCREEN, 3.78); k = S(t, 1.7, 2.0); F = dict(brow=(.8, -.6), lid=(6, -4)); s.act("max", (-.42, y - .02, 0), 4 - 40 * k, look=mix(c, (-1.3, y + 1.6, 1.6), k), face=F); s.act("zoe", (.44, y, 0), -4, look=mix(c, (-.42, y, 1.45), S(t, 2.5, 2.8)), face={**F, "brow": (.7, -.7 * k)}, blink=(2.45,)); s.act("pic", (.02, y + .5, 0), 0, look=mix(c, (0, y - .5, 1.2), S(t, 2.2, 2.5)), face={**F, "brow": (1, -1)}); s.unseen(s.screen); s.tree(s.box, False)
        s.crowd([(-1.02, y + 1.5, 10), (1.1, y + 1.7, -10), (-.45, y + 2.6, 0), (.5, y + 2.4, 0), (1.9, y + 2.8, -20), (-1.8, y + 2.7, 20)]); s.light(key=((-.8, y - 1.7, 3.0), (0, y, 1.5), 48, WARM), fill=((1.2, y - 1.9, 1.5), (0, y, 1.4), 12, COOL), rim=((1.0, y + 1.5, 2.8), (0, y, 1.5), 55, (190, 225, 255))); s.camera(mix((0, y - 2.1, 1.46), (0, y - 1.75, 1.50), S(t, 0, 3.5)), (0, y, 1.48), 29, focus=(0, y, 1.55), f=2.6, t=t)

    def s14(s, t):   # midnight
        s.only(); u = S(t, .22, .34); j = math.exp(-max(0, t - .35) * 5) * (t > .35); s.time(11, 59 + u); s.sets.glow(s.ckm, .35 + 1.2 * math.exp(-max(0, t - .35) * 2) * (t > .35)); s.chand(.6, .5, .3, .2); s.light(key=((.9, SCREEN + 1.6, 3.2), (0, SCREEN, 3.8), 18, WARM)); s.camera(mix((0, SCREEN + 1.25, 3.62), (0, SCREEN + 1.10, 3.66), S(t, 0, 1.9)), (0, SCREEN, 3.80), 36, focus=(0, SCREEN + .1, 3.8), f=5.6, shake=.03 * j, t=t)

    def s15(s, t):   # the lights die one after another, coming closer
        s.time(12, 0); y = -6.6; on = [t < 1.95, t < 1.45, t < .85, t < .15]; s.chand(*[1.0 if v else 0 for v in on]); n = sum(on) / 4; s.night(.15 + 2.6 * n); s.lampp.data.energy = 0; s.sets.glow(s.lampg, 0); s.act("max", (-.42, y, 0), 2, look=(0, -14, 3.5)); s.act("zoe", (.44, y - .05, 0), -2, look=(0, -14, 3.5)); s.act("pic", (0, y - .6, 0), 0, look=(0, -14, 3.5)); s.tree(s.box, False); s.crowd([(-1.6, -8.6, 0), (1.7, -9.2, 0), (-1.9, -10.6, 0), (1.9, -7.9, 0)])
        s.light(rim=((1.6, y - 3.4, 3.6), (0, y, 1.3), 60, (150, 200, 240)), fill=((-1.6, y + 1.6, 2.6), (0, y, 1.3), 8, (150, 200, 240))); s.camera(mix((0, y + 2.5, 1.30), (0, y + 2.15, 1.34), S(t, 0, 2.5)), mix((0, -12, 2.55), (0, -12, 2.75), S(t, 0, 2.5)), 26, focus=(0, -9, 2), f=5.0, t=t)

    def dark(s, x, y, z=1.5, k=1.0, side=-1):   # cold light after midnight, warm glow from the car above the door
        s.chand(0, 0, 0, 0); s.night(.35); s.lampp.data.energy = 0; s.sets.glow(s.lampg, 0); s.carl.data.energy = 120; s.light(key=((x + side * 1.2, y - 1.5, z + .9), (x, y, z), 26 * k, (186, 216, 246)), fill=((x - side * 1.3, y - 1.7, z), (x, y, z), 6 * k, (120, 170, 220)), rim=((x - side * .8, y + 1.5, z + 1.2), (x, y, z), 60 * k, (255, 200, 130)))

    def s16(s, t):
        y = -6.4; g = S(t, .5, 1.0); s.act("zoe", (0, y, 0), 0 - 60 * g, look=mix((0, y - 2, 1.6), (-1.4, y - .4, 1.5), S(t, .45, .7)), face=dict(brow=(.6, .4), lid=(9, -6), say=1.3), lean=8 * S(t, 0, .2)); s.act("max", (-.55, y + .35, 0), 6 - 90 * g, look=(0, y - 3, 2), face=UP); s.act("pic", (.58, y + .6, 0), -6, look=(0, y - 3, 2), face=UP); s.tree(s.box, False); s.dark(0, y); s.camera(mix((.02, y - 1.7, 1.48), (.02, y - 1.35, 1.50), S(t, 0, .8)), (0, y, 1.48), 40, focus=(0, y - .15, 1.5), f=2.2, shake=.006, t=t)

    def s17(s, t):   # running towards the camera
        s.time(12, 0); y0 = -10.2; v = 2.9; yc = y0 + v * t; F = dict(open=.28, brow=(.8, -.4), lid=(9, -6)); s.run("zoe", .42, yc + .30, t, 0, look=(.3, yc + 4, 1.6), face=F); s.run("max", -.42, yc, t, 1.9, look=(-.2, yc + 4, 1.6), face=F, amp=.95); s.run("pic", .02, yc - .75, t, 3.6, look=(0, yc + 4, 1.7), face={**F, "brow": (1, -1)}); s.tree(s.box, False)
        s.crowd([(-1.7, -9.8, 90), (1.8, -8.6, -90), (-1.8, -7.0, 90), (1.8, -5.6, -90), (-1.9, -4.2, 90), (1.9, -3.0, -90)], head=(0, yc, 1.0)); s.chand(0, 0, 0, 0); s.night(.35); s.lampp.data.energy = 0; s.light(key=((-1.2, yc + 2.8, 2.9), (0, yc, 1.4), 60, (255, 206, 146)), fill=((1.4, yc + 2.6, 1.4), (0, yc, 1.3), 14, (150, 200, 240)), rim=((1.2, yc - 2.4, 2.8), (0, yc, 1.3), 70, (150, 205, 255)))
        s.camera((.10 * math.sin(2 * t), yc + 2.9, 1.18), (0, yc, 1.22), 30, focus=(0, yc + .1, 1.4), f=3.5, shake=.014, t=t)

    def s18(s, t):   # from behind: heads turn after them, the elevator glows out of reach
        y0 = -6.4; v = 2.9; yc = y0 + v * t; s.run("zoe", .42, yc + .30, t + .4, 0, look=(0, 0, 4)); s.run("max", -.42, yc, t + .4, 1.9, look=(0, 0, 4), amp=.95); s.run("pic", .02, yc + 1.05, t + .4, 3.6, look=(0, 0, 4)); s.tree(s.box, False); s.crowd([(-1.35, -5.6, 90), (1.4, -4.9, -90), (-1.5, -3.6, 90), (1.55, -2.9, -90), (-1.6, -1.6, 90), (1.6, -1.2, -90)], head=(0, yc, S(t, .1, .6)))
        s.dark(0, yc); s.light(key=((0, -1.0, 4.6), (0, yc, 1.0), 90, (255, 206, 140)), fill=((-1.4, yc - 2.4, 2.4), (0, yc, 1.3), 18, (150, 200, 240))); s.camera((0, yc - 2.7, 1.15), (0, yc + 1.6, 1.95), 27, focus=(0, yc, 1.4), f=4.0, shake=.012, t=t)

    def s19(s, t):   # Zoe catches her breath
        y = -2.4; pant = .5 + .5 * math.sin(t * 11); s.act("pic", (-.62, y + .55, 0), 150, look=(0, 0, 4.3)); s.tree(s.box, False); s.A["max"].show(False); s.act("zoe", (.06, y, 0), 10, look=mix((-.3, y - .6, .9), (.05, y - 2, 1.52), S(t, .15, .4)), face=dict(brow=(.6, -.5), lid=(5, -3), open=.12 * pant), lean=11 + 3 * pant - 6 * S(t, .5, 1.2), crouch=.04 + .015 * pant, shrug=.5 * pant); s.dark(0, y); s.crowd([(1.5, -.7, 0)])
        s.camera(mix((.05, y - 1.62, 1.46), (.05, y - 1.48, 1.47), S(t, 0, 2.4)), (.06, y, 1.45), 48, focus=(.06, y - .2, 1.48), f=2.0, t=t)

    def s20(s, t):   # Max turns round. There is no mouth.
        y = -4.4; k = S(t, 1.05, 2.0); wob_ = 1.6 * bump(t, 1.0, .3); s.A["zoe"].show(False); s.A["pic"].show(False); s.tree(s.box, False); yw = 178 - 170 * k; hd = mix((-.6, y + 2.5, 1.5), (0, y - 2.2, 1.55), S(t, .95, 1.7)); s.blank("max", (0, y, 0), yw, look=hd if k > .02 else (0, y + 3, 1.7), face=dict(brow=(.7, -.7), lid=(6, -4), browl=.3), tilt=6 * S(t, 2.0, 2.4), shrug=.4 + .1 * wob_)
        s.crowd([(-1.0, y + 2.6, 0), (1.05, y + 2.9, 0), (-.2, y + 3.8, 0), (1.9, y + 4.0, 0)]); s.dark(0, y, 1.45, 1.1); s.camera(mix((.03, y - 1.75, 1.46), (.0, y - 1.32, 1.46), S(t, .2, 3.0)), (0, y, 1.43), 46, focus=(0, y - .14, 1.45), f=2.0, t=t)

    def blank(s, who, loc, yaw, face, **k):
        f = dict(face); a = s.A[who]; old = s.mouth; s.mouth = lambda w, T: (0.0, 1.0, 0.0); f["blank"] = 1.0
        try: s.act(who, loc, yaw, face=f, **k)
        finally: s.mouth = old

    def s21(s, t):
        y = -2.4; k = S(t, .1, .3); s.act("pic", (-.50, y + .55, 0), 20, look=(0, y - 2, 1.5), face=dict(brow=(1, -1), lid=(9, -7), open=.15)); s.tree(s.box, False); s.A["max"].show(False); s.act("zoe", (.06, y, 0), 4, look=(.0, y - 2, 1.48), face=dict(brow=(.5 + .5 * k, -1.0 * k), lid=(5 + 7 * k, -3 - 5 * k), open=.10), lean=2 - 5 * k, tremble=.9 * k, hands=lambda a: {"R": (a.w((-.10, -.21, .30)), a.d((.35, -.2, 1)), a.d((0, 1, .1)), "relax"), "L": (a.w((.13, -.21, .24)), a.d((-.45, -.2, 1)), a.d((0, 1, .1)), "relax")}); s.dark(0, y); s.crowd([(1.5, -.7, 0)])
        s.camera(mix((.05, y - 1.55, 1.48), (.05, y - 1.30, 1.49), S(t, 0, 3.0)), (.05, y, 1.45), 44, focus=(.06, y - .15, 1.5), f=2.0, t=t)

    def s22(s, t):   # his hand looks for the mouth
        y = -4.4; h = S(t, .05, .55); s.A["zoe"].show(False); s.A["pic"].show(False); s.tree(s.box, False)
        s.blank("max", (0, y, 0), 2, look=mix((.05, y - 1.6, 1.42), (0, y - 1.6, 1.46), S(t, .8, 1.0)), face=dict(brow=(.9, -1), lid=(9 + 3 * S(t, .6, .9), -7), look=(0, 0)), tremble=1.0, shrug=.7, hands=lambda a: {"R": (mix((-.24, y - .30, 1.02), (-.085, y - .245, 1.262), h), mix((0, -.3, 1), (.55, .12, .85), h), (.2, 1, 0), "relax", (-.8, -.2, -1))})
        cl = S(t, .7, 2.0); s.crowd([(-.62, y + 1.9 - .9 * cl, 6), (.66, y + 2.0 - .9 * cl, -6), (0, y + 2.7 - .9 * cl, 0), (-1.4, y + 2.6 - .8 * cl, 10), (1.45, y + 2.7 - .8 * cl, -10)], step=.4 * (1 - cl), ph=4 * t); s.dark(0, y, 1.45, 1.1); s.camera(mix((0, y - 1.30, 1.44), (0, y - .98, 1.45), S(t, 0, 2.2)), (0, y, 1.42), 42, focus=(0, y - .15, 1.45), f=2.4, t=t)


if __name__ == "__main__": film.main(E, Ep)

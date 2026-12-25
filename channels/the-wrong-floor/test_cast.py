import sys; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[1]), str(H)]
import bpy, numpy as np, cast; from tools.skit3d import kit as K
who, mode = sys.argv[1:3]
sc = K.reset(50, 24); sc.view_settings.look = "None"; a = {"max": cast.max_, "zoe": cast.zoe, "pic": cast.pickett}[who]()
sc.render.resolution_x = 1080; sc.render.resolution_y = 1080; sc.render.threads_mode = "FIXED"; sc.render.threads = 1; K.world_flat((40, 48, 62), 1); K.block("bg", (8, .1, 6), K.mat("bg", (70, 84, 100), .9), loc=(0, 1.6, 1)); K.block("fl", (8, 8, .1), K.mat("bg", (70, 84, 100), .9), loc=(0, 0, -.05))
K.area((-1.2, -1.8, 2.4), (0, 0, 1.4), 55, 1.0, (255, 232, 205)); K.area((1.6, -.8, 1.7), (0, 0, 1.4), 12, 1.2, (150, 190, 255)); K.area((.9, 1.2, 2.3), (0, 0, 1.5), 45, .5, (255, 200, 150))
F = {"a": dict(), "b": dict(open=.55, wide=.95, brow=(.9, -.5), lid=(8, -6), look=(12, 4)), "c": dict(open=.12, smile=-.4, brow=(-.5, .7), squint=.5, skew=1), "d": dict(open=.35, round=.9, smile=.2, brow=(.5, 0)), "f": dict(smile=.8, open=.25)}
a.pose(yaw=-18 if mode != "f" else -25, face=F[mode], head=(4, 0, 3)); e = a.eye()
if mode == "f": K.camera((0, -4.6, 1.15), (0, 0, .92), 70)
else: K.camera((0, -1.55, e[2] + .03), (0, 0, e[2] - .03), 85)
sc.render.filepath = str(H / "tests" / f"{who}_{mode}.png"); bpy.ops.render.render(write_still=True)

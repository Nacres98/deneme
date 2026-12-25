import sys; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[1]), str(H)]
import time, bpy, numpy as np, cast, sets; from tools.skit3d import kit as K
m = sys.argv[1]; sc = K.reset(50, 12); sc.view_settings.look = "None"; sc.render.threads_mode = "FIXED"; sc.render.threads = 1; K.world_flat((8, 10, 14), .3); L = sets.Lift()
if m in "ab":
    z = cast.zoe(); x = cast.max_(); p = cast.pickett(); x.pose((-.45, -.1, 0), 20, face=dict(smile=.4)); z.pose((.35, .1, 0), -20, face={}); p.pose((0, .55, 0), 0, face={})
if m == "a": L.wallset(("front",)); K.camera((0, -3.6, 1.35), (0, 0, 1.12), 42)
if m == "b": K.camera((.55, -.62, 1.36), (.80, -1.0, 1.29), 40); [L.press("13½", 0, 3)]; L.lights(pt=.8)
if m in "cd": h = sets.Hall(); h.set(0); L.open(1); L.lights(top=4, key=0, door=0, fill=0, lamp=.6)
if m == "c": L.wallset(("back",)); K.camera((0, 1.6, 1.35), (0, -4, 2.3), 26)
if m == "d":
    c = K.camera((.8, -13, 5.2), (0, -1, 3.0), 26); c.rotation_euler.rotate_axis("Z", np.pi)
t = time.time(); sc.render.filepath = str(H / "tests" / f"set_{m}.png"); bpy.ops.render.render(write_still=True); print("T", time.time() - t)

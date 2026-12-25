"""The 1926 portrait of the elevator operator: our own Mr. Pickett in uniform, rendered and aged."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[1]), str(H)]
import bpy, numpy as np, cast, film; from PIL import Image, ImageFilter; from tools.skit3d import kit as K
sc = K.reset(100, 24); sc.view_settings.look = "None"; a = cast.pickett(); film.uniform(a.cap); br = K.mat("brassb", (220, 170, 84), .3, metal=1.0)
[film.recolor(o, (30, 40, 78)) for o in bpy.data.objects if o.name.startswith(("pic_torso", "pic_arm"))]; [film.recolor(o, (214, 164, 84)) for o in bpy.data.objects if o.name.startswith(("pic_cuf", "pic_col"))]
for i in range(4):
    for sd in (-1, 1): z = .42 - .085 * i; K.sphere(f"btn{i}{sd}", .011, br, a.chest, (sd * .062, float(np.interp(z, [.06, .17, .29, .48], [-.198, -.184, -.128, -.098])) - .004, z), (1, .6, 1))
sc.render.resolution_x = 720; sc.render.resolution_y = 940; K.world_flat((60, 56, 50), .5); K.block("bg", (8, .1, 6), K.mat("bg", (92, 84, 66), .9), loc=(0, 1.2, 1)); K.area((-1.2, -1.6, 2.6), (0, 0, 1.5), 60, .8, (255, 226, 190)); K.area((1.4, -.6, 1.8), (0, 0, 1.5), 12, 1.0, (200, 210, 255)); K.area((.9, 1.0, 2.6), (0, 0, 1.6), 30, .5, (255, 210, 160))
a.pose(yaw=-14, face=dict(smile=-.1, brow=(.1, .15)), head=(4, 2, 0)); e = a.eye(); K.camera((0, -2.0, e[2] - .03), (0, 0, e[2] - .13), 74); o = H / "episodes/02-hold-on-to-the-floor/build/portrait_raw.png"; sc.render.filepath = str(o); bpy.ops.render.render(write_still=True)
im = np.asarray(Image.open(o).convert("RGB"), np.float32) / 255; g = im @ [.3, .59, .11]; im = im * .5 + (g[..., None] * np.array([1.12, .93, .66])) * .5; h, w = g.shape; y, x = np.mgrid[0:h, 0:w]; im *= (1.05 - .55 * np.clip(np.hypot((x - w / 2) / w, (y - h * .45) / h) * 1.5 - .25, 0, 1))[..., None]
rn = np.random.RandomState(1); im += np.asarray(Image.fromarray((rn.rand(h // 3, w // 3) * 255).astype(np.uint8)).resize((w, h), 3), np.float32)[..., None] / 255 * .06 - .03; Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(o.with_name("portrait.png"))

"""Front picture of Buddy in work clothes for the cardboard stand-in of #19 -> build/cutout.png (white rim) and build/cutout_b.png (brown back)."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import bpy, numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from tools.skit3d import kit as K
import scenes6 as S
sc = K.reset(100, 24); K.world_flat((235, 238, 242), 1.1); K.area((-1.6, -2.6, 2.6), (0, 0, .9), 130, 1.2, (255, 244, 228)); b = S.fixer(); cam = K.camera((0, -4, .86), (0, 0, .86), 50); cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.9
S.act(b, [(0, dict(x=0, y=0, rz=0, expr="content", look=(0, 0), aL=(0, 9, 12), aR=(0, 9, 12)))], 1.0); S.finish("x"); cam.data.dof.use_dof = False
sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = 760, 1520; sc.render.image_settings.color_mode = "RGBA"; f = HERE / "build" / "cut_raw.png"; sc.render.filepath = str(f); bpy.ops.render.render(write_still=True)
im = Image.open(f).convert("RGBA"); A = im.getchannel("A"); q = ImageEnhance.Color(im.convert("RGB").point(lambda v: round(255 * (v / 255) ** 1.55))).enhance(1.35); q.putalpha(A); im = q; a = im.getchannel("A").point(lambda v: 255 if v > 90 else 0); r = a.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 127 else 0)
o = Image.new("RGBA", im.size, (250, 249, 244, 255)); o.alpha_composite(im); o.putalpha(r); o.save(HERE / "build" / "cutout.png"); c = Image.new("RGBA", im.size, (186, 138, 88, 255)); c.putalpha(r); c.save(HERE / "build" / "cutout_b.png"); print("bbox", r.getbbox(), im.size)

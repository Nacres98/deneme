"""3D profile photo (TikTok / YouTube / Instagram): Buddy + Grump, heads and shoulders, on the channel's purple.
Run: /root/.venvs/bpy/bin/python channels/boxhead-buddy/branding/render_avatar3d.py  -> branding/avatar3d_raw.png"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
import bpy  # noqa: E402
from tools.skit3d import kit as K  # noqa: E402

sc = K.reset(int(sys.argv[-1]) if sys.argv[-1].isdigit() else 100, 64); sc.cycles.adaptive_threshold = 0.01
sc.render.resolution_x = sc.render.resolution_y = 1600
sc.render.film_transparent = True   # background is painted afterwards (sunburst), so the circle crop stays clean

b = K.Char("buddy"); p = K.Frog("grump")
b.pose(dict(x=-0.12, y=0.0, rz=10, expr="joy", look=(0.15, -0.1), aL=(15, 150, 25), aR=(0, 10, 15), lL=(0, 0), lR=(0, 0)), 0)
p.pose(dict(x=0.36, y=-0.05, rz=-24, expr="happy", look=(-0.4, -0.1), aL=(10, 10, 20), aR=(70, -25, 35)), 0)

cam = K.camera((0.08, -2.6, 1.05), (0.08, 0.0, 0.8), 50)
K.world_flat((120, 90, 170), 0.6)
K.area((-1.6, -2.0, 2.2), (0, 0, 0.9), power=260, size=2.5)
K.area((1.8, -1.2, 1.4), (0, 0, 0.8), power=90, size=2.0, col=(220, 230, 255))
K.area((0.0, 1.8, 2.0), (0, 0, 0.9), power=350, size=1.5, col=(255, 160, 70))   # warm rim from behind
sc.render.filepath = str(HERE / "avatar3d_raw.png")
bpy.ops.render.render(write_still=True)

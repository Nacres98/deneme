"""Realistic props from build/props.blend (made by props_build.py): real("cola") returns an empty at the bottom centre with the mesh under it."""
from pathlib import Path
import bpy
from tools.skit3d import kit as K
FILE = Path(__file__).resolve().parent / "build" / "props.blend"


def real(prop, name=None, scale=1.0, loc=(0, 0, 0)):
    me = bpy.data.meshes.get(prop)
    if me is None or me.library is None and not me.get("real"):
        with bpy.data.libraries.load(str(FILE), link=False) as (a, b): b.meshes = [prop]
        me = b.meshes[0]; me["real"] = 1
    e = K.empty(name or prop, None, loc); o = bpy.data.objects.new((name or prop) + "_m", me); bpy.context.scene.collection.objects.link(o); o.parent = e; o.scale = (scale,) * 3; e["r"] = 1; return e

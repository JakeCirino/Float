"""Render several finished meshes together. Used by ./build.sh --scene."""

import os
import sys
from pathlib import Path

from mapkit import *

out, items = sys.argv[sys.argv.index("--") + 1 :][0], sys.argv[sys.argv.index("--") + 2 :]
propkit.reset_scene()
objs = []
for item in items:
    name, *rest = item.split("@")
    name, _, tint = name.partition(":")
    with bpy.data.libraries.load(str(OUT / f"{name}.blend")) as (src, dst):
        dst.objects = [name]
    obj = dst.objects[0]
    obj.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(obj)
    if tint:
        set_tint(obj, tint)
    if rest:
        x, y, z, *more = [float(n) for n in rest[0].split(",")]
        turn, scale = (more + [0, 1])[0], (more + [0, 1])[1] if len(more) > 1 else 1
        obj.matrix_world = Matrix.Translation(S(x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(scale, 4)
    objs.append(obj)
bpy.context.view_layer.update()
render(objs, Path(out), None, os.environ.get("MAP_CLOSEUPS"))
sys.stdout.flush()
os._exit(0)

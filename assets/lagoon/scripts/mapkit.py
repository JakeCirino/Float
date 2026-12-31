"""Shared kit for the lagoon map's meshes, on top of the props' propkit.py.

Each mesh has a script next to this file, <Mesh>.py. Run one with ./build.sh <Mesh>.
Limits, budgets and swatches are read from the build list in
.kiro/specs/drained-lagoon-map/blender-meshes.md, so they live in one place.

    from mapkit import *

    m = MapMesh("BarCounter")
    m.add(box((2, 24, 3.4), (-0.1, 0, 1.7), "WoodWarm", bevel=0.1), ...)
    m.finish()

Space: Blender axes, 1 unit is 1 stud, Z up, around the origin the spec gives. Studio
(X, Y, Z) is Blender (X, Z, -Y): `S(x, y, z)` turns a Studio position into a Blender one.
What faces Studio's +Z, like the ship's bow, therefore faces Blender's -Y.

Good to know, from the guns:
- A shell has to be watertight by itself. Shells may run into each other, but faces of two
  shells must not lie in the same plane facing the same way: that flickers.
- `lathe` with a list of colors paints the first cap in the last color if the other end is
  a tip. Repaint it with `.paint()`.
"""

import json
import math
import os
import random  # noqa: F401, the scripts use it. Always seed: random.Random(7)
import re
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise  # noqa: F401
from mathutils.bvhtree import BVHTree

import propkit
from propkit import (  # noqa: F401, the scripts use these
    Prop, Shell, box, cylinder, lathe, loft, prism, sphere, torus, tube,
)

OUT = Path(__file__).resolve().parents[1]
LIST = propkit.ROOT / ".kiro/specs/drained-lagoon-map/blender-meshes.md"


def S(x, y, z):
    """A position in Studio's axes, in Blender's."""
    return Vector((x, -z, y))


def _range(text):
    lo, hi = text.strip().split("..")
    return float(lo), float(hi)


def _to_blender(ranges):
    """Studio (X, Y, Z) ranges as Blender ones."""
    x, y, z = ranges
    return [x, (-z[1], -z[0]), y]


def _read_list():
    specs, swatches = {}, []
    for line in LIST.read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 9 and re.fullmatch(r"`\w+`", cells[0]) and ".." in cells[2]:
            specs[cells[0].strip("`")] = {
                "limits": _to_blender([_range(c) for c in cells[2:5]]),
                "target": int(cells[5]),
                "max": int(cells[6]),
                "tinted": cells[7] == "Tinted",
                "cover": _to_blender([_range(c) for c in cells[8].split(",")]) if cells[8] else None,
                "swatches": True,  # every map mesh has the texture
            }
        elif len(cells) == 3 and re.fullmatch(r"`#\w{6}`", cells[1]):
            swatches.append((cells[0], cells[1].strip("`")))
    return specs, swatches


SPECS, _swatches = _read_list()
# The lagoon's palette is the props' one with more swatches after it.
propkit.PALETTE.extend(_swatches)
propkit.SWATCH.update({name: i for i, (name, _) in enumerate(propkit.PALETTE)})
propkit.HEX.update(_swatches)
propkit.PALETTE_PNG = OUT / "palette.png"
assert len(propkit.PALETTE) <= propkit.GRID**2


class MapMesh(Prop):
    def __init__(self, name):
        propkit.reset_scene()
        self.name = name
        self.spec = SPECS[name]
        self.shells = []

    def finish(self, smooth_angle=35, ground=None, tint="#FF7B6B"):
        """Join, check, save the .blend, .glb and .json, and render the contact sheet.
        Edges flatter than `smooth_angle` shade smooth. `ground` is the height of the ground
        in the renders, by default the mesh's foot. `tint` is only for the renders of Tinted
        meshes. Exits with status 1 on failure."""
        obj = self._join(smooth_angle)
        problems, notes = self._check(obj)
        if not problems:
            problems += self._save(obj)
        for n in notes:
            print("NOTE ", n)
        for p in problems:
            print("FAIL ", p)
        print(f"{'FAILED' if problems else 'PASSED'}  {self.name}")
        out = os.environ.get("PROP_RENDERS")
        if out:
            if self.spec["tinted"]:
                set_tint(obj, tint)
            render([obj], Path(out) / f"{self.name}.png", ground, os.environ.get("MAP_CLOSEUPS"))
        sys.stdout.flush()
        os._exit(1 if problems else 0)

    def _check(self, obj):
        problems, notes = [], []
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        lo, hi = _bounds(obj)
        notes.append("bounds in Blender " + "  ".join(f"{a} {l:.2f}..{h:.2f}" for a, l, h in zip("XYZ", lo, hi)))
        for a, l, h, (least, most) in zip("XYZ", lo, hi, self.spec["limits"]):
            if l < least - 0.005 or h > most + 0.005:
                problems.append(f"limits: Blender {a} is {l:.3f}..{h:.3f}, must stay in {least}..{most}")
            if h - l < 0.85 * (most - least):
                problems.append(f"too small: Blender {a} is {l:.3f}..{h:.3f}, has to fill 85% of {least}..{most}")
        tris = sum(len(f.verts) - 2 for f in bm.faces)
        notes.append(f"triangles {tris} (target {self.spec['target']}, max {self.spec['max']})")
        if tris > self.spec["max"]:
            problems.append(f"triangles: {tris} is over the max {self.spec['max']}")
        if any(len(f.verts) > 4 for f in bm.faces):
            problems.append("n-gons present")
        spot = lambda p: tuple(round(x, 2) for x in p)
        bad = [e for e in bm.edges if len(e.link_faces) != 2]
        if bad:
            problems.append(f"not watertight: {len(bad)} open or non-manifold edges, one at {spot((bad[0].verts[0].co + bad[0].verts[1].co) / 2)}")
        if any(not v.link_faces for v in bm.verts):
            problems.append("loose vertices")
        tiny = [f for f in bm.faces if f.calc_area() < 1e-5]
        if tiny:
            problems.append(f"{len(tiny)} zero-area faces, one at {spot(tiny[0].calc_center_median())}")
        bm.free()
        for i, s in enumerate(self.shells):
            if s.bm.calc_volume(signed=True) <= 0:
                at = sum((v.co for v in s.bm.verts), Vector()) / len(s.bm.verts)
                problems.append(f"shell {i} is inside out or flat, around {spot(at)}")
        if self.unpainted:
            problems.append(f"{self.unpainted} faces have no color")
        notes.append(f"swatches {', '.join(sorted(self.used))}")
        wrong = {u for u in self.used if u.startswith("Tint") != self.spec["tinted"]}
        if wrong:
            problems.append(f"swatches {sorted(wrong)} don't go with Color = {'Tinted' if self.spec['tinted'] else 'Palette'}")
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        fights = propkit._z_fighting(bm)
        bm.free()
        if fights:
            problems.append(f"z-fighting: {len(fights)} overlapping coplanar face pairs, near {fights[:4]}")
        if self.spec["cover"]:
            holes = uncovered(self.shells, self.spec["cover"])
            if holes:
                problems.append(f"does not cover its box: {len(holes)} points outside the rock, e.g. {[spot(h) for h in holes[:: max(1, len(holes) // 5)][:5]]}")
        return problems, notes

    def _save(self, obj):
        # propkit saves next to its own folder, and checks the size it knows.
        lo, hi = _bounds(obj)
        size = [h - l for l, h in zip(lo, hi)]
        mid = [(h + l) / 2 for l, h in zip(lo, hi)]
        self.spec["studio"] = (size[0], size[2], size[1])
        propkit.PROPS = OUT
        problems = super()._save(obj)
        info = {
            "size": [round(s, 4) for s in self.spec["studio"]],
            "center": [round(c, 4) for c in (mid[0], mid[2], -mid[1])],
            "triangles": sum(len(p.vertices) - 2 for p in obj.data.polygons),
            "tinted": self.spec["tinted"],
        }
        (OUT / f"{self.name}.json").write_text(json.dumps(info, indent=2) + "\n")
        return problems


def _bounds(obj):
    co = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
    obj.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    return co.min(0).tolist(), co.max(0).tolist()


def uncovered(shells, ranges, step=0.4):
    """Points on the surface of a box, in Blender's axes, that are inside no shell."""
    trees = [BVHTree.FromBMesh(s.bm) for s in shells]
    ray = Vector((0.0137, 0.0211, 1)).normalized()

    def inside(p):
        for t in trees:
            hits, at = 0, p
            while True:
                hit = t.ray_cast(at, ray)
                if hit[0] is None:
                    break
                hits += 1
                at = hit[0] + ray * 1e-4
            if hits % 2:
                return True
        return False

    axes = [np.linspace(l, h, max(2, int((h - l) / step) + 1)) for l, h in ranges]
    out = []
    for i in range(3):
        a, b = [k for k in range(3) if k != i]
        for end in (0, -1):
            if i == 2 and end == 0:
                continue  # the foot stands on the ground
            for u in axes[a]:
                for v in axes[b]:
                    p = Vector((0, 0, 0))
                    p[i], p[a], p[b] = axes[i][end], u, v
                    if p.z < 0.05:
                        p.z = 0.05
                    if not inside(p):
                        out.append(p)
    return out


# ----------------------------------------------------------------- renders


def set_tint(obj, hexa):
    """Multiply the texture by a color, as a part's color does in Studio."""
    mat = obj.data.materials[0].copy()
    obj.data.materials[0] = mat
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    tex = next(n for n in nodes if n.type == "TEX_IMAGE")
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    mix = nodes.new("ShaderNodeVectorMath")
    mix.operation = "MULTIPLY"
    mix.inputs[1].default_value = propkit._linear(hexa)[:3]
    links.new(tex.outputs["Color"], mix.inputs[0])
    links.new(mix.outputs["Vector"], bsdf.inputs["Base Color"])


def render(objs, path, ground=None, closeups=None):
    """Eight views around the middle of the objects. Top row: from +X +Y above, -X -Y above,
    -X +Y above, straight from above. Bottom row, level: from +Y, -Y, +X, -X. With `closeups`,
    also <name>-close.png: "direction@target@size;..." in Blender axes, where size is how many
    studs tall the view is."""
    path.parent.mkdir(parents=True, exist_ok=True)
    corners = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector([min(c[i] for c in corners) for i in range(3)])
    hi = Vector([max(c[i] for c in corners) for i in range(3)])
    mid, radius = (lo + hi) / 2, (hi - lo).length / 2
    scene, cam = propkit._set_up_stage((lo.z if ground is None else ground) - 0.001)
    tile, fov = 640, math.radians(30)
    tmp = path.with_suffix(".tile.png")
    dist = radius / math.sin(fov / 2) * 0.95
    views = [(0.8, 1, 0.55), (-0.8, -1, 0.55), (-1, 0.7, 0.55), (0.02, 0.03, 1),
             (0.02, 1, 0.06), (0.02, -1, 0.06), (1, 0.02, 0.06), (-1, 0.02, 0.06)]
    t = [propkit._shoot(scene, cam, v, mid, dist, fov, tile, tile, tmp) for v in views]
    propkit.save_pixels(np.concatenate([np.concatenate(t[:4], 1), np.concatenate(t[4:], 1)], 0), path)
    print("RENDER", path)
    if closeups:
        shots = []
        for shot in closeups.split(";"):
            d, target, size = shot.split("@")
            d, target = ([float(n) for n in part.split(",")] for part in (d, target))
            shots.append(propkit._shoot(scene, cam, d, target, float(size) / 2 / math.tan(fov / 2), fov, 800, 800, tmp))
        close = path.with_name(path.stem + "-close.png")
        propkit.save_pixels(np.concatenate(shots, 1), close)
        print("RENDER", close)

"""Shared kit for the gun models, on top of the props' propkit.py.

Each gun has a script next to this file, <Gun>.py. Run one with ./build.sh <Gun>. Sizes,
budgets, swatches and the list of pieces are read from .kiro/specs/gun-models/design.md.

    from gunkit import *

    g = Gun("AK47")
    g.point("Grip", (0, -0.5, -0.3))      # also LeftHand, Muzzle and Eject
    body = g.piece("Body")                # its pivot is Grip
    body.add(box(...), lathe(...))
    bolt = g.piece("Bolt", move=(0, -0.55, 0))                   # pivots on its center
    mag = g.piece("Magazine", pivot=(0, 0.6, -0.1), turn=("X", 35), move=(0, 0, -1))
    g.finish()

Everything is modeled in place, in gun space: studs, Z up, the muzzle toward +Y, the
gun's right side at +X, and the origin at the center of the whole gun's size box.
`turn` and `move` are full travel: the piece turns about its pivot, then moves.
A positive turn about X lifts the front (+Y) end. A piece that has to go around a corner,
such as out to the side and then down, passes `via` on its way to `move`.

Extras (casings, shells, clips) are one mesh: g = Gun("RifleCasing"); g.add(...); g.finish().

Good to know:
- `cut` an opening to the outside before a cavity: a fully enclosed cavity comes out
  inside out, and later cuts go wrong without an error.
- `lathe` with a list of colors paints the first cap in the last color if the other end is
  a tip. Repaint it with `.paint()`.
"""

import json
import math
import os
import re
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import propkit
from propkit import (  # noqa: F401, the gun scripts use these
    SWATCH, Prop, Shell, box, cylinder, lathe, loft, prism, sphere, torus, tube,
)

GUNS = Path(__file__).resolve().parents[1]
DESIGN = propkit.ROOT / ".kiro/specs/gun-models/design.md"
POINTS = ("Grip", "LeftHand", "Muzzle", "Eject")
PISTOLS = ("M1911", "Glock")
# Where the grip is from the camera in first person, in Blender axes. From the guns in
# the place; `Handle` relative to the Viewmodel's `Eye`.
HELD, HELD_PISTOL = Vector((0.75, 2.3, -0.88)), Vector((0.4, 1.9, -0.65))


def _read_pieces():
    """{gun: {piece: target triangles}} from the Pieces table."""
    pieces, gun = {}, None
    for line in DESIGN.read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.fullmatch(r"`\w+`", cells[1]) and cells[2].isdigit():
            gun = cells[0].replace(" ", "") or gun
            pieces.setdefault(gun, {})[cells[1].strip("`")] = int(cells[2])
    return pieces


SPECS = propkit._read_design(DESIGN)[0]
PIECES = _read_pieces()


# ------------------------------------------------------------------- shells


def pipe(outer, inner, length, axis="Y", segments=12, center=(0, 0, 0), color=None, phase=0.0):
    """A cylinder with a hole through it: barrels, muzzles, rings, scope tubes."""
    h = length / 2
    return lathe([(outer, -h), (outer, h), (inner, h), (inner, -h)], segments, axis, color, closed=True, phase=phase).move(*center)


def hollow_prism(outer, inner, depth, axis="Y", center=(0, 0, 0), color=None):
    """Like prism, with a hole through it. Both outlines need the same number of points,
    in the same order: slides, receivers, magazine wells, trigger guards."""
    ring = lambda points, w: [propkit._place(axis, u, v, w) for u, v in points]
    h = depth / 2
    return loft([ring(outer, -h), ring(outer, h), ring(inner, h), ring(inner, -h)], color, closed=True).move(*center)


def cut(shell, *cutters, color=None):
    """Cut holes in a shell: ejection ports, slots, magazine wells. The cutters must poke
    right through the surface and not share a plane with it. New faces get `color`, or the
    cutter's own. It costs triangles, so cut shells before beveling the rest of the gun."""
    for cutter in cutters:
        if color:
            cutter.paint(color)
        objs = []
        for s in (shell, cutter):
            mesh = bpy.data.meshes.new("cut")
            s.bm.to_mesh(mesh)
            objs.append(bpy.data.objects.new("cut", mesh))
            bpy.context.scene.collection.objects.link(objs[-1])
        mod = objs[0].modifiers.new("cut", "BOOLEAN")
        mod.object, mod.operation, mod.solver = objs[1], "DIFFERENCE", "EXACT"
        bpy.context.view_layer.update()
        evaluated = objs[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
        bm = bmesh.new()
        bm.from_mesh(evaluated.to_mesh())
        evaluated.to_mesh_clear()
        for o in objs:
            mesh = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(mesh)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
        if not bm.faces:
            raise ValueError("cut left nothing of the shell")
        shell.bm = bm
        shell.layer = bm.faces.layers.int["swatch"]
        shell._tidy()
    return shell


# --------------------------------------------------------------------- guns


class Piece(Prop):
    """One rigid part of a gun. `add` shells to it."""

    def __init__(self, gun, name, pivot, turn, move, via=None):
        self.gun, self.name, self.spec = gun, name, gun.spec
        self.pivot, self.turn, self.shift = pivot, turn, Vector(move)
        self.via = Vector(via) if via else None
        self.shells = []

    def at(self, turned, moved):
        """Its transform partway through its travel, both 0 to 1."""
        axis, degrees = self.turn or ("X", 0)
        about = Matrix.Translation(self.pivot)
        spin = about @ Matrix.Rotation(math.radians(degrees * turned), 4, axis) @ about.inverted()
        if self.via is None:
            shift = self.shift * moved
        elif moved <= 0.5:
            shift = self.via * (moved * 2)
        else:
            shift = self.via.lerp(self.shift, moved * 2 - 1)
        return Matrix.Translation(shift) @ spin


class Gun:
    def __init__(self, name):
        propkit.reset_scene()
        self.name, self.spec = name, SPECS[name]
        self.size = self.spec["size"]
        self.budget = PIECES.get(name)  # None for extras
        self.pieces, self.points, self.image = {}, {}, None
        if not self.budget:
            self.pieces[name] = Piece(self, name, Vector(), None, (0, 0, 0))

    def add(self, *shells):
        """For extras, which are a single mesh."""
        return self.pieces[self.name].add(*shells)

    def point(self, name, position):
        assert name in POINTS, name
        self.points[name] = Vector(position)

    def label(self, position, normal, up, size):
        """A square on the Body for an image, `size` studs wide. It faces along `normal`."""
        self.image = Vector(position), Vector(normal), Vector(up), size

    def piece(self, name, pivot=None, turn=None, move=(0, 0, 0), via=None):
        """`pivot` defaults to Grip for the Body, and otherwise to the piece's center."""
        self.pieces[name] = Piece(self, name, Vector(pivot) if pivot else None, turn, move, via)
        return self.pieces[name]

    def finish(self, smooth_angle=35):
        """Check, save the .blend, export the .glb files and the .json, and render.
        Nothing is written if a check fails, but it still renders."""
        problems, notes = self._check_plan()
        for p in self.pieces.values():
            if not p.shells:
                problems.append(f"{p.name} is empty")
        if not any("empty" in p for p in problems):
            for p in self.pieces.values():
                p.obj = p._join(smooth_angle)
                co = np.array([v.co for v in p.obj.data.vertices])
                p.lo, p.hi = Vector(co.min(0)), Vector(co.max(0))
                p.center = (p.lo + p.hi) / 2
                if p.pivot is None:
                    p.pivot = self.points.get("Grip", p.center) if p.name == "Body" else p.center
            self._check(problems, notes)
            if not problems:
                problems += self._save()
        for n in notes:
            print("NOTE ", n)
        for p in problems:
            print("FAIL ", p)
        print(f"{'FAILED' if problems else 'PASSED'}  {self.name}")
        out = os.environ.get("PROP_RENDERS")
        if out and all(hasattr(p, "obj") for p in self.pieces.values()):
            self._render(Path(out))
        sys.stdout.flush()
        os._exit(1 if problems else 0)

    # -- checks

    def _check_plan(self):
        problems = []
        if self.budget:
            if set(self.pieces) != set(self.budget):
                problems.append(f"pieces: have {sorted(self.pieces)}, the design has {sorted(self.budget)}")
            missing = [n for n in POINTS if n not in self.points]
            if missing:
                problems.append(f"points not set: {missing}")
            still = [p.name for p in self.pieces.values() if p.name != "Body" and not p.turn and not p.shift.length]
            if still:
                problems.append(f"pieces with no travel: {still}")
        return problems, []

    def _check(self, problems, notes):
        pieces = list(self.pieces.values())
        lo = [min(p.lo[i] for p in pieces) for i in range(3)]
        hi = [max(p.hi[i] for p in pieces) for i in range(3)]
        notes.append("bounds " + "  ".join(f"{a} {l:.3f}..{h:.3f}" for a, l, h in zip("XYZ", lo, hi)))
        for a, l, h, s in zip("XYZ", lo, hi, self.size):
            if abs(l + s / 2) > 0.005 or abs(h - s / 2) > 0.005:
                problems.append(f"bounds: {a} is {l:.3f}..{h:.3f}, must be {-s / 2}..{s / 2}")
        total, used, trees = 0, set(), {}
        whole = bmesh.new()
        for p in pieces:
            bm = bmesh.new()
            bm.from_mesh(p.obj.data)
            whole.from_mesh(p.obj.data)
            trees[p.name] = [v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]
            tris = sum(len(f.verts) - 2 for f in bm.faces)
            total += tris
            used |= p.used
            if self.budget:
                span = "  ".join(f"{a} {l:.2f}..{h:.2f}" for a, l, h in zip("XYZ", p.lo, p.hi))
                notes.append(f"{p.name}: {tris} triangles (target {self.budget.get(p.name)}), {span}")
            if any(len(f.verts) > 4 for f in bm.faces):
                problems.append(f"{p.name}: n-gons present")
            spot = lambda c: tuple(round(x, 2) for x in c)
            holes = [e for e in bm.edges if len(e.link_faces) != 2]
            if holes:
                c = (holes[0].verts[0].co + holes[0].verts[1].co) / 2
                problems.append(f"{p.name}: not watertight, {len(holes)} open or non-manifold edges, one at {spot(c)}")
            if any(not v.link_faces for v in bm.verts):
                problems.append(f"{p.name}: loose vertices")
            tiny = [f for f in bm.faces if f.calc_area() < 1e-6]
            if tiny:
                problems.append(f"{p.name}: {len(tiny)} zero-area faces, one at {spot(tiny[0].calc_center_median())}")
            if bm.calc_volume(signed=True) <= 0:
                problems.append(f"{p.name}: inside out")
            if p.unpainted:
                problems.append(f"{p.name}: {p.unpainted} faces have no color")
            bm.free()
        notes.append(f"triangles {total} (target {self.spec['target']}, max {self.spec['max']})")
        if total > self.spec["max"]:
            problems.append(f"triangles: {total} is over the max {self.spec['max']}")
        allowed = set(self.spec["swatches"])
        if used - allowed:
            problems.append(f"colors not in the design: {sorted(used - allowed)}")
        if allowed - used:
            problems.append(f"design colors never used: {sorted(allowed - used)}")
        fights = propkit._z_fighting(whole)
        whole.free()
        if fights:
            problems.append(f"z-fighting: {len(fights)} overlapping coplanar face pairs, near {fights[:4]}")
        notes += self._crossings(trees)

    def _crossings(self, trees):
        """Where each piece's surface passes through another's, along its travel. Not a
        failure by itself: a hammer on its pin has to touch. Everything else should clear."""
        out = []
        for p in self.pieces.values():
            if p.name == "Body" or not self.budget:
                continue
            steps = [("at rest", 0, 0)]
            if p.turn:
                steps += [(f"turned {t:.0%}", t, 0) for t in (0.25, 0.5, 0.75, 1)]
            if p.shift.length:
                steps += [(f"moved {t:.0%}", 1, t) for t in (0.25, 0.5, 0.75, 1)]
            verts, faces = trees[p.name]
            for other in self.pieces.values():
                if other is p:
                    continue
                still = BVHTree.FromPolygons(*trees[other.name])
                hits = []
                for label, turned, moved in steps:
                    m = p.at(turned, moved)
                    now = [m @ v for v in verts]
                    pairs = BVHTree.FromPolygons(now, faces).overlap(still)
                    if pairs:
                        c = sum((now[i] for i in faces[pairs[0][0]]), Vector()) / len(faces[pairs[0][0]])
                        hits.append(f"{label} ({len(pairs)} face pairs, one near {tuple(round(x, 2) for x in c)})")
                if hits:
                    out.append(f"CROSSING {p.name} through {other.name}: " + ", ".join(hits))
        return out

    # -- files

    def _save(self):
        scene = bpy.context.scene.collection
        bpy.context.preferences.filepaths.save_version = 0
        empties = {} if not self.budget else dict(self.points)
        if self.image:
            empties["Label"] = self.image[0]
        empties.update({f"{p.name}.Pivot": p.pivot for p in self.pieces.values() if p.name != "Body"} if self.budget else {})
        for name, position in empties.items():
            e = bpy.data.objects.new(name, None)
            e.empty_display_size, e.location = 0.1, position
            scene.objects.link(e)
        problems = []
        half_turn = Matrix.Rotation(math.pi, 4, "Z")  # cancels the one Studio's importer does
        for p in self.pieces.values():
            glb = GUNS / (f"{self.name}_{p.name}.glb" if self.budget else f"{self.name}.glb")
            there = half_turn @ Matrix.Translation(-p.center)
            p.obj.data.transform(there)
            bpy.ops.object.select_all(action="DESELECT")
            p.obj.select_set(True)
            bpy.context.view_layer.objects.active = p.obj
            bpy.ops.export_scene.gltf(
                filepath=str(glb), export_format="GLB", use_selection=True, export_apply=True,
                export_yup=True, export_materials="NONE", export_texcoords=True, export_normals=True,
                export_animations=False, export_skins=False, export_morph=False,
            )
            p.obj.data.transform(there.inverted())
            size = p.hi - p.lo
            p.spec = dict(self.spec, studio=(size.x, size.z, size.y))
            problems += [f"{p.name} {x}" for x in p._check_glb(glb)]
        bpy.ops.wm.save_as_mainfile(filepath=str(GUNS / f"{self.name}.blend"), relative_remap=True)
        if self.budget:
            self._write_rig()
        return problems

    def _write_rig(self):
        """Studio axes and studs, relative to Grip, which is where `Handle` goes.
        A turn's axis and degrees work as CFrame.fromAxisAngle in the gun's space."""
        grip = self.points["Grip"]
        studio = lambda v: [round(c, 4) + 0.0 for c in (v.x, v.z, -v.y)]
        axes = {"X": Vector((1, 0, 0)), "Y": Vector((0, 1, 0)), "Z": Vector((0, 0, 1))}
        rig = {
            "points": {n: studio(self.points[n] - grip) for n in POINTS},
            "pieces": {
                p.name: {
                    "size": [round(abs(c), 4) for c in studio(p.hi - p.lo)],
                    "position": studio(p.center - grip),
                    "pivot": studio(p.pivot - grip),
                    **({"turn": {"axis": studio(axes[p.turn[0]]), "degrees": p.turn[1]}} if p.turn else {}),
                    **({"move": studio(p.shift)} if p.shift.length else {}),
                    **({"via": studio(p.via)} if p.via else {}),
                }
                for p in self.pieces.values()
            },
        }
        if self.image:
            # A part at CFrame.lookAt(position, position + normal, up) has its Front face there.
            position, normal, up, size = self.image
            rig["label"] = {"position": studio(position - grip), "normal": studio(normal), "up": studio(up), "size": size}
        text = json.dumps(rig, indent=2)
        text = re.sub(r"\[\s+([^\[\]]+?)\s+\]", lambda m: "[" + re.sub(r"\s+", " ", m[1]) + "]", text)
        (GUNS / f"{self.name}.json").write_text(text + "\n")

    # -- renders

    def _pose(self, moved):
        for p in self.pieces.values():
            p.obj.matrix_world = p.at(1, 1) if moved else Matrix()

    def _only(self, name=None):
        for p in self.pieces.values():
            p.obj.hide_render = name is not None and p.name != name

    def _render(self, folder):
        folder.mkdir(parents=True, exist_ok=True)
        tmp = folder / f"{self.name}.tile.png"
        w, h, fov = 960, 540, math.radians(25)
        lo = Vector([min(p.lo[i] for p in self.pieces.values()) for i in range(3)])
        scene, cam = propkit._set_up_stage(lo.z - 3)
        cam.data.clip_start = 0.01

        def look(direction, target, tall, angle=fov):
            return propkit._shoot(scene, cam, direction, target, tall / 2 / math.tan(angle / 2), angle, w, h, tmp)

        def frame(direction, lo, hi):
            """Fits a box to the tile."""
            d = Vector(direction).normalized()
            q = (-d).to_track_quat("-Z", "Y").inverted()
            c = (lo + hi) / 2
            pts = [q @ (Vector((x, y, z)) - c) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
            wide = max(abs(v.x) for v in pts) * 2
            tall = max(max(abs(v.y) for v in pts) * 2, wide * h / w) * 1.08
            deep = max(v.z for v in pts)
            return look(direction, c + d * deep, tall)

        def sheet(tiles, name):
            if len(tiles) % 2:
                tiles.append(np.ones_like(tiles[0]))
            rows = [np.concatenate(tiles[i : i + 2], 1) for i in range(0, len(tiles), 2)]
            propkit.save_pixels(np.concatenate(rows, 0), folder / name)
            print("RENDER", folder / name)

        box_lo, box_hi = lo, Vector([max(p.hi[i] for p in self.pieces.values()) for i in range(3)])
        sides = [(1, 0, 0.05), (-1, 0, 0.05), (0.8, 1, 0.5), (0.8, -1, 0.5), (-0.8, 1, 0.5), (0.7, 0.5, -0.8)]
        tiles = [frame(d, box_lo, box_hi) for d in sides]
        if self.budget:
            # In first person at 70 degrees, as held in the game, and from 40 studs away.
            grip = self.points.get("Grip", Vector())
            eye = grip - (HELD_PISTOL if self.name in PISTOLS else HELD)
            tiles.append(propkit._shoot(scene, cam, (0, -1, 0), eye + Vector((0, 1, 0)), 1, math.radians(70), w, h, tmp))
            tiles.append(propkit._shoot(scene, cam, (1, 0.3, 0.15), (0, 0, 0), 40, 2 * math.atan(math.tan(math.radians(35)) * h / 1080), w, h, tmp))
        sheet(tiles, f"{self.name}.png")

        if self.budget:
            self._pose(True)
            reach = [p.at(1, 1) @ Vector((x, y, z)) for p in self.pieces.values()
                     for x in (p.lo.x, p.hi.x) for y in (p.lo.y, p.hi.y) for z in (p.lo.z, p.hi.z)]
            far_lo = Vector([min(v[i] for v in reach) for i in range(3)])
            far_hi = Vector([max(v[i] for v in reach) for i in range(3)])
            tiles = [frame(d, far_lo, far_hi) for d in ((1, 0, 0.05), (-1, 0, 0.05), (0.8, -1, 0.7), (0.7, 0.5, -0.8))]
            self._pose(False)
            for p in self.pieces.values():
                if p.name != "Body":
                    self._only(p.name)
                    tiles += [frame(d, p.lo, p.hi) for d in ((0.8, 1, 0.6), (-0.8, -1, -0.5))]
            self._only()
            sheet(tiles, f"{self.name}-moved.png")

        tiles = []
        for view in filter(None, os.environ.get("GUN_CLOSEUPS", "").split(";")):
            direction, target, tall, *moved = view.split("@")
            self._pose(bool(moved))
            vector = lambda s: tuple(float(n) for n in s.split(","))
            tiles.append(look(vector(direction), vector(target), float(tall)))
        if tiles:
            sheet(tiles, f"{self.name}-close.png")

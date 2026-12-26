"""Shared kit for the raft prop meshes.

Each prop has a script next to this file, <Mesh>.py, that builds shells and ends
with `prop.finish()`. Run one with ./build.sh <Mesh>. Sizes, budgets and allowed
swatches are read from .kiro/specs/raft-props/design.md, so they live in one place.

Space: Blender units are studs, Z is up, the front of a prop faces +Y.
"""

import json
import math
import os
import re
import struct
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

PROPS = Path(__file__).resolve().parents[1]
ROOT = PROPS.parents[1]
DESIGN = ROOT / ".kiro/specs/raft-props/design.md"
PALETTE_PNG = PROPS / "palette.png"

GRID = 8  # swatches per side
CELL = 16  # pixels per swatch


# ---------------------------------------------------------------- design.md


def _read_design(path=DESIGN):
    text = path.read_text()
    specs, left, right = {}, [], []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if re.fullmatch(r"`\w+`", cells[0]) and len(cells) == 9:
            numbers = lambda s: tuple(float(n) for n in s.split("×"))
            specs[cells[0].strip("`")] = {
                "studio": numbers(cells[1]),
                "size": numbers(cells[2]),
                "target": int(cells[3]),
                "max": int(cells[4]),
                "swatches": [] if cells[7].startswith("None") else [s.strip() for s in cells[7].split(",")],
                "must_show": cells[8],
            }
        elif len(cells) == 4 and re.fullmatch(r"`#\w{6}`", cells[1]):
            left.append((cells[0], cells[1].strip("`")))
            right.append((cells[2], cells[3].strip("`")))
    return specs, left + right


SPECS, PALETTE = _read_design()
SWATCH = {name: i for i, (name, _) in enumerate(PALETTE)}
HEX = dict(PALETTE)


def write_palette():
    """palette.png: swatches in reading order from the top left, rest white."""
    px = np.ones((GRID * CELL, GRID * CELL, 4), dtype=np.float32)
    for i, (_, hexa) in enumerate(PALETTE):
        row, col = divmod(i, GRID)
        rgb = [int(hexa[k : k + 2], 16) / 255 for k in (1, 3, 5)]
        px[row * CELL : (row + 1) * CELL, col * CELL : (col + 1) * CELL, :3] = rgb
    img = bpy.data.images.new("palette", GRID * CELL, GRID * CELL)
    img.pixels.foreach_set(px[::-1].ravel())
    img.filepath_raw = str(PALETTE_PNG)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


# ------------------------------------------------------------------- shells

_AXES = {"X": (1, 2, 0), "Y": (2, 0, 1), "Z": (0, 1, 2)}  # (u, v, along)


def _place(axis, u, v, w):
    p = [0.0, 0.0, 0.0]
    a, b, c = _AXES[axis]
    p[a], p[b], p[c] = u, v, w
    return Vector(p)


class Shell:
    """One closed piece of a prop. Every method returns the shell, so calls chain."""

    def __init__(self, verts, faces, color=None):
        self.bm = bmesh.new()
        self.layer = self.bm.faces.layers.int.new("swatch")
        vs = [self.bm.verts.new(v) for v in verts]
        for f in faces:
            self.bm.faces.new([vs[i] for i in f])
        self._tidy()
        self.paint(color)

    def _tidy(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.normal_update()

    # -- edits

    def paint(self, color, where=None):
        """Color every face, or those where `where(center, normal)` is true."""
        index = -1 if color is None else SWATCH[color]
        for f in self.bm.faces:
            if where is None or where(f.calc_center_median(), f.normal):
                f[self.layer] = index
        return self

    def bevel(self, width, segments=1, where=None, angle=30):
        """Bevel edges sharper than `angle` degrees. `where(midpoint, direction)` filters."""
        edges = [
            e
            for e in self.bm.edges
            if len(e.link_faces) == 2
            and math.degrees(e.calc_face_angle(0)) > angle
            and (where is None or where((e.verts[0].co + e.verts[1].co) / 2, (e.verts[1].co - e.verts[0].co).normalized()))
        ]
        bmesh.ops.bevel(
            self.bm, geom=edges, offset=width, offset_type="OFFSET", segments=segments,
            profile=0.5, affect="EDGES", clamp_overlap=True, material=-1,
        )
        self._tidy()
        return self

    def inset(self, width, depth, where, color=None):
        """Inset faces where `where(center, normal)` is true. Negative depth sinks them."""
        faces = [f for f in self.bm.faces if where(f.calc_center_median(), f.normal)]
        bmesh.ops.inset_region(self.bm, faces=faces, thickness=width, depth=depth, use_even_offset=True)
        if color:
            for f in faces:
                f[self.layer] = SWATCH[color]
        self._tidy()
        return self

    def deform(self, fn):
        """Move every vertex: `fn(co) -> co`."""
        for v in self.bm.verts:
            v.co = Vector(fn(v.co.copy()))
        self._tidy()
        return self

    def move(self, x=0, y=0, z=0):
        bmesh.ops.translate(self.bm, verts=self.bm.verts, vec=(x, y, z))
        return self

    def rotate(self, axis, degrees, about=(0, 0, 0)):
        m = Matrix.Rotation(math.radians(degrees), 3, axis)
        bmesh.ops.rotate(self.bm, verts=self.bm.verts, cent=about, matrix=m)
        self.bm.normal_update()
        return self

    def scale(self, x=1, y=1, z=1):
        bmesh.ops.scale(self.bm, verts=self.bm.verts, vec=(x, y, z))
        self._tidy()
        return self

    def copy(self):
        other = Shell.__new__(Shell)
        other.bm = self.bm.copy()
        other.layer = other.bm.faces.layers.int["swatch"]
        return other

    def mirrored(self, axis):
        """A mirrored copy across the plane through the origin. The original stays."""
        s = {"X": (-1, 1, 1), "Y": (1, -1, 1), "Z": (1, 1, -1)}[axis]
        return self.copy().scale(*s)


def box(size, center=(0, 0, 0), color=None, bevel=0, segments=1):
    x, y, z = (s / 2 for s in size)
    verts = [(sx * x, sy * y, sz * z) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    shell = Shell(verts, faces, color)
    if bevel:
        shell.bevel(bevel, segments)
    return shell.move(*center)


def loft(rings, color=None, closed=False):
    """Skin a list of rings with equal point counts. Ends are capped unless `closed`
    joins the last ring to the first. A ring of one point makes a tip."""
    verts, starts = [], []
    for ring in rings:
        starts.append((len(verts), len(ring)))
        verts.extend(ring)
    faces = []
    pairs = list(zip(starts, starts[1:])) + ([(starts[-1], starts[0])] if closed else [])
    for (a, na), (b, nb) in pairs:
        n = max(na, nb)
        for i in range(n):
            j = (i + 1) % n
            if na == 1:
                faces.append((a, b + j, b + i))
            elif nb == 1:
                faces.append((a + i, a + j, b))
            else:
                faces.append((a + i, a + j, b + j, b + i))
    if not closed:
        for s, n in (starts[0], starts[-1]):
            if n > 1:
                faces.append(tuple(range(s, s + n)))
    return Shell(verts, faces, color)


def lathe(profile, segments=12, axis="X", color=None, closed=False, phase=0.0):
    """Spin [(radius, position along axis), ...] around an axis. Radius 0 is a tip.
    `closed` joins the profile's ends, for rings. `color` may be a list with one entry
    per profile band. With segments divisible by 4 and phase 0, the bounding box equals
    the radius exactly. `phase` turns it, in steps of one segment."""
    rings = []
    for r, h in profile:
        if r < 1e-9:
            rings.append([_place(axis, 0, 0, h)])
        else:
            rings.append([
                _place(axis, r * math.cos(t), r * math.sin(t), h)
                for t in (2 * math.pi * (i + phase) / segments for i in range(segments))
            ])
    bands = color if isinstance(color, (list, tuple)) else None
    shell = loft(rings, None if bands else color, closed)
    if bands:
        faces = list(shell.bm.faces)
        for i, f in enumerate(faces):
            band = min(i // segments, len(bands) - 1) if i < segments * len(bands) else (0 if i == len(faces) - 2 else -1)
            f[shell.layer] = SWATCH[bands[band]]
    return shell


def cylinder(radius, length, axis="Z", segments=12, center=(0, 0, 0), color=None, radius2=None, phase=0.0):
    """Radius applies at the low end of the axis, radius2 (default the same) at the high end."""
    r2 = radius if radius2 is None else radius2
    return lathe([(radius, -length / 2), (r2, length / 2)], segments, axis, color, phase=phase).move(*center)


def torus(major, minor, axis="X", segments=16, sides=8, center=(0, 0, 0), color=None, side_phase=0.0):
    profile = [
        (major + minor * math.cos(t), minor * math.sin(t))
        for t in (2 * math.pi * (i + side_phase) / sides for i in range(sides))
    ]
    return lathe(profile, segments, axis, color, closed=True).move(*center)


def sphere(radius, segments=16, rings=8, axis="Z", center=(0, 0, 0), color=None):
    profile = [(radius * math.sin(math.pi * i / rings), -radius * math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    profile[0], profile[-1] = (0, -radius), (0, radius)
    return lathe(profile, segments, axis, color).move(*center)


def prism(points, depth, axis="X", center=(0, 0, 0), color=None):
    """Extrude a 2D outline by `depth` along `axis`, centered on it. The outline's two
    coordinates are (y, z) for X, (z, x) for Y and (x, y) for Z."""
    rings = [[_place(axis, u, v, w) for u, v in points] for w in (-depth / 2, depth / 2)]
    return loft(rings, color).move(*center)


def tube(path, radius, sides=6, closed=False, color=None):
    """A round bar along 3D points, with mitred corners. For handles, pipes, wire."""
    pts = [Vector(p) for p in path]
    n = len(pts)
    seg = [(pts[(i + 1) % n] - pts[i]).normalized() for i in range(n if closed else n - 1)]
    tangents, stretch = [], []
    for i in range(n):
        a = seg[i - 1] if (i > 0 or closed) else seg[0]
        b = seg[i] if i < len(seg) else seg[-1]
        t = (a + b).normalized()
        tangents.append(t)
        stretch.append((1 / max(0.35, t.dot(a)), (b - a)))
    t0 = tangents[0]
    normal = t0.cross(Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))).normalized()
    rings = []
    for i in range(n):
        t = tangents[i]
        if i:
            normal = tangents[i - 1].rotation_difference(t) @ normal
        normal = (normal - t * normal.dot(t)).normalized()
        side = t.cross(normal)
        k, bend = stretch[i]
        ring = []
        for s in range(sides):
            ang = 2 * math.pi * (s + 0.5) / sides
            off = (normal * math.cos(ang) + side * math.sin(ang)) * radius
            if bend.length > 1e-6:
                d = bend.normalized()
                off += d * off.dot(d) * (k - 1)
            ring.append(pts[i] + off)
        rings.append(ring)
    return loft(rings, color, closed)


# -------------------------------------------------------------------- props


class Prop:
    def __init__(self, name):
        reset_scene()
        self.name = name
        self.spec = SPECS[name]
        self.size = self.spec["size"]
        self.shells = []

    def add(self, *shells):
        """Add shells to the prop. Returns the first one."""
        self.shells.extend(shells)
        return shells[0]

    def finish(self, smooth_angle=35, preview_colors=None):
        """Join, check, save the .blend, export the .glb and render the contact sheet.
        Edges flatter than `smooth_angle` shade smooth. Exits with status 1 on failure."""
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
            render_sheet(obj, Path(out) / f"{self.name}.png", preview_colors)
        sys.stdout.flush()
        os._exit(1 if problems else 0)

    def _join(self, smooth_angle):
        bm = bmesh.new()
        layer = bm.faces.layers.int.new("swatch")
        shell_id = bm.faces.layers.int.new("shell")
        for si, s in enumerate(self.shells):
            s.bm.verts.index_update()
            vs = [bm.verts.new(v.co) for v in s.bm.verts]
            for f in s.bm.faces:
                nf = bm.faces.new([vs[v.index] for v in f.verts])
                nf[layer], nf[shell_id] = f[s.layer], si
        ngons = [f for f in bm.faces if len(f.verts) > 4]
        if ngons:
            bm.normal_update()  # without normals, concave outlines triangulate wrongly
            bmesh.ops.triangulate(bm, faces=ngons)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.unpainted = 0
        if self.spec["swatches"]:
            uv = bm.loops.layers.uv.new("UVMap")
            for f in bm.faces:
                if f[layer] < 0:
                    self.unpainted += 1
                row, col = divmod(max(f[layer], 0), GRID)
                n = len(f.loops)
                for i, loop in enumerate(f.loops):
                    a = 2 * math.pi * i / n
                    loop[uv].uv = (
                        (col + 0.5 + 0.2 * math.cos(a)) / GRID,
                        1 - (row + 0.5 + 0.2 * math.sin(a)) / GRID,
                    )
        self.used = {PALETTE[f[layer]][0] for f in bm.faces if f[layer] >= 0}
        mesh = bpy.data.meshes.new(self.name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(smooth_angle))
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        mesh.materials.append(make_material(bool(self.spec["swatches"])))
        return obj

    def _check(self, obj):
        problems, notes = [], []
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        lo = [min(v.co[i] for v in bm.verts) for i in range(3)]
        hi = [max(v.co[i] for v in bm.verts) for i in range(3)]
        notes.append("bounds " + "  ".join(f"{a} {l:.3f}..{h:.3f}" for a, l, h in zip("XYZ", lo, hi)))
        for a, l, h, s in zip("XYZ", lo, hi, self.size):
            if abs(l + s / 2) > 0.005 or abs(h - s / 2) > 0.005:
                problems.append(f"bounds: {a} is {l:.3f}..{h:.3f}, must be {-s / 2}..{s / 2}")
        tris = sum(len(f.verts) - 2 for f in bm.faces)
        notes.append(f"triangles {tris} (target {self.spec['target']}, max {self.spec['max']})")
        if tris > self.spec["max"]:
            problems.append(f"triangles: {tris} is over the max {self.spec['max']}")
        if any(len(f.verts) > 4 for f in bm.faces):
            problems.append("n-gons present")
        open_edges = [e for e in bm.edges if len(e.link_faces) != 2]
        if open_edges:
            c = (open_edges[0].verts[0].co + open_edges[0].verts[1].co) / 2
            problems.append(f"not watertight: {len(open_edges)} open or non-manifold edges, one at {tuple(round(x, 2) for x in c)}")
        if any(not v.link_faces for v in bm.verts):
            problems.append("loose vertices")
        tiny = [f for f in bm.faces if f.calc_area() < 1e-5]
        if tiny:
            problems.append(f"{len(tiny)} zero-area faces, one at {tuple(round(x, 2) for x in tiny[0].calc_center_median())}")
        if bm.calc_volume(signed=True) <= 0:
            problems.append("inside out")
        if self.spec["swatches"]:
            if self.unpainted:
                problems.append(f"{self.unpainted} faces have no color")
            allowed = set(self.spec["swatches"])
            if self.used - allowed:
                problems.append(f"colors not in the design: {sorted(self.used - allowed)}")
            if allowed - self.used:
                problems.append(f"design colors never used: {sorted(allowed - self.used)}")
        elif self.used:
            notes.append("this mesh has no texture, so painted colors are ignored")
        fights = _z_fighting(bm)
        if fights:
            problems.append(f"z-fighting: {len(fights)} overlapping coplanar face pairs, near {fights[:4]}")
        bm.free()
        return problems, notes

    def _save(self, obj):
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        glb = PROPS / f"{self.name}.glb"
        # Studio's importer turns a glTF half way round, so turn it first: the front (+Y
        # here) then arrives facing -Z, Roblox's front.
        half_turn = Matrix.Rotation(math.pi, 4, "Z")
        obj.data.transform(half_turn)
        # No materials: the palette is one shared texture, set on the MeshPart in Studio.
        bpy.ops.export_scene.gltf(
            filepath=str(glb), export_format="GLB", use_selection=True, export_apply=True,
            export_yup=True, export_materials="NONE", export_texcoords=True, export_normals=True,
            export_animations=False, export_skins=False, export_morph=False,
        )
        obj.data.transform(half_turn)
        bpy.ops.wm.save_as_mainfile(filepath=str(PROPS / f"{self.name}.blend"), relative_remap=True)
        return self._check_glb(glb)

    def _check_glb(self, path):
        data = path.read_bytes()
        length = struct.unpack("<I", data[12:16])[0]
        g = json.loads(data[20 : 20 + length])
        problems = []
        if len(g["meshes"]) != 1 or len(g["meshes"][0]["primitives"]) != 1:
            problems.append("glb: must hold one mesh with one primitive")
        prim = g["meshes"][0]["primitives"][0]
        pos = g["accessors"][prim["attributes"]["POSITION"]]
        size = [h - l for l, h in zip(pos["min"], pos["max"])]
        if any(abs(a - b) > 0.01 for a, b in zip(size, self.spec["studio"])):
            problems.append(f"glb: size {size}, must be {self.spec['studio']}")
        if self.spec["swatches"] and "TEXCOORD_0" not in prim["attributes"]:
            problems.append("glb: no UVs")
        if any(k in g["nodes"][0] for k in ("scale", "rotation", "translation")):
            problems.append("glb: node has a transform")
        return problems


def _z_fighting(bm):
    """Pairs of same-facing coplanar triangles that overlap, which flicker in game."""
    tris = []
    for f in bm.faces:
        v = [x.co for x in f.verts]
        tris += [(v[0], v[i], v[i + 1]) for i in range(1, len(v) - 1)]
    P = np.array([[list(c) for c in t] for t in tris])
    N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    L = np.linalg.norm(N, axis=1)
    ok = L > 1e-7
    P, N = P[ok], N[ok] / L[ok][:, None]
    D = np.einsum("ij,ij->i", N, P[:, 0])
    lo, hi = P.min(1), P.max(1)
    out = []
    for i in range(len(P) - 1):
        rest = slice(i + 1, None)
        cand = (N[rest] @ N[i] > 0.9998) & (np.abs(D[rest] - D[i]) < 0.004)
        cand &= np.all(lo[rest] < hi[i] + 0.002, axis=1) & np.all(hi[rest] > lo[i] - 0.002, axis=1)
        for j in np.nonzero(cand)[0] + i + 1:
            if _tri_overlap(P[i], P[j], N[i]):
                c = (np.maximum(lo[i], lo[j]) + np.minimum(hi[i], hi[j])) / 2
                out.append(tuple(round(float(x), 2) for x in c))
    return out


def _tri_overlap(a, b, n):
    for t in (a, b):
        for k in range(3):
            e = t[(k + 1) % 3] - t[k]
            axis = np.cross(n, e)
            axis /= np.linalg.norm(axis) + 1e-12
            pa, pb = a @ axis, b @ axis
            if pa.max() <= pb.min() + 0.01 or pb.max() <= pa.min() + 0.01:
                return False
    return True


# ------------------------------------------------------------ scene, renders


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not PALETTE_PNG.exists():
        write_palette()


def _linear(hexa):
    srgb = [int(hexa[k : k + 2], 16) / 255 for k in (1, 3, 5)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb] + [1]


def make_material(textured, hexa="#2F6FB5"):
    mat = bpy.data.materials.new("Palette" if textured else "PartColor")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.6
    if textured:
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(PALETTE_PNG), check_existing=True)
        tex.interpolation = "Closest"
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = _linear(hexa)
    return mat


def _set_up_stage(ground_z):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("Stage")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.75, 0.8, 0.86, 1)
    bg.inputs["Strength"].default_value = 0.5
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle = 1.9, 0.03
    sun.rotation_euler = (math.radians(-42), math.radians(18), 0)
    fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", "SUN"))  # so backs aren't flat
    fill.data.energy, fill.data.use_shadow = 0.6, False
    fill.rotation_euler = (math.radians(55), math.radians(-25), 0)
    ground_mesh = bpy.data.meshes.new("Ground")
    g = 400
    ground_mesh.from_pydata([(-g, -g, ground_z), (g, -g, ground_z), (g, g, ground_z), (-g, g, ground_z)], [], [(0, 1, 2, 3)])
    ground = bpy.data.objects.new("Ground", ground_mesh)
    mat = make_material(False, "#7C8A84")
    next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = 0
    ground_mesh.materials.append(mat)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    for o in (sun, fill, ground, cam):
        scene.collection.objects.link(o)
    scene.camera = cam
    cam.data.clip_end = 1000
    return scene, cam


def _shoot(scene, cam, direction, target, distance, fov, w, h, path):
    d = Vector(direction).normalized()
    # Light whichever side the camera is on, so faults on the back can't hide in shadow.
    sun = scene.objects["Sun"]
    sun.rotation_euler = (math.radians(-42), math.radians(18), math.radians(180) if d.y < -0.1 else 0)
    scene.objects["Ground"].hide_render = d.z < -0.1
    cam.location = Vector(target) + d * distance
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle = fov
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(path))
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    os.remove(path)
    return px.reshape(h, w, 4)[::-1]


def render_sheet(obj, path, preview_colors=None):
    """Six close views, plus the prop at true size on a 1080p screen from 40 studs.
    Top row: front three-quarter, back three-quarter, 40 studs front, underside.
    Bottom row: front, from above, 40 studs back, +X end."""
    path.parent.mkdir(parents=True, exist_ok=True)
    corners = [Vector(c) for c in obj.bound_box]
    radius = max(c.length for c in corners)
    scene, cam = _set_up_stage(min(c.z for c in corners) - 0.001)
    if preview_colors:
        obj.data.materials.clear()
        obj.data.materials.append(make_material(False, preview_colors))
    tile, fov = 640, math.radians(30)
    dist = radius / math.sin(fov / 2) * 0.95
    tmp = path.with_suffix(".tile.png")
    views = [(0.75, 1, 0.55), (-0.75, -1, 0.55), (0.0, 1, 0.12), (0.45, 0.6, 1.5), (0.5, -0.8, -0.9), (1, 0.12, 0.15)]
    t = [_shoot(scene, cam, v, (0, 0, 0), dist, fov, tile, tile, tmp) for v in views]
    far_fov = 2 * math.atan(math.tan(math.radians(35)) * tile / 1080)
    far = [_shoot(scene, cam, v, (0, 0, 0), 40, far_fov, tile, tile, tmp) for v in (views[0], views[1])]
    sheet = np.concatenate([np.concatenate([t[0], t[1], far[0], t[4]], 1), np.concatenate([t[2], t[3], far[1], t[5]], 1)], 0)
    save_pixels(sheet, path)
    print("RENDER", path)


def save_pixels(px, path):
    h, w = px.shape[:2]
    img = bpy.data.images.new("sheet", w, h)
    img.pixels.foreach_set(np.ascontiguousarray(px[::-1]).ravel())
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()

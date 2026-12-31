"""Shared by the lagoon's rocks: RidgeA to C, RidgePost, BoulderA to C and Pebbles.

A rock is a pile of convex, chipped blocks (`Chunk`). `skin` shoots rays outward from a core and
keeps the farthest hit, so the pile becomes one closed surface with no loose pieces. `reduce`
then thins that to a few large facets, which fall along the blocks' own edges. All positions
are in Blender's axes, and every shape is seeded.
"""

from mathutils.kdtree import KDTree

from mapkit import *

TONES = ["RockPale", "RockTan", "RockMid", "RockBrown", "RockDark"]


class Chunk:
    """A box of half sizes `half`, turned by `turn` degrees about X, Y and Z, with its corners
    and edges chipped off. `chip` is how much, from 0 to about 0.5."""

    def __init__(self, rng, center, half, turn=(0, 0, 0), chip=0.25, tone=0.0):
        self.center, self.tone = np.array(center, float), tone
        r = np.array(Matrix.Rotation(math.radians(turn[2]), 3, "Z") @ Matrix.Rotation(math.radians(turn[1]), 3, "Y")
                     @ Matrix.Rotation(math.radians(turn[0]), 3, "X"))
        half = np.array(half, float)
        normals, offsets = [], []
        for i in range(3):
            for s in (-1, 1):
                n = np.zeros(3)
                n[i] = s
                n += np.array([rng.uniform(-0.09, 0.09) for _ in range(3)])
                n /= np.linalg.norm(n)
                normals.append(n)
                offsets.append(half[i])
        smallest = half.min()
        cuts = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if abs(x) + abs(y) + abs(z) >= 2]
        for c in cuts:
            if rng.random() < 0.25:
                continue
            c = np.array(c, float)
            n = c * np.array([rng.uniform(0.5, 1.3) for _ in range(3)])
            n /= np.linalg.norm(n)
            normals.append(n)
            offsets.append(float(np.abs(n) @ half) - chip * smallest * rng.uniform(0.5, 1.5) * np.abs(c).sum() / 2)
        self.normals, self.offsets = np.array(normals) @ r.T, np.array(offsets)

    def exits(self, start, way):
        """How far along each ray the chunk ends, or -1 where the ray misses it."""
        room = self.offsets - (start - self.center) @ self.normals.T
        speed = way @ self.normals.T
        with np.errstate(divide="ignore", invalid="ignore"):
            t = room / speed
        out = np.where(speed > 1e-9, t, np.inf).min(1)
        into = np.where(speed < -1e-9, t, -np.inf).max(1)
        miss = ((np.abs(speed) <= 1e-9) & (room < 0)).any(1)
        return np.where((out > np.maximum(into, 0)) & ~miss, out, -1)


def skin(start, way, chunks, least):
    """The farthest any chunk reaches along each ray, and which chunk it was (-1 for none)."""
    far, who = np.array(least, float) * np.ones(len(start)), np.full(len(start), -1)
    for i, c in enumerate(chunks):
        t = c.exits(start, way)
        who = np.where(t > far, i, who)
        far = np.maximum(far, t)
    return far, who


def bumps(points, size, seed):
    """Smooth noise from about -1 to 1 at each point."""
    at = Vector((seed * 17.3, seed * 5.1, seed * 9.7))
    return np.array([noise.noise(Vector(p) / size + at) for p in points])


def reduce(verts, faces, triangles):
    """A dense mesh thinned to about this many triangles, as a Shell."""
    mesh = bpy.data.meshes.new("dense")
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    count = len(bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("dense", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mod = obj.modifiers.new("thin", "DECIMATE")
    mod.ratio = triangles / count
    done = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    shell = Shell([v.co.copy() for v in done.vertices], [tuple(p.vertices) for p in done.polygons])
    bpy.data.objects.remove(obj)
    return shell


def clean(shell, limits):
    """Merge slivers, and keep every vertex inside the limits."""
    bmesh.ops.dissolve_degenerate(shell.bm, dist=0.04, edges=shell.bm.edges[:])
    bmesh.ops.triangulate(shell.bm, faces=[f for f in shell.bm.faces if len(f.verts) > 3])
    for v in shell.bm.verts:
        for i, (lo, hi) in enumerate(limits):
            v.co[i] = min(max(v.co[i], lo), hi)
    shell._tidy()
    return shell


def cover(shell, ranges, limits, rounds=25):
    """Push facets outward until the shell holds the whole box, as the kit checks it. Returns
    None if it can't, mostly because a facet got folded over."""
    mid = Vector(((ranges[0][0] + ranges[0][1]) / 2, (ranges[1][0] + ranges[1][1]) / 2, 0))
    for _ in range(rounds):
        holes = uncovered([shell], ranges, 0.4)
        if not holes:
            return shell
        faces = [f for f in shell.bm.faces if f.normal.z > -0.9 and abs(f.normal.x) < 0.97 or ranges[0][1] < 10]  # not the foot or ends
        shell.bm.verts.index_update()
        tree = BVHTree.FromPolygons([v.co for v in shell.bm.verts], [[v.index for v in f.verts] for f in faces])
        push = {}
        for p in holes:
            at, normal, index, dist = tree.find_nearest(p)
            if dist > 0.35:
                # Deep in the rock. The check's ray, almost straight up, ran along a facet
                # above and counted it twice, so move that one out of its way.
                index = tree.ray_cast(p, Vector((0.0137, 0.0211, 1)))[2]
                if index is None:
                    continue
                dist = 0.02
            for v in faces[index].verts:
                push[v] = max(push.get(v, 0), min(dist, 0.3) + 0.03)
        for v, d in push.items():
            out = Vector((0, 0, 0))
            if v.co.z > ranges[2][1] - 0.4:
                out.z = 1
            if abs(v.co.y - mid.y) > ranges[1][1] - 0.4:
                out.y = math.copysign(1, v.co.y - mid.y)
            if ranges[0][1] < 10 and abs(v.co.x - mid.x) > ranges[0][1] - 0.4:
                out.x = math.copysign(1, v.co.x - mid.x)
            v.co += out * d
            for i, (lo, hi) in enumerate(limits):
                v.co[i] = min(max(v.co[i], lo), hi)
        shell._tidy()
    return None


def color(shell, tone, pink=None):
    """Paint by face. `tone(center, normal)` is 0 for the palest swatch to 4 for the darkest.
    `pink(center, normal)` says where coral crust grows."""
    for f in shell.bm.faces:
        c, n = f.calc_center_median(), f.normal
        t = min(4, max(0, round(tone(c, n))))
        name = TONES[t]
        if pink and t < 4 and pink(c, n):
            name = "RockPink" if tone(c, n) < 2.2 else "RockPinkDark"
        f[shell.layer] = propkit.SWATCH[name]
    return shell


def depth_at(tree_points, far):
    """Turns skin distances into a lookup of how sunken a spot is, compared with around it."""
    tree = KDTree(len(tree_points))
    for i, p in enumerate(tree_points):
        tree.insert(Vector(p), i)
    tree.balance()

    def sunken(c, radius=1.6):
        near = tree.find_range(c, radius)
        if not near:
            return 0.0
        here = tree.find(c)[1]
        return float(np.mean([far[i] for _, i, _ in near]) - far[here])

    return sunken


# ------------------------------------------------------------------ ridges

STEP = 0.2
HALF, TALL = 2.27, 12.27  # the core: what the kit wants covered, and a little more


def shoulders(rng, spots):
    """Rounded bulges under the top edge, so the ridge isn't as straight as a wall from above.
    Each is (side, x, half length, how far it reaches, top)."""
    out = []
    for side, x, half, reach, top in spots:
        deep = rng.uniform(1.4, 2.4)
        out.append(Chunk(rng, (x, side * (reach - 1.7), top - deep), (half, 1.7, deep), (side * rng.uniform(-8, 4), rng.uniform(-6, 6), rng.uniform(-16, 16)), 0.6, rng.uniform(-0.5, -0.1)))
    return out


def ridge(m, chunks, pinks, triangles=1240, seed=1, cracks=(), hollows=(), foot=0.8):
    """One long wall of chunks over the box that has to be covered. `cracks` are grooves:
    (side, x at the foot, x at the top, width), and `pinks` are patches of coral crust:
    ((x, y, z), radius). `hollows` are worn pockets: (side, x, z, width, height). `foot` is how much wider the rock gets toward the ground."""
    limits = m.spec["limits"]
    xs = np.linspace(-21, 21, int(42 / STEP) + 1)
    row = []  # around the middle, from one foot over the top to the other: point, direction
    side = np.linspace(0, TALL, int(TALL / STEP) + 1)
    row += [((-HALF, z), (-1, 0)) for z in side[:-1]]
    row += [((-HALF, TALL), (-math.cos(a), math.sin(a))) for a in np.linspace(0, math.pi / 2, 7)]
    row += [((y, TALL), (0, 1)) for y in np.linspace(-HALF, HALF, 24)[1:-1]]
    row += [((HALF, TALL), (math.sin(a), math.cos(a))) for a in np.linspace(0, math.pi / 2, 7)]
    row += [((HALF, z), (1, 0)) for z in side[:-1][::-1]]
    k = len(row)
    start = np.array([(x, p[0], p[1]) for x in xs for p, _ in row])
    way = np.array([(0, d[0], d[1]) for x in xs for _, d in row])

    far, who = skin(start, way, chunks, 0.1)
    skirt = np.clip(1 - start[:, 2] / 5.5, 0, 1) * np.abs(way[:, 1])
    far = np.maximum(far, 0.1 + foot * skirt * (1 + 0.8 * bumps(start, 3.0, seed)))
    far += 0.05 * bumps(start, 1.3, seed + 1) + 0.15 * bumps(start, 3.5, seed + 2)
    for s, x0, x1, width in cracks:
        t = start[:, 2] / TALL
        wind = x0 + (x1 - x0) * t + 0.5 * np.sin(t * 7 + x0)
        off = np.abs(start[:, 0] - wind) / width
        mine = np.sign(start[:, 1]) == s if s else np.ones(len(start), bool)
        far = np.where(mine, np.minimum(far, 0.08 + np.clip(off - 0.25, 0, None) * 2.2 + 3 * (off > 1)), far)
    for s, x, z, wide, high in hollows:
        r = np.hypot((start[:, 0] - x) / wide, (start[:, 2] - z) / high) + 0.2 * bumps(start, 1.6, seed + 5)
        mine = (np.sign(start[:, 1]) == s) & (r < 1.15)
        far = np.where(mine, np.minimum(far, 0.06 + 1.5 * np.clip(r - 0.35, 0, None) ** 1.5), far)
    # The ends go into a post, so they stay slim and low.
    end = np.clip((20.4 - np.abs(start[:, 0])) / 2.8, 0, 1)
    far = np.minimum(far, 0.3 + 1.6 * end)
    with np.errstate(divide="ignore"):
        most = np.minimum((limits[1][1] - HALF) / np.maximum(np.abs(way[:, 1]), 1e-9), (limits[2][1] - TALL) / np.maximum(way[:, 2], 1e-9))
    far = np.clip(far, 0.06, most)
    points = start + way * far[:, None]
    n = len(xs)
    faces = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)]
    faces += [(i * k + k - 1, (i + 1) * k + k - 1, (i + 1) * k, i * k) for i in range(n - 1)]
    faces += [tuple(range(k)), tuple(range((n - 1) * k, n * k))]
    shell = solid(m, points, faces, triangles, limits)
    paint_rock(shell, chunks, points, far, who, seed, pinks)
    return shell


def solid(m, points, faces, triangles, limits):
    """The thinned rock, flat at the foot and ends, that covers its box."""
    for more in range(0, 60, 4):
        shell = clean(reduce(points, faces, triangles + more), limits)
        flatten(shell, limits)
        if cover(shell, m.spec["cover"], limits):
            return shell
    raise RuntimeError("can't cover the box")


def flatten(shell, limits):
    for v in shell.bm.verts:
        if v.co.z < 0.06 or v.co.z < 0.9 and any(f.normal.z < -0.8 for f in v.link_faces):
            v.co.z = 0
        if limits[0][1] > 10 and abs(v.co.x) > 20.5:
            v.co.x = math.copysign(21, v.co.x)


def paint_rock(shell, chunks, points, far, who, seed, pinks, tall=12.5):
    sunken = depth_at(points, far)
    tree = KDTree(len(points))
    for i, p in enumerate(points):
        tree.insert(Vector(p), i)
    tree.balance()
    at = Vector((seed * 3.7, seed * 11.1, 4.2))

    def tone(c, n):
        block = who[tree.find(c)[1]]
        t = 2.05 - 2.2 * max(n.z, 0) + 2.0 * max(-n.z, 0)
        t += 1.5 * max(0, 1 - c.z / 4.5) - 0.7 * max(0, (c.z - 7) / (tall - 7)) * (1 - max(n.z, 0))
        t += 2.6 * max(0, sunken(c) - 0.1)
        t += chunks[block].tone if block >= 0 else 0.45
        return t + (0.35 + 0.5 * max(n.z, 0)) * noise.noise(c / 2.5 + at)

    def pink(c, n):
        if n.z < -0.15 or sunken(c) > 0.3:
            return False
        near = min((c - Vector(p)).length / r for p, r in pinks) if pinks else 9
        return near + 0.25 * noise.noise(c / 1.5 + at) < 1

    color(shell, tone, pink)


# ------------------------------------------------------------- post, boulders


def post(m, chunks, pinks, triangles=560, seed=1, foot=0.35):
    """A round stump of chunks around the vertical axis."""
    limits, core = m.spec["limits"], 3.25
    n = 110
    turns = np.linspace(0, 2 * math.pi, n, endpoint=False)
    row = [((core, z), (1, 0)) for z in np.linspace(0, TALL, 62)[:-1]]
    row += [((core, TALL), (math.cos(a), math.sin(a))) for a in np.linspace(0, math.pi / 2, 7)]
    row += [((r, TALL), (0, 1)) for r in np.linspace(core, 0.15, 16)[1:]]
    k = len(row)
    start = np.array([(p[0] * math.cos(t), p[0] * math.sin(t), p[1]) for t in turns for p, _ in row])
    way = np.array([(d[0] * math.cos(t), d[0] * math.sin(t), d[1]) for t in turns for _, d in row])
    far, who = skin(start, way, chunks, 0.06)
    level = np.hypot(way[:, 0], way[:, 1])
    far = np.maximum(far, foot * np.clip(1 - start[:, 2] / 4, 0, 1) * level * (1 + 0.8 * bumps(start, 2.5, seed)))
    far += 0.05 * bumps(start, 1.3, seed + 1) + 0.1 * bumps(start, 3.0, seed + 2)
    most = np.minimum((4.2 - core) / np.maximum(level, 1e-9), (limits[2][1] - TALL) / np.maximum(way[:, 2], 1e-9))
    points = start + way * np.clip(far, 0.05, most)[:, None]
    faces = [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)]
    faces += [tuple(i * k for i in range(n)), tuple(i * k + k - 1 for i in range(n))]
    shell = solid(m, points, faces, triangles, limits)
    paint_rock(shell, chunks, points, far, who, seed, pinks)
    return shell


def boulder(m, chunks, pinks=(), triangles=190, seed=1):
    """A loose rock around the origin, with no foot: chunks seen from the middle, then
    stretched to fill the limits."""
    limits = m.spec["limits"]
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    way = np.array([tuple(v.co.normalized()) for v in bm.verts])
    bm.verts.index_update()
    faces = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    start = np.zeros_like(way)
    far, who = skin(start, way, chunks, 0.5)
    points = way * (far + 0.06 * bumps(way * 2, 1.1, seed))[:, None]
    shell = reduce(points, faces, triangles)
    lo, hi = [[f(v.co[i] for v in shell.bm.verts) for i in range(3)] for f in (min, max)]
    fit = [((a + b) / 2, (l + h) / 2, (h - l - 0.04) / (b - a)) for a, b, (l, h) in zip(lo, hi, limits)]
    for v in shell.bm.verts:
        v.co = Vector([(v.co[i] - was) * scale + now for i, (was, now, scale) in enumerate(fit)])
    clean(shell, limits)
    at = Vector((seed * 3.7, seed * 11.1, 4.2))
    moved = [[(p[i] - was) * scale + now for i, (was, now, scale) in enumerate(fit)] for p in points[::4]]
    sunken = depth_at(moved, [Vector(p).length for p in moved])

    def tone(c, n):  # used any way up, so the top is only a little paler
        return 1.7 - 1.3 * n.z - 0.2 * c.z / 2 + 0.9 * noise.noise(c / 1.6 + at) + 3.0 * max(0, sunken(c, 1.0) - 0.12)

    def pink(c, n):
        return any((c - Vector(p)).length < r for p, r in pinks)

    return color(shell, tone, pink)

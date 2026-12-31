"""The cargo ship's hull, for ShipHullStern, ShipHullMiddle and ShipHullBow.

Everything here is in Studio's axes in the ship frame: deck level is Y 0, the middle of the
beam X 0, the bow toward +Z. `Hull` turns it into Blender's when it makes the shell.

The hull is one surface, `surf(u, y)`, where u runs along the ship: it is Z on the flat part, and past
that a position that follows the raked stem or the tucked stern. All three pieces cut it at the
same heights, so their ends match by themselves.

Stripes, rust, seams and patches are flat areas painted on that surface. They are cut into it
as polygons in (u, y), so nothing lies on top of anything and nothing flickers.
"""

from mapkit import *
from mathutils.geometry import delaunay_2d_cdt

FLAT = (-46, 38)  # where the sides are flat
STERN, STEM = -54, 63
SPLITS = (-14, 30)
HALF = 13
WALL = 0.5  # bulwark thickness
FORE = 4.6  # height of the forecastle deck, which starts at Z 38

# Every ring of the hull has these heights, up to the bulwark.
LEVELS = [-32, -30.4, -28, -23.5, -18.8, -18, -13, -8, -3, 0]
TOPS = [(-54, 1.8), (34, 1.8), (35.5, 2.4), (38, 5.5), (42, 6.1), (50, 6.5), (63, 7.15)]


def lerp(points, x):
    for (a, p), (b, q) in zip(points, points[1:]):
        if x <= b:
            return p + (q - p) * max(0, (x - a) / (b - a))
    return points[-1][1]


def r3(*p):
    return tuple(round(float(c), 3) + 0.0 for c in p)


def top(u):
    return round(lerp(TOPS, u), 3)


def surf(u, y):
    """(half width, Z) of the outside."""
    half = lerp([(-32, 9.6), (-30.4, 12.2), (-28, HALF)], y)
    if u > FLAT[1]:
        t = (u - FLAT[1]) / (STEM - FLAT[1])
        stem = lerp([(-32, 57), (-28, 58.2), (-18, 58.5), (-8, 58.9), (-3, 59.4), (0, 60.1), (7.15, 63)], y)
        p = lerp([(-32, 1.3), (-18, 1.42), (-3, 1.95), (6, 2.6)], y)
        q = lerp([(-18, 1.0), (6, 0.9)], y)
        return r3(half * (1 - t**p) ** q, FLAT[1] + t * (stem - FLAT[1]))
    if u < FLAT[0]:
        t = (FLAT[0] - u) / (FLAT[0] - STERN)
        tuck = lerp([(-32, 3.9), (-14, 0.36)], y)  # leaves room for the strake
        narrow = lerp([(-32, 0.45), (-14, 0.25)], y)
        return r3(half * (1 - narrow * t**2.2), FLAT[0] - t * (FLAT[0] - STERN - tuck))
    return r3(half, u)


def normal(u, y):
    """Outward direction (x, z) of the +X side, seen from above."""
    if FLAT[0] <= u <= FLAT[1]:
        return 1.0, 0.0
    a, b = surf(max(STERN, u - 0.05), y), surf(min(STEM, u + 0.05), y)
    d = Vector((b[1] - a[1], a[0] - b[0])).normalized()
    return d.x, d.y


def inner(u, y):
    """(half width, Z) of the bulwark's inside."""
    if u >= STEM:
        return r3(0, surf(u, y)[1] - 1.0)
    x, z = surf(u, y)
    if u <= STERN:
        return r3(x - WALL * 1.15, z + WALL)
    n = normal(u, y)
    return r3(x - n[0] * WALL, z - n[1] * WALL)


def frame(u, y, side=-1):
    """A matrix onto the hull, for things that hang there: local X runs along it toward the bow, Y
    up along it and Z out of it. In Blender's axes."""
    at = lambda u, y: S(side * surf(u, y)[0], y, surf(u, y)[1])
    a, up = (at(u + 0.1, y) - at(u - 0.1, y)).normalized(), (at(u, y + 0.1) - at(u, y - 0.1)).normalized()
    out = a.cross(up).normalized()
    if out.x * side < 0:
        out, a = -out, -a
    m = Matrix((a, out.cross(a), out)).transposed().to_4x4()
    m.translation = at(u, y)
    return m


def onto(shell, m):
    # Not deform(): it finds the outside from the normals of before the move.
    bmesh.ops.transform(shell.bm, matrix=m, verts=shell.bm.verts)
    shell.bm.normal_update()
    return shell


def inside(p, poly):
    x, y = p
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def panel(outline, lines, areas, base):
    """Cut a flat outline along `lines` and around the painted `areas`, [(polygon, color)], later
    ones on top. Returns [(triangle, color)]. `base(x, y)` colors the rest."""
    points, edges = [], []

    def add(path, closed):
        start = len(points)
        points.extend(Vector(r3(*p)) for p in path)
        n = len(path)
        edges.extend((start + i, start + (i + 1) % n) for i in range(n if closed else n - 1))

    outline = [r3(*p) for p in outline]
    areas = [([r3(*p) for p in poly], color) for poly, color in areas]
    add(outline, True)
    for line in lines:
        add(line, False)
    for poly, _ in areas:
        add(poly, True)
    verts, _, faces, *_ = delaunay_2d_cdt(points, edges, [], 0, 0.01)
    out = []
    for f in faces:
        tri = [r3(*verts[i]) for i in f]
        (ax, ay), (bx, by), (cx, cy) = tri
        if abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay)) < 1e-5:
            continue
        mid = ((ax + bx + cx) / 3, (ay + by + cy) / 3)
        if not inside(mid, outline):
            continue
        color = base(*mid)
        for poly, c in areas:
            if inside(mid, poly):
                color = c
        out.append((tri, color))
    return out


def paint(u, y):
    if y > -3:
        return "ShipWhite"
    if y > -18:
        return "HullBlue"
    return "ShipWhite" if y > -18.8 else "HullRed"


# ------------------------------------------------------------- painted areas


def rect(u0, u1, y0, y1):
    return [(u0, y0), (u1, y0), (u1, y1), (u0, y1)]


def rust(rng, u, y, wide, long):
    """A streak running down from (u, y): a worn edge with a dark middle."""
    def tongue(w, l, ragged):
        lean = rng.uniform(-0.12, 0.12) * w
        k = rng.uniform(0.35, 0.6)
        s = rng.choice((-1, 1))
        pts = [(-w, 0), (-w * 0.8, -l * 0.25), (-w * 0.62, -l * k), (-w * 0.25, -l * (k - 0.08)), (lean, -l),
               (w * 0.3, -l * 0.5), (w * 0.55, -l * 0.62), (w * 0.8, -l * 0.2), (w, 0)] if ragged else \
              [(-w, 0), (-w * 0.6, -l * 0.4), (lean, -l), (w * 0.45, -l * 0.45), (w, 0)]
        return [(u + s * a, y + b) for a, b in (pts if s > 0 else pts)][:: s]
    return [(tongue(wide / 2, long, True), "HullRedDark"), (tongue(wide * 0.26, long * 0.72, False), "RustDark")]


def patch(rng, u, y, wide, tall, color, n=7):
    out = []
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / n
        k = rng.uniform(0.7, 1.05)
        out.append((u + wide / 2 * k * math.cos(a), y + tall / 2 * k * math.sin(a)))
    return (out, color)


def wear(rng, u0, u1, deep=2.6, color="HullRedDark"):
    """Worn paint hanging down from the waterline, with a ragged lower edge."""
    n = max(4, round((u1 - u0) / 1.5))
    low = []
    for i in range(1, n):
        k = math.sin(math.pi * i / n) ** 0.5
        low.append((u0 + (u1 - u0) * (i + rng.uniform(-0.35, 0.35)) / n, -18.8 - deep * k * rng.uniform(0.4, 1)))
    return ([(u0, -18.8)] + low + [(u1, -18.8)], color)


def plating(us, x, z0, z1):
    """Weld seams on the deck: across it at each of `us`, and two along it."""
    across = [([(-x, u - 0.06), (x, u - 0.06), (x, u + 0.06), (-x, u + 0.06)], "RustDark") for u in us]
    return across + [([(a - 0.06, z0), (a + 0.06, z0), (a + 0.06, z1), (a - 0.06, z1)], "RustDark") for a in (-11.45, 11.45)]


def scupper(rng, u, wide=1.5, rusty=None):
    """A drain slot at the foot of the bulwark, and what ran out of it."""
    out = rust(rng, u, 0.35, *rusty) if rusty else []
    return out + [(rect(u - wide / 2, u + wide / 2, 0.15, 0.65), "Ink")]


def seams(us, y0=-17.98, y1=-3.02):
    return [(rect(u - 0.07, u + 0.07, y0, y1), "HullBlueDark") for u in us]


# --------------------------------------------------------------------- hull


class Hull:
    """The closed skin of one piece, from u0 to u1."""

    def __init__(self, u0, u1):
        self.u0, self.u1 = u0, u1
        self.index, self.verts, self.faces, self.colors = {}, [], [], []
        # Where the plan or the bulwark's top bends.
        bends = [-54, -53, -51, -48.5, -46, 34, 35.5, 38, 42, 46, 50, 54, 57.5, 60.5, 63]
        self.us = sorted({u0, u1} | {u for u in bends if u0 < u < u1})

    def face(self, points, color):
        ids = []
        for p in points:
            p = r3(*p)
            i = self.index.setdefault(p, len(self.verts))
            if i == len(self.verts):
                self.verts.append(p)
            if i not in ids:
                ids.append(i)
        if len(ids) > 2:
            self.faces.append(ids)
            self.colors.append(color)

    def side(self, sign, areas=(), holes=()):
        """One side. `holes` are (polygon, depth), dark recesses with a closed back."""
        u0, u1, us = self.u0, self.u1, self.us
        outline = [(u, LEVELS[0]) for u in us] + [(u1, y) for y in LEVELS[1:]]
        outline += [(u, top(u)) for u in reversed(us)] + [(u0, y) for y in reversed(LEVELS[1:])]
        lines = [[(u0, y), (u1, y)] for y in (-30.4, -28, -18.8, -18, -3)]
        for a, b in ((max(u0, FLAT[1]), u1), (u0, min(u1, FLAT[0]))):
            if a < b:  # the curved ends need every height and bend
                lines += [[(a, y), (b, y)] for y in (-23.5, -13, -8, 0)]
                lines += [[(u, LEVELS[0]), (u, top(u))] for u in us if a <= u <= b and u0 < u < u1]
                if a >= FLAT[1]:
                    lines += [[(38, 3.5), (b, 3.5)]]
        areas = list(areas) + [(poly, ("hole", depth)) for poly, depth in holes]
        cut = {}
        for tri, color in panel(outline, lines, areas, paint):
            at = [(sign * surf(u, y)[0], y, surf(u, y)[1]) for u, y in tri]
            if not isinstance(color, tuple):
                self.face(at, color)
                continue
            back = [(x - sign * color[1], y, z) for x, y, z in at]
            self.face(back, "Ink")
            for i in range(3):
                j = (i + 1) % 3
                key = frozenset((at[i], at[j]))
                if key in cut:
                    del cut[key]  # between two triangles of the hole
                else:
                    cut[key] = (at[i], at[j], back[j], back[i])
        for wall in cut.values():
            self.face(wall, "RustDark")

    def deck(self, areas=(), holes=()):
        """Deck, bulwarks and bottom. `holes` are (x0, x1, z0, z1, depth), open holds."""
        us = self.us
        for a, b in zip(us, us[1:]):
            for s in (-1, 1):
                rim = [(s * surf(u, top(u))[0], top(u), surf(u, top(u))[1]) for u in (a, b)]
                lip = [(s * inner(u, top(u))[0], top(u), inner(u, top(u))[1]) for u in (a, b)]
                floor = FORE if a >= FLAT[1] else 0
                foot = [(s * inner(u, floor)[0], floor, inner(u, floor)[1]) for u in (b, a)]
                if b == FLAT[1]:  # the step up to the forecastle
                    foot.insert(0, (s * inner(b, FORE)[0], FORE, inner(b, FORE)[1]))
                self.face([rim[0], rim[1], lip[1], lip[0]], "ShipWhite")
                self.face(lip + foot, "ShipWhite")
        for lo, hi, floor in ((self.u0, min(self.u1, FLAT[1]), 0), (max(self.u0, FLAT[1]), self.u1, FORE)):
            if lo >= hi:
                continue
            edge = [inner(u, floor) for u in us if lo <= u <= hi]
            outline = edge + [(-x, z) for x, z in reversed(edge) if x > 0]
            mine = [a for a in areas if inside(a[0][0], [r3(*p) for p in outline])]
            mine += [([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], ("hole", d)) for x0, x1, z0, z1, d in holes]
            for tri, color in panel(outline, [], mine, lambda x, z: "DeckRed"):
                deep = color[1] if isinstance(color, tuple) else 0
                self.face([(x, floor - deep, z) for x, z in tri], "Ink" if deep else color)
        for x0, x1, z0, z1, d in holes:
            c = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
            for (xa, za), (xb, zb) in zip(c, c[1:] + c[:1]):
                self.face([(xa, 0, za), (xb, 0, zb), (xb, -d, zb), (xa, -d, za)], "HullBlueDark")
        if self.u0 < FLAT[1] < self.u1:
            x = inner(FLAT[1], 0)[0]
            self.face([(-x, 0, 38), (x, 0, 38), (x, FORE, 38), (-x, FORE, 38)], "ShipWhite")
        edge = [surf(u, LEVELS[0]) for u in us]
        self.face([(x, LEVELS[0], z) for x, z in edge] + [(-x, LEVELS[0], z) for x, z in reversed(edge)], "HullRedDark")

    def joint(self, u):
        """Close the end at a split. Nobody sees it."""
        half = [(surf(u, y)[0], y) for y in LEVELS + [top(u)]] + [(inner(u, y)[0], y) for y in (top(u), 0)]
        self.face([(x, y, u) for x, y in half] + [(-x, y, u) for x, y in reversed(half)], "HullRedDark")

    def transom(self, areas=()):
        """The flat stern, with its bulwark."""
        ys = LEVELS + [top(STERN)]
        z = lambda y: surf(STERN, y)[1]
        half = [(surf(STERN, y)[0], y) for y in ys]
        outline = half + [(-x, y) for x, y in reversed(half)]
        lines = [[(-x, y), (x, y)] for x, y in half[1:-1]]
        for tri, color in panel(outline, lines, areas, paint):
            self.face([(x, y, z(y)) for x, y in tri], color)
        y = top(STERN)
        (x0, z0), (x1, z1), (x2, z2) = surf(STERN, y), inner(STERN, y), inner(STERN, 0)
        self.face([(-x0, y, z0), (x0, y, z0), (x1, y, z1), (-x1, y, z1)], "ShipWhite")
        self.face([(-x1, y, z1), (x1, y, z1), (x2, 0, z2), (-x2, 0, z2)], "ShipWhite")

    def shell(self):
        s = Shell([S(*v) for v in self.verts], self.faces)
        for f, c in zip(s.bm.faces, self.colors):
            f[s.layer] = propkit.SWATCH[c]
        return s


def strake(u0, u1, y=-7.5, color="HullBlueDark", out=0.35, tall=0.42):
    """A steel strip along both sides at one height, round the stern, and up to the stem."""
    us = sorted({u0, u1} | {u for u in (-53, -51, -48.5, -46, 38, 42, 46, 50, 54, 57.5, 60.5) if u0 < u < u1})

    def ring(u, s):
        x, z = surf(u, y)
        nx, nz = normal(u, y)
        if u == STERN:  # the corner, halfway between the side and the stern
            nx, nz = nx / (1 - nz), (nz - 1) / (1 - nz)
        d = 0.02 if u > 61 else out
        back = 0 if u in SPLITS else -0.3  # at a split it only touches the hull, or the ends flicker
        return [S(s * (x + nx * k), y + h, z + nz * k) for k, h in ((back, tall), (d, tall * 0.62), (d, -tall * 0.62), (back, -tall))]

    if u0 == STERN:
        return [loft([ring(u, -1) for u in reversed(us)] + [ring(u, 1) for u in us], color)]
    return [loft([ring(u, s) for u in us], color) for s in (-1, 1)]


# ------------------------------------------------------------------- cracks

# Along the crack from -0.5 to 0.5, and up in studs, with the torn branch going up near the bow end.
TORN = [
    [(-0.5, 0.1), (-0.39, 0.75), (-0.31, 0.5), (-0.21, 1.35), (-0.11, 0.95), (-0.01, 1.5), (0.07, 1.25), (0.2, 3.5), (0.21, 1.3),
     (0.31, 0.95), (0.38, 0.35), (0.5, -0.35), (0.36, -0.7), (0.26, -1.5), (0.16, -1.05), (0.03, -1.75), (-0.09, -1.15), (-0.2, -1.6),
     (-0.29, -0.65), (-0.41, -0.6)],
    [(-0.5, -0.25), (-0.36, 0.5), (-0.24, 1.2), (-0.12, 0.8), (0.0, 1.45), (0.12, 3.6), (0.17, 1.2), (0.32, 0.85), (0.5, 0.45),
     (0.34, -0.5), (0.22, -1.4), (0.08, -0.95), (-0.08, -1.7), (-0.2, -0.85), (-0.35, -0.95)],
]


def crack(u, y, wide, tilt, shape):
    """The outline of a crack in (u, y)."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    return [(u + a * wide * c - b * s, y + a * wide * s + b * c) for a, b in TORN[shape]]


def halo(rng, outline, u, y):
    """Scorched, rusty paint around a crack."""
    out = []
    for a, b in outline:
        d = Vector((a - u, b - y))
        d *= 1 + rng.uniform(0.35, 0.9) / d.length
        out.append((u + d.x, y + d.y))
    return (out, "HullRedDark")


def shard(outline, i, j, tip, out=1.1, curl=0.95, color="HullBlueDark"):
    """A plate torn out of the hull between points i and j of a crack, bent outward and back over
    the paint. `tip` is where its end lies, in (u, y)."""
    a, b, t = Vector(outline[i]), Vector(outline[j]), Vector(tip)
    mid = (a + b) / 2
    away = (t - mid)
    a, b = a + away.normalized() * 0.12, b + away.normalized() * 0.12
    side = (b - a) * 0.5
    x = -HALF
    thick = 0.2
    # Foot in the hull, knee standing out of it, tip lying further back.
    skew = Vector((-away.y, away.x)) * 0.16 * (1 if (i + j) % 4 else -1)  # so no two look alike
    steps = [(mid, 1.0, -0.1 - 0.01 * i), (mid + away * 0.35, 0.8, out * 0.6), (mid + away * 0.7 + skew, 0.5, out * 0.92 - thick), (t, 0.14, out * curl - thick)]
    rings = []
    for k, (c, w, o) in enumerate(steps):
        c = c + away.normalized() * (0.12 if k == 0 else 0)
        p, q = c - side * w, c + side * w
        # The thickness goes across the plate, which starts upright and ends flat.
        lie = (0.0, 0.5, 0.85, 1.0)[k]
        back = away.normalized() * thick * (1 - lie)
        rings.append([
            S(x - o, p.y, p.x), S(x - o, q.y, q.x),
            S(x - o - thick * lie, q.y - back.y, q.x - back.x), S(x - o - thick * lie, p.y - back.y, p.x - back.x),
        ])
    return loft(rings, color)


# ------------------------------------------------------------------ fittings


def bollards(x, y, z, turn=0):
    """A pair of mooring posts on a plate, along Z."""
    out = [box((0.9, 2.4, 0.2), (0, 0, 0.08), "HullBlueDark")]
    for d in (-0.65, 0.65):
        out.append(lathe([(0.32, 0.1), (0.3, 0.85), (0.46, 0.95), (0.4, 1.15)], 7, "Z", ["HullBlueDark", "ShipWhite", "ShipWhite"]).paint("ShipWhite", lambda c, n: n.z > 0.8).move(0, d, 0))
    at = S(x, y, z)
    return [s.rotate("Z", turn).move(*at) for s in out]


def outlet(u, y, side=-1, r=0.38):
    """The end of a drain pipe in the side."""
    p = lathe([(r, -0.2), (r, 0.33), (r * 0.62, 0.3)], 8, "Z", "HullBlueDark")
    p.paint("Ink", lambda c, n: n.z > 0.9 and c.xy.length < r * 0.5)
    return onto(p, frame(u, y, side))

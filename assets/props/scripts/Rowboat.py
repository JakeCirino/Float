"""Rowboat: a lapped-plank dinghy. The hollow collider sets the inside: floor at
Z = +0.25, walls about 0.5 thick. The hull stays wide until the last third."""

from propkit import *

p = Prop("Rowboat")

# Half of the hull seen from above, stern to just before the bow:
# y, half width at the rim, half width at the bottom, rim height, bottom height.
STATIONS = [
    (-5.88, 1.98, 1.55, 0.64, -0.90),
    (-3.60, 2.30, 1.88, 0.60, -0.90),
    (-1.00, 2.38, 1.98, 0.58, -0.90),
    (1.20, 2.33, 1.85, 0.60, -0.90),
    (2.80, 2.03, 1.42, 0.65, -0.89),
    (4.00, 1.50, 0.90, 0.71, -0.82),
    (4.95, 0.82, 0.38, 0.77, -0.70),
]
BOW = (5.74, 5.15, 0.82, -0.55)  # tip y at the rim and at the bottom, rim and bottom height
N = len(STATIONS)
COUNT = 2 * N + 1


def outline(s, off=0.0, dz=0.0, z=None):
    """The hull seen from above at height s (0 bottom, 1 rim), grown by `off`.
    Runs up the +X side, round the tip and back down the -X side."""
    k = s ** 0.7  # sides curve out quickly, then stand up
    half = [(b + (a - b) * k, y * (1 - 0.03 * (1 - s)), lo + (hi - lo) * s) for y, a, b, hi, lo in STATIONS]
    tip = (0.0, BOW[1] + (BOW[0] - BOW[1]) * s, BOW[3] + (BOW[2] - BOW[3]) * s)
    pts = half + [tip] + [(-x, y, h) for x, y, h in reversed(half)]
    out = []
    for i, (x, y, h) in enumerate(pts):
        a, b = Vector(pts[i - 1][:2]), Vector(pts[(i + 1) % COUNT][:2])
        here = Vector((x, y))
        d1, d2 = (here - a).normalized(), (b - here).normalized()
        n1, n2 = Vector((d1.y, -d1.x)), Vector((d2.y, -d2.x))
        q = here + (n1 + n2) * (off / (1 + n1.dot(n2)))
        out.append((q.x, q.y, (h if z is None else z) + dz))
    return out


def skin(rings, colors, bottom, top):
    """Like loft, but the two ends are planked straight across instead of fanned."""
    verts = [v for r in rings for v in r]
    faces, paints = [], []
    for r, color in enumerate(colors):
        for i in range(COUNT):
            j = (i + 1) % COUNT
            faces.append((r * COUNT + i, r * COUNT + j, (r + 1) * COUNT + j, (r + 1) * COUNT + i))
            paints.append(color)
    for start, color in ((0, bottom), ((len(rings) - 1) * COUNT, top)):
        for i in range(N):
            a, b, c, d = i, i + 1, COUNT - 2 - i, COUNT - 1 - i
            faces.append(tuple(start + k for k in ((a, b, d) if b == c else (a, b, c, d))))
            paints.append(color)
    shell = Shell(verts, faces)
    for f, color in zip(shell.bm.faces, paints):
        f[shell.layer] = SWATCH[color]
    return shell


# Hull skin: up the outside, over the rim, down to the inside floor. Each plank laps
# over the one below, with a dark seam painted just under the lap so it reads from afar.
LAP = 0.10
SEAM = 0.13
rings, colors = [outline(0)], []


def band(color, *where, **height):
    rings.append(outline(*where, **height))
    colors.append(color)


for top, lap in ((0.36, 0), (0.70, LAP)):
    band("Tan", top - SEAM / 1.5, lap * 0.3)
    band("Brown", top, 0)
    band("Brown", top, LAP)
band("Red", 1)
band("Brown", 1, 0.12)
band("Brown", 1, 0.12, 0.11)
band("Brown", 1, 0.06, 0.17)
band("Brown", 1, -0.36, 0.17)
band("Brown", 1, -0.36, -0.02)
band("Brown", 1, -0.46, z=0.2)
p.add(skin(rings, colors, "Tan", "Brown"))

# Keel, running into the stem post up the bow, and two bilge runners.
KEEL = [(-5.6, -1.0), (4.5, -1.0), (5.3, -0.75), (6.0, 0.88), (5.9, 1.0), (5.5, 1.0), (5.5, 0.4), (4.9, -0.45), (3.4, -0.8), (-5.6, -0.8)]
p.add(prism(KEEL, 0.34, "X", color="Brown"))
for x in (-1.0, 1.0):
    p.add(box((0.24, 7.2, 0.2), (x, -1.6, -0.87), "Brown"))

# Stern post, tucked under the red plank.
p.add(prism([(-5.3, -0.94), (-5.84, -0.94), (-5.9, 0.22), (-5.3, 0.22)], 0.42, "X", color="Brown"))

# Crowned board across the top of the stern.
p.add(prism([(0.7, -1.8), (0.7, 1.8), (0.88, 1.65), (1.0, 0.95), (1.0, -0.95), (0.88, -1.65)], 0.34, "Y", (0, -5.76, 0), "Brown"))

# Small deck in the bow, just below the rim. Its sides are hidden inside the rim.
p.add(prism([(-1.3, 3.95), (1.3, 3.95), (0.68, 4.9), (0.0, 5.5), (-0.68, 4.9)], 0.18, "Z", (0, 0, 0.74), "Red"))

# Floorboards, with gaps that show the dark floor between them.
for x, front in ((-1.02, 2.5), (0, 3.5), (1.02, 2.5)):
    p.add(box((0.86, front + 5.0, 0.2), (x, (front - 5.0) / 2, 0.17), "Tan"))

# Two bench seats, let into the side walls.
for y in (1.5, -2.6):
    p.add(box((4.1, 1.15, 0.22), (0, y, 0.54), "Red", 0.05))

# Oarlocks: chunky U shapes on the rim.
LOCK = [(-1.08, 0.7), (-0.12, 0.7), (-0.12, 1.0), (-0.4, 1.0), (-0.46, 0.86), (-0.74, 0.86), (-0.8, 1.0), (-1.08, 1.0)]
for sx in (-1, 1):
    p.add(prism(LOCK, 0.28, "X", (sx * 2.24, 0, 0), "Tan"))

p.finish()

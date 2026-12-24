"""Armchair: a plump club chair from the same living room as the Couch.

Its own signature shapes: a high arched back with diamond tufting, and scroll arms that
swoop down to the front, each ending in a big button.
"""

from propkit import *

p = Prop("Armchair")
M = "Maroon"


def shrink(outline, by):
    """Pull an outline in by about `by` on every side."""
    us, vs = [u for u, _ in outline], [v for _, v in outline]
    cu, cv = (min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2
    ku = 1 - 2 * by / (max(us) - min(us))
    kv = 1 - 2 * by / (max(vs) - min(vs))
    return [(cu + (u - cu) * ku, cv + (v - cv) * kv) for u, v in outline]


def button(x, y, z, profile, tilt=0):
    """A six-sided button facing +Y, its base at y."""
    return lathe(profile, 6, "Y", "Brown").rotate("X", tilt).move(x, y, z)


# Back. The front is a 5 x 5 grid: buttons pull their points in, the points between them
# puff out, and the folds run diagonally from button to button.
COLS = [-0.74, -0.37, 0.0, 0.37, 0.74]
ROWS = [-0.14, 0.24, 0.59, 0.94, 1.2]
BUTTONS = [(1, 3), (3, 3), (2, 2), (1, 1), (3, 1)]
lean = lambda z: -0.13 * max(z, -0.2)


def front(i, j):
    edge = i in (0, 4) or j in (0, 4)
    y = -0.72 + (-0.12 if (i, j) in BUTTONS else -0.14 if j == 4 else -0.08 if edge else 0.06 if (i + j) % 2 else 0)
    x, z = COLS[i], ROWS[j]
    if j == 4:  # follow the arch
        x, z = x * 0.9, z + 0.08 - 0.15 * (x / 0.74) ** 2
    return (x, y + lean(z), z)


# Around it, a fat rounded rim, then a flat back with a sunken panel. The rim needs fewer
# points than the grid's edge, so the first band is stitched with triangles.
HALF = [(0.42, 1.45), (0.87, 1.24), (1.09, 0.88), (1.1, 0.2), (1.04, -1.18)]
RIM = [(0, 1.5)] + HALF + [(-x, z) for x, z in reversed(HALF)]
EDGE = [((2, 4), 0), ((3, 4), 1), ((4, 4), 2), ((4, 3), 3), ((4, 2), 3), ((4, 1), 4), ((4, 0), 5), ((3, 0), 5),
        ((2, 0), 5), ((1, 0), 6), ((0, 0), 6), ((0, 1), 7), ((0, 2), 8), ((0, 3), 8), ((0, 4), 9), ((1, 4), 10)]

verts = [front(i, j) for j in range(5) for i in range(5)]
faces = []
for j in range(4):
    for i in range(4):
        a, b, c, d = j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5
        faces += [(a, b, c), (a, c, d)] if (i + j) % 2 == 0 else [(a, b, d), (b, c, d)]
N = len(RIM)
for by, y in ((0, -1.06), (0.1, -1.32), (0.24, -1.33), (0.28, -1.25)):
    verts += [(x, y + lean(z), z) for x, z in (shrink(RIM, by) if by else RIM)]
for ((i, j), k), ((i2, j2), k2) in zip(EDGE, EDGE[1:] + EDGE[:1]):
    a, b = j * 5 + i, j2 * 5 + i2
    faces.append((a, b, 25 + k2, 25 + k) if k != k2 else (a, b, 25 + k))
for ring in (25, 25 + N, 25 + 2 * N):
    faces += [(ring + k, ring + (k + 1) % N, ring + N + (k + 1) % N, ring + N + k) for k in range(N)]
faces.append(tuple(range(25 + 3 * N, 25 + 4 * N)))
p.add(Shell(verts, faces, M))
for i, j in BUTTONS:
    x, y, z = front(i, j)
    p.add(button(x, y, z, [(0, -0.05), (0.135, 0.055), (0, 0.13)], 7))

# Base under the cushion.
p.add(loft([[(x, y, z) for y, z in [(-1.1, -1.16), (1.16, -1.16), (1.28, -1.04), (1.28, -0.45), (-1.1, -0.45)]]
            for x in (-1.0, 1.0)], M))

# One fat seat cushion, bulging out past the arms, with a dent where people sit.
SEAT = [(1.22, -0.62), (1.45, -0.42), (1.45, -0.18), (1.2, 0.0), (0.2, 0.02), (-0.9, -0.05)]
rings = []
for x, by, puff in ((-0.8, 0.2, 0), (-0.6, 0, 0), (0, 0, 1), (0.6, 0, 0), (0.8, 0.2, 0)):
    ring = shrink(SEAT, by) if by else SEAT
    rings.append([(x, y + (0.05 * puff if y > 1.3 else 0), z + puff * (0.07 if z > -0.1 and y > 1 else -0.06 if y > 0 and z > 0 else 0))
                  for y, z in ring])
p.add(loft(rings, M))

# Scroll arms: a fat roll overhanging a narrower panel, higher at the back.
ARM = [(0.76, -1.18), (1.34, -1.18), (1.34, -0.2), (1.47, -0.08), (1.5, 0.16), (1.36, 0.38), (1.06, 0.45), (0.79, 0.34), (0.69, 0.1)]
rings = [(-1.2, shrink(ARM, 0.1), 0.1), (-1.06, ARM, 0.1), (1.2, ARM, 0), (1.35, shrink(ARM, 0.1), 0)]
arm = loft([[(x, y, z + (up if z > -0.5 else 0)) for x, z in ring] for y, ring, up in rings], M)
p.add(arm, arm.mirrored("X"))
for sx in (-1, 1):
    p.add(button(1.095 * sx, 1.35, 0.12, [(0.17, -0.04), (0.13, 0.08)]))

# Feet: stubby turned legs like the Couch's, splayed outward.
for sx in (-1, 1):
    for sy in (-1, 1):
        foot = cylinder(0.15, 0.4, "Z", 6, (0, 0, -1.3), "Brown", radius2=0.23)
        foot.deform(lambda v: (v.x + (0.07 * sx if v.z < -1.3 else 0), v.y + (0.06 * sy if v.z < -1.3 else 0), v.z))
        p.add(foot.move(1.08 * sx, 1.02 * sy))

p.finish(smooth_angle=52)

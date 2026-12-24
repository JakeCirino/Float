"""Portable gas cylinder on its side: valve and collar at +X, foot ring at -X."""
from propkit import *

SEGMENTS = 12
TOP = 2.0  # outer edge of the collar

p = Prop("PropaneTank")

# Body and foot ring are one spun shell, so no triangles are hidden between them.
# (radius, x) from inside the foot ring to the middle of the +X dome.
profile = [
    (0.58, -1.70), (0.60, -2.00), (0.76, -2.00), (0.76, -1.66),  # foot ring
    (0.88, -1.46), (1.00, -1.08),  # -X dome
    (1.00, -0.68), (1.00, 0.36),  # red band
    (1.00, 0.72), (0.86, 1.06), (0.46, 1.27),  # +X dome
]
p.add(lathe(profile, SEGMENTS, color=[
    "Steel", "Steel", "Steel", "White", "White", "White", "Red", "White", "White", "White",
]))
# The cap inside the foot ring is the bottom of the tank, not part of the ring.
p.shells[0].paint("White", lambda c, n: n.x < -0.99 and c.x > -1.8)


def collar(outer, inner, base, bar, top, posts):
    """A ring held up by posts, as one shell. `posts` lists the segments that reach
    down to `base`; the others are open below `bar`."""
    n = SEGMENTS
    rows = [(outer, base), (outer, bar), (outer, top), (inner, top), (inner, bar), (inner, base)]
    verts, index = [], {}

    def at(row, i):
        key = (row, i % n)
        if key not in index:
            r, x = rows[row]
            t = 2 * math.pi * key[1] / n
            index[key] = len(verts)
            verts.append((x, r * math.cos(t), r * math.sin(t)))
        return index[key]

    faces = []
    for i in range(n):
        j = i + 1
        for a, b in ((1, 2), (2, 3), (3, 4)):
            faces.append((at(a, i), at(a, j), at(b, j), at(b, i)))
        if i in posts:
            for a, b in ((0, 1), (4, 5), (5, 0)):
                faces.append((at(a, i), at(a, j), at(b, j), at(b, i)))
            for k in (i, j):
                faces.append((at(0, k), at(1, k), at(4, k), at(5, k)))
        else:
            faces.append((at(1, i), at(1, j), at(4, j), at(4, i)))
    return Shell(verts, faces, "Steel")


# Posts on the diagonals leave the valve in view from the front, back, top and bottom.
p.add(collar(0.80, 0.64, 0.92, 1.70, TOP, posts=(1, 4, 7, 10)))

# Valve: square body, side outlet facing the front, and a red handwheel inside the collar.
p.add(box((0.56, 0.40, 0.40), (1.40, 0, 0), "Steel"))
p.add(cylinder(0.15, 0.46, "Y", 6, (1.42, 0.33, 0), "Steel"))


def wheel_ring(grip, dip, x):
    """Four rounded grips with dips between them."""
    return [
        (x, r * math.cos(t), r * math.sin(t))
        for r, t in ((dip if i % 3 == 0 else grip, 2 * math.pi * i / 12) for i in range(12))
    ]


p.add(loft([wheel_ring(0.50, 0.36, 1.62), wheel_ring(0.42, 0.29, 1.90)], "Red"))

p.finish(smooth_angle=40)

"""Car front door off its hinges: a creased, bulging body with a raked window frame on top.

The outside faces +Y and the car's front is +X, so this is the left-hand door. Depth:
mirror 0.5, handle 0.44, crease 0.3, frame 0.1; then frame -0.2, body -0.26, inner
panel -0.34, armrest -0.5.
"""

from propkit import *

p = Prop("CarDoor")

REAR, FRONT, BELT, BACK = -2.0, 1.8, 0.3, -0.26


def slab(x0, x1, y0, y1, z0, z1, color):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), color)


def octagon(x0, x1, z0, z1, cut):
    return [(x1, z0 + cut), (x1, z1 - cut), (x1 - cut, z1), (x0 + cut, z1),
            (x0, z1 - cut), (x0, z0 + cut), (x0 + cut, z0), (x1 - cut, z0)]


def plate(points, y0, y1, slope, color):
    """A raised panel from y0 out to y1, its face drawn in by `slope` on every side."""
    cx = (max(x for x, _ in points) + min(x for x, _ in points)) / 2
    cz = (max(z for _, z in points) + min(z for _, z in points)) / 2
    pull = lambda v, c: v - math.copysign(slope, v - c)
    return loft([[(x, y0, z) for x, z in points], [(pull(x, cx), y1, pull(z, cz)) for x, z in points]], color)


# body: one cross-section swept along X, tucked in at both ends
SECTION = [  # (y, z), up the outside
    (0.06, -2.0), (0.18, -1.78), (0.26, -1.1), (0.19, -0.42), (0.31, -0.2), (0.17, 0.2), (0.07, BELT),
]
rings = []
for x, tuck, lift in ((REAR, 0.09, 0.24), (REAR + 0.22, 0, 0), (FRONT - 0.22, 0, 0), (FRONT, 0.09, 0.24)):
    ring = [(x, y - tuck, z + lift * max(0, -1.2 - z) / 0.8) for y, z in SECTION]
    rings.append(ring + [(x, BACK + tuck * 0.6, BELT), (x, BACK + tuck * 0.6, -2 + lift)])
p.add(loft(rings, "Blue"))

# window frame: a flat bar swept round the opening, with a Black seal on its inner edge
W = 0.27
PATH = [(1.74, 0.12), (0.72, 1.84), (0.42, 2.0), (-1.62, 2.0), (-1.87, 1.78), (-1.95, 0.12)]


def offset(path, d):
    """The path moved to its left by d, with mitred corners."""
    pts = [Vector(q) for q in path]
    seg = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    left = [Vector((-s.y, s.x)) for s in seg]
    out = [pts[0] + left[0] * d]
    for i in range(1, len(pts) - 1):
        n = (left[i - 1] + left[i]).normalized()
        out.append(pts[i] + n * d / n.dot(left[i]))
    return out + [pts[-1] + left[-1] * d]


lines = [(0, -0.2), (0, 0.03), (0.07, 0.1), (W - 0.07, 0.1), (W, 0.03), (W, -0.2)]  # (inset, y)
tracks = [[(q[0], y, q[1]) for q in offset(PATH, d)] for d, y in lines]
frame = p.add(loft([list(r) for r in zip(*tracks)], "Blue"))
for i, f in enumerate(list(frame.bm.faces)[: 6 * (len(PATH) - 1)]):
    if i % 6 in (3, 4):
        f[frame.layer] = SWATCH["Black"]
p.add(slab(-1.75, 1.45, -0.15, 0.03, 0.2, BELT + 0.07, "Black"))

# mirror: a pod on a stalk off the sail that fills the front corner of the window
p.add(prism([(0.25, 1.6), (0.25, 0.85), (0.95, 1.1)], 0.18, "Y", (0, -0.05, 0), "Black"))
pod = []
for x, k in ((1.02, 0.9), (1.14, 1.0), (1.62, 0.92), (1.84, 0.55)):
    pod.append([(x, 0.5 - 0.17 * (1 - k) - 0.17 + 0.17 * k * a, 0.86 + 0.33 * k * b)
                for a, b in ((1, 0.55), (0.45, 1), (-1, 1), (-1, -1), (0.45, -1), (1, -0.55))])
p.add(loft(pod, "Black").inset(0.06, 0, lambda c, n: n.x < -0.9, "Steel"))
p.add(loft([[(x + dx, y, z + dz) for dx, dz in ((0.13, 0.1), (-0.13, 0.1), (-0.13, -0.1), (0.13, -0.1))]
            for x, y, z in ((1.28, -0.05, 0.48), (1.38, 0.3, 0.72))], "Black"))

# handle over a Black cup, trim strip, hinges
p.add(plate(octagon(-1.78, -0.92, -0.68, -0.28, 0.1), 0.1, 0.27, 0.03, "Black"))
p.add(loft([[(x, y0, -0.48 + s * 0.09) for s in (-1, 1)] + [(x, y1, -0.48 + s * 0.09) for s in (1, -1)]
            for x, y0, y1 in ((-1.72, 0.2, 0.34), (-1.6, 0.3, 0.44), (-1.1, 0.3, 0.44), (-0.98, 0.2, 0.34))], "Steel"))
p.add(slab(REAR + 0.14, FRONT - 0.14, 0.1, 0.33, -1.32, -1.14, "Steel").bevel(0.06, where=lambda m, d: m.y > 0.3))
for z in (-0.35, -1.45):
    p.add(slab(FRONT - 0.1, 1.9, -0.12, 0.04, z - 0.13, z + 0.13, "Steel"))
    p.add(cylinder(0.12, 0.42, "Z", 6, (1.88, -0.04, z), "Steel"))

# inside: Black card with a Blue armrest, a Steel crank and a speaker
p.add(plate(octagon(-1.76, 1.56, -1.76, 0.1, 0.2), -0.2, -0.34, 0.05, "Black"))
p.add(loft([[(x, -0.3, z1), (x, y, z1), (x, y, z0 + 0.08), (x, -0.3, z0)]
            for x, y, z0, z1 in ((-1.5, -0.42, -0.72, -0.5), (-1.36, -0.5, -0.78, -0.5), (0.1, -0.5, -0.78, -0.5), (0.3, -0.4, -0.7, -0.5))], "Blue"))
p.add(lathe([(0.42, -0.3), (0.42, -0.4), (0.3, -0.4), (0.26, -0.36)], 10, "Y", ["Steel", "Steel", "Steel", "Black"]).move(0.98, 0, -1.2))
p.add(cylinder(0.13, 0.14, "Y", 6, (0.8, -0.37, -0.3), "Steel"))
p.add(slab(0.3, 0.85, -0.42, -0.36, -0.36, -0.24, "Steel"))
p.add(cylinder(0.1, 0.16, "Y", 6, (0.35, -0.42, -0.3), "Steel"))

p.finish()

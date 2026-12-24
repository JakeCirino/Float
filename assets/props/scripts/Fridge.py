"""Retro fridge: rounded cabinet, freezer door over fridge door, coil on the back.

The look the other appliances follow: fat rounded corners, pillowed doors that stand
proud of a recessed Steel seam and belt, chunky Steel bar handles, a recessed Steel plinth.
"""

from propkit import *

p = Prop("Fridge")

TOP = 0.62  # corner radius of the cabinet top
BACK, SEAM, DOOR, FACE = -1.36, 0.62, 0.76, 1.24  # y of each layer; handles end at 1.5


def outline(y, z0, z1, r0, r1, inset=0.0, n0=1, n1=4):
    """Rounded rectangle, 3 wide less the inset. r0/n0 round the bottom corners in n
    steps, r1/n1 the top ones. Insetting keeps the arc centers, so rings line up."""
    ring = []
    corners = [(1, 1, z1, r1, n1, 0), (-1, 1, z1, r1, n1, 90), (-1, -1, z0, r0, n0, 180), (1, -1, z0, r0, n0, 270)]
    for sx, sz, z, r, n, start in corners:
        k = max(r - inset, 0.03)
        cx, cz = sx * (1.5 - inset - k), z - sz * (inset + k)
        for i in range(n + 1):
            t = math.radians(start + 90 * i / n)
            ring.append((cx + k * math.cos(t), y, cz + k * math.sin(t)))
    return ring


def door(z0, z1, r0, r1, n1):
    steps = [(DOOR, 0.0), (FACE - 0.2, 0.0), (FACE, 0.2)]
    return loft([outline(y, z0, z1, r0, r1, i, 1, n1) for y, i in steps], "White")


def handle(x, z0, z1):
    """A flat bar on two feet, sunk into the door. Swept as quads: a C-shaped prism
    has concave ends, which triangulate badly."""
    lower = [((1.1, z0), (1.1, z0 + 0.24)), ((1.4, z0), (1.34, z0 + 0.24)), ((1.5, z0 + 0.12), (1.36, z0 + 0.27))]
    pairs = lower + [((a, z0 + z1 - b), (c, z0 + z1 - d)) for (a, b), (c, d) in reversed(lower)]
    w = 0.17
    return loft([[(x - w, *o), (x + w, *o), (x + w, *i), (x - w, *i)] for o, i in pairs], "Steel")


# cabinet, seam behind the doors, plinth
p.add(loft([outline(y, -3.28, 3.5, 0.2, TOP, i) for y, i in ((BACK, 0.14), (BACK + 0.14, 0), (SEAM, 0))], "White"))
p.add(loft([outline(y, -3.28, 3.5, 0.2, TOP, 0.11, 1, 2) for y in (SEAM - 0.1, DOOR + 0.1)], "Steel"))
p.add(box((2.6, 2.0, 0.4), (0, -0.2, -3.3), "Steel"))

# doors, with a Steel belt filling the split between them
p.add(door(1.2, 3.5, 0.14, TOP, 4))
p.add(door(-3.28, 1.02, 0.2, 0.14, 1))
p.add(box((2.88, 0.4, 0.36), (0, 0.83, 1.11), "Steel"))
p.add(handle(1.0, 1.5, 2.7), handle(1.0, -1.3, 0.7))
p.add(box((0.8, 0.2, 0.24), (-0.65, FACE - 0.04, 2.75), "Steel"))

# back: condenser coil over a compressor cover
path = []
for n in range(4):
    s, z = (1 if n % 2 else -1), 2.55 - 0.85 * n
    path += [(s * 0.95, -1.4, z), (-s * 0.95, -1.4, z)]
p.add(tube(path, 0.1 * math.sqrt(2), 4, color="Steel"))
p.add(loft([[(sx * (1.1 - i), y, -2.1 + sz * (0.8 - i)) for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            for y, i in ((-1.3, 0), (-1.36, 0), (-1.44, 0.08))], "Steel"))
for z in (-1.9, -2.3):
    p.add(box((1.5, 0.1, 0.18), (0, -1.45, z), "White"))

p.finish()

"""Street dumpster. The hollow collider sets the inside: floor at Z = -1.0, walls about
0.5 thick. The rim dips toward the sloped front; the lids are thrown back over the rear."""

from propkit import *

p = Prop("Dumpster")

WALL, RIM = 2.45, 2.88  # half widths of the body and the rim; fork pockets end at 3
BACK, KINK = -4.45, 0.2  # y of the back wall, and where the rim starts to dip
BOTTOM, FLOOR = -1.75, -1.0
TOP, DIP = 2.0, 1.0  # rim height at the back and the front


def top(y, drop=0.0):
    """Height of the rim at y, less `drop`."""
    return TOP - drop - (TOP - DIP) * max(0, (y - KINK) / (5 - KINK))


def front(z):
    """y of the sloped front wall."""
    return 3.5 + 1.1 * (z - BOTTOM) / (0.6 - BOTTOM)


def ring(x, yb, yf, c, z):
    """A rectangle with chamfered corners and a point on each side at the kink."""
    half = [(x - c, yb), (x, yb + c), (x, KINK), (x, yf - c), (x - c, yf)]
    pts = half + [(-a, b) for a, b in reversed(half)]
    return [(a, b, z(b) if callable(z) else z) for a, b in pts]


# Body: up the outside, over the thick rim, down to the inside floor.
p.add(loft([
    ring(WALL, BACK, front(BOTTOM), 0.25, BOTTOM),
    ring(WALL, BACK, front(0.6), 0.25, lambda y: top(y, 0.55)),
    ring(RIM, -4.66, 5.0, 0.3, lambda y: top(y, 0.5)),
    ring(RIM, -4.66, 5.0, 0.3, lambda y: top(y, 0.08)),
    ring(RIM - 0.08, -4.58, 4.92, 0.3, top),
    ring(2.3, -4.2, 4.42, 0.2, top),
    ring(2.3, -4.2, front(FLOOR) - 0.15, 0.2, FLOOR),
], "Green"))

# Ribs: trapezoid bars that run down the walls from under the rim.
LOW = BOTTOM + 0.12
for y in (-3.75, -1.65, 0.45, 2.55):
    side = loft([
        [(2.35, y - 0.34, z), (2.8, y - 0.2, z), (2.8, y + 0.2, z), (2.35, y + 0.34, z)]
        for z in (LOW, top(y, 0.4))
    ], "Green")
    p.add(side, side.mirrored("X"))
for x in (-1.25, 1.25):
    p.add(loft([
        [(x - 0.34, front(z) - 0.1, z), (x - 0.2, front(z) + 0.3, z), (x + 0.2, front(z) + 0.3, z), (x + 0.34, front(z) - 0.1, z)]
        for z in (LOW, 0.62)
    ], "Green"))


# Fork pockets: chunky sleeves with a deep, dark hole at each end. Ribs run through the solid middle.
def sleeve(y, inset):
    x0, x1, z0, z1, c = 2.36 + inset, 3.0 - inset, -0.6 + inset, 0.4 - inset, 0.14 - inset / 2
    return [(x0, y, z0), (x1 - c, y, z0), (x1, y, z0 + c), (x1, y, z1 - c), (x1 - c, y, z1), (x0, y, z1)]


Y0, Y1, DEEP = -3.1, 3.55, 0.6
pocket = loft([
    sleeve(Y0 + DEEP, 0.13), sleeve(Y0, 0.13), sleeve(Y0, 0),
    sleeve(Y1, 0), sleeve(Y1, 0.13), sleeve(Y1 - DEEP, 0.13),
], "Green")
pocket.paint("Black", lambda c, n: 2.48 < c.x < 2.88 and -0.48 < c.z < 0.28 and Y0 + 0.01 < c.y < Y1 - 0.01)
p.add(pocket, pocket.mirrored("X"))

# Lids: a pair, hinged on the back rim, flopped over it and hanging down behind.
LID = [((-4.24, 1.9), (-4.4, 1.9)), ((-4.24, 2.32), (-4.4, 2.24)), ((-4.4, 2.5), (-4.48, 2.32)),
       ((-4.7, 2.5), (-4.62, 2.32)), ((-4.86, 2.32), (-4.7, 2.24)), ((-4.86, -1.6), (-4.7, -1.6))]
for s in (-1, 1):
    a, b = 0.08, 2.6
    p.add(loft([[(s * a, *o), (s * b, *o), (s * b, *i), (s * a, *i)] for o, i in LID], "Black"))
    for x in (0.75, 1.93):
        p.add(box((0.7, 0.24, 3.1), (s * x, -4.88, 0.25), "Black"))

# Casters.
R = 0.5
for sx in (-1, 1):
    for y in (-3.4, 2.5):
        p.add(cylinder(R / math.cos(math.pi / 8), 0.46, "X", 8, (sx * 1.85, y, -2.5 + R), "Black", phase=0.5))
        p.add(box((0.8, 0.5, 0.4), (sx * 1.85, y, -1.88), "Green"))

p.finish(smooth_angle=8)

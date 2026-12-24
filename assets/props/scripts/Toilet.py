"""Chubby close-coupled toilet: tank at the back, open bowl in front, seat down and lid up.

The bowl is one lathe-like loft: up the pedestal, over the rim and down inside to the water.
"""

from propkit import *

SIDES = 16
RIM = 0.02  # top of the porcelain rim, hidden under the seat
WATER = -0.2

p = Prop("Toilet")


def egg(a, back, front, z, power=2.2, square=0.0):
    """An egg-shaped ring, `a` half wide, widest at 45% of its length from the back.
    `square` flattens the back half."""
    yc = back + (front - back) * 0.45
    pts = []
    for i in range(SIDES):
        t = 2 * math.pi * i / SIDES
        c, s = math.cos(t), math.sin(t)
        n = power + (square if s < -1e-9 else 0)
        x = math.copysign(abs(c) ** (2 / n), c) * a if abs(c) > 1e-9 else 0.0
        y = math.copysign(abs(s) ** (2 / n), s) if abs(s) > 1e-9 else 0.0
        pts.append((x, yc + y * (front - yc if y > 0 else yc - back), z))
    return pts


def slab(x, y0, y1, z, r):
    """A rounded rectangle, two steps per corner."""
    pts = []
    for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        cx, cy = sx * (x - r), (y1 - r) if sy > 0 else (y0 + r)
        for i in range(3):
            t = math.radians(start + 45 * i)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t), z))
    return pts


# Pedestal and bowl. The last ring is the water.
bowl = loft([
    egg(0.66, -1.24, 0.80, -1.50, 2.6, 1),
    egg(0.66, -1.24, 0.80, -1.32, 2.6, 1),
    egg(0.50, -1.10, 0.56, -1.08, 2.4, 1),
    egg(0.56, -1.08, 0.72, -0.78, 2.3, 1),
    egg(0.84, -1.02, 1.24, -0.32, 2.2, 1),
    egg(0.92, -0.98, 1.41, RIM, 2.2, 1),
    egg(0.58, -0.28, 1.07, RIM),
    egg(0.46, -0.14, 0.92, WATER),
], "White")
bowl.paint("Steel", lambda c, n: abs(c.z - WATER) < 0.01)
p.add(bowl)

# Seat: a fat ring that overhangs the rim.
p.add(loft([
    egg(1.00, -0.52, 1.50, 0.00),
    egg(1.00, -0.52, 1.50, 0.12),
    egg(0.90, -0.42, 1.40, 0.22),
    egg(0.60, -0.12, 1.08, 0.22),
    egg(0.52, -0.04, 1.00, 0.00),
], "White", closed=True))

# Lid, standing up against the tank. Built flat like the seat, then folded up.
lid = loft([
    egg(0.62, 0.05, 1.12, 0.0),
    egg(0.67, 0, 1.17, 0.08),
    egg(0.67, 0, 1.17, 0.21),
], "White")
p.add(lid.rotate("X", 90).move(0, -0.48, -0.01))
for sx in (1, -1):
    p.add(box((0.3, 0.2, 0.2), (sx * 0.34, -0.45, 0.22), "Steel"))

# Tank and its lid.
p.add(loft([slab(0.80, -1.42, -0.68, -0.10, 0.2), slab(0.93, -1.45, -0.66, 1.25, 0.2)], "White"))
p.add(loft([
    slab(1.0, -1.5, -0.60, 1.18, 0.22),
    slab(1.0, -1.5, -0.60, 1.40, 0.22),
    slab(0.9, -1.4, -0.70, 1.50, 0.14),
], "White"))

# Flush lever on the tank's front corner, clear of the lid.
p.add(cylinder(0.13, 0.2, "Y", 6, (0.76, -0.62, 0.98), "Steel"))
p.add(box((0.36, 0.14, 0.18), (0.8, -0.5, 0.95), "Steel").rotate("Y", 12, (0.76, 0, 0.98)))

# Water supply: out of the back of the pedestal and up into the tank.
p.add(tube([(-0.3, -0.9, -0.85), (-0.3, -1.28, -0.85), (-0.3, -1.28, 0.0)], 0.11, 5, color="Steel"))

p.finish(smooth_angle=45)

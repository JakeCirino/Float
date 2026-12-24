"""Section of wooden dock: eleven wide planks across three long beams, and a chunky
mooring cleat near each corner.

Players walk on it and the collider is the full box, so every plank top is level at DECK
and only the cleats go higher.
"""

from propkit import *

p = Prop("DockSection")

DECK = 0.23  # plank tops
UNDER = -0.06  # plank undersides
SINK = 0.03  # how far beams and cleats reach into the planks
BEVEL = 0.08  # on the plank tops, so the seams read from far away


def plank(y0, y1, x0, x1, skew0, skew1):
    """A board along X, beveled on top. A skew slants an end, as if sawn by hand."""
    rings = [
        [(x1 - i - skew1, y1 - i, z), (x0 + i + skew0, y1 - i, z), (x0 + i, y0 + i, z), (x1 - i, y0 + i, z)]
        for i, z in ((0, UNDER), (0, DECK - BEVEL), (BEVEL, DECK))
    ]
    return loft(rings, "Tan")


# planks from the back end to the front: width, both ends in X, slant of each end
GAP = 0.16
PLANKS = (
    (0.97, -2.94, 2.95, 0.0, 0.0),
    (0.92, -3.00, 2.86, 0.0, 0.0),
    (1.00, -2.88, 2.97, 0.0, 0.06),
    (0.86, -2.95, 2.82, 0.0, 0.0),
    (0.96, -2.82, 3.00, 0.0, 0.0),
    (0.92, -2.97, 2.90, 0.07, 0.0),
    (0.88, -2.86, 2.95, 0.0, 0.0),
    (1.02, -2.99, 2.84, 0.0, 0.0),
    (0.88, -2.84, 2.97, 0.0, 0.06),
    (0.92, -2.96, 2.89, 0.0, 0.0),
    (0.97, -2.92, 2.95, 0.0, 0.0),
)
y = -(sum(w for w, *_ in PLANKS) + GAP * (len(PLANKS) - 1)) / 2
centers = []
for width, *rest in PLANKS:
    p.add(plank(y, y + width, *rest))
    centers.append(y + width / 2)
    y += width + GAP

# beams: their ends show past the last planks, and their sides under the plank ends
for x in (-2.52, 0, 2.52):
    p.add(box((0.5, 12, 0.5 + UNDER + SINK), (x, 0, (UNDER + SINK - 0.5) / 2), "Brown"))


def cleat(x, y):
    """A flared foot under a bar whose two horns curl up."""
    foot = loft([[(sx * a, sy * b, z) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                 for a, b, z in ((0.27, 0.36, DECK - SINK), (0.27, 0.36, 0.28), (0.16, 0.18, 0.39))], "Brown")
    bar = loft([[(-w, yy, lo), (w, yy, lo), (w, yy, hi), (-w, yy, hi)]
                for yy, w, lo, hi in ((-0.74, 0.13, 0.38, 0.5), (-0.24, 0.20, 0.34, 0.47),
                                      (0.24, 0.20, 0.34, 0.47), (0.74, 0.13, 0.38, 0.5))], "Brown")
    return foot.move(x, y), bar.move(x, y)


for x in (-2.35, 2.35):
    for y in (centers[1], centers[-2]):
        p.add(*cleat(x, y))

p.finish()

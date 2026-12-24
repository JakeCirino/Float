"""Shipping pallet: five chunky top slats on three runners, with three slats underneath.

One color, so the gaps, the bevels and the see-through fork openings do the drawing.
Slats run along X and runners along Y, so the front shows the runner ends.
"""

from propkit import *

p = Prop("Pallet")

TOP, BOTTOM = 0.22, -0.25  # undersides of the top slats, upper sides of the bottom ones
SINK = 0.03  # how far runners reach into the slats


def slat(y, width, x0, x1, z, face, skew0=0.0, skew1=0.0, bevel=0.07):
    """A board along X from z to its outer `face`, beveled on that side only. A skew
    slants an end, as if it was sawn in a hurry."""
    h = width / 2
    side = 1 if face > z else -1
    rings = [
        [(x1 - i - skew1, y + h - i, zz), (x0 + i + skew0, y + h - i, zz), (x0 + i, y - h + i, zz), (x1 - i, y - h + i, zz)]
        for i, zz in ((0, z), (0, face - side * bevel), (bevel, face))
    ]
    return loft(rings, "Tan")


# top: every slat is level at 0.5, but widths, ends and angles vary a little
for y, width, x0, x1, s0, s1, turn in (
    (1.65, 0.70, -2.0, 2.0, 0.0, 0.0, 0),
    (0.81, 0.56, -1.87, 1.98, 0.0, 0.0, 1.2),
    (0.01, 0.62, -1.98, 1.88, 0.0, 0.0, 0),
    (-0.80, 0.58, -1.96, 1.97, 0.0, 0.1, -1.5),
    (-1.65, 0.70, -2.0, 2.0, 0.0, 0.0, 0),
):
    p.add(slat(y, width, x0, x1, TOP, 0.5, s0, s1).rotate("Z", turn, (0, y, 0)))

# runners, with fork notches that see right through from the side
lo, hi, mid = BOTTOM - SINK, TOP + SINK, 0.0
notched = [(-1.93, lo), (-1.24, lo), (-1.1, mid), (-0.54, mid), (-0.4, lo),
           (0.4, lo), (0.54, mid), (1.1, mid), (1.24, lo), (1.93, lo), (1.93, hi), (-1.93, hi)]
for x in (-1.62, 0, 1.62):
    p.add(prism(notched, 0.4, "X", (x, 0, 0), "Tan"))

# bottom
for y, width, x0, x1 in ((1.61, 0.72, -1.97, 1.97), (0, 0.72, -1.95, 1.97), (-1.61, 0.72, -1.97, 1.97)):
    p.add(slat(y, width, x0, x1, BOTTOM, -0.5))

p.finish()

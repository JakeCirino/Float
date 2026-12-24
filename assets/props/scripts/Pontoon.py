"""Pontoon-boat float: a fat domed tube with three straps and two deck rails on top."""
from propkit import *

TUBE, STRAP = 1.79, 2.0  # radii; the straps are the widest point
STRAP_X, STRAP_W = 3.4, 0.9  # the outer straps' distance from the middle, and strap width

p = Prop("Pontoon")

# Tube and straps are one spun shell, so no triangles are hidden under the straps.
# (radius, x) from the middle out to the +X dome; the -X half mirrors it.
a, b = STRAP_X - STRAP_W / 2, STRAP_X + STRAP_W / 2
half = [
    (STRAP, STRAP_W / 2), (TUBE, STRAP_W / 2),
    (TUBE, a), (STRAP, a), (STRAP, b), (TUBE, b),
    (TUBE, 5.15), (1.50, 5.72), (0.85, 6.0),  # short dome
]
G, M = "Gray", "Mustard"
bands = [G, M, G, G, G, M, M, M]  # from the middle strap out to the dome
p.add(lathe([(r, -x) for r, x in reversed(half)] + half, 12, color=bands[::-1] + [G] + bands))

# Mounting rails: flat tops at the full height, sloped ends, sunk into the tube. They
# narrow toward the top, so the sides catch the light and the outer corners stay near
# the cylinder collider.
for side in (-1, 1):
    rail = prism([(1.40, -5.0), (1.40, 5.0), (2.0, 4.6), (2.0, -4.6)], 0.48, "Y", color=G)
    rail.deform(lambda c: (c.x, c.y * (0.8 if c.z > 1.9 else 1), c.z))
    p.add(rail.move(y=side * 0.66))

p.finish(smooth_angle=42)

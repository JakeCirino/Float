"""Inflated tractor inner tube, standing on edge. It is all black, so the shape does the
work: a fat smooth ring, a molded seam round the outside, and a big valve that pinches
the rubber in where it meets the hole."""
from propkit import *

SEGMENTS = 16  # divisible by 4, so the ring reaches the size box on +-Y and +-Z
STEP = 2 * math.pi / SEGMENTS

# (radius, x) from the seam over the +X side to the hole; the -X half mirrors it.
SEAM = [(3.50, 0.17), (3.34, 0.20)]
SIDE = [(3.06, 0.74), (2.48, 1.00), (1.88, 0.80)]
HOLE = (1.50, 0.0)
VALVE = 12  # the spoke under the valve, at the bottom
FOLD = 0.13  # how far the valve pinches the tube in on each side

p = Prop("TractorTube")

rings = []
for i in range(SEGMENTS):
    fold = FOLD if i == VALVE else 0
    half = SEAM + SIDE[:2] + [(SIDE[2][0] + fold * 0.6, SIDE[2][1] - fold)]
    profile = half + [HOLE] + [(r, -x) for r, x in reversed(half)]
    rings.append([(x, r * math.cos(STEP * i), r * math.sin(STEP * i)) for r, x in profile])
p.add(loft(rings, "Black", closed=True))

# Valve: rubber boot, stem and cap, from the bottom of the hole toward the center.
p.add(lathe(
    [(0.46, -1.95), (0.40, -1.46), (0.20, -1.18), (0.20, -0.86), (0.30, -0.84), (0.25, -0.40)],
    8, "Z", "Black", phase=0.5,
))

p.finish(smooth_angle=56)

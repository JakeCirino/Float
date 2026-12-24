"""Steel/plastic drum on its side. No texture: the part supplies the color."""
from propkit import *

p = Prop("Drum")

BODY, RIB, RIM = 1.33, 1.5, 1.48  # radii; the ribs are the widest point
LIP = 1.22  # inside of the rim
LID = 1.70  # how far out the sunken lids sit; the rims reach 2.0

# (radius, x) from the middle out to the +X lid; the -X half mirrors it.
half = [
    (BODY, 0.40), (RIB, 0.55), (RIB, 0.77), (BODY, 0.92),  # rolling rib
    (BODY, 1.58), (RIM, 1.72), (RIM - 0.06, 2.0), (LIP, 2.0),  # rim
    (LIP - 0.04, LID),  # sunken lid
]
p.add(lathe([(r, -x) for r, x in reversed(half)] + half, segments=12))

# Bung caps on the +X lid, across from each other: a big one and a small one. The
# sloped sides catch the light, since there is no second color to pick them out.
# They stop short of the rim's edge so the drum still stands flat on this end.
for radius, y, z in ((0.40, 0.60, 0.22), (0.28, -0.70, -0.26)):
    p.add(lathe([(radius, LID - 0.05), (radius - 0.13, LID + 0.24)], 8, phase=0.5).move(0, y, z))

p.finish(preview_colors="#2F6FB5")

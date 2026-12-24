"""AirMattress: an inflatable pool lilo, five fat tubes running into a raised pillow.

Each tube is its own octagon loft with a domed end, overlapping its neighbours a little so
the valleys between them are deep and clean. They run into the pillow's steep front, which
is Blue so that the Sky tubes don't melt into the Sky pillow. All the tube tops are level,
0.25 under the box top, because the collider is a full box and players stand on it.
"""

from propkit import *

p = Prop("AirMattress")

RX, RZ = 0.42, 0.36  # tube half width and half height; 2 * RX is wider than the pitch, to overlap
PITCH = (4 - 2 * RX) / 4
TUBE_Z = 0.25 - RZ  # the undersides hang 0.03 above the pillow's, which hides their ends
# (y, scale) from the end hidden in the pillow to the domed front
TUBE = [(-2.6, 1.0), (3.6, 1.0), (3.88, 0.7), (4.0, 0)]
TUCK = [(-3.0, 0.6), (-2.5, 1.0)]  # the outer two pinch in first, or they'd poke out of the pillow's ends

PILLOW_Y = -3.15
# (y, z) around the pillow, counterclockwise from low on the front
PILLOW = [(0.66, -0.5), (0.85, 0.1), (0.72, 0.36), (0.1, 0.5), (-0.35, 0.46), (-0.85, 0.1), (-0.74, -0.36), (-0.4, -0.5)]
PILLOW_ENDS = [(-2.0, 0.5), (-1.88, 0.82), (-1.55, 1.0), (1.55, 1.0), (1.88, 0.82), (2.0, 0.5)]  # (x, scale)


for i in range(5):
    x = (i - 2) * PITCH
    rings = []
    hidden = 0.05 if i == 2 else 0  # staggered, so neighbouring end caps don't share a plane
    for y, k in (TUCK + TUBE[1:] if i in (0, 4) else TUBE):
        corners = [math.radians(45 * n) for n in range(8)] if k else [0]
        rings.append([(x + RX * k * math.cos(a), y - (hidden if y < 0 else 0), TUBE_Z + RZ * k * math.sin(a)) for a in corners])
    p.add(loft(rings, "Sky" if i % 2 else "Blue"))

pillow = loft([[(x, PILLOW_Y + y * k, z * k) for y, z in PILLOW] for x, k in PILLOW_ENDS], "Sky")
pillow.bm.faces.ensure_lookup_table()
for span in range(len(PILLOW_ENDS) - 1):
    for side in (0, 1):  # the two front faces
        pillow.bm.faces[span * len(PILLOW) + side][pillow.layer] = SWATCH["Blue"]
p.add(pillow)

# Valve: a stubby cap on the back slope of the pillow.
valve = cylinder(0.22, 0.16, "Z", 8, color="Blue", radius2=0.18)
p.add(valve.rotate("X", 36).move(1.0, PILLOW_Y - 0.594, 0.322))

p.finish(smooth_angle=52)

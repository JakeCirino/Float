"""Fan shell, half buried by its hinge and leaning back: two valves with ribs that spread
from the hinge to a scalloped edge."""

import propkit
from coralkit import *

m = MapMesh("Shell")

ACROSS = 15  # valley, rib, valley ... valley, for 7 ribs
#        part of the radius, how fat it is there, color of the band below it
ROWS = [(0.45, 1.0, "TintMid"), (0.8, 0.75, "TintLight"), (1.0, 0.0, "TintWhite")]

verts, index, faces, colors = [Vector((0, 0, 0))], {}, [], []


def point(side, j, i):
    """The valves share the edge and the hinge's two sides."""
    k, fat, _ = ROWS[j]
    if fat == 0 or i in (0, ACROSS - 1):
        side = 0
    if (side, j, i) not in index:
        t = i / (ACROSS - 1) * 2 - 1
        a, rib = math.radians(68 * t), i % 2
        r = 0.66 * k * (0.14 + 0.86 * math.cos(a)) * (1 if rib or k < 0.9 else 0.9)
        y = side * (0.115 * fat * math.sqrt(1 - t * t) + (0.045 * k if rib else 0))
        index[side, j, i] = len(verts)
        verts.append(Vector((r * math.sin(a), y, r * math.cos(a))))
    return index[side, j, i]


for side in (1, -1):
    for i in range(ACROSS - 1):
        faces.append((0, point(side, 0, i), point(side, 0, i + 1)))
        colors.append(ROWS[0][2])
        for j in (0, 1):
            faces.append((point(side, j, i), point(side, j, i + 1), point(side, j + 1, i + 1), point(side, j + 1, i)))
            colors.append(ROWS[j + 1][2])
s = propkit.Shell(verts, faces)
for f, c in zip(list(s.bm.faces), colors):
    f[s.layer] = propkit.SWATCH[c]
m.add(s.scale(1.02, 1.42, 1.28).rotate("X", 45).move(0, 0.295, -0.215))

m.finish(smooth_angle=20, tint=TINTS["pink"], ground=0)

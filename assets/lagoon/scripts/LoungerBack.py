"""The raised, colored back cushion of LoungerFrame, with a head pillow."""

from mapkit import *

m = MapMesh("LoungerBack")
W, T = 1.03, 0.3


def ring(x, w, z0, z1):
    c = 0.09
    return [(x, -w, z0), (x, w, z0), (x, w, z1 - c), (x, w - c, z1), (x, c - w, z1), (x, -w, z1 - c)]


# Lying along -X from the hinge, with one seam, then tilted onto the frame.
back = loft([ring(-0.11, W - 0.06, 0.05, T - 0.08), ring(-0.2, W, 0, T), ring(-1.33, W, 0, T), ring(-1.42, W - 0.05, 0.02, T - 0.09),
             ring(-1.51, W, 0, T), ring(-2.86, W, 0, T), ring(-2.95, W - 0.06, 0.05, T - 0.08)], "TintWhite")
back.paint("TintMid", lambda c, n: abs(c.x + 1.42) < 0.08)
pillow = box((0.7, 1.5, 0.3), (-2.3, 0, T + 0.05), "TintLight", bevel=0.09)
for s in (back, pillow):
    m.add(s.rotate("Y", 35).move(-0.84, 0, 0.87))
m.finish(ground=0, tint="#FF9F5A")

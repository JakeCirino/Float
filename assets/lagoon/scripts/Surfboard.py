"""Surfboard standing on its tail. Its fin side, with the stripe, faces Studio's +Z."""

from mapkit import *

m = MapMesh("Surfboard")
# Height, half width, half thickness.
STATIONS = [(0, 0.34, 0.05), (0.25, 0.5, 0.09), (1.2, 0.76, 0.14), (2.5, 0.95, 0.17), (4.0, 1.0, 0.175), (5.4, 0.92, 0.16),
            (6.5, 0.74, 0.13), (7.15, 0.52, 0.09), (7.48, 0.29, 0.06), (7.6, 0.1, 0.04)]
rings = []
for h, w, t in STATIONS:
    s = min(0.16, w * 0.3)
    outline = [(-w, 0), (-w * 0.72, t * 0.78), (-s, t), (s, t), (w * 0.72, t * 0.78), (w, 0), (w * 0.7, -t), (-w * 0.7, -t)]
    rings.append([S(x, h, z) for x, z in outline])
board = m.add(loft(rings, "TintWhite"))
board.paint("TintDark", lambda c, n: -c.y > 0.02 and abs(c.x) < 0.03 and n.y < -0.5)
board.paint("TintLight", lambda c, n: n.y > 0.5)

# Fin, swept back toward the tail: thick at the root, thin at the tip.
root = [(0.55, 0.08), (1.5, 0.08)]
tip = [(0.3, 0.72), (0.62, 0.72)]
curve = [(0.45, 0.42), (1.12, 0.42)]
rings = []
for (lo, hi), half in ((root, 0.07), (curve, 0.055), (tip, 0.03)):
    mid = lo[0] * 0.45 + hi[0] * 0.55
    rings.append([S(0, lo[0], lo[1]), S(half, mid, lo[1]), S(0, hi[0], hi[1]), S(-half, mid, lo[1])])
m.add(loft(rings, "TintWhite"))
m.finish(tint="#4FD0B8")

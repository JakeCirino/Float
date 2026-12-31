"""The mast on the raised bow, with its yard and lights, and the anchor winch behind it."""

from shipkit import *

m = MapMesh("ShipForemast")
W, D = "ShipWhite", "HullBlueDark"
FOOT = 4.5

# ---- mast
m.add(post([(0.5, FOOT), (0.42, 12.5), (0.3, 19.2)], 0, 46.95, W))
m.add(sbox((1.5, 0.45, 1.1), (0, FOOT + 0.24, 46.9), W))
for s in (-1, 1):
    m.add(bar((s * 2.4, FOOT + 0.12, 45.7), (s * 0.33, 11.8, 46.85), 0.3, W))
m.add(sbox((6, 0.36, 0.36), (0, 16.5, 46.95), W))
for s in (-1, 1):
    m.add(bar((s * 2.7, 16.5, 46.95), (0, 18.6, 46.95), 0.13, "Gray", 3))
    m.add(sbox((0.5, 0.6, 0.5), (s * 2.6, 16.05, 46.95), "Yellow"))
# Small platform with the forward light, and the light at the top
m.add(sbox((1.7, 0.2, 1.6), (0, 13.6, 46.58), W))
m.add(sbox((0.7, 0.75, 0.5), (0, 14.05, 47.2), "Gray"), sbox((0.5, 0.5, 0.2), (0, 14.05, 47.4), "Yellow"))
m.add(post([(0.42, 19.1), (0.42, 19.3), (0.3, 19.3), (0.3, 20.0), (0.4, 20.0), (0.0, 20.5)], 0, 46.95,
           [D, D, "Yellow", D, D, D], 8))
# Ladder on the back
for s in (-1, 1):
    m.add(bar((s * 0.3, FOOT + 0.3, 46.28), (s * 0.3, 13.6, 46.28), 0.12, "Gray", 3))
for i in range(7):
    m.add(bar((-0.35, 5.8 + i * 1.1, 46.26), (0.35, 5.8 + i * 1.1, 46.26), 0.12, "Gray", 3))

# ---- winch: a shaft with two chain drums and a rope drum at each end
m.add(sbox((5.0, 0.4, 2.8), (0, FOOT + 0.2, 43), D, bevel=0.1))
axle = lambda profile, colors, seg=6: m.add(lathe(profile, seg, "X", colors, phase=0.5).move(*S(0, 5.95, 43)))
axle([(0.22, -2.6), (0.22, 2.6)], "Steel")
for s in (-1, 1):
    a, b = sorted((s * 0.75, s * 1.75))
    axle([(1.0, a), (1.0, a + 0.2), (0.65, a + 0.2), (0.65, b - 0.2), (1.0, b - 0.2), (1.0, b)], [D, D, "RustDark", D, D, D])
    axle([(0.62, s * 2.35), (0.42, s * 2.55), (0.42, s * 2.8), (0.62, s * 3.0)], "Steel")
    m.add(side_prism([(42.0, 4.7), (44.0, 4.7), (43.4, 6.5), (42.6, 6.5)], 0.25, D, s * 2.05))
m.add(sbox((1.1, 1.7, 1.7), (0, 5.6, 43.0), D))

m.finish()

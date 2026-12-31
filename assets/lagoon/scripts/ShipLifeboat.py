"""Closed lifeboat, the same fore and aft, hanging from two davits on its -X side. The davits
stand on the deck next to the house, 2.6 below the middle of the boat."""

from shipkit import *

m = MapMesh("ShipLifeboat")

# Half of the boat's cross-section, from the keel to the top: (x, y)
HALF = [(0.12, -1.2), (0.85, -0.85), (1.2, -0.1), (1.24, 0.3), (0.98, 0.85), (0.5, 1.15)]
# Along the boat: z, how wide, how far the keel and the top come in
STATIONS = [(4.7, 0.10, 0.45, 0.70), (3.9, 0.55, 0.82, 0.88), (2.5, 0.93, 1.0, 1.0)]
STATIONS += [(-z, *rest) for z, *rest in STATIONS[::-1]]


def section(z, wide, low, high, grow=0.0):
    pts = [(x * wide + grow, y * (low if y < 0 else high)) for x, y in HALF]
    return [S(x, y, z) for x, y in pts] + [S(-x, y, z) for x, y in pts[::-1]]


hull = m.add(loft([section(*s) for s in STATIONS], "LifeOrange"))
hull.paint("Orange", lambda c, n: c.z < -0.05)
# White fender around the widest part
side = [(0.98 * 1.24 * w + 0.05, z) for z, w in ((4.66, 0.1), (3.9, 0.56), (2.5, 0.93), (-2.5, 0.93), (-3.9, 0.56), (-4.66, 0.1))]
loop = [(x, 0.12, z) for x, z in side] + [(-x, 0.12, z) for x, z in side[::-1]]
m.add(rod(loop, 0.24, "ShipWhite", closed=True))
# Lookout in the middle, with windows all around
m.add(loft([[S(sx * x, y, sz * z) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for x, y, z in ((0.62, 0.9, 1.15), (0.56, 1.35, 0.95), (0.5, 1.7, 0.85))], "LifeOrange")
      .paint("Glass", lambda c, n: abs(n.z) < 0.6 and c.z > 1.3))
m.add(sbox((1.16, 0.14, 1.9), (0, 1.73, 0), "ShipWhite"))
# Windows along the cabin
for s in (-1, 1):
    for z in (-1.85, 0, 1.85):
        m.add(sbox((0.16, 0.36, 0.85), (0, 0, 0), "Glass").rotate("Y", -s * 26).move(*S(s * 1.06, 0.58, z)))

# ---- davits
for z in (-2.95, 2.95):
    m.add(sbox((0.8, 0.22, 0.9), (-1.5, -2.49, z), "ShipWhite"))
    m.add(rod([(-1.62, -2.5, z), (-1.7, 0.9, z), (-1.35, 1.62, z), (0.12, 1.72, z)], 0.36, "ShipWhite"))
    m.add(rod([(-1.62, -1.75, z), (-0.6, -1.5, z), (0.3, -1.3, z)], 0.3, "ShipWhite"))  # cradle
    m.add(sbox((0.4, 0.4, 0.42), (0, 1.62, z), "HullBlueDark"))
    m.add(bar((0, 0.8, z), (0, 1.6, z), 0.16, "Ink"))

m.finish()

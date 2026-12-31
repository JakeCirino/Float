"""The deck crane: a round pedestal, a turning house with the driver's cab on the lagoon side,
and a lattice boom up toward the stern, held by stays from a frame on the house. The hook
hangs straight down in the world, so at an angle in the ship's frame."""

from shipkit import *

m = MapMesh("ShipCrane")
C, D, K = "ShipYellow", "HullBlueDark", "Ink"
Z = 33.5

# ---- pedestal
m.add(post([(2.35, 0), (2.35, 0.5), (1.75, 1.1), (1.6, 9.6), (2.2, 10.5), (2.2, 10.9)], 0, Z, C, 12))
m.add(post([(1.95, 10.8), (1.95, 11.3)], 0, Z, "Gray", 12))
for z in (Z - 0.4, Z + 0.4):
    m.add(bar((-2.05, 0.4, z), (-2.05, 10.8, z), 0.14, "ShipWhite"))
for i in range(8):
    m.add(bar((-2.05, 1.4 + i * 1.15, Z - 0.45), (-2.05, 1.4 + i * 1.15, Z + 0.45), 0.13, "ShipWhite", 3))

# ---- turning house
m.add(sbox((5.0, 0.55, 4.9), (0, 11.5, 33.38), C, bevel=0.12))
m.add(side_prism([(33.1, 11.6), (35.9, 11.6), (35.9, 14.3), (35.4, 14.9), (33.1, 14.9)], 4.8, C))
for y in (12.5, 13.2, 13.9):
    m.add(sbox((3.4, 0.3, 0.2), (0, y, 35.9), K))
    m.add(sbox((0.2, 0.3, 1.5), (2.4, y, 34.5), K))
# Driver's cab, its windshield leaning out
m.add(side_prism([(30.95, 11.65), (33.3, 11.65), (33.3, 15.4), (30.6, 15.4), (30.6, 13.2)], 1.5, C, -1.85))
m.add(side_prism([(30.35, 15.3), (33.5, 15.3), (33.4, 15.65), (30.45, 15.65)], 1.66, "ShipWhite", -1.8))
m.add(side_prism([(30.9, 13.3), (32.0, 13.3), (32.0, 14.95), (30.9, 14.95)], 0.2, "Glass", -2.58))
m.add(sbox((0.2, 1.65, 0.7), (-2.58, 14.12, 32.7), "Glass"))
m.add(sbox((1.15, 1.7, 0.2), (-1.85, 14.15, 30.58), "Glass"))
# Winch on the other side
m.add(lathe([(0.75, 1.15), (0.75, 1.35), (0.5, 1.35), (0.5, 2.25), (0.75, 2.25), (0.75, 2.45)], 8, "X",
            [D, D, K, D, D, D]).move(*S(0, 12.7, 32.0)))

# ---- boom
ROOT, TIP = Vector((0, 14.1, 32.2)), Vector((0, 27.0, 8.3))
along = (TIP - ROOT).normalized()
up = Vector((0, -along.z, along.y))
length = (TIP - ROOT).length


def at(t, side, high):
    """A place on the boom: t from root to tip, side and high from -1 to 1 on the lattice."""
    deep = np.interp(t, (0, 0.2, 0.8, 1), (0.22, 0.8, 0.7, 0.3))
    wide = np.interp(t, (0, 0.2, 0.8, 1), (0.85, 1.05, 0.95, 0.55))
    return ROOT + along * (t * length) + up * (deep * high) + Vector((wide * side, 0, 0))


for s in (-1, 1):
    for h in (-1, 1):
        m.add(rod([at(t, s, h) for t in (0, 0.2, 0.8, 1)], 0.38, C))
BAYS = 10
knots = [0.03 + 0.94 * i / BAYS for i in range(BAYS + 1)]
for i, (a, b) in enumerate(zip(knots, knots[1:])):
    k = 1 if i % 2 else -1
    for s in (-1, 1):
        m.add(bar(at(a, s, -k), at(b, s, k), 0.24, C, 3))
    for h in (-1, 1):
        m.add(bar(at(a, -k, h), at(b, k, h), 0.22, C, 3))
m.add(bar(at(0, -1.25, 0), at(0, 1.25, 0), 0.6, D))  # hinge

# Head: cheeks around the wheel
for s in (-1, 1):
    m.add(sbox((0.22, 1.5, 1.9), (0, 0, 0), D, bevel=0.0).rotate("X", 28).move(*S(s * 0.6, 27.1, 8.1)))
m.add(lathe([(0.75, -0.4), (0.62, -0.1), (0.62, 0.1), (0.75, 0.4)], 10, "X", K).move(*S(0, 27.3, 7.75)))

# ---- frame on the house, and the stays to the boom's head
TOP = Vector((0, 24.6, 34.7))
for s in (-1, 1):
    m.add(rod([(s * 1.9, 14.7, 33.4), TOP + Vector((s * 0.55, 0, 0))], 0.42, C))
    m.add(rod([(s * 1.9, 14.3, 35.6), TOP + Vector((s * 0.55, 0, 0.1))], 0.36, C))
    m.add(bar(TOP + Vector((s * 0.45, 0.1, 0)), (s * 0.45, 27.7, 8.5), 0.2, K))
m.add(bar((-1.35, 18.2, 34.2), (1.35, 18.2, 34.2), 0.3, C))
m.add(sbox((1.9, 0.7, 0.8), TOP, D, bevel=0.1))

# ---- cable and hook: built hanging down from the wheel, then turned to the world's vertical
UP = S(0.078, 0.996, 0.035).normalized()
turn = Vector((0, 0, 1)).rotation_difference(UP).to_matrix()
start = S(0, 27.2, 7.12)
hang = [
    bar((-0.28, 0, 0), (-0.28, -5.3, 0), 0.17, K),
    bar((0.28, 0, 0), (0.28, -5.3, 0), 0.17, K),
    sbox((1.15, 1.2, 0.7), (0, -5.7, 0), C, bevel=0.15),
    sbox((1.2, 0.28, 0.76), (0, -5.7, 0), K),
    rod([(0, -6.2, 0), (0, -6.75, 0), (0.42, -7.15, 0), (0.3, -7.65, 0), (-0.2, -7.75, 0), (-0.5, -7.35, 0)], 0.3, "Steel", 5),
]
for shell in hang:
    m.add(shell.deform(lambda c: turn @ c + start))

m.finish()

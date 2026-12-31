"""The ship's bow, Z 30 to 63: flat sides that turn into a flared bow with a raked stem, and the
raised forecastle with its anchors."""

from hullkit import *

m = MapMesh("ShipHullBow")
rng = random.Random(12)
h = Hull(SPLITS[1], STEM)

HAWSE = (51.5, 2.4)  # where the anchors hang, (u, y)

paintwork = seams((35.2, 43.9)) + scupper(rng, 32.6, rusty=(1.9, 9.4)) + [wear(rng, 30.6, 45, 3), wear(rng, 47, 57, 2.2)]
paintwork += rust(rng, HAWSE[0], 0.4, 2.0, 10) + rust(rng, 45.6, -4.4, 1.0, 5)
h.side(-1, paintwork)
h.side(1, seams((40,)) + rust(rng, HAWSE[0], 0.4, 2.0, 8) + scupper(rng, 34) + [wear(rng, 31, 48, 3)])
h.deck(plating((31.2,), 12.3, 30.1, 37.9) + [
    ([(-x, z - 0.06), (x, z - 0.06), (x, z + 0.06), (-x, z + 0.06)], "RustDark") for x, z in ((11.4, 40.6), (9.8, 45.2), (6.8, 50.6))])
h.joint(SPLITS[1])
m.add(h.shell())
m.add(*strake(SPLITS[1], 62.5), outlet(45.6, -4.2))

# ------------------------------------------------------------ front of the forecastle
for x in (-7.5, 7.5):
    m.add(box((2.3, 0.3, 3.9), S(x, 1.95, 37.95), "ShipWhite"))
    m.add(box((1.8, 0.4, 3.3), S(x, 1.95, 37.94), "HullBlueDark"))
    m.add(box((0.3, 0.2, 0.16), S(x + 0.55, 2.0, 37.65), "ShipYellow"))
for x in (-3.4, 0, 3.4):
    m.add(cylinder(0.55, 0.3, "Y", 8, S(x, 2.8, 37.95), "ShipWhite", phase=0.5))
    m.add(cylinder(0.38, 0.4, "Y", 8, S(x, 2.8, 37.93), "Glass", phase=0.5))
m.add(box((2 * inner(38, FORE)[0], 0.4, 0.3), S(0, FORE, 37.98), "HullBlueDark"))

# ------------------------------------------------------------ anchors
for s in (-1, 1):
    at = frame(*HAWSE, s)
    m.add(onto(lathe([(0.75, -0.6), (1.0, 0.12), (0.85, 0.3), (0.5, 0.24)], 10, "Z", "HullBlueDark")
               .paint("Ink", lambda c, n: n.z > 0.95 and c.xy.length < 0.2), at))
    half = [(0.24, 0.1), (0.24, -2.4), (0.62, -2.3), (0.82, -1.1), (1.35, -2.1), (1.2, -3.05), (0.45, -3.4)]
    anchor = prism(half + [(-x, y) for x, y in reversed(half)], 0.5, "Z", (0, 0, 0.3), "Ink")
    m.add(onto(anchor, at))

# ------------------------------------------------------------ forecastle deck
for x, z, turn in ((8.6, 43, 0), (-8.6, 43, 0), (3.6, 52.5, 25), (-3.6, 52.5, -25)):
    m.add(*bollards(x, FORE, z, turn))
for x in (-10.4, 10.4):
    m.add(*bollards(x, 0, 32.4))
# A breakwater to throw the sea aside.
m.add(prism([(0, -55.6), (3.4, -53.9), (3.4, -53.6), (0, -55.2), (-3.4, -53.6), (-3.4, -53.9)], 0.9, "Z", (0, 0, FORE + 0.4), "ShipWhite"))

m.finish(ground=-32)

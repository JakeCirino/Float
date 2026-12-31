"""The middle of the ship's hull, Z -14 to 30: two cracks on the lagoon side, the open hold and
its leaning hatch cover."""

from hullkit import *

m = MapMesh("ShipHullMiddle")
rng = random.Random(21)
h = Hull(*SPLITS)

# ------------------------------------------------------------ lagoon side
SMALL, BIG = (-6, -13.2), (19.5, -13.4)
small, big = crack(*SMALL, 8.3, 5.5, 1), crack(*BIG, 15.4, -4, 0)
paintwork = seams((-11.5, 1.2, 10.2, 27.9)) + [
    (rect(1.27, 10.13, -11.07, -10.93), "HullBlueDark"),
    wear(rng, -13.5, -3.2, 2.4), wear(rng, 1, 9.5, 3.2), wear(rng, 12, 28.5, 2.8),
]
paintwork += scupper(rng, -10, rusty=(1.4, 6.6)) + scupper(rng, 3.6, rusty=(1.9, 9.5)) + scupper(rng, 14) + scupper(rng, 25.6, rusty=(1.5, 6))
# What ran out of the cracks.
for u, y, w, l in ((-7.4, -14, 1.5, 6.4), (-4.6, -14.2, 1.1, 4.6), (15.6, -14, 1.7, 5.6), (19.6, -14.6, 2.0, 8), (23.6, -14.6, 1.4, 5.2)):
    paintwork += rust(rng, u, y, w, l)
paintwork += rust(rng, 5.9, -9.4, 0.9, 5.6)
paintwork += [halo(rng, small, *SMALL), halo(rng, big, *BIG)]
# Load line: a ring with a bar through it.
ring = lambda r: [(9 - 2.2 + r * math.cos(math.pi * i / 6), -14.6 + r * math.sin(math.pi * i / 6)) for i in range(12)]
h.side(-1, paintwork + [(ring(1.0), "ShipWhite"), (ring(0.72), "HullBlue"), (rect(5.2, 8.4, -14.72, -14.48), "ShipWhite")], [(small, 0.9), (big, 0.9)])

# ------------------------------------------------------------ ocean side
other = seams((-4, 12)) + scupper(rng, -6, rusty=(1.8, 8)) + scupper(rng, 9) + scupper(rng, 24, rusty=(2.2, 9))
other += [wear(rng, -12, 2, 3), wear(rng, 8, 27, 2.6)]
h.side(1, other)

# ------------------------------------------------------------ deck and hold
HOLD = (-8.2, 8.2, 19.3, 28.2, 6)
deck = plating((-6, 2, 10, 17.5), 12.3, -13.9, 29.9)
h.deck(deck, [HOLD])
h.joint(SPLITS[0])
h.joint(SPLITS[1])
m.add(h.shell())
m.add(*strake(*SPLITS))

# Coaming: a rim around the hold, with a lip.
def rim(x, z, y):
    return [S(a * x, y, 23.75 + b * z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

m.add(loft([rim(8.7, 4.95, -0.2), rim(8.7, 4.95, 1.45), rim(9.0, 5.25, 1.45), rim(9.0, 5.25, 1.9), rim(8.1, 4.35, 1.9), rim(8.1, 4.35, -0.3)], "ShipYellow", closed=True))
for x in (-6, -2, 2, 6):
    m.add(prism([(-19.0, -0.1), (-18.45, -0.1), (-18.95, 1.4), (-19.0, 1.4)], 0.3, "X", (x, 0, 0), "ShipYellow"))

# The cover stands on the bow end of the coaming, leaning back against its stays.
cover = [box((17.5, 5.5, 0.5), (0, 0, 0), "ShipYellow", bevel=0.12)]
for x in (-8.3, -4.15, 0, 4.15, 8.3):
    cover.append(box((0.45, 5.1, 0.42), (x, 0, 0.36), "Mustard"))
for y in (-2.45, 2.45):
    cover.append(box((16.6, 0.4, 0.34), (0, y, 0.33), "Mustard"))
for c in cover:
    c.rotate("X", -64).rotate("Y", -1.5).move(*S(0.4, 4.15, 27.5))
m.add(*cover)

# ------------------------------------------------------------ torn plates
for i, j, tip in ((3, 1, (-9.6, -10.7)), (5, 3, (-6.6, -10.2)), (7, 6, (-3.9, -11.0)), (12, 10, (-5.2, -16.8)), (14, 13, (-8.6, -15.9))):
    m.add(shard(small, i, j, tip, out=0.95))
for i, j, tip in ((3, 1, (14.0, -10.4)), (5, 3, (17.2, -10.5)), (10, 8, (25.2, -11.6)), (15, 13, (21.2, -17.3)), (17, 15, (17.8, -17.0)), (19, 18, (14.0, -15.6))):
    m.add(shard(big, i, j, tip, out=1.1))

# ------------------------------------------------------------ small things
m.add(outlet(5.9, -9.2), outlet(-1.0, -10.2, 1))
for k in range(9):  # rungs down to the strake
    m.add(box((0.32, 1.5, 0.16), S(-13.1, 0.4 - k * 0.85, 11.8), "ShipWhite" if k > 3 else "HullBlueDark"))

m.finish(ground=-32)

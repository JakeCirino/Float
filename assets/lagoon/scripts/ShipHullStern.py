"""The ship's stern, Z -54 to -14: the widest view of flat side, one crack, and a square stern
with a rail."""

from hullkit import *

m = MapMesh("ShipHullStern")
rng = random.Random(5)
h = Hull(STERN, SPLITS[0])

# ------------------------------------------------------------ lagoon side
AT = (-26, -13.4)
torn = crack(*AT, 13.4, 5, 0)
paintwork = seams((-45.9, -33.4, -20.4)) + [
    (rect(-45.83, -33.47, -11.07, -10.93), "HullBlueDark"),
    wear(rng, -52, -37, 3), wear(rng, -34.5, -21, 2.6), wear(rng, -19.4, -14.8, 1.9),
]
paintwork += scupper(rng, -48, rusty=(1.5, 5)) + scupper(rng, -36.5, rusty=(2.1, 10)) + scupper(rng, -27)
paintwork += scupper(rng, -16.6, rusty=(1.8, 8.6))
for u, y, w, l in ((-29.6, -14.4, 1.6, 6.8), (-25.8, -14.8, 1.9, 7.6), (-22.4, -13.6, 1.3, 5.6), (-34.6, -9.6, 1.0, 5)):
    paintwork += rust(rng, u, y, w, l)
paintwork += rust(rng, -41, -9.6, 1.0, 5.4)
paintwork.append(halo(rng, torn, *AT))
h.side(-1, paintwork, [(torn, 0.9)])

# ------------------------------------------------------------ ocean side and stern
other = seams((-40, -24)) + scupper(rng, -44) + scupper(rng, -31) + scupper(rng, -20, rusty=(2.2, 9))
h.side(1, other + [wear(rng, -44, -28, 3), wear(rng, -25, -15, 2.4)])
h.transom(rust(rng, -5.6, 0.2, 1.6, 7) + rust(rng, 5.6, 0.2, 1.3, 5) + [
    (rect(-6.6, -4.6, 0.15, 0.8), "Ink"), (rect(4.6, 6.6, 0.15, 0.8), "Ink")])
h.deck(plating((-48, -40, -30, -22), 11, -47, -14.1))
h.joint(SPLITS[0])
m.add(h.shell())
m.add(*strake(STERN, SPLITS[0]))

# ------------------------------------------------------------ torn plates
for i, j, tip in ((3, 1, (-31.2, -10.4)), (5, 3, (-28.0, -10.0)), (10, 8, (-21.0, -10.8)), (15, 13, (-24.6, -17.2)), (17, 15, (-27.6, -17.2)), (19, 18, (-31.4, -16.2))):
    m.add(shard(torn, i, j, tip, out=1.1))
m.add(outlet(-34.6, -9.4), outlet(-41, -9.4), outlet(-35, -10, 1))

# ------------------------------------------------------------ rail around the stern
path = []
for u in (-46.2, -48.5, -51, -53, STERN):
    (x, z), (a, b) = surf(u, 1.8), inner(u, 1.8)
    path.append(((x + a) / 2, (z + b) / 2))
path += [(-x, z) for x, z in reversed(path)]
for y, r in ((3.0, 0.12), (2.4, 0.09)):
    m.add(tube([S(x, y, z) for x, z in path], r, 4, color="ShipWhite"))
posts = path[:1] + path[2:3] + path[4:6] + path[7:8] + path[9:] + [(x, path[4][1]) for x in (-5, 0, 5)]
for x, z in posts:
    m.add(box((0.2, 0.2, 1.4), S(x, 2.35, z), "ShipWhite"))

for x in (-7.5, 7.5):
    m.add(*bollards(x, 0, -50, 90))

m.finish(ground=-32)

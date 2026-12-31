"""Reef ridge A: long, gently waving layers with worn ledges, broken by a few big blocks."""

from rockkit import *

m = MapMesh("RidgeA")
rng = random.Random(11)

chunks = []
for side in (-1, 1):
    # Layers from the foot up: middle height, half height, how far the front reaches.
    for z, tall, reach in ((1.2, 1.7, 3.75), (4.1, 1.3, 3.45), (6.8, 1.6, 3.2), (9.3, 1.0, 2.75), (11.3, 1.4, 3.05)):
        x = -22 + rng.uniform(0, 3)
        while x < 21:
            half = rng.uniform(2.2, 5.6)
            out = reach + rng.uniform(-0.45, 0.2) + 0.3 * math.sin((x + half) / 5.5 + 2 * side)
            wave = 0.7 * math.sin((x + half) / 7 + side + z / 6)
            chunks.append(Chunk(rng, (x + half, side * (out - 2), z + wave + rng.uniform(-0.3, 0.3)), (half, 2, tall * rng.uniform(0.75, 1.2)),
                                (side * rng.uniform(0, 9), rng.uniform(-6, 6), rng.uniform(-7, 7)), 0.4, rng.uniform(-0.45, 0.45)))
            x += 2 * half + rng.uniform(-0.6, 0.4)
# Big blocks through several layers.
for x, side, z, half in ((-13.5, 1, 5.0, (2.2, 2, 4.2)), (9, 1, 7.6, (2.6, 2, 3.2)), (-5, -1, 3.8, (2.8, 2, 3.4)), (14.5, -1, 6.5, (2.0, 2, 4.6))):
    chunks.append(Chunk(rng, (x, side * 1.6, z), half, (side * 5, rng.uniform(-9, 9), rng.uniform(-12, 12)), 0.55, -0.3))
# The top: long flat slabs with low spots between them.
for x, half, top in ((-15.5, 4.4, 12.95), (-7.5, 3.4, 13.15), (4.2, 3.0, 12.75), (10.6, 3.4, 13.15), (17.2, 3.0, 12.7)):
    chunks.append(Chunk(rng, (x, rng.uniform(-0.4, 0.4), top - 1), (half, 2.4, 1), (rng.uniform(-3, 3), rng.uniform(-2, 2), rng.uniform(-8, 8)), 0.5, -0.3))
chunks += shoulders(rng, ((1, -17, 2.6, 3.5, 11.9), (1, -4, 3.2, 3.75, 12.7), (1, 13, 2.4, 3.6, 12.3), (-1, -10, 2.8, 3.7, 12.5), (-1, 1.5, 2.2, 3.4, 11.6), (-1, 9, 3.4, 3.75, 12.9)))

pinks = (((-9, 3, 12), 2.8), ((5, 3, 5.5), 2.2), ((12, 0, 13), 2.4), ((-16, -3, 8), 2.4), ((3, -3, 11), 2.4))
m.add(ridge(m, chunks, pinks, seed=1, cracks=((-1, -9, -10.5, 0.7), (1, 6, 4.5, 0.8), (-1, 11, 9, 0.6)),
            hollows=((1, -2.5, 5.6, 2.0, 1.2), (1, 16, 8.4, 1.6, 0.9), (-1, 5, 7.4, 2.2, 1.1), (-1, -14, 4.2, 1.5, 1.0))))
m.finish(smooth_angle=12)

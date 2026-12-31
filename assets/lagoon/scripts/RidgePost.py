"""Stump of reef rock where ridges meet. Round, as 2 to 4 ridges can run into any side."""

from rockkit import *

m = MapMesh("RidgePost")
rng = random.Random(5)

chunks = []
# Three uneven rounds of blocks, and a cap of two slabs.
for z, tall, reach, count in ((1.3, 1.9, 4.2, 6), (4.9, 2.1, 3.95, 5), (8.6, 1.9, 3.75, 6), (11.3, 1.6, 3.95, 5)):
    turn = rng.uniform(0, 360)
    for i in range(count):
        a = turn + (i + rng.uniform(-0.2, 0.2)) * 360 / count
        out = reach + rng.uniform(-0.4, 0.1)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        chunks.append(Chunk(rng, (c * (out - 1.6), s * (out - 1.6), z + rng.uniform(-0.7, 0.7)), (1.6, 1.9 * 5.4 / count, tall * rng.uniform(0.8, 1.2)),
                            (rng.uniform(-7, 7), rng.uniform(0, 6), a + rng.uniform(-10, 10)), 0.5, rng.uniform(-0.4, 0.4)))
chunks.append(Chunk(rng, (-0.7, 0.5, 12.2), (2.6, 2.7, 1.0), (2, -2, 25), 0.55, -0.3))
chunks.append(Chunk(rng, (1.9, -1.4, 11.8), (1.7, 1.9, 1.0), (-3, 4, -15), 0.55, -0.2))

m.add(post(m, chunks, (((2.6, 2.4, 11), 2.4), ((-3, -2, 7), 2.0)), seed=6))
m.finish(smooth_angle=12)

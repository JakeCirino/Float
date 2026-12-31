"""Boulder A: one stout, chipped block with a smaller one grown onto it."""

from rockkit import *

m = MapMesh("BoulderA")
rng = random.Random(3)
chunks = [
    Chunk(rng, (0, 0.2, 0), (1.8, 2.1, 1.7), (12, -8, 15), 0.45),
    Chunk(rng, (0.4, -0.7, -0.3), (1.6, 1.9, 1.5), (-20, 15, 30), 0.5),
    Chunk(rng, (-0.4, 0.4, 0.8), (1.3, 1.6, 1.2), (10, 20, -20), 0.5),
]
m.add(boulder(m, chunks, (((-1, -1, 1.6), 1.3),), seed=1))
m.finish(smooth_angle=12)

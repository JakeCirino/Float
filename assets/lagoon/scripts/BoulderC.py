"""Boulder C: a wedge, broad at one end and with a blunt ridge along its back."""

from rockkit import *

m = MapMesh("BoulderC")
rng = random.Random(29)
chunks = [
    Chunk(rng, (0, 0.6, 0), (1.8, 1.7, 1.7), (25, 10, 45), 0.55),
    Chunk(rng, (0.1, -0.7, -0.3), (1.4, 2.0, 1.2), (-12, 35, 8), 0.5),
    Chunk(rng, (-0.9, 0.3, -0.7), (0.9, 1.2, 0.8), (0, -25, -30), 0.6),
]
m.add(boulder(m, chunks, (((1.3, 1.2, 0.8), 1.2), ((-1, -1.5, -1), 0.9)), seed=3))
m.finish(smooth_angle=12)

"""Boulder B: tilted layers, split into steps."""

from rockkit import *

m = MapMesh("BoulderB")
rng = random.Random(14)
chunks = [
    Chunk(rng, (0.15, 0.4, -0.95), (1.55, 1.8, 0.7), (14, 10, 10), 0.6),
    Chunk(rng, (-0.15, -0.2, -0.1), (1.75, 2.1, 0.85), (20, 4, -12), 0.55),
    Chunk(rng, (0.25, 0.5, 0.9), (1.25, 1.35, 0.85), (8, 16, 25), 0.6),
]
m.add(boulder(m, chunks, seed=2, triangles=200))
m.finish(smooth_angle=12)

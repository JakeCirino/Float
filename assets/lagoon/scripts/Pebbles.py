"""A few worn stones lying together, sunk a little into the sand."""

from rockkit import *

m = MapMesh("Pebbles")
rng = random.Random(8)


def stone(center, size, turn, tones):
    """An uneven, flattened ball: fewer facets than the rocks, and softer."""
    s = sphere(1, segments=7, rings=4)
    at = Vector([rng.uniform(0, 50) for _ in range(3)])
    s.deform(lambda c: c * (1 + 0.22 * noise.noise(c * 0.9 + at)))
    s.rotate("X", 65).rotate("Y", 20)  # so no pole ends up on top
    s.scale(*size).rotate("Z", turn).rotate("X", rng.uniform(-9, 9)).move(*center)
    s.paint(tones[1]).paint(tones[0], lambda c, n: n.z > 0.6).paint(tones[2], lambda c, n: n.z < 0.05)
    for v in s.bm.verts:
        v.co.z = max(v.co.z, -0.24)
    return m.add(s)


stone((0.45, 0.3, 0.17), (0.68, 0.55, 0.43), 20, ("RockPale", "RockTan", "RockMid"))
stone((-0.55, 0.38, 0.09), (0.56, 0.42, 0.31), -35, ("RockTan", "RockMid", "RockBrown"))
stone((-0.2, -0.52, 0.1), (0.6, 0.42, 0.33), 10, ("RockPale", "RockMid", "RockBrown"))
stone((0.72, -0.62, 0.03), (0.32, 0.27, 0.23), 60, ("RockPink", "RockPink", "RockPinkDark"))
m.finish(smooth_angle=30, ground=0)

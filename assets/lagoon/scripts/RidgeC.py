"""Reef ridge C: thick slabs tipped to one side, stepping up along the ridge like a broken
stair, with a notch where they part."""

from rockkit import *

m = MapMesh("RidgeC")
rng = random.Random(37)

chunks = []
for side in (-1, 1):
    # The slabs lie at about 24 degrees, seen from either side, and steeper past the notch.
    tilt = math.radians(24)
    along = Vector((math.cos(tilt), 0, math.sin(tilt)))
    up = Vector((-math.sin(tilt), 0, math.cos(tilt)))
    for layer in range(-5, 7):
        base = Vector((0, 0, 6)) + up * (layer * 2.9 + 1.2 * side)
        s = -30 + rng.uniform(0, 5)
        while s < 30:
            half = rng.uniform(3.0, 6.2)
            p = base + along * (s + half)
            if -23 < p.x < 23 and -2 < p.z < 13:
                out = 3.65 - 0.055 * max(p.z, 0) + rng.uniform(-0.7, 0.1)
                chunks.append(Chunk(rng, (p.x, side * (out - 2), p.z), (half, 2, rng.uniform(1.2, 1.7)),
                                    (side * rng.uniform(-3, 8), -24 + rng.uniform(-6, 6), rng.uniform(-8, 8)), 0.4, rng.uniform(-0.45, 0.45)))
            s += 2 * half + rng.uniform(-0.3, 0.8)
    for x in (-17, -8.5, 1.5, 9, 17.5):
        size = rng.uniform(1.2, 1.9)
        chunks.append(Chunk(rng, (x + rng.uniform(-2, 2), side * 2.6, rng.uniform(0, 1)), (size * 1.4, size * 0.7, size), (rng.uniform(-15, 15), rng.uniform(-20, 20), rng.uniform(-30, 30)), 0.55, 0.15))
# The top: short steps, each rising toward +X and breaking off.
for x, half, top in ((-16.5, 2.8, 12.9), (-10.6, 2.6, 13.1), (-4.6, 2.4, 13.0), (4.5, 3.0, 12.95), (11, 2.8, 13.1), (17.4, 2.4, 12.8)):
    chunks.append(Chunk(rng, (x, rng.uniform(-0.4, 0.4), top - 1.2), (half, 2.45, 1.05), (rng.uniform(-3, 3), -7, rng.uniform(-15, 15)), 0.4, -0.3))
chunks += shoulders(rng, ((1, -13, 3.0, 3.75, 12.8), (1, 5, 2.4, 3.6, 12.2), (1, 14, 2.6, 3.7, 12.7), (-1, -15, 2.4, 3.6, 12.1), (-1, -5, 2.8, 3.75, 12.8), (-1, 7.5, 3.0, 3.7, 12.6)))

pinks = (((-15, 3, 10), 2.6), ((-3, 2, 12.5), 2.2), ((9, 3, 6), 2.6), ((16, -3, 11), 2.6), ((2, -3, 7.5), 2.4), ((-11, -3, 12), 2.0))
m.add(ridge(m, chunks, pinks, seed=3, cracks=((0, 1.2, -0.4, 0.9),),
            hollows=((1, -12, 4.5, 1.8, 1.1), (1, 14, 9, 1.4, 0.9), (-1, 9, 5, 2.0, 1.2), (-1, -6, 9.3, 1.5, 0.8))))
m.finish(smooth_angle=12)

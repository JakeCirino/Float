"""Reef ridge B: upright, leaning columns like old coral heads, with deep gaps between them
and rounded lumps on top."""

from rockkit import *

m = MapMesh("RidgeB")
rng = random.Random(23)

chunks = []
for side in (-1, 1):
    x, tall = -22 + rng.uniform(0, 1.5), side > 0
    while x < 21:
        half = rng.uniform(1.5, 2.9)
        out = rng.uniform(3.1, 3.6) if tall else rng.uniform(2.75, 3.2)
        top = rng.uniform(12.2, 13.0) if tall else rng.uniform(7, 10.5)
        lean = rng.uniform(-9, 9)
        mid = x + half
        # A column that gets thinner upward, then a wider head on it.
        chunks.append(Chunk(rng, (mid, side * (out - 2), top / 2 - 0.5), (half, 2, top / 2 + 0.5), (side * rng.uniform(2, 5), lean, rng.uniform(-14, 14)), 0.55, rng.uniform(-0.3, 0.5)))
        head = mid + math.tan(math.radians(lean)) * top / 2
        chunks.append(Chunk(rng, (head, side * (out - 1.7), top - 1.5), (half * 1.1, 2, rng.uniform(1.3, 1.9)), (side * rng.uniform(0, 8), rng.uniform(-10, 10), rng.uniform(-14, 14)), 0.6, rng.uniform(-0.5, 0)))
        if not tall:  # another head behind and above the short ones
            chunks.append(Chunk(rng, (head + rng.uniform(-0.5, 0.5), side * 0.75, 11.2), (half * 1.1, 2, 1.7), (side * rng.uniform(0, 8), rng.uniform(-12, 12), rng.uniform(-14, 14)), 0.6, rng.uniform(-0.3, 0.2)))
        x += 2 * half + rng.uniform(-0.1, 0.45)
        tall = rng.random() < (0.3 if tall else 0.75)
    # Fallen lumps along the foot.
    for x in range(-19, 21, 6):
        size = rng.uniform(1.2, 2.2)
        chunks.append(Chunk(rng, (x + rng.uniform(-2, 2), side * rng.uniform(2.6, 3.0), rng.uniform(0.2, 1.0)), (size * 1.3, size * 0.7, size), (rng.uniform(-20, 20), rng.uniform(-25, 25), rng.uniform(-30, 30)), 0.6, 0.1))
    # Lumps grown onto the columns, so no front stays bare.
    for x in range(-18, 20, 4):
        size = rng.uniform(1.0, 1.8)
        chunks.append(Chunk(rng, (x + rng.uniform(-1.2, 1.2), side * 1.7, rng.uniform(4, 10)), (size, rng.uniform(1.3, 1.85), size * rng.uniform(1, 1.7)), (side * rng.uniform(-5, 10), rng.uniform(-20, 20), rng.uniform(-20, 20)), 0.6, rng.uniform(-0.4, 0.3)))
# The top: separate lumps of different heights.
for x, half, top in ((-18, 2.2, 12.6), (-13.2, 2.4, 13.2), (-8.4, 2.0, 12.8), (-2.5, 2.8, 13.2), (6.5, 2.2, 12.9), (11.4, 2.1, 13.2), (16.8, 2.6, 12.75)):
    chunks.append(Chunk(rng, (x, rng.uniform(-0.6, 0.6), top - 1.2), (half, 2.5, 1.2), (rng.uniform(-5, 5), rng.uniform(-5, 5), rng.uniform(-25, 25)), 0.65, -0.3))
chunks += shoulders(rng, ((1, -14.5, 2.2, 3.75, 12.6), (1, 1, 2.4, 3.7, 12.9), (1, 9.5, 1.8, 3.6, 12.2), (-1, -16, 2.0, 3.7, 12.8), (-1, -4.5, 2.4, 3.75, 12.4), (-1, 14, 2.3, 3.75, 12.8)))

pinks = (((-13, 1.5, 13), 2.6), ((-1, 3, 8.5), 2.4), ((13, 3, 11), 2.6), ((7, -3, 9), 2.6), ((-7, -3, 4), 2.2), ((-18, -3, 11), 2.0))
hollows = ((1, 5, 6.5, 1.1, 1.8), (1, -10, 4, 1.0, 1.5), (-1, 12, 6, 1.1, 1.7), (-1, -2, 8, 1.0, 1.4))
m.add(ridge(m, chunks, pinks, seed=2, foot=0.6, hollows=hollows))
m.finish(smooth_angle=12)

"""Park bench: green slats on two black cast-iron side frames.

Each frame is two sweeping bars crossed by a seat rail. The rear bar runs from a splayed
foot up into the leaning back. The front one rises from its foot, bulges ahead of the
seat and rolls over into the armrest. The slats overhang both frames.
"""

from propkit import *

p = Prop("ParkBench")

FRAME_X = 2.56  # center of each side frame


def bar(path, color="Black"):
    """A flat cast bar in the YZ plane. Each point is (y, z, width, thickness in X), plus
    an optional cut direction (y, z) that replaces the mitre, e.g. for a flat foot."""
    rings = []
    at = [Vector((q[0], q[1])) for q in path]
    for i, q in enumerate(path):
        a = (at[i] - at[max(i - 1, 0)]).normalized()
        b = (at[min(i + 1, len(at) - 1)] - at[i]).normalized()
        t = (a + b).normalized()
        cut = Vector(q[4]).normalized() if len(q) > 4 else Vector((-t.y, t.x))
        k = q[2] / 2
        if len(q) <= 4 and 0 < i < len(path) - 1:
            k /= max(0.6, t.dot(a))
        l, r = at[i] + cut * k, at[i] - cut * k
        h = q[3] / 2
        rings.append([(-h, l.x, l.y), (h, l.x, l.y), (h, r.x, r.y), (-h, r.x, r.y)])
    return loft(rings, color)


def slat(width, y, z, tilt, thick=0.18, chamfer=0.06):
    """A plank along X with its two upper long edges chamfered, tilted about X."""
    w, t, c = width / 2, thick / 2, chamfer
    outline = [(-w, -t), (w, -t), (w, t - c), (w - c, t), (-w + c, t), (-w, t - c)]
    return prism(outline, 6, "X", color="Green").rotate("X", tilt).move(0, y, z)


FLAT = (-1, 0)  # same way round as the mitres, or the bar twists
rear = bar([
    (-0.83, -1.5, 0.34, 0.3, FLAT),
    (-0.68, -1.18, 0.26, 0.3),
    (-0.55, -0.78, 0.27, 0.3),
    (-0.52, -0.3, 0.3, 0.3),
    (-0.63, 0.3, 0.27, 0.3),
    (-0.81, 1.02, 0.24, 0.3),
    (-0.88, 1.38, 0.24, 0.3),
    (-0.93, 1.5, 0.12, 0.3, FLAT),
])
front = bar([
    (0.83, -1.5, 0.34, 0.3, FLAT),
    (0.7, -1.18, 0.25, 0.3),
    (0.7, -0.75, 0.25, 0.3),
    (0.85, -0.3, 0.22, 0.3),
    (0.88, 0.1, 0.2, 0.32),
    (0.74, 0.37, 0.2, 0.36),
    (0.38, 0.46, 0.18, 0.4),
    (-0.15, 0.38, 0.17, 0.4),
    (-0.62, 0.43, 0.16, 0.24),
])
rail = bar([(-0.52, -0.5, 0.24, 0.22), (0.72, -0.5, 0.24, 0.22)])
for side in (rear, front, rail):
    side.move(FRAME_X)
    p.add(side, side.mirrored("X"))

for y, z, tilt in ((-0.2, -0.3, 5), (0.19, -0.31, 0), (0.575, -0.33, -7)):
    p.add(slat(0.285, y, z, tilt))
for k in range(3):  # leaning with the frame; the arms pass between the lower two
    p.add(slat(0.36, -0.4 - 0.132 * k, 0.18 + 0.5 * k, -75))

p.finish()

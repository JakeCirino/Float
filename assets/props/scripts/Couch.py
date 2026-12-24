"""Couch: a chunky, slightly saggy secondhand sofa.

One flat upholstery color, so every cushion is its own pillow with rounded ends. The
rounding opens wide grooves between them that hold shadow, and no two sit alike.
"""

from propkit import *

p = Prop("Couch")


def shrink(outline, by):
    """Pull an outline in by about `by` on every side."""
    us, vs = [u for u, _ in outline], [v for _, v in outline]
    cu, cv = (min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2
    ku = 1 - 2 * by / (max(us) - min(us))
    kv = 1 - 2 * by / (max(vs) - min(vs))
    return [(cu + (u - cu) * ku, cv + (v - cv) * kv) for u, v in outline]


def pillow(x0, x1, outline, r, puff):
    """A cushion along X from a (y, z) outline: full in the middle, rounded at both ends.
    `puff(y, z)` moves the middle ring, to crown or dent it."""
    mid = [puff(y, z) for y, z in outline]
    rings = [(x0, shrink(outline, r)), (x0 + r * 0.8, outline), ((x0 + x1) / 2, mid),
             (x1 - r * 0.8, outline), (x1, shrink(outline, r))]
    return loft([[(x, y, z) for y, z in ring] for x, ring in rings], "Olive")


# Base: a plain box under the cushions, its front rail sagging a little.
base = loft(
    [[(x, y, z + (dz if z < -0.8 else 0)) for y, z in
      [(-1.0, -1.08), (1.12, -1.08), (1.26, -0.95), (1.26, -0.4), (-1.0, -0.4)]]
     for x, dz in ((-3.5, 0), (0, -0.07), (3.5, 0))], "Olive")
p.add(base)

# Seat. The outer two are plump, the middle one is the most sat-on. The hidden rear
# underside slopes away to save triangles.
SEAT = [(1.2, -0.55), (1.42, -0.32), (1.4, -0.04), (1.16, 0.12), (0.2, 0.14), (-0.9, 0.08)]
for x0, x1, lift, crown, dent, tilt in (
        (-3.1, -1.05, 0.04, 0.08, 0.06, 1.0), (-1.03, 1.0, -0.03, 0.0, -0.13, 0), (1.02, 3.1, 0.03, 0.09, 0.08, -1.5)):
    c = pillow(x0, x1, SEAT, 0.25, lambda y, z: (
        y + (0.05 if y > 1.3 else 0), z + (dent if z > 0.13 else crown if z > -0.1 else 0)))
    p.add(c.rotate("Y", tilt, ((x0 + x1) / 2, 0, 0)).move(z=lift))

# Back cushions: plump, leaning back, slumped to different heights.
BACK = [(-0.45, 0.0), (-0.36, 0.35), (-0.48, 1.0), (-0.72, 1.28), (-1.02, 1.2), (-1.27, 0.8)]
for x0, x1, top, tilt in ((-3.02, -1.04, 1.5, -1.5), (-1.02, 0.98, 1.37, 1.2), (1.01, 3.02, 1.46, 2.5)):
    c = pillow(x0, x1, BACK, 0.25, lambda y, z: (y + (0.12 if y > -0.6 else 0), z + (0.1 if z > 1.2 else 0.04 if z > 0.9 else 0)))
    c.rotate("Y", tilt, ((x0 + x1) / 2, 0, 0.7))
    p.add(c.move(z=top - max(v.co.z for v in c.bm.verts)))

# Back frame behind them, rolled over at the top, with a sunken panel like the arms have.
FRAME = [(-1.32, -1.05), (-0.8, -1.05), (-0.8, 0.98), (-0.98, 1.1), (-1.3, 1.1), (-1.5, 0.92), (-1.5, 0.62)]
frame = p.add(loft(
    [[(x, y, z - (sag if z > 0 else 0)) for y, z in ring] for x, ring, sag in (
        (-3.72, shrink(FRAME, 0.14), 0), (-3.55, FRAME, 0), (0, FRAME, 0.12), (3.55, FRAME, 0), (3.72, shrink(FRAME, 0.14), 0))],
    "Olive"))
on_back = lambda c, n: n.y < -0.9 and c.z < 0.5 and abs(c.x) < 3
frame.inset(0.2, 0, on_back).inset(0.06, -0.09, lambda c, n: on_back(c, n) and abs(c.x) < 2 and -0.8 < c.z < 0.3)

# Arms: fat rolled tops, worn down in the middle, with a sunken front panel.
ARM = [(3.02, -1.12), (3.84, -1.12), (3.84, 0.0), (4.0, 0.24), (3.94, 0.56), (3.66, 0.74), (3.24, 0.7), (2.96, 0.42)]
rings = [(-1.18, shrink(ARM, 0.12), 0), (-1.04, ARM, 0), (0.1, ARM, 0.06), (1.36, ARM, 0),
         (1.5, shrink(ARM, 0.1), 0), (1.5, shrink(ARM, 0.17), 0), (1.42, shrink(ARM, 0.2), 0)]
arm = loft([[(x, y, z - (sag if z > 0.4 else 0)) for x, z in ring] for y, ring, sag in rings], "Olive")
p.add(arm, arm.mirrored("X"))

# Feet: stubby turned legs, splayed outward.
for sx in (-1, 1):
    for sy in (-1, 1):
        foot = cylinder(0.17, 0.58, "Z", 6, (0, 0, -1.21), "Brown", radius2=0.27)
        foot.deform(lambda v: (v.x + (0.1 * sx if v.z < -1.25 else 0), v.y + (0.06 * sy if v.z < -1.25 else 0), v.z))
        p.add(foot.move(3.3 * sx, 1.0 * sy))

p.finish(smooth_angle=52)

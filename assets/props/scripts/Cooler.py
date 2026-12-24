"""Picnic cooler: tapered Red tub, fat overhanging White lid, White bail handles."""

from propkit import *

p = Prop("Cooler")

TOP, BOTTOM = 0.42, -1.0  # z of the tub


def plan(hx, hy, r, z, n=2):
    """Rounded rectangle seen from above, 2*hx by 2*hy, corners in n steps."""
    ring = []
    for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            t = math.radians(start + 90 * i / n)
            ring.append((sx * (hx - r) + r * math.cos(t), sy * (hy - r) + r * math.sin(t), z))
    return ring


# tub, narrower at the bottom, and the lid sitting over it
p.add(loft([plan(1.46, 0.68, 0.2, BOTTOM), plan(1.58, 0.8, 0.3, BOTTOM + 0.14), plan(1.7, 0.88, 0.32, TOP + 0.1)], "Red"))
p.add(loft([plan(1.86, 1.0, 0.42, TOP), plan(1.86, 1.0, 0.42, 0.8), plan(1.68, 0.82, 0.3, 1.0)], "White"))


# bail handles: they start under the lid and swing out from the sloping tub
def grip(z, thick):
    """x of the handle's outer or inner face at height z, so each face stays flat."""
    return 2.0 - 0.2 * (z + 0.46) / 0.9 - thick


for s in (-1, 1):
    path = [(-0.6, 0.44, -0.4, 0.44), (-0.6, -0.3, -0.4, -0.22), (-0.44, -0.46, -0.36, -0.26),
            (0.44, -0.46, 0.36, -0.26), (0.6, -0.3, 0.4, -0.22), (0.6, 0.44, 0.4, 0.44)]
    p.add(loft([[(s * grip(zo, 0.2), yo, zo), (s * grip(zo, 0), yo, zo), (s * grip(zi, 0), yi, zi), (s * grip(zi, 0.2), yi, zi)]
                for yo, zo, yi, zi in path], "White"))

# front: latch hanging off the lid, drain plug low in the corner
p.add(box((0.7, 0.24, 0.56), (0, 0.85, 0.3), "White").deform(
    lambda v: (v.x * (0.85 if v.z < 0.2 else 1), v.y + (0.02 if v.z < 0.2 and v.y > 0.9 else -0.04 if v.y > 0.9 else 0), v.z)))
p.add(cylinder(0.23, 0.3, "Y", 8, (1.05, 0.84, -0.6), "White", radius2=0.16, phase=0.5))

# back: two hinges
for x in (-1, 1):
    p.add(box((0.5, 0.24, 0.36), (x, -0.87, 0.36), "White"))

p.finish()

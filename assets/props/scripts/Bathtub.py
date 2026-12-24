"""Clawfoot bathtub. The hollow collider sets the inside: floor at Z = +0.5, walls 0.5
thick. The rim dips toward the taps so they fit under the top of the size box."""

from propkit import *

SIDES = 16
FLOOR = 0.5
RIM = 1.16  # top of the rim at the tap end
RISE = 1.5 - RIM  # extra height at the back rest

p = Prop("Bathtub")


def ring(a, b, z, power, lift=0.0):
    """A rounded-rectangle ring. `lift` is how much of the back rest's rise it follows."""
    pts = []
    for i in range(SIDES):
        t = 2 * math.pi * i / SIDES
        t += 0.07 * math.sin(4 * t)  # crowd points into the corners, where the curve is
        c, s = math.cos(t), math.sin(t)
        n = power + max(0, s) * 1.2  # the tap end is squarer than the back rest
        x = math.copysign(abs(c) ** (2 / n), c) * a if abs(c) > 1e-9 else 0.0
        y = math.copysign(abs(s) ** (2 / n), s) * b if abs(s) > 1e-9 else 0.0
        k = min(1, max(0, (0.8 - y / b) / 1.8))
        pts.append((x, y, z + lift * RISE * k * k * (3 - 2 * k)))
    return pts


# Tub: up the outside, over the rolled rim, down to the inside floor.
p.add(loft([
    ring(0.80, 2.15, -1.10, 2.3),
    ring(1.30, 2.75, -0.88, 2.4),
    ring(1.64, 3.10, -0.22, 2.6, 0.1),
    ring(1.77, 3.26, 0.76, 2.9, 1),
    ring(1.95, 3.45, 0.77, 3, 1),
    ring(2.00, 3.50, 0.95, 3, 1),
    ring(1.90, 3.40, 1.11, 3, 1),
    ring(1.73, 3.23, RIM, 3, 1),
    ring(1.54, 3.04, 1.06, 3, 1),
    ring(1.46, 2.94, 0.72, 3, 0.4),
    ring(1.36, 2.84, FLOOR, 3),
], "White"))


# Claw feet. Built pointing along +X, then turned to face the corners.
def foot_ring(d, z, along, across):
    return [
        (d + along * math.cos(t), across * math.sin(t), z)
        for t in (2 * math.pi * (i + 0.5) / 6 for i in range(6))
    ]


def polar(d, degrees, z):
    return (0.08 + d * math.cos(math.radians(degrees)), d * math.sin(math.radians(degrees)), z)


def paw_ring(z, toe, notch, heel):
    """Outline of a paw: three blunt toes with notches between them, and a heel."""
    outline = [(toe, -62), (toe, -36), (notch, -25), (toe, -13), (toe, 13), (notch, 25), (toe, 36), (toe, 62), (heel, 180)]
    return [polar(d, t, z) for d, t in outline]


def foot(sx, sy):
    leg = loft([
        foot_ring(-0.22, -0.25, 0.20, 0.34),
        foot_ring(0.12, -0.66, 0.27, 0.40),
        foot_ring(0.06, -1.18, 0.17, 0.20),
    ], "Steel")
    paw = loft([
        paw_ring(-1.50, 0.50, 0.33, 0.30),
        paw_ring(-1.34, 0.50, 0.33, 0.30),
        paw_ring(-1.12, 0.26, 0.22, 0.20),
    ], "Steel")
    turn = {(1, 1): 40, (-1, 1): 140, (-1, -1): 220, (1, -1): 320}[sx, sy]
    for s in (leg, paw):
        p.add(s.rotate("Z", turn).move(sx * 1.25, sy * 2.15, 0))


for sx in (1, -1):
    for sy in (1, -1):
        foot(sx, sy)

# Taps on the front rim: two cross handles with the spout between them.
for sx in (1, -1):
    p.add(cylinder(0.17, 0.32, "Z", 6, (sx * 0.78, 3.12, 1.2), "Steel", radius2=0.11))
    for turn, height in ((45, 0.17), (-45, 0.13)):
        bar = box((0.62, 0.18, height), (0, 0, 1.415), "Steel")
        p.add(bar.rotate("Z", turn).move(sx * 0.78, 3.12, 0))
p.add(tube([(0, 3.22, 1.0), (0, 3.22, 1.22), (0, 3.02, 1.37), (0, 2.62, 1.37), (0, 2.42, 1.22), (0, 2.42, 0.98)], 0.15, 6, color="Steel"))

# Plughole, with its drain stub under the tub.
p.add(lathe([(0.36, 0.45), (0.34, 0.60), (0.21, 0.60), (0.17, 0.52), (0, 0.52)], 8, "Z", "Steel").move(0, 1.85, 0))
p.add(cylinder(0.2, 0.4, "Z", 6, (0, 1.6, -1.12), "Steel"))

p.finish(smooth_angle=45)

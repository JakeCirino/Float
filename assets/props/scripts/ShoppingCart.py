"""Supermarket cart. The basket is a sparse grid of thick bars laid over a tapered box:
`at(t, h, side)` gives a point on it, so every wire follows the same taper."""

from propkit import *

p = Prop("ShoppingCart")


def mix(a, b, k):
    return a + (b - a) * k


def at(t, h, side=1.0, out=0.0):
    """A point on the basket. t: 0 back to 1 nose. h: 0 floor to 1 rim. side: -1 to 1
    across. `out` pushes it off the side walls."""
    x = mix(mix(1.04, 0.62, t), mix(1.36, 0.88, t), h)
    y = mix(mix(-1.62, -1.86, h), mix(1.66, 2.3985, h), t)
    z = mix(mix(-0.42, -0.12, t), mix(1.30, 1.02, t), h)
    return (side * (x + out), y, z)


def wire(points, radius=0.075, closed=False, sides=4, color="Steel"):
    return p.add(tube(points, radius, sides, closed, color))


def post(low, high, half):
    """A square bar whose sides stay in line with X and Y, however it leans."""
    p.add(loft([
        [(x + dx * half, y + dy * half, z) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for x, y, z in (low, high)
    ], "Steel"))


# Basket: a heavy rim, a floor loop and two bands, with U-shaped wires hung from the rim.
def loop(h, radius, out=0.0):
    b, f = out * 0.5, 1 + out * 0.25
    wire([at(-b * 0.5, h, -1, out), at(-b * 0.5, h, 1, out), at(f, h, 1, out), at(f, h, -1, out)], radius, True)


loop(1, 0.13)
loop(0.64, 0.08, 0.03)
loop(0.31, 0.08, 0.03)
loop(0, 0.10)
for t in (0.2, 0.4, 0.6, 0.8):
    wire([at(t, 1, -1), at(t, 0, -1), at(t, 0, 1), at(t, 1, 1)], 0.07)
for s in (-0.4, 0.4):
    wire([at(0, 1, s), at(0, 0, s), at(1, 0, s), at(1, 1, s)], 0.085)
for s in (-1, 1):
    for t in (0, 1):
        post(at(t, 0, s), at(t, 1, s), 0.07)

# Child-seat flap, hinged on the back rim and leaning into the basket.
p.add(box((2.0, 0.14, 0.95), (0, 0, 0), "Red", bevel=0.05).rotate("X", 14).move(0, -1.67, 0.80))

# Push handle: a fat red grip between two steel ends.
p.add(cylinder(0.19, 2.5, "X", 8, (0, -2.31, 1.81), "Red"))
for s in (-1, 1):
    p.add(cylinder(0.15, 0.34, "X", 8, (s * 1.33, -2.31, 1.81), "Steel"))

# Frame: from the handle down the back, then forward under the basket to the front wheels.
WHEEL = 0.41
RAIL = -0.98
for s in (-1, 1):
    wire([(s * 1.375, -2.31, 1.81), (s * 1.375, -1.95, 1.14), (s * 1.18, -1.82, RAIL)], 0.14)
    wire([(s * 1.17, -1.82, RAIL), (s * 0.80, 1.70, RAIL)], 0.14)
    post((s * 0.845, 1.25, RAIL), (s * 0.735, 0.80, -0.20), 0.08)
for y, x in ((-1.80, 1.17), (0.0, 0.98), (1.62, 0.80)):
    wire([(-x, y, RAIL), (x, y, RAIL)], 0.09)


# Wheels in U-shaped forks.
def caster(x, y):
    r = WHEEL / math.cos(math.pi / 10)
    c = -2 + WHEEL
    tire = lathe([(r * 0.6, -0.16), (r, -0.10), (r, 0.10), (r * 0.6, 0.16)], 10, "X", "Steel")
    tire.paint("Red", lambda c, n: abs(n.x) > 0.99)
    p.add(tire.move(x, y, c))
    low, crown, top = c - 0.1, RAIL - 0.14, RAIL + 0.13  # the crown swallows the frame's joints
    fork = [(-0.27, low), (-0.17, low), (-0.17, crown), (0.17, crown), (0.17, low), (0.27, low), (0.27, top), (-0.27, top)]
    p.add(prism([(z, u) for u, z in fork], 0.26, "Y", (x, y, 0), "Steel"))


for s in (-1, 1):
    caster(s * 1.17, -1.80)
    caster(s * 0.80, 1.62)

p.finish()

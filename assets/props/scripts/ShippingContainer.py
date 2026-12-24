"""Shipping container, open at the front. The hollow collider sets the inside: floor at
Z = -3, ceiling at +3.5, walls at 3.5 from the middle and the back wall at Y = -7.5.

The corrugated skin is one tube: rings of four corners stepping along Y, out and back in
again. One set of triangles gives ribs on the walls and roof, inside and out, and cross
members under the floor. Frame bars cover its corners and ends."""

from propkit import *

p = Prop("ShippingContainer")

RIBS = 7
FRAME = 3.92  # outside of the frame; only the castings reach the size box
FLOOR = -3.0


def ribs(half, end, count, slope):
    """[(position, is_out), ...] for trapezoid ribs with even grooves between them and at
    both edges of the opening, -half to half. The sheet runs on to `end`, under the frame."""
    flat = (2 * half - 2 * count * slope) / (2 * count + 1)
    steps = [(-end, 0)]
    for i in range(count):
        a = -half + flat + i * 2 * (flat + slope)
        steps += [(a, 0), (a + slope, 1), (a + slope + flat, 1), (a + 2 * slope + flat, 0)]
    return steps + [(end, 0)]


# Skin: along the outside to the front, then back along the inside.
def section(y, x, top, bottom):
    return [(x, y, top), (-x, y, top), (-x, y, bottom), (x, y, bottom)]


steps = ribs(7.3, 7.4, RIBS, 0.24)
outside = [section(y, 3.6 + 0.24 * o, 3.6 + 0.24 * o, -3.5 - 0.36 * o) for y, o in steps]
inside = [section(y, 3.51 + 0.22 * o, 3.51 + 0.22 * o, FLOOR) for y, o in steps]
skin = p.add(loft(outside + inside[::-1], "Rust", closed=True))
skin.paint("Steel", lambda c, n: n.z > 0.9 and abs(c.z - FLOOR) < 0.01)

# Back wall
steps = ribs(3.5, 3.7, 5, 0.2)
p.add(loft([[(x, -7.58 - 0.22 * o, z) for z in (-3.5, 3.7)] + [(x, -7.44 - 0.22 * o, z) for z in (3.7, -3.5)]
            for x, o in steps], "Rust"))
grooves = [(steps[4 * i][0] + steps[4 * i + 1][0]) / 2 for i in range(1, 5)]


# Frame: bars with their outer edge beveled
def bar(lo, hi, bevel=True):
    size = [h - l for l, h in zip(lo, hi)]
    mid = [(h + l) / 2 for l, h in zip(lo, hi)]
    along = max(range(3), key=lambda i: size[i])
    out = [math.copysign(1, m) for m in mid]
    edge = lambda c, d: abs(d[along]) > 0.9 and all(c[i] * out[i] > size[i] / 2 - 0.01 for i in range(3) if i != along)
    b = box(size, (0, 0, 0), "Rust")
    return (b.bevel(0.12, where=edge) if bevel else b).move(*mid)


def span(s, near, far):
    return (near, far) if s > 0 else (-far, -near)


# The castings cover the ends of the bars.
for s in (1, -1):
    x0, x1 = span(s, 3.5, FRAME)
    p.add(bar((x0, -7.2, 3.5), (x1, 7.2, FRAME)))
    p.add(bar((x0, -7.35, -FRAME), (x1, 7.35, -3.1), bevel=False))
    y0, y1 = span(s, 7.3, 7.92)
    p.add(bar((-3.55, y0, 3.5), (3.55, y1, FRAME)))
    p.add(bar((-3.55, y0, 0.02 - FRAME), (3.55, y1, FLOOR + 0.01), bevel=False))
    for sx in (1, -1):
        a, b = span(sx, 3.49, FRAME - 0.02)
        y0, y1 = span(s, 7.28, 7.9)
        p.add(bar((a, y0, -3.4), (b, y1, 3.4)))

# Corner castings with lifting holes, except underneath
CASTING = (0.76, 1.0, 0.76)
for sx in (1, -1):
    for sy in (1, -1):
        for sz in (1, -1):
            sign = (sx, sy, sz)
            c = box(CASTING, [k * (h / 2 - w / 2) for k, h, w in zip(sign, p.size, CASTING)], "Steel")
            for axis in (0, 1, 2) if sz > 0 else (0, 1):
                c.inset(0.2, 0, lambda m, n: n[axis] * sign[axis] > 0.9, "Rust")
            if sz > 0 and sy < 0:  # these two show in the back corners of the ceiling
                c.paint("Rust", lambda m, n: n.x * sx < -0.9 or n.z < -0.9 or n.y > 0.9)
            p.add(c)

# Locking bars on the back, a pair for each door, with a handle across each pair
for x in grooves:
    p.add(box((0.22, 0.3, 7.3), (x, -7.8, 0.1), "Steel"))
for s in (1, -1):
    a, b = sorted(abs(x) for x in grooves if x * s > 0)
    p.add(box((b - a + 0.5, 0.24, 0.26), (s * (a + b) / 2, -7.88, -0.8), "Steel"))

p.finish()

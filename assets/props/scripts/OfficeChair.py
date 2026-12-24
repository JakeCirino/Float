"""OfficeChair: a padded swivel chair on a five-spoke star.

Black swallows shading, so the cushions are fat and rounded and everything structural
is Gray: the silhouette carries it. One spoke points straight ahead: its caster sets the
front of the size box, the backrest the rear, and the arm pads both sides.
"""

from propkit import *

p = Prop("OfficeChair")


def rounded(hx, hy, r):
    """A rectangle outline with three points per corner."""
    k = r * (1 - math.sqrt(0.5))
    quarter = [(hx, hy - r), (hx - k, hy - k), (hx - r, hy)]
    out = list(quarter)
    out += [(-x, y) for x, y in reversed(quarter)]
    out += [(-x, -y) for x, y in quarter]
    out += [(x, -y) for x, y in reversed(quarter)]
    return out


def bar(sections, color="Gray"):
    """A four-sided bar through [(center, half width vector, half depth vector), ...]."""
    rings = []
    for c, u, v in sections:
        c, u, v = Vector(c), Vector(u), Vector(v)
        rings.append([c - u - v, c + u - v, c + u + v, c - u + v])
    return loft(rings, color)


# Star base: five tapering spokes, each nosing down over a fat caster.
WHEEL, HALF = 0.22, 0.14  # wheel height from axle to floor, half its width
for i, swivel in enumerate((90, 25, -35, 40, -20)):
    def ring(r, w, top, low, slope=0.75):
        return [(r, -w, low), (r, w, low), (r, w * slope, top), (r, -w * slope, top)]

    spoke = loft([ring(0.1, 0.15, -1.16, -1.44), ring(0.7, 0.115, -1.38, -1.57), ring(0.85, 0.095, -1.455, -1.58)], "Gray")
    r = WHEEL / math.cos(math.pi / 8)
    wheel = cylinder(r, 2 * HALF, "X", 8, color="Black", phase=0.5).rotate("Z", swivel)
    reach = 1 - WHEEL if i == 0 else 0.76
    wheel.move(reach, 0, WHEEL - 2)
    for s in (spoke, wheel):
        p.add(s.rotate("Z", 90 + 72 * i))

# Hub, gas-lift sleeve and the thinner piston, in one turned piece.
p.add(lathe([(0.27, -1.5), (0.17, -1.1), (0.17, -0.92), (0.1, -0.92), (0.1, -0.6)], 6, "Z", "Gray"))

# Tilt mechanism under the seat.
p.add(bar([((0, 0, -0.72), (0.24, 0, 0), (0, 0.3, 0)), ((0, 0, -0.52), (0.4, 0, 0), (0, 0.45, 0))]))

# Seat: a thick cushion, dished on top, with a front edge that rolls down.
seat = loft([[(x, y, z) for x, y in rounded(hx, hy, r)] for hx, hy, r, z in (
    (0.64, 0.62, 0.22, -0.6), (0.76, 0.74, 0.26, -0.48), (0.76, 0.74, 0.26, -0.3), (0.62, 0.6, 0.2, -0.18))], "Black")
seat.deform(lambda v: (v.x, v.y + 0.1, v.z - (0.07 if v.y > 0.4 else 0)))
p.add(seat)


# Backrest: two fat rolls, a lumbar and an upper, with a sewn channel between them. The
# sides wrap forward and the top leans back.
def section(z, hw, y, front=0.16, back=0.15):
    half = [(0.5 * hw, front - 0.04), (0.88 * hw, front), (hw, 0.02), (0.76 * hw, -back)]
    pts = half + [(-x, d) for x, d in reversed(half)]
    return [(x, y + d, z) for x, d in pts]


p.add(loft([section(0.02, 0.52, -0.67, 0.07, 0.07), section(0.16, 0.68, -0.66), section(0.68, 0.75, -0.66, 0.2),
            section(0.78, 0.71, -0.68, 0.1, 0.11), section(0.88, 0.75, -0.69, 0.18), section(1.62, 0.73, -0.8, 0.18),
            section(1.88, 0.65, -0.84, 0.13, 0.13), section(2.0, 0.47, -0.86, 0.03, 0.05)], "Black"))

# Spine: from the mechanism, out behind the seat, up the back and flaring into a plate.
p.add(bar([
    ((0, -0.3, -0.62), (0.13, 0, 0), (0, 0, -0.07)),
    ((0, -0.84, -0.6), (0.13, 0, 0), (0, -0.07, -0.07)),
    ((0, -0.84, 0.3), (0.17, 0, 0), (0, -0.08, 0)),
    ((0, -0.86, 0.55), (0.34, 0, 0), (0, -0.08, 0)),
    ((0, -0.9, 1.05), (0.28, 0, 0), (0, -0.1, 0)),
]))

# Armrests: an L-shaped post from under the seat, and a fat pad.
for s in (-1, 1):
    p.add(bar([
        ((s * 0.35, 0, -0.62), (0, 0.13, 0), (0, 0, 0.055)),
        ((s * 0.87, 0, -0.62), (0, 0.13, 0), (-s * 0.055, 0, 0.055)),
        ((s * 0.87, -0.02, 0.34), (0, 0.1, 0), (-s * 0.055, 0, 0)),
    ]))
    pad = loft([[(sx * hx, sy * hy, z) for sx, sy in ((1, -0.8), (1, 0.8), (0.5, 1), (-0.5, 1), (-1, 0.8), (-1, -0.8), (-0.5, -1), (0.5, -1))]
                for hx, hy, z in ((0.13, 0.48, 0.28), (0.13, 0.48, 0.4), (0.08, 0.42, 0.47))], "Black")
    p.add(pad.move(s * 0.87, 0.05))

p.finish(smooth_angle=52)

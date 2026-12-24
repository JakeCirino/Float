"""Orange traffic cone with two white bands, on a chunky square base."""
from propkit import *

p = Prop("TrafficCone")

# Base: a square slab with clipped corners and a sloped top edge. It alone sets the
# 2 x 2 footprint, so the cone can have any number of sides.
BASE_TOP = -1.12


def slab(half, cut, z):
    a, b = half, half - cut
    return [(x, y, z) for x, y in ((a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b), (-b, -a), (b, -a))]


# The slope is 35.8 degrees off the walls: any less and it shades into them, any more
# and it shades around the corners (see smooth_angle below).
DROP = 0.15
IN = DROP * math.tan(math.radians(35.8))
p.add(loft([
    slab(1.0, 0.22, -1.5),
    slab(1.0, 0.22, BASE_TOP - DROP),
    slab(1.0 - IN, 0.22 - IN * (2 - math.sqrt(2)), BASE_TOP),
], "Orange"))

# Cone: one straight taper from FOOT to TIP, with the bands painted on its own faces.
FOOT, TIP = 0.76, 0.27
LOW, HIGH = BASE_TOP - 0.04, 1.5


def on_cone(z):
    return (FOOT + (TIP - FOOT) * (z - LOW) / (HIGH - LOW), z)


p.add(lathe(
    [on_cone(z) for z in (LOW, -0.55, -0.05, 0.40, 0.85, HIGH)] + [(0.16, HIGH), (0, HIGH - 0.5)],
    segments=10, axis="Z", phase=0.5,
    color=["Orange", "White", "Orange", "White", "Orange", "Orange", "Orange"],
))

# The cone's sides meet at 35.4 degrees, so this smooths them and nothing on the base.
p.finish(smooth_angle=35.6)

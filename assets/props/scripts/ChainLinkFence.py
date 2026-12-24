"""Chain-link fence panel: a pipe frame on two flat feet, around diagonal wires.

The wires lie on a diamond lattice stretched to fit between the frame's center lines, so
they always meet the pipes in pairs. One direction sits in front of the other.
"""

from propkit import *

p = Prop("ChainLinkFence")

POST_X, RAIL_Z = 3.7, 2.42  # center lines of the frame
POST, RAIL = 0.2, 0.18  # half-widths across the flats
WIRE = 0.078  # half-width, corner to corner
LAYER = 0.045  # each wire direction's distance from the middle; less than WIRE, so they touch
COLS, ROWS = 7, 5  # diamonds between the center lines


def pipe(profile, axis):
    """Eight-sided and flat toward the viewer. Radii are measured to the flats."""
    return lathe([(r / math.cos(math.pi / 8), h) for r, h in profile], 8, axis, "Steel", phase=0.5)


def wire(a, b, y):
    """A square bar between two (x, z) points, stopping short of them inside the pipe. Its
    corners face the viewer, so it catches light like round wire instead of a flat slat."""
    a, b = Vector((a[0], y, a[1])), Vector((b[0], y, b[1]))
    along = (b - a).normalized()
    side, deep = along.cross(Vector((0, 1, 0))) * WIRE, Vector((0, WIRE, 0))
    ends = (a + along * 0.08, b - along * 0.08)
    p.add(loft([[e + side, e + deep, e - side, e - deep] for e in ends], "Steel"))


# Lattice points run from (0, 0) at the bottom left to (COLS, ROWS). Every wire climbs one
# row per column; the second direction is the first one mirrored.
def spot(col, row, s):
    return (s * (col / COLS * 2 - 1) * POST_X, (row / ROWS * 2 - 1) * RAIL_Z)


for s in (-1, 1):
    for k in range(1 - ROWS, COLS):
        start, end = max(k, 0), min(k + ROWS, COLS)
        wire(spot(start, start - k, s), spot(end, end - k, s), s * LAYER)

# The cut wire ends stick up past the top rail in little Vs.
for col in range(1, COLS):
    for s in (-1, 1):
        x, z = spot(col, ROWS, 1)
        tip = (x + s * 0.27, s * LAYER, z + 0.44)
        base = [(x + s * 0.05 + a, s * LAYER + b, z + 0.08) for a, b in ((-0.08, -0.06), (0.08, -0.06), (0, 0.08))]
        p.add(loft([base, [tip]], "Steel"))

for s in (-1, 1):
    p.add(pipe([(RAIL, -POST_X), (RAIL, POST_X)], "X").move(z=s * RAIL_Z))
    p.add(pipe([(POST, -2.9), (POST, 2.8)], "Z").move(x=s * POST_X))
    p.add(pipe([(0.255, 2.7), (0.255, 2.84), (0.13, 3.0)], "Z").move(x=s * POST_X))
    for t in (-1, 1):  # clamps where the rails meet the posts
        p.add(pipe([(0.25, -0.16), (0.25, 0.16)], "Z").move(x=s * POST_X, z=t * RAIL_Z))
    p.add(loft([[(s * POST_X + a * (0.3 - i), b * (0.5 - i), z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for z, i in ((-3, 0), (-2.86, 0), (-2.78, 0.08))], "Steel"))

p.finish(smooth_angle=50)  # pipes shade round; wires stay crisp

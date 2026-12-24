"""Modular dock float: a Black molded block with deep ribs wrapping over its edges, Gray
tread pads, and a Gray connector lug in each cut-off corner.

Each rib bar runs right through the body, so one bar makes a rib on two opposite sides
and the bars cross underneath as a waffle.
"""

from propkit import *

p = Prop("DockFloat")


def plan(half, cut, z):
    """Square seen from above with its corners cut off, `half` from center to side."""
    a, b = half, half - cut
    return [(a, -b, z), (a, b, z), (b, a, z), (-b, a, z), (-a, b, z), (-a, -b, z), (-b, -a, z), (b, -a, z)]


# core; its corner cuts start inside the outer ribs, so no sliver of side shows there
p.add(loft([plan(2.32, 0.62, -0.8), plan(2.44, 0.72, 0.66), plan(2.2, 0.42, 0.93)], "Black"))

# ribs, a hair different per direction so no two faces share a plane where they cross
for axis, low, high in (("X", -1.0, 0.91), ("Y", -0.95, 0.89)):
    for t in (-1.38, 0, 1.38):
        side = [(-2.8, low), (2.8, low), (3, 0.6), (2.66, high), (-2.66, high), (-3, 0.6)]
        bar = prism([(z, x) for x, z in side], 0.7, "Y", color="Black").move(y=t)
        p.add(bar if axis == "X" else bar.rotate("Z", 90))

# tread pads, their tops level with the top of the size box
for x in (-1.05, 1.05):
    for y in (-1.05, 1.05):
        p.add(loft([[(x + a * h, y + b * h, z) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for h, z in ((0.96, 0.85), (0.88, 1.0))], "Gray"))

# corner lugs: a rounded tongue with a pin hole painted into its top face
LOW, HIGH, PIN, R = -0.15, 0.38, 2.52, 0.2
outline = [(1.66, 2.3), (2.3, 1.66), (3, 2.2), (2.87, 2.87), (2.2, 3)]
hole = [(PIN - R, PIN - R), (PIN + R, PIN - R), (PIN + R, PIN + R), (PIN - R, PIN + R)]
verts = [(x, y, LOW) for x, y in outline] + [(x, y, HIGH) for x, y in outline + hole]
faces = [(0, 1, 2, 3, 4)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)]
faces += [(5, 6, 10), (6, 7, 11, 10), (7, 8, 12, 11), (8, 9, 13, 12), (9, 5, 10, 13), (10, 11, 12, 13)]
for k in range(4):
    lug = Shell(verts, faces, "Gray")
    lug.paint("Black", lambda c, n: n.z > 0.9 and abs(c.x - PIN) < 0.01 and abs(c.y - PIN) < 0.01)
    p.add(lug.rotate("Z", 90 * k))

p.finish(smooth_angle=20)  # flat facets, so every bevel catches light on the Black

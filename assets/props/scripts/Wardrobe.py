"""Old-fashioned wardrobe: two paneled doors under a heavy overhanging crown, on a
stepped plinth and four short feet.

One brown for everything, so the shapes do the work: deep steep-sided panels, a dark
gap between the doors, and big steps in the outline at the top and bottom.
"""

from propkit import *

p = Prop("Wardrobe")

HALF, BACK, FRONT = 1.68, -1.22, 0.9  # body: half-width, back and front
LOW, HIGH = -2.75, 2.8  # body, into the plinth and the crown
FACE = 1.22  # front of the doors
GAP = 0.09  # half the gap between them


def tiers(rings):
    """Stacked rectangles, [(half-width, half-depth, z), ...]."""
    return loft([[(sx * a, sy * b, z) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for a, b, z in rings], "Brown")


def door(x0, x1, z0, z1, split, inner=0.42, outer=0.22, rail=0.26, depth=0.27, slope=0.12):
    """A slab from the body to FACE with two sunken panels, above and below `split`. The
    `inner` stile, by the gap, is wider to carry the handle."""
    rect = lambda a, b, c, d, y: [(a, y, c), (b, y, c), (b, y, d), (a, y, d)]
    verts = rect(x0, x1, z0, z1, FRONT - 0.06) + rect(x0, x1, z0, z1, FACE) + [(x0, FACE, split), (x1, FACE, split)]
    faces = [(0, 1, 2, 3), (0, 1, 5, 4), (3, 2, 6, 7), (0, 4, 8, 7, 3), (1, 5, 9, 6, 2)]
    for ring, c, d in (((4, 5, 9, 8), z0 + rail + 0.1, split - rail / 2), ((8, 9, 6, 7), split + rail / 2, z1 - rail)):
        n = len(verts)
        verts += rect(x0 + inner, x1 - outer, c, d, FACE)
        verts += rect(x0 + inner + slope, x1 - outer - slope, c + slope, d - slope, FACE - depth)
        for i in range(4):
            j = (i + 1) % 4
            faces += [(ring[i], ring[j], n + j, n + i), (n + i, n + j, n + 4 + j, n + 4 + i)]
        faces.append((n + 4, n + 5, n + 6, n + 7))
    return Shell(verts, faces, "Brown")


# body, with one sunken panel on each side and on the back
body = box((2 * HALF, FRONT - BACK, HIGH - LOW), (0, (FRONT + BACK) / 2, (HIGH + LOW) / 2), "Brown")
for n in ((1, 0, 0), (-1, 0, 0), (0, -1, 0)):
    n = Vector(n)
    face = max(body.bm.faces, key=lambda f: f.normal.dot(n)).calc_center_median()
    here = lambda m, d: d.dot(n) > 0.9 and (m - face).length < 0.05
    body.inset(0.36, 0, here).inset(0.11, -0.18, here)
p.add(body)

# doors, sunk into the plinth, and their handles
right = p.add(door(GAP, 1.54, -2.62, 2.48, -0.85))
p.add(right.mirrored("X"))
for s in (-1, 1):
    x = s * (GAP + 0.21)
    p.add(box((0.28, 0.18, 1.3), (x, FACE + 0.02, 0.1), "Steel"))
    p.add(lathe([(0.24, FACE + 0.08), (0.14, FACE + 0.27)], 8, "Y", "Steel", phase=0.5).move(x=x, z=0.1))

# crown, plinth, feet
p.add(tiers([(1.76, 1.3, 2.6), (1.76, 1.3, 2.8), (2, 1.5, 3.08), (2, 1.5, 3.32), (1.84, 1.34, 3.5)]))
p.add(tiers([(1.84, 1.36, -3.06), (1.84, 1.36, -2.72), (1.7, 1.24, -2.56)]))
for sx in (-1, 1):
    for sy in (-1, 1):
        p.add(loft([[(sx * 1.52 + a * w, sy * 1.04 + b * w, z) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                    for w, z in ((0.2, -3.5), (0.31, -3.02))], "Brown"))

p.finish()

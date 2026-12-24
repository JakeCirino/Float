"""Sectional garage door lying flat, outside face up, its bottom edge toward the front.

Four White sections with four sunken panels each, hung between two Gray rails. The Gray
braces under the joints also show from above, as the floor of the gaps between sections.
Relief is shallow because players stand on it, so Gray slopes outline each panel.
"""
from propkit import *

p = Prop("GarageDoor")

FACE, PANEL, UNDER = 0.37, 0.3, -0.2  # heights of a section; rails and handle reach 0.5
HALF_X = 4.6  # sections end inside the rails
GAP = 0.2  # joint between sections
END = 3.92  # sections stop just short of the rail ends
FRONT = 2.05  # depth of the front section, which has a wide edge for the handle
DEPTH = (2 * END - FRONT - 3 * GAP) / 3  # and of the other three
CLEAR_X = 4.42  # inner side of the rails
STILE, RAIL = 0.34, 0.36  # frame around the panels, along X and Y
SLOPE = 0.13  # width of the Gray slopes that outline each panel


def section(y0, y1, front_rail=RAIL, panels=4):
    """A slab with a row of sunken panels, all one skin, so nothing is hidden inside."""
    verts, faces = [], []

    def ring(x0, x1, a, b, z):
        verts.extend([(x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z)])
        n = len(verts)
        return n - 4, n - 3, n - 2, n - 1

    def wall(a, b):
        faces.extend((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]) for i in range(4))

    top, bottom = (ring(-HALF_X, HALF_X, y0, y1, z) for z in (FACE, UNDER))
    wall(top, bottom)
    faces.append(bottom)
    width = (2 * CLEAR_X - (panels + 1) * STILE) / panels
    holes = []
    for i in range(panels):
        x0 = -CLEAR_X + STILE + i * (width + STILE)
        hole = ring(x0, x0 + width, y0 + RAIL, y1 - front_rail, FACE)
        floor = ring(x0 + SLOPE, x0 + width - SLOPE, y0 + RAIL + SLOPE, y1 - front_rail - SLOPE, PANEL)
        wall(hole, floor)
        faces.append(floor)
        holes.append(hole)
    # the face around the holes: a strip on each long side, then the stiles
    for left, right, l, r in ((top[0], top[1], 0, 1), (top[3], top[2], 3, 2)):
        row = [h[k] for h in holes for k in (l, r)]
        half = len(row) // 2
        faces.extend((left, a, b) for a, b in zip(row[:half], row[1:]))
        faces.extend((right, a, b) for a, b in zip(row[half:], row[half + 1:]))
        faces.append((left, row[half], right))
    faces.append((top[0], holes[0][0], holes[0][3], top[3]))
    faces.append((top[1], holes[-1][1], holes[-1][2], top[2]))
    faces.extend((a[1], b[0], b[3], a[2]) for a, b in zip(holes, holes[1:]))
    shell = Shell(verts, faces, "White")
    return shell.paint("Gray", lambda c, n: 0.1 < n.z < 0.95)


p.add(section(END - FRONT, END, front_rail=0.76))
for i in range(3):
    y = -END + i * (DEPTH + GAP)
    p.add(section(y, y + DEPTH))
    # brace along the joint, seen from below and through the gap
    p.add(box((9.4, 0.62, 0.74), (0, y + DEPTH + GAP / 2, -0.07), "Gray"))

# side rails, chamfered along the outer top edge
for s in (-1, 1):
    p.add(prism([(b, s * a) for a, b in ((CLEAR_X, -0.5), (5, -0.5), (5, 0.36), (4.86, 0.5), (CLEAR_X, 0.5))], 8, "Y", color="Gray"))

# lift handle on the front edge: a bar between two feet
y = END - 0.32
for x in (-1.15, 1.15):
    p.add(box((0.42, 0.52, 0.2), (x, y, 0.36), "Gray"))
p.add(box((2.4, 0.28, 0.18), (0, y, 0.41), "Gray"))

p.finish(smooth_angle=20)  # the panel slopes are only 28 degrees

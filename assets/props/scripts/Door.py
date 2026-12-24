"""Old four-panel house door lying flat, its top toward +Y, the same on both big faces.

The frame is one skin with four holes right through it, and a thin core fills them, so
each hole makes a sunken panel on both faces. Knob, backplate and hinge leaves also run
right through. The knobs alone reach z = -0.5 and 0.5.
"""
from propkit import *

p = Prop("Door")

FACE, CORE = 0.28, 0.08  # half thickness of the frame and of the panels
EDGE = 0.07  # chamfer around the slab
HINGE_X, KNOB_X = -1.78, 2.0  # the slab's long edges; the barrels fill the rest of the width
COLS = (-1.1, -0.08, 0.28, 1.28)  # panel edges across the door
ROWS = (-2.7, -0.85, -0.1, 2.95)  # and along it: short panels, lock rail, tall panels


def frame():
    verts, faces = [], []

    def add(*points):
        verts.extend(points)
        return list(range(len(verts) - len(points), len(verts)))

    def outline(inset, z):
        x0, x1, y = HINGE_X + inset, KNOB_X - inset, 3.5 - inset
        return add((x0, -y, z), (x1, -y, z), (x1, y, z), (x0, y, z))

    def wall(a, b):
        faces.extend((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]) for i in range(4))

    grids = []
    for z in (FACE, -FACE):
        ring = outline(EDGE, z)
        g = [add(*((x, y, z) for x in COLS)) for y in ROWS]  # g[row][column]
        sides = (g[0], [r[3] for r in g], g[3][::-1], [r[0] for r in g][::-1])
        for i, (a, b, c, d) in enumerate(sides):
            here, there = ring[i], ring[(i + 1) % 4]
            faces.extend([(here, a, b), (here, b, c), (here, c, there), (there, c, d)])
        faces.extend((g[r][1], g[r][2], g[r + 1][2], g[r + 1][1]) for r in range(3))
        faces.extend((g[1][c], g[1][c + 1], g[2][c + 1], g[2][c]) for c in (0, 2))
        grids.append((ring, g))
    (top, g), (bottom, h) = grids
    upper, lower = outline(0, FACE - EDGE), outline(0, EDGE - FACE)
    for a, b in ((top, upper), (upper, lower), (lower, bottom)):
        wall(a, b)
    for r in (0, 2):
        for c in (0, 2):
            wall(*([k[r][c], k[r][c + 1], k[r + 1][c + 1], k[r + 1][c]] for k in (g, h)))
    return Shell(verts, faces, "Maroon")


p.add(frame())
p.add(box((COLS[3] - COLS[0] + 0.2, ROWS[3] - ROWS[0] + 0.2, 2 * CORE),
          ((COLS[0] + COLS[3]) / 2, (ROWS[0] + ROWS[3]) / 2, 0), "Maroon"))

# both knobs in one piece, waisted so they flare out of the backplate
KNOB = (1.62, (ROWS[1] + ROWS[2]) / 2)
p.add(lathe([(0.24, -0.5), (0.37, -0.4), (0.06, 0), (0.37, 0.4), (0.24, 0.5)], 10, "Z", "Steel", phase=0.5).move(*KNOB))
p.add(box((0.42, 1.4, 2 * FACE + 0.08), (*KNOB, 0), "Steel"))

# hinges: a barrel past the edge, and a leaf that shows on both faces
for y in (-2.55, 2.75):
    p.add(cylinder(0.27, 0.95, "Y", 6, (-1.73, y, 0), "Steel", phase=0.5))
    p.add(box((0.5, 0.7, 2 * FACE + 0.08), (-1.52, y, 0), "Steel"))

p.finish()

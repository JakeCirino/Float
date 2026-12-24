"""Ping-pong table folded for storage: a lined Green top with a low net across the middle
and two U-shaped leg frames folded flat underneath.

The top, its rim and the Gray apron below are one shell, and the lines are faces of the
top itself, so nothing is stacked on the surface players stand on.
"""

from propkit import *

p = Prop("PingPongTable")

W, L = 2.4, 4.5  # half sizes of the top; the net posts reach x = 2.5
TOP, UNDER, APRON = 0.2, -0.06, -0.24  # playing surface, slab underside, apron underside
LINE, CENTER = 0.2, 0.08  # border line width, half width of the center line


def ring(x, y, z):
    return [(x, y, z), (-x, y, z), (-x, -y, z), (x, -y, z)]


def table_top():
    c = 0.05
    rings = [
        ring(W - LINE, L - LINE, TOP),  # inner edge of the border line
        ring(W - c, L - c, TOP),
        ring(W, L, TOP - c),
        ring(W, L, UNDER),
        ring(W - 0.16, L - 0.16, UNDER),
        ring(W - 0.16, L - 0.16, APRON),
        ring(W - 0.38, L - 0.38, APRON),
        ring(W - 0.38, L - 0.38, UNDER),
    ]
    colors = ["White", "White", "Green", "Green", "Gray", "Gray", "Gray"]
    y = L - LINE
    verts = [v for r in rings for v in r]
    m = len(verts)
    verts += [(CENTER, y, TOP), (-CENTER, y, TOP), (-CENTER, -y, TOP), (CENTER, -y, TOP)]
    faces, paint = [], []
    for r, color in enumerate(colors):
        for i in range(4):
            j, a, b = (i + 1) % 4, r * 4, r * 4 + 4
            inner = [a + j, a + i]
            if r == 0 and i == 0:  # the center line meets the border at both ends
                inner = [a + j, m + 1, m, a + i]
            if r == 0 and i == 2:
                inner = [a + j, m + 3, m + 2, a + i]
            faces.append([b + i, b + j] + inner)
            paint.append(color)
    last = (len(rings) - 1) * 4
    faces += [[0, m, m + 3, 3], [m + 1, 1, 2, m + 2], [m, m + 1, m + 2, m + 3], [last, last + 1, last + 2, last + 3]]
    paint += ["Green", "Green", "White", "Green"]
    s = Shell(verts, faces)
    s.bm.faces.ensure_lookup_table()
    for f, color in zip(s.bm.faces, paint):
        f[s.layer] = SWATCH[color]
    return s


p.add(table_top())

# net: a thin slab with a thicker tape along its top, between two posts clamped to the edge
p.add(box((4.6, 0.1, 0.24), (0, 0, 0.28), "Gray"))
p.add(box((4.64, 0.22, 0.11), (0, 0, 0.405), "White"))
post = p.add(box((0.3, 0.34, 0.76), (2.35, 0, 0.12), "Gray"))
p.add(post.mirrored("X"))

# folded legs: a frame at each end, hung from a hinge bar, with White feet toward the middle
for side in (1, -1):
    for x in (-1.45, 1.45):
        leg = p.add(box((0.28, 3.7, 0.3), (x, side * 2.2, -0.35), "Gray"))
        leg.paint("White", lambda c, n: n.y * side < -0.9)
    p.add(box((3.0, 0.24, 0.2), (0, side * 1.0, -0.36), "Gray"))
    p.add(box((4.2, 0.24, 0.18), (0, side * 3.7, -0.13), "Gray"))
p.add(box((4.2, 0.4, 0.16), (0, 0, -0.12), "Gray"))  # brace under the net

p.finish()

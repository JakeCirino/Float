"""Bowling ball, 2 studs wide, fired by the ball launcher. One round shell: purple with
black swirls and a white streak, painted on columns that twist from pole to pole, and three
finger holes around the top."""

from mathutils.geometry import delaunay_2d_cdt

from gunkit import *

SPECS.setdefault("BowlingBall", {
    "studio": (2, 2, 2), "size": (2, 2, 2), "target": 400, "max": 500, "swatches": ["Purple", "Black", "White"],
})
g = Gun("BowlingBall")

R = 1.0
CAP = 36  # degrees from the top to where the holes' part of the shell ends
# Direction and degrees from the top, then radius in degrees: two fingers and the thumb.
HOLES = [(55, 17.5, 9), (125, 17.5, 9), (270, 18, 10.5)]
DEPTH = 0.4
TWIST = 75  # degrees the columns turn between the equator and a pole
# Where each column starts at the equator. The four axes are in it, so the ball fills its box.
AROUND = [0, 18, 36, 54, 72, 90, 108, 126, 144, 162, 180, 198, 216, 234, 252, 262, 270, 288, 306, 324, 342]
# One letter for each column, from the holes down. K is black, W white and . purple. Swirls
# end in a point: ^ and / color only the lower half of their face, v and \ the upper half.
ROWS = [
    (54, r".......^............^"),
    (72, r"......^K....^./....^K"),
    (90, r".....^KK...^K.W....KK"),
    (108, r".....KKK...KK.W...^KK"),
    (126, r".....KKv...KK.W...KKv"),
    (144, r".....Kv....Kv.\...Kv."),
    (162, r".....v.....v......v.."),
    (180, r"....................."),
]
UPPER = {"K": "Black", "v": "Black", "W": "White", "\\": "White"}
LOWER = {"K": "Black", "^": "Black", "W": "White", "/": "White"}


def on_ball(polar, turn, radius=R):
    p, t = math.radians(polar), math.radians(turn)
    return Vector((math.sin(p) * math.cos(t), math.sin(p) * math.sin(t), math.cos(p))) * radius


def flat(v):
    """Seen from the bottom of the ball, which keeps circles round."""
    return Vector((v.x, v.y)) / (R + v.z)


n = len(AROUND)
verts, faces, colors = [], [], []


def face(points, color):
    faces.append(points)
    colors.append(color)


def ring(polar):
    start = len(verts)
    verts.extend(on_ball(polar, a + TWIST * (polar - 90) / 90) for a in AROUND)
    return start


# The top: triangles between the rim, the holes and the pole.
top = ring(CAP)
rims = []
for turn, polar, radius in HOLES:
    middle = on_ball(polar, turn, 1)
    side = middle.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(middle)
    a = math.radians(radius)
    rims.append(range(len(verts), len(verts) + 8))
    for i in range(8):
        t = math.tau * (i + 0.5) / 8
        verts.append((middle * math.cos(a) + (side * math.cos(t) + up * math.sin(t)) * math.sin(a)) * R)
verts.append(Vector((0, 0, R)))
loop = lambda r: [(r[i], r[(i + 1) % len(r)]) for i in range(len(r))]
edges = loop(range(top, top + n)) + [e for r in rims for e in loop(r)]
_, _, tris, *_ = delaunay_2d_cdt([flat(v) for v in verts], edges, [], 1, 1e-6)
for t in tris:
    if not any(all(i in r for i in t) for r in rims):
        face(tuple(t), "Purple")
# Each hole is a dark cone going in.
for r, (turn, polar, _) in zip(rims, HOLES):
    verts.append(on_ball(polar, turn, R - DEPTH))
    for a, b in loop(r):
        face((a, b, len(verts) - 1), "Black")

# The rest, a row at a time. Twisted quads aren't flat, so split each across its shorter way.
above = top
for polar, row in ROWS:
    assert len(row) == n, polar
    if polar == 180:
        verts.append(Vector((0, 0, -R)))
        for i in range(n):
            face((above + i, above + (i + 1) % n, len(verts) - 1), UPPER.get(row[i], "Purple"))
        break
    below = ring(polar)
    for i in range(n):
        j = (i + 1) % n
        a, b, c, d = above + i, above + j, below + j, below + i
        split = ((a, b, c), (a, c, d)) if (verts[a] - verts[c]).length < (verts[b] - verts[d]).length else ((a, b, d), (b, c, d))
        for t, half in zip(split, (UPPER, LOWER)):
            face(t, half.get(row[i], "Purple"))
    above = below

ball = Shell(verts, faces)
for f, color in zip(ball.bm.faces, colors):
    f[ball.layer] = SWATCH[color]
g.add(ball)

g.finish(smooth_angle=50)

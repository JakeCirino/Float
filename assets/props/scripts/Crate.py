"""Wooden crate: a chunky chamfered frame, six recessed plank panels, one brace on each.

One face is laid out flat as (u, v, w), w pointing out of the crate, and turned onto the
other five. The frame and panels are a single skin, so every triangle is on the outside.
"""

from propkit import *

p = Prop("Crate")

FRAME, PANEL = "Tan", "Brown"
HALF, CHAMFER = 1.5, 0.12
OPEN = 1.04  # half-width of the opening in the frame
FLOOR = 1.24  # height of the planks; frame 1.5, brace 1.39, groove bottoms 1.13
SEAM, GROOVE = 0.07, 0.11  # half-width and depth of the gap between planks

# right, up and out for each face, seen from outside
FACES = [
    ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
    ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
    ((0, 1, 0), (0, 0, 1), (1, 0, 0)),
    ((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
    ((-1, 0, 0), (0, -1, 0), (0, 0, 1)),
    ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
]


def turn(face, u, v, w):
    r, t, o = (Vector(a) for a in face)
    return r * u + t * v + o * w


def skin():
    verts, index, faces, colors = [], {}, [], []

    def add(points, color):
        ids = []
        for q in points:
            key = tuple(round(c, 4) + 0.0 for c in q)
            if key not in index:
                index[key] = len(verts)
                verts.append(key)
            ids.append(index[key])
        faces.append(ids)
        colors.append(color)

    a, b = HALF - CHAMFER, OPEN
    s = b / 3  # seams split the panel into three planks, which run along u
    profile = [(-b, FLOOR)]
    for c in (-s, s):
        profile += [(c - SEAM, FLOOR), (c, FLOOR - GROOVE), (c + SEAM, FLOOR)]
    profile.append((b, FLOOR))
    square = lambda r, w: [(-r, -r, w), (r, -r, w), (r, r, w), (-r, r, w)]
    for face in FACES:
        at = lambda *points: [turn(face, *q) for q in points]
        outer, inner = square(a, HALF), square(b, HALF)
        for i in range(4):
            j = (i + 1) % 4
            add(at(outer[i], outer[j], inner[j], inner[i]), FRAME)
        for (v0, w0), (v1, w1) in zip(profile, profile[1:]):
            add(at((-b, v0, w0), (b, v0, w0), (b, v1, w1), (-b, v1, w1)), PANEL)
        for v in (-b, b):
            add(at((-b, v, HALF), (b, v, HALF), (b, v, FLOOR), (-b, v, FLOOR)), FRAME)
        for u in (-b, b):
            level = [(u, v, w) for v, w in profile if w == FLOOR]
            add(at((u, b, HALF), (u, -b, HALF), *level), FRAME)
            for i in (1, 4):  # groove ends match the planks, or they show as pale nicks
                add(at(*((u, v, w) for v, w in profile[i : i + 3])), PANEL)
    # chamfers along the twelve edges, then the eight corners
    for k in range(3):
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                def q(t, m, n):
                    c = [0, 0, 0]
                    c[k], c[(k + 1) % 3], c[(k + 2) % 3] = t, s1 * m, s2 * n
                    return c
                add([q(-a, HALF, a), q(a, HALF, a), q(a, a, HALF), q(-a, a, HALF)], FRAME)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                add([(x * HALF, y * a, z * a), (x * a, y * HALF, z * a), (x * a, y * a, z * HALF)], FRAME)
    shell = Shell(verts, faces)
    for f, color in zip(shell.bm.faces, colors):
        f[shell.layer] = SWATCH[color]
    return shell


p.add(skin())

# braces from bottom left to top right, with their ends buried in the frame. They lie on
# the planks and bridge the grooves.
REACH, WIDE, TOP = 1.62, 0.29, 1.39
d = math.sqrt(0.5)
for face in FACES:
    p.add(loft([[turn(face, (t - n) * d, (t + n) * d, w) for n, w in
                 ((-WIDE, FLOOR - 0.01), (WIDE, FLOOR - 0.01), (WIDE - 0.06, TOP), (-WIDE + 0.06, TOP))]
                for t in (-REACH, REACH)], FRAME))

p.finish()

"""Classic red telephone box, open at the front. The hollow collider sets the inside:
floor at Z = -3, ceiling at Z = +3, walls within the outer 0.5 studs of the box."""

from propkit import *

p = Prop("PhoneBooth")

OUT, IN = 1.88, 1.5  # outer and inner faces of the corner posts
SILL, HEAD, ROWS = -1.95, 2.72, 5  # window zone
MULLION = 0.78  # x (or y) of the upright bars: wide middle panes, narrow side ones
row = lambda i: SILL + (HEAD - SILL) * i / ROWS


def wrap(z0, z1, outer, inner, color="Red"):
    """A bar that runs around the back and both sides, ending inside the front posts."""
    path = [(1, 1.7), (1, -1), (-1, -1), (-1, 1.7)]
    rings = []
    for sx, y in path:
        o, i = [(sx * d, y if y > 0 else -d) for d in (outer, inner)]
        rings.append([(*o, z0), (*o, z1), (*i, z1), (*i, z0)])
    return loft(rings, color)


# base: black kick plinth under a red floor slab
p.add(box((3.7, 3.7, 0.5), (0, 0, -3.75), "Black"))
p.add(box((4, 4, 0.64), (0, 0, -3.32), "Red").bevel(0.09, where=lambda m, d: m.z > -3.1 or abs(d.z) > 0.9))

# corner posts, chamfered on the outside
c = 0.13
post = prism([(IN, IN), (OUT, IN), (OUT, OUT - c), (OUT - c, OUT), (IN, OUT)], 6.16, "Z", color="Red")
for s in (post, post.mirrored("X")):
    p.add(s, s.mirrored("Y"))

# walls: solid kick panel, window bars, head rail
p.add(wrap(-3.05, SILL + 0.09, 1.80, 1.54))
p.add(wrap(HEAD - 0.09, 3.05, 1.80, 1.54))
for i in range(1, ROWS):
    p.add(wrap(row(i) - 0.09, row(i) + 0.09, 1.77, 1.57))
for s in (MULLION, -MULLION):
    size = HEAD - SILL + 0.1
    p.add(box((0.2, 0.28, size), (s, -1.67, (SILL + HEAD) / 2), "Red"))
    for x in (1.67, -1.67):
        p.add(box((0.28, 0.2, size), (x, s, (SILL + HEAD) / 2), "Red"))

# raised plates on the kick panel
for turn in (90, 180, 270):
    plate = box((2.3, 0.2, 0.6), (0, 1.78, -2.5), "Red").bevel(0.07, where=lambda m, d: m.y > 1.85)
    p.add(plate.rotate("Z", turn))

# sign band: a red block with a white sign on every side
p.add(box((3.8, 3.8, 0.55), (0, 0, 3.275), "Red"))
p.add(box((3.0, 3.94, 0.38), (0, 0, 3.27), "White"), box((3.94, 3.0, 0.37), (0, 0, 3.27), "White"))

# roof: a shallow vault whose edges arch over each sign
N, EDGE = 6, 3.5
verts, faces = [], []
g = [-2 + 4 * i / N for i in range(N + 1)]
for y in g:
    for x in g:
        verts.append((x, y, 3.56 + 0.22 * (1 - (x / 2) ** 2) + 0.22 * (1 - (y / 2) ** 2)))
at = lambda i, j: j * (N + 1) + i
for j in range(N):
    for i in range(N):
        faces.append((at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)))
rim = [at(i, 0) for i in range(N)] + [at(N, j) for j in range(N)] + [at(i, N) for i in range(N, 0, -1)] + [at(0, j) for j in range(N, 0, -1)]
low = len(verts)
verts += [(verts[k][0], verts[k][1], EDGE) for k in rim]
n = len(rim)
faces += [(rim[k], rim[(k + 1) % n], low + (k + 1) % n, low + k) for k in range(n)]
faces.append(tuple(range(low, low + n)))
p.add(Shell(verts, faces, "Red"))

# phone, on a board that fills two middle panes of the back wall, White inside only
board = box((2 * MULLION + 0.1, 0.16, row(4) - row(2)), (0, -1.5, (row(2) + row(4)) / 2), "White")
p.add(board.paint("Red", lambda m, n: n.y < -0.5))
FACE = -1.42


def body(y, i=0.0):
    x0, x1, z0, z1 = -0.7 + i, 0.2 - i, 0.42 + i, 1.68 - i
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


p.add(loft([body(FACE - 0.04), body(FACE + 0.38), body(FACE + 0.46, 0.08)], "Black"))
dial = lathe([(0.3, 0.4), (0.3, 0.52), (0.13, 0.52), (0, 0.52)], 8, "Y", ["White", "White", "Black", "White"], phase=0.5)
p.add(dial.move(-0.25, FACE, 1.2))
p.add(box((0.5, 0.12, 0.14), (-0.25, FACE + 0.46, 0.67), "White"))

# handset on its cradle, and the cord looping back to the phone
p.add(box((0.2, 0.2, 1.0), (0.5, FACE + 0.4, 1.12), "Black"))
for z in (0.68, 1.5):
    p.add(cylinder(0.21, 0.42, "Y", 6, (0.5, FACE + 0.3, z), "Black"))
p.add(box((0.4, 0.2, 0.2), (0.3, FACE + 0.2, 1.1), "Black"))
cord = [(0.5, 0.6), (0.5, 0.24), (0.3, 0.05), (-0.05, 0.05), (-0.25, 0.24), (-0.25, 0.5)]
p.add(tube([(x, FACE + 0.26, z) for x, z in cord], 0.085, 4, color="Black"))

p.finish()

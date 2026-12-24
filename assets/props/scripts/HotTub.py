"""Hot tub: a white molded shell dropped into a tan paneled skirt. The hollow collider sets
the inside: floor at Z = 0, walls 0.5 thick up to a level rim at Z = +1.5. The seats stay
low because players stand on the collider's flat floor, not on them.
"""

from mathutils.geometry import tessellate_polygon

from propkit import *

p = Prop("HotTub")

SEAT = 0.4
SKIRT = 3.76  # half-width of the skirt; the rim overhangs it out to 4
RECESS = 3.4  # the front skirt steps back to here, to make room for the steps


def ring(h, z, r):
    """A rounded square, half-width h, four points to a corner."""
    pts = []
    for q in range(4):
        for i in range(4):
            t = math.radians(90 * q + 30 * i)
            cx, cy = [(1, 1), (-1, 1), (-1, -1), (1, -1)][q]
            pts.append((cx * (h - r) + r * math.cos(t), cy * (h - r) + r * math.sin(t), z))
    return pts


def well(r, z):
    """The round footwell, on the same 16 points."""
    return [(r * math.cos(t), r * math.sin(t), z) for t in (2 * math.pi * (i + 0.5) / 16 for i in range(16))]


# Skirt outline: a V groove between panels, stepped back at the front.
def side(grooves):
    """Points along a side at y = SKIRT, from +X to -X, then round the corner."""
    pts = [(SKIRT - 0.95, SKIRT)]
    for x in grooves:
        pts += [(x + 0.15, SKIRT), (x, SKIRT - 0.24), (x - 0.15, SKIRT)]
    return pts + [(0.95 - SKIRT, SKIRT), (0.28 - SKIRT, SKIRT - 0.28)]


front = side([])
outline = front[:1] + [(1.75, SKIRT), (1.75, RECESS), (-1.75, RECESS), (-1.75, SKIRT)] + front[1:]
for quarter in (1, 2, 3):
    a = math.radians(90 * quarter)
    outline += [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in side([1.8, 0, -1.8])]

# Body, one piece: up the skirt, in under the lip, out and over the rim, down to the floor.
rings = [
    ring(3.32, 0.95, 0.7),
    ring(3.94, 0.95, 1.05),
    ring(4.00, 1.24, 1.1),
    ring(3.82, 1.50, 1.0),
    ring(3.50, 1.50, 0.85),
    ring(3.30, 1.28, 0.75),
    ring(3.18, SEAT, 0.7),
    well(2.45, SEAT - 0.02),
    well(2.25, 0),
]
low, high = ([(x, y, z) for x, y in outline] for z in (-1.33, 1.02))
n = len(outline)
verts = low + high + [v for r in rings for v in r]
faces = [tuple(range(n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
faces += [tuple(n + i for i in t) for t in tessellate_polygon([[Vector((x, y, 0)) for x, y, _ in r] for r in (high, rings[0])])]
skirt_faces = len(faces)
for k in range(len(rings) - 1):
    at = 2 * n + 16 * k
    faces += [(at + i, at + (i + 1) % 16, at + 16 + (i + 1) % 16, at + 16 + i) for i in range(16)]
faces.append(tuple(range(len(verts) - 16, len(verts))))
body = p.add(Shell(verts, faces, "White"))
for i, f in enumerate(body.bm.faces):
    if i < skirt_faces:
        f[body.layer] = SWATCH["Tan"]
body.paint("Sky", lambda c, n: n.z > 0.9 and abs(c.z) < 0.1)

# Skids underneath.
for x in (-2.5, 2.5):
    p.add(box((0.9, 6.7, 0.3), (x, 0, -1.35), "White"))

# Steps, tucked into the recess.
p.add(prism([(3.2, -1.5), (3.9, -1.5), (3.9, -0.8), (3.62, -0.8), (3.62, 0.0), (3.2, 0.0)], 2.9, "X", color="Tan"))
for y, z in ((4.0, -0.7), (3.72, 0.1)):
    p.add(box((3.2, y - 3.26, 0.24), (0, (y + 3.26) / 2, z - 0.12), "White"))

# Armrests between the four corner seats, and jets in the seat backs.
for k in range(4):
    arm = loft([[(x * w, y, z) for x, z in ((-1.35, -0.1), (1.35, -0.1), (0.95, top - 0.12), (0, top), (-0.95, top - 0.12))]
                for y, w, top in ((3.3, 0.38, 0.92), (2.12, 0.32, 0.64))], "White")
    p.add(arm.rotate("Z", 90 * k))
    for x in (-1.5, 1.5):
        jet = lathe([(0.36, -0.12), (0.29, 0.12)], 7, "Y", "Sky", phase=0.25).scale(y=-1)
        p.add(jet.rotate("X", -8).move(x, 3.18, 0.87).rotate("Z", 90 * k))

p.finish(smooth_angle=48)

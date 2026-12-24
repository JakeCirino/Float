from propkit import *
from mathutils.geometry import tessellate_polygon

V = os.environ.get("V", "A")
L, W = 6, 0.1  # half length, half web thickness
EDGE, ROOT = 0.31, 0.25  # underside of the flange at its edge and at the web


def beam(holes, r, sides, phase):
    """An I profile along X with bolt holes right through the web. One closed shell."""
    half = [(-0.5, -0.5), (0.5, -0.5), (0.5, -EDGE), (W, -ROOT)]
    outline = half + [(W, ROOT), (0.5, EDGE), (0.5, 0.5), (-0.5, 0.5), (-0.5, EDGE), (-W, ROOT), (-W, -ROOT), (-0.5, -EDGE)]
    n = len(outline)
    verts = [(x, y, z) for x in (-L, L) for y, z in outline]
    # Caps as quads: bottom flange, web, top flange.
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n) if i not in (3, 9)]
    for o in (0, n):
        faces += [tuple(o + i for i in q) for q in ((0, 1, 2, 11), (11, 2, 3, 10), (10, 3, 4, 9), (9, 4, 5, 8), (8, 5, 6, 7))]
    rings = []
    for x in holes:
        ring = []
        for y in (-W, W):
            ring.append(list(range(len(verts), len(verts) + sides)))
            for i in range(sides):
                a = 2 * math.pi * (i + phase) / sides
                verts.append((x + r * math.cos(a), y, r * math.sin(a)))
        a, b = ring
        faces += [(a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]) for i in range(sides)]
        rings.append(ring)
    for side, corners in ((1, (3, 3 + n, 4 + n, 4)), (0, (10, 10 + n, 9 + n, 9))):
        loops = [list(corners)] + [ring[side] for ring in rings]
        flat = [i for loop in loops for i in loop]
        tris = tessellate_polygon([[Vector((verts[i][0], verts[i][2], 0)) for i in loop] for loop in loops])
        faces += [tuple(flat[i] for i in t) for t in tris]
    return Shell(verts, faces, "Rust")


p = Prop("SteelIBeam")
cfg = {
    "A": ((-5.4, -4.7, 4.7, 5.4), 0.2, 4, 0.5, (0,)),
    "B": ((-5.2, 5.2), 0.17, 8, 0.5, (0,)),
    "C": ((-5.2, 5.2), 0.18, 6, 0, (-2, 2)),
}[V]
p.add(beam(*cfg[:4]))
for x in cfg[4]:
    p.add(box((0.16, 0.84, 0.6), (x, 0, 0), "Rust"))
p.finish()

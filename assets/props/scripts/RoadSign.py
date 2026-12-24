"""Diamond warning sign ripped off the road, with its brackets and a stub of post.

The border and arrow are faces of the plate, so the markings are flush like real paint.
"""

from propkit import *

p = Prop("RoadSign")

FACE, BACK = 0.44, 0.22  # y of the sign's front and back; the bolts reach 0.5
SIDE = 2.12  # |x| + |z| along the straight edges; the corners are rounded back to 2
SOFT = 0.26  # half the width of a rounded corner

# ---- plate: a diamond with three points per corner, around the outline
corner = [(-SOFT, SIDE - SOFT), (0, 2.0), (SOFT, SIDE - SOFT)]
outline = []
for k in range(4):
    c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]
    outline += [(x * c + z * s, -x * s + z * c) for x, z in corner]
plate = p.add(Shell(
    [(x, y, z) for y in (BACK, FACE) for x, z in outline],
    [range(12), range(12, 24)] + [(i, (i + 1) % 12, 12 + (i + 1) % 12, 12 + i) for i in range(12)],
    "Yellow",
))
plate.paint("Steel", lambda c, n: n.y < -0.9)
front = lambda c, n: n.y > 0.9 and abs(c.x) < 0.01 and abs(c.z) < 0.01  # the middle face
plate.inset(0.13, 0, front)  # yellow margin, sloped back below so it doubles as the bevel
for v in plate.bm.verts:
    if v.co.y > FACE - 1e-6 and any(abs(v.co.x - x) + abs(v.co.z - z) < 1e-4 for x, z in outline):
        v.co.y = FACE - 0.07
plate._tidy()
plate.inset(0.2, 0, front)  # border
plate.paint("Black", lambda c, n: n.y > 0.99 and not front(c, n))

# ---- arrow, as (right, up) for someone reading the sign. Right for them is -X.
W, R = 0.22, 0.46  # half the shaft's width, bend radius
SX, SZ, HZ = -0.46, -0.8, 0.3  # shaft x, its foot, and the height of the head's axis
HEAD, TIP, SPAN = 0.28, 0.98, 0.52
bend = [math.radians(a) for a in (180, 150, 120, 90)]
arc = lambda r: [(SX + R + r * math.cos(a), HZ - R + r * math.sin(a)) for a in bend]
arrow = (
    [(SX - W, SZ)] + arc(R + W) + [(HEAD, HZ + W), (HEAD, HZ + SPAN), (TIP, HZ), (HEAD, HZ - SPAN), (HEAD, HZ - W)]
    + arc(R - W)[::-1] + [(SX + W, SZ)]
)


def mark(shell, points, color):
    """Cut a flat outline into the middle face and paint what is inside it."""
    bm = shell.bm
    face = next(f for f in bm.faces if front(f.calc_center_median(), f.normal))
    edges = list(face.edges)
    bm.faces.remove(face)
    vs = [bm.verts.new((-u, FACE, w)) for u, w in points]
    loop = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:] + vs[:1])]
    around = bmesh.ops.triangle_fill(bm, edges=edges + loop, use_beauty=True, normal=(0, 1, 0))
    for f in around["geom"]:
        if isinstance(f, bmesh.types.BMFace):
            f[shell.layer] = SWATCH["Yellow"]
    bm.faces.new(vs)[shell.layer] = SWATCH[color]
    shell._tidy()


mark(plate, arrow, "Black")

# ---- bolts through the face, above and below the arrow
BZ = 1.12
for z in (BZ, -BZ):
    p.add(cylinder(0.13, 0.12, "Y", 6, (0, 0.44, z), "Steel"))

# ---- back: a sawn-off stub of square post, held to two bars by a strap at each.
# Black against the Steel plate so it reads from afar. The stub stops well inside the
# diamond, so its ends stay within the outline from most angles.
POST, STUB = 0.27, 1.1
post = p.add(box((2 * POST, 0.62, 2 * STUB), (0, -0.07, 0), "Black"))
post.inset(0.1, 0, lambda c, n: abs(n.z) > 0.9)
post.paint("Steel", lambda c, n: abs(n.z) > 0.9 and abs(c.x) + abs(c.y + 0.07) > 0.05)  # bare cut rim
strap = [(-0.5, 0.05), (-0.4, -0.5), (0.4, -0.5), (0.5, 0.05)]  # (x, y), wider at its foot
for z in (0.62, -0.62):
    p.add(box((1.9, 0.24, 0.46), (0, 0.13, z), "Black"))
    p.add(prism(strap, 0.28, "Z", (0, 0, z), "Steel"))

p.finish(smooth_angle=20)  # keeps the sloped margin crisp against the flat face

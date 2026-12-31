"""The beach bar's roof: two hipped tiers of straw, laid in thick ragged courses, on four posts.

The straw is a set of skirts. Each one is a ring of long wisps that hangs from a line hidden under
the skirt above, and ends in a jagged, thick edge. Under them lies a closed ceiling with rafters."""

from barkit import *

m = MapMesh("ThatchRoof")
rng = random.Random(11)
STRANDS = 3  # wisps of straw to each point of the hidden line


def skirt(wisps, top, low, inner, colors, ragged=0.2, puff=0.13, droop=0.0, cut=("StrawDark", "StrawDark", "StrawMid")):
    """One course. `top`, `low` and `inner` are rounded rectangles (half x, half y, radius, z): the
    hidden line it hangs from, its lower edge, and the back of that edge. Wisps are long thin
    faces of different lengths, up to `ragged` of the course apart. `colors` and `cut`, for
    the cut ends seen from below, are picked from at random."""
    groups = wisps // STRANDS
    count = groups * STRANDS
    us = [(i + rng.uniform(-0.3, 0.3)) / count for i in range(count)]
    verts, faces, paint = [], [], []

    def at(rect, u, out=0.0):
        p, n = round_rect(*rect[:3], u)
        return p + n * out + Vector((0, 0, rect[3]))

    def put(p):
        x, y = m.spec["limits"][:2]
        verts.append((min(max(p.x, x[0]), x[1]), min(max(p.y, y[0]), y[1]), max(p.z, 10.03)))
        return len(verts) - 1

    a = [put(at(top, us[g * STRANDS])) for g in range(groups)]
    c = [put(at(inner, us[g * STRANDS])) for g in range(groups)]
    b = []
    for i, u in enumerate(us):
        # Every other wisp is long and lies on top, so the edge is jagged and the face furrowed.
        long = i % 2 == 0
        up = rng.uniform(-0.05, 0.05) if long else rng.uniform(0.4, 1.0) * ragged
        if rng.random() < 0.12:
            up -= 0.09
        p = at(low, u, rng.uniform(0.3, 1) * puff * (1 if long else -1)).lerp(at(top, u), up)
        b.append(put(p + Vector((0, 0, rng.uniform(-0.06, 0.06) - (droop * rng.uniform(0.4, 1) if long else 0)))))

    def face(vs, options):
        faces.append(vs)
        paint.append(rng.choice(options))

    for g in range(groups):
        h = (g + 1) % groups
        for k in range(STRANDS):
            i, j = g * STRANDS + k, (g * STRANDS + k + 1) % count
            # The fan changes its hidden point in the middle wisp.
            if k == STRANDS // 2:
                face((a[g], b[i], b[j], a[h]), colors)
                face((c[g], c[h], b[j], b[i]), cut)
            else:
                e = g if k < STRANDS // 2 else h
                face((a[e], b[i], b[j]), colors)
                face((c[e], b[j], b[i]), cut)
        face((a[g], a[h], c[h], c[g]), ("StrawDark",))
    m.add(painted(verts, faces, paint))


# Each tier is a sloped plane: half sizes and height at its edge, and its slope.
LOWER, UPPER = (14.85, 17.85, 10.7, 0.68), (9.9, 12.9, 15.7, 0.68)


def rect(tier, d, thick=0.0, radius=None):
    """The outline of a tier, `d` in from its edge and `thick` above its plane."""
    hx, hy, z, slope = tier
    hx, hy = hx - d, hy - d
    return hx, hy, min(hx * 0.8, radius or 2.6 - d * 0.12), z + d * slope + thick


MIXED, PALE = ("Straw", "Straw", "StrawMid", "StrawMid", "StrawMid", "StrawDark"), ("Straw", "Straw", "Straw", "StrawMid", "StrawMid", "StrawDark")
for n, tier, hi, lo, depth, back, thick, colors, extra in (
    (231, LOWER, 4.4, 0.0, 0.7, -0.4, 0.5, MIXED, dict(droop=0.2)),
    (189, LOWER, 7.4, 2.7, 0.9, -0.5, 0.65, MIXED, {}),
    (147, UPPER, 5.0, 0.0, 1.9, -1.7, 0.3, PALE, dict(droop=0.3)),
    (111, UPPER, 8.0, 3.2, 0.9, -0.5, 0.65, PALE, {}),
):
    skirt(n, rect(tier, hi), rect(tier, lo, thick), rect(tier, lo + depth, back), colors, **extra)

# Ridge: a last skirt, closed by a fat roll of straw tied down with rope.
skirt(57, (0.4, 3.6, 0.3, 22.1), (3.5, 6.5, 1.6, 20.55), (2.6, 5.6, 1.2, 20.1), PALE)
ROLL = [(0.42, -4.3), (0.6, -3.9), (0.55, -2.0), (0.58, 0), (0.55, 2.0), (0.6, 3.9), (0.42, 4.3)]
m.add(lathe(ROLL, 8, "Y", "Straw", phase=0.5).move(0, 0, 21.98))
for y in (-3.0, 0, 3.0):
    m.add(cylinder(0.66, 0.4, "Y", 8, (0, y, 21.98), "StrawDark", phase=0.5))

# Ceiling: a closed hip roof inside the straw, seen from below. Its rim hides behind the edge.
RISE = 0.55


def ceiling(d, up=0.0):
    """Half sizes and height of the ceiling, `d` in from its rim."""
    return 14.25 - d, 17.25 - d, 10.95 + d * RISE + up


def ring(d, up=0.0):
    hx, hy, z = ceiling(d, up)
    return [(hx, -hy, z), (hx, hy, z), (-hx, hy, z), (-hx, -hy, z)]


roof = m.add(loft([ring(13.6, 0.3), ring(0, 0.3), ring(0), ring(4.6), ring(9.0), ring(13.6)], "StrawDark"))
roof.paint("StrawMid", lambda c, n: n.z < -0.1 and 13.5 < c.z < 16)

# Posts, with rope around the top and a wider foot.
for x in (13.5, -12.5):
    for y in (15, -15):
        m.add(lathe([(0.6, 0), (0.6, 0.35), (0.48, 0.5), (0.44, 5.6), (0.48, 10.7)], 8, "Z", "WoodDark", phase=0.5).move(x, y, 0))
        m.add(cylinder(0.58, 0.5, "Z", 8, (x, y, 9.9), "StrawMid", phase=0.5))

# Beams on the posts, and two ties across.
for x in (13.5, -12.5):
    m.add(box((0.6, 33.6, 0.72), (x, 0, 10.62), "WoodDark"))
for y in (15, -15):
    m.add(box((27.9, 0.6, 0.7), (0.5, y, 10.66), "WoodDark"))
for y in (5, -5):
    m.add(box((26.2, 0.5, 0.56), (0.5, y, 10.66), "WoodWarm"))

# Rafters, just under the ceiling. Those near the corners end at the corner's own rafter.
HX, HY, _ = ceiling(0)
low = lambda d: ceiling(d, -0.12)[2]
for side in (1, -1):
    for y in (-12, -8, -4, 0, 4, 8, 12):
        d = min(HX, HY - abs(y))
        m.add(beam((side * (HX - 0.3), y, low(0.3)), (side * (HX - d), y, low(d)), 0.4 + side * 0.02, 0.42, "WoodWarm"))
    for x in (-8, -4, 0, 4, 8):
        d = HX - abs(x)
        m.add(beam((x, side * (HY - 0.3), low(0.3)), (x, side * (HY - d), low(d)), 0.4 + side * 0.02, 0.42, "WoodWarm"))
    for end in (1, -1):
        m.add(beam((side * (HX - 0.3), end * (HY - 0.3), low(0.3) - 0.05), (0, end * (HY - HX), low(HX) - 0.05), 0.5, 0.5, "WoodDark"))
m.add(box((0.5, 7, 0.6), (0, 0, low(HX) - 0.1), "WoodDark"))
# Battens around, one third and two thirds up.
for d in (4.6, 9.0):
    hx, hy, z = ceiling(d, -0.06)
    for side in (1, -1):
        m.add(beam((side * hx, -hy, z), (side * hx, hy, z), 0.3, 0.24, "WoodLight"))
        m.add(beam((-hx, side * hy, z - 0.03), (hx, side * hy, z - 0.03), 0.3, 0.24, "WoodLight"))

# Two props behind the sign, which stands on the front edge.
for y in (3, -3):
    m.add(beam((13.95, y, 10.9), (13.95, y, 14.0), 0.36, 0.36, "WoodDark", up=(1, 0, 0)))

m.finish(ground=0)

"""Mattress: a bare, tufted mattress with striped ticking.

One closed skin. Rounded rings stacked up the sides form the piping, and the top and
bottom panels are triangulated around the stripes and tufts, which costs no extra
shells. Underneath, the stripes stop short of the edge to save triangles.
"""

from mathutils.geometry import delaunay_2d_cdt

from propkit import *

p = Prop("Mattress")

W, L, R = 2.5, 3.5, 0.62  # half width, half length, corner radius
# (inset, z, color of the band below it): crowned edge, then fat piping. Mirrored below.
PROFILE = [(0.45, 0.5, "Cream"), (0.07, 0.38, "Sky"), (0.0, 0.28, "Sky"), (0.08, 0.17, "Cream")]
STRIPES = [(-1.05, -0.5), (0.5, 1.05)]
TUFT, DIP, SINK = 0.31, 0.07, 0.38  # radius, rim depth, middle depth: the cover slopes in, then puckers
TUFTS = [(-1.55, 1.95), (1.55, 1.95), (0, 0), (-1.55, -1.95), (1.55, -1.95)]


def ring(inset, z):
    """A rounded rectangle, three points to a corner."""
    r = R - inset * 0.55
    pts = []
    for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for a in (0, 45, 90):
            t = math.radians(start + a)
            pts.append((sx * (W - inset - r) + r * math.cos(t), sy * (L - inset - r) + r * math.sin(t), z))
    return pts


def striped_ring(inset, z):
    """The same ring, with extra points where the stripes run off the ends."""
    pts, end = ring(inset, z), L - inset
    xs = sorted(x for s in STRIPES for x in s)
    pts[3:3] = [(x, end, z) for x in reversed(xs)]
    pts[13:13] = [(x, -end, z) for x in xs]
    return pts


def in_stripe(x):
    return any(a < x < b for a, b in STRIPES)


def panel(inset, z, tufts):
    """The flat top or bottom: returns verts, triangles and their colors."""
    outline = [v[:2] for v in striped_ring(inset, z)]
    end = L - inset
    xs = sorted(x for s in STRIPES for x in s)
    pts = list(outline)
    edges = [(i, (i + 1) % len(pts)) for i in range(len(pts))]
    edges += [(outline.index((x, end)), outline.index((x, -end))) for x in xs]
    depth, middles = {}, set()
    for x, y in tufts:
        n = len(pts)
        pts += [(x + TUFT, y), (x, y + TUFT), (x - TUFT, y), (x, y - TUFT), (x, y)]
        edges += [(n + i, n + (i + 1) % 4) for i in range(4)] + [(n + i, n + 4) for i in range(4)]
        middles.add(n + 4)
        depth.update({n + i: DIP for i in range(4)} | {n + 4: SINK})
    verts, _, faces, *_ = delaunay_2d_cdt([Vector(q) for q in pts], edges, [], 0, 1e-5)
    assert len(verts) == len(pts), "the triangulation merged or added points"
    colors = []
    for f in faces:
        x = sum(pts[i][0] for i in f) / 3
        colors.append("Sky" if in_stripe(x) or middles & set(f) else "Cream")
    out = [(x, y, z - depth.get(i, 0)) for i, (x, y) in enumerate(pts)]
    return out, [tuple(f) for f in faces], colors, len(outline)


verts, faces, colors = [], [], []


def band(a, b, color):
    """Skin two loops of vertex indices; loops may differ in length."""
    i = j = 0
    pos = lambda k: Vector(verts[k])
    while i < len(a) or j < len(b):
        a0, b0 = a[i % len(a)], b[j % len(b)]
        a1, b1 = a[(i + 1) % len(a)], b[(j + 1) % len(b)]
        if len(a) == len(b):
            faces.append((a0, a1, b1, b0)); i += 1; j += 1
            mid = (pos(a0) + pos(a1)) / 2
            if len(a) == 20 and abs(mid.y) > L - 0.5 and in_stripe(mid.x):
                colors.append("Sky")  # the stripe carries on over the edge to the piping
                continue
        elif j >= len(b) or (i < len(a) and (pos(a1) - pos(b0)).length <= (pos(b1) - pos(a0)).length):
            faces.append((a0, a1, b0)); i += 1
        else:
            faces.append((a0, b1, b0)); j += 1
        colors.append(color)


def add_panel(inset, z, tufts):
    vs, fs, cs, n = panel(inset, z, tufts)
    start = len(verts)
    verts.extend(vs)
    faces.extend(tuple(start + i for i in f) for f in fs)
    colors.extend(cs)
    return list(range(start, start + n))


def add_ring(inset, z, make=ring):
    start = len(verts)
    verts.extend(make(inset, z))
    return list(range(start, len(verts)))


(crown, rim, *sides) = PROFILE
loops = [(add_panel(*crown[:2], TUFTS), "Cream"), (add_ring(*rim[:2], striped_ring), "Sky")]
loops += [(add_ring(i, z), c) for i, z, c in sides]
loops += [(add_ring(i, -z), "Sky") for i, z, _ in reversed(sides)]
loops += [(add_ring(rim[0], -rim[1]), "Cream"), (add_panel(crown[0], -crown[1], []), None)]
for (a, color), (b, _) in zip(loops, loops[1:]):
    band(a, b, color)

body = Shell(verts, faces)
body.bm.faces.ensure_lookup_table()
for f, color in zip(body.bm.faces, colors):
    f[body.layer] = SWATCH[color]
p.add(body)


def slump(v):
    """Worn in: two opposite corners of the top have gone soft."""
    if v.z > 0.1:
        for sx, sy, drop in ((1, 1, 0.12), (-1, -1, 0.08)):
            v.z -= drop * max(0, 1 - math.hypot(v.x - sx * W, v.y - sy * L) / 2.6)
    return v


body.deform(slump)

p.finish(smooth_angle=52)

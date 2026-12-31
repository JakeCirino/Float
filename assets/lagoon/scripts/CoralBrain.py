"""Brain coral: a low dome with winding grooves cut into it.

The grooves are drawn on a flat disc, where 0.9 is the widest part of the dome, then the disc
is triangulated along them and bent over the dome."""

from mathutils.geometry import delaunay_2d_cdt

from coralkit import *

m = MapMesh("CoralBrain")

WIDTH, DEPTH = 0.055, 0.12
HALF = [  # the other half is the same, turned half way round and jittered
    [(-0.36, -0.08), (-0.54, 0.04), (-0.5, 0.3), (-0.27, 0.5), (0.0, 0.45), (0.22, 0.54), (0.3, 0.3)],
    [(0.52, 0.16), (0.74, 0.2), (0.66, 0.44), (0.46, 0.54), (0.42, 0.76), (0.24, 0.84)],
    [(0.02, 0.86), (-0.04, 0.68), (-0.3, 0.72), (-0.56, 0.62), (-0.74, 0.4)],
]
rnd = random.Random(4)
GROOVES = [[(-0.3, 0.12), (-0.2, 0.27), (0.02, 0.23), (0.0, 0.0), (-0.02, -0.23), (0.18, -0.27), (0.3, -0.1)]] + HALF
GROOVES += [[(-x + rnd.uniform(-0.03, 0.03), -y + rnd.uniform(-0.03, 0.03)) for x, y in g] for g in HALF]


def rounded(g):
    """Cut the sharp corners, and make the ends blunt."""
    pts = [Vector(p) for p in g]
    out = [pts[0] + (pts[0] - pts[1]).normalized() * 0.05, pts[0]]
    for a, p, b in zip(pts, pts[1:], pts[2:]):
        if (p - a).angle(b - p) > math.radians(74):
            out += [p.lerp(a, 0.3), p.lerp(b, 0.3)]
        else:
            out.append(p)
    out += [pts[-1], pts[-1] + (pts[-1] - pts[-2]).normalized() * 0.05]
    return [p * min(1, 0.92 / max(0.1, p.length)) for p in out]  # inside the rim


flat, edges, bottom = [], [], set()  # the disc's points, lines to keep, points sunk in a groove
RIM = 16
for i in range(RIM):
    a = 2 * math.pi * i / RIM
    flat.append(Vector((math.cos(a), math.sin(a))))
    edges.append((i, (i + 1) % RIM))
for g in GROOVES:
    pts = rounded(g)
    rows = []
    for i, p in enumerate(pts):
        if i in (0, len(pts) - 1):
            flat.append(p)
            rows.append([len(flat) - 1] * 3)
            continue
        a, b = (p - pts[i - 1]).normalized(), (pts[i + 1] - p).normalized()
        t = (a + b).normalized()
        n = Vector((-t.y, t.x)) * WIDTH / max(0.75, t.dot(a))
        bottom.add(len(flat))
        rows.append([len(flat), len(flat) + 1, len(flat) + 2])
        flat += [q * min(1, 0.96 / q.length) if q.length > 0.9 else q for q in (p, p + n, p - n)]
    for r, s in zip(rows, rows[1:]):
        edges += [(r[k], s[k]) for k in range(3)]

co, _, tris, orig, _, _ = delaunay_2d_cdt(flat, edges, [], 0, 1e-5)
assert len(co) == len(flat), f"grooves cross, near {[tuple(round(x, 2) for x in p) for p, o in zip(co, orig) if not o]}"
sunk = {i for i, o in enumerate(orig) if o[0] in bottom}
rim = [next(i for i, o in enumerate(orig) if o[0] == k) for k in range(RIM)]

verts = []
for i, p in enumerate(co):
    phi, a = p.length * math.radians(100), math.atan2(p.y, p.x)
    bump = 1 + 0.035 * math.sin(2 * a + 0.6) + 0.02 * math.sin(3 * a)
    n = Vector((math.sin(phi) * math.cos(a), math.sin(phi) * math.sin(a), math.cos(phi)))
    v = Vector((n.x * 1.25 * bump, n.y * 1.25 * bump, n.z * 0.79))
    verts.append(v - n * DEPTH if i in sunk else v)
low = len(verts)
verts += [Vector((verts[i].x * 0.8, verts[i].y * 0.8, -0.7)) for i in rim]
faces = [tuple(t) for t in tris]
faces += [(rim[k], rim[(k + 1) % RIM], low + (k + 1) % RIM, low + k) for k in range(RIM)]
faces.append(tuple(range(low, low + RIM)))
s = Shell(verts, faces, "TintWhite")
for f, vs in zip(list(s.bm.faces), faces):
    if any(v in sunk for v in vs):
        f[s.layer] = propkit.SWATCH["TintDark"]
    elif any(v >= low for v in vs):
        f[s.layer] = propkit.SWATCH["TintMid"]
m.add(s)

m.finish(smooth_angle=30, tint=TINTS["orange"], ground=0)

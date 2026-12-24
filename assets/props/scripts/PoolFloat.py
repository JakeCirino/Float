"""Inflatable pool lounge: a fat rounded-square tube round a puffy panel to stand on,
with a cup holder sunk into each front corner. It is all one skin, so the cups are real holes."""

from propkit import *

STEPS = 3  # segments round each corner
N = 4 * (STEPS + 1)
TOP = 0.43  # top of the tube; the cup lips rise past it to fill the size box

p = Prop("PoolFloat")


def outline(half, radius):
    """Rounded square, counterclockwise from the +X side of the front right corner."""
    pts = []
    for corner in range(4):
        for i in range(STEPS + 1):
            t = math.radians(90 * (corner + i / STEPS))
            cx, cy = [(1, 1), (-1, 1), (-1, -1), (1, -1)][corner]
            k = half - radius
            pts.append((cx * k + radius * math.cos(t), cy * k + radius * math.sin(t)))
    return pts


outer, inner = outline(2.0, 1.0), outline(1.02, 0.50)

# Tube section from the panel underneath, round the outside, to the panel on top:
# (0 at the inner edge to 1 at the outer edge, z, color of the band that follows).
section = [
    (0.02, -0.22, "Pink"),
    (0.24, -0.50, "Pink"),
    (0.72, -0.50, "Pink"),
    (1.00, -0.18, "White"),
    (1.00, 0.12, "Pink"),
    (0.84, TOP, "Pink"),
    (0.16, TOP, "Pink"),
    (0.00, 0.06, None),
]
verts, faces, colors = [], [], []
for f, z, _ in section:
    verts += [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, z) for a, b in zip(inner, outer)]


def face(color, *ids):
    faces.append(ids)
    colors.append(color)


def cup(first):
    """Replace the flat top of the corner whose outline starts at `first`."""
    lo, hi = 5 * N, 6 * N  # outer and inner edge of the flat top
    rim = [lo + first + i for i in range(STEPS + 1)] + [hi + first + i for i in range(STEPS, -1, -1)]
    n = len(rim)
    x, y, _ = sum((Vector(verts[i]) for i in rim), Vector()) / n * 1.06  # nudged outward, where the flat top is wider
    start = math.atan2(y, x) - 3 * math.pi / n  # symmetric about the corner's diagonal
    last = rim
    for r, z, color in [(0.38, TOP, "Pink"), (0.30, 0.50, "White"), (0.25, -0.15, "Pink")]:
        ring = list(range(len(verts), len(verts) + n))
        for i in range(n):
            t = start + 2 * math.pi * i / n
            verts.append((x + r * math.cos(t), y + r * math.sin(t), z))
        for i in range(n):
            j = (i + 1) % n
            face(color, last[i], last[j], ring[j], ring[i])
        last = ring
    face("Pink", *last)


for k, (_, _, color) in enumerate(section[:-1]):
    for i in range(N):
        if k == 5 and i % (STEPS + 1) < STEPS and i < 2 * (STEPS + 1):
            continue  # cup holders go here
        j = (i + 1) % N
        face(color, k * N + i, k * N + j, (k + 1) * N + j, (k + 1) * N + i)
cup(0)
cup(STEPS + 1)

# Panel, sunk below the tube on both faces: flat underneath, puffed up like a cushion on top.
face("White", *range(N))
verts.append((0, 0, 0.32))
for i in range(N):
    face("White", 7 * N + i, 7 * N + (i + 1) % N, len(verts) - 1)

skin = Shell(verts, faces)
for f, color in zip(skin.bm.faces, colors):
    f[skin.layer] = SWATCH[color]
p.add(skin)

p.finish(smooth_angle=75)

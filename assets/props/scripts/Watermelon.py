"""Whole watermelon. The zigzag stripes are the body's own edges, painted per face."""
from propkit import *

p = Prop("Watermelon")

TOP = 0.84  # top of the body; the stem fills the rest of the 2-stud height
STRIPES = 6
RINGS = 8  # bands from pole to pole

# Edge lines of one repeat, in degrees: a Lime stripe, then two Green columns.
REPEAT = 360 / STRIPES
LINES = (-11, 11, 30)
# How far each ring, bottom to top, pushes a stripe sideways and widens it. Both edges
# move together, so a stripe zigzags like lightning instead of forming diamonds.
SWING = (3, -7, 8, -8, 8, -7, 3)
WIDEN = (2, -1, 3, -2, 2, -1, 2)
VARY = (1.0, 0.75, 1.2)  # swing of neighboring stripes; opposite sides match, to stay centered

mid, half = (TOP - 1) / 2, (TOP + 1) / 2
rings = [[(0, 0, -1)]]
for i in range(1, RINGS):
    polar = math.pi * i / RINGS
    ring = []
    for s in range(STRIPES):
        swing, widen = SWING[i - 1] * VARY[s % 3], WIDEN[i - 1]
        for angle, push in zip(LINES, (swing - widen, swing + widen, swing / 2)):
            a = math.radians(s * REPEAT + angle + push)
            ring.append((math.sin(polar) * math.cos(a), math.sin(polar) * math.sin(a), mid - half * math.cos(polar)))
    rings.append(ring)
rings.append([(0, 0, TOP)])

body = loft(rings, "Green")
columns = len(LINES) * STRIPES
for i, f in enumerate(body.bm.faces):
    if i % columns % len(LINES) == 0:
        f[body.layer] = SWATCH["Lime"]
# The zigzag twists the quads. Split each along its shorter diagonal, which on a ball is
# the one that bulges out, so the outline has no dents.
bmesh.ops.triangulate(body.bm, faces=[f for f in body.bm.faces if len(f.verts) == 4], quad_method="SHORT_EDGE")
# The outline has no vertex exactly on every axis, so stretch it the last bit to 2 wide.
wide = [max(abs(v.co[k]) for v in body.bm.verts) for k in (0, 1)]
p.add(body.scale(1 / wide[0], 1 / wide[1], 1))

# Stubby stem: tapered, bent to one side and cut flat at the top.
stem = [(0.17, 0, 0, TOP - 0.08), (0.11, 0.01, 0, TOP + 0.04), (0.10, 0.09, 0.05, 1.0)]
p.add(loft([
    [(x + r * math.cos(t), y + r * math.sin(t), z) for t in (math.tau * k / 6 for k in range(6))]
    for r, x, y, z in stem
], "Lime"))

p.finish(smooth_angle=50)

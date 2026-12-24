"""Bunker blast door: a steel slab in a heavy frame, hazard-striped lintel and sill,
two locking bars driven by a central wheel, and a big X brace on the back.

Depth is the tight axis: wheel 0.5, collars 0.44, bars 0.36, beams 0.28, jambs 0.25,
slab 0.06; then slab back -0.16, brace -0.37, jambs -0.39, beams -0.42, hub -0.5.
"""
from propkit import *

p = Prop("BlastDoor")

SLAB, FRAME = (-0.16, 0.06), (-0.42, 0.28)  # y, back and front
INNER = 2.8  # half-height of the opening; stripes run from here to 4
BAR_Z = 2.2
STRIPES = 7  # odd, so both ends are Yellow


def slabbox(x0, x1, y0, y1, z0, z1, color):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), color)


def striped_beam():
    """The lintel. Its front, front chamfer and back are split along slanted lines and
    painted; the other sides are single faces that share those edges."""
    y0, y1 = FRAME
    c = 0.16
    rails = [(y1, INNER), (y1, 4 - c), (y1 - c, 4), (y0, 4), (y0, INNER)]  # (y, z)
    w = 8 / STRIPES
    verts, n = [], STRIPES + 1
    for y, z in rails:
        for i in range(n):
            x = -4 + w * i
            if 0 < i < STRIPES:
                x += 0.62 * (z - (INNER + 4) / 2)  # lean
            verts.append((x, y, z))
    at = lambda r, i: r * n + i
    faces, colors = [], []
    for r in (0, 1, 3):
        for i in range(STRIPES):
            faces.append((at(r, i), at(r, i + 1), at(r + 1, i + 1), at(r + 1, i)))
            colors.append("Black" if i % 2 else "Yellow")
    for r, s in ((2, 3), (4, 0)):
        faces.append([at(r, i) for i in range(n)] + [at(s, i) for i in reversed(range(n))])
        colors.append("Steel")
    for i in (0, STRIPES):
        faces.append([at(r, i) for r in range(5)])
        colors.append("Yellow")
    shell = Shell(verts, faces)
    for f, color in zip(shell.bm.faces, colors):
        f[shell.layer] = SWATCH[color]
    return shell


# slab and frame
p.add(slabbox(-3.2, 3.2, *SLAB, -2.9, 2.9, "Steel"))
lintel = p.add(striped_beam())
p.add(lintel.copy().rotate("Y", 180))
for s in (-1, 1):
    p.add(slabbox(2.95, 3.92, -0.39, 0.25, -2.85, 2.85, "Steel")
          .bevel(0.12, where=lambda m, d: abs(d.z) > 0.9 and m.y > 0).scale(x=s))

# locking bars through black collars on the jambs, joined to the wheel by a drive rod
for s in (-1, 1):
    p.add(box((8, 0.40, 0.62), (0, 0.16, s * BAR_Z), "Steel").bevel(0.1, where=lambda m, d: abs(d.x) > 0.9 and m.y > 0.2))
    for t in (-1, 1):
        p.add(loft([[(t * 3.37 + a * (0.34 - i), y, s * BAR_Z + b * (0.5 - i)) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
                    for y, i in ((0.0, 0), (0.44, 0.08))], "Black"))
p.add(slabbox(-0.3, 0.3, 0, 0.22, -BAR_Z, BAR_Z, "Steel"))

# wheel
R = 1.78
p.add(lathe([(1.12, -0.03), (1.0, 0.24)], 12, "Y", "Black", phase=0.5))
p.add(lathe([(R - 0.06, 0.28), (R, 0.42), (R - 0.12, 0.5), (R - 0.3, 0.5), (R - 0.4, 0.3)], 16, "Y", "Yellow", closed=True, phase=0.5))
for k in range(5):
    p.add(slabbox(-0.16, 0.16, 0.29, 0.45, 0.25, R - 0.2, "Yellow").rotate("Y", 72 * k + 36))
p.add(lathe([(0.56, 0.1), (0.44, 0.49)], 8, "Y", "Steel", phase=0.5))

# back: an X brace into the corners of the frame, under a hub plate
REACH = math.hypot(3.05, 2.86)
for lean, y, root in ((-1, -0.37, -0.1), (1, -0.34, -0.08)):
    p.add(loft([[(x, yy, sz * REACH) for x, yy in ((-0.42, root), (0.42, root), (0.32, y), (-0.32, y))] for sz in (-1, 1)], "Black")
          .rotate("Y", lean * math.degrees(math.atan2(3.05, 2.86))))
p.add(lathe([(0.95, -0.46), (1.1, -0.05)], 8, "Y", "Steel", phase=0.5))
p.add(lathe([(0.42, -0.5), (0.54, -0.3)], 8, "Y", "Yellow", phase=0.5))

p.finish()

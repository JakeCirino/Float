"""Office desk: a thick overhanging top on a drawer pedestal and an end panel.

Only two swatches, so the drawers read by shape: fat pillowed fronts standing proud of a
sunken face frame, each with a chunky Steel bar. The knee hole is open under the back panel.
"""

from propkit import *

p = Prop("Desk")

UNDER = 1.08  # underside of the top
FLOOR = -1.28  # bottom of the woodwork, on Steel plinths
SIDE = 2.74  # outer faces of the pedestal and end panel
PED, FRONT, BACK = 0.56, 1.03, -1.24


def block(x0, x1, y0, y1, z0, z1, color="Brown"):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), color)


def panel(shell, axis, sign, border=0.24):
    """Sink a crisp panel into one side: a flat border, then a narrow steep step."""
    side = lambda c, n: n[axis] * sign > 0.9
    shell.inset(border, 0, side)
    middle = max((f for f in shell.bm.faces if side(None, f.normal)), key=lambda f: f.calc_area())
    at = middle.calc_center_median()
    return shell.inset(0.07, -0.14, lambda c, n: side(c, n) and (c - at).length < 1e-4)


def drawer(z0, z1):
    x0, x1 = PED + 0.15, SIDE - 0.15
    return loft([[(x0 + i, y, z0 + i), (x1 - i, y, z0 + i), (x1 - i, y, z1 - i), (x0 + i, y, z1 - i)]
                 for y, i in ((FRONT - 0.04, 0), (FRONT + 0.14, 0), (FRONT + 0.24, 0.09))], "Brown")


def handle(z):
    """A bar on two splayed feet, sunk into the drawer. Swept as quads."""
    c, h, y = (PED + SIDE) / 2, 0.09, FRONT + 0.2
    pairs = [((-0.56, y), (-0.38, y)), ((-0.48, y + 0.25), (-0.34, y + 0.14))]
    pairs += [((-a, b), (-d, e)) for (a, b), (d, e) in reversed(pairs)]
    return loft([[(c + o[0], o[1], z - h), (c + o[0], o[1], z + h), (c + i[0], i[1], z + h), (c + i[0], i[1], z - h)]
                 for o, i in pairs], "Steel")


# top
p.add(block(-3, 3, -1.5, 1.5, UNDER, 1.5).bevel(0.1, where=lambda m, d: m.z > 1.2))

# pedestal, end panel, back panel stopping short of the floor
ped = block(PED, SIDE, BACK, FRONT, FLOOR, UNDER + 0.05)
p.add(panel(panel(ped, 1, -1), 0, 1))
end = block(-SIDE, -SIDE + 0.36, BACK, FRONT + 0.12, FLOOR, UNDER + 0.05)
p.add(panel(end, 0, -1))
p.add(panel(block(-SIDE + 0.3, PED + 0.05, BACK + 0.12, BACK + 0.42, -0.72, UNDER + 0.04), 1, -1))

# plinths
p.add(block(PED + 0.12, SIDE - 0.12, BACK + 0.12, FRONT - 0.1, -1.5, FLOOR + 0.05, "Steel"))
p.add(block(-SIDE + 0.07, -SIDE + 0.29, BACK + 0.12, FRONT, -1.5, FLOOR + 0.05, "Steel"))

# drawers
for z0, z1 in ((0.38, 0.96), (-0.37, 0.21), (-1.16, -0.54)):
    p.add(drawer(z0, z1), handle((z0 + z1) / 2 + 0.08))

p.finish()

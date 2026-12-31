"""The funnel: orange with a white band and a black cap, leaning back 5 degrees from its foot
in the roof of the bridge."""

from shipkit import *

m = MapMesh("ShipFunnel")
FOOT = 17.75
AXIS = S(0, 18, -43.2)


def lean(shell, flat=False):
    shell.rotate("X", -5, AXIS)
    if flat:  # the foot is cut level
        shell.deform(lambda c: Vector((c.x, c.y, FOOT)) if c.z < 18.2 else c)
    return m.add(shell)


def ring(k, y, grow=0.0):
    """An oval, longer along the ship and with a sharper back."""
    pts = [(0, 2.6), (1.35, 2.3), (2.45, 1.25), (2.75, -0.2), (2.3, -1.6), (1.15, -2.5)]
    pts += [(0, -2.75)] + [(-x, z) for x, z in pts[:0:-1]]
    f = lambda v, r: v * k + math.copysign(grow, v) * (abs(v) / r if r else 0)
    return [S(f(x, 2.75), y, -43.2 + f(z, 2.75)) for x, z in pts]


def tier(rows, color):
    return loft([ring(*row) for row in rows], color)


lean(tier([(1.0, 17.6), (0.96, 28.6)], "FunnelOrange"), flat=True)
lean(tier([(1.05, 23.6), (1.04, 26.2)], "ShipWhite"))
lean(tier([(1.0, 28.3), (1.06, 28.6), (1.06, 30.2), (0.9, 30.5)], "Black"))
lean(tier([(0.78, 30.4), (0.78, 30.62)], "Ink"))
# Exhaust pipes, the tall one with its end cut at a slant
for x, z, r, top in ((-0.95, -42.6, 0.62, 32.1), (0.95, -42.9, 0.5, 31.7), (0, -44.4, 0.42, 31.4)):
    p = lathe([(r, 29.8), (r, top), (r * 0.72, top), (r * 0.72, top - 0.4)], 8, "Z", ["Black", "Gray", "Ink", "Ink"])
    p.paint("Ink", lambda c, n: abs(n.z) > 0.9 and c.z < top - 0.1)
    p.deform(lambda c: Vector((c.x, c.y, c.z - c.y * 0.3 if c.z > top - 0.5 else c.z)))
    lean(p.move(*S(x, 0, z)))
# Ladder up the lagoon side
for z in (-43.55, -42.75):
    lean(bar((-2.92, 18, z), (-2.88, 28.4, z), 0.14, "ShipWhite"))
for i in range(8):
    lean(bar((-2.9, 19 + i * 1.2, -43.6), (-2.9, 19 + i * 1.2, -42.7), 0.13, "ShipWhite", 3))

m.finish()

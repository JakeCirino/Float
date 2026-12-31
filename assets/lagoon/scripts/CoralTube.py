"""Tube coral: three upright tubes of different heights, flared to a thick lip, dark inside."""

from coralkit import *

m = MapMesh("CoralTube")

#        foot            top              radius
tubes = [((0.3, 0, -0.3), (0.62, 0.03, 2.40), 0.44),
         ((-0.15, -0.3, -0.3), (-0.45, -0.55, 1.6), 0.42),
         ((-0.2, 0.3, -0.3), (-0.42, 0.56, 1.0), 0.40)]
for foot, top, r in tubes:
    a, b = Vector(foot), Vector(top)
    d = (b - a).normalized()
    waist = a.lerp(b, 0.6) + Vector((0, 0, -0.05))
    m.add(limb(
        [a, waist, b - d * 0.24, b, b, b - d * 0.42],
        [r * 0.95, r * 0.82, r * 1.2, r * 1.12, r * 0.78, r * 0.6],
        ["TintLight", "TintLight", "TintWhite", "TintWhite", "TintDark"], 8))
    # The bottom of the hole.
    m.shells[-1].paint("TintDark", lambda c, n: (c - (b - d * 0.42)).length < 0.05)

m.finish(smooth_angle=50, tint=TINTS["magenta"], ground=0)

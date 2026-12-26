"""Spent .45 pistol case: a straight brass tube with a rim and a dark mouth, which points
forward (+Y). The step behind the rim is Black, to read as the extractor groove."""

from gunkit import *

g = Gun("PistolCasing")

RIM, WALL, MOUTH = 0.06, 0.052, 0.041  # radii: rim, case, hole
HALF = 0.11  # half the length

case = g.add(lathe([
    (RIM, -HALF), (RIM, -HALF + 0.028),  # rim
    (WALL, -HALF + 0.04), (WALL, HALF),  # case
    (MOUTH, HALF), (0, HALF - 0.08),  # mouth, sunk so that it reads as hollow
], 8, "Y", "Mustard"))
case.paint("Black", lambda c, n: math.hypot(c.x, c.z) < MOUTH * 0.8 and c.y > 0)
case.paint("Black", lambda c, n: -HALF + 0.028 < c.y < -HALF + 0.04)

g.finish()

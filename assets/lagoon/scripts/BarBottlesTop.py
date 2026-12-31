"""Bar bottles, the top row, on the upper shelf. No labels."""

from barkit import *

m = MapMesh("BarBottlesTop")

# x, z, shape, color, height, radius
for x, z, *shape in (
    (-0.04, -7.42, "jug", "Sky", 1.08, 0.34),
    (0.1, -3.9, "round", "Orange", 1.16, 0.35),
    (-0.2, -1.14, "tall", "Red", 1.42, 0.28),
    (-0.14, 2.28, "square", "Teal", 1.34, 0.29),
    (-0.24, 5.73, "tall", "Brown", 1.5, 0.3),
    (0.16, 9.4, "round", "Pink", 1.02, 0.35),
):
    m.add(*bottle(x, z, 6.42, *shape))

m.finish()

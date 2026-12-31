"""Bar bottles, the lowest row, on the cabinet. No labels."""

from barkit import *

m = MapMesh("BarBottlesLow")

# x, z, shape, color, height, radius
for x, z, *shape in (
    (0.2, -9.2, "square", "Red", 0.95, 0.32),
    (0.11, -6.25, "tall", "Sky", 1.2, 0.27),
    (-0.26, -3.29, "jug", "Brown", 1.05, 0.34),
    (-0.2, 0.25, "tall", "Orange", 1.36, 0.29),
    (0.26, 3.86, "round", "Teal", 1.12, 0.32),
    (-0.02, 7.79, "tall", "Green", 1.4, 0.29),
):
    m.add(*bottle(x, z, 2.8, *shape))

m.finish()

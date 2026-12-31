"""Bar bottles, the middle row, on the lower shelf. No labels."""

from barkit import *

m = MapMesh("BarBottlesMiddle")

# x, z, shape, color, height, radius
for x, z, *shape in (
    (0.02, -8.82, "round", "SunOrange", 1.1, 0.34),
    (0.15, -5.25, "tall", "Pink", 1.42, 0.3),
    (0.22, -2.25, "square", "Green", 1.14, 0.3),
    (-0.16, 1.06, "jug", "SunOrange", 0.98, 0.37),
    (0.2, 5.53, "tall", "Red", 1.2, 0.28),
    (0.2, 9.11, "round", "Sky", 1.25, 0.35),
):
    m.add(*bottle(x, z, 4.52, *shape))

m.finish()

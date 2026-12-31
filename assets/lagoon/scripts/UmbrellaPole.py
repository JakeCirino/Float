"""Beach umbrella without its 4 colored panels, which are UmbrellaCanopy: white panels, pole, ribs."""

from deckkit import *

m = MapMesh("UmbrellaPole")
for k in range(1, RIBS, 2):
    m.add(panel(k, "White", "White", "White"))

m.add(cylinder(0.17, 10.0, "Z", 8, (0, 0, 5.1), "White", phase=0.5))
m.add(lathe([(0.85, 0), (0.85, 0.16), (0.3, 0.34), (0.26, 0.7)], 8, "Z", "Cream", phase=0.5))
m.add(lathe([(0.24, 10.1), (0.2, 10.32), (0, 10.5)], 6, "Z", "Cream"))
# Runner that the ribs would slide on.
m.add(lathe([(0.27, 9.55), (0.27, 9.85)], 8, "Z", "Cream", phase=0.5))

# Ribs under the seams. Their flat tops are inside the cloth, their lower edges show.
for k in range(RIBS):
    side = rib_point(k + RIBS / 4, 0.075, 0)
    rings = []
    for r, z in ((0.1, APEX - 0.03), MID):
        p = rib_point(k, r, z - CLOTH + 0.04)
        rings.append([p - side, p + side, p - Vector((0, 0, 0.17))])
    rings.append([rib_point(k, EDGE[0] - 0.12, EDGE[1] - CLOTH + 0.03)])
    m.add(loft(rings, "Cream"))
m.finish()

"""White leg of the bar stool, with a round foot and a ring for the feet."""

from barkit import *

m = MapMesh("BarStoolLeg")
m.add(lathe([(0.6, 0), (0.56, 0.1), (0.17, 0.2), (0.13, 2.1), (0.34, 2.4)], 10, "Z", ["White", "White", "White", "Cream"]))
m.add(torus(0.4, 0.055, "Z", 10, 4, (0, 0, 0.9), "Cream"))
m.add(box((0.76, 0.08, 0.07), (0, 0, 0.9), "Cream"))
m.add(box((0.08, 0.72, 0.06), (0, 0, 0.9), "Cream"))
m.finish()

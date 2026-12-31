"""A drink in an open coconut, with a straw and a paper umbrella."""

from barkit import *

m = MapMesh("CoconutDrink")

# Shell, white flesh at the rim, and the drink inside.
SHELL = [(0.27, 0), (0.41, 0.15), (0.47, 0.4), (0.44, 0.68), (0.34, 0.7), (0.3, 0.6)]
cup = m.add(lathe(SHELL, 10, "Z", ["Coconut", "Coconut", "TrunkDark", "White", "White", "White"]))
cup.paint("Coconut", lambda c, n: n.z < -0.9)
cup.paint("WoodPale", lambda c, n: n.z > 0.9 and c.z < 0.65)

# Bent straw.
m.add(tube([(0.1, -0.12, 0.5), (0.2, -0.26, 1.12), (0.34, -0.38, 1.24)], 0.04, 4, color="Coral"))

# Paper umbrella, leaning out over the rim.
stick = cylinder(0.025, 0.85, "Z", 3, (0, 0, 0.35), "WoodPale")
shade = lathe([(0, 0.52), (0.36, 0.58), (0, 0.8)], 8, "Z", "Pink")
for i, f in enumerate(shade.bm.faces):
    if i % 2:
        f[shade.layer] = SWATCH["SunOrange"]
for s in (stick, shade):
    m.add(s.rotate("X", -15).rotate("Y", -10).move(-0.02, -0.03, 0.66))

m.finish()

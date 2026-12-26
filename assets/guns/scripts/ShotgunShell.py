"""ShotgunShell: a red 12 gauge shell with a brass base, pointing forward (+Y)."""

from gunkit import *

g = Gun("ShotgunShell")

# Brass base: a rim wider than the rest, with the primer sunk into the back.
g.add(lathe([(0.022, -0.19), (0.026, -0.2), (0.07, -0.2), (0.07, -0.178), (0.061, -0.172), (0.061, -0.07)], 8, "Y", "Mustard"))

# Hull, with the crimp folded in at the front.
g.add(lathe([(0.056, -0.09), (0.056, 0.185), (0.042, 0.2), (0.0, 0.178)], 8, "Y", "Red"))

g.finish()

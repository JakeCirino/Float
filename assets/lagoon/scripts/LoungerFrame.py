"""Wooden sun lounger with a white cushion on the seat. Feet at +X, head at -X.
The raised, colored back cushion is LoungerBack, at the same origin."""

from mapkit import *

m = MapMesh("LoungerFrame")

# Long side rails on 4 legs. The rails end under the back.
for y in (-1.0, 1.0):
    m.add(box((6.3, 0.2, 0.28), (0.05, y, 0.62), "WoodLight", bevel=0.05))
    for x in (-2.55, 2.6):
        m.add(box((0.34, 0.26, 0.55), (x, y, 0.275), "WoodWarm"))
for x in (-2.95, -2.3, 2.6):
    m.add(box((0.2, 1.9, 0.18), (x, 0, 0.58), "WoodWarm"))

# Slats across the rails. Their ends show beside the cushion.
for i in range(6):
    m.add(box((0.5, 2.3, 0.1), (-0.62 + i * 0.73, 0, 0.8), "WoodLight" if i % 2 else "WoodWarm"))

# The cushion: 3 pads, touching low down.
for i in range(3):
    m.add(box((1.36, 2.06, 0.36), (-0.12 + i * 1.345, 0, 1.02), "White", bevel=0.09))

# The back's support, made lying down along -X from its hinge, then tilted.
hinge = Vector((-0.86, 0, 0.72))
lean = []
for y in (-0.86, 0.86):
    lean.append(box((2.95, 0.16, 0.16), (-1.5, y, -0.03), "WoodLight"))
for i in range(5):
    lean.append(box((0.4, 2.1, 0.09), (-0.45 - i * 0.6, 0, 0.09), "WoodWarm" if i % 2 else "WoodLight"))
for s in lean:
    m.add(s.rotate("Y", 35).move(*hinge))
# Props from the middle crossbar up into the back's rails.
for y in (-0.86, 0.86):
    m.add(box((0.16, 0.11, 1.4), (0, 0, 0.7), "WoodWarm").rotate("Y", -12.5).move(-2.3, y, 0.55))
m.finish()

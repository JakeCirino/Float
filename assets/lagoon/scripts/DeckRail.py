"""White wooden railing, 16 long, along X. Very open, so it doesn't block the view."""

from mapkit import *

m = MapMesh("DeckRail")

for x in (-7.7, 0):
    m.add(box((0.4, 0.4, 3.3), (x, 0, 1.65), "White"))
    m.add(box((0.56, 0.5, 0.2), (x, 0, 0.11), "Cream"))
    m.add(box((0.5, 0.42, 0.2), (x, 0, 3.4), "Cream", bevel=0.05))
# The top rail lies around the posts, and the caps stand on it.
m.add(box((16, 0.5, 0.24), (0, 0, 3.2), "White", bevel=0.06))
m.add(box((15.98, 0.18, 0.2), (0, 0, 1.7), "White"))

m.finish()

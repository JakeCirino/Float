"""The 4 colored panels of the beach umbrella. UmbrellaPole has the white ones and all the rest."""

from deckkit import *

m = MapMesh("UmbrellaCanopy")
for k in range(0, RIBS, 2):
    m.add(panel(k, "TintWhite", "TintLight", "TintLight"))
m.finish(ground=0)

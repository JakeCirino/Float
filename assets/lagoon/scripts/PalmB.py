"""Coconut palm with an almost straight trunk and a full, high crown."""

from palmkit import *

m = MapMesh("PalmB")
stem, top = trunk([(-0.3, 0, -2), (0.7, -0.1, 6), (2.3, 0, 13), (4.0, 0, 20.3)], foot=0.82, top=0.48, rings=10, seed=2)
m.add(stem)
coconuts(m, top, (75, 200, 320))
crown_of(m, top, [
    dict(count=6, turn=-15, teeth=5, reach=10.8, rise=61, drop=32, width=1.95, base=0.4,
         colors=("LeafLight", "LeafDark", "LeafYellow"), tipped=(1, 0, 0, 1)),
    dict(count=6, turn=15, teeth=5, reach=10.9, rise=32, drop=52, width=1.9, base=-0.05,
         colors=("LeafDark", "LeafDeep", "LeafYellow")),
], seed=9)
m.finish(ground=0)

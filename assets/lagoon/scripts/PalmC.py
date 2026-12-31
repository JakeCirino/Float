"""Coconut palm with a double bend, and yellower fronds that hang more."""

from palmkit import *

m = MapMesh("PalmC")
stem, top = trunk([(-1.25, 0, -2), (0.0, 0.1, 1.5), (9.5, -1, 6.5), (-3.2, 1, 13.5), (4.0, 0, 19.8)], seed=5)
m.add(stem)
coconuts(m, top, (45, 125, 235, 330))
crown_of(m, top, [
    dict(count=5, turn=30, teeth=6, reach=10.8, rise=52, drop=78, width=1.9, base=0.35,
         colors=("LeafLight", "LeafDark", "LeafYellow"), tipped=(3, 2, 3, 2, 3)),
    dict(count=5, turn=-4, teeth=5, reach=9.9, rise=12, drop=86, width=1.85, base=-0.05,
         colors=("LeafDark", "LeafDeep", "LeafYellow"), tipped=(0, 2, 0, 0, 2)),
], seed=12)
m.finish(ground=0)

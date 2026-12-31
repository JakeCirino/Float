"""Coconut palm with one strong curve: it leans out low and turns up to the crown."""

from palmkit import *

m = MapMesh("PalmA")
stem, top = trunk([(-1.25, 0, -2), (1.0, 0, 2), (7.4, 0.4, 8.5), (4.0, 0, 20)], seed=1)
m.add(stem)
coconuts(m, top, (20, 150, 265))
crown_of(m, top, [
    dict(count=5, turn=10, teeth=6, reach=10.9, rise=58, drop=48, width=1.9, base=0.35,
         colors=("LeafLight", "LeafDark", "LeafYellow"), tipped=(0, 2, 0, 2, 0)),
    dict(count=5, turn=44, teeth=5, reach=10.2, rise=22, drop=72, width=1.9, base=-0.05,
         colors=("LeafDark", "LeafDeep", "LeafYellow")),
], seed=4)
m.finish(ground=0)

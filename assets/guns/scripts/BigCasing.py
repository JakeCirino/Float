"""Spent .50 case for the Barrett50: extraction groove, tapered body, narrow neck, dark
hollow mouth. The mouth points forward (+Y)."""

from gunkit import *

g = Gun("BigCasing")

BASE, MOUTH = -0.325, 0.325
R = 0.075  # widest, at the rim and just ahead of the groove

g.add(lathe([
    (R, BASE), (0.064, BASE + 0.045),  # rim, undercut into the groove
    (R, BASE + 0.07), (0.068, 0.12),   # body
    (0.047, 0.19), (0.047, MOUTH),     # shoulder and neck
    (0, MOUTH - 0.14),                 # mouth: a dark cone going in
], 8, "Y", ["Mustard"] * 5 + ["Black"]).paint("Mustard", lambda c, n: n.y < -0.99))

g.finish()

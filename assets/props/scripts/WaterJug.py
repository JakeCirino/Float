"""Five-gallon water-cooler jug on its side: base at -X, neck and blue cap at +X."""
from propkit import *

RIB, GROOVE = 1.0, 0.82  # radii of the ribs and of the V-shaped grooves between them

p = Prop("WaterJug")

# (radius, x) from the base to the neck.
profile = [(0.88, -1.50), (RIB, -1.24)]  # base, tapering out to the first rib
for x in (-1.09, -0.47, 0.15):
    profile += [(GROOVE, x), (RIB, x + 0.15), (RIB, x + 0.47)]
profile.pop()  # the last rib runs straight into the shoulder instead
profile += [(0.87, 0.77), (0.40, 1.03), (0.36, 1.24)]  # shoulder, then neck into the cap
p.add(lathe(profile, 12, color="Sky"))

# Wider than the neck, so the cap reads from a distance.
p.add(lathe([(0.50, 1.18), (0.50, 1.38), (0.40, 1.50)], 8, color="Blue", phase=0.5))

# The grooves turn by 50 degrees and stay crisp; the shoulder turns by less and stays round.
p.finish(smooth_angle=47)

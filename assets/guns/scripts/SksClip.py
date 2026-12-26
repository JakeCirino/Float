"""SksClip: the stripper clip for the SKS. A flat strip whose edges fold round to grip the
rims of ten rounds. The open side faces forward, where the rounds point.

SksClipRounds fits in it with the same center in X and Z, and its own center 0.175 studs
further forward.
"""

from gunkit import *

g = Gun("SksClip")

# The channel, seen from above: a strip across the back, sides, and lips turned inward.
right = [(0.06, -0.02), (0.06, 0.04), (0.041, 0.04), (0.041, 0.028), (0.047, 0.028), (0.047, -0.006)]
outline = right + [(-x, y) for x, y in reversed(right)]
g.add(prism(outline, 0.65, "Z", color="Steel"))

# Spring tongue pressed out of the back, bowed at the ends.
g.add(loft([[(-w, -0.012, z), (w, -0.012, z), (w, y, z), (-w, y, z)] for z, w, y in
            ((-0.26, 0.022, -0.024), (-0.2, 0.026, -0.04), (0.2, 0.026, -0.04), (0.26, 0.022, -0.024))], "Steel"))

g.finish()

"""Branching coral: thick stubby fingers that fork, from one foot, with pale tips."""

from coralkit import *

m = MapMesh("CoralBranch")

LOW, BODY, TIP = "TintMid", "TintMid", "TintWhite"


def finger(path, radii, colors):
    """A limb with a round, pale knob past its last point."""
    pts = [Vector(p) for p in path]
    end = pts[-1]
    pts[-1] = end.lerp(pts[-2], 0.3)  # where the pale part starts
    d, r = (pts[-1] - pts[-2]).normalized(), radii[-1]
    m.add(limb(pts + [end + d * r, end + d * r * 1.45], radii + [r * 0.82, 0], colors + [TIP, TIP], 6))


m.add(limb([(0, 0, -0.4), (0, 0, 0.3)], [0.68, 0.42], ["TintMid"], 7))
# Each limb forks, and one of its two arms has a side finger. Points are (way in degrees,
# distance out, height).
limbs = [
    # fork             arm                second arm         side finger
    ((20, 0.30, 0.95), (350, 0.42, 1.98), (52, 0.88, 1.55), (15, 1.12, 1.62)),
    ((140, 0.50, 0.75), (118, 0.78, 1.72), (166, 1.08, 1.18), (95, 1.10, 1.25)),
    ((262, 0.50, 0.70), (238, 0.72, 1.55), (292, 1.05, 1.22), (212, 1.12, 1.00)),
]
for points in limbs:
    fork, one, two, side = (Vector((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)) for a, r, z in points)
    foot = Vector((fork.x * 0.3, fork.y * 0.3, 0))
    finger([foot, fork, one], [0.42, 0.34, 0.25], [LOW, BODY])
    finger([fork - (two - fork) * 0.1, two], [0.29, 0.24], [BODY])
    half = fork.lerp(one, 0.35)
    finger([half - (side - half) * 0.08, side], [0.24, 0.21], [BODY])

m.finish(smooth_angle=62, tint=TINTS["purple"], ground=0)

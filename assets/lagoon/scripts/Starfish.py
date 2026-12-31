"""Starfish lying flat: five tapered arms, each with a raised pale ridge."""

from coralkit import *

m = MapMesh("Starfish")

#       way, length, bend: how far its tip is swung round
ARMS = [(90, 0.95, 5), (162, 0.96, -6), (234, 0.98, 4), (306, 0.98, 9), (18, 0.96, -4)]


def star(k, z_in, z_out):
    """The outline, with its arms at `k` of their width."""
    out = []
    for way, length, bend in ARMS:
        u = Vector((math.cos(math.radians(way)), math.sin(math.radians(way)), 0))
        w = Vector((-u.y, u.x, 0))
        swing = w * length * math.sin(math.radians(bend))
        notch = Matrix.Rotation(math.radians(-36), 3, "Z") @ u
        out.append(notch * 0.33 * (k * 0.5 + 0.5) + Vector((0, 0, z_in)))
        for along, wide, side in ((0.55, 0.19, -1), (0.98, 0.075, -1), (0.98, 0.075, 1), (0.55, 0.19, 1)):
            end = 1 if along < 0.9 else 0.92 + 0.08 * k
            out.append(u * length * along * end + swing * along**2 + w * wide * k * side + Vector((0, 0, z_in + (z_out - z_in) * along)))
    return out


s = loft([star(1, -0.04, -0.04), star(0.42, 0.15, 0.09), [Vector((0, 0, 0.2))]])
m.add(paint_bands(s.paint("TintMid"), 25, ["TintMid", "TintWhite"]))

m.finish(tint=TINTS["red"], ground=0)

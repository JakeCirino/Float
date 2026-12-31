"""Round cushion of the bar stool. It lies over the top of the leg, which reaches 2.4."""

from barkit import *

m = MapMesh("BarStoolSeat")
m.add(lathe([(0.58, 2.3), (0.68, 2.38), (0.68, 2.6), (0.52, 2.74)], 12, "Z", ["TintMid", "TintLight", "TintWhite"]).paint("TintMid", lambda c, n: n.z < -0.9))
m.finish(ground=0)

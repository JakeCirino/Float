"""Painted sign on the edge of the bar's roof: the sun setting into the waves. No words."""

from barkit import *

m = MapMesh("BarSign")
MID = 0.3  # height of the middle of the board


def wave(top, height, half, foot):
    """Outline (y, z) of a band of waves from one side of the frame to the other."""
    n = 18
    crest = [(-half + 2 * half * i / n, top + height * (0.15, 1, 0.6)[i % 3]) for i in range(n + 1)]
    return [(half, foot), *reversed(crest), (-half, foot)]


m.add(box((0.3, 8.7, 2.9), (-0.13, 0, MID), "SignBlue"))

# Sun, half set, and its rays.
SUN, R = -0.45, 1.0
arc = [(R * math.cos(math.pi * i / 10), SUN + R * math.sin(math.pi * i / 10)) for i in range(11)]
m.add(prism(arc, 0.16, "X", (0.08, 0, 0), "SunOrange"))
for i, far in enumerate((3.3, 2.7, 2.15, 1.9, 2.15, 2.7, 3.3)):
    a = math.pi * (0.06 + 0.88 * i / 6)
    ray = [(r * math.cos(a) - s * math.sin(a), SUN + r * math.sin(a) + s * math.cos(a)) for r, s in ((1.22, -0.1), (far, -0.2), (far, 0.2), (1.22, 0.1))]
    m.add(prism(ray, 0.12, "X", (0.05, 0, 0), "Straw" if i % 2 else "Coral"))

# Waves, with a rim of foam behind them.
m.add(prism(wave(-0.42, 0.26, 4.24, -1.06), 0.2, "X", (0.108, 0, 0), "White"))
m.add(prism(wave(-0.62, 0.26, 4.22, -1.03), 0.24, "X", (0.136, 0, 0), "Teal"))

# Frame.
for z in (-1.13, 1.73):
    m.add(box((0.65, 9, 0.34), (0.025, 0, z), "WoodPale"))
for y in (-4.33, 4.33):
    m.add(box((0.55, 0.32, 2.8), (0.0, y, MID), "WoodLight"))

m.finish()

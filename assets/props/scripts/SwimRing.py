"""Inflatable swim ring, standing on edge. One fat pink tube with four wide white stripes
painted on its own faces, drawn in slightly at each welded color joint, and a valve."""
from propkit import *

SEGMENTS = 24  # divisible by 4, so rings land on +-Y and +-Z and fill the size box
PANEL = 3  # segments per color panel: 4 pink and 4 white
RADIAL = 0.57  # half the tube's width across the ring; its half thickness along X is 0.5
MAJOR = 2 - RADIAL
PUFF = 0.72  # where the tube's 45-degree corners sit (0.707 is a true ellipse)
JOINT = 0.97  # tube size at a color joint, so each panel bulges between its welds

p = Prop("SwimRing")

# Tube cross-section as (outward, x), starting at the outer edge.
section = [(1, 0), (PUFF, PUFF), (0, 1), (-PUFF, PUFF), (-1, 0), (-PUFF, -PUFF), (0, -1), (PUFF, -PUFF)]


def ring(i):
    a = 2 * math.pi * i / SEGMENTS
    k = JOINT if i % PANEL == 2 else 1
    return [
        (0.5 * k * x, (MAJOR + RADIAL * k * o) * math.cos(a), (MAJOR + RADIAL * k * o) * math.sin(a))
        for o, x in section
    ]


def is_white(center, _):
    i = int(math.degrees(math.atan2(center.z, center.y)) % 360 / (360 / SEGMENTS))
    return (i - 2) // PANEL % 2 == 0


p.add(loft([ring(i) for i in range(SEGMENTS)], "Pink", closed=True)).paint("White", is_white)

# Valve in the middle of a pink panel, on the +X face and leaning into the hole: a flat
# collar with a stopper in it.
valve = lathe([(0.19, -0.15), (0.19, 0.035), (0.11, 0.035), (0.1, 0.14)], 6, "X", "White")
valve.rotate("Y", -46).move(x=0.325, z=-(MAJOR - 0.42)).rotate("X", -82.5)
p.add(valve)

p.finish(smooth_angle=54)

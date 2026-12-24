"""Park picnic table: slatted top, a two-plank bench on each side, A-frame legs.

One color, so gaps, bevels and the open frame do the drawing. Planks run along X.
At each end a pair of splayed legs is bolted to a bench beam and a top batten.
"""

from propkit import *

p = Prop("PicnicTable")

SINK = 0.03  # how far pieces reach into each other
TOP, TOP_T = 1.5, 0.30  # tabletop height and plank thickness
SEAT, SEAT_T = 0.12, 0.28  # the same for the benches
LEG_X, LEG_T = 2.12, 0.34  # legs, with the beams on their inner side
BEAM_T = 0.30
BEAM_X = LEG_X - LEG_T / 2 - BEAM_T / 2 + SINK


def plank(y, width, top, thick, x0=-3.0, x1=3.0, bevel=0.07):
    """A board along X, beveled around its top face only."""
    h = width / 2
    rings = [
        [(x1 - i, y + h - i, z), (x0 + i, y + h - i, z), (x0 + i, y - h + i, z), (x1 - i, y - h + i, z)]
        for i, z in ((0, top - thick), (0, top - bevel), (bevel, top))
    ]
    return loft(rings, "Brown")


# tabletop: level planks whose ends are a little uneven
for y, x0, x1 in ((1.255, -3.0, 3.0), (0.63, -2.93, 2.96), (0, -2.98, 2.91), (-0.63, -2.92, 2.97), (-1.255, -3.0, 3.0)):
    p.add(plank(y, 0.49, TOP, TOP_T, x0, x1))

# benches
for s in (-1, 1):
    p.add(plank(s * 2.775, 0.45, SEAT, SEAT_T))
    p.add(plank(s * 2.195, 0.45, SEAT, SEAT_T, -2.95, 2.95))

under_top, under_seat = TOP - TOP_T + SINK, SEAT - SEAT_T + SINK
for s in (-1, 1):
    # legs: level cuts top and bottom, like sawn boards
    for side in (-1, 1):
        half = 0.25
        p.add(loft([
            [(s * LEG_X + dx * LEG_T / 2, side * y + dy * half, z) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for y, z in ((2.0, -1.5), (0.72, under_top + 0.03))
        ], "Brown"))
    x = s * BEAM_X
    # bench beam, with its ends cut back underneath
    lo = under_seat - 0.42
    p.add(prism([(-2.6, lo), (2.6, lo), (2.88, lo + 0.22), (2.88, under_seat), (-2.88, under_seat), (-2.88, lo + 0.22)],
                BEAM_T, "X", (x, 0, 0), "Brown"))
    # batten under the tabletop
    p.add(box((BEAM_T, 2.7, 0.32), (x, 0, under_top - 0.16), "Brown"))
    # brace up to the middle of the tabletop, its foot buried in the beam
    p.add(loft([
        [(s * bx + dx * 0.14, dy * 0.15, z) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for bx, z in ((BEAM_X, lo + 0.12), (0.45, under_top + 0.03))
    ], "Brown"))

p.finish()

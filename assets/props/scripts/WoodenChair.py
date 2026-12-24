"""Farmhouse kitchen chair: splayed legs, a thick seat, a leaning back with three
slats under an arched crest rail.

One color, so the gaps, the bevels and the crest's outline do the drawing. The back
posts and rear legs are one bent piece, and the slats follow the same `lean`.
"""

from propkit import *

p = Prop("WoodenChair")

SEAT_TOP, SEAT_T = -0.06, 0.30


def lean(z):
    """Y of the middle of the back at height z, above the seat."""
    return -0.62 - 0.125 * (z - SEAT_TOP)


def post(*stations):
    """A bar with level cuts whose sides stay in line with X and Y. Each station is
    (x, y, z, half width, half depth)."""
    return loft([
        [(x + dx * w, y + dy * d, z) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for x, y, z, w, d in stations
    ], "Brown")


# seat: wider at the front, front corners cut, eased top edge and undercut bottom
def seat_ring(z, i):
    f, b = 1.0 - i, 0.82 - i
    return [(-b, -0.74 + i, z), (b, -0.74 + i, z), (f, 0.76 - i * 0.4, z), (0.76 - i * 0.4, f, z),
            (-0.76 + i * 0.4, f, z), (-f, 0.76 - i * 0.4, z)]


p.add(loft([
    seat_ring(SEAT_TOP - SEAT_T, 0.07),
    seat_ring(SEAT_TOP - SEAT_T + 0.09, 0),
    seat_ring(SEAT_TOP - 0.07, 0),
    seat_ring(SEAT_TOP, 0.07),
], "Brown").inset(0.10, 0, lambda c, n: n.z > 0.99)
      .inset(0.13, -0.08, lambda c, n: n.z > 0.99 and abs(c.x) < 0.1 and abs(c.y) < 0.5))  # a dish to sit in

under = SEAT_TOP - SEAT_T + 0.04
FOOT = 0.125
for s in (-1, 1):
    # front leg, tapering to the foot
    p.add(post((s * 0.86, 0.86, -2, FOOT, FOOT), (s * 0.68, 0.63, under, 0.165, 0.165)))
    # rear leg and back post in one
    p.add(post(
        (s * 0.86, -0.875, -2, FOOT, FOOT),
        (s * 0.73, lean(SEAT_TOP) + 0.01, SEAT_TOP - 0.15, 0.15, 0.16),
        (s * 0.845, -0.775, 1.55, 0.115, 0.10),
    ))

# crest rail: arched on top, bowed backward in the middle, with rounded-off ends
crest = []
for x, lo, hi in ((-1.0, 1.44, 1.66), (-0.84, 1.36, 1.80), (-0.42, 1.44, 1.95), (0, 1.47, 2.0),
                  (0.42, 1.44, 1.95), (0.84, 1.36, 1.80), (1.0, 1.44, 1.66)):
    y = -0.845 + 0.07 * x * x
    crest.append([(x, y + 0.155, lo), (x, y - 0.095, lo), (x, y - 0.155, hi), (x, y + 0.095, hi)])
p.add(loft(crest, "Brown"))

# slats, fanning out a little, and the rail that holds their feet
for k in (-1, 0, 1):
    p.add(post((k * 0.37, lean(0.3), 0.30, 0.09, 0.065), (k * 0.43, lean(1.55), 1.55, 0.11, 0.065)))
p.add(box((1.5, 0.17, 0.20), (0, lean(0.32), 0.32), "Brown"))


# stretchers: one along each side and one across, buried in the legs
def leg_x(z, top=0.68):
    return 0.86 + (top - 0.86) * (z + 2) / (under + 2)


z = -1.28
for s in (-1, 1):
    p.add(box((0.15, 1.45, 0.17), (s * leg_x(z), 0, z), "Brown"))
p.add(box((1.5, 0.16, 0.14), (0, 0.02, z), "Brown"))

p.finish(smooth_angle=26)  # keeps the edge of the dish crisp

"""RPK: the AK47's receiver and bolt with a long bare barrel, a drum magazine, a
club-shaped stock and a folded bipod. What it shares with the AK47 is in akparts.py.

Modeled in the AK47's space, then slid into its own size box at the end."""

import akparts as ak
from gunkit import *

MUZZLE = 3.075
BUTT = -2.125
TOP, BOTTOM = 0.675, -0.825
OFFSET = (0, -(MUZZLE + BUTT) / 2, -(TOP + BOTTOM) / 2)

g = Gun("RPK")
g.point("Grip", ak.GRIP)
g.point("LeftHand", ak.LEFT_HAND)
g.point("Eject", ak.EJECT)
g.point("Muzzle", (0, MUZZLE, ak.BORE))

body = g.piece("Body")
ak.add_receiver(body)
ak.add_controls(body, "Black")
ak.add_front(body)

# Club stock: a slim neck to hold with the left hand, then a deep belly, and a flat butt.
body.add(loft([
    ak.ring(-0.87, 0.075, 0.185, 0.35, 0.025),
    ak.ring(-1.00, 0.080, 0.165, 0.36, 0.045),
    ak.ring(-1.28, 0.082, 0.120, 0.36, 0.05),
    ak.ring(-1.42, 0.095, 0.02, 0.36, 0.05),
    ak.ring(-1.56, 0.115, -0.15, 0.36, 0.055),
    ak.ring(-1.70, 0.120, -0.235, 0.355, 0.055),
    ak.ring(-2.09, 0.115, -0.255, 0.335, 0.05),
], "Rust"))
body.add(loft([ak.ring(-2.085, 0.12, -0.265, 0.345, 0.05), ak.ring(BUTT, 0.11, -0.255, 0.335, 0.05)], "Gray"))

# Barrel: thicker than the AK47's, with an open muzzle and a ring behind it.
barrel = [(0, 0.39), (0.056, 0.39), (0.056, MUZZLE), (0.032, MUZZLE), (0.032, 2.97), (0, 2.97)]
body.add(lathe(barrel, 12, "Y", ["Black"] * 5).move(0, 0, ak.BORE))
body.add(pipe(0.07, 0.04, 0.09, "Y", 12, (0, MUZZLE - 0.065, ak.BORE), "Gray"))
body.add(*ak.front_sight(2.84, TOP))

# Bipod, folded back along the barrel: a collar and yoke behind the front sight, two
# legs side by side under the barrel, and their feet near the gas block.
body.add(cylinder(0.085, 0.10, "Y", 10, (0, 2.64, ak.BORE), "Gray"))
body.add(box((0.20, 0.08, 0.075), (0, 2.63, ak.BORE - 0.105), "Black", 0.015))
for side in (-1, 1):
    x = 0.07 * side
    body.add(tube([(x, 2.65, 0.29), (x, 2.56, 0.265), (x, 1.52, 0.245)], 0.026, 6, color="Gray"))
    foot = [(1.56, 0.285), (1.56, 0.21), (1.45, 0.165), (1.42, 0.18), (1.45, 0.285)]
    body.add(prism(foot, 0.075, "X", (x, 0, 0), "Black"))
body.add(box((0.17, 0.04, 0.09), (0, 1.95, 0.268), "Black", 0.012))  # clip that holds the legs

ak.add_bolt(g)

# Drum magazine: the AK47's feed end on a neck, with the drum hung below it.
mag = g.piece("Magazine", pivot=ak.MAG_PIVOT, turn=ak.MAG_TURN, move=ak.MAG_TRAVEL)
ak.add_feed_end(mag)
RADIUS, HALF = 0.42, 0.225
CENTER = (0, 0.17, BOTTOM + RADIUS)
neck_y = (ak.MAG_FRONT + ak.MAG_REAR) / 2
mag.add(loft([[(x, neck_y + y, z) for x, y in ((h, 0.173), (h, -0.173), (-h, -0.173), (-h, 0.173))]
              for z, h in ((0.158, 0.08), (0.05, 0.085), (-0.10, 0.12))], "Black"))
half = [(0.10, HALF), (0.115, 0.195), (0.33, 0.195), (0.35, 0.215), (0.37, 0.215), (RADIUS, 0.165)]
profile = [(0, -HALF)] + [(r, -x) for r, x in half] + half[::-1] + [(0, HALF)]
colors = ["Gray", "Gray", "Black", "Black", "Black", "Black", "Black"]
drum = lathe(profile, 16, "X", colors + colors[-2::-1])
mag.add(drum.move(*CENTER))

ak.recenter(g, OFFSET)
g.finish()

"""AK47: curved magazine, Rust wood on the stock, grip and handguards, a gas tube over the
barrel and a tall front sight. What it shares with the RPK is in akparts.py."""

import akparts as ak
from gunkit import *

MUZZLE = 2.2
BUTT = -2.2
TOP = 0.675

g = Gun("AK47")
g.point("Grip", ak.GRIP)
g.point("LeftHand", ak.LEFT_HAND)
g.point("Eject", ak.EJECT)
g.point("Muzzle", (0, MUZZLE - 0.035, ak.BORE))

body = g.piece("Body")
ak.add_receiver(body)
ak.add_controls(body, "Rust")
ak.add_front(body)

# Stock: drops away from the bore and gets deeper toward the steel butt plate.
body.add(loft([
    ak.ring(-0.87, 0.075, 0.185, 0.35, 0.025),
    ak.ring(-1.02, 0.085, 0.150, 0.355, 0.045),
    ak.ring(-1.35, 0.095, 0.03, 0.325, 0.05),
    ak.ring(-2.165, 0.11, -0.335, 0.245, 0.05),
], "Rust"))
body.add(loft([ak.ring(-2.16, 0.115, -0.345, 0.255, 0.05), ak.ring(BUTT, 0.105, -0.335, 0.245, 0.05)], "Gray"))

# Barrel, cleaning rod and front sight.
body.add(cylinder(0.05, 1.70, "Y", 12, (0, 1.24, ak.BORE), "Black"))
body.add(cylinder(0.016, 0.80, "Y", 6, (0, 1.68, ak.BORE - 0.082), "Gray"))
body.add(*ak.front_sight(1.93, TOP))

# Slanted muzzle brake: the lower lip reaches further forward than the top.
brake = lathe([(0.064, 2.06), (0.064, MUZZLE), (0.036, MUZZLE), (0.036, 2.115), (0, 2.115)], 12, "Y", ["Gray", "Gray", "Black", "Black"])
brake.move(0, 0, ak.BORE)
body.add(brake.deform(lambda c: (c.x, c.y - (0.035 * (1 + (c.z - ak.BORE) / 0.064) if c.y > 2.15 else 0), c.z)))

# Sling loop on the left of the handguard's band.
body.add(tube([(-0.11, 1.045, 0.37), (-0.161, 1.045, 0.35), (-0.161, 1.045, 0.25), (-0.11, 1.045, 0.27)], 0.014, 4, color="Gray"))

ak.add_bolt(g)

# Magazine: a curve that leans further forward the lower it gets.
mag = g.piece("Magazine", pivot=ak.MAG_PIVOT, turn=ak.MAG_TURN, move=ak.MAG_TRAVEL)
ak.add_feed_end(mag)

LEAN = (3, 38)  # degrees from vertical, at the top and at the bottom
LENGTH = 0.773
DEPTH = ak.MAG_FRONT - ak.MAG_REAR


def slice_at(t, half=0.08, grow=0.0):
    """The magazine's outline across its curve, `t` of the way down. The dent along each
    side makes the pressed ribs."""
    y, z, steps = (ak.MAG_FRONT + ak.MAG_REAR) / 2, ak.FLOOR - 0.012, 40
    for i in range(steps):
        lean = math.radians(LEAN[0] + (LEAN[1] - LEAN[0]) * t * (i + 0.5) / steps)
        y, z = y + math.sin(lean) * LENGTH * t / steps, z - math.cos(lean) * LENGTH * t / steps
    lean = math.radians(LEAN[0] + (LEAN[1] - LEAN[0]) * t)
    d = DEPTH / 2 + grow
    side = [(half - 0.03, d), (half, d - 0.035), (half, 0.075), (half - 0.018, 0.055), (half - 0.018, -0.055), (half, -0.075), (half, 0.035 - d), (half - 0.03, -d)]
    if grow:
        side = [side[0], side[1], side[6], side[7]]
    outline = side + [(-x, v) for x, v in side[::-1]]
    return [(x, y + v * math.cos(lean), z + v * math.sin(lean)) for x, v in outline]


mag.add(loft([slice_at(t) for t in (0, 0.2, 0.4, 0.6, 0.8, 0.97)], "Black"))
mag.add(loft([slice_at(t, 0.09, 0.012) for t in (0.95, 1)], "Gray"))  # floor plate

g.finish()

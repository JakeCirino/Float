"""Barrett M82A1 with the 29 in barrel: arrowhead muzzle brake, long box receiver, big
scope, carry handle, bipod folded forward under the barrel.

Laid out from the real rifle, 57 in long, at 0.127 studs per inch. Inches from the muzzle:
brake 0-5.5, receiver front 21.5, chamber 33, magazine 33-39.5, trigger 43, grip 44-47,
butt 57. The barrel and bolt recoil inside a hollow upper receiver, and the magazine
rocks out of an open well.
"""

from gunkit import *

g = Gun("Barrett50")

# along the gun
MUZZLE, BUTT = 3.625, -3.625
BRAKE = 2.88  # back of the muzzle brake
FRONT, REAR = 0.9, -2.75  # ends of the upper receiver
MAG_FRONT, MAG_REAR = -0.6, -1.38
CARRIER = -0.63  # front face of the bolt carrier, at rest
HANDLE = -1.36  # bolt handle, at rest
RECOIL, STROKE = 0.25, 0.8  # travel of the barrel and of the bolt
# up the gun
BORE = 0.2
TOP, SEAM, BELLY = 0.42, 0.0, -0.24  # receiver top, upper/lower joint, bottom
SCOPE = 0.72
HOOK = -0.14  # top of the magazine's front wall, which it rocks on
# across the gun
UPPER, LOWER = 0.16, 0.14  # half widths of the two receiver halves
BARREL = 0.1  # radius

g.point("Grip", (0, -2.14, -0.55))
g.point("LeftHand", (0, -0.2, BELLY))
g.point("Muzzle", (0, MUZZLE, BORE))
g.point("Eject", (UPPER, -0.98, BORE))


def both(shell):
    """A shell and its mirror image on the gun's other side."""
    return shell, shell.mirrored("X")


# ===================================================================== Body
body = g.piece("Body")

# --- upper receiver: a long box, hollow for the barrel and bolt
e = 0.045
upper = prism([(SEAM, -UPPER), (TOP - e, -UPPER), (TOP, -UPPER + e), (TOP, UPPER - e), (TOP - e, UPPER), (SEAM, UPPER)],
              FRONT - REAR, "Y", (0, (FRONT + REAR) / 2, 0), "Sand")


def well(gap):
    """Cutter for the magazine well. The front leans out to let the magazine rock."""
    y0, y1 = MAG_FRONT + 0.012 + gap, MAG_REAR - 0.03 - gap
    return prism([(y0, 0.1), (y0, HOOK), (y0 + 0.05, BELLY - 0.05), (y1, BELLY - 0.05), (y1, 0.1)],
                 2 * (0.124 + gap), "X", color="Black")


cut(upper,
    cylinder(BARREL + 0.02, 0.4, "Y", 12, (0, FRONT, BORE), "Black"),  # barrel hole
    box((0.26, FRONT - 0.08 + 2.65, 0.33), (0, (FRONT - 0.08 - 2.65) / 2, 0.205), "Black"),  # inside
    well(0.006),
    box((0.2, 0.72, 0.22), (0.2, -0.98, BORE), "Black"),  # ejection port
    box((0.2, 1.1, 0.1), (0.2, -1.72, BORE), "Black"))  # slot for the bolt handle
body.add(upper)

# --- lower receiver: magazine well, trigger housing, sloped nose
lower = prism([(0.72, 0.02), (0.72, -0.08), (0.5, -0.17), (-0.3, -0.17), (-0.42, BELLY), (-1.5, BELLY),
               (-1.62, -0.2), (-2.35, -0.2), (-2.85, -0.1), (-2.85, 0.02)], 2 * LOWER, "X", color="Sand")
cut(lower, well(0))
body.add(lower.paint("Black", lambda c, n: n.z > 0.99 and c.z > 0.01))  # seen down the well

# --- stock: the back of the receiver, with a hand hold cut under it
stock = prism([(-2.7, 0.37), (-3.5, 0.37), (-3.5, -0.32), (-3.32, -0.3), (-3.12, -0.12), (-2.7, -0.1)],
              0.27, "X", color="Sand").bevel(0.03, where=lambda m, d: abs(d.x) < 0.5 and m.y > -3.49 and m.y < -2.71)
body.add(stock)
# butt pad, with ribs across the back: the closest thing to the camera in first person
body.add(box((0.28, 0.12, 0.8), (0, BUTT + 0.08, 0.02), "Black", 0.03))
for i in range(6):
    body.add(box((0.22, 0.05, 0.07), (0, BUTT + 0.025, -0.28 + i * 0.12), "Black"))

# --- pistol grip and trigger
def ring(y0, y1, z, w, c=0.035):
    return [(w, y1 + c, z), (w, y0 - c, z), (w - c, y0, z), (c - w, y0, z), (-w, y0 - c, z), (-w, y1 + c, z), (c - w, y1, z), (w - c, y1, z)]


body.add(loft([ring(-1.93, -2.2, -0.155, 0.08), ring(-1.97, -2.23, -0.36, 0.08), ring(-2.02, -2.3, -0.55, 0.09),
               ring(-2.09, -2.38, -0.86, 0.09), ring(-2.11, -2.37, -0.9, 0.075)], "Black"))
body.add(hollow_prism([(-1.5, -0.17), (-1.52, -0.38), (-1.6, -0.45), (-1.95, -0.45), (-2.03, -0.38), (-1.97, -0.17)],
                      [(-1.54, -0.195), (-1.56, -0.36), (-1.62, -0.41), (-1.93, -0.41), (-1.98, -0.36), (-1.93, -0.195)],
                      0.1, "X", color="Black"))
body.add(prism([(-1.74, -0.18), (-1.78, -0.28), (-1.75, -0.37), (-1.78, -0.37), (-1.83, -0.28), (-1.81, -0.18)], 0.05, "X", color="Gray"))

# --- top rail
body.add(box((0.14, 2.05, 0.05), (0, -1.45, TOP + 0.015), "Black"))
for i in range(12):
    body.add(box((0.17, 0.085, 0.035), (0, -0.5 - i * 0.172, TOP + 0.052), "Black"))

# --- scope: one long lathe, with rings and turrets
body.add(lathe([(0.1, -2.28), (0.13, -2.31), (0.14, -1.95), (0.09, -1.82), (0.09, -1.0), (0.18, -0.72),
                (0.18, -0.3), (0.15, -0.3), (0.13, -0.38)], 12, "Y",
               ["Black"] * 8, ).paint("Gray", lambda c, n: abs(n.y) > 0.99 and c.y > -0.4 or c.y < -2.27 and abs(n.y) > 0.99).move(0, 0, SCOPE))
for y in (-1.16, -1.68):
    body.add(pipe(0.115, 0.085, 0.13, "Y", 12, (0, y, SCOPE), "Gray"))
    body.add(box((0.12, 0.11, 0.16), (0, y, SCOPE - 0.17), "Gray"))
body.add(cylinder(0.065, 0.12, "Z", 8, (0, -1.42, SCOPE + 0.115), "Gray"))
body.add(cylinder(0.065, 0.24, "X", 8, (0.0, -1.42, SCOPE), "Gray"))

# --- carry handle
body.add(tube([(0, 0.42, TOP - 0.02), (0, 0.36, 0.7), (0, -0.2, 0.7), (0, -0.26, TOP - 0.02)], 0.028, 6, color="Gray"))
body.add(cylinder(0.055, 0.42, "Y", 8, (0, 0.08, 0.7), "Black"))
for y in (0.42, -0.26):
    body.add(box((0.2, 0.1, 0.05), (0, y, TOP + 0.015), "Black"))

# --- folded iron sights
body.add(box((0.12, 0.2, 0.05), (0, 0.7, TOP + 0.02), "Black"))
body.add(box((0.1, 0.16, 0.05), (0, -2.62, TOP + 0.02), "Black"))

# --- bipod, folded forward
body.add(box((0.3, 0.16, 0.15), (0, 0.76, -0.045), "Black", 0.03))
for leg in both(lathe([(0.04, 0.72), (0.04, 1.55), (0.026, 1.57), (0.026, 2.1)], 6, "Y", "Gray").move(0.1, 0, -0.03)):
    body.add(leg)
for foot in both(box((0.08, 0.1, 0.12), (0.1, 2.14, -0.04), "Black", 0.02)):
    body.add(foot)

# --- side details: takedown pins, ribs and a rim round the well on both sides, safety on
# the left
for y in (0.45, -2.5):
    body.add(cylinder(0.04, 0.35, "X", 8, (0, y, -0.05), "Gray"))
for strip in both(box((0.03, 1.2, 0.05), (UPPER, 0.15, 0.3), "Sand", 0.012)):
    body.add(strip)
for y in (0.36, 0.2, 0.04, -0.12):
    for rib in both(box((0.03, 0.07, 0.11), (LOWER, y, -0.09), "Sand")):
        body.add(rib)
rim = lambda x, y0, y1: [(-x, y0), (x, y0), (x, y1), (-x, y1)]
body.add(hollow_prism(rim(0.165, -0.5, -1.46), rim(0.128, -0.532, -1.415), 0.07, "Z", (0, 0, BELLY + 0.02), "Sand"))
body.add(box((0.03, 1.5, 0.16), (-UPPER, -1.5, 0.22), "Sand", 0.012))
body.add(cylinder(0.04, 0.05, "X", 8, (-LOWER - 0.01, -1.85, -0.08), "Black"))
body.add(box((0.03, 0.16, 0.035), (-LOWER - 0.03, -1.79, -0.08), "Black"))

# =================================================================== Barrel
barrel = g.piece("Barrel", move=(0, -RECOIL, 0))

# --- smooth where it slides into the receiver, fluted ahead of that. The hollow back end
# slides over the nose of the bolt.
tube_ = lathe([(BARREL, -0.36), (BARREL, 1.34), (BARREL, 1.42), (0.09, 2.5), (0.09, 2.58), (0.085, BRAKE + 0.05),
               (0.04, BRAKE + 0.05), (0.075, 0.3), (0.075, -0.36)], 12, "Y", "Black", closed=True)
FLUTED = 1.42, 2.5


def flute(v):
    """Pull in every other corner between the ends of the fluted part."""
    corner = round(math.degrees(math.atan2(v.z, v.x)) / 30)
    if FLUTED[0] - 0.01 < v.y < FLUTED[1] + 0.01 and corner % 2:
        v.x, v.z = v.x * 0.72, v.z * 0.72
    return v


barrel.add(tube_.deform(flute).move(0, 0, BORE))
barrel.add(cylinder(0.11, 0.1, "Y", 12, (0, BRAKE - 0.03, BORE), "Gray"))

# --- arrowhead brake: two swept wings, with a chevron gas port through behind each
half = [(0.085, MUZZLE), (0.225, 3.33), (0.225, 3.25), (0.15, 3.3), (0.25, 3.02), (0.25, 2.94), (0.1, BRAKE)]
brake = prism(half + [(-x, y) for x, y in reversed(half)], 0.23, "Z", (0, 0, BORE), "Gray")


def port(y, long):
    """A V-shaped channel through both sides, swept back."""
    sweep, w = 0.16, 0.3
    return prism([(0, y), (w, y - sweep), (w, y - sweep - long), (0, y - long), (-w, y - sweep - long), (-w, y - sweep)],
                 0.155, "Z", (0, 0, BORE), "Black")


cut(brake, cylinder(0.05, 0.6, "Y", 8, (0, MUZZLE - 0.25, BORE), "Black"), port(3.55, 0.13), port(3.265, 0.15))
barrel.add(brake)

# ===================================================================== Bolt
bolt = g.piece("Bolt", move=(0, -STROKE, 0))
bolt.add(box((0.22, 1.15, 0.23), (0, CARRIER - 0.575, BORE), "Gray", 0.03))
bolt.add(cylinder(0.06, 0.4, "Y", 8, (0, CARRIER + 0.1, BORE), "Gray"))
bolt.add(cylinder(0.03, 0.16, "X", 6, (0.17, HANDLE, BORE), "Black", radius2=0.04))

# ================================================================= Magazine
mag = g.piece("Magazine", pivot=(0, MAG_FRONT, HOOK), turn=("X", 20), move=(0, 0, -1.1))
W = 0.115  # half width
REST = -0.06  # what the rounds lie on

# --- box, lower at the front where the bullets are, with a floor plate and side ribs
mag.add(prism([(MAG_FRONT, HOOK), (MAG_FRONT, -0.72), (MAG_REAR, -0.72), (MAG_REAR, REST), (-1.05, REST)], 2 * W, "X", color="Black")
        .bevel(0.018, where=lambda m, d: abs(d.z) > 0.9))
mag.add(box((0.26, 0.82, 0.06), (0, -0.99, -0.74), "Gray", 0.02))
for y in (-0.8, -1.0, -1.2):
    mag.add(box((2 * W + 0.03, 0.07, 0.34), (0, y, -0.5), "Black"))

# --- feed lips and back wall, round the top two rounds
for lip in both(prism([(-1.38, -0.1), (-1.38, 0.03), (-1.1, 0.03), (-0.98, -0.1)], 0.018, "X", (W - 0.015, 0, 0), "Black")):
    mag.add(lip)
mag.add(box((0.2, 0.025, 0.13), (0, -1.36, -0.04), "Black"))
for x, z in ((0.042, 0.0), (-0.044, -0.045)):
    mag.add(lathe([(0.052, -1.345), (0.05, -0.97), (0.034, -0.91), (0.034, -0.84), (0.028, -0.76), (0, -0.65)], 8, "Y",
                  ["Mustard"] * 3 + ["Gray"] * 2).paint("Mustard", lambda c, n: n.y < -0.99).move(x, 0, z))

g.finish()

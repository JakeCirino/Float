"""Barrett M82A1 with the 29 in barrel: arrowhead muzzle brake, slim slotted receiver that
runs all the way to the butt pad, wedge-shaped magazine housing, open loop under the
stock, big scope, bipod folded back under the front.

Laid out from side-on photos of the real rifle, 57 in long, at 0.127 studs per inch.
Heights here are from the bore, and `RISE` lifts the finished gun to its place. The carry
handle is left out: on the real one it folds away when a scope is on. The barrel and bolt
recoil inside a hollow receiver, and the magazine rocks out of an open well.
"""

from gunkit import *

g = Gun("Barrett50")

# along the gun
MUZZLE, BUTT = 3.625, -3.625
BRAKE = 3.0  # back of the muzzle brake
FRONT, REAR = 1.26, -3.48  # ends of the receiver
MAG_FRONT, MAG_REAR = -0.68, -1.46
CARRIER = -0.71  # front face of the bolt carrier, at rest
HANDLE = -0.8  # bolt handle, at rest
PORT = -0.69, -1.67  # ends of the ejection port, which the handle slides along
RECOIL, STROKE = 0.25, 0.8  # travel of the barrel and of the bolt
# up the gun, from the bore
RISE = 0.105  # height of the bore itself
TOP, FLOOR = 0.2, -0.17  # receiver top and underside
SCOPE = 0.5
HOOK = -0.27  # top of the magazine's front wall, which it rocks on
# across the gun
UPPER, LOWER = 0.17, 0.15  # half widths of the receiver and of the magazine housing
BARREL = 0.1  # radius

g.point("Grip", (0, -2.2, RISE - 0.64))
g.point("LeftHand", (0, -0.2, RISE + FLOOR))
g.point("Muzzle", (0, MUZZLE, RISE))
g.point("Eject", (UPPER, -1.06, RISE))


def both(shell):
    """A shell and its mirror image on the gun's other side."""
    return shell, shell.mirrored("X")


def section(corners, y0, y1, color):
    """A bar along the gun, from the right half of its cross-section, top to bottom."""
    half = [(z, x) for x, z in corners]
    return prism(half + [(z, -x) for z, x in reversed(half)], y0 - y1, "Y", (0, (y0 + y1) / 2, 0), color)


# ===================================================================== Body
body = g.piece("Body")

# --- receiver: one long folded box, hollow for the barrel and bolt
upper = section([(0.1, TOP), (UPPER, 0.05), (UPPER, -0.04), (0.11, FLOOR)], FRONT, REAR, "Gray")


def well(gap, half):
    """Cutter for the magazine well. The front leans out to let the magazine rock."""
    y0, y1 = MAG_FRONT + 0.012 + gap, MAG_REAR - 0.03 - gap
    return prism([(y0, 0.0), (y0, HOOK), (y0 + 0.05, -0.55), (y1, -0.55), (y1, 0.0)],
                 2 * half, "X", color="Black")


cut(upper,
    cylinder(BARREL + 0.02, 0.4, "Y", 12, (0, FRONT, 0), "Black"),  # barrel hole
    section([(0.09, 0.125), (0.125, 0.07), (0.125, -0.07), (0.09, -0.12)], FRONT - 0.07, -2.69, "Black"),  # inside
    well(0.006, 0.112),  # narrower than the housing's, or it would break through the sides
    box((0.2, PORT[0] - PORT[1], 0.2), (0.2, sum(PORT) / 2, 0.01), "Black"),  # ejection port
    # vent slots: two rows, right through both sides
    *(box((0.6, 0.11, 0.05), (0, 1.08 - i * 0.165, z), "Black") for i in range(7) for z in (0.088, -0.085)))
body.add(upper)

# --- magazine housing: a wedge, deepest at the back, then the trigger housing
lower = prism([(-0.42, -0.13), (-0.46, -0.19), (-0.6, -0.31), (-1.56, -0.46), (-1.58, -0.36), (-2.18, -0.36),
               (-2.4, -0.16), (-2.4, -0.13)], 2 * LOWER, "X", color="Gray")
body.add(cut(lower, well(0, 0.124)).paint("Black", lambda c, n: n.z > 0.99))  # seen down the well

# --- stock: an open loop under the back of the receiver, and a curved butt pad
body.add(hollow_prism([(-2.72, -0.1), (-2.92, -0.57), (-3.5, -0.65), (-3.5, -0.1)],
                      [(-2.82, -0.15), (-2.965, -0.51), (-3.42, -0.575), (-3.42, -0.15)], 0.17, "X", color="Gray"))
body.add(prism([(-3.45, 0.2), (-3.53, 0.24), (-3.6, 0.21), (-3.575, 0.0), (-3.57, -0.25), (-3.59, -0.48), (BUTT, -0.66),
                (-3.56, -0.7), (-3.45, -0.67)], 0.36, "X", color="Black"))


# --- pistol grip and trigger
def ring(y0, y1, z, w, c=0.035):
    return [(w, y1 + c, z), (w, y0 - c, z), (w - c, y0, z), (c - w, y0, z), (-w, y0 - c, z), (-w, y1 + c, z), (c - w, y1, z), (w - c, y1, z)]


body.add(loft([ring(-1.92, -2.15, -0.34, 0.08), ring(-2.0, -2.23, -0.52, 0.08), ring(-2.09, -2.34, -0.7, 0.09),
               ring(-2.19, -2.48, -0.89, 0.09), ring(-2.22, -2.47, -0.93, 0.075)], "Black"))
body.add(hollow_prism([(-1.55, -0.35), (-1.57, -0.54), (-1.64, -0.6), (-1.95, -0.6), (-2.04, -0.54), (-1.98, -0.35)],
                      [(-1.59, -0.375), (-1.61, -0.525), (-1.66, -0.56), (-1.93, -0.56), (-1.99, -0.525), (-1.94, -0.375)],
                      0.1, "X", color="Black"))
body.add(prism([(-1.76, -0.34), (-1.8, -0.44), (-1.77, -0.53), (-1.8, -0.53), (-1.85, -0.44), (-1.83, -0.34)], 0.05, "X", color="Black"))

# --- scope mount: a short raised rail
body.add(box((0.15, 0.78, 0.08), (0, -1.33, TOP + 0.025), "Black"))
for i in range(5):
    body.add(box((0.18, 0.085, 0.04), (0, -1.0 - i * 0.165, TOP + 0.08), "Black"))

# --- scope: one long lathe, with rings and turrets
body.add(lathe([(0.1, -2.07), (0.13, -2.1), (0.135, -1.8), (0.085, -1.7), (0.085, -0.98), (0.165, -0.74),
                (0.17, -0.38), (0.14, -0.38), (0.12, -0.46)], 12, "Y", "Black")
         .paint("Steel", lambda c, n: abs(n.y) > 0.99 and (abs(c.y + 0.46) < 0.01 or abs(c.y + 2.07) < 0.01)).move(0, 0, SCOPE))
for y in (-1.08, -1.58):
    body.add(pipe(0.112, 0.08, 0.11, "Y", 12, (0, y, SCOPE), "Gray"))
    body.add(box((0.12, 0.09, 0.15), (0, y, SCOPE - 0.17), "Gray"))
body.add(cylinder(0.06, 0.15, "Z", 8, (0, -1.33, SCOPE + 0.145), "Gray"))
body.add(cylinder(0.06, 0.28, "X", 8, (0, -1.33, SCOPE), "Gray"))

# --- folded iron sights
body.add(box((0.12, 0.24, 0.05), (0, 1.06, TOP + 0.02), "Black"))
body.add(box((0.12, 0.26, 0.06), (0, -2.0, TOP + 0.025), "Black"))

# --- bipod, folded back: two drilled legs hanging from a block near the front
body.add(box((0.2, 0.15, 0.13), (0, 1.02, FLOOR - 0.05), "Black", 0.025))
body.add(cylinder(0.035, 0.3, "X", 8, (0, 1.02, FLOOR - 0.08), "Gray"))
leg = box((0.045, 0.86, 0.1), (0.1, 0.57, FLOOR - 0.08), "Black")
cut(leg, *(box((0.2, 0.08, 0.045), (0.1, 0.86 - i * 0.15, FLOOR - 0.08), "Black") for i in range(5)))
for shell in (*both(leg), *both(box((0.08, 0.07, 0.14), (0.1, 0.12, FLOOR - 0.085), "Black", 0.02))):
    body.add(shell)

# --- side details: pins through the housing, safety on the left
for y, z in ((-0.58, -0.22), (-2.22, -0.24)):
    body.add(cylinder(0.032, 2 * LOWER + 0.03, "X", 8, (0, y, z), "Black"))
body.add(cylinder(0.035, 0.05, "X", 8, (-LOWER - 0.01, -1.95, -0.26), "Black"))
body.add(box((0.03, 0.15, 0.035), (-LOWER - 0.03, -1.89, -0.26), "Black"))

# =================================================================== Barrel
barrel = g.piece("Barrel", move=(0, -RECOIL, 0))

# --- smooth where it slides into the receiver, fluted ahead of that. The hollow back end
# slides over the nose of the bolt.
FLUTED = 1.62, 2.76
tube_ = lathe([(BARREL, -0.44), (BARREL, 1.54), (BARREL, FLUTED[0]), (0.09, FLUTED[1]), (0.09, 2.84), (0.085, BRAKE + 0.05),
               (0.04, BRAKE + 0.05), (0.075, 0.22), (0.075, -0.44)], 12, "Y", "Black", closed=True)


def flute(v):
    """Pull in every other corner between the ends of the fluted part."""
    corner = round(math.degrees(math.atan2(v.z, v.x)) / 30)
    if FLUTED[0] - 0.01 < v.y < FLUTED[1] + 0.01 and corner % 2:
        v.x, v.z = v.x * 0.72, v.z * 0.72
    return v


barrel.add(tube_.deform(flute))
barrel.add(cylinder(0.11, 0.1, "Y", 12, (0, BRAKE - 0.03, 0), "Black"))

# --- arrowhead brake: two swept wings, with a chevron gas port through behind each
half = [(0.085, MUZZLE), (0.225, 3.38), (0.225, 3.31), (0.15, 3.35), (0.25, 3.12), (0.25, 3.05), (0.1, BRAKE)]
brake = prism(half + [(-x, y) for x, y in reversed(half)], 0.23, "Z", color="Gray")


def port(y, long):
    """A V-shaped channel through both sides, swept back."""
    sweep, w = 0.14, 0.3
    return prism([(0, y), (w, y - sweep), (w, y - sweep - long), (0, y - long), (-w, y - sweep - long), (-w, y - sweep)],
                 0.155, "Z", color="Black")


cut(brake, cylinder(0.05, 0.5, "Y", 8, (0, MUZZLE - 0.2, 0), "Black"), port(3.56, 0.11), port(3.31, 0.13))
barrel.add(brake)

# ===================================================================== Bolt
bolt = g.piece("Bolt", move=(0, -STROKE, 0))
bolt.add(box((0.22, 1.15, 0.21), (0, CARRIER - 0.575, 0), "Black", 0.03))
bolt.add(cylinder(0.06, 0.4, "Y", 8, (0, CARRIER + 0.1, 0), "Steel"))
bolt.add(cylinder(0.03, 0.16, "X", 6, (0.17, HANDLE, 0), "Steel", radius2=0.04))

# ================================================================= Magazine
mag = g.piece("Magazine", pivot=(0, MAG_FRONT, RISE + HOOK), turn=("X", 20), move=(0, 0, -1.1))
W = 0.115  # half width
REST = -0.26  # what the rounds lie on

# --- box, with a floor plate that drops towards the back, and side ribs
floor = lambda y: -0.84 + 0.09 * (y - MAG_REAR) / (MAG_FRONT - MAG_REAR)
mag.add(prism([(MAG_FRONT, HOOK), (MAG_FRONT, floor(MAG_FRONT)), (MAG_REAR, floor(MAG_REAR)), (MAG_REAR, REST), (-1.13, REST)],
              2 * W, "X", color="Black").bevel(0.018, where=lambda m, d: abs(d.z) > 0.9))
y0, y1 = MAG_FRONT + 0.015, MAG_REAR - 0.015
mag.add(prism([(y0, floor(y0) + 0.02), (y0, floor(y0) - 0.03), (y1, floor(y1) - 0.03), (y1, floor(y1) + 0.02)], 0.255, "X", color="Black"))
for y in (-0.87, -1.07, -1.27):
    mag.add(box((2 * W + 0.03, 0.07, 0.26), (0, y, -0.62), "Black"))

# --- feed lips and back wall, round the top two rounds
for lip in both(prism([(-1.46, -0.3), (-1.46, -0.17), (-1.18, -0.17), (-1.06, -0.3)], 0.018, "X", (W - 0.015, 0, 0), "Black")):
    mag.add(lip)
mag.add(box((0.2, 0.025, 0.13), (0, -1.44, -0.24), "Black"))
for x, z in ((0.042, -0.2), (-0.044, -0.245)):
    mag.add(lathe([(0.052, -1.425), (0.05, -1.05), (0.034, -0.99), (0.034, -0.92), (0.028, -0.84), (0, -0.73)], 8, "Y",
                  ["Mustard"] * 3 + ["Gray"] * 2).paint("Mustard", lambda c, n: n.y < -0.99).move(x, 0, z))

for piece in g.pieces.values():
    for shell in piece.shells:
        shell.move(0, 0, RISE)
g.finish()

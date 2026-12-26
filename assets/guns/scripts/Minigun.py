"""Handheld minigun, after the M134: six barrels in a ring, a fat round housing with cooling
grooves, a drive motor slung under it, a pistol grip at the rear, a carry handle across the
top, and an olive ammo box on the left with a short brass belt.

Everything here is modeled around the spin axis at x = 0 and shifted by GUN_X at the very
end, because the ammo box makes the size box lopsided.

Along the length: grip -2.4, housing -1.78 to -0.3, carry handle across it at -1.15, belt and
box around -0.78, spinning cluster -0.42 to 2.65 with clamp discs at 1.1 and 2.3.
"""

from gunkit import *

GUN_X = 0.175  # x of the spin axis in the size box
AXIS = 0.13  # and its height

# housing
R = 0.28  # radius of the receiver, the plain part with the openings
NOSE_R, NOSE_Y = 0.3, -0.3
POCKET_R, POCKET_Y = 0.262, -0.435  # the hollow in the nose that the hub turns in

# spinning cluster
HUB_R, HUB_Y = 0.235, -0.42
RING, BARREL_R, MUZZLE_R = 0.172, 0.05, 0.063  # RING is from the axis to a barrel's center
DISCS = (1.1, 2.3)

# belt and box; rounds point forward and are centered on FEED_Y
FEED_Y = -0.78
FEED_X = -0.4  # outer face of the feeder
ROUND_R, ROUND_L = 0.045, 0.42
BELT = [  # (x, z) of each round, from the innermost one down to the box
    (-0.225, AXIS), (-0.325, AXIS), (-0.424, AXIS - 0.012), (-0.497, AXIS - 0.08),
    (-0.52, AXIS - 0.178), (-0.515, AXIS - 0.278), (-0.505, AXIS - 0.375),
]
BOX_X, BOX_Y, BOX_Z = (-0.65, -0.17), (FEED_Y - 0.3, FEED_Y + 0.3), (-0.72, -0.21)
MOUTH_X = (-0.61, -0.25)  # opening in the top of the box

HANDLE_Y, HANDLE_Z = -1.15, 0.69
GRIP_Y = -2.4


def octagon(hx, hz, c, y=0.0, x=0.0, z=0.0):
    """Rectangle with cut corners, facing Y. For lofts along the barrels."""
    pts = [(hx, -hz + c), (hx, hz - c), (hx - c, hz), (-hx + c, hz), (-hx, hz - c), (-hx, -hz + c), (-hx + c, -hz), (hx - c, -hz)]
    return [(x + u, y, z + v) for u, v in pts]


def outline(x, y, z, c):
    """Cut-cornered rectangle facing Z, between x[0], x[1] and y[0], y[1]."""
    hx, hy = (x[1] - x[0]) / 2, (y[1] - y[0]) / 2
    return [(sum(x) / 2 + u, sum(y) / 2 + v, z) for u, _, v in octagon(hx, hy, c)]


def cartridge(x, z, length=ROUND_L):
    b = FEED_Y - length / 2
    profile = [(1, 0), (1, 0.6), (0.62, 0.68), (0.55, 0.85), (0, 1)]
    return lathe([(ROUND_R * r, b + length * t) for r, t in profile], 6, "Y", "Mustard").move(x, 0, z)


def stud(r, h, angle, radius, y, color):
    """A bolt head on the housing, `angle` degrees up from its right side."""
    return lathe([(r, radius - 0.02), (r, radius + h * 0.6), (r * 0.6, radius + h)], 6, "X", color).move(0, y, 0).rotate("Y", -angle).move(0, 0, AXIS)


g = Gun("Minigun")
g.point("Grip", (GUN_X, GRIP_Y, -0.16))
g.point("LeftHand", (GUN_X, HANDLE_Y, HANDLE_Z))
g.point("Muzzle", (GUN_X, 2.65, AXIS))

# ---------------------------------------------------------------------- Body
body = g.piece("Body")

# housing: motor end with cooling grooves, flange, receiver, nose, and the pocket in it
profile = [(0.16, -1.78), (0.23, -1.74), (0.26, -1.7)]
colors = ["Gray", "Gray"]
for y in (-1.6, -1.49, -1.38, -1.27):
    profile += [(0.26, y - 0.03), (0.225, y - 0.02), (0.225, y + 0.02), (0.26, y + 0.03)]
    colors += ["Gray", "Black", "Black", "Black"]
profile += [(0.26, -1.2), (0.295, -1.19), (0.295, -1.11), (R, -1.1), (R, -0.47), (NOSE_R, -0.45), (NOSE_R, NOSE_Y - 0.02),
            (NOSE_R - 0.02, NOSE_Y), (POCKET_R, NOSE_Y), (POCKET_R, POCKET_Y)]
colors += ["Gray", "Black", "Black", "Black", "Gray", "Black", "Black", "Black", "Black", "Black", "Black"]
housing = lathe(profile, 16, "Y", colors).move(0, 0, AXIS)

# feeder on the left: a frame around the belt's way in, which goes on into the housing
rect = lambda hz, hy: [(-hy, -hz), (hy, -hz), (hy, hz), (-hy, hz)]
cut(housing, box((0.2, 0.48, 0.18), (-0.25, FEED_Y, AXIS), "Black"))
frame = hollow_prism(rect(0.125, 0.27), rect(0.072, 0.225), 0.2, "X", (FEED_X + 0.1, FEED_Y, AXIS), "Black")
frame.paint("Gray", lambda c, n: abs(c.y - FEED_Y) > 0.26 or abs(c.z - AXIS) > 0.12)
body.add(frame)

# ejection chute, low on the right
CHUTE_TILT, CHUTE_OUT, CHUTE_Y = 38, 0.32, -0.8
cut(housing, box((0.2, 0.32, 0.12), (0.27, CHUTE_Y, 0), "Black").rotate("Y", CHUTE_TILT).move(0, 0, AXIS))
body.add(housing)
chute = hollow_prism(rect(0.075, 0.185), rect(0.045, 0.15), 0.12, "X", (CHUTE_OUT - 0.06, CHUTE_Y, 0), "Black")
body.add(chute.rotate("Y", CHUTE_TILT).move(0, 0, AXIS))
a = math.radians(CHUTE_TILT)
g.point("Eject", (GUN_X + CHUTE_OUT * math.cos(a), CHUTE_Y, AXIS - CHUTE_OUT * math.sin(a)))

for y in (-1.02, -0.56):  # bolts along the receiver
    for angle in (12, 50, 130):
        body.add(stud(0.03, 0.016, angle, R * 0.985, y, "Steel"))

# carry handle: a ribbed bar across the gun, so a hand at the hip can hold it, on two posts
# that stand on the flange either side
for side in (-1, 1):
    body.add(loft([[(side * x + sx * 0.032, HANDLE_Y + sy * w, z) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
                   for z, x, w in ((AXIS + 0.12, 0.215, 0.065), (0.42, 0.262, 0.06), (0.6, 0.262, 0.05), (0.75, 0.25, 0.045))], "Gray")
             .bevel(0.015, where=lambda c, d: c.z > 0.3))
body.add(lathe([(0.04, -0.245), (0.04, -0.21), (0.055, -0.195), (0.048, -0.13), (0.055, -0.065), (0.048, 0), (0.055, 0.065), (0.048, 0.13), (0.055, 0.195), (0.04, 0.21), (0.04, 0.245)],
               8, "X", "Black", phase=0.5).move(0, HANDLE_Y, HANDLE_Z))

# drive motor under the housing, on a saddle
MOTOR_X, MOTOR_Z = 0.09, AXIS - 0.37
body.add(lathe([(0.06, -1.76), (0.11, -1.75), (0.13, -1.72), (0.13, -1.64), (0.12, -1.63), (0.12, -1.27), (0.13, -1.26), (0.13, -1.16), (0.08, -1.13)],
               12, "Y", ["Black", "Black", "Black", "Black", "Gray", "Black", "Black", "Black"]).move(MOTOR_X, 0, MOTOR_Z))
body.add(box((0.15, 0.26, 0.24), (MOTOR_X - 0.02, -1.45, MOTOR_Z + 0.12), "Black"))

# rear frame, from the housing to over the hand
body.add(loft([octagon(w, h, 0.03, y, 0, z) for y, z, w, h in (
    (-1.74, 0.15, 0.11, 0.13), (-1.86, 0.15, 0.11, 0.13), (-1.94, 0.165, 0.085, 0.09), (-2.52, 0.165, 0.085, 0.09), (-2.65, 0.14, 0.07, 0.055))], "Gray"))
body.add(box((0.1, 0.3, 0.05), (0, -2.12, 0.265), "Black", bevel=0.015))  # control box
body.add(box((0.05, 0.07, 0.03), (0, -2.05, 0.295), "Steel"))  # and its switch

# grip, guard and trigger
body.add(loft([[(x, GRIP_Y + y0 + y, z) for x, _, y in octagon(w, d, 0.045)]
               for z, y0, d, w in ((0.1, 0.06, 0.13, 0.08), (0.0, 0.045, 0.11, 0.08), (-0.2, 0.0, 0.115, 0.088), (-0.42, -0.07, 0.12, 0.088), (-0.47, -0.085, 0.105, 0.075))], "Black"))
body.add(prism([(-2.42, -0.44), (-2.0, -0.44), (-1.8, -0.28), (-1.66, -0.12), (-1.66, -0.06), (-1.72, -0.06), (-1.84, -0.255), (-2.02, -0.395), (-2.42, -0.395)], 0.09, "X", color="Gray"))
body.add(prism([(-2.25, 0.09), (-2.17, 0.09), (-2.18, 0.0), (-2.15, -0.09), (-2.18, -0.09), (-2.24, 0.0)], 0.045, "X", color="Steel"))

# cable from the control box's side of the frame down to the motor
body.add(tube([(0.07, -2.0, 0.15), (0.12, -2.0, 0.1), (0.125, -1.97, -0.08), (0.11, -1.89, -0.2), (MOTOR_X, -1.74, MOTOR_Z)], 0.028, 6, color="Black"))

# bracket the box slides onto from the left
body.add(prism([(-0.05, -0.155), (-0.73, -0.155), (-0.73, -0.55), (-0.75, -0.55), (-0.75, -0.115), (-0.05, -0.115)], 0.26, "Y", (0, FEED_Y, 0), "Black")
         .bevel(0.02, where=lambda c, d: abs(d.y) < 0.1 and c.x > -0.12))
for z in (-0.32, -0.6):
    body.add(lathe([(0.035, -0.125), (0.035, -0.105), (0.02, -0.097)], 6, "X", "Steel").move(0, FEED_Y, z))

# ------------------------------------------------------------------- Barrels
# Built from sixths, so that it looks the same every 60 degrees.
barrels = g.piece("Barrels", pivot=(GUN_X, HUB_Y, AXIS), turn=("Y", 60))
cluster = [lathe([(HUB_R - 0.03, HUB_Y), (HUB_R, HUB_Y + 0.03), (HUB_R, -0.16), (HUB_R - 0.035, -0.12)], 12, "Y", ["Black", "Gray", "Gray"], phase=0.5)]
for i in range(6):
    cluster.append(lathe([(BARREL_R, -0.18), (BARREL_R, 2.42), (MUZZLE_R, 2.44), (MUZZLE_R, 2.65), (0.036, 2.65), (0.036, 2.52)],
                         12, "Y", ["Gray", "Steel", "Steel", "Steel", "Black"]).move(0, 0, RING).rotate("Y", 60 * i))
cluster.append(lathe([(0.045, -0.18), (0.045, DISCS[0])], 6, "Y", "Black"))  # drive shaft


def lobes(y, inset):
    """Clamp disc outline: flat over each barrel, notched between them."""
    ring = []
    for i in range(6):
        for degrees, r in ((-17, 0.255), (17, 0.255), (30, 0.205)):
            t = math.radians(90 + 60 * i + degrees)
            ring.append(((r - inset) * math.cos(t), y, (r - inset) * math.sin(t)))
    return ring


for y in DISCS:
    cluster.append(loft([lobes(y - 0.07, 0.015), lobes(y - 0.055, 0), lobes(y + 0.055, 0), lobes(y + 0.07, 0.015)], "Black"))
    cluster.append(lathe([(0.06, y - 0.09), (0.06, y + 0.09), (0.04, y + 0.105)], 6, "Y", "Steel"))
for shell in cluster:
    barrels.add(shell.move(0, 0, AXIS))

# ------------------------------------------------------------------ Magazine
mag = g.piece("Magazine", pivot=(GUN_X + FEED_X, FEED_Y, AXIS), via=(-0.6, 0, 0), move=(-0.6, 0, -1))
for x, z in BELT:
    mag.add(cartridge(x, z))
strap = []  # links: one black strap threaded along the rounds
for i, (x, z) in enumerate(BELT):
    p, q = Vector(BELT[max(i - 1, 0)]), Vector(BELT[min(i + 1, len(BELT) - 1)])
    t = (q - p).normalized()
    n = Vector((-t.y, t.x)) * 0.036
    strap.append([(x + k * n.x, FEED_Y - 0.1 + y, z + k * n.y) for k, y in ((1, -0.06), (1, 0.06), (-1, 0.06), (-1, -0.06))])
mag.add(loft(strap, "Black"))

mouth_y = (BOX_Y[0] + 0.04, BOX_Y[1] - 0.04)
inset = lambda r, d: (r[0] + d, r[1] - d)
STEP = 0.012  # the sides sit this far in from the rim and base
can = loft([
    outline(inset(BOX_X, 0.03), inset(BOX_Y, 0.03), BOX_Z[0], 0.03), outline(BOX_X, BOX_Y, BOX_Z[0] + 0.03, 0.04),
    outline(inset(BOX_X, STEP), inset(BOX_Y, STEP), BOX_Z[0] + 0.05, 0.04), outline(inset(BOX_X, STEP), inset(BOX_Y, STEP), BOX_Z[1] - 0.075, 0.04),
    outline(BOX_X, BOX_Y, BOX_Z[1] - 0.06, 0.04), outline(BOX_X, BOX_Y, BOX_Z[1], 0.04),
    outline(MOUTH_X, mouth_y, BOX_Z[1], 0.02), outline(MOUTH_X, mouth_y, BOX_Z[1] - 0.12, 0.02),
], "Olive")
can.paint("Black", lambda c, n: BOX_Z[1] - 0.13 < c.z < BOX_Z[1] - 0.02 and MOUTH_X[0] - 0.005 < c.x < MOUTH_X[1] + 0.005 and mouth_y[0] - 0.005 < c.y < mouth_y[1] + 0.005)
mag.add(can)
mid = sum(BOX_X) / 2
for z in (BOX_Z[0] + 0.14, BOX_Z[1] - 0.2):  # ribs on the left, back and front
    mag.add(box((0.03, 0.46, 0.05), (BOX_X[0] + 0.018, FEED_Y, z), "Olive"))
    for k in (-1, 1):
        mag.add(box((0.34, 0.03, 0.05), (mid, FEED_Y + k * 0.283, z), "Olive"))
mag.add(box((0.03, 0.14, 0.085), (BOX_X[0] + 0.018, FEED_Y, BOX_Z[1] - 0.122), "Black"))  # latch
for x in (-0.415, -0.325):  # top layer of rounds
    mag.add(cartridge(x, BOX_Z[1] - 0.075))

# onto the size box
for p in g.pieces.values():
    for shell in p.shells:
        shell.move(x=GUN_X)
g.finish()

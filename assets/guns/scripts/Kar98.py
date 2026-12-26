"""Bolt-action rifle: full wood stock, turned-down bolt handle, scope on high mounts.

Lengths are the real rifle's at 5 studs per meter. Everything is built with the bore at
x = 0, then moved left by BORE_X at the end: the bolt handle sticks out on the right only,
so the bore can't be in the middle of the size box.
"""
from gunkit import *

BORE_X = -0.065
BORE = 0.15  # height of the barrel and of the bolt's axis
SCOPE = 0.462  # height of the scope's axis. The raised bolt handle must fit under it

# Along the gun, from the muzzle back.
MUZZLE = 2.775
STOCK_TIP = 2.42
FRONT_BAND, REAR_BAND = 2.29, 1.50
HANDGUARD_BACK = 0.46
RING_FRONT = 0.0  # receiver: the ring, the loading opening, then the bridge
OPEN_FRONT, OPEN_BACK = -0.30, -0.89
RECEIVER_BACK = -1.06
HANDLE = -1.12  # root of the bolt handle
TRIGGER = -1.12
GRIP = -1.43
BUTT = -2.775

BOLT_FRONT = -0.28  # just inside the ring when closed
BOLT_TRAVEL = 0.60  # leaves the whole opening clear

g = Gun("Kar98")
g.point("Grip", (BORE_X, GRIP, -0.075))
g.point("LeftHand", (BORE_X, 0.45, -0.07))
g.point("Muzzle", (BORE_X, MUZZLE, BORE))
g.point("Eject", (BORE_X + 0.08, (OPEN_FRONT + OPEN_BACK) / 2, BORE + 0.08))

body = g.piece("Body")

# ------------------------------------------------------------------ wood


def section(y, top, bottom, half, edge=0.02, belly=0.07):
    """One slice of the stock. `edge` rounds its top corners, `belly` its bottom."""
    right = [
        (0.55 * half if edge > 0.03 else half - edge, top),
        (half, top - edge),
        (half, bottom + belly),
        (0.78 * half, bottom + 0.3 * belly),
        (0.36 * half, bottom),
    ]
    return [(x, y, z) for x, z in right] + [(-x, y, z) for x, z in reversed(right)]


# The stock, from the tip to the butt: y, top, bottom, half width, edge, belly.
stock = loft([section(*s) for s in (
    (STOCK_TIP - 0.02, 0.150, 0.030, 0.092),
    (REAR_BAND, 0.150, 0.000, 0.108),
    (0.45, 0.140, -0.055, 0.130),
    (-0.25, 0.092, -0.120, 0.160),
    (-1.01, 0.092, -0.130, 0.160),
    (-1.07, 0.045, -0.130, 0.152),  # steps down behind the receiver
    (-1.30, 0.045, -0.145, 0.116, 0.05, 0.08),  # wrist
    (-1.42, 0.028, -0.185, 0.112, 0.07, 0.09),
    (-1.53, 0.008, -0.268, 0.114, 0.08, 0.10),  # half pistol grip
    (-1.64, 0.010, -0.292, 0.120, 0.08, 0.10),
    (-1.80, 0.020, -0.284, 0.128, 0.08, 0.10),  # comb
    (BUTT + 0.05, -0.070, -0.560, 0.150, 0.06, 0.09),
)], "Brown")
# Inlet for the receiver, and the magazine well below the loading opening.
well_length = OPEN_FRONT - OPEN_BACK
well_y = (OPEN_FRONT + OPEN_BACK) / 2
cut(stock, box((0.20, 1.02, 0.20), (0, RECEIVER_BACK + 0.515, 0.13)), color="Black")
cut(stock, box((0.156, well_length + 0.01, 0.30), (0, well_y, 0.05)), color="Black")
body.add(stock)

# Handguard, on top of the barrel between the rear sight and the front band.
half_round = [(0.092, 0.0), (0.086, 0.045), (0.050, 0.085), (-0.050, 0.085), (-0.086, 0.045), (-0.092, 0.0)]
body.add(loft([
    [(x * s, y, BORE - 0.01 + z * s) for x, z in half_round]
    for y, s in ((HANDGUARD_BACK, 1.08), (REAR_BAND, 1.0), (FRONT_BAND, 0.88))
], "Brown"))

# ------------------------------------------------------- bands, butt plate


def band(y, length, half, top, bottom):
    """A metal band around the stock and the handguard. Its edges are beveled on the
    side the player sees, the back."""
    right = [(0.55 * half, top), (half, top - 0.055), (half, bottom + 0.06), (0.5 * half, bottom)]
    outline = [(z, x) for x, z in right] + [(z, -x) for x, z in reversed(right)]
    return prism(outline, length, "Y", (0, y, 0), "Gray").bevel(0.01, where=lambda m, d: abs(d.y) < 0.5 and m.y < y)


body.add(band(REAR_BAND, 0.09, 0.124, 0.250, -0.014))
body.add(band(FRONT_BAND, 0.09, 0.115, 0.243, 0.010))
# Nose cap over the stock's tip.
body.add(loft([
    section(FRONT_BAND + 0.03, 0.160, 0.018, 0.104),
    section(STOCK_TIP - 0.01, 0.160, 0.018, 0.102),
    section(STOCK_TIP, 0.150, 0.028, 0.092),
], "Gray"))
# Band springs, along the right side behind each band.
for y, half in ((REAR_BAND, 0.111), (FRONT_BAND, 0.099)):
    body.add(box((0.016, 0.22, 0.03), (half, y - 0.14, 0.085), "Black"))
# Sling loop under the rear band.
body.add(tube([(0, REAR_BAND, 0.0), (0.0, REAR_BAND + 0.02, -0.055), (0, REAR_BAND - 0.10, -0.055), (0, REAR_BAND - 0.08, 0.0)], 0.014, 4, color="Black"))

plate = loft([
    section(BUTT + 0.06, -0.062, -0.566, 0.155, 0.06, 0.09),
    section(BUTT + 0.015, -0.064, -0.575, 0.155, 0.06, 0.09),
    section(BUTT, -0.076, -0.563, 0.143, 0.06, 0.09),
], "Gray")
body.add(plate)
# Disc and sling slot in the butt, on both sides.
body.add(cylinder(0.045, 0.300, "X", 8, (0, -2.22, -0.20), "Gray"))
body.add(box((0.292, 0.17, 0.05), (0, -2.02, -0.13), "Black"))

# ---------------------------------------------------------------- barrel

# Only the parts that show: in front of the stock, and under the rear sight.
body.add(lathe([
    (0.052, FRONT_BAND - 0.1), (0.052, MUZZLE - 0.012), (0.044, MUZZLE),
    (0.028, MUZZLE), (0.026, MUZZLE - 0.10),
], 10, "Y", "Black").move(z=BORE))
body.add(lathe([(0.088, RING_FRONT - 0.05), (0.088, 0.06), (0.066, 0.13), (0.066, HANDGUARD_BACK + 0.05)], 10, "Y", "Black").move(z=BORE))
# Cleaning rod.
body.add(cylinder(0.022, 0.22, "Y", 6, (0, STOCK_TIP + 0.06, BORE - 0.082), "Steel"))

# Front sight: base, blade and hood.
SIGHT = 2.655
body.add(box((0.062, 0.17, 0.05), (0, SIGHT, BORE + 0.06), "Black"))
body.add(prism([(SIGHT - 0.05, 0), (SIGHT + 0.03, 0), (SIGHT + 0.01, 0.055), (SIGHT - 0.01, 0.055)], 0.018, "X", (0, 0, BORE + 0.08), "Steel"))
body.add(pipe(0.058, 0.044, 0.13, "Y", 8, (0, SIGHT, BORE + 0.118), "Gray", phase=0.5))

# Rear sight: base and sloping leaf, under the scope's front end.
body.add(prism([(0.10, 0), (0.44, 0), (0.44, 0.035), (0.34, 0.05), (0.10, 0.03)], 0.11, "X", (0, 0, BORE + 0.055), "Black"))
body.add(prism([(0.09, 0.055), (0.40, 0.030), (0.40, 0.050), (0.09, 0.080)], 0.075, "X", (0, 0, BORE + 0.055), "Gray"))
body.add(box((0.125, 0.045, 0.04), (0, 0.22, BORE + 0.112), "Black"))

# -------------------------------------------------------------- receiver

R = 0.120
arc = [(R * math.sin(math.radians(a)), R * math.cos(math.radians(a))) for a in (90, 60, 30, 0, -30, -60, -90)]
outline = arc + [(-R, -0.14), (R, -0.14)]
receiver = prism([(z, x) for x, z in outline], RING_FRONT - RECEIVER_BACK, "Y", (0, (RING_FRONT + RECEIVER_BACK) / 2, BORE), "Gray")
cut(
    receiver,
    # The hole the bolt runs in, and the chamber in front of it.
    cylinder(0.088, 1.2, "Y", 12, (0, -0.21 - 0.6, BORE), "Black"),
    cylinder(0.055, 0.30, "Y", 8, (0, -0.21, BORE), "Black"),
    # Loading opening: down to the bolt's axis on the right, a low wall on the left.
    prism([(0.005, 0.2), (0.3, 0.2), (0.3, -0.2), (0.045, -0.2), (0.045, 0.02), (0.005, 0.02)],
          well_length, "Y", (0, well_y, BORE), "Gray"),
    # Magazine well.
    box((0.144, well_length - 0.004, 0.40), (0, well_y, BORE - 0.15), "Black"),
)
body.add(receiver)
# Follower at the bottom of the well, with the ridge that staggers the rounds.
body.add(box((0.15, well_length, 0.03), (0, well_y, BORE - 0.155), "Steel"))
body.add(box((0.05, well_length - 0.03, 0.03), (-0.035, well_y, BORE - 0.130), "Steel"))
# Tang, behind the receiver and under the bolt.
body.add(box((0.13, 0.34, 0.05), (0, RECEIVER_BACK - 0.13, 0.032), "Gray"))

# Floor plate, trigger guard and trigger.
body.add(box((0.17, 0.66, 0.05), (0, -0.60, -0.131), "Gray").bevel(0.014, where=lambda m, d: m.z < -0.14))
body.add(hollow_prism(
    [(-0.90, -0.12), (-0.94, -0.24), (-1.00, -0.285), (-1.16, -0.285), (-1.25, -0.24), (-1.36, -0.13)],
    [(-0.94, -0.11), (-0.968, -0.225), (-1.01, -0.257), (-1.15, -0.257), (-1.225, -0.22), (-1.29, -0.11)],
    0.075, "X", color="Gray"))
body.add(prism([(TRIGGER + 0.03, -0.10), (TRIGGER + 0.012, -0.18), (TRIGGER + 0.035, -0.238), (TRIGGER + 0.012, -0.242), (TRIGGER - 0.022, -0.185), (TRIGGER - 0.02, -0.10)], 0.035, "X", color="Black"))

# ----------------------------------------------------------------- scope

# One spun shell: (radius, y) from the lens in the eyepiece to the one in front.
TUBE = 0.066
EYE_END, FRONT_END = -1.27, 0.24
body.add(lathe([
    (0.070, EYE_END + 0.03), (0.076, EYE_END), (0.090, EYE_END), (0.090, -1.20), (0.090, -1.14), (0.090, -1.10), (TUBE, -1.03),
    (TUBE, -0.08), (0.092, 0.00), (0.092, FRONT_END), (0.076, FRONT_END), (0.070, FRONT_END - 0.05),
], 12, "Y", "Black").move(z=SCOPE)
    .paint("Gray", lambda c, n: -1.20 < c.y < -1.14)  # grip ring on the eyepiece
    .paint("Steel", lambda c, n: abs(n.y) > 0.99 and abs(c.x) < 0.01 and abs(c.z - SCOPE) < 0.01))
# Elevation drum on top.
body.add(lathe([(0.052, 0.04), (0.052, 0.080), (0.042, 0.082), (0.042, 0.575 - SCOPE)], 8, "Z", ["Gray", "Gray", "Black"]).move(0, -0.52, SCOPE))

# Mounts: a foot on the receiver, a post, and a ring around the tube.
for y in (-0.17, -0.975):
    body.add(loft([
        [(sx * x, y + sy * l, z) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        for x, l, z in ((0.075, 0.075, BORE + 0.085), (0.070, 0.070, BORE + 0.140), (0.036, 0.040, BORE + 0.165), (0.036, 0.040, SCOPE - 0.05))
    ], "Black"))
    body.add(cylinder(0.082, 0.075, "Y", 12, (0, y, SCOPE), "Gray"))
    body.add(box((0.205, 0.045, 0.035), (0, y, SCOPE), "Black"))  # clamp screw

# ------------------------------------------------------------------ bolt

# Turning -90 degrees about Y takes what points right (+X) up to +Z.
bolt = g.piece("Bolt", pivot=(BORE_X, HANDLE, BORE), turn=("Y", -90), move=(0, -BOLT_TRAVEL, 0))

# Body, handle collar, shroud and cocking piece in one spun shell.
bolt.add(lathe([
    (0.040, BOLT_FRONT - 0.03), (0.050, BOLT_FRONT), (0.068, BOLT_FRONT - 0.015), (0.068, HANDLE + 0.045),
    (0.080, HANDLE + 0.040), (0.080, HANDLE - 0.10), (0.050, HANDLE - 0.13), (0.050, HANDLE - 0.24),
], 10, "Y", ["Black", "Steel", "Steel", "Steel", "Steel", "Gray", "Gray"]).move(z=BORE))
# Extractor, the long claw on the right side.
bolt.add(box((0.02, 0.40, 0.040), (0.067, BOLT_FRONT - 0.225, BORE), "Gray"))
# Safety, on top of the shroud.
bolt.add(box((0.022, 0.05, 0.07), (0, HANDLE - 0.075, BORE + 0.095), "Black"))
# Handle: out to the right, then down past the stock to the knob.
KNOB = (0.235, HANDLE - 0.03, BORE - 0.205)
bolt.add(tube([(0.04, HANDLE, BORE), (0.145, HANDLE, BORE - 0.005), (0.195, HANDLE - 0.01, BORE - 0.06), KNOB], 0.030, 6, color="Steel"))
bolt.add(sphere(0.055, 8, 6, "Z", KNOB, "Steel"))

for piece in (body, bolt):
    for shell in piece.shells:
        shell.move(x=BORE_X)

g.finish()

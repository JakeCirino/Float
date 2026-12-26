"""SemiShotgun: a Benelli M4 with its collapsible stock pulled out.

All black, so Gray separates the metal (receiver, magazine tube, gas block, stock tube)
from the Black plastic (handguard, grip, stock), and only the bolt is bright.
The receiver is a real hollow tube. Its right wall has the ejection port and a slot for
the bolt handle, and its floor has the loading port, which leads into the magazine tube.

Along the gun, from the muzzle back (Y):
    2.52 muzzle, 2.38 front sight, 2.2 magazine cap, 1.45 to 1.64 gas block,
    0.32 to 1.45 handguard, -1.0 to 0.32 receiver, 0.17 breech, -0.72 trigger,
    -0.9 to -1.35 pistol grip, -1.0 to -2.52 stock
"""

from gunkit import *

g = Gun("SemiShotgun")

FRONT, REAR = g.size[1] / 2, -g.size[1] / 2
TOP, BOTTOM = g.size[2] / 2, -g.size[2] / 2
HALF = g.size[0] / 2

BORE = 0.295  # height of the barrel and bolt
BARREL_R = 0.075
TUBE = 0.11  # height of the magazine tube
TUBE_R, SHELL_R = 0.088, 0.074  # outside, and the hole the shells go down
MAG_CAP = 2.2

RECEIVER = (-1.0, 0.32)  # back and front
SIDE = 0.115  # half its width
BREECH = 0.17  # back of the chamber, and front of the ejection port
PORT = (-0.27, BREECH)
SLOT_END = -0.56  # the handle's slot runs from the port back to here
LOADING = (-0.34, 0.24)  # the loading port, in the underside
TRAVEL = -0.45
HANDLE = -0.05  # the bolt handle at rest

HANDGUARD = (0.32, 1.45)
STOCK_TUBE = 0.2  # height of the stock's tube

g.point("Grip", (0, -1.1, -0.27))
g.point("LeftHand", (0, 0.85, -0.02))
g.point("Muzzle", (0, FRONT, BORE))
g.point("Eject", (SIDE, (PORT[0] + PORT[1]) / 2, BORE))


def across(half):
    """A cross-section for prisms along Y, from the (x, z) points of its right half."""
    return [(z, x) for x, z in half] + [(z, -x) for x, z in reversed(half)]


def along(start, end):
    """Middle and length of a span."""
    return (start + end) / 2, end - start


body = g.piece("Body")

# ---------------------------------------------------------------- receiver

# The shell of the receiver, open at both ends, with the ports cut through its walls.
mid, length = along(*RECEIVER)
receiver = hollow_prism(
    across([(0.085, -0.02), (SIDE, 0.015), (SIDE, 0.35), (0.068, 0.412)]),
    across([(0.08, 0.0), (0.095, 0.02), (0.095, 0.342), (0.062, 0.39)]),
    length, "Y", (0, mid, 0), "Gray")
port_mid, port_length = along(*PORT)
slot_mid, slot_length = along(SLOT_END, PORT[0] + 0.05)
load_mid, load_length = along(*LOADING)
cut(receiver,
    box((0.1, port_length, 0.155), (0.12, port_mid, 0.2925)),
    box((0.1, slot_length, 0.075), (0.12, slot_mid, 0.29)),
    box((0.158, load_length, 0.1), (0, load_mid, -0.02)),
    color="Black")
inside = lambda c, n: abs(c.x) < 0.0955 and -0.001 < c.z < 0.391 and abs(n.y) < 0.5
body.add(receiver.paint("Black", inside))

# Its front and rear walls.
body.add(prism(across([(0.075, -0.012), (0.107, 0.018), (0.107, 0.346), (0.066, 0.401)]), 0.04, "Y", (0, 0.295, 0), "Black"))
body.add(prism(across([(0.075, -0.04), (0.1, -0.015), (0.1, 0.33), (0.06, 0.385)]), 0.1, "Y", (0, RECEIVER[0] + 0.015, 0), "Black"))

# Shell lifter, raised as when loading: the floor under the bolt, over the loading port.
body.add(prism([(-0.37, 0.185), (-0.37, 0.2), (0.12, 0.2), (0.14, 0.185)], 0.174, "X", color="Gray")
         .paint("Black", lambda c, n: n.z < 0.1))
# Trigger group, which closes off the rear of the loading port.
body.add(box((0.18, 0.5, 0.17), (0, -0.63, 0.1), "Black"))

# Trigger housing under the receiver, sloping up toward the loading port.
body.add(prism([(-0.36, -0.01), (-0.42, -0.05), (-0.99, -0.05), (-0.99, -0.01)], 0.15, "X", color="Black"))
# Trigger guard.
body.add(hollow_prism(
    [(-0.40, -0.03), (-0.45, -0.13), (-0.53, -0.18), (-0.8, -0.18), (-0.92, -0.13), (-0.94, -0.03)],
    [(-0.45, -0.035), (-0.48, -0.115), (-0.54, -0.15), (-0.79, -0.15), (-0.88, -0.115), (-0.9, -0.035)],
    0.07, "X", color="Black"))
# Trigger.
body.add(prism([(-0.66, -0.045), (-0.68, -0.09), (-0.655, -0.14), (-0.68, -0.14), (-0.715, -0.09), (-0.72, -0.045)], 0.035, "X", color="Gray"))

# Bolt release, a button on the right below the port, and the carrier latch by the guard.
body.add(cylinder(0.026, 0.04, "X", 6, (SIDE + 0.005, -0.02, 0.15), "Black"))
body.add(box((0.03, 0.13, 0.03), (0.08, -0.45, -0.042), "Gray"))
# Trigger group pins and the safety, right through the gun.
for y, z, r in ((-0.42, 0.07, 0.018), (-0.88, 0.07, 0.024)):
    body.add(cylinder(r, 2 * SIDE + 0.02, "X", 6, (0, y, z), "Black"))
# A raised panel on the blank left side.
body.add(prism([(-0.93, 0.19), (-0.9, 0.16), (0.2, 0.16), (0.25, 0.21), (0.25, 0.29), (0.22, 0.32), (-0.9, 0.32), (-0.93, 0.29)],
               0.02, "X", (-SIDE, 0, 0), "Black"))

# Top rail: a base and a row of teeth.
RAIL, TEETH = (-0.7, 0.28), 9
mid, length = along(*RAIL)
body.add(prism(across([(0.045, 0.4), (0.045, 0.44)]), length, "Y", (0, mid, 0), "Black"))
pitch = length / TEETH
for i in range(TEETH):
    body.add(prism(across([(0.068, 0.43), (0.05, 0.468)]), pitch * 0.55, "Y",
                   (0, RAIL[0] + pitch * (i + 0.5), 0), "Black"))

# Ghost ring rear sight between two ears.
SIGHT = -0.84
body.add(prism([(-0.1, 0.4), (-0.09, 0.45), (0.09, 0.45), (0.1, 0.4)], 0.15, "X", (0, SIGHT, 0), "Black"))
body.add(pipe(0.046, 0.027, 0.035, "Y", 8, (0, SIGHT, 0.49), "Gray"))
for s in (-1, 1):
    body.add(prism([(-0.08, 0.44), (-0.035, TOP), (0.035, TOP), (0.08, 0.44)], 0.02, "X", (s * 0.066, SIGHT, 0), "Black"))

# ------------------------------------------------------- barrel and magazine

# Barrel, with an open chamber at the back and an open muzzle.
body.add(lathe(
    [(0, BREECH + 0.09), (0.066, BREECH + 0.09), (0.066, BREECH), (0.089, BREECH), (BARREL_R, BREECH + 0.12),
     (BARREL_R, FRONT), (0.052, FRONT), (0.052, FRONT - 0.2), (0, FRONT - 0.2)],
    10, "Y", ["Black", "Black", "Steel", "Gray", "Black", "Gray", "Black", "Black"]).move(0, 0, BORE))

# Magazine tube, open at the back with its follower in sight, and its cap.
body.add(lathe(
    [(0, 0.255), (SHELL_R, 0.255), (SHELL_R, 0.2), (TUBE_R, 0.2), (TUBE_R, MAG_CAP - 0.15)],
    10, "Y", ["Gray", "Black", "Gray", "Gray"]).move(0, 0, TUBE))
body.add(lathe([(TUBE_R + 0.012, MAG_CAP - 0.17), (TUBE_R + 0.012, MAG_CAP - 0.03), (0.07, MAG_CAP)], 10, "Y", "Black").move(0, 0, TUBE))

# Gas block between the two, with the twin pistons' plugs facing forward.
body.add(prism(across([(0.06, 0.12), (0.115, 0.17), (0.115, 0.25), (0.06, 0.385)]), 0.2, "Y", (0, 1.53, 0), "Gray"))
for s in (-1, 1):
    body.add(cylinder(0.036, 0.1, "Y", 6, (s * 0.075, 1.66, 0.205), "Black"))

# Clamp around the barrel and tube.
body.add(prism(across([(0.065, 0.0), (0.11, 0.06), (0.1, 0.32), (0.05, 0.385)]), 0.07, "Y", (0, 1.93, 0), "Black"))

# Front sight: a tall blade on a ramp.
body.add(prism([(2.24, 0.35), (2.33, 0.42), (2.46, 0.42), (2.49, 0.35)], 0.07, "X", color="Black"))
body.add(prism([(2.35, 0.41), (2.41, 0.535), (2.44, 0.535), (2.44, 0.41)], 0.028, "X", color="Gray"))

# --------------------------------------------------------------- handguard


# Wraps the tube and the sides of the barrel, whose top shows. Fattest near the front.
def guard(y, wide, low, high=0.33):
    half = [(0.6 * wide, low), (wide, low + 0.075), (wide, 0.2), (0.8 * wide, high), (0.55 * wide, high)]
    return [(x, y, z) for x, z in half] + [(-x, y, z) for x, z in reversed(half)]


RIB = 0.012
WIDE = HALF - RIB
body.add(loft([
    guard(HANDGUARD[0] + 0.005, 0.125, 0.005, 0.32), guard(0.42, 0.15, -0.015),
    guard(1.2, WIDE, -0.02), guard(1.36, WIDE, -0.02), guard(HANDGUARD[1], 0.13, 0.01, 0.3)], "Black"))
# Raised grip ribs along each side, and two across the bottom.
for s in (-1, 1):
    for z in (0.085, 0.135, 0.185):
        ribs = box((0.03, 0.82, 0.024), (s * (WIDE - 0.003), 0.86, z), "Gray")
        ribs.deform(lambda v: v - Vector((s * (WIDE - 0.15) * max(0, 1.2 - v.y) / 0.78, 0, 0)))
        body.add(ribs)

# --------------------------------------------------------------- grip, stock


# Pistol grip: raked back, swelling in the palm, flared at the bottom.
def grip(z, front, back, wide):
    y, d = (front + back) / 2, (front - back) / 2
    return [(sx * wide, y + sy * d, z) for sx, sy in
            ((0.45, 1), (1, 0.5), (1, -0.55), (0.5, -1), (-0.5, -1), (-1, -0.55), (-1, 0.5), (-0.45, 1))]


body.add(loft([
    grip(-0.02, -0.87, -1.13, 0.075), grip(-0.13, -0.92, -1.15, 0.08), grip(-0.28, -0.955, -1.23, 0.098),
    grip(-0.42, -1.015, -1.3, 0.09), grip(BOTTOM, -1.05, -1.37, 0.095)], "Black"))
# Ribs on the grip's sides.
for s in (-1, 1):
    for i in range(3):
        z = -0.23 - 0.07 * i
        body.add(box((0.014, 0.13, 0.026), (s * 0.092, -1.09 - 0.03 * i, z), "Gray"))

# Web behind the grip up to the stock's tube, with the tube's nut.
body.add(prism([(-0.98, -0.06), (-1.12, -0.06), (-1.1, 0.12), (-0.98, 0.12)], 0.13, "X", color="Black"))
body.add(cylinder(0.12, 0.09, "Y", 10, (0, -1.06, STOCK_TUBE), "Black"))
# Tube, with the rings it locks into.
body.add(cylinder(0.08, 1.2, "Y", 10, (0, -1.65, STOCK_TUBE), "Gray"))
for y in (-1.24, -1.4):
    body.add(cylinder(0.09, 0.035, "Y", 10, (0, y, STOCK_TUBE), "Black"))

# Stock: a sleeve on the tube, a cheek rest, an open frame down to the toe, and the pad.
body.add(lathe([(0.103, -2.446), (0.103, -1.6), (0.09, -1.56)], 10, "Y", "Black").move(0, 0, STOCK_TUBE))
body.add(loft([[(x, y, z) for x, z in ((-w, 0.24), (w, 0.24), (w, h - 0.03), (w * 0.55, h), (-w * 0.55, h), (-w, h - 0.03))]
               for y, w, h in ((-1.66, 0.08, 0.31), (-1.76, 0.093, 0.355), (-2.453, 0.093, 0.355))], "Black"))
body.add(hollow_prism(
    [(-1.58, 0.16), (-1.58, 0.06), (-1.72, 0.0), (-2.33, -0.35), (-2.475, -0.35), (-2.475, 0.16)],
    [(-1.72, 0.13), (-1.72, 0.105), (-1.8, 0.06), (-2.32, -0.235), (-2.38, -0.235), (-2.38, 0.13)],
    0.1, "X", color="Black"))
body.add(prism([(-2.43, 0.345), (REAR + 0.02, 0.345), (REAR, 0.3), (REAR + 0.015, -0.1), (REAR, -0.36), (REAR + 0.03, -0.39), (-2.43, -0.39)],
               0.2, "X", color="Black").bevel(0.02, where=lambda m, d: abs(m.x) > 0.09))
# A line between the frame and the rubber pad.
body.add(box((0.21, 0.02, 0.69), (0, -2.45, -0.02), "Gray"))

# -------------------------------------------------------------------- bolt

# Round bolt: a head, a neck, and the carrier that the handle is on.
bolt = g.piece("Bolt", move=(0, TRAVEL, 0))
bolt.add(lathe(
    [(0.083, -0.4), (0.083, 0.035), (0.07, 0.05), (0.083, 0.065), (0.083, 0.145), (0.07, 0.158)],
    10, "Y", ["Steel", "Gray", "Gray", "Steel", "Steel"]).move(0, 0, BORE))
# Handle: a shank through the slot and a fat knob outside.
bolt.add(box((0.08, 0.05, 0.045), (0.1, HANDLE, 0.29), "Steel"))
bolt.add(cylinder(0.046, 0.05, "X", 8, (HALF - 0.025, HANDLE, 0.29), "Steel", phase=0.5).bevel(0.01, where=lambda m, d: m.x > HALF - 0.01))

g.finish(smooth_angle=36.5)  # over the 36 degrees between the sides of the barrel and tubes

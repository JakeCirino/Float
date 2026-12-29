"""Harpoon gun: a gas-powered line thrower. A barbed harpoon lies in an open cradle, held by the
breech at its tail and a ring at the muzzle, with its line running back to a reel on the left.

The harpoon and the reel are up where the player sees them in first person: the camera is above
the gun and to its left.

Everything is modeled around the harpoon's axis at x = 0, z = 0, and shifted into the size box at
the very end.

Along the length: butt plate -2.75 to -2.6, gas tank to -1.4, receiver -1.3 to 0.1, breech -0.8 to
0.2, cradle to 1.5, muzzle ring to 1.65, harpoon's tip 2.75.
"""

from gunkit import *

GUN_X, GUN_Z = 0.19, 0.3  # the harpoon's axis in the size box

BREECH = (-0.8, 0.2)
RING = (1.45, 1.65)  # muzzle ring, rear and front
SHAFT_R = 0.05
OUT = 2.4  # how far the harpoon moves to come clear of the ring

GRIP_Y, GRIP_Z = -0.95, -0.72
REEL = Vector((-0.4, -0.2, -0.1))  # low enough to see the harpoon over it in first person
ROPE_R = 0.026
WOUND_R = 0.2
FAIRLEAD = Vector((-0.235, 1.55, 0.06))  # the eye that the line runs through at the muzzle


def octagon(hx, hz, c, y=0.0, x=0.0, z=0.0):
    """Rectangle with cut corners, facing Y. For lofts along the gun."""
    pts = [(hx, -hz + c), (hx, hz - c), (hx - c, hz), (-hx + c, hz), (-hx, hz - c), (-hx, -hz + c), (-hx + c, -hz), (hx - c, -hz)]
    return [(x + u, y, z + v) for u, v in pts]


def level(hx, hy, c, z, y=0.0):
    """The same, facing Z. For the grip."""
    return [(u, y + v, z) for u, _, v in octagon(hx, hy, c)]


g = Gun("HarpoonGun")
g.point("Grip", (GUN_X, GRIP_Y, GUN_Z + GRIP_Z))
g.point("LeftHand", (GUN_X, 0.85, GUN_Z - 0.4))
g.point("Muzzle", (GUN_X, RING[1], GUN_Z))
g.point("Eject", (GUN_X + 0.26, -0.3, GUN_Z))

# ---------------------------------------------------------------------- Body
body = g.piece("Body")

# breech: brass bands on a dark tube, with the hole for the harpoon's tail
rear, front = BREECH
body.add(lathe(
    [(0.1, rear), (0.16, rear + 0.02), (0.185, rear + 0.07), (0.215, rear + 0.08), (0.215, rear + 0.19), (0.185, rear + 0.2),
     (0.185, front - 0.16), (0.215, front - 0.15), (0.215, front - 0.03), (0.195, front), (0.08, front), (0.08, -0.6)],
    16, "Y", ["Gray", "Gray", "Mustard", "Mustard", "Mustard", "Gray", "Mustard", "Mustard", "Mustard", "Mustard", "Black"], phase=0.5,
).paint("Black", lambda c, n: abs(c.y + 0.6) < 0.01))
for i in range(6):  # bolt heads around the front band
    body.add(lathe([(0.022, 0.2), (0.022, 0.225), (0.013, 0.235)], 6, "X", "Steel").move(0, front - 0.09, 0).rotate("Y", 60 * i + 30))

# vent on the right, where gas puffs out
body.add(lathe([(0.06, 0.15), (0.06, 0.26), (0.04, 0.26), (0.04, 0.22)], 8, "X", ["Steel", "Steel", "Black"]).move(0, -0.3, 0))

# cradle: a trough, open at the top
def trough(y):
    outer = [(0.15 * math.cos(t), y, 0.15 * math.sin(t)) for t in (math.radians(-190 + 200 * i / 8) for i in range(9))]
    inner = [(0.105 * math.cos(t), y, 0.105 * math.sin(t)) for t in (math.radians(10 - 200 * i / 8) for i in range(9))]
    return outer + inner


cradle = loft([trough(front - 0.02), trough(RING[0] + 0.02)], "Gray")
cradle.paint("Black", lambda c, n: math.hypot(c.x, c.z) < 0.108)
cradle.paint("Steel", lambda c, n: n.z > 0.9 and c.z > 0)  # worn top edges
body.add(cradle)

# muzzle ring
low, high = RING
body.add(lathe([(0.075, low), (0.17, low), (0.195, low + 0.03), (0.195, high - 0.05), (0.165, high), (0.09, high), (0.075, high - 0.03)],
               16, "Y", ["Mustard", "Mustard", "Mustard", "Mustard", "Mustard", "Black", "Black"], closed=True, phase=0.5))
body.add(prism([(low + 0.05, 0.17), (high - 0.06, 0.17), (high - 0.09, 0.27), (low + 0.08, 0.27)], 0.03, "X", color="Steel"))  # front sight

# fairlead, on the side of the ring
fx, fy, fz = FAIRLEAD
body.add(torus(0.058, 0.021, "Y", 10, 6, (fx, fy, fz), "Steel"))

# line from the top of the reel to the fairlead, which stays there when the harpoon is gone
start = Vector((REEL.x, REEL.y, REEL.z + WOUND_R + ROPE_R + 0.008))
body.add(tube([start, start.lerp(FAIRLEAD, 0.5) - Vector((0, 0, 0.02)), FAIRLEAD - Vector((0, 0.03, 0)), FAIRLEAD + Vector((0, 0.02, 0))], ROPE_R, 6, color="Sand"))

# reel mount: a boss on the breech, the axle through the reel, and a nut that keeps it on
body.add(lathe([(0.12, 0.12), (0.12, 0.215), (0.09, 0.235), (0.036, 0.235), (0.036, 0.6), (0.06, 0.6), (0.06, 0.63), (0.04, 0.645)],
               10, "X", ["Gray", "Gray", "Gray", "Steel", "Mustard", "Mustard", "Mustard"]).rotate("Z", 180).move(0, REEL.y, REEL.z))

# pressure gauge at the back of the breech, facing the player
dial = [
    lathe([(0.03, -0.1), (0.1, -0.08), (0.115, -0.05), (0.115, 0.02), (0.095, 0.035), (0.09, 0.015)], 12, "Z", ["Mustard", "Mustard", "Mustard", "Mustard", "Black"]).paint("White", lambda c, n: n.z > 0.95 and c.z < 0.02),
    box((0.014, 0.085, 0.008), (0.018, 0.02, 0.022), "Red").rotate("Z", -25),
    cylinder(0.016, 0.02, "Z", 6, (0, 0, 0.026), "Black"),
]
for k in range(3):
    dial.append(box((0.01, 0.022, 0.006), (0, 0.07, 0.019), "Black").rotate("Z", 60 - 60 * k))
for s in dial:
    body.add(s.rotate("X", 62).rotate("Z", -14).move(-0.12, -0.7, 0.29))
body.add(cylinder(0.035, 0.2, "Z", 8, (-0.115, -0.64, 0.2), "Mustard"))

# receiver under the breech
body.add(loft([octagon(w, h, 0.035, y, 0, z) for y, z, w, h in (
    (-1.32, -0.2, 0.1, 0.1), (-1.27, -0.2, 0.13, 0.13), (-0.8, -0.225, 0.14, 0.135), (-0.2, -0.225, 0.14, 0.125), (0.12, -0.2, 0.12, 0.1), (0.3, -0.19, 0.1, 0.07))], "Gray"))
body.add(loft([octagon(0.1, 0.1, 0.03, y, 0, z) for y, z in ((-1.2, -0.1), (-0.76, -0.02))], "Gray"))
for y, z in ((-1.12, -0.2), (-0.3, -0.24)):  # pins
    body.add(cylinder(0.03, 0.3, "X", 8, (0, y, z), "Steel"))

# grip: a dark frame with wood panels
RAKE = ((-0.3, -0.86, 0.13), (-0.42, -0.885, 0.115), (-0.66, -0.94, 0.12), (-0.94, -1.015, 0.125), (-1.0, -1.03, 0.11))
body.add(loft([level(0.07, d, 0.03, z, y) for z, y, d in RAKE], "Black"))
body.add(loft([level(w, d - 0.025, 0.03, z, y) for (z, y, d), w in zip(RAKE[1:4], (0.09, 0.1, 0.1))], "Brown"))

# trigger and guard
body.add(prism([(-0.88, -0.71), (-0.5, -0.71), (-0.4, -0.63), (-0.38, -0.33), (-0.43, -0.33), (-0.445, -0.61), (-0.52, -0.665), (-0.88, -0.665)], 0.08, "X", color="Mustard"))
body.add(prism([(-0.65, -0.34), (-0.57, -0.34), (-0.58, -0.45), (-0.55, -0.56), (-0.585, -0.56), (-0.64, -0.46)], 0.045, "X", color="Steel"))

# wood forend, with grooves for the fingers
shape = lambda y, s=0.0, up=0.0: octagon(0.16 - s, 0.14 - s, 0.055, y, 0, -0.24 + up)
rings = [shape(0.25, 0.035), shape(0.3)]
for k in range(4):
    y = 0.58 + 0.18 * k
    rings += [shape(y - 0.035), shape(y, 0.02), shape(y + 0.035)]
rings += [shape(1.32), shape(1.38, 0.035)]
body.add(loft(rings, "Brown"))
body.add(loft([octagon(0.1, 0.06, 0.03, y, 0, -0.17) for y in (1.3, 1.5)], "Gray"))

# gas tank for a stock, with its valve
TANK_Z = -0.17
body.add(lathe([(0.1, -2.62), (0.17, -2.57), (0.2, -2.48), (0.2, -1.74), (0.17, -1.62), (0.1, -1.54), (0.075, -1.53)],
               14, "Y", "Yellow", phase=0.5).move(0, 0, TANK_Z))
body.add(lathe([(0.07, -1.56), (0.07, -1.47), (0.1, -1.46), (0.1, -1.38), (0.075, -1.37), (0.075, -1.28)], 8, "Y", "Mustard", phase=0.5).move(0, 0, TANK_Z))
body.add(lathe([(0.03, 0.06), (0.03, 0.13), (0.065, 0.135), (0.065, 0.17), (0.05, 0.18)], 8, "X", ["Steel", "Red", "Red", "Red"]).move(0, -1.42, TANK_Z))  # valve knob
# hose from the valve, around the left, to the back of the breech
body.add(tube([(-0.06, -1.42, -0.13), (-0.18, -1.44, -0.09), (-0.24, -1.34, 0.02), (-0.2, -1.12, 0.1), (-0.08, -0.93, 0.07), (0, -0.84, 0.03), (0, -0.78, 0.02)], 0.035, 7, color="Black"))
body.add(cylinder(0.06, 0.07, "Y", 8, (0, -0.815, 0.025), "Mustard"))

# butt plate, and the bar under the tank that carries it
body.add(prism([(-2.75, 0.07), (-2.72, 0.1), (-2.6, 0.1), (-2.6, -0.66), (-2.7, -0.68), (-2.75, -0.64)], 0.24, "X", color="Black").bevel(0.03, where=lambda c, d: abs(d.x) < 0.5 and c.y < -2.65))
body.add(tube([(0, -1.1, -0.36), (0, -1.35, -0.46), (0, -2.2, -0.53), (0, -2.63, -0.56)], 0.05, 8, color="Gray"))
for y, z in ((-2.4, -0.46), (-1.8, -0.43)):  # straps around the tank, and their feet on the bar
    body.add(pipe(0.215, 0.19, 0.08, "Y", 14, (0, y, TANK_Z), "Black", phase=0.5))
    body.add(box((0.07, 0.07, 0.16), (0, y, z), "Black"))

# ------------------------------------------------------------------- Harpoon
harpoon = g.piece("Harpoon", move=(0, OUT, 0))
harpoon.add(lathe([(0.055, -0.57), (0.065, -0.55), (0.065, -0.45), (SHAFT_R, -0.42), (SHAFT_R, 1.98), (0.075, 2.0), (0.075, 2.06), (0.075, 2.14), (0.085, 2.16), (0.085, 2.42), (0.115, 2.45), (0, 2.75)],
                  8, "Y", ["Gray", "Gray", "Gray", "Steel", "Gray", "Red", "Red", "Gray", "Gray", "Steel", "Steel"]))
for i in range(4):  # swept-back barbs: an arrowhead from the side and from above
    barb = prism([(2.56, 0.05), (2.44, 0.14), (1.97, 0.36), (2.12, 0.18), (2.18, 0.05)], 0.055, "X", color="Steel")
    harpoon.add(barb.rotate("Y", 90 * i))
# collar and eye for the line
harpoon.add(lathe([(0.03, 1.76), (0.07, 1.765), (0.07, 1.865), (0.03, 1.87)], 8, "Y", "Mustard"))
EYE = Vector((-0.125, 1.815, 0.0))
harpoon.add(torus(0.05, 0.016, "Z", 10, 5, EYE, "Steel"))

# ---------------------------------------------------------------------- Line
line = g.piece("Line", move=(0, OUT, 0))
line.add(tube([FAIRLEAD + Vector((0, 0.025, 0)), FAIRLEAD + Vector((-0.01, 0.09, -0.03)), (-0.26, 1.69, -0.09), (-0.245, 1.77, -0.17), (-0.19, 1.83, -0.16), (-0.145, 1.835, -0.08), (-0.125, 1.835, 0.01)], ROPE_R, 6, color="Sand"))
line.add(lathe([(0.03, -0.045), (0.045, -0.03), (0.045, 0.03), (0.03, 0.045)], 6, "Z", "Tan").move(-0.142, 1.836, -0.07))

# ---------------------------------------------------------------------- Reel
reel = g.piece("Reel", pivot=REEL + Vector((GUN_X, 0, GUN_Z)), turn=("X", 360))
SIDES, HALF, FLANGE_R = 16, 0.105, 0.29
# the wound rope between two flanges, with the axle's hole through it
WRAPS = 4
profile, colors = [(0.05, -HALF - 0.03), (FLANGE_R, -HALF - 0.03), (FLANGE_R, -HALF), (WOUND_R - 0.03, -HALF)], ["Gray", "Steel", "Gray"]
for k in range(WRAPS):
    x = -HALF + 2 * HALF * (k + 0.5) / WRAPS
    profile += [(WOUND_R, x - 0.012), (WOUND_R, x + 0.012)]
    colors += ["Sand" if k == 0 else "Tan", "Sand"]
    if k < WRAPS - 1:
        profile.append((WOUND_R - 0.022, x + HALF / WRAPS))
        colors.append("Tan")
profile += [(WOUND_R - 0.03, HALF), (FLANGE_R, HALF), (FLANGE_R, HALF + 0.03), (0.05, HALF + 0.03)]
colors += ["Tan", "Gray", "Steel", "Gray", "Black"]
reel.add(lathe(profile, SIDES, "X", colors, closed=True).move(*REEL))
# spokes on the outside, which show it turning
for i in range(5):
    reel.add(box((0.02, 0.05, 0.17), (-HALF - 0.035, 0, 0.17), "Black").rotate("X", 72 * i).move(*REEL))
# crank
face = -HALF - 0.03
reel.add(prism([(-0.045, 0.07), (0.045, 0.07), (0.035, 0.27), (0, 0.29), (-0.035, 0.27)], 0.035, "X", (face - 0.04, 0, 0), "Mustard").rotate("X", 35).move(*REEL))
reel.add(lathe([(0.02, 0.02), (0.02, 0.07), (0.042, 0.075), (0.05, 0.14), (0.035, 0.185)], 8, "X", ["Steel", "Brown", "Brown", "Brown"])
         .rotate("Z", 180).move(face - 0.02, 0, 0.235).rotate("X", 35).move(*REEL))

# onto the size box
for p in g.pieces.values():
    for shell in p.shells:
        shell.move(x=GUN_X, z=GUN_Z)
g.finish()

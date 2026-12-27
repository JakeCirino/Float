"""Ball launcher, shared by all three: a scrapyard cannon with a wide tiled barrel, a plunger
that throws the ball out of its fluted mouth, a steel collar with a hose, a ribbed drum, and a
gas rig at the back with a control box, loose wires and a hazard-striped butt plate.

The busy side is the left (-X), which is the one the player sees in first person.

Everything is modeled around the bore's axis at x = 0, z = 0, and shifted into the size box at
the very end.

Along the length: butt plate -2.3 to -2.08, gas rig -2.1 to -0.55, ribbed drum -0.45 to 0.1,
collar 0.1 to 0.78, bare sleeve that the barrel slides back over 0.78 to 0.98, barrel to 2.3.
"""

from gunkit import *

GUN_X, GUN_Z = 0.035, 0.29  # the bore's axis in the size box
SIDES = 16

BARREL_Y, MUZZLE_Y = 0.98, 2.3
BARREL_R = 0.62
SLEEVE_R = 0.5
RECOIL, PUSH = 0.18, 0.45

GRIP_Y, GRIP_Z = -0.98, -1.0
RAIL_Z = -0.73

CAN_X, CAN_Z, CAN_R = 0.19, 0.33, 0.165  # the canisters: either side of the middle


def octagon(hx, hz, c, y=0.0, x=0.0, z=0.0):
    """Rectangle with cut corners, facing Y. For lofts along the bore."""
    pts = [(hx, -hz + c), (hx, hz - c), (hx - c, hz), (-hx + c, hz), (-hx, hz - c), (-hx, -hz + c), (-hx + c, -hz), (hx - c, -hz)]
    return [(x + u, y, z + v) for u, v in pts]


def level(hx, hy, c, z, y=0.0):
    """The same, facing Z. For grips."""
    return [(u, y + v, z) for u, _, v in octagon(hx, hy, c)]


def rounded(hx, hz, r, y, z, n, shift=0.0):
    """`n` evenly spaced points around a rounded rectangle, facing Y. `shift` slides them
    around it, in steps, which slants whatever is lofted between two of these."""
    path = []
    for cx, cz, start in ((hx - r, hz - r, 0), (r - hx, hz - r, 90), (r - hx, r - hz, 180), (hx - r, r - hz, 270)):
        path += [Vector((cx + r * math.cos(t), cz + r * math.sin(t))) for t in (math.radians(start + 15 * k) for k in range(7))]
    lengths = [(path[(i + 1) % len(path)] - path[i]).length for i in range(len(path))]
    step, out = sum(lengths) / n, []
    for k in range(n):
        d, i = ((k + shift) % n) * step, 0
        while d > lengths[i]:
            d, i = d - lengths[i], i + 1
        p = path[i].lerp(path[(i + 1) % len(path)], d / lengths[i])
        out.append((p.x, y, z + p.y))
    return out


def recolor(shell, colors):
    """Paint faces in the order they were made."""
    for f, color in zip(shell.bm.faces, colors):
        f[shell.layer] = SWATCH[color]
    return shell


def bolt(angle, radius, y, r=0.035, h=0.03, color="Black"):
    """A bolt head pointing out from the bore, `angle` degrees up from the right."""
    return lathe([(r, radius - 0.03), (r, radius + h * 0.6), (r * 0.6, radius + h)], 6, "X", color).move(0, y, 0).rotate("Y", -angle)


g = Gun("BallLauncher")
g.point("Grip", (GUN_X, GRIP_Y, GUN_Z + GRIP_Z))
g.point("LeftHand", (GUN_X, 0.75, GUN_Z - 0.99))
g.point("Muzzle", (GUN_X, MUZZLE_Y, GUN_Z))

# ---------------------------------------------------------------------- Body
body = g.piece("Body")

# sleeve that the barrel slides on, with the breech wall and the plunger's hole inside
body.add(lathe([(0.45, 0.3), (SLEEVE_R, 0.32), (SLEEVE_R, 1.45), (0.465, 1.45), (0.465, 1.05), (0.09, 1.05), (0.09, 0.4)],
               SIDES, "Y", ["Gray", "Steel", "Black", "Black", "Black", "Black"]))

# collar
body.add(lathe([(0.4, 0.08), (0.575, 0.08), (0.575, 0.16), (0.61, 0.18), (0.61, 0.25), (0.575, 0.28), (0.55, 0.36), (0.55, 0.56),
                (0.63, 0.63), (0.63, 0.73), (0.6, 0.76), (0.45, 0.77), (0.4, 0.7)],
               SIDES, "Y", ["Black", "Black", "Steel", "Steel", "Steel", "Steel", "Steel", "Steel", "Gray", "Gray", "Gray", "Gray", "Gray"], closed=True, phase=0.5))
for i in range(8):
    if i not in (4, 6):  # the hose and the foregrip's post are there
        body.add(bolt(45 * i, 0.615, 0.68))

# hose: a socket on the collar's left, bending down and under into the frame
SOCKET = 158
body.add(lathe([(0.17, 0.5), (0.17, 0.6), (0.14, 0.63), (0.14, 0.68), (0.08, 0.68)], 10, "X", ["Black", "Gray", "Black", "Black"])
         .move(0, 0.44, 0).rotate("Y", -SOCKET))
body.add(tube([(-0.55, 0.44, 0.22), (-0.625, 0.43, 0.2), (-0.635, 0.36, 0.06), (-0.62, 0.27, -0.16), (-0.5, 0.2, -0.42), (-0.3, 0.17, -0.6), (-0.05, 0.17, -0.7)],
              0.08, 7, color="Black"))

# ribbed drum, with the ribs bent into chevrons
AROUND, RIBS = 16, 5
START, PITCH = -0.4, 0.09
chevron = lambda i: 0.045 * (1 - abs(i % 4 - 2))
ribs, bands = [], []


def rib_ring(r, y, bend=1):
    return [(r * math.cos(t), y + bend * chevron(i), r * math.sin(t)) for i, t in ((i, math.tau * i / AROUND) for i in range(AROUND))]


ribs.append(rib_ring(0.5, START - 0.06, 0))
for k in range(RIBS):
    y = START + 0.02 + PITCH * k
    ribs += [rib_ring(0.52, y), rib_ring(0.565, y + 0.03), rib_ring(0.565, y + 0.065)]
    bands += ["Brown", "Brown", "Sand"]
ribs.append(rib_ring(0.51, START + 0.02 + PITCH * RIBS))
ribs.append(rib_ring(0.5, 0.12, 0))
bands += ["Brown", "Brown"]
body.add(recolor(loft(ribs, "Brown"), [c for c in bands for _ in range(AROUND)]))
body.add(lathe([(0.3, -0.5), (0.54, -0.49), (0.58, -0.46), (0.58, -0.36), (0.53, -0.34)], SIDES, "Y", ["Black", "Gray", "Black", "Black"], phase=0.5))

# carry bar over the top, from the collar to the drum's rear clamp
body.add(prism([(0.72, 0.58), (0.72, 0.64), (0.58, 0.71), (-0.4, 0.71), (-0.47, 0.64), (-0.47, 0.54), (-0.37, 0.54), (-0.36, 0.62), (0.52, 0.62), (0.6, 0.58)],
               0.15, "X", color="Gray").bevel(0.02, where=lambda c, d: c.z > 0.63))
# and a clamp across the left of the drum, as in a hurry
body.add(loft([octagon(0.03, 0.06, 0.02, y, -0.6, 0.33 + y * 0.06) for y in (-0.44, 0.24)], "Gray").rotate("Y", 6))
for y in (-0.38, 0.19):
    body.add(lathe([(0.03, -0.06), (0.03, 0.035), (0.018, 0.045)], 6, "X", "Steel").rotate("Z", 180).move(-0.605, y, 0.4))

# neck to the gas rig, and the bulkhead
body.add(cylinder(0.24, 0.3, "Y", 10, (0, -0.52, -0.02), "Black"))
body.add(loft([rounded(0.4, 0.49, 0.18, y, 0.03, 16) for y in (-0.6, -0.66)], "Gray").bevel(0.015, angle=60))
for side in (-1, 1):  # sockets for the canisters: rings on the front of it
    body.add(pipe(0.15, 0.09, 0.07, "Y", 10, (side * CAN_X, -0.58, CAN_Z), "Steel"))
    body.add(cylinder(0.1, 0.04, "Y", 10, (side * CAN_X, -0.59, CAN_Z), "Black"))

# main tank, along the bottom
body.add(lathe([(0.2, -2.12), (0.29, -2.08), (0.31, -2.0), (0.31, -1.86), (0.285, -1.84), (0.285, -0.98), (0.31, -0.96), (0.31, -0.82), (0.26, -0.64)],
               12, "Y", ["Black", "Black", "Gray", "Black", "Gray", "Black", "Gray", "Black"], phase=0.5).move(0, 0, -0.19))
# cradle under the canisters
body.add(box((0.5, 1.4, 0.1), (0, -1.36, 0.09), "Black"))
for y in (-0.95, -1.75):
    body.add(prism([(0.12, -0.4), (0.24, -0.4), (0.24, -0.37), (0.15, -0.25), (0.15, 0.25), (0.24, 0.37), (0.24, 0.4), (0.12, 0.4)], 0.1, "Y", (0, y, 0), "Gray"))

# charge coil on the left, hazard-capped, and the steel pipe under it
COIL_X, COIL_Z = -0.36, 0.035
cap = lathe([(0.07, -1.02), (0.1, -1.04), (0.1, -1.1), (0.1, -1.16), (0.1, -1.22), (0.08, -1.23)], 8, "Y", ["Black", "Yellow", "Black", "Yellow", "Black"])
body.add(cap.move(COIL_X, 0, COIL_Z))
wound, paint = [(0.075, -1.22)], []
for k in range(5):
    y = -1.25 - 0.095 * k
    wound += [(0.09, y), (0.09, y - 0.055), (0.07, y - 0.06)]
    paint += ["Black", "Red", "Black"]
body.add(lathe(wound, 8, "Y", paint).move(COIL_X, 0, COIL_Z))
body.add(lathe([(0.1, -1.92), (0.1, -1.72), (0.075, -1.69)], 8, "Y", "Black").move(COIL_X, 0, COIL_Z))
body.add(cylinder(0.055, 1.5, "Y", 8, (-0.35, -1.38, -0.14), "Steel"))
body.add(cylinder(0.075, 0.12, "Y", 8, (-0.35, -1.98, -0.14), "Gray"))

# butt plate: hazard stripes around its edge
N = 28
Z = 0.02
plate = loft([rounded(0.37, 0.46, 0.14, -2.3, Z, N), rounded(0.42, 0.51, 0.17, -2.27, Z, N), rounded(0.42, 0.51, 0.17, -2.11, Z, N, 1), rounded(0.38, 0.47, 0.15, -2.08, Z, N, 1)], "Black")
recolor(plate, ["Black"] * N + ["Yellow", "Black"] * (N // 2))
body.add(plate)

# control box, hung on the left at an angle: a cream case over a tan one. Its back is a slanted
# panel facing the player, for the image that says which launcher it is.
LOW, HIGH = Vector((0, -0.25, -0.1)), Vector((0, -0.05, 0.17))  # ends of the slope
SLOPE = math.degrees(math.atan2(HIGH.z - LOW.z, HIGH.y - LOW.y))
case = prism([(-0.25, -0.13), (0.23, -0.13), (0.23, 0.17), tuple(HIGH.yz), tuple(LOW.yz)], 0.27, "X", color="Cream").bevel(0.012)
panel = box((0.25, 0.29, 0.04), (0, 0, 0), "Black").inset(0.018, -0.008, lambda c, n: n.z > 0.9, "White")
panel.rotate("X", SLOPE).move(*((LOW + HIGH) / 2))
slats = [box((0.2, 0.025, 0.04), (0, 0.07 + 0.07 * k, 0.165), "Black") for k in range(2)]
lower = box((0.17, 0.27, 0.2), (0.0, 0.06, -0.21), "Tan", bevel=0.015)
gauge = [lathe([(0.065, 0), (0.065, 0.03), (0.05, 0.035)], 10, "X", ["Black", "Black"]), lathe([(0.048, 0.02), (0.048, 0.042)], 10, "X", "White"), box((0.008, 0.014, 0.05), (0.044, 0.01, 0.012), "Red")]
gauge = [s.rotate("Z", 180).move(-0.135, 0.12, 0.05) for s in gauge]
lamp = lathe([(0.028, 0), (0.028, 0.025), (0.016, 0.04)], 6, "X", "Red").rotate("Z", 180).move(-0.135, -0.02, -0.05)
BOX = (-0.51, -0.82, 0.05)
for s in [case, panel, lower, lamp, *slats, *gauge]:
    body.add(s.rotate("X", -7).rotate("Y", -6).move(*BOX))
body.add(box((0.2, 0.2, 0.12), (-0.36, -0.8, 0.02), "Black"))  # bracket

tilt = Matrix.Rotation(math.radians(-6), 3, "Y") @ Matrix.Rotation(math.radians(SLOPE - 7), 3, "X")
hang = Matrix.Rotation(math.radians(-6), 3, "Y") @ Matrix.Rotation(math.radians(-7), 3, "X")
g.label(hang @ ((LOW + HIGH) / 2) + tilt @ Vector((0, 0, 0.015)) + Vector(BOX) + Vector((GUN_X, 0, GUN_Z)),
        normal=tilt.col[2], up=tilt.col[1], size=0.205)

# wires: one from the box to the coil's far end, one looping under, and a fat cable bundle
body.add(tube([(-0.5, -1.03, -0.05), (-0.53, -1.18, -0.06), (-0.5, -1.4, -0.03), (-0.47, -1.6, 0.05), (-0.4, -1.75, 0.04)], 0.018, 5, color="Red"))
body.add(tube([(-0.55, -0.62, 0.03), (-0.62, -0.52, -0.1), (-0.6, -0.55, -0.34), (-0.52, -0.75, -0.44), (-0.45, -1.0, -0.36), (-0.5, -1.13, -0.16), (-0.5, -1.04, -0.06)], 0.018, 5, color="Red"))
body.add(tube([(-0.3, -0.57, 0.1), (-0.43, -0.5, 0.05), (-0.5, -0.5, -0.15), (-0.47, -0.62, -0.36), (-0.4, -0.85, -0.45), (-0.34, -1.08, -0.4), (-0.24, -1.2, -0.28)], 0.06, 7, color="Black"))

# vent on the right of the main tank
body.add(lathe([(0.09, 0.2), (0.09, 0.4), (0.06, 0.4), (0.06, 0.34)], 8, "X", ["Gray", "Gray", "Black"]).move(0, -1.35, -0.19))
g.point("Eject", (GUN_X + 0.4, -1.35, GUN_Z - 0.19))

# frame: receiver, rail forward to the collar, and a guide rod above the rail
body.add(loft([octagon(w, h, 0.035, y, 0, z) for y, z, w, h in (
    (-1.62, -0.6, 0.07, 0.07), (-1.55, -0.6, 0.1, 0.1), (-1.22, -0.61, 0.115, 0.13), (-0.55, -0.64, 0.12, 0.16), (-0.42, -0.66, 0.1, 0.13))], "Gray"))
for y in (-0.62, -1.3):
    body.add(lathe([(0.045, -0.14), (0.045, 0.14)], 8, "X", "Black").move(0, y, -0.6))
body.add(box((0.16, 0.5, 0.14), (0, -1.0, -0.475), "Black"))
body.add(loft([octagon(0.07, 0.05, 0.02, y, 0, RAIL_Z) for y in (-0.5, 1.02)], "Gray"))
body.add(cylinder(0.035, 1.1, "Y", 6, (0, 0.1, -0.64), "Black"))
body.add(prism([(0.5, -0.76), (0.76, -0.76), (0.72, -0.55), (0.58, -0.55)], 0.18, "X", color="Black"))

# foregrip, raked back like the picture
body.add(loft([level(w, d, 0.03, z, y) for z, y, d, w in ((-0.7, 0.92, 0.11, 0.085), (-0.8, 0.875, 0.1, 0.085), (-1.18, 0.655, 0.1, 0.09), (-1.27, 0.61, 0.115, 0.095), (-1.29, 0.6, 0.1, 0.08))], "Black"))

# grip, guard and trigger
body.add(loft([level(w, d, 0.04, z, y) for z, y, d, w in ((-0.7, -0.88, 0.13, 0.085), (-0.8, -0.91, 0.11, 0.085), (-1.0, GRIP_Y, 0.115, 0.09), (-1.22, -1.065, 0.12, 0.09), (-1.27, -1.08, 0.1, 0.075))], "Black"))
body.add(prism([(-0.88, -1.02), (-0.6, -1.02), (-0.5, -0.94), (-0.48, -0.74), (-0.53, -0.74), (-0.545, -0.92), (-0.62, -0.975), (-0.88, -0.975)], 0.08, "X", color="Gray"))
body.add(prism([(-0.72, -0.76), (-0.65, -0.76), (-0.66, -0.84), (-0.63, -0.93), (-0.66, -0.93), (-0.715, -0.85)], 0.045, "X", color="Steel"))

# -------------------------------------------------------------------- Barrel
barrel = g.piece("Barrel", move=(0, -RECOIL, 0))
rows = 3
length = (MUZZLE_Y - 0.1 - BARREL_Y) / rows
profile = [(SLEEVE_R + 0.012, BARREL_Y)] + [(BARREL_R - 0.015, BARREL_Y + 0.0 + length * k) for k in range(rows + 1)] + [(0.575, MUZZLE_Y - 0.1), (0.575, 1.72), (SLEEVE_R + 0.012, 1.66)]
drum = lathe(profile, SIDES, "Y", "Black", closed=True, phase=0.5)
tiles = [f for f in drum.bm.faces if Vector((f.normal.x, f.normal.z)).length > 0.9 and Vector((f.calc_center_median().x, f.calc_center_median().z)).length > 0.58]
assert len(tiles) == rows * SIDES
bmesh.ops.inset_individual(drum.bm, faces=tiles, thickness=0.018, depth=0.015, use_even_offset=True)
for f in drum.bm.faces:  # dark tiles, with edges that catch the light
    if len({e for t in tiles for e in t.edges} & set(f.edges)) == 1:
        f[drum.layer] = SWATCH["Gray"]
drum._tidy()
barrel.add(drum)
# fluted mouth
FLUTES = 24


def flutes(r, y, depth=0.0):
    return [((r - depth * (i % 2)) * math.cos(t), y, (r - depth * (i % 2)) * math.sin(t)) for i, t in ((i, math.tau * i / FLUTES) for i in range(FLUTES))]


mouth = loft([flutes(0.6, MUZZLE_Y - 0.11), flutes(BARREL_R, MUZZLE_Y - 0.08), flutes(BARREL_R, MUZZLE_Y - 0.03), flutes(0.59, MUZZLE_Y), flutes(0.555, MUZZLE_Y),
              flutes(0.54, MUZZLE_Y - 0.05, 0.05), flutes(0.49, MUZZLE_Y - 0.4, 0.04), flutes(0.47, MUZZLE_Y - 0.62), flutes(0.53, MUZZLE_Y - 0.62)], "Steel", closed=True)
for band in (5, 6):  # every other side of a flute is darker
    for i in range(0, FLUTES, 2):
        list(mouth.bm.faces)[band * FLUTES + i][mouth.layer] = SWATCH["Gray"]
mouth.paint("Black", lambda c, n: c.y < MUZZLE_Y - 0.6)
barrel.add(mouth)

# ------------------------------------------------------------------- Plunger
plunger = g.piece("Plunger", move=(0, PUSH, 0))
plunger.add(lathe([(0.075, 0.46), (0.075, 1.12), (0.3, 1.14), (0.36, 1.18), (0.36, 1.25), (0.3, 1.27), (0.16, 1.29), (0.13, 1.42), (0, 1.68)],
                  10, "Y", ["Steel", "Black", "Black", "Black", "Black", "Black", "Steel", "Steel"]).paint("Steel", lambda c, n: c.y < 0.5))

# ------------------------------------------------------------------ Magazine
mag = g.piece("Magazine", move=(0, 0, 1))
for side in (-1, 1):
    mag.add(lathe([(0.08, -0.69), (0.13, -0.7), (0.15, -0.73), (0.15, -0.83), (CAN_R, -0.85), (CAN_R, -1.5), (CAN_R, -1.58), (CAN_R, -1.72), (CAN_R, -1.8),
                   (CAN_R, -1.86), (0.13, -1.94), (0.07, -1.95), (0.07, -2.03)],
                  10, "Y", ["Gray", "Gray", "Gray", "Gray", "Olive", "White", "Olive", "Red", "Olive", "Olive", "Steel", "Steel"]).move(side * CAN_X, 0, CAN_Z))
for y in (-1.02, -1.38):  # straps that hold the pair together
    mag.add(box((0.24, 0.07, 0.05), (0, y, CAN_Z + 0.12), "Black"))
mag.add(prism([(-1.42, 0.13), (-1.42, 0.2), (-1.37, 0.24), (-1.03, 0.24), (-0.98, 0.2), (-0.98, 0.13), (-1.03, 0.13), (-1.05, 0.19), (-1.35, 0.19), (-1.37, 0.13)], 0.06, "X", (0, 0, CAN_Z), "Black"))

# onto the size box
for p in g.pieces.values():
    for shell in p.shells:
        shell.move(x=GUN_X, z=GUN_Z)
g.finish()

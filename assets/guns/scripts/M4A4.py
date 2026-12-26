"""M4A4: a black carbine. A quad-railed handguard, a flat top with a flip-up rear sight,
an A-shaped front sight, a birdcage muzzle and a sliding stock on a round buffer tube.
Gray picks out the metal: rails, barrel, buffer tube, magazine and controls.

Along Y, from the muzzle (5 studs per meter of the real gun, stock out):
  birdcage 2.10..1.86, front sight 1.22..1.02, handguard 1.00..0.10, receiver 0.07..-0.90,
  magazine -0.04..-0.34, grip -0.66..-1.14, buffer tube to -1.28, stock -1.28..-2.10
"""

from gunkit import *

g = Gun("M4A4")

BORE = 0.285  # height of the barrel, bolt and buffer tube, which share one axis
RAIL = 0.50  # top of the flat top, where the sights stand
FRONT, REAR = 0.07, -0.90  # ends of the upper receiver
GUARD = (1.00, 0.10)  # ends of the handguard

# Magazine well, seen from above: center, then half sizes of the hole
WELL_Y, WELL = -0.19, (0.084, 0.165)
WELL_TOP, WELL_MOUTH = 0.172, -0.14
MAG = (0.072, 0.152)  # half sizes of the magazine, 0.012 smaller

# Charging handle: a T whose stem slides in a slot under the top rail
SLOT = (0.392, 0.448)  # bottom and top of the slot
PULL = 0.45

g.point("Grip", (0, -0.90, -0.22))
g.point("LeftHand", (0, 0.50, 0.10))
g.point("Muzzle", (0, 2.10, BORE))
g.point("Eject", (0.115, -0.185, 0.295))

body = g.piece("Body")
handle = g.piece("ChargingHandle", move=(0, -PULL, 0))
mag = g.piece("Magazine", pivot=(0, WELL_Y, 0.20), move=(0, 0, -0.60))


def rounded(hx, hy, c, z, y=0.0):
    """A rectangle with cut corners, as a ring of 8 points at height z."""
    return [Vector((a, y + b, z)) for a, b in (
        (hx, -hy + c), (hx, hy - c), (hx - c, hy), (c - hx, hy),
        (-hx, hy - c), (-hx, c - hy), (c - hx, -hy), (hx - c, -hy))]


def both(*shells):
    """The shells and their mirror images on the gun's left side."""
    body.add(*shells, *(s.mirrored("X") for s in shells))


def rail(y0, y1, teeth, turn=0, top=RAIL - BORE, root=0.026, half=0.06):
    """A rail with cross slots. Its top is `top` from the bore, and `turn` degrees around
    it from the top of the gun. `root` is how deep the strip under the teeth goes."""
    top += BORE
    parts = [box((half * 1.5, y0 - y1 - 0.02, root), (0, (y0 + y1) / 2, top - 0.021 - root / 2), "Black")]
    pitch = (y0 - y1) / teeth
    for i in range(teeth):
        y, t = y1 + pitch * (i + 0.5), pitch * 0.31
        ring = lambda hx, hy, z: [Vector((a * hx, y + b * hy, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        parts.append(loft([ring(half, t, top - 0.03), ring(half - 0.013, t - 0.004, top)], "Gray"))
    return [p.rotate("Y", turn, (0, 0, BORE)) for p in parts]


# ------------------------------------------------------------ upper receiver

SHELL = [(0.100, 0.165), (0.115, 0.21), (0.115, 0.34), (0.095, 0.41), (0.06, 0.46)]  # (x, z), right half
outline = [(z, x) for x, z in SHELL] + [(z, -x) for x, z in reversed(SHELL)]
upper = prism(outline, FRONT - REAR, "Y", (0, (FRONT + REAR) / 2, 0), "Black")
cut(
    upper,
    # the hollow above the magazine, where the bolt sits
    box((0.180, 0.342, 0.27), (0, WELL_Y, 0.235), "Black"),
    # ejection port
    box((0.2, 0.31, 0.12), (0.15, -0.185, 0.295), "Black"),
    # slot for the charging handle
    box((0.10, 0.60, SLOT[1] - SLOT[0]), (0, REAR + 0.25, sum(SLOT) / 2), "Black"),
)
body.add(upper)
body.add(*rail(FRONT, REAR, 9))
both(box((0.02, FRONT - REAR - 0.02, 0.012), (0.108, (FRONT + REAR) / 2, 0.190), "Gray"))  # seam with the lower

# bolt, seen through the port, with its lighter ring
body.add(cylinder(0.062, 0.40, "Y", 10, (0, WELL_Y, BORE), "Gray"))

# dust cover hanging open under the port, on its hinge rod
body.add(box((0.018, 0.30, 0.10), (0.128, -0.185, 0.178), "Gray").rotate("Y", -12, (0.128, 0, 0.228)))
body.add(cylinder(0.012, 0.36, "Y", 6, (0.118, -0.185, 0.228), "Gray"))

# brass deflector behind the port, and the forward assist
body.add(prism([(0.10, -0.36), (0.155, -0.43), (0.10, -0.49)], 0.10, "Z", (0, 0, 0.31), "Black"))
assist = lathe([(0.036, -0.09), (0.036, -0.055), (0.044, -0.05), (0.044, 0.11)], 8, "Y", ["Gray", "Black", "Black"])
body.add(assist.rotate("Z", 22).move(0.100, -0.68, 0.30))

# ------------------------------------------------------------ lower receiver

lower = prism([(-0.375, 0.18), (-0.375, 0.0), (-0.88, 0.0), (-0.95, 0.06), (-0.95, 0.20), (-0.89, 0.20), (-0.88, 0.18)], 0.224, "X", color="Black")
body.add(lower.bevel(0.014, where=lambda c, d: abs(d.x) < 0.5))

# magazine well, open right through, with a flared mouth
hx, hy = WELL
body.add(loft([
    rounded(hx + 0.055, hy + 0.050, 0.03, WELL_MOUTH, WELL_Y),
    rounded(hx + 0.055, hy + 0.050, 0.03, WELL_MOUTH + 0.035, WELL_Y),
    rounded(hx + 0.038, hy + 0.035, 0.03, WELL_MOUTH + 0.06, WELL_Y),
    rounded(hx + 0.038, hy + 0.035, 0.03, WELL_TOP, WELL_Y),
    rounded(hx, hy, 0.012, WELL_TOP, WELL_Y),
    rounded(hx, hy, 0.012, WELL_MOUTH + 0.05, WELL_Y),
    rounded(hx + 0.028, hy + 0.028, 0.02, WELL_MOUTH, WELL_Y),
], "Black", closed=True))

# front pivot lug, and the ring that holds the buffer tube
body.add(box((0.18, 0.08, 0.10), (0, 0.035, 0.125), "Black", 0.012))
body.add(cylinder(0.097, 0.10, "Y", 12, (0, -0.93, BORE), "Black"))

# trigger and guard
body.add(prism([(-0.36, -0.02), (-0.43, -0.135), (-0.68, -0.135), (-0.74, -0.06), (-0.70, -0.05), (-0.665, -0.11), (-0.445, -0.11), (-0.385, 0.01)], 0.07, "X", color="Black"))
body.add(prism([(-0.53, 0.02), (-0.525, -0.04), (-0.50, -0.09), (-0.525, -0.095), (-0.56, -0.04), (-0.58, 0.02)], 0.035, "X", color="Gray"))

# controls: pins on both sides, then magazine release (right), bolt catch and safety (left)
for y, z in ((0.035, 0.125), (-0.86, 0.13), (-0.50, 0.09), (-0.64, 0.09)):
    big = y > 0 or y < -0.8
    body.add(cylinder(0.024 if big else 0.015, 0.25 if big else 0.236, "X", 6, (0, y, z), "Gray"))
body.add(box((0.04, 0.07, 0.05), (0.12, -0.41, 0.09), "Gray"))
body.add(prism([(-0.37, 0.18), (-0.37, 0.10), (-0.41, 0.03), (-0.45, 0.03), (-0.45, 0.10), (-0.41, 0.18)], 0.03, "X", (-0.120, 0, 0), "Gray"))
body.add(cylinder(0.026, 0.05, "X", 8, (-0.117, -0.76, 0.11), "Gray"))
body.add(box((0.022, 0.10, 0.03), (-0.136, -0.72, 0.11), "Gray"))

# ------------------------------------------------------------ grip

grip = prism([(-0.69, 0.02), (-0.72, -0.10), (-0.75, -0.17), (-0.755, -0.21), (-0.80, -0.25), (-0.895, -0.47), (-1.08, -0.42), (-0.95, -0.10), (-0.985, -0.02), (-0.95, 0.04)], 0.15, "X", color="Black")
body.add(grip.bevel(0.03, where=lambda c, d: abs(d.x) < 0.5 and c.z < 0.0))

# ------------------------------------------------------------ buffer tube and stock

body.add(cylinder(0.072, 0.50, "Y", 12, (0, -1.15, BORE), "Gray"))
body.add(cylinder(0.092, 0.04, "Y", 8, (0, -1.0, BORE), "Gray"))  # castle nut

STOCK, BUTT = -1.28, -2.10
housing = lathe([(0.10, BUTT + 0.05), (0.10, STOCK - 0.02), (0.088, STOCK)], 12, "Y", "Black", phase=0.5)
body.add(housing.move(0, 0, BORE))
web = prism([(-1.31, 0.27), (-1.31, 0.15), (-1.40, 0.10), (-1.62, 0.08), (-2.06, -0.16), (-2.06, 0.27)], 0.13, "X", color="Black")
cut(web, box((0.3, 0.05, 0.14), (0, -1.965, 0.0), "Black"))  # sling slot
body.add(web)
body.add(box((0.16, 0.065, 0.56), (0, BUTT + 0.0425, 0.11), "Black", 0.02))
for z in (-0.06, 0.05, 0.16, 0.27):  # ridges across the butt pad
    body.add(box((0.11, 0.03, 0.035), (0, BUTT + 0.015, z), "Black"))
for z, y0 in ((0.17, -1.42), (0.115, -1.60), (0.06, -1.74)):  # grooves in the sides
    both(box((0.02, y0 + 1.92, 0.024), (0.065, (y0 - 1.92) / 2, z), "Gray"))
body.add(prism([(-1.38, 0.13), (-1.40, 0.055), (-1.58, 0.045), (-1.62, 0.09)], 0.07, "X", color="Gray"))  # slide lever

# ------------------------------------------------------------ handguard

y0, y1 = GUARD
core = cylinder(0.155, y0 - y1, "Y", 8, (0, (y0 + y1) / 2, BORE), "Black", phase=0.5)
# cooling vents between the top and side rails, showing the gray heat shield
cut(core, *(box((0.05, 0.12, 0.05), (0, y, 0.150), "Gray").rotate("Y", a).move(0, 0, BORE)
            for a in (-45, 45) for y in (0.25, 0.45, 0.65, 0.85)))
body.add(core)
for turn, top, teeth in ((0, RAIL - BORE, 7), (90, 0.175, 7), (180, 0.185, 5), (270, 0.175, 7)):
    body.add(*rail(y0 - 0.02, y1 + 0.02, teeth, turn, top, top - 0.14))
body.add(cylinder(0.13, 0.06, "Y", 12, (0, y1 - 0.02, BORE), "Gray"))  # ring at the receiver

# ------------------------------------------------------------ barrel, front sight, birdcage

body.add(lathe([(0.05, 0.95), (0.05, 1.42), (0.038, 1.44), (0.038, 1.58), (0.05, 1.60), (0.05, 1.90)], 10, "Y", "Gray").move(0, 0, BORE))
body.add(lathe([(0.075, 1.01), (0.075, 1.225)], 8, "Y", "Black", phase=0.5).move(0, 0, BORE))
body.add(hollow_prism(
    [(1.02, 0.32), (1.21, 0.32), (1.10, 0.57), (1.02, 0.57)],
    [(1.05, 0.36), (1.155, 0.36), (1.082, 0.52), (1.05, 0.52)], 0.07, "X", color="Black"))
both(prism([(1.02, 0.56), (1.10, 0.56), (1.085, 0.65), (1.035, 0.65)], 0.018, "X", (0.034, 0, 0), "Black"))
body.add(cylinder(0.012, 0.08, "Z", 6, (0, 1.06, 0.59), "Gray"))
body.add(box((0.05, 0.12, 0.05), (0, 1.12, 0.20), "Black"))  # bayonet lug

# birdcage: a collar and an open ring, joined by six bars with slots between them
body.add(cylinder(0.066, 0.08, "Y", 12, (0, 1.90, BORE), "Black"))
body.add(lathe([(0.066, 2.055), (0.066, 2.08), (0.056, 2.10), (0.034, 2.10), (0.034, 2.055)], 12, "Y", "Black", closed=True).move(0, 0, BORE))
for i in range(6):
    body.add(box((0.040, 0.15, 0.022), (0, 1.995, 0.050), "Black").rotate("Y", 60 * i).move(0, 0, BORE))

# ------------------------------------------------------------ rear sight

body.add(box((0.13, 0.17, 0.035), (0, -0.77, RAIL + 0.012), "Black", 0.008))
both(prism([(-0.70, 0.52), (-0.84, 0.52), (-0.82, 0.635), (-0.77, 0.635)], 0.022, "X", (0.05, 0, 0), "Black"))
body.add(pipe(0.036, 0.016, 0.03, "Y", 8, (0, -0.80, 0.583), "Gray", phase=0.5))

# ------------------------------------------------------------ charging handle

T = -0.945  # middle of the crossbar
handle.add(box((0.076, 0.49, 0.036), (0, T + 0.265, 0.42), "Gray"))
bar = prism([(0.045, T + 0.03), (0.145, T + 0.012), (0.145, T - 0.035), (0.05, T - 0.045), (-0.05, T - 0.045), (-0.145, T - 0.035), (-0.145, T + 0.012), (-0.045, T + 0.03)], 0.05, "Z", (0, 0, 0.42), "Gray")
handle.add(bar)
handle.add(box((0.03, 0.075, 0.034), (-0.140, T + 0.0, 0.42), "Black"))  # latch

# ------------------------------------------------------------ magazine

hx, hy = MAG
STRAIGHT, CURVE = -0.12, 18  # height where it starts to curve forward, and how far
radius = (0.65 + STRAIGHT) / math.sin(math.radians(CURVE)) - (hy + 0.012)
hinge = (0, WELL_Y + radius, STRAIGHT)


def section(t, grow=0.0, c=0.02):
    """The magazine's outline partway down the curve, 0 to 1."""
    spin = Matrix.Rotation(math.radians(CURVE * t), 4, "X")
    at = Matrix.Translation(hinge) @ spin @ Matrix.Translation(-Vector(hinge))
    return [at @ v for v in rounded(hx + grow, hy + grow, c, STRAIGHT, WELL_Y)]


mag.add(loft([rounded(hx, hy, 0.02, 0.17, WELL_Y), section(0), section(0.33), section(0.66), section(0.96)], "Gray"))
mag.add(loft([section(0.93, 0.012), section(1, 0.012)], "Black"))  # floor plate
for side in (-1, 1):
    # ribs pressed into the sides, and the feed lips
    for y in (-0.06, 0.06):
        rib = []
        for t in (0.08, 0.45, 0.85):
            spin = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(CURVE * t), 4, "X") @ Matrix.Translation(-Vector(hinge))
            rib.append([spin @ Vector((side * x, WELL_Y + y + b, STRAIGHT)) for x, b in ((0.06, -0.022), (hx + 0.009, -0.012), (hx + 0.009, 0.012), (0.06, 0.022))])
        mag.add(loft(rib, "Gray"))
    mag.add(prism([(side * 0.066, 0.16), (side * 0.066, 0.195), (side * 0.042, 0.212), (side * 0.042, 0.16)], 0.17, "Y", color="Gray").deform(lambda v: (v.z, v.y - 0.24, v.x)))
for x, z in ((-0.018, 0.186), (0.028, 0.165)):  # rounds
    mag.add(lathe([(0.027, -0.135), (0.027, 0.04), (0.016, 0.06), (0, 0.135)], 6, "Y", "Mustard").move(x, WELL_Y, z))

g.finish()

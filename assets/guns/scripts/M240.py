"""M240B machine gun: gray riveted receiver, black stock, cover and handguard, perforated
heat shield, folded bipod, and a brass belt running down into an olive box on the left.

Everything here is modeled around the gun's own plane (barrel, grip, sights) at x = 0 and
shifted by GUN_X at the very end, because the ammo box makes the size box lopsided.

Along the length: butt -3.15, receiver -1.9 to 0.78, grip -1.7, cover -1.4 to 0.03, feed
tray -0.5 to 0, carry handle 0.62, handguard 0.8 to 1.6, gas block 1.8, front sight 2.6.
"""

from gunkit import *

GUN_X = 0.12  # x of the barrel, grip and sights in the size box

# heights
BORE = 0.26
GAS = 0.02  # gas tube, under the barrel
BOTTOM, DECK = -0.12, 0.365  # receiver; the deck is what the cover closes onto
SIGHTS = 0.75

W = 0.17  # half width of the receiver
REAR, NOSE = -1.9, 0.78  # receiver ends

# top cover
HINGE_Y, HINGE_Z = 0.06, 0.44
COVER_BACK, COVER_FRONT, COVER_W = -1.4, 0.03, 0.15
COVER_LOW, COVER_TOP, ROOF = 0.38, 0.58, 0.5  # LOW leaves a gap over the tray; ROOF is the ceiling of its hollow inside

# belt and box; rounds point forward and are centered on FEED_Y
FEED_Y = -0.26
TRAY = 0.37  # top of the feed tray
ROUND_R, ROUND_L = 0.045, 0.42
BELT = [  # (x, z) of each round, from the innermost one down to the box
    (0.07, 0.425), (-0.03, 0.425), (-0.13, 0.425), (-0.23, 0.42), (-0.312, 0.365),
    (-0.357, 0.275), (-0.366, 0.175), (-0.36, 0.075), (-0.368, -0.025), (-0.362, -0.125),
]
BOX_X, BOX_Y, BOX_Z = (-0.52, 0.0), (-0.57, 0.05), (-0.75, -0.15)
MOUTH_X = (-0.49, -0.215)  # opening in the top of the box

# charging handle: a bar in a slot on the right side, with a knob at its rear end
SLOT_Y, SLOT_Z = (-1.8, -0.3), 0.06
BAR_Y = (-0.99, -0.36)


def octagon(hx, hz, c, y=0.0, x=0.0, z=0.0):
    """Rectangle with cut corners, facing Y. For lofts along the barrel."""
    pts = [(hx, -hz + c), (hx, hz - c), (hx - c, hz), (-hx + c, hz), (-hx, hz - c), (-hx, -hz + c), (-hx + c, -hz), (hx - c, -hz)]
    return [(x + u, y, z + v) for u, v in pts]


def rail(y0, y1, teeth, low, high):
    """Side outline (y, z) of a toothed accessory rail."""
    step = (y1 - y0) / (teeth - 0.5)
    pts, mid = [(y0, low)], (low + high) / 2
    for i in range(teeth):
        a = y0 + i * step
        pts += [(a, high), (a + step / 2, high)]
        if i < teeth - 1:
            pts += [(a + step / 2, mid), (a + step, mid)]
    return pts + [(y1, low)]


def stud(r, h, side, x, y, z, color):
    """A shallow cone on a side face: rivets, and black ones pass for holes."""
    return lathe([(r, -0.003), (0, h)], 6, "X", color).scale(x=side).move(side * x, y, z)


def cartridge(x, z, length=ROUND_L):
    b = FEED_Y - length / 2
    profile = [(1, 0), (1, 0.6), (0.62, 0.68), (0.55, 0.85), (0, 1)]
    return lathe([(ROUND_R * r, b + length * t) for r, t in profile], 6, "Y", "Mustard").move(x, 0, z)


g = Gun("M240")
g.point("Grip", (GUN_X, -1.68, -0.42))
g.point("LeftHand", (GUN_X, 1.1, -0.27))
g.point("Muzzle", (GUN_X, 3.15, BORE))
g.point("Eject", (GUN_X, -0.8, BOTTOM))  # the real gun drops its casings out of the bottom

# ---------------------------------------------------------------------- Body
body = g.piece("Body")

# receiver: one side outline, from the rear along the bottom and back over the top
receiver = prism([
    (REAR, BOTTOM), (NOSE, BOTTOM), (NOSE, 0.13), (0.5, 0.15), (0.5, 0.38), (0.42, 0.46), (0.2, 0.46),
    (0.14, DECK), (-1.42, DECK), (-1.42, 0.45), (REAR + 0.06, 0.41), (REAR, 0.36),
], 2 * W, "X", color="Gray")
receiver.bevel(0.025, where=lambda c, d: abs(d.x) < 0.1 and abs(d.y) > 0.5)
cut(receiver,
    box((0.17, 0.81, 0.4), (0, -0.945, DECK), "Black"),  # bolt channel, seen with the cover up
    box((0.1, SLOT_Y[1] - SLOT_Y[0], 0.1), (W + 0.01, sum(SLOT_Y) / 2, SLOT_Z), "Black"),
    box((0.2, 0.3, 0.1), (0, -0.8, BOTTOM), "Black"))  # ejection port
body.add(receiver)
# bolt, in its channel; it stands proud of the deck, which hides the gap under the cover
body.add(box((0.12, 0.76, 0.2), (0, -0.945, 0.3), "Gray", bevel=0.02))

# feed tray, sticking out on the left where the belt comes in
body.add(box((0.37, 0.5, 0.03), (-0.035, FEED_Y, TRAY - 0.015), "Black"))
body.add(box((0.045, 0.47, 0.016), (0, FEED_Y, TRAY - 0.001), "Gray"))

# hinge lugs outside the cover, and the takedown pins
for s in (-1, 1):
    body.add(prism([(0.0, 0.33), (0.12, 0.33), (0.12, 0.46), (0.09, 0.5), (0.03, 0.5), (0.0, 0.46)], 0.035, "X", (s * 0.178, 0, 0), "Gray"))
body.add(cylinder(0.05, 0.42, "X", 8, (0, 0.32, -0.07), "Black"))

# rivets
for s in (-1, 1):
    for y, z in ((-1.8, 0.28), (-1.8, -0.05), (-1.42, 0.24), (-1.05, 0.24), (-0.68, 0.24), (0.08, 0.24), (0.4, 0.24), (0.62, 0.02)):
        body.add(stud(0.03, 0.014, s, W, y, z, "Gray"))
# stiffening strip along the left side, and the lugs the box hangs between
body.add(box((0.03, 0.95, 0.05), (-W - 0.005, -1.2, 0.06), "Black", bevel=0.012))
for y in (FEED_Y - 0.225, FEED_Y + 0.225):
    body.add(box((0.05, 0.05, 0.16), (-W - 0.015, y, 0.02), "Black"))

# stock: level top at the butt, thin neck, toe stepping down behind the hand
body.add(loft([octagon(w, (t - b) / 2, c, y, 0, (t + b) / 2) for y, t, b, w, c in (
    (-3.12, 0.35, -0.31, 0.12, 0.05), (-2.85, 0.31, -0.29, 0.12, 0.05), (-2.5, 0.23, -0.25, 0.115, 0.05),
    (-2.4, 0.2, -0.13, 0.11, 0.05), (-2.2, 0.18, -0.1, 0.105, 0.05), (-2.02, 0.23, -0.1, 0.125, 0.05),
    (REAR + 0.02, 0.33, -0.1, 0.145, 0.04))], "Black"))
body.add(box((0.23, 0.05, 0.64), (0, -3.125, 0.02), "Black", bevel=0.015))  # butt plate
for s in (-1, 1):
    for i in range(3):  # ribs on the butt
        body.add(box((0.02, 0.035, 0.36), (s * 0.12, -3.0 + i * 0.1, 0.01), "Black"))

# trigger housing, grip, guard and trigger
body.add(prism([(-1.88, -0.1), (-1.84, -0.2), (-1.12, -0.2), (-1.06, -0.1)], 0.22, "X", color="Black"))
body.add(loft([[(x, y0 + y, z) for x, y, _ in ((u, v, 0) for u, _, v in octagon(w, d, 0.04))]
               for z, y0, d, w in ((-0.18, -1.64, 0.13, 0.085), (-0.3, -1.65, 0.105, 0.08), (-0.48, -1.7, 0.115, 0.085), (-0.64, -1.76, 0.12, 0.085), (-0.68, -1.77, 0.105, 0.075))], "Black"))
body.add(prism([(-1.56, -0.4), (-1.2, -0.4), (-1.12, -0.33), (-1.12, -0.18), (-1.16, -0.18), (-1.16, -0.32), (-1.215, -0.365), (-1.56, -0.365)], 0.08, "X", color="Black"))
body.add(prism([(-1.4, -0.18), (-1.32, -0.18), (-1.34, -0.26), (-1.31, -0.33), (-1.34, -0.33), (-1.39, -0.26)], 0.04, "X", color="Gray"))

# rear sight: base and an upright leaf with a square aperture
body.add(prism([(-1.84, 0.4), (-1.48, 0.4), (-1.5, 0.5), (-1.72, 0.5)], 0.16, "X", color="Black"))
rect = lambda x, z0, z1: [(z0, -x), (z1, -x), (z1, x), (z0, x)]
body.add(hollow_prism(rect(0.074, 0.48, SIGHTS), rect(0.035, 0.6, 0.71), 0.05, "Y", (0, -1.56, 0), "Black"))
body.add(cylinder(0.035, 0.26, "X", 6, (0, -1.56, 0.53), "Gray"))  # elevation knobs

# barrel and gas tube
body.add(lathe([(0.085, 0.45), (0.085, 1.75), (0.07, 1.85), (0.07, 2.85)], 12, "Y", "Black").move(0, 0, BORE))
body.add(cylinder(0.075, 0.3, "Y", 8, (0, 1.65, GAS), "Gray"))

# flash hider: a tube whose middle is pinched into six flutes, and a dark bore
flute = lambda y, r, dip: [((r - dip * (i % 2)) * math.cos(math.pi * i / 6), y, BORE + (r - dip * (i % 2)) * math.sin(math.pi * i / 6)) for i in range(12)]
body.add(loft([flute(2.78, 0.08, 0), flute(2.81, 0.095, 0), flute(2.86, 0.095, 0), flute(2.9, 0.095, 0.035), flute(3.05, 0.095, 0.035),
               flute(3.09, 0.095, 0), flute(3.15, 0.095, 0), flute(3.15, 0.055, 0), flute(3.0, 0.05, 0)], "Black")
         .paint("Gray", lambda c, n: 2.78 < c.y < 2.86 or n.y > 0.9 and c.y > 3.1))

# front sight: clamp, tower, ears and post
body.add(cylinder(0.1, 0.2, "Y", 10, (0, 2.58, BORE), "Gray"))
body.add(loft([[(sx * x, y, z) for sx, y in ((1, y0), (1, y1), (-1, y1), (-1, y0))]
               for z, x, y0, y1 in ((0.3, 0.06, 2.49, 2.67), (0.58, 0.05, 2.52, 2.65))], "Gray"))
for s in (-1, 1):
    body.add(prism([(2.53, 0.55), (2.64, 0.55), (2.64, 0.7), (2.61, SIGHTS), (2.56, SIGHTS), (2.53, 0.7)], 0.025, "X", (s * 0.05, 0, 0), "Black"))
body.add(box((0.025, 0.03, 0.14), (0, 2.585, 0.63), "Black"))

# gas block with its fin, and the regulator
body.add(prism([(1.7, -0.08), (1.98, -0.08), (2.02, 0.1), (2.02, 0.34), (1.95, 0.45), (1.9, 0.45), (1.76, 0.35), (1.7, 0.34)], 0.2, "X", color="Gray")
         .bevel(0.02, where=lambda c, d: abs(d.x) < 0.1 and c.z > 0.2))
body.add(lathe([(0.06, 1.95), (0.06, 2.06), (0.085, 2.07), (0.085, 2.18), (0.05, 2.2)], 8, "Y", ["Gray", "Black", "Black", "Black", "Gray"]).move(0, 0, GAS))

# heat shield over the barrel, with its rows of holes
arch = [(-0.15, 0.14), (-0.15, 0.31), (-0.09, 0.385), (0.09, 0.385), (0.15, 0.31), (0.15, 0.14)]
body.add(loft([[(x * k, y, BORE + (z - BORE) * k) for x, z in arch] for y, k in ((0.78, 0.92), (0.81, 1), (1.6, 1), (1.63, 0.92))], "Gray"))
for s in (-1, 1):
    for i in range(7):
        body.add(stud(0.043, 0.009, s, 0.15, 0.89 + i * 0.105, 0.245, "Black"))

# handguard with three rails
body.add(loft([octagon(0.15 * k, 0.14 * k, 0.05, y, 0, -0.02) for y, k in ((0.74, 0.92), (0.78, 1), (1.62, 1), (1.66, 0.92))], "Black"))
for s in (-1, 1):  # turned on their sides
    body.add(prism(rail(0.86, 1.56, 5, 0.13, 0.19), 0.1, "X", color="Black").rotate("Y", s * 90).move(0, 0, 0.0))

# bipod: a yoke under the gas block and two legs folded back under the handguard
body.add(box((0.3, 0.13, 0.12), (0, 1.84, -0.12), "Black", bevel=0.03))
for s in (-1, 1):
    legs = [(1.86, -0.17, 0.04, 0.045), (1.6, -0.205, 0.035, 0.035), (0.45, -0.205, 0.045, 0.04)]
    body.add(loft([octagon(w, h, 0.012, y, s * 0.095, z)[::1] for y, z, w, h in legs], "Gray"))
    body.add(prism([(0.5, -0.17), (0.5, -0.25), (0.36, -0.27), (0.27, -0.2), (0.29, -0.16), (0.38, -0.2)], 0.14, "X", (s * 0.095, 0, 0), "Black"))

# carry handle: clamped to the barrel, leaning right so it's clear of the sights
LEAN = 30
handle = [
    cylinder(0.115, 0.13, "Y", 10, (0, 0.66, BORE), "Black"),
    box((0.06, 0.08, 0.4), (0, 0.66, BORE + 0.24), "Gray", bevel=0.015),
    lathe([(0.035, 0.18), (0.05, 0.2), (0.042, 0.3), (0.05, 0.42), (0.042, 0.56), (0.05, 0.62)], 8, "Y", "Black").move(0, 0, BORE + 0.41),
]
for shell in handle:
    body.add(shell.rotate("Y", LEAN, (0, 0, BORE)))

# --------------------------------------------------------------------- Cover
cover = g.piece("Cover", pivot=(GUN_X, HINGE_Y, HINGE_Z), turn=("X", -70))
mid, length = (COVER_BACK + COVER_FRONT) / 2, COVER_FRONT - COVER_BACK
c = 0.045
lid = prism([(COVER_LOW, -COVER_W), (COVER_TOP - c, -COVER_W), (COVER_TOP, -COVER_W + c), (COVER_TOP, COVER_W - c), (COVER_TOP - c, COVER_W), (COVER_LOW, COVER_W)],
            length, "Y", (0, mid, 0), "Black")
cut(lid,
    box((0.24, length - 0.1, 0.3), (0, mid - 0.01, ROOF - 0.15), "Black"),  # hollow underneath
    box((0.2, 0.5, 0.3), (-0.15, FEED_Y, ROOF - 0.155), "Black"))  # the belt's way in
cover.add(lid)
cover.add(cylinder(0.055, 0.28, "X", 8, (0, HINGE_Y, HINGE_Z), "Gray"))
cover.add(prism(rail(-1.3, -0.1, 8, COVER_TOP - 0.02, COVER_TOP + 0.045), 0.14, "X", color="Black"))
# feed lever and pawls, seen when it's open
cover.add(prism([(-0.04, -1.28), (0.05, -1.28), (0.02, -0.55), (-0.02, -0.55)], 0.05, "Z", (0, 0, ROOF - 0.015), "Gray"))
cover.add(box((0.2, 0.26, 0.03), (0, FEED_Y, ROOF - 0.003), "Gray"))
for s in (-1, 1):  # latches
    cover.add(box((0.03, 0.11, 0.06), (s * COVER_W, -1.32, 0.44), "Gray"))

# ---------------------------------------------------------------------- Bolt
bolt = g.piece("Bolt", move=(0, -0.7, 0))
bolt.add(box((0.05, BAR_Y[1] - BAR_Y[0], 0.075), (W, sum(BAR_Y) / 2, SLOT_Z), "Gray", bevel=0.012))
bolt.add(lathe([(0.035, W), (0.035, W + 0.04), (0.05, W + 0.05), (0.05, 0.27), (0.04, 0.28)], 8, "X", "Black").move(0, BAR_Y[0] + 0.07, SLOT_Z))

# ---------------------------------------------------------------------- Belt
belt = g.piece("Belt", pivot=(GUN_X - W, FEED_Y, BELT[0][1]), move=(-0.6, 0, 0.35))
for x, z in BELT:
    belt.add(cartridge(x, z))
# links: one black strap threaded along the rounds
strap = []
for i, (x, z) in enumerate(BELT):
    a, b = Vector(BELT[max(i - 1, 0)]), Vector(BELT[min(i + 1, len(BELT) - 1)])
    t = (b - a).normalized()
    n = Vector((-t.y, t.x)) * 0.036
    strap.append([(x + k * n.x, FEED_Y - 0.1 + y, z + k * n.y) for k, y in ((1, -0.06), (1, 0.06), (-1, 0.06), (-1, -0.06))])
belt.add(loft(strap, "Black"))

# ------------------------------------------------------------------ Magazine
mag = g.piece("Magazine", pivot=(GUN_X + sum(BOX_X) / 2, FEED_Y, BOX_Z[1]), move=(0, 0, -1))


def outline(x, y, z, c):
    """Cut-cornered rectangle facing Z, between x[0], x[1] and y[0], y[1]."""
    hx, hy = (x[1] - x[0]) / 2, (y[1] - y[0]) / 2
    return [(sum(x) / 2 + u, sum(y) / 2 + v, z) for u, _, v in octagon(hx, hy, c)]


mouth_y = (BOX_Y[0] + 0.03, BOX_Y[1] - 0.03)
inset = lambda r, d: (r[0] + d, r[1] - d)
STEP = 0.012  # the sides sit this far in from the rim, base and ribs
can = loft([
    outline(inset(BOX_X, 0.03), inset(BOX_Y, 0.03), BOX_Z[0], 0.03), outline(BOX_X, BOX_Y, BOX_Z[0] + 0.03, 0.04),
    outline(inset(BOX_X, STEP), inset(BOX_Y, STEP), BOX_Z[0] + 0.05, 0.04), outline(inset(BOX_X, STEP), inset(BOX_Y, STEP), BOX_Z[1] - 0.075, 0.04),
    outline(BOX_X, BOX_Y, BOX_Z[1] - 0.06, 0.04), outline(BOX_X, BOX_Y, BOX_Z[1], 0.04),
    outline(MOUTH_X, mouth_y, BOX_Z[1], 0.02), outline(MOUTH_X, mouth_y, BOX_Z[1] - 0.12, 0.02),
], "Olive")
can.paint("Black", lambda c, n: BOX_Z[1] - 0.13 < c.z < BOX_Z[1] - 0.02 and MOUTH_X[0] - 0.005 < c.x < MOUTH_X[1] + 0.005 and mouth_y[0] - 0.005 < c.y < mouth_y[1] + 0.005)
mag.add(can)
for k in (-1, 1):  # ribs on the left, back and front
    for z in (BOX_Z[0] + 0.2, BOX_Z[1] - 0.24):
        rib = 0.05
        if k == 1:
            mag.add(box((0.03, BOX_Y[1] - BOX_Y[0] - 0.12, rib), (BOX_X[0] + 0.018, FEED_Y, z), "Olive"))
        mag.add(box((BOX_X[1] - BOX_X[0] - 0.12, 0.03, rib), (sum(BOX_X) / 2, FEED_Y + k * 0.293, z), "Olive"))
mag.add(box((0.03, 0.16, 0.14), (BOX_X[0] + 0.018, FEED_Y, -0.24), "Black"))  # latch
mag.add(box((0.02, 0.38, 0.32), (-0.195, FEED_Y, -0.06), "Black"))  # hanger, between the lugs on the receiver
for x in (-0.44, -0.35, -0.26):  # top layer of rounds
    mag.add(cartridge(x, -0.235))

# onto the size box
for p in g.pieces.values():
    for shell in p.shells:
        shell.move(x=GUN_X)
g.finish()

"""What the AK47 and the RPK have in common: the receiver with everything on it, the
bolt, the gas tube and handguards, the grip and the rounds.

Both guns are modeled in the AK47's space, so that everything here lands in the same
place relative to `Grip` and one set of animations fits both. The RPK slides its finished
model into its own size box with `recenter`.

Along the gun (Y), in the AK47's space:
    -2.20 butt   -0.88 receiver starts   -0.70 grip   -0.33 trigger
    -0.04..0.36 magazine well   0.22 bolt handle   0.47 receiver ends
    0.50..1.04 handguard   1.18 gas block
"""

from gunkit import *

BORE = 0.39  # height of the barrel's axis
GAS = 0.515  # height of the gas tube's axis
FLOOR, RAIL = 0.17, 0.36  # bottom of the receiver, and its top edge, where the cover sits

GRIP = (0, -0.70, -0.06)
LEFT_HAND = (0, 0.77, 0.19)
EJECT = (0.095, 0.06, 0.42)

HANDLE_Y = 0.22  # the bolt handle, when closed
BOLT_TRAVEL = (0, -0.55, 0)
WELL_FRONT, WELL_REAR = 0.36, -0.045
MAG_FRONT, MAG_REAR = 0.35, -0.01  # the magazine's faces inside the well
MAG_PIVOT = (0, MAG_FRONT, FLOOR)
MAG_TURN = ("X", 35)
MAG_TRAVEL = (0, 0, -1)


# ------------------------------------------------------------------ helpers


def ring(y, half, low, high, c, top=None):
    """A chamfered rectangle across the gun at `y`, for lofting stocks and handguards.
    `c` is the chamfer, `top` a different one for the upper corners."""
    t = top or c
    return [
        (half, y, low + c), (half, y, high - t), (half - t, y, high), (t - half, y, high),
        (-half, y, high - t), (-half, y, low + c), (c - half, y, low), (half - c, y, low),
    ]


def level_ring(z, rear, front, half, c, tilt=0.0):
    """The same, but level, for grips. `tilt` raises the front edge by that much."""
    lift = lambda y: z + tilt * (y - rear) / (front - rear)
    points = [
        (half, rear + c), (half, front - c), (half - c, front), (c - half, front),
        (-half, front - c), (-half, rear + c), (c - half, rear), (half - c, rear),
    ]
    return [(x, y, lift(y)) for x, y in points]


def recenter(gun, offset):
    """Move a finished gun, with its points and pivots, into its own size box."""
    offset = Vector(offset)
    for piece in gun.pieces.values():
        if piece.pivot:
            piece.pivot = piece.pivot + offset
        for shell in piece.shells:
            shell.move(*offset)
    for name in gun.points:
        gun.points[name] = gun.points[name] + offset


# ----------------------------------------------------------------- receiver


def add_receiver(body):
    # A U-shaped channel, open on top, with the magazine well cut in its floor.
    channel = prism(
        [(FLOOR, -0.1), (RAIL, -0.1), (RAIL, -0.075), (FLOOR + 0.025, -0.075),
         (FLOOR + 0.025, 0.075), (RAIL, 0.075), (RAIL, 0.1), (FLOOR, 0.1)],
        1.35, "Y", (0, -0.205, 0), "Gray",
    )
    channel.paint("Black", lambda c, n: abs(c.x) < 0.08 and c.z > FLOOR + 0.01 and abs(n.y) < 0.5)
    well = box((0.13, WELL_FRONT - WELL_REAR, 0.2), (0, (WELL_FRONT + WELL_REAR) / 2, FLOOR), "Black")
    # Pressed dimples above the well, which keep the magazine from rattling.
    dimples = [box((0.03, 0.2, 0.06), (side * 0.104, 0.155, 0.255), "Gray") for side in (-1, 1)]
    body.add(cut(channel, well, *dimples))

    # Front block that holds the barrel, with the chamber's dark mouth, and rear block.
    body.add(box((0.17, 0.09, 0.27), (0, 0.418, 0.33), "Gray"))
    body.add(cylinder(0.034, 0.02, "Y", 8, (0, 0.371, BORE), "Black"))
    body.add(loft([ring(-0.885, 0.088, 0.18, 0.43, 0.02, 0.05), ring(-0.79, 0.078, 0.18, 0.527, 0.02, 0.05)], "Black"))
    body.add(box((0.05, 0.04, 0.05), (0, -0.87, 0.46), "Gray", 0.01))  # recoil spring's button

    # Top cover: a thin arch. Its right side is cut away for the bolt handle's slot,
    # which opens up into the ejection port at the front.
    outer = [(0.355, 0.095), (0.44, 0.095), (0.505, 0.077), (0.545, 0.04)]
    inner = [(0.355, 0.075), (0.44, 0.075), (0.492, 0.061), (0.525, 0.032)]
    arch = outer + [(z, -x) for z, x in outer[::-1]] + [(z, -x) for z, x in inner] + inner[::-1]
    cover = prism(arch, 1.205, "Y", (0, -0.2175, 0), "Black")
    slot = [(0.27, 0.3), (0.27, 0.47), (-0.13, 0.47), (-0.17, 0.432), (-0.37, 0.432), (-0.37, 0.3)]
    body.add(cut(cover, prism(slot, 0.12, "X", (0.105, 0, 0), "Black")))

    # Stamped ribs across the cover.
    rib = [(0.47, 0.102), (0.513, 0.087), (0.558, 0.046)]
    rib = rib + [(z, -x) for z, x in rib[::-1]] + [(0.47, -0.084), (0.535, -0.045), (0.535, 0.045), (0.47, 0.084)]
    for y in (-0.26, -0.38, -0.50, -0.62):
        body.add(prism(rib, 0.035, "Y", (0, y, 0), "Black"))

    # Pins and rivets, right through to both sides.
    for y, z in ((0.42, 0.22), (0.42, 0.31), (-0.17, 0.25), (-0.37, 0.31), (-0.83, 0.24)):
        body.add(cylinder(0.017, 0.216, "X", 6, (0, y, z), "Black"))


def add_controls(body, grip_color):
    # Selector on the right, down at fire so that the bolt's slot is open.
    lever = [(-0.62, 0.335), (-0.68, 0.30), (-0.66, 0.25), (-0.60, 0.245), (-0.22, 0.195), (-0.20, 0.225), (-0.54, 0.29)]
    body.add(prism(lever, 0.022, "X", (0.106, 0, 0), "Black"))
    body.add(box((0.03, 0.05, 0.022), (0.118, -0.225, 0.213), "Black"))

    # Trigger guard, trigger and magazine catch.
    guard = [(-0.095, 0.18), (-0.125, 0.0), (-0.16, -0.03), (-0.42, -0.03), (-0.56, 0.06),
             (-0.56, 0.085), (-0.41, -0.005), (-0.17, -0.005), (-0.148, 0.01), (-0.12, 0.18)]
    body.add(prism(guard, 0.075, "X", color="Black"))
    trigger = [(-0.29, 0.18), (-0.315, 0.09), (-0.29, 0.025), (-0.305, 0.02), (-0.35, 0.08), (-0.35, 0.18)]
    body.add(prism(trigger, 0.035, "X", color="Gray"))
    catch = [(-0.055, 0.18), (-0.052, 0.11), (-0.07, 0.05), (-0.09, 0.05), (-0.085, 0.18)]
    body.add(prism(catch, 0.06, "X", color="Gray"))

    # Pistol grip, raked back, a little fatter in the middle of the palm.
    body.add(loft([
        level_ring(0.18, -0.735, -0.475, 0.062, 0.025),
        level_ring(0.08, -0.765, -0.525, 0.072, 0.03),
        level_ring(-0.08, -0.835, -0.60, 0.08, 0.035),
        level_ring(-0.25, -0.905, -0.665, 0.076, 0.035, 0.02),
        level_ring(-0.30, -0.905, -0.69, 0.06, 0.03, 0.03),
    ], grip_color))


def add_bolt(gun):
    """The bolt carrier and its handle. The same mesh in both guns."""
    bolt = gun.piece("Bolt", move=BOLT_TRAVEL)
    carrier = [(0.345, 0.058), (0.455, 0.058), (0.505, 0.03), (0.505, -0.03), (0.455, -0.058), (0.345, -0.058)]
    bolt.add(prism(carrier, 0.52, "Y", (0, 0.08, 0), "Gray"))
    bolt.add(cylinder(0.032, 0.03, "Y", 8, (0, 0.34, BORE), "Black"))  # bolt face
    handle = [(0.022, 0.04), (0.022, 0.122), (0.034, 0.134), (0.034, 0.163), (0.022, 0.175)]
    bolt.add(lathe(handle, 8, "X", "Gray").move(0, HANDLE_Y, 0.402))
    return bolt


# ---------------------------------------------------------------- front end


def add_front(body):
    """Rear sight, handguards, gas tube and gas block. The barrel is each gun's own."""
    # Rear sight block, over the barrel and round the back of the gas tube.
    block = [(0.40, 0.30), (0.40, 0.555), (0.43, 0.575), (0.66, 0.595), (0.735, 0.575), (0.735, 0.31)]
    body.add(prism(block, 0.13, "X", color="Black").bevel(0.015, where=lambda m, d: m.z > 0.5 and abs(d.y) > 0.5))
    # Sight leaf, with the notch at its rear end and the slider that sets the range.
    body.add(box((0.055, 0.28, 0.02), (0, 0.56, 0.588), "Gray").rotate("X", -3, (0, 0.70, 0.588)))
    notch = [(0.585, -0.045), (0.635, -0.045), (0.635, -0.012), (0.613, -0.012), (0.613, 0.012), (0.635, 0.012), (0.635, 0.045), (0.585, 0.045)]
    body.add(prism(notch, 0.03, "Y", (0, 0.415, 0), "Black"))
    body.add(box((0.095, 0.045, 0.036), (0, 0.55, 0.597), "Black"))

    # Lower handguard, swelling in the palm, and the rounder upper one on the gas tube.
    body.add(loft([
        ring(0.475, 0.115, 0.205, 0.42, 0.045, 0.02),
        ring(0.60, 0.145, 0.185, 0.435, 0.055, 0.025),
        ring(0.86, 0.15, 0.185, 0.435, 0.055, 0.025),
        ring(1.03, 0.115, 0.225, 0.42, 0.045, 0.02),
    ], "Rust"))
    body.add(loft([
        ring(0.725, 0.085, 0.45, 0.592, 0.02, 0.045),
        ring(0.80, 0.095, 0.45, 0.607, 0.02, 0.05),
        ring(0.95, 0.095, 0.45, 0.607, 0.02, 0.05),
        ring(1.02, 0.085, 0.45, 0.592, 0.02, 0.045),
    ], "Rust"))
    # Metal band that holds them at the front.
    body.add(loft([ring(1.02, 0.122, 0.217, 0.432, 0.045, 0.02), ring(1.065, 0.122, 0.217, 0.432, 0.045, 0.02)], "Black"))

    # Gas tube, with vents, running into the gas block.
    body.add(cylinder(0.052, 0.48, "Y", 10, (0, 0.95, GAS), "Gray"))
    for y in (1.055, 1.10):
        body.add(box((0.105, 0.022, 0.03), (0, y, GAS), "Black"))
    gas = [(1.13, 0.325), (1.13, 0.575), (1.21, 0.575), (1.31, 0.455), (1.31, 0.325)]
    body.add(prism(gas, 0.135, "X", color="Black").bevel(0.02, where=lambda m, d: abs(d.x) < 0.5))


def front_sight(y, top):
    """Tall tower on the barrel, with a post between two ears."""
    tower = [(y - 0.075, BORE - 0.08), (y - 0.075, BORE + 0.06), (y - 0.035, top - 0.10), (y + 0.035, top - 0.10), (y + 0.06, BORE + 0.06), (y + 0.06, BORE - 0.08)]
    ears = [(top - 0.115, -0.03), (top - 0.08, -0.06), (top, -0.05), (top, -0.034), (top - 0.07, -0.038), (top - 0.09, -0.018),
            (top - 0.09, 0.018), (top - 0.07, 0.038), (top, 0.034), (top, 0.05), (top - 0.08, 0.06), (top - 0.115, 0.03)]
    return [
        prism(tower, 0.085, "X", color="Black"),
        cylinder(0.074, 0.105, "Y", 10, (0, y - 0.005, BORE), "Black"),
        prism(ears, 0.055, "Y", (0, y, 0), "Black"),
        cylinder(0.011, 0.09, "Z", 6, (0, y, top - 0.065), "Gray"),
    ]


# ----------------------------------------------------------------- magazine


def add_feed_end(mag):
    """The part inside the gun: a box with feed lips, and two rounds showing on top."""
    y, long = (MAG_FRONT + MAG_REAR) / 2, MAG_FRONT - MAG_REAR
    neck = box((0.116, long, 0.17), (0, y, 0.215), "Black")
    neck.inset(0.014, -0.04, lambda c, n: n.z > 0.9)
    mag.add(neck)
    for x, z in ((0.018, 0.303), (-0.02, 0.27)):
        case = [(0.030, -0.15), (0.030, 0.04), (0.019, 0.07), (0.019, 0.09), (0, 0.155)]
        mag.add(lathe(case, 6, "Y", ["Mustard", "Mustard", "Mustard", "Rust"]).paint("Mustard", lambda c, n: n.y < -0.9).move(x, y, z))

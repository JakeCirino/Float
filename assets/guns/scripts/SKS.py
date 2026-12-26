"""SKS: a full-stocked semi-automatic carbine, loaded from the top with a stripper clip.

The bolt carrier rides on the receiver, under the rear cover. Its front has a slot, the
clip guide: with the bolt back, the clip stands in it and the rounds go straight down the
magazine well. At rest that slot closes over the breech, so nothing shows through it.

Along the gun, from the real one at 5 studs per meter: muzzle 2.55, front sight 2.37,
bayonet hinge 2.05, gas block 1.3, rear sight 0.15, breech -0.14, magazine -0.2 to -0.76,
trigger -0.93, wrist -1.45, butt -2.55.
"""

from gunkit import *

BORE = 0.27  # height of the barrel's center
GAS = 0.385  # height of the gas tube's center
FOREND = 1.3  # front end of the stock
BREECH = -0.14  # rear face of the receiver ring, where the bolt closes
RAIL = 0.3  # top of the receiver's side walls
TRAVEL = 0.5  # how far the bolt moves
WELL_FRONT, WELL_BACK, WELL_FLOOR = -0.235, -0.75, -0.285

g = Gun("SKS")
g.point("Grip", (0, -1.45, 0.0))
g.point("LeftHand", (0, 0.6, 0.03))
g.point("Muzzle", (0, 2.55, BORE))
g.point("Eject", (0.09, -0.45, 0.36))
body = g.piece("Body")
bolt = g.piece("Bolt", move=(0, -TRAVEL, 0))


def both(half):
    """A closed outline from its right half, listed top to bottom."""
    return half + [(-x, z) for x, z in reversed(half)]


def section(y, top, bottom, w):
    """One slice of the stock: flat on top, rounded below, widest just above the middle."""
    h = top - bottom
    half = [(0.55 * w, top), (0.87 * w, top - 0.12 * h), (w, top - 0.4 * h),
            (0.92 * w, bottom + 0.28 * h), (0.62 * w, bottom + 0.07 * h), (0.25 * w, bottom)]
    return [(x, y, z) for x, z in both(half)]


def along_y(half, y0, y1, color=None):
    """A right-half outline of (x, z) points, mirrored and run from y0 to y1."""
    return prism([(z, x) for x, z in both(half)], y1 - y0, "Y", (0, (y0 + y1) / 2, 0), color)


# ------------------------------------------------------------------ the wood

# Stock: slim forend, deep enough at the magazine, a thin wrist that swells into the
# semi-pistol grip, then the comb and a deep butt.
stock = loft([section(*s) for s in (
    (FOREND, 0.265, 0.07, 0.112),
    (0.7, 0.265, 0.035, 0.13),
    (0.1, 0.23, -0.02, 0.146),
    (-0.15, 0.2, -0.04, 0.15),
    (-0.85, 0.2, -0.045, 0.15),
    (-1.15, 0.2, -0.05, 0.135),
    (-1.39, 0.2, -0.125, 0.137),
    (-1.49, 0.165, -0.21, 0.112),
    (-1.58, 0.128, -0.248, 0.112),
    (-1.68, 0.122, -0.252, 0.12),
    (-2.05, 0.11, -0.345, 0.138),
    (-2.5, 0.085, -0.485, 0.142),
)], "Brown")
# Groove under the forend, for the bayonet's blade.
groove = lambda width, top: box((width, 0.6, 0.2), (0, 1.23, top - 0.1), "Black")
cut(stock, box((0.14, 0.55, 0.8), (0, (WELL_FRONT + WELL_BACK) / 2, 0), "Black"), groove(0.05, 0.14))
body.add(stock)
# Its crossbolt, which takes the recoil.
body.add(cylinder(0.026, 0.312, "X", 8, (0, -0.1, 0.1), "Gray"))

# Upper handguard, over the gas tube.
half = [(0.03, 0.455), (0.075, 0.435), (0.1, 0.385), (0.112, 0.31), (0.112, 0.25)]
guard = along_y(half, 0.34, 1.04, "Brown")
guard.bevel(0.015, where=lambda m, d: abs(d.y) < 0.5 and (m.y > 1.03 or m.y < 0.35))
body.add(guard)

# Buttplate.
body.add(loft([section(-2.49, 0.09, -0.49, 0.147), section(-2.535, 0.09, -0.5, 0.147), section(-2.55, 0.07, -0.48, 0.13)], "Gray"))

# Steel cap on the end of the forend.
cap = loft([section(1.185, 0.281, 0.05, 0.135), section(1.325, 0.272, 0.058, 0.122)], "Black")
body.add(cut(cap, groove(0.062, 0.146)))

# --------------------------------------------------------- barrel and front end

# Barrel, with an open muzzle.
body.add(lathe([(0, 0.05), (0.056, 0.05), (0.052, 1.4), (0.048, 2.535), (0.04, 2.55), (0.025, 2.55), (0.025, 2.4), (0, 2.4)], 12, "Y",
               ["Gray", "Gray", "Gray", "Gray", "Steel", "Black", "Black"]).move(0, 0, BORE))

# Gas tube, and the block that joins it to the barrel, sloping forward.
body.add(cylinder(0.052, 0.3, "Y", 10, (0, 1.12, GAS), "Gray"))
body.add(cylinder(0.066, 0.05, "Y", 10, (0, 1.06, GAS), "Black"))
block = prism([(1.2, 0.2), (1.44, 0.2), (1.44, 0.32), (1.36, 0.45), (1.2, 0.45)], 0.15, "X", color="Black")
body.add(block.bevel(0.022))

# Cleaning rod, under the barrel.
body.add(cylinder(0.014, 1.02, "Y", 6, (0, 1.8, 0.196), "Gray"))

# Front sight: a band on the barrel, a pillar, and the post in its round hood.
body.add(cylinder(0.07, 0.2, "Y", 10, (0, 2.37, BORE), "Black"))
body.add(prism([(2.29, BORE), (2.45, BORE), (2.42, 0.375), (2.32, 0.375)], 0.055, "X", color="Black"))
body.add(pipe(0.076, 0.058, 0.12, "Y", 12, (0, 2.37, 0.5 - 0.076), "Black"))
body.add(box((0.018, 0.03, 0.07), (0, 2.37, 0.4), "Steel"))

# Bayonet, folded back: hinge under the barrel, collar, and a blade that ends in the groove.
body.add(cylinder(0.068, 0.11, "Y", 10, (0, 2.05, BORE), "Black"))
body.add(box((0.05, 0.11, 0.13), (0, 2.05, 0.155), "Black", 0.015))
body.add(cylinder(0.018, 0.09, "X", 8, (0, 2.05, 0.125), "Steel"))
body.add(box((0.06, 0.24, 0.07), (0, 1.9, 0.12), "Gray"))
body.add(box((0.075, 0.03, 0.13), (0, 1.775, 0.13), "Black"))


def blade(y, top, edge, w):
    return [(-w, y, top), (w, y, top), (w, y, (top + edge) / 2), (0.003, y, edge), (-0.003, y, edge), (-w, y, (top + edge) / 2)]


body.add(loft([blade(1.78, 0.155, 0.075, 0.014), blade(1.1, 0.15, 0.08, 0.014), blade(0.96, 0.128, 0.115, 0.006)], "Steel"))

# ------------------------------------------------------------------- receiver

# Receiver: a long tray. The bolt runs in the channel, which opens into the magazine well.
receiver = box((0.22, 1.39, 0.17), (0, -0.675, RAIL - 0.085), "Black")
cut(receiver,
    box((0.164, 1.17, 0.2), (0, BREECH - 0.575, 0.31), "Gray"),
    box((0.112, 0.525, 0.4), (0, (WELL_FRONT + WELL_BACK) / 2, 0.2), "Gray"))
body.add(receiver)

# Receiver ring, around the chamber.
ring = along_y([(0.05, 0.4), (0.1, 0.36), (0.115, 0.29), (0.115, 0.21)], BREECH, 0.1, "Black")
body.add(ring)

# Breech: fills the clip guide while the bolt is closed. The hole is the chamber.
breech = along_y([(0.035, 0.36), (0.055, 0.34), (0.055, 0.19)], BREECH - 0.084, BREECH + 0.03, "Gray")
body.add(cut(breech, cylinder(0.034, 0.12, "Y", 8, (0, BREECH - 0.1, BORE), "Black")))

# Rear cover, hollow: the bolt slides back into it.
half = [(0.05, 0.435), (0.1, 0.405), (0.125, 0.35), (0.125, 0.28)]
cover = along_y(half, -1.36, -0.75, "Black")
cover.deform(lambda v: (v.x, v.y + (0.045 if v.y < -1 and v.z > 0.42 else 0.015 if v.y < -1 and v.z > 0.4 else 0), v.z))
hollow = [(0.045, 0.415), (0.088, 0.392), (0.107, 0.345), (0.107, 0.2)]
body.add(cut(cover, along_y(hollow, -1.295, -0.6, "Black")))

# Takedown lever, on the right at the back of the cover.
body.add(cylinder(0.026, 0.04, "X", 8, (0.135, -1.24, 0.315), "Gray"))
body.add(box((0.022, 0.035, 0.09), (0.14, -1.245, 0.355), "Gray", 0.008))

# Rear sight: its base, and a leaf that rises to the notch, with the range slider on it.
base = along_y([(0.055, 0.425), (0.085, 0.4), (0.095, 0.2)], 0.0, 0.35, "Black")
body.add(base)
leaf = prism([(0.33, 0.425), (0.33, 0.44), (-0.03, 0.472), (-0.03, 0.452)], 0.075, "X", color="Gray")
body.add(leaf)
body.add(box((0.11, 0.05, 0.04), (0, 0.17, 0.452), "Black", 0.008))
for s in (-1, 1):
    body.add(box((0.032, 0.03, 0.05), (s * 0.026, -0.025, 0.47), "Black"))

# ------------------------------------------------------ magazine and trigger

# Magazine: fixed, hinged at the front, short and angled. Hollow to its floor.
mag = prism([(-0.2, 0.18), (-0.2, -0.1), (-0.3, -0.255), (-0.36, -0.29), (-0.72, -0.315), (-0.775, -0.29), (-0.79, 0.18)], 0.19, "X", color="Black")
mag.bevel(0.022, where=lambda m, d: abs(d.x) < 0.5 and m.z < 0.17)
cut(mag, prism([(WELL_FRONT, 0.3), (WELL_FRONT, -0.09), (-0.32, -0.245), (-0.36, -0.265), (WELL_BACK, WELL_FLOOR), (WELL_BACK, 0.3)], 0.1, "X", color="Gray"))
body.add(mag)
# Follower, at the bottom so that the rounds have room.
body.add(prism([(-0.36, -0.275), (-0.36, -0.258), (-0.72, -0.276), (-0.72, -0.295)], 0.07, "X", color="Steel"))

# Trigger guard and trigger.
outer = [(-0.76, -0.03), (-0.76, -0.1), (-0.83, -0.2), (-0.98, -0.215), (-1.1, -0.16), (-1.16, -0.03)]
inner = [(-0.785, -0.05), (-0.785, -0.1), (-0.84, -0.18), (-0.975, -0.193), (-1.085, -0.145), (-1.125, -0.05)]
body.add(hollow_prism(outer, inner, 0.07, "X", color="Black"))
body.add(prism([(-0.9, -0.02), (-0.965, -0.02), (-0.955, -0.1), (-0.925, -0.16), (-0.905, -0.155), (-0.92, -0.1)], 0.035, "X", color="Gray"))

# Sling loops: on the left of the forend cap, and under the butt.
body.add(tube([(-0.1, 1.23, 0.21), (-0.163, 1.23, 0.21), (-0.163, 1.23, 0.1), (-0.1, 1.23, 0.1)], 0.012 / math.cos(math.pi / 4), 4, color="Gray"))
body.add(tube([(0, -2.02, -0.32), (0, -2.04, -0.405), (0, -2.18, -0.435), (0, -2.2, -0.36)], 0.014, 4, color="Gray"))

# ----------------------------------------------------------------------- bolt

# Carrier: rides on the receiver's walls. The slot in its front is the clip guide, and the
# breech fills it when the bolt is closed.
FRONT = BREECH - 0.01
SLOT = FRONT - 0.09
half = [(0.04, 0.4), (0.077, 0.38), (0.095, 0.34), (0.095, RAIL + 0.01)]
carrier = along_y(half, -0.78, FRONT, "Steel")
bolt.add(cut(carrier, box((0.13, 0.18, 0.4), (0, FRONT, 0.3), "Gray")))

# The bolt itself, under the carrier and in the channel.
bolt.add(box((0.144, SLOT - 0.005 + 0.775, 0.13), (0, (SLOT - 0.005 - 0.775) / 2, 0.285), "Steel"))

# Handle, on the right: a stem and a rounded knob.
stem = lathe([(0.026, 0.075), (0.02, 0.12), (0.028, 0.145), (0.028, 0.165), (0.016, 0.175)], 8, "X", "Steel")
bolt.add(stem.move(0, FRONT - 0.055, 0.345))

g.finish()

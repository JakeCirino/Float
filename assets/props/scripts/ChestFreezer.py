"""Chest freezer: long rounded White box under a thick overhanging lid, Gray gasket seam.

Shares the fridge's look: fat rounded corners, a recessed plinth, Gray fittings. The lid
fills the whole 6 x 3, so the handle sits in a notch cut into the lid's front edge.
"""

from propkit import *

p = Prop("ChestFreezer")

HX, HY = 2.85, 1.35  # half size of the body
FLOOR, RIM, LID = -1.2, 0.78, 0.96  # z of the body's bottom, the gasket and the lid
PANEL = HY - 0.08  # y of the sunken front panel


def plan(inset, r, z, hx=3.0, hy=1.5, notch=None):
    """Rounded rectangle seen from above. `notch` = (half width, y) cuts into the front.
    Each corner is 3 points outside the arc, so it turns in even 30 degree steps, which
    shade smooth."""
    ring = []
    hx, hy, r = hx - inset, hy - inset, r - inset
    k = r / math.cos(math.radians(15))
    for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(3):
            t = math.radians(start + 15 + 30 * i)
            ring.append((sx * (hx - r) + k * math.cos(t), sy * (hy - r) + k * math.sin(t), z))
        if notch and start == 0:
            w, y = notch
            ring += [(w, hy, z), (w, y, z), (-w, y, z), (-w, hy, z)]
    return ring


def louvers(x, y, z, w, h, n, out):
    """A Gray plate with n White slats, sloping like louvers. `out` is +1 front, -1 back."""
    p.add(box((w, 0.1, h), (x, y, z), "Gray"))
    face, step = y + out * 0.05, h / (n + 0.5)
    for i in range(n):
        top = z + (n / 2 - i) * step - 0.05
        slat = [(face - out * 0.04, top), (face + out * 0.1, top - step * 0.5), (face - out * 0.04, top - step * 0.5)]
        p.add(prism(slat, w - 0.24, "X", (x, 0, 0), "White"))


# body topped by the gasket band, with a sunken panel across the front, on a plinth
body = p.add(loft([plan(0, 0.42, z, HX, HY) for z in (FLOOR, RIM, LID + 0.05)], "White"))
body.paint("Gray", lambda c, n: c.z > RIM)
front = lambda c, n: n.y > 0.99 and abs(c.x) < 0.01 and c.z < RIM
body.inset(0.2, 0, front)
body.inset(0.07, -0.08, front)
p.add(box((2 * HX - 0.4, 2 * HY - 0.4, 0.4), (0, 0, -1.3), "Gray"))

# lid, flat on top, and the handle in its notch
NOTCH = (0.98, 1.24)
p.add(loft([plan(i, 0.56, z, notch=NOTCH) for z, i in ((LID, 0), (1.36, 0), (1.5, 0.14))], "White"))
p.add(prism([(1.15, 0.64), (1.42, 0.64), (1.5, 0.74), (1.5, 1.22), (1.38, 1.36), (1.15, 1.36)], 1.66, "X", color="Gray"))

# vent low on the front, compressor grille on the back
louvers(1.45, PANEL, -0.55, 1.3, 0.66, 2, 1)
louvers(0, -HY, -0.25, 3.2, 1.2, 3, -1)

p.finish()

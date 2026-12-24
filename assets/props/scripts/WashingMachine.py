"""Front-loading washing machine, a sibling of the Fridge: fat rounded corners, small
bevels, chunky Steel trim proud of a White body, and a recessed Steel plinth.
"""

from propkit import *

p = Prop("WashingMachine")

BACK, FACE = -1.5, 1.24  # y of the body; the door and dial stand proud of FACE, up to 1.5
R = 0.42  # radius of the vertical edges
DOOR_Z = -0.36


def outline(z, inset=0.0, n=3):
    """Rounded rectangle at height z. Insetting keeps the arc centers, so rings line up."""
    ring = []
    k = R - inset
    for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        cx, cy = sx * (1.5 - R), (FACE - R if sy > 0 else BACK + R)
        for i in range(n + 1):
            t = math.radians(start + 90 * i / n)
            ring.append((cx + k * math.cos(t), cy + k * math.sin(t), z))
    return ring


def plate(x0, x1, z0, z1, y0, y1, bevel, color):
    """A block on the front face with a beveled front edge."""
    def ring(y, i):
        return [(x0 + i, y, z0 + i), (x1 - i, y, z0 + i), (x1 - i, y, z1 - i), (x0 + i, y, z1 - i)]
    return loft([ring(y0, 0), ring(y1, bevel)], color)


# body, with a recessed service panel in the back
body = loft([outline(-1.76, 0.1), outline(-1.66), outline(1.86), outline(2.0, 0.14)], "White")
back = lambda c, n: n.y < -0.99 and c.y < BACK + 0.01
body.inset(0.2, 0, back)
body.inset(0.05, -0.2, lambda c, n: back(c, n) and abs(c.x) < 0.1 and abs(c.z) < 0.5, "Steel")
p.add(body)
p.add(box((2.5, 2.24, 0.4), (0, -0.13, -1.8), "Steel"))

# control panel: drawer, two buttons, dial
p.add(plate(-1.2, 1.2, 1.02, 1.74, FACE - 0.1, 1.34, 0.06, "Steel"))
p.add(plate(0.22, 1.06, 1.14, 1.62, 1.3, 1.42, 0.05, "White"))
p.add(box((0.44, 0.1, 0.12), (0.64, 1.42, 1.28), "Black"))
for x in (-0.02, -0.28):
    p.add(box((0.17, 0.14, 0.17), (x, 1.36, 1.38), "Black"))
p.add(cylinder(0.29, 0.2, "Y", 10, (-0.78, 1.37, 1.38), "Black", radius2=0.25, phase=0.5))
p.add(box((0.1, 0.1, 0.24), (-0.78, 1.45, 1.47), "White"))

# door: Steel ring around domed Black glass, with a grip on the side away from the hinge
p.add(lathe(
    [(1.1, FACE - 0.1), (1.1, 1.36), (1.0, 1.46), (0.78, 1.46), (0.7, 1.32), (0, 1.42)],
    16, "Y", ["Steel"] * 4 + ["Black"], phase=0.5,
).move(z=DOOR_Z))
p.add(box((0.2, 0.2, 0.5), (-0.89, 1.4, DOOR_Z), "Black"))

# service panel: vents like the fridge's, and a drain hose that leaves through the bottom
for z in (0.95, 0.55):
    p.add(box((1.3, 0.2, 0.2), (0, -1.33, z), "White"))
p.add(tube([(0.5, -1.2, -0.45), (0.5, -1.35, -0.45), (0.5, -1.35, -1.5)], 0.14, 6, color="Black"))

p.finish()

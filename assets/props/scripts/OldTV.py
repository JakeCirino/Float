"""Boxy CRT set: wood case, bulging screen, knobs and speaker on one side, rabbit ears.

Seen from the front (+Y), the screen is on the left (+X) and the controls on the right (-X).
"""

from propkit import *

p = Prop("OldTV")

LOW, TOP = -1.26, 0.52  # case bottom and top; feet reach -1.5, the antenna 1.5
FACE, REAR = 1.16, -0.45  # y of the case front and back; knobs reach 1.5, vents -1.5


def rounded(x0, x1, z0, z1, i, y, r, top=2, low=2):
    """A rectangle inset by i, at depth y, as a ring for loft. Corners have radius r, in
    `top` steps for the upper two and `low` for the lower two."""
    x0, x1, z0, z1 = x0 + i + r, x1 - i - r, z0 + i + r, z1 - i - r
    ring = []
    for cx, cz, start, n in ((x1, z1, 0, top), (x0, z1, 90, top), (x0, z0, 180, low), (x1, z0, 270, low)):
        for k in range(n + 1):
            t = math.radians(start + 90 * k / n)
            ring.append((cx + r * math.cos(t), y, cz + r * math.sin(t)))
    return ring


# wood case with a chamfered front edge
CASE = (-1.5, 1.5, LOW, TOP)
p.add(loft([rounded(*CASE, i, y, r, 2, 1) for i, y, r in ((0, REAR, 0.24), (0, FACE - 0.1, 0.24), (0.1, FACE, 0.14))], "Brown"))

# tube housing: a step in from the case, tapering to a small flat end with vent slats
p.add(loft([rounded(*CASE, i, y, r, 1, 1) for i, y, r in ((0.12, REAR + 0.1, 0.2), (0.52, -1.4, 0.14))], "Gray"))
for z in (-0.62, -0.37, -0.12):
    p.add(box((1.3, 0.2, 0.12), (0, -1.4, z), "Black"))

# bezel and screen in one piece: gray rim sloping in, then the glass bulging back out
SCREEN = (-0.48, 1.31, LOW + 0.18, TOP - 0.16)
steps = [(0, FACE - 0.1, 0.24), (0, 1.3, 0.24), (0.13, 1.3, 0.2), (0.17, 1.22, 0.2), (0.52, 1.46, 0.18)]
tube_front = loft([rounded(*SCREEN, *s) for s in steps], "Gray")
glass = 3 * 12  # loft orders faces ring by ring, 12 to a ring, then the back and front caps
for i, f in enumerate(tube_front.bm.faces):
    if i >= glass and i != glass + 12:
        f[tube_front.layer] = SWATCH["Black"]
p.add(tube_front)

# control panel: two big knobs over a speaker grille
CX = -0.95
p.add(box((0.66, 0.2, SCREEN[3] - SCREEN[2]), (CX, 1.12, (LOW + TOP) / 2), "Black"))
for z in (0.1, -0.4):
    p.add(lathe([(0.23, 1.15), (0.18, 1.5)], 8, "Y", "Gray", phase=0.5).move(CX, 0, z))
for z in (-0.71, -0.85, -0.99):
    p.add(box((0.52, 0.2, 0.09), (CX, 1.17, z), "Gray"))

# feet
for x in (-1.05, 1.05):
    p.add(box((0.3, 1.3, 0.34), (x, 0.3, -1.33), "Gray"))

# rabbit ears on a chunky base
AY = 0.1
p.add(loft([[(sx * a, AY + sy * b, z) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            for a, b, z in ((0.42, 0.3, TOP - 0.05), (0.26, 0.2, TOP + 0.2))], "Gray"))
p.add(loft([[(x, AY + sy * 0.09, z + sz * 0.12) for sy, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            for x, z in ((-1.2, 1.37), (0, TOP + 0.13), (1.2, 1.37))], "Gray"))
for x in (-1.2, 1.2):
    p.add(box((0.27, 0.27, 0.27), (x, AY, 1.365), "Gray"))

p.finish(smooth_angle=40)  # keeps the bulge of the glass smooth

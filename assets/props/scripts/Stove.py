"""Freestanding stove, built to stand next to Fridge.py: the same pillowed White panels,
flat Steel bar handle and recessed Steel plinth. The panels are sunk into the body's Black
front, which shows as one even GAP around and between them.
"""

from propkit import *

p = Prop("Stove")

W = 1.46  # half width of the body; the cooktop overhangs it to 1.5
TOP = 1.5  # cooktop surface, 0.5 under the top of the collider
BACK, FRONT, FACE = -1.38, 1.0, 1.26  # y of the body's ends and the panels; handle and knobs end at 1.5
GAP = 0.1


def panel(y, z0, z1, w=W, r0=0.0, r1=0.0, inset=0.0, n=1):
    """Rectangle facing Y, 2w wide. r0 cuts the bottom corners, r1 rounds the top ones in
    n steps. 0 leaves a corner square. Insetting keeps the arc centers."""
    ring = []
    corners = [(1, 1, z1, r1, n, 0), (-1, 1, z1, r1, n, 90), (-1, -1, z0, r0, 1, 180), (1, -1, z0, r0, 1, 270)]
    for sx, sz, z, r, steps, start in corners:
        if not r:
            ring.append((sx * (w - inset), y, z - sz * inset))
            continue
        k = max(r - inset, 0.05)
        cx, cz = sx * (w - inset - k), z - sz * (inset + k)
        for i in range(steps + 1):
            t = math.radians(start + 90 * i / steps)
            ring.append((cx + k * math.cos(t), y, cz + k * math.sin(t)))
    return ring


def door(z0, z1, r0=0.0, soft=0.13):
    steps = [(FRONT - 0.04, 0.0), (FACE - soft, 0.0), (FACE, soft)]
    return loft([panel(y, z0, z1, W - GAP, r0, 0, i) for y, i in steps], "White")


# body, plinth
body = loft([panel(y, -1.72, 1.34, W, 0.2, 0, i) for y, i in ((BACK, 0.12), (BACK + 0.12, 0), (FRONT, 0))], "White")
p.add(body.paint("Black", lambda c, n: n.y > 0.9))
p.add(box((2.56, 2.1, 0.4), (0, -0.15, -1.8), "Steel"))

# cooktop, running the full depth so it also caps the back
p.add(loft([[(sx * (1.5 - i), y1 - i if sy > 0 else i - 1.5, z) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            for z, i, y1 in ((1.26, 0, 1.38), (TOP - 0.07, 0, 1.38), (TOP, 0.07, 1.38))], "Black"))

# backguard, with the fridge's fat round corners
p.add(loft([panel(y, 1.4, 2.0, W, 0, 0.4, i, 3) for y, i in ((-1.46, 0.1), (-1.36, 0), (-1.04, 0))], "White"))
p.add(box((0.9, 0.1, 0.22), (0, -1.03, 1.76), "Black"))

# burners: big and small on opposite corners
for x, y, r, n in ((-0.72, 0.72, 0.52, 10), (0.72, 0.72, 0.4, 8), (-0.72, -0.4, 0.4, 8), (0.72, -0.4, 0.52, 10)):
    b = lathe([(r, TOP - 0.03), (r - 0.15, TOP + 0.09), (0, TOP + 0.02)], n, "Z", "Steel", phase=0.5)
    p.add(b.paint("Black", lambda c, m, r=r: m.z > 0 and c.xy.length < (r - 0.15) * 0.75).move(x, y))

# control panel, its top bevel hidden inside the cooktop, and knobs
p.add(door(0.8, 1.42, soft=0.1))
for x in (-1.02, -0.34, 0.34, 1.02):
    p.add(lathe([(0.2, FACE - 0.03), (0.16, 1.5)], 7, "Y", "Black", phase=0.25).move(x, 0, 1.03))

# oven door: window and full-width bar handle
p.add(door(-0.86, 0.8 - GAP))
p.add(box((2.0, 0.1, 0.72), (0, FACE, -0.24), "Black"))
lower = [((-1.2, 1.2), (-0.98, 1.2)), ((-1.2, 1.4), (-0.98, 1.36)), ((-1.1, 1.5), (-0.95, 1.37))]
pairs = lower + [((-a, b), (-c, d)) for (a, b), (c, d) in reversed(lower)]
z, h = 0.4, 0.1
p.add(loft([[(*o, z - h), (*o, z + h), (*i, z + h), (*i, z - h)] for o, i in pairs], "Steel"))

# storage drawer
p.add(door(-1.72 + GAP, -0.86 - GAP, 0.14))
p.add(box((1.3, 0.14, 0.16), (0, FACE, -1.3), "Steel"))

# back: Steel service panel with White vents, set in under the cooktop's overhang
p.add(loft([[(sx * (1.1 - i), y, -0.2 + sz * (1.0 - i)) for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            for y, i in ((BACK + 0.06, 0), (-1.44, 0.07))], "Steel"))
for z in (0.3, -0.05):
    p.add(box((1.5, 0.1, 0.18), (0, -1.44, z), "White"))

p.finish(smooth_angle=31)  # the 45 degree corner cuts stay crisp, the backguard's arc stays smooth

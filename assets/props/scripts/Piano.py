"""Upright piano: a black case that reads by shape, with a big toy-like white keyboard.

Everything is Black except what a player looks for: the keys, the sheet music and the
pedals. Fat chamfers on the lid, sides and shelf catch the light and outline the case.
"""

from propkit import *

p = Prop("Piano")

INNER = 2.56  # half the space between the two sides
FRONT, BACK = 0.0, -0.9  # y of the case between the sides
KEYS_BACK, KEYS_FRONT, KEY_TOP = 0.3, 1.34, 0.22


def slab(x0, x1, outline, color):
    return prism(outline, x1 - x0, "X", ((x0 + x1) / 2, 0, 0), color)


# Sides: one piece each, sweeping forward into an arm at the keyboard.
SIDE = [(-1.38, -2.35), (0.22, -2.35), (0.22, -0.5), (1.26, -0.5), (1.5, -0.26), (1.5, 0.36), (1.32, 0.54),
        (0.62, 0.6), (0.3, 0.92), (0.22, 1.3), (0.22, 2.32), (-1.38, 2.32)]
side = slab(INNER, 2.93, SIDE, "Black")
side.bevel(0.1, where=lambda m, d: m.x > 2.92 and m.z > -0.45 and m.y > -1.3)
p.add(side, side.mirrored("X"))

# Case between the sides
p.add(box((2 * INNER + 0.1, FRONT - BACK, 4.58), (0, (FRONT + BACK) / 2, -0.01), "Black"))


def panel(x0, x1, z0, z1, y0, y1, slope=0.1):
    """A raised panel or beam from y0 to y1, its edges sloping in toward y1."""
    return loft([[(x0 + i, y, z0 + i), (x1 - i, y, z0 + i), (x1 - i, y, z1 - i), (x0 + i, y, z1 - i)]
                 for y, i in ((y0, 0), (y1, slope))], "Black")


p.add(panel(-2.3, 2.3, 1.0, 2.1, FRONT - 0.05, FRONT + 0.1))
p.add(panel(-2.6, 2.6, -2.45, -1.92, FRONT - 0.05, FRONT + 0.2))

# Back: fat beams around three bays, deep enough to hold shadow
for z0, z1 in ((1.72, 2.29), (-2.4, -1.8)):
    p.add(panel(-2.6, 2.6, z0, z1, BACK + 0.05, -1.36, 0.08))
for x in (-0.9, 0.9):
    p.add(panel(x - 0.27, x + 0.27, -1.9, 1.8, BACK + 0.04, -1.33, 0.08))

# Feet along the floor, front legs up to the arms
for sx in (-1, 1):
    p.add(box((0.52, 2.86, 0.3), (2.74 * sx, 0.04, -2.35), "Black").bevel(0.09, where=lambda m, d: m.z > -2.25 and abs(d.x) > 0.9))
    p.add(loft([[(2.75 * sx + a * w, 1.0 + b * w, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for w, z in ((0.12, -2.3), (0.17, -0.95), (0.17, -0.45))], "Black"))

# Lid
p.add(box((6.0, 1.94, 0.26), (0, -0.53, 2.37), "Black").bevel(0.09, where=lambda m, d: m.z > 2.45))

# Keyboard shelf and the fallboard folded back behind the keys
p.add(box((2 * INNER + 0.16, 1.5, 0.42), (0, 0.67, -0.2), "Black").bevel(0.1, where=lambda m, d: m.y > 1.4 and abs(d.x) > 0.9))
p.add(slab(-INNER - 0.04, INNER + 0.04, [(-0.1, -0.1), (0.42, -0.1), (0.42, 0.34), (0.2, 0.86), (-0.1, 0.86)], "Black"))

# Keys: C to E, so the black ones group 2-3-2.
N = 10
pitch = 2 * INNER / N
for i in range(N):
    x = -INNER + pitch * (i + 0.5)
    p.add(box((pitch - 0.07, KEYS_FRONT - KEYS_BACK, 0.36), (x, (KEYS_FRONT + KEYS_BACK) / 2, KEY_TOP - 0.18), "White"))
    if i % 7 not in (2, 6) and i < N - 1:
        x += pitch / 2
        p.add(loft([[(x - w, 0.35, z), (x + w, 0.35, z), (x + w, y, z), (x - w, y, z)]
                    for w, y, z in ((0.15, 0.98, KEY_TOP - 0.05), (0.11, 0.88, KEY_TOP + 0.22))], "Black"))

# Music stand with an open score leaning on it
p.add(box((2.7, 0.42, 0.14), (0, 0.24, 0.95), "Black"))
lean = lambda shell: shell.rotate("X", 9, (0, 0.3, 1.0))
p.add(lean(box((2.4, 0.1, 0.95), (0, 0.24, 1.4), "Black")))
FOLD = 0.14  # how far the outer edges of the pages come forward
p.add(lean(loft([[(x, y, 1.0), (x, y + 0.1, 1.0), (x, y + 0.1, 1.98), (x, y, 1.98)]
                 for x, y in ((-0.92, 0.27 + FOLD), (0, 0.27), (0.92, 0.27 + FOLD))], "White")))
for sx in (-1, 1):
    for z in (1.27, 1.5, 1.73):
        line = box((0.62, 0.1, 0.11), (0, 0, 0), "Black").rotate("Z", sx * math.degrees(math.atan2(FOLD, 0.92)))
        p.add(lean(line.move(0.47 * sx, 0.35 + FOLD / 2, z)))

# Pedals
for x in (-0.55, 0, 0.55):
    p.add(loft([[(x - w, y, z - 0.07), (x + w, y, z - 0.07), (x + w, y, z + 0.07), (x - w, y, z + 0.07)]
                for y, w, z in ((0.1, 0.11, -2.1), (0.85, 0.19, -2.2))], "White"))

p.finish()

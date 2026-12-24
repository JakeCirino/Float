"""Drinks vending machine: a lit window of drinks, button panel and pickup slot.

Built like the Fridge: rounded cabinet, a door standing proud of a recessed Black seam,
and a recessed Black plinth. The window and the slot are real recesses in the door.
"""

from propkit import *

p = Prop("VendingMachine")

TOP, STEPS = 0.5, 3  # corner radius of the cabinet top, and its steps
BACK, SEAM, DOOR, FACE = -1.38, 0.5, 0.68, 1.36  # y of each layer; the buttons end at 1.5
WX0, WX1 = -0.72, 1.68  # x of the window and the slot; the button panel is on the -X side
WINDOW, SLOT = (-1.42, 3.06), (-2.92, -1.86)  # z of each
SILL, DEEP = 0.12, 0.4  # width of the Black trim, and how far the recesses go in


def outline(y, r0, r1, inset=0.0, n1=STEPS):
    """Rounded rectangle, 4 wide less the inset, starting low on +X. Insetting keeps the
    arc centers, so rings line up."""
    ring = []
    corners = [(1, 1, 3.5, r1, n1, 0), (-1, 1, 3.5, r1, n1, 90), (-1, -1, -3.28, r0, 1, 180), (1, -1, -3.28, r0, 1, 270)]
    for sx, sz, z, r, n, start in corners:
        k = max(r - inset, 0.03)
        cx, cz = sx * (2 - inset - k), z - sz * (inset + k)
        for i in range(n + 1):
            t = math.radians(start + 90 * i / n)
            ring.append((cx + k * math.cos(t), y, cz + k * math.sin(t)))
    return ring


def rect(y, x0, x1, z0, z1, inset=0.0):
    return [(x1 - inset, y, z1 - inset), (x0 + inset, y, z1 - inset), (x0 + inset, y, z0 + inset), (x1 - inset, y, z0 + inset)]


def door():
    """The door, with both recesses modeled into its front face."""
    rings = [outline(y, 0.2, TOP, i) for y, i in ((DOOR, 0.0), (FACE - 0.18, 0.0), (FACE, 0.18))]
    n, t = len(rings[0]), STEPS + 1
    verts = [v for r in rings for v in r]
    faces = [tuple(range(n))]
    faces += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in (0, 1) for i in range(n)]
    colors = ["Red"] * len(faces)
    holes = []
    for (z0, z1), back in ((WINDOW, "Sky"), (SLOT, "Black")):
        a = len(verts)
        holes.append(a)
        steps = ((FACE, 0), (FACE, SILL), (FACE - DEEP, SILL + 0.03))
        verts += [v for y, i in steps for v in rect(y, WX0, WX1, z0, z1, i)]
        for k in (0, 4):
            faces += [(a + k + i, a + k + (i + 1) % 4, a + k + 4 + (i + 1) % 4, a + k + 4 + i) for i in range(4)]
        faces.append(tuple(range(a + 8, a + 12)))
        colors += ["Black"] * 4 + [back] * 5
    f, (w, s) = 2 * n, holes  # first vertex of the front outline, the window and the slot
    faces += [
        (f + t - 1, f + t, w + 1, w),  # above, between and below the recesses
        (w + 3, w + 2, s + 1, s),
        (s + 3, s + 2, f + 2 * t + 1, f + 2 * t + 2),
        (*range(f, f + t), w, w + 3, s, s + 3, f + 2 * t + 2, f + 2 * t + 3),  # +X side
        (*range(f + t, f + 2 * t + 2), s + 2, s + 1, w + 2, w + 1),  # -X side
    ]
    colors += ["Red"] * 5
    shell = Shell(verts, faces)
    shell.bm.faces.ensure_lookup_table()
    for face, color in zip(shell.bm.faces, colors):
        face[shell.layer] = SWATCH[color]
    return shell


def drink(x, z, profile, color):
    """Half a can or bottle against the back of the window: [(half width, height), ...]."""
    y0 = FACE - DEEP - 0.03
    return loft([[(x + r, y0, z + h), (x + 0.55 * r, y0 + 0.08 + r, z + h), (x - 0.55 * r, y0 + 0.08 + r, z + h), (x - r, y0, z + h)]
                 for r, h in profile], color)


# cabinet, seam behind the door, plinth
p.add(loft([outline(y, 0.2, TOP, i) for y, i in ((BACK, 0.14), (BACK + 0.14, 0), (SEAM, 0))], "Red"))
p.add(loft([outline(y, 0.2, TOP, 0.07, 2) for y in (SEAM - 0.1, DOOR + 0.1)], "Black"))
p.add(box((3.6, 2.1, 0.4), (0, -0.15, -3.3), "Black"))
p.add(door())

# drinks: a row of bottles over two rows of cans, on Black shelves
CAN = [(0.27, 0), (0.27, 0.86)]
BOTTLE = [(0.27, 0), (0.27, 0.62), (0.11, 1.08)]
mid = (WX0 + WX1) / 2
rows = [WINDOW[0] + SILL + 0.02 + 1.42 * k for k in range(3)]
for k, z in enumerate(rows):
    if k:
        p.add(box((WX1 - WX0 - 2 * SILL, 0.42, 0.14), (mid, FACE - DEEP + 0.16, z - 0.05), "Black"))
    for c in (-1, 0, 1):
        p.add(drink(mid + 0.7 * c, z, BOTTLE if k == 2 else CAN, "Black" if (c + k) % 3 == 0 else "Red"))

# button panel: coin slot over three buttons
px = (WX0 - 1.82) / 2 - 0.02
p.add(box((0.76, 0.2, 2.9), (px, FACE, 1.2), "Black"))
p.add(box((0.46, 0.2, 0.6), (px, 1.37, 2.2), "Sky"), box((0.12, 0.1, 0.4), (px, 1.45, 2.2), "Black"))
for k in range(3):
    p.add(box((0.46, 0.2, 0.4), (px, 1.39, 1.4 - 0.58 * k), "Red" if k == 2 else "Sky"))

# a can waiting in the slot
p.add(prism([(0.9, -2.8), (1.2, -2.8), (1.3, -2.5), (1.15, -2.25), (0.9, -2.25)], 0.95, "X", (mid, 0, 0), "Sky"))

# back: vent, and two louvres near the top
p.add(box((2.6, 0.2, 1.7), (0, -1.36, -1.9), "Black"))
for z in (-1.65, -2.15):
    p.add(box((2.1, 0.1, 0.24), (0, -1.45, z), "Red"))
for z in (2.3, 1.8):
    p.add(box((2.1, 0.2, 0.24), (0, -1.36, z), "Black"))

p.finish()

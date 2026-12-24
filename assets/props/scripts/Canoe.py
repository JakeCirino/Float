"""Canoe: a slim double-ended hull, the same at both ends. The hollow collider sets
the inside: floor at Z = +0.25 with full-height walls, so the rim stays high and the
hull stays wide until the ends."""

from propkit import *

p = Prop("Canoe")

# Rings round the hull, from the bottom up the outside, over the rim and down inside.
# Each is half of one side: (y, half width, z) from the middle to just before the tip,
# then the tip's (y, z). Mirrored to the other side and the other end.
RINGS = {
    "bottom": ([(0, 0.80, -0.94), (1.9, 0.76, -0.93), (3.3, 0.58, -0.85), (4.2, 0.34, -0.72), (4.8, 0.16, -0.57)], (5.15, -0.45)),
    "bilge": ([(0, 1.20, -0.70), (1.95, 1.15, -0.69), (3.4, 0.94, -0.60), (4.4, 0.58, -0.45), (5.1, 0.27, -0.29)], (5.66, -0.14)),
    "side": ([(0, 1.38, -0.20), (2.0, 1.33, -0.19), (3.5, 1.12, -0.12), (4.6, 0.74, 0.00), (5.4, 0.35, 0.15)], (6.0, 0.30)),
    "sheer": ([(0, 1.41, 0.70), (2.0, 1.36, 0.70), (3.5, 1.15, 0.71), (4.6, 0.77, 0.73), (5.35, 0.38, 0.79)], (5.86, 0.84)),
    "lip": ([(0, 1.50, 0.70), (2.0, 1.45, 0.70), (3.5, 1.24, 0.71), (4.6, 0.86, 0.73), (5.4, 0.45, 0.79)], (5.98, 0.84)),
    "top": ([(0, 1.50, 0.86), (2.0, 1.45, 0.86), (3.5, 1.24, 0.87), (4.6, 0.86, 0.89), (5.4, 0.45, 0.95)], (5.98, 1.0)),
    "inner": ([(0, 1.24, 0.86), (2, 1.19, 0.86), (3.4, 0.99, 0.87), (4.4, 0.63, 0.89), (5, 0.33, 0.92)], (5.48, 0.94)),
    "under": ([(0, 1.24, 0.70), (2, 1.19, 0.70), (3.4, 0.99, 0.71), (4.4, 0.63, 0.73), (5, 0.33, 0.76)], (5.48, 0.78)),
    "wall": ([(0, 1.29, 0.70), (2, 1.24, 0.70), (3.4, 1.04, 0.71), (4.45, 0.66, 0.73), (5.1, 0.35, 0.76)], (5.56, 0.78)),
    "strip": ([(0, 1.23, 0.56), (2, 1.18, 0.56), (3.4, 0.98, 0.56), (4.4, 0.60, 0.57), (5, 0.31, 0.58)], (5.43, 0.59)),
    "floor": ([(0, 1.02, 0.25), (1.9, 0.97, 0.25), (3.3, 0.77, 0.25), (4.2, 0.44, 0.25), (4.75, 0.18, 0.25)], (5.05, 0.25)),
}
N = 9  # stations from end to end
COUNT = 2 * N + 2


def ring(name):
    """Runs up the +X side, round the +Y tip, back down the -X side to the -Y tip."""
    half, (ty, tz) = RINGS[name]
    side = [(w, -y, z) for y, w, z in half[:0:-1]] + [(w, y, z) for y, w, z in half]
    return side + [(0, ty, tz)] + [(-x, y, z) for x, y, z in side[::-1]] + [(0, -ty, tz)]


def skin(names, colors, bottom, top):
    """Like loft, but the two ends are planked straight across instead of fanned."""
    verts = [v for n in names for v in ring(n)]
    faces, paints = [], []
    for r, color in enumerate(colors):
        for i in range(COUNT):
            j = (i + 1) % COUNT
            faces.append((r * COUNT + i, r * COUNT + j, (r + 1) * COUNT + j, (r + 1) * COUNT + i))
            paints.append(color)
    for start, color in ((0, bottom), ((len(names) - 1) * COUNT, top)):
        caps = [(i, i + 1, 2 * N - i - 1, 2 * N - i) for i in range(N - 1)]
        for f in caps + [(N - 1, N, N + 1), (2 * N + 1, 0, 2 * N)]:
            faces.append(tuple(start + k for k in f))
            paints.append(color)
    shell = Shell(verts, faces)
    for f, color in zip(shell.bm.faces, paints):
        f[shell.layer] = SWATCH[color]
    return shell


p.add(skin(list(RINGS), ["Red"] * 3 + ["Tan"] * 4 + ["Red"] * 2 + ["Tan"], "Red", "Tan"))

# Keel strip along the bottom, following the hull up toward each end.
KEEL = [(-4.9, -0.5), (-4.2, -0.76), (-3.3, -0.9), (-1.9, -0.99), (0, -1.0), (1.9, -0.99), (3.3, -0.9), (4.2, -0.76), (4.9, -0.5), (3.3, -0.75), (-3.3, -0.75)]
p.add(prism(KEEL, 0.2, "X", color="Tan"))

# Thwarts, narrower in the middle, let into the side walls just below the rim.
THWART = [(-1.3, -0.29), (0, -0.2), (1.3, -0.29), (1.3, 0.29), (0, 0.2), (-1.3, 0.29)]
for y in (-2.1, 2.1):
    p.add(prism(THWART, 0.18, "Z", (0, y, 0.74), "Tan"))

# Ribs across the floor, running into the side walls.
for y, half in ((-3.2, 0.92), (-1.05, 1.12), (0, 1.14), (1.05, 1.12), (3.2, 0.92)):
    p.add(box((2 * half, 0.2, 0.2), (0, y, 0.25), "Tan"))

# Small decks filling the ends, just below the rim.
for s in (-1, 1):
    deck = prism([(-0.68, 4.5), (0.68, 4.5), (0.34, 5.2), (0, 5.65), (-0.34, 5.2)], 0.14, "Z", color="Red")
    p.add(deck.deform(lambda c: (c.x, c.y * s, c.z + 0.80 + (c.y - 4.5) * 0.05)))

p.finish()

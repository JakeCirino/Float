"""Shapes shared by the beach bar's meshes: beams, ragged straw courses and bottles."""

from mapkit import *
from propkit import SWATCH


def beam(a, b, w, h, color, up=(0, 0, 1)):
    """A square timber from a to b, `w` wide and `h` high. `up` says which way its top faces."""
    a, b = Vector(a), Vector(b)
    along = (b - a).normalized()
    side = along.cross(Vector(up)).normalized()
    top = side.cross(along)
    ring = [side * (sx * w / 2) + top * (sy * h / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return loft([[p + o for o in ring] for p in (a, b)], color)


def painted(verts, faces, colors):
    """A shell with one color given for each face."""
    shell = Shell(verts, faces)
    for f, color in zip(shell.bm.faces, colors):
        f[shell.layer] = SWATCH[color]
    return shell


def round_rect(hx, hy, r, u):
    """The point a fraction `u` around a rounded rectangle, from the middle of its +X side
    towards +Y, and the direction outward there."""
    q = [hy - r, math.pi / 2 * r, 2 * (hx - r), math.pi / 2 * r, 2 * (hy - r), math.pi / 2 * r, 2 * (hx - r), math.pi / 2 * r, hy - r]
    s, k = (u % 1) * sum(q), 0
    while k < 8 and s > q[k]:
        s -= q[k]
        k += 1
    if k % 2:
        a = (k // 2) * math.pi / 2 + s / r
        cx = (hx - r) * (1 if k in (1, 7) else -1)
        cy = (hy - r) * (1 if k in (1, 3) else -1)
        n = Vector((math.cos(a), math.sin(a), 0))
        return Vector((cx, cy, 0)) + n * r, n
    return {
        0: (Vector((hx, s, 0)), Vector((1, 0, 0))),
        2: (Vector((hx - r - s, hy, 0)), Vector((0, 1, 0))),
        4: (Vector((-hx, hy - r - s, 0)), Vector((-1, 0, 0))),
        6: (Vector((-hx + r + s, -hy, 0)), Vector((0, -1, 0))),
        8: (Vector((hx, -hy + r + s, 0)), Vector((1, 0, 0))),
    }[k]


def bottle(x, z, y, kind, color, height, radius, cap="WoodPale"):
    """A bottle standing at Studio (x, y, z). Four kinds: tall, round, square and jug."""
    r, h = radius, height
    if kind == "square":
        # Chamfered square body: a four-sided lathe can't have the corners cut.
        c = r * 0.6
        outline = [(r, -c), (r, c), (c, r), (-c, r), (-r, c), (-r, -c), (-c, -r), (c, -r)]
        ring = lambda k, z: [(px * k, py * k, z) for px, py in outline]
        s = loft([ring(1, 0), ring(1, h * 0.58), ring(0.4, h * 0.72), ring(0.36, h * 0.84)], color)
        lid = cylinder(r * 0.52, h * 0.2, "Z", 8, (0, 0, h * 0.9), cap, phase=0.5)
        shells = [s, lid]
    else:
        profile, cork = {
            "tall": ([(1, 0), (1, 0.52), (0.42, 0.72), (0.38, 0.88)], (0.5, 0.86, 1)),
            "round": ([(0.6, 0), (0.98, 0.18), (1, 0.38), (0.3, 0.66), (0.3, 0.84)], (0.44, 0.82, 1)),
            "jug": ([(0.86, 0), (1, 0.1), (0.94, 0.5), (0.46, 0.74), (0.46, 0.86)], (0.36, 0.8, 1)),
        }[kind]
        s = lathe([(a * r, b * h) for a, b in profile], 8, "Z", color)
        k, lo, hi = cork
        shells = [s, cylinder(k * r, (hi - lo) * h, "Z", 6, (0, 0, (lo + hi) / 2 * h), cap)]
    at = S(x, y, z)
    return [s.move(*at) for s in shells]

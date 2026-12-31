"""Shared shapes for the reef meshes: the four corals, the starfish and the shell."""

from mapkit import *

TINTS = {
    "coral": "#FF7B6B", "orange": "#FF9F5A", "magenta": "#E85D9E",
    "purple": "#9A6BE0", "yellow": "#FFD15C", "teal": "#4FD0B8",
    "pink": "#FABEB0", "red": "#D6485C",
}


def limb(path, radii, colors, sides=6, phase=0.0):
    """A round bar whose thickness changes along its path. A radius of 0 makes a tip.
    `colors` has one entry per stretch between two points. The first end is capped in the
    first color."""
    pts = [Vector(p) for p in path]
    t = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    for i in range(1, len(t)):
        if t[i].dot(t[i - 1]) < 0:
            t[i] = -t[i]  # the path turns back, into the hole of a tube
    side = t[0].cross(Vector((0.31, 0.95, 0.05))).normalized()
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        if i:
            side = t[i - 1].rotation_difference(t[i]) @ side
        side = (side - t[i] * side.dot(t[i])).normalized()
        up = t[i].cross(side)
        if r == 0:
            rings.append([p])
            continue
        angles = [2 * math.pi * (k + phase) / sides for k in range(sides)]
        rings.append([p + (side * math.cos(a) + up * math.sin(a)) * r for a in angles])
    return paint_bands(loft(rings, colors[0]), sides, colors)


def paint_bands(shell, segments, colors):
    """Color a loft's bands in order. Its caps keep the color they have."""
    faces = list(shell.bm.faces)
    for band, color in enumerate(colors):
        for f in faces[band * segments : (band + 1) * segments]:
            f[shell.layer] = propkit.SWATCH[color]
    return shell

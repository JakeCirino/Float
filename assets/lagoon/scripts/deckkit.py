"""Shared by the meshes on the lobby deck.

The umbrella is two meshes with one origin, so its panels are made here: the canopy has the even
ones, the pole the odd ones. Panels are wedges between two ribs and share only the upright plane
through the rib, so the two meshes meet exactly and never overlap."""

from mapkit import *

RIBS = 8
APEX = 10.24  # top of the cloth at the pole
MID = (2.9, 9.62)  # radius and height of the cloth on a rib, halfway
EDGE = (5.45, 8.4)  # same at the rim
CLOTH = 0.11


def rib_point(k, r, z):
    a = 2 * math.pi * k / RIBS
    return Vector((r * math.cos(a), r * math.sin(a), z))


def panel(k, top, under, valance):
    """One closed cloth panel between ribs k and k + 1, with a scalloped valance."""

    def row(r, z, sag, steps):
        a, b = rib_point(k, r, z), rib_point(k + 1, r, z)
        return [a.lerp(b, i / steps) - Vector((0, 0, sag * math.sin(math.pi * i / steps))) for i in range(steps + 1)]

    down = Vector((0, 0, CLOTH))
    apex = Vector((0, 0, APEX))
    mid, edge = row(*MID, 0.1, 2), row(*EDGE, 0.2, 4)
    out = (edge[2] * Vector((1, 1, 0))).normalized()
    hem = []
    for i, p in enumerate(edge):
        scallop = math.sin(math.pi * i / 4) ** 0.7 if 0 < i < 4 else 0
        # Straight down on the ribs, so it stays in the plane shared with the next panel.
        hem.append(p + out * 0.06 * scallop - Vector((0, 0, 0.27 + 0.27 * scallop)))
    # The inner corners keep to the rib's plane too, so they move toward the pole.
    inner_edge = [Vector((p.x * 0.982, p.y * 0.982, p.z - CLOTH * 0.8)) for p in edge]
    verts = [apex, *mid, *edge, apex - down, *(p - down for p in mid), *inner_edge, *hem]
    A, M, E, a, m, e, h = 0, 1, 4, 9, 10, 13, 18

    def cloth(A, M, E):
        return [(A, M, M + 1), (A, M + 1, M + 2), (M, E, E + 1), (M, E + 1, M + 1), (M + 1, E + 1, E + 2),
                (M + 1, E + 2, E + 3), (M + 1, E + 3, M + 2), (M + 2, E + 3, E + 4)]

    faces = cloth(A, M, E) + cloth(a, m, e)
    for i in range(4):
        faces += [(E + i, h + i, h + i + 1, E + i + 1), (e + i, e + i + 1, h + i + 1, h + i)]
    for s in (0, 1):
        faces += [(A, M + 2 * s, m + 2 * s, a), (M + 2 * s, E + 4 * s, e + 4 * s, m + 2 * s), (E + 4 * s, h + 4 * s, e + 4 * s)]
    shell = Shell(verts, faces, top)
    shell.paint(under, lambda c, n: n.z < -0.3)
    # The outside of the valance is upright and faces away from the pole.
    shell.paint(valance, lambda c, n: abs(n.z) < 0.4 and n.x * c.x + n.y * c.y > 0.9 * math.hypot(c.x, c.y))
    return shell

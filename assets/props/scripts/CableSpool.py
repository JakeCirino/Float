"""Wooden cable spool lying on its side, so it could roll.

Each disc is five Tan planks cut from one 16-sided circle, with narrow Brown strips sunk
between them, so the gaps show on both faces and along the rim. One hollow lathe makes
the staves of the core, the collars and the hole right through.
"""

from propkit import *

p = Prop("CableSpool")

R = 3.0
HOLE, COLLAR, CORE = 0.75, 1.2, 1.4  # radii
HUB = 0.8  # half height of the middle plank; its cut edges hide inside the collar wall
CIRCLE = [(R * math.cos(math.pi * i / 8), R * math.sin(math.pi * i / 8)) for i in range(16)]
C45 = R * math.sin(math.pi / 4)  # a corner of the circle, so this cut adds no points


def clip(points, axis, limit, keep):
    """Cut a convex outline at `limit` on one axis, keeping the side `keep` (+1/-1) points to."""
    out = []
    for a, b in zip(points, points[1:] + points[:1]):
        da, db = ((q[axis] - limit) * keep for q in (a, b))
        if da > -1e-6:
            out.append(a)
        if (da > 1e-6 and db < -1e-6) or (da < -1e-6 and db > 1e-6):
            t = da / (da - db)
            out.append(tuple(u + (v - u) * t for u, v in zip(a, b)))
    return out


def plank(outline):
    return prism(outline, 0.6, "X", (1.62, 0, 0), "Tan")


def gap(outline):
    return prism([(y * 0.98, z) for y, z in outline], 0.5, "X", (1.62, 0, 0), "Brown")


def disc():
    for lo, hi, piece in ((HUB, 0.97, gap), (0.97, 1.95, plank), (1.95, C45, gap), (C45, R, plank)):
        top = clip(clip(CIRCLE, 1, lo, 1), 1, hi, -1)
        yield piece(top)
        yield piece([(-y, -z) for y, z in top])
    middle = clip(clip(CIRCLE, 1, -HUB, 1), 1, HUB, -1)
    for side in (1, -1):
        yield plank(clip(middle, 0, side * 0.86, side))


for shell in disc():
    p.add(shell.copy().rotate("X", 22.5))
    p.add(shell.mirrored("X").rotate("X", -45))

core = lathe(
    [(HOLE, -2), (COLLAR, -2), (CORE, -1.5), (CORE, 1.5), (COLLAR, 2), (HOLE, 2)],
    segments=12, color="Brown", closed=True, phase=0.5,
)


def stave(co):
    """Turn the core's edges in pairs, for six wide staves with narrow strips between."""
    if math.hypot(co.y, co.z) < CORE - 0.01:
        return co
    turn = 8 if int(math.degrees(math.atan2(co.z, co.y)) % 360 // 30) % 2 else -8
    return Matrix.Rotation(math.radians(turn), 3, "X") @ co


core.deform(stave)
core.paint("Tan", lambda c, n: abs(c.x) < 0.1 and math.hypot(c.y, c.z) > 1.2
           and round(math.degrees(math.atan2(c.z, c.y)) / 30) % 2 == 0)
p.add(core)

p.finish(smooth_angle=25)

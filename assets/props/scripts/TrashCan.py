"""Galvanized trash can on its side: base at -X, domed lid at +X, a handle front and back."""
from propkit import *

RIBS = 10  # even, so a rib sits behind each handle
BASE, NECK = -1.80, 0.90  # ends of the ribbed body, hidden in the base rim and the lid
LID_R = 1.5  # the lid's rim fills Y and Z; the side handles reach out just as far

p = Prop("TrashCan")


def ribbed(x, r, depth=0.20):
    """Gear-shaped outline: flat-topped ribs with grooves between them."""
    ring = []
    for i in range(RIBS):
        for deg, rad in ((-13, r - depth), (-7.5, r), (7.5, r), (13, r - depth)):
            t = math.radians(360 / RIBS * i + deg)
            ring.append((x, rad * math.cos(t), rad * math.sin(t)))
    return ring


def strap(path, across, wide, thick):
    """A flat bar bent along `path`, which lies in the plane that `across` is normal to."""
    pts, across = [Vector(q) for q in path], Vector(across).normalized()
    legs = [(b - a).normalized() for a, b in zip(pts, pts[1:])]
    rings = []
    for i, q in enumerate(pts):
        a, b = legs[max(i - 1, 0)], legs[min(i, len(legs) - 1)]
        out = across.cross((a + b).normalized())
        out *= thick / 2 / out.dot(across.cross(a))  # mitre
        side = across * wide / 2
        rings.append([q + out + side, q + out - side, q - out - side, q - out + side])
    return loft(rings, "Steel")


# Body, tapering toward the base.
p.add(loft([ribbed(BASE, 1.04), ribbed(NECK, 1.31)], "Steel"))

# Base rim, with the bottom of the can sunk inside it.
p.add(lathe([(0.90, -1.84), (0.96, -2.0), (1.16, -2.0), (1.16, -1.70)], 12, color="Steel"))

# Lid: a deep rim hanging over the body, a flat ledge, then the dome. The loop hides its tip.
p.add(lathe([(LID_R, 0.72), (LID_R, 1.02), (1.27, 1.02), (0.96, 1.40), (0, 1.66)], 16, color="Steel"))
p.add(strap([(1.45, 0, -0.46), (1.92, 0, -0.34), (1.92, 0, 0.34), (1.45, 0, 0.46)], (0, 1, 0), 0.30, 0.16))

# Side handles, hanging away from the body toward the base.
top, grip = Vector((0.62, 0.82, 0)), Vector((0.04, 1.40, 0))
handle = strap(
    [top + Vector((0, 0, -0.52)), grip + Vector((0, 0, -0.46)), grip + Vector((0, 0, 0.46)), top + Vector((0, 0, 0.52))],
    (grip - top).cross(Vector((0, 0, 1))), 0.24, 0.16,
)
handle.move(y=LID_R - max(v.co.y for v in handle.bm.verts))
p.add(handle, handle.mirrored("Y"))

p.finish(smooth_angle=42)

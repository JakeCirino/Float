"""Empty double-bed frame: arched headboard, low footboard, side rails and open slats.

One color, so the arch, the gaps between the slats and the raised panels do the drawing.
The headboard is at the -Y end. Slats run along X, a little uneven, and stay high because
the collider is a solid box.
"""

from propkit import *

p = Prop("BedFrame")

SINK = 0.03  # how far pieces reach into each other
SLAT, SLAT_T = 0.02, 0.22  # slat top and thickness
RAIL, RAIL_LO = 0.12, -0.46  # side rail top and underside
RAIL_IN, RAIL_OUT = 2.08, 2.42
HEAD_Y, FOOT_Y = -3.21, 3.23  # middle of the headboard and footboard
ARCH = [(-2.1, 0.5), (-1.35, 0.8), (-0.55, 1.0), (0.55, 1.0), (1.35, 0.8), (2.1, 0.5)]


def post(x, y, half, top):
    """A square corner post with a chamfered top."""
    rings = [
        [(x + sx * (half - i), y + sy * (half - i), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i, z in ((0, -1.0), (0, top - 0.12), (0.12, top))
    ]
    return loft(rings, "Brown")


def board(lo, hi, z0, z1, bevel=0.07):
    """A beam's cross-section, chamfered along its top edges, for prism()."""
    return [(lo, z0), (hi, z0), (hi, z1 - bevel), (hi - bevel, z1), (lo + bevel, z1), (lo, z1 - bevel)]


for s in (-1, 1):
    p.add(post(s * 2.22, -3.22, 0.28, 0.72))
    p.add(post(s * 2.24, 3.24, 0.26, 0.36))
    lo, hi = sorted((s * RAIL_IN, s * RAIL_OUT))
    # outline is (z, x) for Y
    p.add(prism([(z, x) for x, z in board(lo, hi, RAIL_LO, RAIL)], 6.2, "Y", (0, 0, 0), "Brown"))

# slats: open gaps between them, some knocked slightly askew
for i, (width, dz, turn) in enumerate((
    (0.58, 0, 0), (0.54, -0.015, 1.4), (0.58, 0, 0), (0.55, 0.01, -1.2), (0.58, -0.01, 0), (0.56, 0, 0.8),
)):
    y = -2.5 + i * 1.0
    p.add(prism(board(-width / 2, width / 2, SLAT - SLAT_T, SLAT, 0.06), 2 * (RAIL_IN + SINK), "X", (0, 0, 0), "Brown")
          .rotate("Z", turn).move(0, y, dz))
# center beam that carries the slats
p.add(box((0.34, 6.3, 0.3), (0, 0, SLAT - SLAT_T + SINK - 0.15), "Brown"))

# headboard: a board, a thick arched cap on top of it, and a raised panel on both sides
p.add(prism([(-0.55, 2.05), (-0.55, -2.05), (0.42, -2.05), (0.88, -0.55), (0.88, 0.55), (0.42, 2.05)], 0.24, "Y", (0, HEAD_Y, 0), "Brown"))
p.add(loft([
    [(x, HEAD_Y + dy, z + dz) for dy, dz in ((-0.26, -0.22), (0.26, -0.22), (0.26, 0), (-0.26, 0))]
    for x, z in ARCH
], "Brown"))


def panel(inset):
    bottom = -0.38 + inset
    return [(1.8 - inset, bottom), (1.8 - inset, 0.2 - inset), (0.55 - inset / 2, 0.64 - inset),
            (-0.55 + inset / 2, 0.64 - inset), (-1.8 + inset, 0.2 - inset), (-1.8 + inset, bottom)]


p.add(loft([
    [(x, HEAD_Y + y, z) for x, z in panel(i)]
    for i, y in ((0.11, -0.22), (0, -0.11), (0, 0.11), (0.11, 0.22))
], "Brown"))

# footboard
p.add(prism(board(FOOT_Y - 0.15, FOOT_Y + 0.15, -0.55, 0.2), 4.2, "X", (0, 0, 0), "Brown"))
p.add(loft([
    [(sx * (1.75 - i), y, zz) for sx, zz in ((-1, -0.42 + i), (1, -0.42 + i), (1, 0.06 - i), (-1, 0.06 - i))]
    for i, y in ((0, FOOT_Y + 0.12), (0.1, FOOT_Y + 0.25))
], "Brown"))

p.finish()

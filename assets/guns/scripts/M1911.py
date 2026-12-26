"""M1911 pistol: a slab-sided slide on a slim frame, with a raked grip.

Laid out from the real gun at 0.165 studs per inch, muzzle to tang (Y):
muzzle 0.70, slide 0.685 to -0.51, front sight 0.60, dust cover from 0.436, trigger guard
0.12 to -0.2, ejection port 0.075 to -0.145, trigger -0.1, rear sight -0.44, hammer pin -0.51,
beavertail tip -0.70. Heights (Z): sights 0.45, slide 0.415 to 0.25, bore 0.335, frame
top 0.24, dust cover bottom 0.155, trigger guard 0, butt -0.42, magazine base -0.45.

From the outside in: the slide's walls, then the frame's rails, then the magazine. The
slide's front has a tunnel for the recoil spring, which runs back into a trough in the frame.
"""

from gunkit import *

g = Gun("M1911")

FRAME, SLIDE, SMALL = "Gray", "Black", "Black"  # SMALL: the levers and pins on the frame

BORE = 0.335  # height of the barrel's axis
SLIDE_FRONT, SLIDE_REAR, SLIDE_HALF = 0.685, -0.51, 0.0925
SLIDE_BOTTOM, SLIDE_TOP = 0.25, 0.415
SLIDE_BACK = 0.35  # travel
BREECH = -0.14  # front of the solid rear half of the slide
FRAME_FRONT, FRAME_TOP, FRAME_HALF = 0.436, 0.24, 0.0825
RAIL_HALF, RAIL_TOP = 0.062, 0.275  # the part of the frame that sits inside the slide
RAIL_FRONT, RAIL_REAR = 0.305, -0.505
HAMMER_PIN = (0, -0.51, 0.205)
RAKE = 0.325  # how far the grip goes back per stud down: tan 18°
WELL = 0.108  # half the magazine well, front to back


def raked(offset, z):
    """(y, z) at a height, `offset` in front of the grip's center line."""
    return (-0.29 - (0.25 - z) * RAKE + offset, z)


def slab(x0, x1, y0, y1, z0, z1, color=None):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), color)


def side(points, x0, x1, color):
    """A (y, z) outline, from x0 to x1."""
    return prism(points, x1 - x0, "X", ((x0 + x1) / 2, 0, 0), color)


def mirrored_section(points):
    """The right half of an (x, z) outline, bottom to top, made whole. As prism wants it: (z, x)."""
    return [(z, x) for x, z in points] + [(z, -x) for x, z in reversed(points)]


def along(points, y0, y1, color):
    """The right half of an (x, z) outline, mirrored and run from y0 to y1."""
    return prism(mirrored_section(points), y1 - y0, "Y", (0, (y0 + y1) / 2, 0), color)


def stud(radius, x, y, z, color, sides=6):
    """A pin or screw head whose flat face is at x. It is a cone that tapers inward, since
    only the face shows: half the triangles of a cylinder."""
    return lathe([(0, 0), (radius, math.copysign(0.05, x))], sides, "X", color).move(x - math.copysign(0.05, x), y, z)


g.point("Grip", (0, *raked(0, -0.12)))
g.point("LeftHand", (-0.1, *raked(0.12, -0.14)))
g.point("Muzzle", (0, 0.7, BORE))
g.point("Eject", (0.08, -0.035, 0.375))

# ---------------------------------------------------------------------- body
body = g.piece("Body")

# frame: dust cover, grip and the seat for the hammer, in one outline
frame = side([
    (FRAME_FRONT, FRAME_TOP), (FRAME_FRONT, 0.172), (FRAME_FRONT - 0.017, 0.155),  # dust cover
    (-0.155, 0.155), (-0.185, 0.125), raked(0.14, 0.06),  # behind the trigger
    raked(0.14, -0.41), raked(0.128, -0.425), raked(-0.145, -0.405),  # front strap, butt
    raked(-0.158, -0.385), raked(-0.166, -0.27), raked(-0.15, -0.12),  # arched mainspring housing
    (-0.505, 0.05), (-0.545, 0.17), (-0.54, 0.22), (-0.515, FRAME_TOP),
], -FRAME_HALF, FRAME_HALF, FRAME)
frame.bevel(0.02, where=lambda m, d: abs(d.x) < 0.1 and m.z < 0.1)  # straps
frame.bevel(0.018, where=lambda m, d: abs(d.y) > 0.99 and m.y > 0.1 and m.z < 0.16)  # dust cover
rails = slab(-RAIL_HALF, RAIL_HALF, RAIL_REAR, RAIL_FRONT, FRAME_TOP - 0.004, RAIL_TOP, FRAME)


def openings():
    """What is cut out of the frame and its rails."""
    well = side([raked(WELL, 0.35), raked(-WELL, 0.35), raked(-WELL, -0.5), raked(WELL, -0.5)], -0.052, 0.052, "Black")
    trough = slab(-0.05, 0.05, -0.06, 0.6, 0.176, 0.4, "Black")  # the spring tunnel's
    hammer_slot = slab(-0.037, 0.037, -0.7, -0.475, 0.165, 0.4, "Black")
    return well, trough, hammer_slot


body.add(cut(frame, *openings()), cut(rails, *openings()))

# barrel, with a square chamber that fills the ejection port
MUZZLE, BARREL, HOLE = 0.7, 0.046, 0.03
body.add(lathe([(BARREL, -0.1), (BARREL, MUZZLE), (HOLE, MUZZLE), (0, MUZZLE - 0.14)], 12, "Y", "Gray").move(0, 0, BORE).paint(
    "Black", lambda c, n: math.hypot(c.x, c.z - BORE) < HOLE))
body.add(along([(0.045, 0.287), (0.054, 0.3), (0.054, 0.345), (0.036, 0.385)], BREECH + 0.006, 0.09, "Gray"))

# trigger guard: a flat strap, both ends inside the frame
GUARD = [(0.115, 0.165), (0.108, 0.075), (0.075, 0.025), (0.02, 0.005), (-0.14, 0.008), (-0.22, 0.04)]
INSIDE = [(0.09, 0.165), (0.084, 0.085), (0.06, 0.047), (0.015, 0.03), (-0.14, 0.033), (-0.22, 0.065)]
body.add(loft([[(-0.04, *o), (0.04, *o), (0.04, *i), (-0.04, *i)] for o, i in zip(GUARD, INSIDE)], FRAME))

# trigger
body.add(side([(-0.075, 0.165), (-0.09, 0.11), (-0.075, 0.06), (-0.095, 0.055), (-0.125, 0.1), (-0.13, 0.165)],
              -0.026, 0.026, SMALL))

# grip safety: the lever down the back of the grip, swept out into the beavertail
tang = [
    (-0.50, 0.16), (-0.565, 0.17), (-0.64, 0.17), (-0.692, 0.186), (-0.70, 0.174),  # top, hollowed for the hammer
    (-0.685, 0.148), (-0.625, 0.112), (-0.58, 0.06), (-0.555, 0.0), raked(-0.17, -0.07), raked(-0.14, -0.1),
]
body.add(side(tang, -0.06, 0.06, SLIDE))

# grip panels: a raised rim round a sunk field, with a diamond round each screw
PANEL = [(0.112, 0.05), (0.112, -0.40), (-0.118, -0.385), (-0.118, 0.045), (-0.09, 0.115), (-0.02, 0.135), (0.07, 0.105)]
middle = Vector(raked(0, -0.13))
for s in (-1, 1):
    outline = [Vector(raked(offset, z)) for offset, z in PANEL]
    ring = lambda x, k: [(s * x, *(p + (middle - p).normalized() * k)) for p in outline]
    body.add(loft([ring(0.08, 0), ring(0.125, 0.014), ring(0.113, 0.03)], "Brown"))
    for z in (0.03, -0.31):
        y = raked(0, z)[0]
        diamond = [(s * 0.1205, y + dy, z + dz) for dy, dz in ((0.045, 0), (0, 0.055), (-0.045, 0), (0, -0.055))]
        body.add(loft([[(s * 0.09, y, z)], diamond], "Brown"))
        body.add(stud(0.021, s * 0.125, y, z, "Gray"))

# left side: slide stop, magazine release, thumb safety
body.add(side([(-0.075, 0.232), (-0.075, 0.2), (-0.11, 0.185), (-0.2, 0.2), (-0.265, 0.2), (-0.265, 0.232)], -0.1, -0.078, SMALL))
body.add(slab(-0.112, -0.095, -0.26, -0.21, 0.205, 0.228, SMALL))
body.add(cylinder(0.024, 0.04, "X", 6, (-0.09, -0.205, 0.1), SMALL))
body.add(side([(-0.415, 0.232), (-0.415, 0.212), (-0.49, 0.19), (-0.525, 0.17), (-0.535, 0.195), (-0.52, 0.232)], -0.108, -0.078, SMALL))
# right side: the ends of the slide stop's and the safety's pins
body.add(stud(0.022, 0.088, -0.095, 0.205, SMALL), stud(0.022, 0.088, *HAMMER_PIN[1:], SMALL))

# --------------------------------------------------------------------- slide
slide = g.piece("Slide", move=(0, -SLIDE_BACK, 0))

shell = along([(SLIDE_HALF, SLIDE_BOTTOM), (SLIDE_HALF, 0.365), (0.052, SLIDE_TOP)], SLIDE_REAR, SLIDE_FRONT, SLIDE)
bore = cylinder(0.06, 0.4, "Y", 8, (0, 0.6, BORE), "Black")
inside = along([(0.071, 0.2), (0.071, 0.345), (0.048, 0.393)], BREECH, 0.45, "Black")
rail_groove = slab(-0.071, 0.071, -0.7, 0.66, 0.15, 0.285, "Black")
hammer_groove = slab(-0.037, 0.037, -0.7, -0.21, 0.16, 0.334, "Black")  # passes over the cocked hammer
port = slab(0.03, 0.2, -0.146, 0.075, 0.318, 0.5, "Black")
slide.add(cut(shell, rail_groove, inside, bore, hammer_groove, port))

# spring tunnel under the barrel, closed by its plug, and the barrel bushing
slide.add(cylinder(0.042, 0.376, "Y", 8, (0, 0.491, 0.236), SLIDE, phase=0.5))
slide.add(lathe([(0, 0.62), (0.031, SLIDE_FRONT + 0.005)], 8, "Y", "Gray", phase=0.5).move(0, 0, 0.236))
slide.add(lathe([(0.05, 0.655), (0.069, SLIDE_FRONT + 0.01), (0.05, SLIDE_FRONT + 0.01)],
                12, "Y", "Gray", closed=True).move(0, 0, BORE))

# grip serrations: upright ridges at the back of each side
for i in range(5):
    y = -0.36 - i * 0.03
    for s in (-1, 1):
        slide.add(prism([(s * 0.09, y - 0.01), (s * 0.09, y + 0.01), (s * 0.1, y)], 0.1, "Z", (0, 0, 0.31), "Gray"))

# sights
slide.add(side([(0.635, 0.405), (0.575, 0.405), (0.58, 0.45), (0.6, 0.45)], -0.012, 0.012, "Gray"))
slide.add(prism([(0.405, -0.05), (0.405, 0.05), (0.45, 0.042), (0.45, 0.016), (0.428, 0.016), (0.428, -0.016), (0.45, -0.016), (0.45, -0.042)],
                0.05, "Y", (0, -0.44, 0), "Gray"))

# -------------------------------------------------------------------- hammer
hammer = g.piece("Hammer", pivot=HAMMER_PIN, turn=("X", 45))
hammer.add(side([
    (-0.485, 0.205), (-0.5, 0.235), (-0.522, 0.255), (-0.522, 0.385),  # face, against the slide
    (-0.545, 0.402), (-0.625, 0.4), (-0.63, 0.383), (-0.575, 0.365),  # spur
    (-0.56, 0.33), (-0.558, 0.25), (-0.535, 0.195), (-0.51, 0.18),
], -0.032, 0.032, "Gray"))

# ------------------------------------------------------------------ magazine
DROP = 0.78  # straight down; the well is 0.7 deep
magazine = g.piece("Magazine", pivot=(0, *raked(0, 0.24)), move=(0, -DROP * RAKE, -DROP))
MAG, MAG_HALF = WELL - 0.01, 0.043
tube_ = side([raked(MAG, 0.235), raked(MAG, -0.434), raked(-MAG, -0.418), raked(-MAG, 0.235)], -MAG_HALF, MAG_HALF, "Gray")
tube_.bevel(0.016, where=lambda m, d: abs(d.z) > 0.5 and m.y > raked(0, m.z)[0])  # round front
magazine.add(cut(tube_, slab(-0.034, 0.034, raked(-MAG, 0.235)[0] + 0.012, raked(MAG, 0.235)[0] + 0.1, 0.19, 0.4, "Black")))
magazine.add(side([raked(0.15, -0.43), raked(0.15, -0.45), raked(-0.145, -0.432), raked(-0.145, -0.412)], -0.066, 0.066, "Black"))
# the top round, and holes down the sides that show the ones below
nose = raked(MAG, 0.235)[0]
magazine.add(lathe([(0.03, nose - 0.18), (0.03, nose - 0.07), (0.022, nose - 0.02), (0, nose - 0.002)],
                   8, "Y", ["Mustard", "Brown", "Brown"]).move(0, 0, 0.235))
for z in (0.06, -0.09, -0.24):
    magazine.add(cylinder(0.018, MAG_HALF * 2 + 0.006, "X", 6, (0, *raked(-0.04, z)), "Mustard"))

g.finish()

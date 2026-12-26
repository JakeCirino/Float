"""Glock 17: square slide, raked grip, squared trigger guard, rail under the muzzle.

Side view, along Y: muzzle 0.65, slide 0.64 to -0.56, rail 0.60 to 0.30, trigger guard
0.25 to 0, ejection port 0.11 to -0.07, magazine well below and behind it, heel -0.65.
Along Z: sights 0.45, slide 0.42 to 0.255, frame 0.247 to 0.13, guard 0, base -0.45.
"""
from gunkit import *

RAKE = math.radians(22)  # of the grip and magazine, from straight down
BASE_TILT = math.tan(math.radians(8))  # the butt is lower at the front

SLIDE_TOP, SLIDE_BOTTOM, SLIDE_HALF = 0.42, 0.255, 0.10
SLIDE_FRONT, SLIDE_REAR = 0.64, -0.56
BREECH = -0.07  # rear of the ejection port, and the face behind the round
PORT_FRONT = 0.11
FRAME_TOP, FRAME_HALF = 0.247, 0.105
BARREL_Z, ROD_Z = 0.342, 0.255
ROOF = 0.397  # inside of the slide's top, just over the barrel

MAG_HALF, MAG_DEPTH = 0.064, 0.24  # depth is measured level, not square to the rake
MAG_TOP, MAG_FRONT = 0.27, -0.03  # the magazine's top front edge
WELL_GAP = 0.013
SLIDE_TRAVEL, MAG_TRAVEL = 0.3, 0.88


def on_rake(y, z, z0=MAG_TOP):
    """Follow the rake from (y, z0) to the height z."""
    return y - (z0 - z) * math.tan(RAKE)


def outline(front, back, half, z, front_cut, back_cut, tilt=0.0):
    """A level ring with cut corners, clockwise from the right front. `tilt` lowers its
    front end; the rake is followed so that a straight tube stays straight."""
    ring = [
        (half - front_cut, front), (half, front - front_cut), (half, back + back_cut), (half - back_cut, back),
        (back_cut - half, back), (-half, back + back_cut), (-half, front - front_cut), (front_cut - half, front),
    ]
    out = []
    for x, y in ring:
        # Where the raked line through (y, z) meets the plane that tilts about the front.
        drop = (front - y) * tilt / (1 - tilt * math.tan(RAKE))
        out.append(Vector((x, y + drop * math.tan(RAKE), z + drop)))
    return out


g = Gun("Glock")
g.point("Grip", (0, -0.34, -0.10))
g.point("LeftHand", (-0.09, -0.17, -0.13))
g.point("Muzzle", (0, 0.65, BARREL_Z))
g.point("Eject", (SLIDE_HALF, (BREECH + PORT_FRONT) / 2, 0.37))

# ---------------------------------------------------------------------- body
body = g.piece("Body")

# Grip and the frame around the magazine well, hollow from top to bottom.
# (front y, back y, half width, z, front corner, back corner, tilt)
GRIP = [
    (-0.262, -0.675, 0.113, -0.398, 0.035, 0.045, BASE_TILT),  # butt
    (-0.180, -0.598, 0.115, -0.200, 0.035, 0.045, 0),  # hump of the backstrap
    (-0.098, -0.490, 0.110, 0.000, 0.035, 0.045, 0),
    (-0.045, -0.447, 0.103, 0.110, 0.020, 0.040, 0),  # web of the hand
    (0.000, -0.490, 0.101, 0.170, 0.006, 0.035, 0),
    (0.030, -0.590, 0.101, 0.205, 0.006, 0.030, 0),  # tang
    (0.030, -0.575, 0.101, 0.2425, 0.006, 0.025, 0),
]


def well(z, tilt=0):
    front = on_rake(MAG_FRONT, z) + WELL_GAP
    return outline(front, front - MAG_DEPTH - 2 * WELL_GAP, MAG_HALF + WELL_GAP, z, 0.014, 0.014, tilt)


grip = body.add(loft([outline(*row) for row in GRIP] + [well(0.2425), well(-0.398, BASE_TILT)], "Black", closed=True))

# Textured side panels, following the rake.
for side in (-1, 1):
    panel = [(-0.150, -0.02), (-0.440, -0.02), (-0.560, -0.31), (-0.545, -0.335), (-0.300, -0.365), (-0.270, -0.335)]
    body.add(prism(panel, 0.02, "X", (side * 0.111, 0, 0), "Gray"))

# Frame ahead of the well, up to where the spring channel starts.
CHANNEL = 0.265
body.add(box((2 * FRAME_HALF, CHANNEL - 0.02, FRAME_TOP - 0.165), (0, (CHANNEL + 0.02) / 2, (FRAME_TOP + 0.165) / 2), "Black"))

# Dust cover: a channel for the recoil spring on top, and the accessory rail below.
half = [
    (0.205, 0.052), (FRAME_TOP, 0.052), (FRAME_TOP, FRAME_HALF), (0.190, FRAME_HALF),
    (0.180, 0.080), (0.160, 0.080), (0.150, 0.100), (0.128, 0.080),
]
dust = prism(half + [(z, -x) for z, x in reversed(half)], 0.60 - CHANNEL, "Y", (0, (0.60 + CHANNEL) / 2, 0), "Black")
cut(dust, box((0.3, 0.045, 0.1), (0, 0.46, 0.105)), color="Gray")
dust.paint("Gray", lambda c, n: abs(n.y) < 0.1 and 0.14 < c.z < 0.19 and abs(c.x) > 0.075)
body.add(dust)

# Trigger guard, with the squared, slightly hooked front.
guard = [
    (0.275, 0.170), (0.245, 0.080), (0.262, 0.005), (0.240, -0.015), (0.000, -0.010), (-0.120, 0.010),
    (-0.068, 0.068), (-0.020, 0.032), (0.205, 0.024), (0.212, 0.060), (0.205, 0.170),
]
body.add(prism(guard, 0.11, "X", color="Black"))

# Trigger, with its safety blade.
body.add(prism([(0.050, 0.175), (0.105, 0.175), (0.100, 0.110), (0.118, 0.050), (0.095, 0.048), (0.065, 0.105)], 0.055, "X", color="Black"))
body.add(prism([(0.090, 0.150), (0.108, 0.150), (0.110, 0.105), (0.124, 0.068), (0.090, 0.075)], 0.02, "X", color="Gray"))

# Barrel: a square chamber that fills the ejection port, and the tube.
body.add(box((0.126, 0.165, 0.067), (0, 0.025, 0.3535), "Gray").bevel(0.012, where=lambda c, d: abs(d.y) > 0.9 and c.z > 0.36))
body.add(lathe([(0.045, 0.09), (0.045, 0.64), (0.038, 0.65), (0.028, 0.65), (0.028, 0.50), (0, 0.50)], 10, "Y",
               ["Gray", "Gray", "Gray", "Black", "Black"]).move(z=BARREL_Z))
body.add(box((0.09, 0.09, 0.13), (0, 0.085, 0.265), "Gray"))
# Recoil spring rod, uncovered when the slide is back.
body.add(cylinder(0.018, 0.38, "Y", 6, (0, 0.447, ROD_Z), "Gray"))

# Controls: slide stops, takedown tabs, magazine catch, pins.
for side in (-1, 1):
    lever = [(side * 0.095, -0.285), (side * 0.095, -0.095), (side * 0.125, -0.115), (side * 0.125, -0.265)]
    body.add(prism(lever, 0.026, "Z", (0, 0, 0.222), "Gray"))
    body.add(box((0.02, 0.05, 0.024), (side * 0.106, 0.19, 0.215), "Gray"))
body.add(box((0.03, 0.045, 0.035), (-0.105, -0.095, 0.075), "Gray"))
body.add(cylinder(0.012, 0.222, "X", 6, (0, 0.10, 0.205), "Gray"))

# --------------------------------------------------------------------- slide
slide = g.piece("Slide", move=(0, -SLIDE_TRAVEL, 0))

middle, length = (SLIDE_FRONT + SLIDE_REAR) / 2, SLIDE_FRONT - SLIDE_REAR
shape = [
    (SLIDE_BOTTOM, SLIDE_HALF), (0.392, SLIDE_HALF), (SLIDE_TOP, 0.074),
    (SLIDE_TOP, -0.074), (0.392, -SLIDE_HALF), (SLIDE_BOTTOM, -SLIDE_HALF),
]
top = prism(shape, length, "Y", (0, middle, 0), "Black")
top.bevel(0.02, where=lambda c, d: c.y > SLIDE_FRONT - 0.001 and c.z > SLIDE_BOTTOM + 0.01)


def cavity(rear, front, bottom, roof, half=0.075):
    return box((2 * half, front - rear, roof - bottom), (0, (front + rear) / 2, (roof + bottom) / 2))


cut(
    top,
    cavity(-0.36, 0.0, 0.2, 0.318),  # over the magazine, under the breech
    cavity(BREECH, 0.58, 0.19, ROOF),  # around the barrel
    cylinder(0.054, 0.2, "Y", 10, (0, 0.63, BARREL_Z)),
    cylinder(0.0295, 0.2, "Y", 6, (0, 0.63, ROD_Z)),
    color="Black",
)
port = box((0.3, PORT_FRONT - BREECH - 0.004, 0.3), (0.1, (PORT_FRONT + BREECH) / 2 + 0.002, 0.485))
cut(top, port, color="Gray")
top.paint("Gray", lambda c, n: n.z > 0.3 and abs(n.x) > 0.3)  # catches the light along the edges
slide.add(top)

# The lug around the spring rod, which runs in the dust cover's channel.
slide.add(pipe(0.032, 0.0245, 0.05, "Y", 6, (0, 0.606, ROD_Z), "Black"))

# Serrations: bars right through the solid rear end.
for i in range(5):
    slide.add(box((2 * SLIDE_HALF + 0.012, 0.014, 0.118), (0, -0.398 - 0.031 * i, 0.327), "Gray"))

slide.add(box((0.03, 0.09, 0.02), (0.09, -0.125, 0.345), "Gray"))  # extractor
slide.add(box((0.11, 0.02, 0.11), (0, -0.556, 0.328), "Gray"))  # back plate

# Sights: a notch at the rear, a post at the front.
notch = [(0.41, -0.065), (0.41, 0.065), (0.45, 0.055), (0.45, 0.02), (0.428, 0.02), (0.428, -0.02), (0.45, -0.02), (0.45, -0.055)]
slide.add(prism(notch, 0.05, "Y", (0, -0.50, 0), "Black"))
slide.add(box((0.026, 0.045, 0.04), (0, 0.575, 0.43), "Gray"))

# ------------------------------------------------------------------ magazine
along = Vector((0, -math.sin(RAKE), -math.cos(RAKE)))
mag = g.piece("Magazine", pivot=(0, MAG_FRONT - MAG_DEPTH / 2, MAG_TOP), move=along * MAG_TRAVEL)


def tube_ring(z, tilt=0):
    front = on_rake(MAG_FRONT, z)
    return outline(front, front - MAG_DEPTH, MAG_HALF, z, 0.014, 0.014, tilt)


tube_shell = loft([tube_ring(-0.42, BASE_TILT), tube_ring(MAG_TOP)], "Gray")
tube_shell.inset(0.014, -0.03, lambda c, n: n.z > 0.9, "Black")  # open top, between the lips
mag.add(tube_shell)
# Witness holes up the back, with brass showing.
for z in (-0.20, -0.06, 0.08):
    mag.add(box((0.05, 0.02, 0.035), (0, on_rake(MAG_FRONT, z) - MAG_DEPTH + 0.004, z), "Mustard").rotate("X", -22, (0, on_rake(MAG_FRONT, z) - MAG_DEPTH, z)))

# Base plate, below the butt.
mag.add(loft([
    outline(-0.262, -0.668, 0.100, -0.450, 0.03, 0.04, BASE_TILT),
    outline(-0.245, -0.668, 0.112, -0.430, 0.035, 0.045, BASE_TILT),
    outline(-0.240, -0.665, 0.112, -0.410, 0.035, 0.045, BASE_TILT),
], "Black"))

# The top round.
mag.add(lathe([(0.030, -0.255), (0.030, -0.13), (0.026, -0.09), (0.012, -0.05)], 8, "Y", "Mustard").move(z=0.276))

g.finish()

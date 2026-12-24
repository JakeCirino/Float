"""Garden gnome: tall floppy-tipped hat, big beard, round nose, fat belly, chunky boots.

It is the smallest prop, so everything is oversized to read from a distance.
"""
from propkit import *

p = Prop("GardenGnome")


def oval(rx, ry, z, n=10, x=0.0, y=0.0, tilt=0.0):
    """An oval ring. `tilt` raises its front edge."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n
        s = math.sin(t)
        pts.append((x + rx * math.cos(t), y + ry * s, z + tilt * s))
    return pts


# Belly: a fat blue tunic, widest at the red belt.
belly = loft([
    oval(0.37, 0.36, -0.82, 12),
    oval(0.46, 0.46, -0.64, 12, y=-0.01),
    oval(0.47, 0.48, -0.48, 12, y=-0.01),
    oval(0.38, 0.38, -0.14, 12, y=-0.02),
    oval(0.27, 0.27, 0.04, 12, y=-0.02),
], "Blue")
belly.paint("Red", lambda c, n: -0.62 < c.z < -0.5)
p.add(belly)

# Head: a face at the front, white hair at the back.
head = loft([
    oval(0.29, 0.28, -0.08, 12, y=-0.01),
    oval(0.34, 0.33, 0.36, 12),
], "White")
head.paint("Skin", lambda c, n: n.y > 0.25)
p.add(head)

# Hat: a rolled brim, then a tall cone whose tip flops to one side.
p.add(loft([
    oval(0.29, 0.28, 0.27, y=-0.02, tilt=0.09),
    oval(0.43, 0.42, 0.23, y=-0.02, tilt=0.09),
    oval(0.41, 0.40, 0.34, y=-0.02, tilt=0.09),
    oval(0.25, 0.25, 0.59, x=-0.03, y=-0.05, tilt=0.03),
    oval(0.135, 0.13, 0.84, x=-0.01, y=-0.07),
    [(0.17, -0.08, 1.0)],
], "Red"))


# Beard: hangs from the cheeks over the belly to a point.
def bib(w, front, back, z):
    return [(-w, back, z), (-w * 0.92, back + (front - back) * 0.55, z), (-w * 0.5, back + (front - back) * 0.92, z), (0, front, z),
            (w * 0.5, back + (front - back) * 0.92, z), (w * 0.92, back + (front - back) * 0.55, z), (w, back, z)]


p.add(loft([
    bib(0.33, 0.33, 0.00, 0.12),
    bib(0.37, 0.44, 0.02, -0.06),
    bib(0.30, 0.52, 0.10, -0.28),
    bib(0.17, 0.53, 0.20, -0.48),
    [(0, 0.46, -0.66)],
], "White"))

# Nose, and a mustache drooping either side of it.
p.add(sphere(0.115, 7, 4, "Y", (0, 0.42, 0.13), "Skin"))

for sx in (-1, 1):
    # Half a mustache: a fat drooping whisker, its tip sunk into the beard.
    whisker = [(0.04, 0.09), (0.17, 0.085)]
    p.add(loft(
        [[(sx * -0.02, 0.38, 0.06)]]
        + [[(sx * x, 0.42 - x * 0.35 + r * math.cos(t), 0.03 - x * 0.35 + r * math.sin(t))
            for t in (2 * math.pi * k / 4 for k in range(4))] for x, r in whisker]
        + [[(sx * 0.30, 0.29, -0.12)]], "White"))
    # Eyes: low cones on the face, turned to follow its curve.
    p.add(lathe([(0.065, -0.02), (0, 0.035)], 6, "Y", "Blue").rotate("Z", -sx * 32).move(sx * 0.17, 0.278, 0.21))
    # Arms: down from the shoulders, with the hands resting on the belly.
    p.add(tube([(sx * 0.26, -0.03, -0.06), (sx * 0.40, 0.02, -0.34), (sx * 0.33, 0.36, -0.42)], 0.11, 5, color="Blue"))
    p.add(sphere(0.115, 6, 3, "Y", (sx * 0.30, 0.42, -0.42), "Skin"))
    # Boots: round toes sticking out in front.
    p.add(loft([
        oval(0.21, 0.42, -1.0, 8, sx * 0.23, 0.10),
        oval(0.21, 0.42, -0.86, 8, sx * 0.23, 0.10),
        oval(0.15, 0.31, -0.70, 8, sx * 0.23, 0.04),
    ], "Red"))

# Nudge everything to fill the box exactly.
points = [v.co for s in p.shells for v in s.bm.verts]
lo = [min(c[i] for c in points) for i in range(3)]
hi = [max(c[i] for c in points) for i in range(3)]
for s in p.shells:
    s.deform(lambda c: [(c[i] - lo[i]) / (hi[i] - lo[i]) * p.size[i] - p.size[i] / 2 for i in range(3)])

p.finish(smooth_angle=66)

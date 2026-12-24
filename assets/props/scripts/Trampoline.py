"""Round backyard trampoline standing on edge: the jumping side faces +X, legs at -X.

One skin makes the mat, springs, pad and frame, so nothing can poke through. The springs
are a zigzag of Steel and Black triangles, which costs no more than a plain ring.
"""
from propkit import *

SIDES = 20  # divisible by 4, so the pad reaches +-4 on both Y and Z
LEGS = 5

p = Prop("Trampoline")

# (radius, x, color of the band that follows), from the front of the mat to its back
profile = [
    (2.62, 0.36, None),  # springs, front
    (3.06, 0.34, "Blue"), (3.18, 0.5, "Blue"), (3.8, 0.5, "Blue"),  # pad, puffed by smooth shading
    (4.0, 0.31, "Blue"), (4.0, 0.08, "Blue"),
    (3.74, 0.02, "Steel"), (3.74, -0.08, "Steel"), (3.34, -0.08, "Steel"),  # frame
    (3.34, 0.21, None),  # springs, back
    (2.62, 0.2, None),
]


def ring_point(ring, i):
    r, x, _ = profile[ring]
    mat = ring in (0, len(profile) - 1)  # half a step round, so the springs zigzag
    t = 2 * math.pi * (i + (0.5 if mat else 0)) / SIDES
    return (x, r * math.cos(t), r * math.sin(t))


last = len(profile) - 1
at = lambda ring, i: ring * SIDES + i % SIDES
faces, colors = [], []
for ring in range(last):
    for i in range(SIDES):
        if ring == 0:
            faces += [(at(0, i), at(1, i), at(1, i + 1)), (at(0, i), at(1, i + 1), at(0, i + 1))]
            colors += ["Black", "Steel"]
        elif ring == last - 1:
            faces += [(at(last, i), at(ring, i), at(ring, i + 1)), (at(last, i), at(ring, i + 1), at(last, i + 1))]
            colors += ["Black", "Steel"]
        else:
            faces.append((at(ring, i), at(ring, i + 1), at(ring + 1, i + 1), at(ring + 1, i)))
            colors.append(profile[ring][2])
for ring in (0, last):
    faces.append(tuple(at(ring, i) for i in range(SIDES)))
    colors.append("Black")

body = Shell([ring_point(r, i) for r in range(len(profile)) for i in range(SIDES)], faces)
for f, color in zip(body.bm.faces, colors):
    f[body.layer] = SWATCH[color]
p.add(body)

# U-shaped legs: (x, y) outlines, with the open ends sunk into the frame and inside its edges
U = [(0, -0.95), (-0.5, -0.8), (-0.5, 0.8), (0, 0.95), (0, 0.67), (-0.3, 0.58), (-0.3, -0.58), (0, -0.67)]
for i in range(LEGS):
    p.add(prism(U, 0.26, "Z", (0, 0, 3.42), "Steel").rotate("X", 360 / LEGS * i))

p.finish(smooth_angle=50)

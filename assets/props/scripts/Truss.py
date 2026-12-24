"""Box truss, like a stage lighting rig: four thick chords, a square frame at each end,
and one continuous zigzag brace per side. Zigzags on neighboring sides are mirrored, so
they meet the chord they share at the same points."""

from propkit import *

p = Prop("Truss")

CHORD, COUPLER = 0.34, 0.50  # widths; the couplers at the eight corners fill the size box
COUPLER_LENGTH = 0.44
C = 1 - COUPLER / 2  # chord centerlines sit at (+-C, +-C)
END = 4 - COUPLER_LENGTH / 2  # x of the end frames, and of the first and last brace joints
BRACES = 4  # diagonals per side


def bar(width, length, x, y, z):
    """An eight-sided bar along X with a flat side up, `width` across the flats."""
    p.add(cylinder(width / 2 / math.cos(math.pi / 8), length, "X", 8, (x, y, z), "Steel", phase=0.5))


# Corners in order around the truss. Even ones hold the even brace joints, odd ones the odd.
corners = [(-C, -C), (C, -C), (C, C), (-C, C)]

for y, z in corners:
    bar(CHORD, 7.8, 0, y, z)
    for x in (-END, END):
        bar(COUPLER, COUPLER_LENGTH, x, y, z)

for x in (-END, END):
    p.add(tube([(x, y, z) for y, z in corners], 0.155, 4, True, "Steel"))

for i in range(4):
    a, b = corners[i], corners[(i + 1) % 4]
    joints = (a, b) if i % 2 == 0 else (b, a)
    path = [(-END + 2 * END * k / BRACES, *joints[k % 2]) for k in range(BRACES + 1)]
    # Its mitred corners stay hidden in the chords; six-sided chords let the tips show.
    p.add(tube(path, 0.13, 4, False, "Steel"))

p.finish()

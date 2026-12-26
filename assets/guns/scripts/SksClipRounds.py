"""SksClipRounds: the ten rounds that go into the SKS, as one block. See SksClip.

They lie nose forward and stagger a little from side to side, so that they pack closer.
Ten rounds share the budget, so each is only six-sided, with no rim: the clip covers it.
"""

from gunkit import *

g = Gun("SksClipRounds")

COUNT = 10
RADIUS = 0.033
STAGGER = 0.04 - RADIUS * math.cos(math.pi / 6)  # the flats face the sides
PITCH = (0.6 - 2 * RADIUS) / (COUNT - 1)

for i in range(COUNT):
    # Case, shoulder, then the bullet.
    shell = lathe([(RADIUS, -0.175), (RADIUS, 0.045), (0.021, 0.08), (0.007, 0.175)], 6, "Y", ["Mustard", "Mustard", "Rust"])
    g.add(shell.move(STAGGER if i % 2 else -STAGGER, 0, -0.3 + RADIUS + i * PITCH))

g.finish()

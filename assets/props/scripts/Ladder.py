from propkit import *

IN, OUT = 0.68, 0.97  # rail, inner and outer face
WALL = 0.1
HALF = 0.25  # half the rail's depth
PITCH = 1.04


def pair(shell):
    p.add(shell, shell.mirrored("X"))


p = Prop("Ladder")

# Rungs run through the rails, so their ends show in the channels like swaged tube.
# A flat tread, short light sides and a dark V below: that keeps them readable in one color.
rung = [(-0.1, 0.14), (-0.14, 0.02), (0, -0.16), (0.14, 0.02), (0.1, 0.14)]
for i in range(-4, 5):
    p.add(prism(rung, 1.78, "X", (0, 0, i * PITCH), "Steel"))

# Rails: C channels, open to the outside.
d = HALF - WALL
channel = [(IN, -HALF), (OUT, -HALF), (OUT, -d), (IN + WALL, -d), (IN + WALL, d), (OUT, d), (OUT, HALF), (IN, HALF)]
pair(prism(channel, 9.4, "Z", color="Steel"))

# Shoes: a wide pad that slopes in to the rail.
shoe = [(-0.5, -5), (0.5, -5), (0.5, -4.8), (0.31, -4.46), (-0.31, -4.46), (-0.5, -4.8)]
pair(prism(shoe, 0.38, "X", (0.81, 0, 0), "Steel"))

# Solid rail ends that curve over to the back, like the top of a dock ladder.
end = [(0.31, 4.46), (0.27, 4.74), (0.08, 5), (-0.36, 5), (-0.5, 4.9), (-0.5, 4.7), (-0.31, 4.46)]
pair(prism(end, 0.38, "X", (0.81, 0, 0), "Steel"))

p.finish()

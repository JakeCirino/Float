"""White pole and one sagging wire with 7 sockets. The bulbs are glowing parts in the place: balls
0.5 across, whose tops go into the sockets."""

from mapkit import *

m = MapMesh("StringLights")
END = S(-33.1, 0, -15.6)
BULBS = [9.07, 8.38, 7.95, 7.8, 7.92, 8.32, 9.0]  # heights of their middles, evenly spaced along the wire
HANG = 0.42  # from the wire to a bulb's middle
along = END.normalized()


def at(t, z):
    return Vector((END.x * t, END.y * t, z))


m.add(lathe([(0.3, 0), (0.3, 0.3), (0.2, 0.5)], 8, "Z", "Cream"))
m.add(lathe([(0.19, 0.3), (0.16, 10.2)], 8, "Z", "White"))
m.add(lathe([(0.24, 10.1), (0.24, 10.3), (0, 10.5)], 8, "Z", "Cream"))
# Hook out of the pole toward the wire, which starts inside its curl.
hook = [(0.1, 9.98), (0.42, 9.98), (0.56, 10.1), (0.52, 10.27), (0.36, 10.3)]
m.add(tube([along * d + Vector((0, 0, z)) for d, z in hook], 0.065, 4, color="Steel"))

# The wire goes through 9 points, with a curve between them.
heights = [10.2, *(z + HANG for z in BULBS), 10.17]
first = 0.5 / END.length
ts = [first, *(i / 8 for i in range(1, 9))]
heights[0] = 10.09
path = []
for i in range(8):
    z = [heights[max(i - 1, 0)], heights[i], heights[i + 1], heights[min(i + 2, 8)]]
    path.append(at(ts[i], z[1]))
    path.append(at((ts[i] + ts[i + 1]) / 2, (9 * (z[1] + z[2]) - z[0] - z[3]) / 16))
path.append(at(1, heights[8]))
m.add(tube(path, 0.075, 4, color="Ink"))

for i, z in enumerate(BULBS):
    p = at((i + 1) / 8, z)
    m.add(lathe([(0.16, 0.19), (0.09, 0.51)], 6, "Z", "Black").move(*p))
m.finish()

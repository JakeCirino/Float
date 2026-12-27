"""Rubber dodgeball, 2.2 studs wide, fired by the ball launcher. One round shell with its
seams painted on: two rings around each pole, as on the launcher's label, joined by four
seams down the sides, so it reads whichever way it spins."""

from gunkit import *

SPECS.setdefault("Dodgeball", {
    "studio": (2.2, 2.2, 2.2), "size": (2.2, 2.2, 2.2), "target": 480, "max": 500, "swatches": ["Red", "Maroon"],
})
g = Gun("Dodgeball")

R = 1.1
SEAM = 6  # degrees wide
# Degrees from the pole. The bands that end at 22 and 43 are the rings.
HALF = [17, 22, 37.5, 43, 59, 74.5]
RINGS = (22, 43)

polar = [180 - a for a in HALF] + [90] + HALF[::-1]
polar.sort()
# A seam in the middle of each quarter, and points on the axes, so the ball fills its box.
around = [q + a for q in range(0, 360, 90) for a in (0, (45 - SEAM / 2) / 2, 45 - SEAM / 2, 45 + SEAM / 2, 90 - (45 - SEAM / 2) / 2)]


def ring(p):
    p = math.radians(p)
    return [(R * math.sin(p) * math.cos(t), R * math.sin(p) * math.sin(t), R * math.cos(p)) for t in map(math.radians, around)]


ball = loft([[(0, 0, R)]] + [ring(p) for p in polar] + [[(0, 0, -R)]], "Red")

# The seams stop at the outer rings, so inside those their two edges become one.
merge = {}
for v in ball.bm.verts:
    down = math.degrees(math.acos(min(1, abs(v.co.z) / R)))
    side = math.degrees(math.atan2(v.co.y, v.co.x)) % 90
    if 1 < down < 30 and abs(side - 45 - SEAM / 2) < 0.01:
        merge[v] = min((o for o in ball.bm.verts if o is not v), key=lambda o: (o.co - v.co).length)
for a, b in merge.items():
    q = (a.co + b.co) / 2
    out = R * math.sin(math.acos(q.z / R)) / math.hypot(q.x, q.y)
    b.co = q.x * out, q.y * out, q.z
bmesh.ops.weld_verts(ball.bm, targetmap=merge)
ball._tidy()


def seam(c, n):
    down = math.degrees(math.acos(abs(c.z) / c.length))
    if any(HALF[HALF.index(r) - 1] < down < r for r in RINGS):
        return True
    side = math.degrees(math.atan2(c.y, c.x)) % 90
    return down > RINGS[-1] and abs(side - 45) < SEAM / 2


g.add(ball.paint("Maroon", seam))

g.finish(smooth_angle=50)

"""Inflatable beach ball. One round shell: the wedges, pole discs and valve are its own
faces, painted. The poles lean over so the valve faces the front."""
from propkit import *

p = Prop("BeachBall")

R = 2.0
WEDGES = ("Red", "White", "Blue", "White", "Yellow", "White")
PER_WEDGE = 3  # columns per wedge
BANDS = 8  # between the two pole discs
DISC = 17  # degrees from the pole to the edge of the white disc
VALVE = 8.5  # degrees from the pole to the edge of the valve cap
SINK = 0.06  # how far the cap sits below the skin around it
# Lean to the front, then sideways; spin about the poles. These angles put a vertex almost
# exactly on every axis, so the ball hardly needs stretching to fill its box.
TILT, TURN, SPIN = 38, -28, 46

columns = PER_WEDGE * len(WEDGES)


def ring(polar, n=columns):
    a, r = math.radians(polar), R * math.sin(math.radians(polar))
    return [(r * math.cos(t), r * math.sin(t), R * math.cos(a)) for t in (math.tau * i / n for i in range(n))]


# Bottom pole to the edge of the top disc.
rings = [[(0, 0, -R)]] + [ring(180 - DISC - (180 - 2 * DISC) * i / BANDS) for i in range(BANDS + 1)]
verts = [v for r in rings for v in r]
faces = [(0, 1 + (i + 1) % columns, 1 + i) for i in range(columns)]
colors = ["White"] * columns
for b in range(BANDS):
    lo, hi = 1 + b * columns, 1 + (b + 1) * columns
    for i in range(columns):
        j = (i + 1) % columns
        faces.append((lo + i, lo + j, hi + j, hi + i))
        colors.append(WEDGES[i // PER_WEDGE])

# Top disc: white down to a ring of half as many points, with the valve cap sunk inside.
half = columns // 2
outer, inner = len(verts) - columns, len(verts)
rim = ring(VALVE, half)
verts += rim + [(x * 0.94, y * 0.94, z - SINK) for x, y, z in rim]
for i in range(half):
    a, b, c = (outer + (2 * i + k) % columns for k in range(3))
    d, e = inner + i, inner + (i + 1) % half
    faces += [(a, b, d), (b, e, d), (b, c, e), (d, e, e + half, d + half)]
    colors += ["White"] * 4
faces.append(range(inner + half, inner + 2 * half))
colors.append("Red")

ball = Shell(verts, faces)
for f, color in zip(ball.bm.faces, colors):
    f[ball.layer] = SWATCH[color]
ball.rotate("Z", SPIN).rotate("X", -TILT).rotate("Z", TURN)

# Stretch the last bit (under 0.3%) to exactly 4 wide.
fit = [R / max(abs(v.co[k]) for v in ball.bm.verts) for k in range(3)]
assert max(fit) < 1.003, fit
p.add(ball.scale(*fit))

p.finish(smooth_angle=50)

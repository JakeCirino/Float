"""Upright arcade cabinet: two Purple side panels with Yellow edge trim carry the
silhouette; a Black body sits recessed between them, with the marquee, screen, control
deck and coin door on its front and a vented service door on its back.
"""

from propkit import *

p = Prop("ArcadeCabinet")

INNER, OUTER = 1.24, 1.46  # x of a side panel's two faces; the side stripes reach 1.5

# Side panel outline as (y, z), from the bottom back corner round the front.
PANEL = [
    (-1.5, -3.5), (0.55, -3.5), (0.55, -2.95), (1.0, -2.7),  # kicked-in base
    (1.0, -0.85), (1.5, -0.45), (1.5, 0.1), (0.85, 0.42),  # control deck
    (0.35, 2.12), (1.3, 2.3), (1.16, 3.5),  # screen, then the marquee overhang
    (-1.1, 3.5), (-1.5, 3.1),
]
# The body between the panels follows the same line, set back; most of all at the screen.
DECK0, DECK1 = (1.4, 0.0), (0.5, 0.36)
SCREEN0, SCREEN1 = DECK1, (-0.02, 2.24)
BODY = [
    (-1.36, -3.4), (0.43, -3.4), (0.43, -2.9), (0.88, -2.65),
    (0.88, -0.8), (1.4, -0.4), DECK0, DECK1,
    SCREEN1, (1.1, 2.42), (0.98, 3.4),
    (-1.05, 3.4), (-1.36, 3.08),
]


def side_panel():
    """Chamfered on the outside. The rim and chamfer are the Yellow trim, so it outlines
    the profile from the side as well as the front."""
    c = 0.08
    s = prism(PANEL, OUTER - c - INNER, "X", ((INNER + OUTER - c) / 2, 0, 0), "Yellow")
    s.inset(0.11, c, lambda _, n: n.x > 0.99)
    return s.paint("Purple", lambda _, n: abs(n.x) > 0.99 or n.z < -0.99)


def stripe(z, h):
    """A slanted band across the outside of the +X side panel."""
    y0, y1, rise = -1.39, 0.89, 1.3
    ring = [(1.5, y0, z), (1.5, y1, z + rise), (1.5, y1, z + rise + h), (1.5, y0, z + h)]
    return loft([ring, [(1.3, (y0 + y1) / 2, z + (rise + h) / 2)]], "Yellow")


class Face:
    """A flat work surface on the front or back of the body. `at(u, v, w)` is u to the
    viewer's right, v up the slope and w out of the surface, from the middle of the edge
    `low`..`high`, both (y, z)."""

    def __init__(self, low, high, back=False):
        a, b = Vector((0, *low)), Vector((0, *high))
        self.o, self.v = (a + b) / 2, (b - a).normalized()
        self.u = Vector((1 if back else -1, 0, 0))
        self.n = self.u.cross(self.v)

    def at(self, u, v, w=0.0):
        return self.o + self.u * u + self.v * v + self.n * w

    def decal(self, points, color, lift=0.04):
        """A flat shape just proud of the surface, closed by a point sunk behind it."""
        cu, cv = (sum(q[i] for q in points) / len(points) for i in (0, 1))
        return loft([[self.at(u, v, lift) for u, v in points], [self.at(cu, cv, -0.3)]], color)

    def bar(self, u, v, w, h, color, lift=0.04):
        w, h = w / 2, h / 2
        return self.decal([(u - w, v - h), (u + w, v - h), (u + w, v + h), (u - w, v + h)], color, lift)

    def panel(self, u, v, w, h, color, lift=0.08, slope=0.06):
        """A raised plate with sloped edges, sunk into the surface."""
        ring = lambda i, d: [self.at(u + a * (w / 2 - i), v + b * (h / 2 - i), d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return loft([ring(0, -0.05), ring(slope, lift)], color)

    def knob(self, u, v, profile, sides, color):
        """A round part standing on the surface: profile is [(radius, height), ...]."""
        ring = lambda r, h: [
            self.at(u + r * math.cos(t), v + r * math.sin(t), h)
            for t in (2 * math.pi * (i + 0.5) / sides for i in range(sides))
        ]
        return loft([ring(r, h) if r else [self.at(u, v, h)] for r, h in profile], color)


right = side_panel()
p.add(right, right.mirrored("X"))
for band in (stripe(-2.97, 0.42), stripe(-2.32, 0.2)):
    p.add(band, band.mirrored("X"))
body = prism(BODY, 2 * INNER + 0.06, "X", color="Black")
body.paint("Purple", lambda c, n: 0 < c.z < 0.4 and c.y > 0.6 and n.z > 0.8)  # deck top
p.add(body)

# marquee: a lit Yellow sign with a Purple star
sign = Face((1.1, 2.42), (0.98, 3.4))
p.add(sign.panel(0, 0, 2.42, 0.92, "Yellow", 0.08))
star = [((0.4 if i % 2 == 0 else 0.18) * math.sin(math.pi * i / 5), (0.4 if i % 2 == 0 else 0.18) * math.cos(math.pi * i / 5)) for i in range(10)]
p.add(sign.decal(star, "Purple", 0.12))

# screen: a made-up space shooter
screen = Face(SCREEN0, SCREEN1)
for u in (-0.7, 0, 0.7):
    p.add(screen.bar(u, 0.42, 0.44, 0.32, "Yellow"))
p.add(screen.bar(0.0, 0.0, 0.14, 0.26, "Yellow"))
p.add(screen.decal([(-0.36, -0.68), (0.36, -0.68), (0.0, -0.2)], "Purple"))

# control deck
deck = Face(DECK0, DECK1)
p.add(deck.knob(-0.62, 0.0, [(0.26, -0.05), (0.2, 0.08)], 8, "Black"))
p.add(deck.knob(-0.62, 0.0, [(0.09, 0.0), (0.09, 0.5)], 4, "Yellow"))
p.add(deck.knob(-0.62, 0.0, [(0, 0.36), (0.2, 0.46), (0.25, 0.6), (0.16, 0.78), (0, 0.84)], 8, "Yellow"))
for u, v in ((0.1, -0.12), (0.52, 0.06), (0.94, 0.12)):
    p.add(deck.knob(u, v, [(0.19, -0.05), (0.15, 0.13)], 8, "Yellow"))

# coin door
front = Face((0.88, -2.65), (0.88, -0.8))
p.add(front.panel(0, -0.1, 1.3, 1.3, "Purple"))
p.add(front.bar(0, 0.2, 0.18, 0.42, "Yellow", 0.12))
p.add(front.bar(0, -0.42, 0.7, 0.3, "Black", 0.12))

# back: service door with vents
back = Face((-1.36, -3.4), (-1.36, 3.08), back=True)
p.add(back.panel(0, 0, 2.0, 5.4, "Purple"))
for i in range(4):
    p.add(back.bar(0, 2.1 - 0.4 * i, 1.3, 0.18, "Black", 0.12))
p.add(back.bar(0.7, -0.6, 0.2, 0.5, "Yellow", 0.12))

p.finish()

"""The bridge: a white house of three floors with dark windows, open decks around it, and on
top the wheelhouse with its wings, an orange roof and the radar mast. In the ship's frame."""

from shipkit import *

m = MapMesh("ShipBridge")
W = "ShipWhite"

# ---- house: X -10..10, Z -46..-30
upright = lambda c, d: abs(d.z) > 0.9
m.add(box((20, 16, 18.02), S(0, 9.01, -38), W).bevel(0.5, where=upright))


def pane(x, y, z, wide, high, color="Glass"):
    """A window on the wall that is nearest: `z` or `x` is the wall's face."""
    if abs(x) > 9.9:
        m.add(sbox((0.3, high, wide), (x, y, z), color))
    else:
        m.add(sbox((wide, high, 0.3), (x, y, z), color))


for floor, y in enumerate((3.9, 9.1, 14.4)):
    # A gray band runs around the house behind the panes.
    m.add(sbox((20.16, 2.5, 12.6), (0, y, -38.5), "Steel"), sbox((16.9, 2.44, 16.16), (0, y, -38), "Steel"))
    for i in range(5):
        for z in (-29.95, -46.05):
            pane((i - 2) * 3.3, y, z, 2.6, 1.9)
    for i in range(4):
        for x in (-10.05, 10.05):
            pane(x, y, -38.5 + (i - 1.5) * 3.05, 2.35, 1.9)
    # A door on the lagoon side of each floor
    foot = (0.15, 6.7, 11.7)[floor]
    m.add(span((-10.14, foot, -31.75), (-9.8, foot + 3.9, -30.6), "HullBlueDark", bevel=0.0))
    m.add(sbox((0.3, 0.7, 0.6), (-10.1, foot + 2.8, -31.17), "Glass"))

# ---- open decks on floors 2 and 3
for y in (6.45, 11.45):
    m.add(sbox((22.4, 0.5, 18), (0, y, -38), W).paint("DeckRed", lambda c, n: n.z > 0.9))
X, BACK, FRONT = 11.05, -46.85, -29.15
# The boats hang at Z -43 to -33 on the lower one, so the rail is open there.
for end, gap in ((BACK, -43.6), (FRONT, -32.4)):
    path = [(-X, gap), (-X, end), (X, end), (X, gap)]
    posts = [(s * X, z) for s in (-1, 1) for z in (gap, end)] + [(x, end) for x in (-5.5, 0, 5.5)]
    rail(m, path, 6.7, 1.25, posts)
rail(m, [(-X, BACK), (-X, FRONT), (X, FRONT), (X, BACK)], 11.7, 1.35,
     [(s * X, z) for s in (-1, 1) for z in (BACK, -42.4, -38, -33.6, FRONT)] + [(x, z) for x in (-5.5, 0, 5.5) for z in (BACK, FRONT)],
     closed=True)

# ---- roof of the house, where the funnel stands
m.add(sbox((20.7, 0.45, 8.3), (0, 18.0, -42.4), W).paint("DeckRed", lambda c, n: n.z > 0.9))
rail(m, [(-10.15, -39.8), (-10.15, -46.35), (10.15, -46.35), (10.15, -39.8)], 18.2, 1.3,
     [(s * 10.15, z) for s in (-1, 1) for z in (-43, -46.35)] + [(-5, -46.35), (5, -46.35)])
m.add(sbox((6.9, 0.7, 6.2), (0, 18.4, -43.25), W, bevel=0.15))  # around the funnel's foot
for x in (-7.6, 7.6):  # air intakes, bent over to face forward
    m.add(rod([(x, 18, -43), (x, 19.6, -43), (x, 20.2, -42.6), (x, 20.25, -41.8)], 1.1, W, 8)
          .paint("Ink", lambda c, n: n.y < -0.8))

# ---- stairs on the lagoon side: from the boats up to the next deck, and from there to the wing
ladder(m, (-10.6, 6.7, -43.7), (-10.6, 12.0, -46.4), 0.42, 5)
ladder(m, (-10.6, 11.7, -44.6), (-10.6, 18.5, -39.4), 0.42, 7)

# ---- wings
m.add(sbox((28, 0.6, 10.5), (0, 18.35, -33.75), W).paint("DeckRed", lambda c, n: n.z > 0.9))
for s in (-1, 1):
    m.add(span((min(s * 13.65, s * 13.98), 18.5, -38.9), (max(s * 13.65, s * 13.98), 20.4, -28.55), W))
    for z0, z1 in ((-28.88, -28.53), (-38.95, -38.6)):
        a, b = sorted((s * (9.3 if z0 > -30 else 11.6), s * 13.9))
        m.add(span((a, 18.52, z0), (b, 20.35, z1), W))
    # An orange cap along the top, struts below, and the side light: green to starboard, red to port
    m.add(span((min(s * 13.55, s * 14), 20.3, -39), (max(s * 13.55, s * 14), 20.55, -28.5), "FunnelOrange"))
    for z in (-37.4, -30.6):
        m.add(bar((s * 9.9, 16.0, z), (s * 13.2, 18.2, z), 0.45, W))
    m.add(sbox((0.24, 0.7, 1.1), (s * 13.88, 19.3, -30.2), "Green" if s < 0 else "Red"))
# Searchlight on the lagoon wing
m.add(bar((-12.6, 18.5, -29.8), (-12.6, 20.9, -29.8), 0.3, "Gray"))
m.add(lathe([(0.35, -0.5), (0.62, 0.3), (0.62, 0.5)], 8, "Y", "Gray").scale(1, -1, 1).paint("Yellow", lambda c, n: n.y < -0.9)
      .move(*S(-12.6, 21.2, -29.8)))

# ---- wheelhouse: its front leans out over the deck
SILL, LINTEL = (-30.1, 20.9), (-29.2, 23.75)
m.add(side_prism([(-40, 18.4), (-30.1, 18.4), SILL, LINTEL, (-29.2, 24.6), (-40, 24.6)], 19, W))
m.add(side_prism([(-40.08, 20.75), (SILL[0] + 0.06, 20.75), (LINTEL[0] + 0.06, 23.8), (-40.08, 23.8)], 19.16, "Steel"))
lean = math.degrees(math.atan2(LINTEL[0] - SILL[0], LINTEL[1] - SILL[1]))
mid = [(a + b) / 2 for a, b in zip(SILL, LINTEL)]
for i in range(7):
    m.add(sbox((2.2, 2.35, 0.4), (0, 0, 0), "Glass").rotate("X", lean).move(*S((i - 3) * 2.6, mid[1], mid[0])))
for s in (-1, 1):
    for i in range(3):
        m.add(sbox((0.4, 2.2, 2.1), (s * 9.5, 22.3, -31.6 - i * 2.5), "Glass"))
    m.add(span((min(s * 9.3, s * 9.72), 18.7, -39.5), (max(s * 9.3, s * 9.72), 22.9, -38.2), "HullBlueDark"))
    m.add(sbox((0.4, 0.9, 0.7), (s * 9.6, 21.7, -38.85), "Glass"))
    for i in range(2):
        m.add(sbox((2.6, 2.0, 0.4), (s * (3 + i * 3.6), 22.3, -40), "Glass"))

# ---- roof
m.add(sbox((21.2, 0.85, 12.4), (0, 24.85, -34.75), "FunnelOrange", bevel=0.25))
m.add(sbox((7.5, 0.5, 5.6), (0, 25.4, -35.8), "FunnelOrange", bevel=0.15))

# ---- radar mast, on two legs that lean on it from behind
m.add(post([(0.55, 25.2), (0.4, 31), (0.26, 31.4), (0.2, 33)], 0, -36, W))
for s in (-1, 1):
    m.add(bar((s * 2.1, 25.4, -37.9), (s * 0.15, 30.2, -36.2), 0.32, W))
m.add(sbox((5.4, 0.3, 0.35), (0, 30.2, -36), W))
for s in (-1, 1):
    m.add(post([(0.09, 29.0), (0.09, 31.4)], s * 2.45, -36, "Gray", 4))
    m.add(sbox((0.4, 0.5, 0.4), (s * 1.5, 30.55, -36), "Yellow" if s < 0 else "Red"))
# Big scanner on a bracket in front, small one below it on the other side
m.add(sbox((1.3, 0.25, 1.9), (0, 31.2, -35.3), W))
m.add(post([(0.38, 31.2), (0.38, 31.75)], 0, -34.9, "Gray"))
m.add(sbox((6, 0.55, 0.5), (0, 32.0, 0), W).paint("FunnelOrange", lambda c, n: abs(n.x) > 0.9).rotate("Z", 28).move(*S(0, 0, -34.9)))
m.add(sbox((1.1, 0.25, 1.7), (0, 28.2, -35.2), W))
m.add(post([(0.3, 28.2), (0.3, 28.7)], 0, -34.8, "Gray"))
m.add(sbox((3.4, 0.42, 0.4), (0, 28.9, 0), W).rotate("Z", -20).move(*S(0, 0, -34.8)))
# Satellite domes and whip antennas
for x, z, r in ((-6.6, -37.2, 1.15), (6.8, -36.4, 0.85)):
    m.add(post([(r * 0.55, 25.1), (r * 0.45, 25.9), (r, 26.1), (r, 26.1 + r * 0.6), (r * 0.65, 26.1 + r * 1.35), (0, 26.1 + r * 1.65)], x, z, W))
for x, z, top in ((-9.6, -39.6, 30.2), (9.6, -39.6, 31.0), (9.4, -30.2, 28.6)):
    m.add(post([(0.12, 25), (0.07, top)], x, z, "Gray", 4))

# ---- rust running down from the edges
def streak(axis, face, at, top, long, wide):
    """A thin patch with two tails on a wall. `face` is where the wall is, `at` where along it."""
    side = math.copysign(1, face if axis == "X" else face + 38)
    shape = [(-0.5, 0), (0.5, 0), (0.36, 0.6), (0.2, 0.32), (-0.12, 1), (-0.4, 0.42)]
    place = lambda u, y, d: S(face + side * d, y, u) if axis == "X" else S(u, y, face + side * d)
    m.add(loft([[place(at + u * wide, top - v * long, d) for u, v in shape] for d in (-0.1, 0.09)], "Rust"))


for spot in (
    ("X", -10, -45.0, 17.9, 2.4, 0.9), ("X", -10, -45.1, 6.25, 2.6, 0.9),
    ("Z", -30, -9.0, 17.9, 2.6, 0.8), ("Z", -30, 8.9, 11.25, 2.4, 0.8), ("Z", -46, 8.9, 17.8, 3.0, 0.9),
):
    streak(*spot)

m.finish()

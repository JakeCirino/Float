"""Car tire with no wheel in it, standing on edge. The hole goes right through and widens
inside, so it reads as a hollow casing. A V-shaped tread and a gray lip break up the black."""
from propkit import *

LUGS = 12  # divisible by 4, so lugs land on +-Y and +-Z and fill the size box
SKEW = 0.16  # how far each lug leans round the tire from the center groove to the shoulder

p = Prop("Tire")

# (radius, x) from the inside of the casing, round the lip and over the sidewall to the
# tread base; the -X half mirrors it.
half = [
    (1.36, 0.22),  # casing wall
    (1.02, 0.39), (1.27, 0.46),  # lip
    (1.33, 0.34),  # crease that sets the lip off from the sidewall
    (1.58, 0.47), (1.80, 0.37),  # sidewall bulge and shoulder
]
bands = ["Black", "Gray", "Gray", "Black", "Black"]
p.add(lathe(
    half + [(r, -x) for r, x in reversed(half)], LUGS,
    color=bands + ["Black"] + bands[::-1] + ["Black"], closed=True, phase=0.5,
))


def lug(side, degrees):
    """A tread block from the center groove over the shoulder, wider at its foot."""
    outline = [(0.06, 1.62), (0.06, 2.0), (0.37, 2.0), (0.5, 1.66)]  # (x, radius)
    rings = [
        [(side * x, s * (0.36 if r > 1.9 else 0.41) + SKEW * (x / 0.5 - 0.5), r) for x, r in outline]
        for s in (-1, 1)
    ]
    p.add(loft(rings, "Black").rotate("X", degrees))


for i in range(LUGS):
    lug(1, 360 / LUGS * i)
    lug(-1, 360 / LUGS * i)

p.finish()

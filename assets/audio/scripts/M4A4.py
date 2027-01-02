"""M4A4: a tight, bright crack with a short, dry body, and a light, quick action.

A 5.56 mm is a small, very fast bullet: more crack and less push than the AK47. It fires every 0.1 s and
each shot cuts off the one before, so it has to be nearly over by then. The shot is at 0 s in the
project. Handling sounds go from 2 s on, a second apart: recordings of real
guns, cut and layered. ../SOURCES.md says where they are from.

    python3 assets/audio/scripts/M4A4.py           # layers and project
    python3 assets/audio/scripts/M4A4.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "M4A4"
FIRED = 0.65  # seconds


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def fired():
    # A smaller, faster bullet: a shorter shock wave, and sooner back from the ground. Its brightness is
    # at 2 to 5 kHz. Above that there is only the first snap, as a longer hiss would be harsh.
    crack = mix(0.1,
        (0, shock(0.24, 0.01), 1.0),
        (0, bands(0.1, 311, [(2300, 1, 2, 0.011), (3700, 1, 2, 0.009), (6000, 1, -2, 0.005), (10000, 1, -5, 0.0025)], spike=1.6), 0.42),
        (0, bands(0.1, 321, [(1900, 1, 1, 0.024), (3100, 1, 1, 0.020), (4800, 1, -3, 0.014)], spike=1.3), 0.13),
        (0.0011, shock(0.22, 0.01), -0.5))
    layer("Fired_crack", crack)

    gas = bands(0.25, 312, [
        (150, 1.2, -1, 0.026, 0.0008), (310, 1.2, 2, 0.028, 0.0005), (640, 1.2, 3, 0.028, 0.0003),
        (1250, 1.2, 3, 0.027), (2400, 1.2, 2, 0.024), (4300, 1.2, -2, 0.017), (8000, 1, -11, 0.007),
    ], spike=1.4)
    layer("Fired_blast", mix(0.25, (0, blast(0.45, 0.25), 3.5), (0, gas, 1)))

    # Where the AK47 has a throaty rattle, this has a tight slap, an octave higher and without the flutter.
    slap = bands(0.2, 313, [(700, 3, -2, 1), (1150, 3, 1, 1), (1900, 3, 2, 1), (2900, 3, 0, 1)], spike=1.3)
    layer("Fired_slap", drive(slap, 3) * fall(0.2, 0.023, 0.0003))

    layer("Fired_thump", thump(0.2, 255, 105, 0.009, 0.020) * curve(0.2, (0, 1), (0.065, 1), (0.09, 0)))

    # A light carrier runs into the buffer in the stock: dull, as a spring takes the blow. Then the bolt
    # snaps shut in its aluminum receiver, long before the next shot.
    layer("Fired_action", mix(0.25,
        (0.003, hit(0.08, "sheet", 1900, 314, 0.08, tau=0.5), 0.3),
        (0.027, hit(0.1, "sheet", 950, 315, 0.2, tau=0.5), 0.55),
        (0.063, contact(0.08, 316, metal(317, 900, 7000, 0.006, lean=-2.5), 5, 0.003, 0.0009, dry=0.2), 0.8),
        (0.0635, hit(0.1, "sheet", 1750, 318, 0.08, tau=0.5), 0.5)))

    # The buffer spring: a short, loose rustle in the stock between the two.
    spring = metal(319, 1300, 5200, 0.010, lean=-1.5)
    layer("Fired_spring", slide(0.06, 320, curve(0.06, (0, 1), (0.02, 0.5), (0.034, 0.7), (0.06, 0)), spring, 260))

    # Open water and low walls again, but there is little low end to come back.
    wash = bands(FIRED, 325, [
        (190, 1, -2, 0.10, 0.010), (420, 1, 1, 0.10, 0.008), (900, 1, 1, 0.09, 0.006),
        (1900, 1, -2, 0.07, 0.005), (3800, 1, -8, 0.05, 0.004),
    ])
    layer("Fired_tail", wash * lumps(FIRED, 329, 20, 2.5))


# ------------------------------------------------------------------ handling
#
# Aluminum, plastic and small, hard steel: every sound is short. Each is one contact, and only the magazine coming out has
# two: the button, and then it drops. The pieces of a contact start within 10 ms and get softer, so that they blend into one,
# and each recording is cut before its next contact. With more contacts than these it sounded too busy. The recordings are of
# this very gun, an AR-15, at nearly their own speed.


def hefts():
    """The knock underneath each sound, which the recordings don't have: higher and shorter than the AK47's."""
    layer("MagOut_heft", mix(0.2, (0, heft(0.06, 340, 230, 0.006), 0.5), (0.088, heft(0.1, 341, 200, 0.008), 0.8)))
    layer("MagIn_heft", heft(0.12, 343, 190, 0.010))
    layer("BoltBack_heft", heft(0.1, 344, 230, 0.008))
    layer("BoltForward_heft", heft(0.15, 345, 200, 0.010))


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. D is an AR-15.
HANDLING = {
    "MagOut": (0.2, 0, [
        ("D_5", 1.3925, 0.021, 0, 0, 1),  # the button
        ("D_3", 4.0045, 0.06, 0.002, -4, 0.95),
        ("D_9", 0.5335, 0.08, 0.002, -7, 0.9),  # lets it fade, where the others stop short
        ("D_3", 1.6205, 0.10, 0.088, -4.5, 1),  # it drops out of the well, softer
        ("D_4", 1.2635, 0.022, 0.0875, -6.5, 0.95),
    ]),
    "MagIn": (0.2, 0, [
        ("D_4", 1.2865, 0.14, 0, 0, 1),  # the catch
        ("D_2", 8.0825, 0.12, 0.002, -1, 0.95),
        ("D_6", 0.5955, 0.08, 0.005, -2, 1),
    ]),
    "BoltBack": (0.1, -4, [
        ("D_6", 0.5955, 0.06, 0, -3, 1),  # the handle is all the way back: softer than the bolt that follows
        ("D_9", 0.5335, 0.06, 0.0015, -9, 1.1),
    ]),
    "BoltForward": (0.2, 1, [
        ("D_13", 0.3875, 0.15, 0, 0, 1),  # it snaps shut
        ("D_11", 0.4225, 0.12, 0.003, -1, 0.92),
        ("D_14", 0.7325, 0.10, 0.0065, -4, 0.95),
        ("D_3", 1.6205, 0.10, 0.010, 0, 0.9),  # and its weight
    ]),
}


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 55), ("bell", 420, 1.2, -1), ("bell", 2600, 1.5, 1), ("high", 9000, -3)), comp(-14, 2.5, attack=5, release=45, makeup=3), shape(20), limit(-1, -4)])
    p.track("Fired crack", db=3, into=a, fx=[eq(("hp", 900))]).play("Fired_crack")
    p.track("Fired blast", db=-1, into=a, fx=[shape(30)]).play("Fired_blast")
    p.track("Fired slap", db=-4, into=a, fx=[warm(40), eq(("hp", 400))]).play("Fired_slap")
    p.track("Fired thump", db=-4, into=a, fx=[warm(40), eq(("lp", 500))]).play("Fired_thump")
    p.track("Fired action", db=-9.5, into=a, fx=[eq(("hp", 600), ("bell", 3000, 1, 2))]).play("Fired_action")
    p.track("Fired spring", db=-20, into=a, fx=[eq(("hp", 900))]).play("Fired_spring", 0.029)
    p.track("Fired tail", db=-15, into=a, fx=[eq(("hp", 120), ("lp", 5500))]).play("Fired_tail", 0.010)
    space = p.track("Fired space", db=-5, into=a, fx=[echoes((38, -7, 4000), (83, -14, 2600), (147, -18, 1800), (221, -21, 1300)), reverb(-5, 48, 75, dry=-4, hp=180, lp=4500)])
    for t in p.tracks[1:4]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)

    p.handling(2, HANDLING, tone=[("bell", 300, 1.5, 2), ("high", 9000, -4)])
    p.write()


fired()
hefts()
if "layers" not in sys.argv:
    project()

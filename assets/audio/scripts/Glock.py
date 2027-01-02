"""Glock: a light, dry snap, with a quick snick-snack of the slide right behind it.

A 9 mm is a small, light bullet, just faster than sound: a shock wave as the rifles have, but little of it. The gas
is a quarter of a rifle's, so the blast is a tight slap around 1 kHz, over in 0.025 s, with one short knock of body under it.
The slide is thin and fast, and a plastic frame swallows its ring: back at 27 ms, home at 50. Then it's over, with the
shortest tail of all guns. The shot is at 0 s in the project. Handling sounds go from 2 s on, a second apart: recordings
of real guns, cut and layered. ../SOURCES.md says where they are from.

    python3 assets/audio/scripts/Glock.py           # layers and project
    python3 assets/audio/scripts/Glock.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "Glock"
FIRED = 0.55  # seconds
BACK, HOME = 0.027, 0.050  # when the slide hits the frame, and when it's home again


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def fired():
    # Barely faster than sound: a thin shock wave, and its echo from the ground. What is above 2.5 kHz is gone in a few ms,
    # so it snaps without hissing.
    crack = mix(0.08,
        (0, shock(0.20, 0.01), 1.0),
        (0, bands(0.08, 2011, [(1900, 1, 0, 0.008), (3000, 1, 0, 0.0065), (5200, 1, 1, 0.005), (8500, 1, -1, 0.003)], spike=1.5), 0.50),
        (0.0016, filt(shock(0.20, 0.01), ("lp", 5000)), -0.45))
    layer("Fired_crack", crack)

    # A slap of gas: held for a few ms, then it drops faster than the M1911's.
    gas = bands(0.2, 2012, [
        (200, 1.2, -3, 1), (360, 1.2, -2, 1), (650, 1.2, 1, 1), (1050, 1.2, 4, 1),
        (1700, 1.2, 3, 1), (2800, 1.2, -1, 1), (4500, 1.2, -6, 1),
    ], spike=1.2)
    layer("Fired_blast", mix(0.2, (0, blast(0.55, 0.2), 1.2), (0, drive(gas, 2.5) * fall(0.2, 0.0065, 0.0002, 0.009), 1)))

    # The bark of a short barrel, over an octave above the M1911's pop, and all noise: a tone here would be a snare drum.
    bark = bands(0.15, 2013, [(750, 2, 0, 1), (1100, 2, 2, 1), (1600, 2, 1, 1)], spike=1.2)
    layer("Fired_bark", drive(bark, 3) * fall(0.15, 0.007, 0.0004, 0.008))

    # What makes it a gun and not a toy: one knock at 150 to 300 Hz, gone before the slide is home.
    knock = bands(0.15, 2014, [(170, 1.5, 0, 1), (240, 1.5, 2, 1), (330, 1.5, 0, 1)])
    layer("Fired_knock", mix(0.15,
        (0, thump(0.15, 380, 165, 0.006, 0.010) * curve(0.15, (0, 1), (0.02, 1), (0.04, 0)), 0.8),
        (0, drive(knock, 2) * curve(0.15, (0, 0), (0.002, 1), (0.013, 0.9), (0.024, 0.2), (0.036, 0)), 1)))

    # Thin steel on plastic: a few hard touches close together, and a dry tap of the frame. Of 80
    # sets of seeds each, these are the most even in pitch.
    thin = [metal(s, 1100, 9000, 0.0035, lean=-1.2) for s in (20980, 20412)]
    shell = [metal(s, 350, 2400, 0.0035, lean=-2.0) for s in (20600, 20485)]
    layer("Fired_back", mix(0.15,
        (BACK, contact(0.06, 20385, thin[0], 5, 0.0015, 0.0008, dry=0.3), 1.0),
        (BACK + 0.0005, contact(0.06, 20630, shell[0], 4, 0.002, 0.0012, dry=0), 0.8)))
    layer("Fired_home", mix(0.15,
        (HOME, contact(0.06, 20875, thin[1], 5, 0.0012, 0.0006, dry=0.3), 1.0),
        (HOME + 0.0005, contact(0.06, 20888, shell[1], 4, 0.0018, 0.001, dry=0), 0.6)))

    # Open water and low walls, which hardly hear it.
    wash = bands(FIRED, 2041, [
        (240, 1, 0, 0.080, 0.008), (480, 1, 1, 0.085, 0.007), (950, 1, 1, 0.080, 0.005),
        (1900, 1, -3, 0.060, 0.004), (3600, 1, -9, 0.040, 0.003),
    ])
    layer("Fired_tail", wash * lumps(FIRED, 2042, 16, 1.5))


# ------------------------------------------------------------------ handling
#
# A plastic frame around thin, hard steel: a quick, bright snap with a dead knock under it at 300 to 600 Hz, where the M1911 has
# little. The recordings are of a Walther PPQ, which is built the same way, slowed down a little, as they were made so close
# that they are thin. What is dark in them is from a small Ruger and the plastic stock, magazine and bolt of an AR-15.


def body(at, seeds, hz, tau, gain=1):
    """A hand's weight, and above it the plastic frame, which takes the knock without ringing."""
    return (at, heft(0.12, seeds[0], hz, tau), gain), (at, heft(0.09, seeds[1], 430, 0.008), 0.8 * gain)


def hefts():
    """The knock underneath each sound, which the recordings don't have: higher and shorter than the M1911's."""
    layer("MagOut_heft", mix(0.22, *body(0, (2061, 2071), 230, 0.010, 0.5), *body(0.134, (2062, 2072), 205, 0.011)))
    layer("MagIn_heft", mix(0.13, *body(0, (2063, 2073), 205, 0.013)))
    layer("SlideForward_heft", mix(0.13, *body(0, (2064, 2074), 215, 0.012)))


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. X is a Walther PPQ, D an AR-15, N a Mossberg rifle and
# Q a Ruger 10/22.
HANDLING = {
    "MagOut": (0.22, 4, [
        ("X_3", 0.8190, 0.07, 0, -1, 0.86),  # the button
        ("X_5", 1.3590, 0.08, 0.001, -4, 0.84),
        ("Q_2", 0.4725, 0.05, 0.0005, -4, 0.8),
        ("N_11", 2.2305, 0.105, 0.026, -13, 1),  # plastic slides out of plastic
        ("X_2", 0.7270, 0.03, 0.134, 8, 0.88),  # and comes free
        ("X_12", 0.8570, 0.03, 0.1355, 9, 0.9),
        ("D_17", 0.6450, 0.07, 0.1345, 6, 0.8),
    ]),
    "MagIn": (0.19, 5.5, [
        ("X_2", 0.7560, 0.08, 0, 2, 0.78),  # clicks home
        ("X_4", 3.0450, 0.07, 0.001, 2, 0.82),
        ("D_5", 1.2250, 0.08, 0.0005, 3, 0.8),
        ("X_4", 3.1300, 0.06, 0.024, -7, 0.82),
        ("D_17", 10.7070, 0.07, 0.046, 5, 0.85),  # and settles, softly
    ]),
    "SlideForward": (0.2, 4, [
        ("X_16", 0.9140, 0.09, 0, 2, 0.82),  # snaps home
        ("X_17", 1.1720, 0.08, 0.0008, 2, 0.78),
        ("D_9", 0.5330, 0.08, 0.0005, -4, 0.8),
        ("X_12", 2.9360, 0.06, 0.011, -5, 0.8),
        ("X_23", 4.2170, 0.07, 0.030, -9, 0.8),  # and settles in the frame
    ]),
}


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 70), ("bell", 3500, 1.2, -1), ("high", 6500, -3)), comp(-14, 2.2, attack=5, release=25, makeup=3), shape(26), limit(-1, -4)])
    p.track("Fired crack", db=4, into=a, fx=[eq(("hp", 900))]).play("Fired_crack")
    p.track("Fired blast", db=-1, into=a, fx=[shape(25)]).play("Fired_blast")
    p.track("Fired bark", db=-4, into=a, fx=[warm(40), eq(("hp", 350))]).play("Fired_bark")
    p.track("Fired knock", db=-2.5, into=a, fx=[warm(40), eq(("lp", 600))]).play("Fired_knock")
    p.track("Fired slide back", db=-6, into=a, fx=[eq(("hp", 350), ("lp", 9000))]).play("Fired_back")
    p.track("Fired slide home", db=-11, into=a, fx=[eq(("hp", 400), ("lp", 9000))]).play("Fired_home")
    p.track("Fired tail", db=-17, into=a, fx=[eq(("hp", 150), ("lp", 5000))]).play("Fired_tail", 0.008)
    space = p.track("Fired space", db=-12, into=a, fx=[echoes((33, -9, 3800), (71, -15, 2600), (118, -20, 1800)), reverb(-6, 36, 80, dry=-4, hp=200, lp=4500)])
    for t in p.tracks[1:4]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)

    p.handling(2, HANDLING, tone=[("bell", 450, 1.6, 3.5), ("bell", 3500, 1.2, 1.5), ("high", 8000, -5.5)])
    p.write()


fired()
hefts()
if "layers" not in sys.argv:
    project()

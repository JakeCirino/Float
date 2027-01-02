"""M1911: a round, fat pop with a push behind it, and a heavy steel slide that slams back and home again.

A .45 is a wide, slow bullet, slower than sound. So there is no shock wave as the rifles have: the front is the gas
alone, hard but rounded off, with little above 4 kHz. The barrel is as long as a hand, and the blast is over as soon as
it's out: nothing but the slide and a thin tail after 0.1 s. The shot is at 0 s in the project. Handling sounds go from
2 s on, a second apart: recordings of real guns, cut and layered. ../SOURCES.md says where they are from.

    python3 assets/audio/scripts/M1911.py           # layers and project
    python3 assets/audio/scripts/M1911.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "M1911"
FIRED = 0.75  # seconds
BACK, HOME = 0.045, 0.086  # when the slide hits the frame, and when it's home again


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def fired():
    # A jump in pressure, wider than any bullet's shock wave and with its corner taken off.
    front = mix(0.12,
        (0, filt(blast(1.1, 0.12), ("lp", 5000)), 1.0),
        (0, bands(0.12, 1911, [(650, 1, 1, 0.009), (1200, 1, 2, 0.008), (2100, 1, 1, 0.006), (3600, 1, -3, 0.004)], spike=1.3), 0.34),
        (0.0032, filt(blast(1.0, 0.1), ("lp", 2200)), -0.4))  # back from the ground
    layer("Fired_front", front)

    # Held for a moment, then gone: that's the pop. A rifle's blast fades more slowly than this.
    gas = bands(0.25, 1912, [
        (140, 1.2, -1, 1), (250, 1.2, 2, 1), (430, 1.2, 4, 1), (760, 1.2, 3, 1),
        (1300, 1.2, 2, 1), (2300, 1.2, -1.5, 1), (4000, 1.2, -10, 1),
    ], spike=1.1)
    layer("Fired_blast", mix(0.25, (0, blast(1.0, 0.25), 1.0), (0, drive(gas, 2.5) * fall(0.25, 0.012, 0.0004, 0.010), 1)))

    # The roundness: one short, falling knock in the middle, with noise at the same pitches so that it isn't a note.
    knock = bands(0.2, 1913, [(260, 2, 0, 1), (380, 2, 2, 1), (560, 2, 0, 1)], spike=1.0)
    layer("Fired_pop", mix(0.2, (0, thump(0.2, 520, 190, 0.007, 0.013), 0.8), (0, drive(knock, 2) * fall(0.2, 0.014, 0.0008, 0.008), 1)))

    # The push, into two hands and no shoulder: it's out of the way before the slide is home.
    push = bands(0.2, 1914, [(110, 1.5, -1, 1), (160, 1.5, 2, 1), (230, 1.5, 1, 1)], spike=1.0)
    layer("Fired_push", drive(push, 2) * curve(0.2, (0, 0), (0.004, 1), (0.018, 0.9), (0.034, 0.25), (0.055, 0)))
    layer("Fired_thump", thump(0.2, 220, 102, 0.010, 0.018) * curve(0.2, (0, 1), (0.035, 1), (0.065, 0)))

    # A pound of steel stops against the frame: low and dead. Coming home it locks around the barrel: tighter and
    # a little brighter. Few touches, close together, and no edge that could ring. Of 60 sets of seeds, these are among
    # the most even in pitch.
    block = [metal(s, 300, 5000, 0.006, lean=-2.2) for s in (19182, 19135)]
    lock = [metal(s, 700, 6000, 0.005, lean=-2.0) for s in (19117, 19134)]
    layer("Fired_back", mix(0.2,
        (BACK, contact(0.1, 19125, block[0], 6, 0.0025, 0.0016, dry=0.2), 1.0),
        (BACK + 0.0015, contact(0.08, 19131, lock[0], 4, 0.002, 0.001, dry=0.2), 0.4)))
    layer("Fired_home", mix(0.25,
        (HOME, contact(0.1, 19171, lock[1], 6, 0.002, 0.0012, dry=0.2), 1.0),
        (HOME + 0.001, contact(0.1, 19145, block[1], 6, 0.003, 0.0016, dry=0.2), 0.9),
        (HOME + 0.013, contact(0.06, 1935, lock[0], 4, 0.004, dry=0.2), 0.18)))
    layer("Fired_weight", mix(0.25, (BACK, heft(0.1, 1941, 170, 0.010), 1.0), (HOME, heft(0.1, 1942, 210, 0.008), 0.7)))

    # Open water and low walls. A pistol sends little out there: dull, and soon gone.
    wash = bands(FIRED, 1951, [
        (130, 1, -1, 0.11, 0.012), (260, 1, 2, 0.12, 0.010), (520, 1, 2, 0.11, 0.008),
        (1000, 1, 0, 0.09, 0.006), (2000, 1, -6, 0.065, 0.005), (3800, 1, -14, 0.045, 0.004),
    ])
    layer("Fired_tail", wash * lumps(FIRED, 1952, 14, 1.5))


# ------------------------------------------------------------------ handling
#
# A pound and a half of steel, and a steel magazine full of fat rounds: a pistol, but every sound is a dull, solid clack. The
# recordings are of a 1911, slowed down, as they were made so close that they are thin. What is dark in them is from bigger guns.


def hefts():
    """The knock underneath each sound, which the recordings don't have: between a rifle's and the Glock's."""
    layer("MagOut_heft", mix(0.27, (0, heft(0.08, 1961, 210, 0.007), 0.5), (0.134, heft(0.1, 1962, 170, 0.010), 1)))
    layer("MagIn_heft", heft(0.14, 1963, 160, 0.012))
    layer("SlideForward_heft", heft(0.16, 1964, 150, 0.013))


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. A is a 1911, C an AK-47, D an AR-15, K a pump shotgun
# (Model 12), N a Mossberg rifle, P a PPSh and U an SKS. MagIn and SlideForward are marked when the piece is home, so what leads
# up to it can't be heard.
HANDLING = {
    "MagOut": (0.25, 0, [
        ("A_5", 0.2005, 0.06, 0, 5, 0.8),  # the button
        ("A_3", 1.1530, 0.10, 0.001, 1, 0.8),
        ("N_11", 2.2305, 0.115, 0.022, -10, 0.98),  # slides down the grip, faster and faster
        ("D_3", 1.6205, 0.10, 0.134, -1, 0.85),  # and comes free
        ("A_2", 0.9070, 0.05, 0.1355, -3, 0.75),
        ("C_16", 3.4355, 0.08, 0.165, -11, 0.9),  # its rounds shift
    ]),
    "MagIn": (0.24, 0, [
        ("A_2", 0.9760, 0.07, 0, 0, 0.7),  # slapped home, and the catch
        ("A_4", 0.9270, 0.07, 0.0015, -4, 0.68),
        ("D_2", 8.0825, 0.12, 0.001, 2, 0.85),
        ("P_6", 0.2785, 0.06, 0.018, 8, 0.9),
        ("U_0", 5.5680, 0.08, 0.052, -7, 0.9),  # a round settles
    ]),
    "SlideForward": (0.25, 2, [
        ("A_26", 0.3880, 0.08, 0, 1, 0.66),  # slams home
        ("A_18", 0.6940, 0.10, 0.001, -4, 0.62),
        ("K_1", 1.0695, 0.12, 0.001, 0, 0.8),
        ("C_14", 1.5105, 0.12, 0.0135, -5, 0.8),  # and locks around the barrel
        ("A_13", 1.3490, 0.06, 0.015, -1, 0.66),
        ("D_3", 5.7365, 0.10, 0.045, -7, 0.9),  # what is loose in it shakes
    ]),
}


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 50), ("bell", 300, 1.2, 1), ("high", 5000, -3)), comp(-14, 2.2, attack=7, release=30, makeup=3), shape(15), limit(-1, -4)])
    p.track("Fired front", db=3, into=a, fx=[eq(("hp", 350))]).play("Fired_front")
    p.track("Fired blast", db=-1, into=a, fx=[shape(20)]).play("Fired_blast")
    p.track("Fired pop", db=-2, into=a, fx=[warm(30), eq(("hp", 120))]).play("Fired_pop")
    p.track("Fired push", db=-6, into=a, fx=[warm(30), eq(("lp", 400))]).play("Fired_push")
    p.track("Fired thump", db=-4, into=a, fx=[warm(40), eq(("lp", 400))]).play("Fired_thump")
    p.track("Fired slide back", db=-7, into=a, fx=[eq(("hp", 250), ("lp", 5000))]).play("Fired_back")
    p.track("Fired slide home", db=-14, into=a, fx=[eq(("hp", 300), ("lp", 6000))]).play("Fired_home")
    p.track("Fired weight", db=-13, into=a).play("Fired_weight")
    p.track("Fired tail", db=-17, into=a, fx=[eq(("hp", 90), ("lp", 4000))]).play("Fired_tail", 0.012)
    space = p.track("Fired space", db=-8, into=a, fx=[echoes((62, -9, 2800), (127, -16, 2000), (203, -19, 1500)), reverb(-5, 42, 75, dry=-4, hp=130, lp=4000)])
    for t in p.tracks[1:4]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)

    p.handling(2, HANDLING, tone=[("bell", 260, 1.5, 2), ("bell", 1200, 1.6, 3), ("high", 5000, -7)])
    p.write()


fired()
hefts()
if "layers" not in sys.argv:
    project()

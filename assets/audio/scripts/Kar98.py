"""Kar98: one big, hard crack that tears on for longer than any other rifle's, a push behind it, and then
only the water: it rolls away for almost two seconds.

Nothing moves when it fires, so there is no metal in it at all, which also sets it apart from the rifles that
load themselves. The player works the bolt at 0.56 s and 0.76 s, over the tail. So the tail falls in
two steps: fast until 0.45 s, to make room for the bolt, and then slowly, low and even. The shot is at 0 s in the
project. Handling sounds go from 3 s on, a second apart: recordings of real
guns, cut and layered. ../SOURCES.md says where they are from.

    python3 assets/audio/scripts/Kar98.py           # layers and project
    python3 assets/audio/scripts/Kar98.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "Kar98"
FIRED = 1.9  # seconds


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def fired():
    # A long, fast bullet: a wider shock wave than the small rounds have, and hard noise right on it.
    crack = mix(0.15,
        (0, shock(0.40, 0.01), 1.0),
        (0, bands(0.15, 511, [(1700, 1, 1, 0.012), (3000, 1, 3, 0.011), (5400, 1, 4, 0.008), (10000, 1, 1, 0.005)], spike=1.2), 0.62),
        (0.0034, shock(0.38, 0.01), -0.5))  # back from the ground
    layer("Fired_crack", crack)

    # The crack goes on: air tearing behind the bullet, flattened until it is dense, and even in how it fades.
    tear = bands(0.4, 512, [(1300, 1, 0, 0.060), (2300, 1, 2, 0.052), (3900, 1, 1, 0.042), (7000, 1, -4, 0.028)], spike=1.0)
    layer("Fired_tear", drive(tear, 3) * fall(0.4, 0.075, 0.0004, 0.012))

    # Twice the AK47's powder behind a heavier bullet: the gas pushes for twice as long.
    # The seeds of this and the push are picked together: with others their lows cancel out after 20 ms.
    gas = bands(0.6, 610, [
        (105, 1.2, 0, 0.090, 0.0010), (190, 1.2, 3, 0.090, 0.0007), (350, 1.2, 5, 0.088, 0.0005),
        (680, 1.2, 4, 0.078, 0.0003), (1300, 1.2, 2, 0.060), (2600, 1.2, -1, 0.040), (5600, 1, -7, 0.024),
    ], spike=1.0)
    layer("Fired_blast", mix(0.6, (0, blast(0.7, 0.6), 0.35), (0, drive(gas, 3.5) * fall(0.6, 0.19, 0, 0.055), 1)))

    # The kick, through a full length of wood and into the shoulder. It swells behind the crack.
    push = bands(0.6, 740, [(85, 1.5, 0, 0.10), (140, 1.5, 2, 0.10), (230, 1.5, 1, 0.085), (370, 2, -3, 0.06)], spike=1.0)
    layer("Fired_push", drive(push, 2.5) * fall(0.6, 0.17, 0.012, 0.05))
    layer("Fired_thump", thump(0.4, 185, 66, 0.022, 0.060) * curve(0.4, (0, 1), (0.2, 1), (0.35, 0)))

    # Open water. What comes back from close by is gone before the bolt moves.
    near = bands(1.0, 525, [
        (120, 1, 0, 0.13, 0.016), (240, 1, 3, 0.13, 0.014), (480, 1, 3, 0.125, 0.012),
        (980, 1, 1, 0.11, 0.009), (2000, 1, -3, 0.09, 0.007), (4000, 1, -9, 0.065, 0.005),
    ])
    layer("Fired_near", near)
    # The rest comes from ever further away: no echoes, only the same wash, duller and duller.
    # This seed is the most even of seventy: with others the noise swells at 0.56 or 0.76 s, like a bolt.
    far = bands(FIRED, 565, [
        (130, 0.8, -1, 0.50, 0.03), (260, 0.8, 2, 0.48, 0.03), (520, 0.8, 2, 0.43, 0.03),
        (1050, 0.8, -2, 0.34, 0.02), (2200, 0.8, -9, 0.24, 0.02),
    ])
    layer("Fired_far", far * curve(FIRED, (0, 1), (1.5, 1), (FIRED, 0)))


# ------------------------------------------------------------------ handling
#
# No springs: the hand does all of it, so there is no slam, and each sound is two or three unhurried touches of smooth,
# heavy steel. They are heard alone over the tail of the shot, so their rhythm is the gun.


def hefts():
    """The knock underneath each sound, which the recordings don't have."""
    layer("BoltBack_heft", mix(0.2, (0, heft(0.12, 560, 170, 0.012), 1)))
    layer("BoltForward_heft", mix(0.26, (0, heft(0.14, 561, 150, 0.014), 1), (0.1, heft(0.12, 562, 190, 0.011), 0.8)))
    layer("ShellIn_heft", mix(0.15, (0.034, heft(0.06, 564, 260, 0.007), 1)))


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. M is a Mosin Nagant, T a Savage, W a Tikka and
# N a Mossberg and B an M1917, all with bolts like this one's. O is a pump shotgun. BoltBack is marked when the bolt is all
# the way back. It is also heard at the start of a reload, where the bolt stays open: so the push forward in it has to be
# quiet. ShellIn is one snap of brass, with everything else 10 dB below it, as it plays five times in a row.
HANDLING = {
    "BoltBack": (0.2, 1, [
        ("M_3", 0.7425, 0.08, 0, -2, 0.78),  # drawn all the way back
        ("W_9", 0.4335, 0.08, 0.0015, 0, 0.85),
        ("N_6", 1.1865, 0.07, 0.019, -5, 0.85),  # the case goes out
        ("M_5", 0.8525, 0.130, 0.062, -3.5, 0.95),  # and it is pushed forward again
    ]),
    "BoltForward": (0.26, 2, [
        ("M_5", 0.9835, 0.10, 0, -2, 0.8),  # home
        ("W_12", 2.5685, 0.10, 0.0015, 0, 0.85),
        ("T_6", 0.8675, 0.045, 0.062, -6, 0.85),  # and turned down
        ("T_6", 0.9115, 0.10, 0.1, 0, 0.82),
        ("N_9", 0.8035, 0.10, 0.1015, -2, 0.9),
    ]),
    "ShellIn": (0.15, -6.5, [
        ("M_18", 1.024, 0.032, 0, -7, 0.85),  # a round slides under the lips
        ("B_0", 14.346, 0.06, 0.034, -9, 0.78),  # and snaps in
        ("B_0", 12.097, 0.06, 0.0345, -12.5, 0.72),  # brass: this rings on for longer than the knock under it
        ("T_10", 0.6945, 0.07, 0.0355, -11, 0.85),
        ("O_7", 1.6435, 0.06, 0.035, -10.5, 0.95),
        ("M_1", 4.021, 0.05, 0.071, -8, 0.8),  # the one below it settles
    ]),
}


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 44), ("bell", 105, 1.3, 2), ("bell", 3000, 1.4, 3.5), gain=-1), comp(-16, 2.2, attack=5, release=70, makeup=3.5), shape(12), limit(-1, -4.5)])
    p.track("Fired crack", db=10.5, into=a, fx=[eq(("hp", 800), ("high", 4500, 4), gain=-3), shape(15)]).play("Fired_crack")
    p.track("Fired tear", db=-3, into=a, fx=[eq(("hp", 900))]).play("Fired_tear")
    p.track("Fired blast", db=-1.5, into=a, fx=[shape(20)]).play("Fired_blast")
    p.track("Fired push", db=-2, into=a, fx=[warm(30), eq(("lp", 600))]).play("Fired_push")
    p.track("Fired thump", db=-6, into=a, fx=[warm(40), eq(("lp", 350))]).play("Fired_thump")
    p.track("Fired near", db=-9, into=a, fx=[eq(("hp", 80), ("lp", 5500))]).play("Fired_near", 0.02)
    p.track("Fired far", db=-20, into=a, fx=[eq(("hp", 80), ("lp", 3000))]).play("Fired_far", 0.05)
    space = p.track("Fired space", db=-8, into=a, fx=[echoes((58, -5, 3200), (97, -8, 2400), (151, -12, 1800), (229, -17, 1400)), reverb(-3, 55, 60, dry=-4, hp=120, lp=4500)])
    for t in p.tracks[1:4]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)

    p.handling(3, HANDLING, tone=[("bell", 280, 1.4, 3), ("high", 6000, -6)])
    p.write()


fired()
hefts()
if "layers" not in sys.argv:
    project()

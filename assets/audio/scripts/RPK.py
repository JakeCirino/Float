"""RPK: the AK47's round and action in a heavier gun. A boom where the AK47 barks, and one solid
clunk of the bolt where the AK47 clatters twice.

It fires every 0.12 s and each shot cuts off the one before, so all that matters is in the first
0.12 s. The shot is at 0 s in the project. Handling sounds go from 2 s on, a second apart: recordings of
real guns, cut and layered. ../SOURCES.md says where they are from.

    python3 assets/audio/scripts/RPK.py           # layers and project
    python3 assets/audio/scripts/RPK.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "RPK"
FIRED = 1.2  # seconds


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def fired():
    # The same bullet as the AK47's, but the long barrel leaves less gas to burst out: a duller crack.
    crack = mix(0.12,
        (0, shock(0.42, 0.01), 1.0),
        (0, bands(0.12, 211, [(1900, 1, 1, 0.011), (3800, 1, 1, 0.009), (7600, 1, -3, 0.006)], spike=1.5), 0.34),
        (0, bands(0.12, 221, [(1700, 1, 0, 0.034), (3400, 1, -2, 0.026), (6800, 1, -7, 0.018)], spike=1.3), 0.08),
        (0.0021, shock(0.4, 0.01), -0.4))  # back from the ground
    layer("Fired_crack", crack)

    # The gas pushes for longer, and lower.
    gas = bands(0.3, 212, [
        (90, 1.2, 0, 0.046, 0.0015), (180, 1.2, 3, 0.046, 0.001), (350, 1.2, 4, 0.042, 0.0007),
        (700, 1.2, 1, 0.034, 0.0004), (1400, 1.2, -1, 0.027), (2800, 1.2, -4, 0.021), (6000, 1, -10, 0.014),
    ], spike=1.3)
    layer("Fired_blast", mix(0.3, (0, blast(1.0, 0.3), 4), (0, gas, 1)))

    # The AK47's throat in a bigger chest: lower, steadier, and not pushed as far.
    chest = bands(0.3, 213, [(210, 4, 0, 1), (335, 4, 2, 1), (520, 4, 1, 1), (810, 5, -3, 1)], spike=1.1)
    t = times(0.3)
    layer("Fired_chest", drive(chest * (1 + 0.3 * np.sin(2 * np.pi * 58 * t)), 2.5) * fall(0.3, 0.042, 0.001))

    # Gone before the next shot, or the burst would click.
    layer("Fired_thump", thump(0.3, 150, 56, 0.020, 0.040) * curve(0.3, (0, 1), (0.085, 1), (0.115, 0)))

    # A heavy carrier takes longer to get to the back, and lands as one dead clunk. Shutting is only a
    # small knock, just before the next shot.
    layer("Fired_action", mix(0.3,
        (0.005, hit(0.1, "sheet", 620, 214, 0.2), 0.25),
        (0.054, hit(0.15, "steel", 430, 215, 0.2, tau=0.45), 1.0),
        (0.0555, hit(0.15, "steel", 690, 216, 0.12, tau=0.45), 0.7),
        (0.061, hit(0.12, "sheet", 1050, 217, 0.12), 0.35),
        (0.098, hit(0.15, "steel", 610, 218, 0.15, tau=0.35), 0.4)))
    layer("Fired_weight", mix(0.3, (0.054, heft(0.1, 219, 170, 0.014), 1)))

    # 75 rounds in a tin drum, shaken by each shot.
    drum = metal(222, 300, 3800, 0.010, lean=-3)
    layer("Fired_drum", mix(0.3,
        (0.012, contact(0.1, 223, drum, 7, 0.010, 0.002), 0.7),
        (0.064, contact(0.1, 224, drum, 9, 0.010, 0.002), 1.0)))

    # The same open water and low walls, but there is more to come back.
    wash = bands(FIRED, 225, [
        (95, 1, 1, 0.25, 0.014), (200, 1, 3, 0.25, 0.012), (420, 1, 2, 0.21, 0.010),
        (880, 1, -1, 0.16, 0.007), (1900, 1, -7, 0.11, 0.005), (3900, 1, -15, 0.07, 0.004),
    ])
    layer("Fired_tail", wash * lumps(FIRED, 229, 14, 2.5))


# ------------------------------------------------------------------ handling
#
# The AK47's action, heard through a heavier gun: its own catches and bolt, slower, with bigger pieces around them.
# What the AK47 doesn't have is the drum: it comes out and goes in with a dull knock, and the rounds in it settle after.


def hefts():
    """The knock underneath each sound, which the recordings don't have: lower and longer than the AK47's."""
    layer("MagOut_heft", mix(0.36, (0, heft(0.1, 310, 150, 0.008), 0.35), (0.128, heft(0.16, 311, 115, 0.016), 1)))
    layer("MagIn_heft", mix(0.4, (0, heft(0.1, 330, 150, 0.010), 0.5), (0.078, heft(0.2, 331, 105, 0.019), 1)))
    layer("BoltBack_heft", heft(0.14, 348, 130, 0.014))
    layer("BoltForward_heft", heft(0.25, 367, 100, 0.021))


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. C is an AK-47, D an AR-15, K a
# pump shotgun (Model 12), N a Mossberg rifle and P a PPSh.
HANDLING = {
    "MagOut": (0.36, 2, [
        ("C_11", 0.2985, 0.12, 0, 0, 0.8),  # the AK47's catch
        ("N_11", 2.2305, 0.115, 0.014, -10, 0.72),  # drags, full of rounds, more and more
        ("D_3", 1.6205, 0.12, 0.127, 3, 0.68),  # the drum comes free
        ("D_5", 1.5765, 0.10, 0.1285, -2, 0.66),
        ("C_16", 3.4355, 0.10, 0.205, -11, 0.7),  # its rounds settle
    ]),
    "MagIn": (0.4, 2, [
        ("D_2", 5.0685, 0.06, 0, 8, 0.8),  # the front edge finds its hook
        ("P_6", 0.2785, 0.06, 0.012, 10, 0.85),
        ("C_10", 0.3065, 0.20, 0.077, 0, 0.8),  # the AK47's catch
        ("D_2", 8.0825, 0.15, 0.0785, 0, 0.66),
        ("C_15", 1.8645, 0.15, 0.135, -13, 0.75),  # its rounds settle
    ]),
    "BoltBack": (0.17, 2, [
        ("C_12", 1.0525, 0.10, 0, 0, 0.8),  # it hits the back
        ("P_8", 2.9665, 0.08, 0.001, -3, 0.66),
        ("C_0", 1.3765, 0.10, 0.004, -3, 0.72),
        ("C_13", 0.1780, 0.0470, 0.072, 2, 0.75),  # runs forward, up to the slam
        ("C_14", 1.4745, 0.0480, 0.068, 0, 0.72),
    ]),
    "BoltForward": (0.42, 4, [
        ("C_14", 1.5105, 0.25, 0, 0, 0.74),  # it slams shut
        ("P_8", 2.8195, 0.15, 0.001, -3, 0.62),
        ("K_1", 1.0695, 0.20, 0.004, -2, 0.66),
        ("D_3", 5.7365, 0.12, 0.068, -4, 0.75),  # the drum shakes
    ]),
}


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    # Less where the AK47 barks, around 1 kHz, and more body: this is what small speakers can tell apart.
    a = p.track("FIRED", fx=[eq(("hp", 38), ("bell", 230, 1, 1.5), ("bell", 1000, 1.2, -3.5), ("bell", 2500, 1.5, 2.5)), comp(-14, 2.5, attack=8, release=70, makeup=3), shape(20), limit(-1, -3)])
    p.track("Fired crack", db=3, into=a, fx=[eq(("hp", 550), ("high", 7000, 0))]).play("Fired_crack")
    p.track("Fired blast", db=0, into=a, fx=[shape(30)]).play("Fired_blast")
    p.track("Fired chest", db=-4.5, into=a, fx=[warm(40), eq(("hp", 130), ("bell", 420, 1, 2))]).play("Fired_chest")
    p.track("Fired thump", db=-6, into=a, fx=[warm(40), eq(("lp", 350))]).play("Fired_thump")
    p.track("Fired action", db=-8, into=a, fx=[eq(("hp", 300), ("bell", 1500, 1, 2))]).play("Fired_action")
    p.track("Fired weight", db=-11, into=a).play("Fired_weight")
    p.track("Fired drum", db=-9, into=a, fx=[eq(("hp", 250))]).play("Fired_drum")
    p.track("Fired tail", db=-10, into=a, fx=[eq(("hp", 60), ("lp", 4200))]).play("Fired_tail", 0.014)
    space = p.track("Fired space", db=-3, into=a, fx=[echoes((77, -5, 2800), (134, -7, 2000), (215, -8, 1500), (330, -11, 1000)), reverb(-3, 52, 65, dry=-3, hp=100, lp=4200)])
    for t in p.tracks[1:4]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)

    p.handling(2, HANDLING, tone=[("bell", 250, 1.5, 3), ("bell", 700, 1.2, 2), ("high", 6000, -4)])
    p.write()


fired()
hefts()
if "layers" not in sys.argv:
    project()

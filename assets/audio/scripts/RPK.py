"""RPK: the AK47's round and action in a heavier gun. A boom where the AK47 barks, and one solid
clunk of the bolt where the AK47 clatters twice.

It fires every 0.12 s and each shot cuts off the one before, so all that matters is in the first
0.12 s. The shot is at 0 s in the project. Handling sounds go from 2 s on, a second apart.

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
    p.write()


fired()
if "layers" not in sys.argv:
    project()

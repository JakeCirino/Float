"""Hit: a bullet smacking into a raft part. "Thwack", with a few splinters, dry, and over in a quarter of a second.

One sound for planks, drums, fridges and mattresses, so no part of it rings: every body it shakes is dead after a few ms, and lies
between wood and sheet steel. It is heard quietly (volume 0.25) and through gunfire, which is weakest from 30 ms after
each shot on, and above 2.5 kHz. So 40% of it is above 2 kHz, twice as much as in the AK47. In order:
    0 ms       the smack: one hard jump, and the skin of the part giving way
    0 to 30    the thwack: dense noise at 1 to 8 kHz, held for 15 ms. It is what the shooter hears
    0 and 11   the give: two dull contacts of what is behind the skin
    1 to 50    the knock at 200 to 400 Hz: the weight of what was hit, without a pitch
    2 to 150   splinters: hundreds of tiny breaks that thin out. None is big enough to tick when this plays 12 times a second

    python3 assets/audio/scripts/Hit.py           # layers and project
    python3 assets/audio/scripts/Hit.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "Hit"
LENGTH = 0.24  # seconds


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the layers


def smacking(body, seed):
    """Lead on something hard: one short jump of pressure, and a dozen tiny contacts right behind it."""
    skin = metal(body, 900, 7500, 0.0035, lean=-0.5)
    return drive(mix(0.08,
        (0, filt(blast(0.22, 0.02), ("hp", 300), ("lp", 7000)), 0.8),
        (0, contact(0.06, seed, skin, 12, 0.0018, 0.0006, dry=0.5), 1.0)), 2)


def thwacking(seed):
    """The hole being made. Dense, as single peaks would click, and held, as only length makes a quiet sound loud."""
    tear = bands(0.15, seed, [
        (1150, 1.2, -2, 1), (1700, 1.2, 1, 1), (2500, 1.2, 3, 1), (3600, 1.2, 3, 1), (5200, 1.2, 2, 1), (7600, 1.2, 0, 1)], spike=1.1)
    return drive(tear, 3) * fall(0.15, 0.014, 0.0002, 0.015)


def giving(body, seed):
    """What is behind the skin: hollow or solid, wood or sheet steel, nobody can tell, as it is dead after 15 ms. The second
    contact makes it a "thwack" and not a hiss."""
    shell = metal(body, 330, 2600, 0.006, lean=-1.5)
    return drive(mix(0.12,
        (0, contact(0.1, seed, shell, 8, 0.0025, 0.0014, dry=0.1), 1.0),
        (0.011, contact(0.1, seed + 1, shell, 8, 0.0035, 0.0016, dry=0.1), 0.8)), 3)


def knocking(seed):
    """The part takes the blow. Two widths of noise, so that it has weight but no note."""
    low = bands(0.15, seed, [(205, 1.5, 1, 1), (280, 1.5, 2, 1), (380, 1.5, 0, 1)], spike=0.9)
    return drive(low, 2) * fall(0.15, 0.014, 0.0012, 0.018)


def splintering(seed):
    """Fibres, flakes of paint and bits of plastic: small breaks, close together at first. Evenly sized, so none sticks out."""
    rate = 300 + 5000 * np.exp(-times(LENGTH) / 0.05)
    thinning = curve(LENGTH, (0, 0.3), (0.006, 1), (0.04, 0.8), (0.10, 0.25), (0.19, 0.04), (0.22, 0))
    return splinters(LENGTH, seed, rate, 1300, 8000, spread=0.3) * thinning


def layers():
    layer("smack", smacking(8101, 8102))
    layer("thwack", thwacking(8110))
    # Picked together, from 600 knocks: their weight is there at once and falls evenly. With others it swells at 25 ms.
    layer("give", giving(8310, 8400))
    layer("knock", knocking(8706))
    layer("splinters", splintering(8131))


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("HIT", fx=[eq(("hp", 120), ("lp", 12000)), shape(25), limit(-1, -6)])
    p.track("Smack", db=3, into=a, fx=[eq(("hp", 500))]).play("smack")
    p.track("Thwack", db=4.5, into=a, fx=[eq(("hp", 800))]).play("thwack", 0.0005)
    p.track("Give", db=-2.5, into=a, fx=[eq(("hp", 250))]).play("give", 0.0005)
    p.track("Knock", db=1, into=a, fx=[warm(40), eq(("lp", 900))]).play("knock", 0.0005)
    p.track("Splinters", db=-0.5, into=a, fx=[eq(("hp", 1200), ("lp", 9000))]).play("splinters", 0.002)
    p.region("Hit", 0, LENGTH)
    p.write()


if __name__ == "__main__":
    layers()
    if "layers" not in sys.argv:
        project()

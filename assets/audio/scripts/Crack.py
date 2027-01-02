"""Crack: a raft part breaking and coming loose. "CRA-ack, krrrk-CRACK, kk-krrt", then bits that knock about and drop into the water.

A gunshot is one blow that dies away evenly. This is the opposite: fourteen breaks at uneven moments, each dead at once, with
the part tearing in between, louder and louder until the next break. That is what stands out of a Minigun, which never swells
or pauses. 40% of it is above 2 kHz, twice as much as in the AK47 and the Minigun. Under the two big breaks is a crunch, as a
part is heavy, but no boom. Like the Hit it is neither wood nor metal: every body it shakes is dead after 10 ms. In order:
    0 ms          the first split, and 21 ms later the one that goes all the way through
    66 to 176     it rips along, faster and faster
    186 ms        the second big break. It comes loose, and rips again
    318, 352      the last fibres
    430 to 900    bits knock against the raft, fewer and softer
    560 to 1200   and drop into the water: three small splashes with their bubbles

    python3 assets/audio/scripts/Crack.py           # layers and project
    python3 assets/audio/scripts/Crack.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "Crack"
LENGTH = 1.2  # seconds

# When it breaks, how hard, and how low the piece is that breaks (1 is the biggest).
BREAKS = [
    (0.000, 0.80, 0.6), (0.0065, 0.35, 0.2), (0.021, 1.00, 1.0), (0.033, 0.45, 0.3), (0.052, 0.55, 0.5),
    (0.097, 0.30, 0.2), (0.131, 0.40, 0.3),
    (0.186, 0.95, 0.9), (0.199, 0.50, 0.4), (0.228, 0.38, 0.2),
    (0.318, 0.62, 0.5), (0.327, 0.25, 0.1), (0.352, 0.45, 0.3), (0.408, 0.22, 0.1),
]


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ breaking


def snapping(seed):
    """Each break: one jump, and the crackle of everything that gives within the next 10 ms. They share no body, so that they
    don't sound like one thing being hit again and again."""
    parts = []
    for k, (at, size, big) in enumerate(BREAKS):
        sec = 0.05
        body = metal(seed + k, 1100 - 600 * big, 7500, 0.004 + 0.003 * big, lean=-1)
        edge = filt(blast(0.12 + 0.2 * big, sec), ("hp", 350), ("lp", 9000))
        give = contact(sec, seed + 50 + k, body, 14, 0.0015 + 0.002 * big, 0.0007, dry=0.4)
        fibres = splinters(sec, seed + 100 + k, 9000 * fall(sec, 0.004 + 0.004 * big), 1200, 9000, spread=0.7)
        parts.append((at, drive(0.8 * edge + give + 0.8 * level(fibres), 2.5), size))
    return mix(LENGTH, *parts)


def crunching(seed):
    """The weight of the part under the big breaks: low, rough and short. Crushed, not struck: it stutters."""
    parts = []
    for k, (at, size, big) in enumerate(BREAKS):
        if big <= 0.5:  # the last ones are only fibres
            continue
        sec = 0.14
        low = bands(sec, seed + k, [(150, 1.3, 0, 1), (230, 1.3, 2, 1), (350, 1.3, 2, 1), (540, 1.3, 1, 1), (820, 1.3, -2, 1)], spike=1.1)
        stutter = 0.35 + 0.65 * level(np.abs(filt(noise(sec, seed + 20 + k), ("lp", 110), ("lp", 110))))
        parts.append((at, drive(low * stutter, 3) * fall(sec, 0.012 + 0.008 * big, 0.001, 0.008 + 0.014 * big), size * big**0.5))
    return mix(LENGTH, *parts)


def ripping(seed, sec, first, last):
    """It rips along its length, up to the next break: fibres that snap one by one, first `first` and at the end `last` seconds
    apart, never evenly, and louder and louder. No gun swells like this, and it's slow enough to hear as krrrk and not as hiss."""
    gen, parts, at = np.random.default_rng(seed), [], 0.0
    while at < sec - 0.004:
        along = at / sec
        # Wide and short: a thick fibre is lower. No two in a row are alike.
        f, tau = np.exp(gen.uniform(np.log(600), np.log(3200))), gen.uniform(0.0012, 0.0030)
        snap = filt(noise(0.02, [seed, len(parts)]) * fall(0.02, tau), ("bp", f, 0.6), ("hp", 350))
        parts.append((at, level(snap), (0.35 + 0.65 * along**1.5) * gen.uniform(0.6, 1)))
        at += first * (last / first) ** along * gen.uniform(0.55, 1.45)
    swell = curve(sec, (0, 0.3), (sec * 0.5, 0.5), (sec - 0.008, 1), (sec, 0))
    fine = splinters(sec, seed + 1, curve(sec, (0, 500), (sec, 2600)), 1600, 9000, longest=0.0025, spread=0.9) * swell
    return drive(level(mix(sec, *parts)) + 0.6 * level(fine), 2)


def tearing(seed):
    """It holds its breath for 10 ms before each break, which makes the break jump out."""
    return mix(LENGTH, (0.066, ripping(seed, 0.110, 0.015, 0.0045), 1.0), (0.238, ripping(seed + 10, 0.070, 0.012, 0.0045), 0.8),
        (0.366, ripping(seed + 20, 0.05, 0.007, 0.016) * fall(0.05, 0.03), 0.35))


# ------------------------------------------------------------------ bits


def knocking_about(seed):
    """What is left falls on the raft: dull, dry, no two alike, and never evenly spaced."""
    gen, parts = np.random.default_rng(seed), []
    for k, (at, size) in enumerate([
        (0.431, 0.7), (0.447, 0.4), (0.502, 1.0), (0.517, 0.45), (0.588, 0.35),
        (0.631, 0.6), (0.643, 0.3), (0.735, 0.32), (0.768, 0.2), (0.872, 0.14)]):
        low = gen.uniform(260, 600)
        body = metal(seed + k, low, low * 11, gen.uniform(0.004, 0.007), lean=-2.2)
        bit = contact(0.08, seed + 30 + k, body, 5, 0.003, 0.0013, dry=0.15)
        parts.append((at, level(bit + 0.5 * heft(0.08, seed + 60 + k, low * 0.7, 0.008)), size))
    return mix(LENGTH, *parts)


def splash(seed, sec=0.35, size=1.0):
    """Something small drops into water: a slap, droplets, and the bubbles it took along. Each bubble is a tiny rising note,
    so there are many, all different, and none is louder than the noise."""
    gen, t = np.random.default_rng(seed), times(sec)
    slap = bands(sec, seed, [(420, 1, 0, 0.018, 0.002), (900, 1, 1, 0.022, 0.002),
        (1900, 1, 0, 0.030, 0.003), (3800, 1, -3, 0.040, 0.005)], spike=1.3)
    drops = splinters(sec, seed + 1, 1500 * fall(sec, 0.06, 0.02) * (times(sec) < 0.18), 1800, 7000, longest=0.004, spread=0.8)
    bubbles = np.zeros(len(t))
    for _ in range(34):
        at, f, tau = gen.uniform(0.012, 0.13), np.exp(gen.uniform(np.log(380), np.log(1900))) / size**0.5, gen.uniform(0.006, 0.016)
        since = np.maximum(t - at, 0)
        note = np.sin(2 * np.pi * f * (since + 4 * since**2)) * np.exp(-since / tau) * np.minimum(since / 0.002, 1)
        bubbles += note * gen.uniform(0.4, 1) * np.exp(-at / 0.05)
    return level(level(slap) + 0.5 * level(drops) + 0.45 * level(bubbles))


def dropping(seed):
    return mix(LENGTH, (0.565, splash(seed, size=1.3), 1.0), (0.702, splash(seed + 10, size=0.7), 0.5), (0.894, splash(seed + 20, size=1.0), 0.6))


def layers():
    layer("snaps", snapping(9100))
    layer("crunch", crunching(9300))
    layer("tear", tearing(9400))
    layer("bits", knocking_about(9500))
    layer("water", dropping(9600))


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("CRACK", fx=[eq(("hp", 70)), shape(15), limit(-1, -5)])
    p.track("Snaps", db=3, into=a, fx=[eq(("hp", 400), ("bell", 3200, 1.6, 2))]).play("snaps")
    p.track("Crunch", db=3.5, into=a, fx=[warm(40), eq(("lp", 1800))]).play("crunch")
    p.track("Tear", db=-4.5, into=a, fx=[eq(("hp", 350), ("bell", 1800, 1.5, 2))]).play("tear")
    p.track("Bits", db=-4.5, into=a, fx=[eq(("hp", 150), ("lp", 6000))]).play("bits")
    p.track("Water", db=-7, into=a, fx=[eq(("hp", 250), ("lp", 9000))]).play("water")
    p.region("Crack", 0, LENGTH)
    p.write()


if __name__ == "__main__":
    layers()
    if "layers" not in sys.argv:
        project()

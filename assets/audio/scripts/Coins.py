"""Coins: money landing in the counter. A small handful of coins drops into the others: "chi-chink-k", and they settle.

Heard dozens of times a round over gunfire, so it is built to please and never to ring. A real coin has a dozen pitches that
fit no scale, each split in two that beat against each other, as no coin is perfectly round. Every clink here is six coins
touching at once, other ones each time, so there are about 50 pitches in it and none sticks out. They are damped by the
coins around them: a clink is 15 dB down after 30 ms, and gone within 150. In order:
    0, 24, 53 ms  three clinks, the second the hardest. All are about equally bright, so they don't make a little tune
    0 to 90       the body: a soft, low knock under each, of the heap and the hand that it lands in. It makes it warm
    90 to 250     settling: five tiny touches, closer and closer together, as when a coin comes to rest

It is played at 0.94 to 1.06 speed, at volume 0.5, without the filter that the old recording needed.

    python3 assets/audio/scripts/Coins.py           # layers and project
    python3 assets/audio/scripts/Coins.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "Coins"
LENGTH = 0.34  # seconds

# How a free, round plate rings: its pitches above the lowest one.
PLATE = [1, 1.73, 2.33, 3.91, 4.11, 6.30]

# When each clink comes, and the lowest pitch of each of the coins that touch.
CLINKS = [
    (0.000, [1780, 2130, 2480, 2890, 3380, 4630]),
    (0.024, [1910, 2290, 2660, 3120, 3590, 5350]),
    (0.053, [1690, 2020, 2390, 2780, 3270, 4290]),
]
# The last touches: when, how hard, and their coins.
TOUCHES = [
    (0.096, 1.00, [1850, 2310, 2700, 3130, 4480]), (0.134, 0.75, [1740, 2040, 2420, 2790, 3890]),
    (0.163, 0.55, [1980, 2420, 2840, 3370, 4740]), (0.184, 0.42, [1810, 2200, 2590, 2950, 4130]),
    (0.199, 0.30, [1900, 2350, 2760, 3240, 4560]),
]
# Picked from 300 of each, and 150 for the touches: those where the strongest single pitch is the weakest.
SEEDS = [7101, 8193, 9117]
TOUCH_SEEDS = [10033, 11087, 12099, 13125, 14132]


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the layers


def coins(seed, lowest, sec, tau=0.040, held=0.65, lean=-2.5):
    """Coins that hit each other, each with its own pitches from `lowest` on. `held` is how much is stopped at once by the
    coins around it, and `tau` how long the rest rings. `lean` is how much quieter high pitches are, in dB per octave.
    They are about equally loud and stop together: if the lowest rang longest, as in a coin that hangs free, it would be
    left alone after 30 ms, and that is a little bell."""
    gen, t = np.random.default_rng(seed), times(sec)
    total = np.zeros(len(t))
    for k, low in enumerate(lowest):
        at = gen.uniform(0, 0.0025) if k else 0  # they never all touch at the same moment
        since = np.maximum(t - at, 0)
        for ratio in PLATE:
            f = low * ratio * (1 + 0.03 * gen.standard_normal())
            if f > 12000:
                continue
            gain = db(lean * np.log2(f / 2500) + gen.standard_normal())
            slow = tau * (2500 / f) ** 0.2 * gen.uniform(0.9, 1.1)
            # Two pitches, 12 to 45 Hz apart.
            for hz in (f, f + gen.uniform(12, 45)):
                wave = np.sin(2 * np.pi * hz * since + gen.uniform(0, 2 * np.pi))
                total += gain * wave * (held * np.exp(-since / (slow * 0.22)) + (1 - held) * np.exp(-since / slow)) * (t >= at)
    return total * np.minimum(t / 0.0004, 1)


def touching(seed, sec=0.03):
    """The moment of contact: a speck of noise, rounded off so that it isn't a click."""
    speck = filt(noise(sec, seed), ("hp", 1500), ("lp", 7500), ("lp", 9000))
    return level(speck * fall(sec, 0.0016, 0.0005))


def clinking(seed, lowest):
    sec = 0.24
    return mix(sec, (0, level(coins(seed, lowest, sec)), 1), (0, touching(seed + 1), 0.45), (0.0032, touching(seed + 2), 0.2))


def landing(seed):
    """What the coins fall into: other coins, in a hand. Low and soft, and too broad to have a pitch."""
    parts = []
    for k, ((at, _), size) in enumerate(zip(CLINKS, (0.8, 1.0, 0.75))):
        sec = 0.12
        low = bands(sec, seed + k, [(340, 1.3, 0, 1), (480, 1.3, 1, 1), (680, 1.3, 1, 1), (930, 1.3, -2, 1)], spike=0.9)
        parts.append((at, drive(low, 1.5) * fall(sec, 0.016, 0.0015, 0.006), size))
    return mix(LENGTH, *parts)


def settling(seed):
    parts = []
    for k, (at, size, lowest) in enumerate(TOUCHES):
        sec = 0.11
        bit = mix(sec, (0, level(coins(TOUCH_SEEDS[k], lowest, sec, tau=0.022, held=0.8, lean=-3)), 1), (0, touching(seed + k), 0.3))
        parts.append((at, bit, size))
    return mix(LENGTH, *parts)


def layers():
    for k, (_, lowest) in enumerate(CLINKS, 1):
        layer(f"clink{k}", clinking(SEEDS[k - 1], lowest))
    layer("landing", landing(7500))
    layer("settling", settling(7650))


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("COINS", fx=[eq(("hp", 180), ("bell", 3500, 1.2, -3), ("lp", 13000)), warm(15), limit(-1, -2)])
    for k, ((at, _), gain) in enumerate(zip(CLINKS, (-2, 0, -2.5)), 1):
        p.track(f"Clink {k}", db=gain, into=a, fx=[eq(("hp", 1200))]).play(f"clink{k}", at)
    p.track("Landing", db=-5, into=a, fx=[eq(("hp", 250), ("lp", 1400))]).play("landing")
    p.track("Settling", db=-13, into=a, fx=[eq(("hp", 1000), ("lp", 9000))]).play("settling")
    p.region("Coins", 0, LENGTH)
    p.write()


if __name__ == "__main__":
    layers()
    if "layers" not in sys.argv:
        project()

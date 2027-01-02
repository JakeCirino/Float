"""LagoonRush: the sea bursting in through the cracks of a ship's hull, and falling on sand and water. A loop of 7.3 s.

Plain noise sounds like a radio because all of its pitches are equally steady. In falling water every stretch of pitch comes
and goes on its own, and most of it isn't noise but bubbles: thousands of short notes that rise a little as they die. So
each band here wanders by itself, and the bubbles are really there, 1,100 a second. From low to high:
    body      60 to 300 Hz. The weight of the sheet, and what makes it big. It heaves about once a second
    falls     lumps of water that land, 9 a second, never evenly. Dull, and all about equally heavy
    gurgles   big bubbles that are dragged under, in bunches
    steel     the edges of the crack, shaken by what comes through. Barely there, but it isn't a river
    rush      300 to 3,000 Hz, the roar itself, torn and uneven
    bubbles   250 to 5,000 Hz
    spray     above 3 kHz: a flutter of droplets, not a hiss

It repeats without a seam: everything that wanders is back where it began after 7.3 s, while the noise and the bubbles aren't,
so `pack.py LagoonRush LagoonRush:loop` can blend 50 ms of the end into the start at equal loudness. The effects in REAPER get a second
of run-up before the region. Nothing in it is over 3 dB louder than the rest, so nothing gives away that it repeats.

The same file is played quietly for the thin leaks, before the flood: ears hear less of the lows there, which thins it out.

    python3 assets/audio/scripts/LagoonRush.py           # layers and project
    python3 assets/audio/scripts/LagoonRush.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "LagoonRush"
LENGTH = 7.3  # seconds until it repeats
LEAD = 1.0  # run-up for the compressor and limiter
BLEND = 0.05  # what pack.py blends
WHOLE = LEAD + LENGTH + BLEND + 0.1


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ what comes back around


def wander(seed, rate, depth, late=0.0):
    """A level around 1 that changes `rate` times a second, by about `depth` dB, and repeats with the loop."""
    count = max(round(LENGTH * rate), 3)
    steps = np.random.default_rng(seed).standard_normal(count)
    steps = (steps - steps.mean()) / steps.std()
    at = ((times(WHOLE) - LEAD - late) / LENGTH % 1) * count
    i = at.astype(int)
    along = (1 - np.cos(np.pi * (at - i))) / 2
    return db(depth * (steps[i % count] * (1 - along) + steps[(i + 1) % count] * along))


def surge(late, depth=1.3):
    """The sea pushes, not evenly: the same surges go through every layer, first the lows and `late` seconds later the spray."""
    return wander(8000, 1.5, depth, late)


def water(seed, table, spike=1.2):
    """Noise in bands that come and go by themselves. `table` has (Hz, Q, dB, changes a second, dB of each change)."""
    total = np.zeros(len(times(WHOLE)))
    for i, (f, q, gain, rate, depth) in enumerate(table):
        x = filt(noise(WHOLE, [seed, i], spike), ("bp", f, q), ("bp", f, q * 0.7))
        x /= np.sqrt((x**2).mean())
        total += x * db(gain) * wander([seed, i, 1], rate, depth) * wander([seed, i, 2], 1.1, 1.0)
    return total


# ------------------------------------------------------------------ the layers


def bubbles(seed, rate, low, high, longer=1.0, lean=0.5, rise=0.10, uneven=0.45):
    """`rate` bubbles a second, a number or an envelope. How long each one rings follows from its size, as in real water."""
    gen = np.random.default_rng(seed)
    out = np.zeros(len(times(WHOLE)) + SR // 2)
    for i in np.flatnonzero(gen.random(len(times(WHOLE))) < np.broadcast_to(rate, len(times(WHOLE))) / SR):
        f = low * (high / low) ** gen.random()
        r = 3.26 / f  # its radius in meters
        tau = longer / (0.13 / r + 0.0072 * r**-1.5)
        t = np.arange(int(min(5 * tau, 0.4) * SR)) / SR
        note = np.sin(2 * np.pi * f * (t + rise / tau * t**2 / 2)) * np.exp(-t / tau) * np.minimum(t / (0.7 / f), 1)
        out[i : i + len(t)] += note * (low / f) ** lean * np.exp(uneven * gen.standard_normal()) * gen.choice([-1, 1])
    return out[: len(times(WHOLE))]


def body(seed):
    low = water(seed, [(66, 1.6, -1, 3, 2.0), (98, 1.6, 1, 4, 2.2), (142, 1.6, 1, 5, 2.4), (205, 1.6, 0, 6, 2.4), (295, 1.6, -1, 7, 2.4)], 1.1)
    return drive(low * surge(0), 1.6)


def falls(seed):
    """Each lump of water lands over some 15 ms, as it isn't solid."""
    gen, out = np.random.default_rng(seed), np.zeros(len(times(WHOLE)))
    at, k = 0.0, 0
    while at < LENGTH - 0.05:
        sec, f, size = 0.3, np.exp(gen.uniform(np.log(75), np.log(190))), gen.uniform(0.7, 1.15)
        for turn in (-1, 0, 1):  # also in the run-up and after the end, as heavy, but not the same noise
            k += 1
            lump = bands(sec, seed + k, [(f, 1.1, 0, 0.045, 0.014), (f * 2.1, 1.0, -2, 0.035, 0.010), (f * 4.6, 0.9, -6, 0.028, 0.007)], 1.1)
            i = int((LEAD + at + turn * LENGTH) * SR)
            if 0 <= i < len(out):
                out[i : i + len(lump)] += level(lump)[: len(out) - i] * size
        at += 0.045 + gen.exponential(0.066)
    return out


def gurgles(seed):
    bunches = np.clip(wander([seed, 1], 3.5, 7), 0.1, 2.5)
    return bubbles(seed, 30 * bunches, 110, 560, longer=0.6, lean=0.3, rise=0.14)


def rush(seed):
    mid = water(seed, [(400, 1.5, -3, 7, 2.4), (590, 1.5, -2, 9, 2.6), (860, 1.5, 0, 11, 2.6), (1260, 1.5, 0, 13, 2.6),
        (1850, 1.5, 0, 15, 2.6), (2700, 1.5, -1, 17, 2.6)], 1.3)
    return drive(mid * surge(0.06), 1.3)


def spray(seed):
    high = water(seed, [(3900, 1.3, 0, 22, 3.0), (5600, 1.3, -1, 27, 3.0), (8000, 1.3, -3, 33, 3.0), (11500, 1.3, -7, 40, 3.0)], 1.6)
    drops = splinters(WHOLE, seed + 1, 1500 * wander([seed, 8], 6, 2), 2500, 10000, longest=0.004, spread=0.8)
    return (high / high.std() + 0.9 * drops / drops.std()) * surge(0.14, 1.7)


def steel(seed):
    """What the torn plates do with the water that shakes them: too many pitches to hear one."""
    shaken = filt(noise(WHOLE, seed, 1.6), ("hp", 200), ("lp", 1200)) * wander([seed, 1], 9, 3)
    return convolve(shaken, metal(seed + 1, 170, 1900, 0.030, count=150, lean=-2.5, sec=0.25))


def layers():
    layer("body", body(8100))
    layer("falls", falls(8200))
    layer("gurgles", gurgles(8300))
    layer("steel", steel(8400))
    layer("rush", rush(8500))
    layer("bubbles", bubbles(8600, 1100 * wander([8600, 1], 5, 2.5) * surge(0.09), 260, 5000, longer=0.7, lean=0.1, uneven=0.65))
    layer("spray", spray(8700))


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("RUSH", fx=[eq(("hp", 38)), comp(-12, 1.5, 20, 250), warm(25), limit(-1, -3)])
    p.track("Body", db=-2, into=a, fx=[eq(("lp", 420))]).play("body")
    p.track("Falls", db=-2, into=a, fx=[eq(("hp", 50), ("lp", 1400))]).play("falls")
    p.track("Gurgles", db=-4, into=a, fx=[eq(("hp", 80), ("lp", 900))]).play("gurgles")
    p.track("Steel", db=-9, into=a, fx=[eq(("hp", 180))]).play("steel")
    p.track("Rush", db=-1, into=a, fx=[eq(("hp", 260))]).play("rush")
    p.track("Bubbles", db=3, into=a, fx=[eq(("hp", 250))]).play("bubbles")
    p.track("Spray", db=6, into=a, fx=[eq(("hp", 2500), ("lp", 13000))]).play("spray")
    p.region(NAME, LEAD, LEAD + LENGTH + BLEND)
    p.write()


if __name__ == "__main__":
    layers()
    if "layers" not in sys.argv:
        project()

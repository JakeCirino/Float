"""Tick: the counter going up by a dollar. A fingernail on a coin: tiny, soft and dry, and over in 45 ms.

What it has to survive is being repeated. The Minigun pays every 0.05 s, so this can come 20 times a second, which is where
ticks melt into a purr, or into a cricket. A cricket is one high pitch with hard edges, and a clock is one hard click. So most
of this is at 400 to 2,500 Hz, it takes 2 ms to rise, nothing rings, and its low end lasts almost until the next one. It is
shorter than the gap, so that starting it again cuts nothing off. In order:
    0 ms      the nail touches: a soft speck of noise, with a little of the coin in it: 40 pitches, all dead after 10 ms
    8 ms      it lets go again, half as loud. Two touches sound like a small thing that moves, one like a click
    0 to 40   the pad of the finger: a soft, low tap under both, which is what purrs

    python3 assets/audio/scripts/Tick.py           # layers and project
    python3 assets/audio/scripts/Tick.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "Tick"
LENGTH = 0.045  # seconds


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the layers


def soft(sec, tau, rise):
    """Rises and falls without an edge anywhere: an edge is what makes a click."""
    t = times(sec)
    return np.sin(np.minimum(t / rise, 1) * np.pi / 2) ** 2 * np.exp(-np.maximum(t - rise, 0) / tau)


def nail(seed, tau=0.0035, rise=0.002):
    """A speck of noise, and the coin under it: too many pitches and too short to hear one."""
    sec = 0.035
    speck = filt(noise(sec, seed, 0.8), ("bp", 1500, 0.5), ("lp", 4000))
    coin = metal(seed + 1, 1100, 4500, 0.005, count=40, lean=-3, sec=sec)
    return level(level(speck * soft(sec, tau, rise)) + 0.6 * level(coin * soft(sec, 0.02, rise)))


def finger(seed):
    """Low and round."""
    low = bands(LENGTH, seed, [(430, 1.3, 0, 1), (600, 1.3, 1, 1), (850, 1.3, 0, 1)], spike=0.7)
    return low * soft(LENGTH, 0.014, 0.003)


def layers():
    layer("touch", nail(6001))
    layer("release", nail(6011, 0.0045, 0.0025))
    layer("finger", finger(6021))


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("TICK", fx=[eq(("hp", 250), ("bell", 3200, 1.3, -5), ("lp", 5500)), limit(-1, 0)])
    p.track("Touch", db=0, into=a, fx=[eq(("hp", 700))]).play("touch")
    p.track("Release", db=-6, into=a, fx=[eq(("hp", 600), ("lp", 3500))]).play("release", 0.008)
    p.track("Finger", db=-3, into=a, fx=[eq(("lp", 1100))]).play("finger")
    p.region("Tick", 0, LENGTH)
    p.write()


if __name__ == "__main__":
    layers()
    if "layers" not in sys.argv:
        project()

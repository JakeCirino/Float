"""Minigun: twenty short, hard hits a second that run together into one tearing roar.

Each shot cuts off the one before after 0.05 s, so a long burst is just the first 0.05 s of this file, over and over.
That makes it periodic: anything even in there turns into a 20 Hz buzz, and any low note that sticks out into a hum. So:
- The hit is over within 0.035 s. Its low notes last one or two cycles.
- Under it runs a bed of noise that repeats every 0.05 s on purpose: it goes on without a seam when the shot
  starts over, and has the same strength at every multiple of 20 Hz. This is the roar between shots.
- Different pitches are at their loudest at different moments, so that they flutter without all pausing at once.
After the last shot the bed drops away, and a short tail rolls off.

The motor is a sound of its own, so nothing here whirrs, and there is less at 300 to 1,200 Hz to leave it room.
The shot is at 0 s in the project. Handling sounds and the motor go from 2 s on, a second apart.

    python3 assets/audio/scripts/Minigun.py           # layers and project
    python3 assets/audio/scripts/Minigun.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "Minigun"
GAP = 0.05  # seconds between shots
FIRED = 0.6  # seconds


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


def steady(sec, seed, *shape):
    """Noise that repeats every GAP without a seam, equally strong at each multiple of 1 / GAP Hz before the
    filters in `shape`, and 3 dB less per octave, as noise sounds even that way."""
    n = round(GAP * SR)
    k = np.arange(n // 2 + 1)
    turns = np.random.default_rng(seed).random(len(k)) * 2 * np.pi
    once = np.fft.irfft(np.exp(1j * turns) / np.sqrt(np.maximum(k, 1)) * (k > 0), n)
    # Filtered after a few rounds, so that the filters have settled.
    long = filt(np.tile(once, 8 + int(sec / GAP) + 1), *shape)[8 * n :]
    return long[: round(sec * SR)] / np.sqrt((long**2).mean())


# ------------------------------------------------------------------ the shot
#
# Noise is never even over so short a time: one pitch sticks out, and 20 times a second that is heard as a note. So these
# seeds were searched for together, through a copy of the mix. Of some 25,000 sets, this one is the most even in pitch
# and in how it falls: in a burst no pitch is more than about 5 dB above those around it, and there is no second bump.
# After a change to a layer or to FIRED, check that again. The FFT of the first 2,400 samples has exactly the pitches of a burst.


def blasting(seed=6117):
    """Dense and driven, held for 18 ms, and then gone."""
    gas = bands(0.1, seed, [
        (130, 1.2, 1, 1), (230, 1.2, 3, 1), (420, 1.2, -1, 1), (800, 1.2, -2, 1), (1500, 1.2, 2, 1), (2600, 1.2, -5, 1),
    ], spike=1.1)
    return mix(0.1, (0, blast(0.9, 0.1), 1.0), (0, drive(gas, 3) * fall(0.1, 0.007, 0.0004, 0.018), 1))


def pushing(seed=6539):
    """Gas from the barrel, low and round, at its strongest between two hits."""
    push = bands(0.1, seed, [(130, 1.5, 1, 1), (210, 1.5, 2, 1), (330, 1.5, -1, 1)])
    return drive(push, 2) * curve(0.1, (0, 0), (0.008, 0.3), (0.016, 1), (0.026, 0.7), (0.040, 0.2), (0.055, 0))


def thumping():
    """A cycle and a half of weight."""
    return thump(0.06, 210, 105, 0.007, 0.012) * curve(0.06, (0, 1), (0.016, 1), (0.032, 0))


def roaring(seed=6772):
    """The bed, until the last shot is over."""
    bed = steady(0.2, seed, ("hp", 140), ("bell", 650, 1, -5), ("lp", 2800))
    return bed * curve(0.2, (0, 1), (0.048, 1), (0.060, 0.55), (0.076, 0.15), (0.11, 0.03), (0.15, 0))


def cracking(seed=7194):
    """A dull snap, not a tick: it comes 20 times a second. A wide shock wave, and little above 4 kHz."""
    return mix(0.06,
        (0, shock(0.40, 0.01), 0.8),
        (0, bands(0.06, seed, [(1500, 1, 2, 0.006), (2400, 1, 0, 0.005), (4200, 1, -5, 0.003)], spike=1.2), 0.5),
        (0.0019, shock(0.36, 0.01), -0.4))


def tearing(seed=7424):
    """Torn cloth is a dense row of uneven grains. It comes up as the blast lets go."""
    rip = bands(0.1, seed, [(1250, 1.5, 0, 1), (1800, 1.5, 2, 1), (2500, 1.5, -2, 1)], spike=1.7)
    return drive(rip, 2) * curve(0.1, (0, 0.3), (0.004, 0.6), (0.010, 1), (0.022, 0.9), (0.036, 0.35), (0.055, 0))


def fired():
    layer("Fired_crack", cracking())
    layer("Fired_blast", blasting())
    layer("Fired_thump", thumping())
    layer("Fired_rip", tearing())
    layer("Fired_push", pushing())
    layer("Fired_bed", roaring())

    wash = bands(FIRED, 6061, [
        (130, 1, -1, 0.10, 0.05), (260, 1, 2, 0.10, 0.05), (520, 1, 1, 0.095, 0.04),
        (1000, 1, 0, 0.085, 0.04), (2000, 1, -5, 0.065, 0.03), (4000, 1, -13, 0.04, 0.03),
    ])
    layer("Fired_tail", wash * lumps(FIRED, 6062, 16, 1.0))


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 80), ("low", 200, -1.5), ("bell", 620, 1.5, -3.5), ("bell", 3600, 1.2, -5), ("high", 6000, -3)), comp(-14, 2, attack=6, release=30, makeup=3), shape(38), limit(-1, -9)])
    p.track("Fired crack", db=3, into=a, fx=[eq(("hp", 500), ("lp", 7500))]).play("Fired_crack")
    p.track("Fired blast", db=1, into=a, fx=[shape(20)]).play("Fired_blast")
    p.track("Fired thump", db=-3, into=a, fx=[warm(40), eq(("lp", 500))]).play("Fired_thump")
    p.track("Fired rip", db=-2.5, into=a, fx=[eq(("hp", 900), ("lp", 5000))]).play("Fired_rip")
    p.track("Fired push", db=-5, into=a, fx=[warm(30), eq(("hp", 90), ("lp", 700))]).play("Fired_push")
    p.track("Fired bed", db=-5.5, into=a).play("Fired_bed")
    p.track("Fired tail", db=-22, into=a, fx=[eq(("hp", 90), ("lp", 4500))]).play("Fired_tail", 0.03)
    space = p.track("Fired space", db=-17, into=a, fx=[echoes((71, -12, 2600), (118, -15, 2000), (193, -20, 1500)), reverb(-5, 45, 75, dry=-4, hp=150, lp=4000)])
    for t in p.tracks[1:3]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)
    p.write()


if __name__ == "__main__":
    fired()
    if "layers" not in sys.argv:
        project()

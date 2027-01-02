"""Minigun: twenty short, hard hits a second that run together into one tearing roar.

Each shot cuts off the one before after 0.05 s, so a long burst is just the first 0.05 s of this file, over and over.
That makes it periodic: anything even in there turns into a 20 Hz buzz, and any low note that sticks out into a hum. So:
- The hit is over within 0.035 s. Its low notes last one or two cycles.
- Under it runs a bed of noise that repeats every 0.05 s on purpose: it goes on without a seam when the shot
  starts over, and has the same strength at every multiple of 20 Hz. This is the roar between shots.
- Different pitches are at their loudest at different moments, so that they flutter without all pausing at once.
After the last shot the bed drops away, and a short tail rolls off.

The motor is a sound of its own, so nothing here whirrs, and there is less at 300 to 1,200 Hz to leave it room.

The shot is at 0 s in the project. Handling sounds go from 2 s on, a second apart: recordings of real guns, cut and layered.
../SOURCES.md says where they are from. The motor is at 7 s, and is synthesized, as no recording has one.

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


# ------------------------------------------------------------------ handling
#
# The heaviest of all guns, so the Barrett50's size: a big box that hangs on a bracket, and a ring of six barrels. In the
# clip a hand turns those faster and faster for 0.3 s, and then they run on until 0.9 s. Each time the next one comes
# around there is a clunk, and two small teeth in between, at the times their angle says: that is what makes it turn.


def hefts():
    """The blow underneath each sound, which the recordings don't have."""
    layer("MagOut_heft", mix(0.5, (0, heft(0.12, 6110, 135, 0.012), 0.45), (0.175, heft(0.25, 6111, 105, 0.024), 1)))
    layer("MagIn_heft", mix(0.42, (0, heft(0.3, 6112, 92, 0.028), 1), (0.056, heft(0.12, 6113, 130, 0.013), 0.5)))
    layer("BarrelsTurned_heft", mix(1.15,
        (0, heft(0.12, 6114, 140, 0.012), 0.4), (CLUNKS[0], heft(0.2, 6115, 110, 0.020), 0.8),
        (CLUNKS[1], heft(0.2, 6116, 115, 0.018), 0.5), (CLUNKS[2], heft(0.2, 6117, 110, 0.018), 0.4),
        (CLUNKS[3], heft(0.25, 6118, 92, 0.027), 1.0)))


CLUNKS = (0.232, 0.345, 0.507, 0.9)  # every 60 degrees
TEETH = (0.134, 0.190, 0.268, 0.300, 0.393, 0.447, 0.579, 0.673)  # every 20 in between
CLICKS = [(0.3735, -4.6), (0.4175, -5.1), (0.4625, -5.3), (0.5105, -7.1), (0.5595, -7.9), (0.6135, -8.7)]  # of a revolver


def teeth(gain, speed):
    """The cylinder of a revolver as it spins, click by click, at the pace of these barrels."""
    return [("V_19", CLICKS[i % 6][0], 0.05, at, round(gain - CLICKS[i % 6][1] - 1.2 * (i % 3), 1), speed * (1 + 0.04 * (i % 4))) for i, at in enumerate(TEETH)]


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. C is an AK-47, D an AR-15, K and O are
# pump shotguns, N is a Mossberg rifle, P a PPSh, T a Savage, V a revolver and W a Tikka.
HANDLING = {
    "MagOut": (0.5, 6, [
        ("P_8", 2.9665, 0.09, 0, -2, 0.56),  # the bracket lets go
        ("N_11", 2.2305, 0.158, 0.014, -8, 0.56),  # the box slides off, more and more
        ("D_3", 1.6205, 0.13, 0.175, 4, 0.54),  # and comes free
        ("W_9", 0.4335, 0.10, 0.177, -3, 0.54),
        ("C_16", 3.4355, 0.12, 0.270, -11, 0.6),  # full of rounds
        *belt(0.25, 0.22, 7, -18, 6120, 0.68),
    ]),
    "MagIn": (0.42, 7, [
        ("D_18", 3.5060, 0.14, 0, 3, 0.52),  # slammed on
        ("K_1", 1.0695, 0.15, 0.0015, -2, 0.54),
        ("W_10", 0.4915, 0.15, 0.004, 0, 0.54),
        ("P_6", 2.5475, 0.14, 0.056, -3, 0.58),  # the bracket takes it
        ("C_15", 1.8645, 0.14, 0.140, -11, 0.62),  # the rounds in it settle
        *belt(0.16, 0.22, 7, -18, 6121, 0.68),
    ]),
    "BarrelsTurned": (1.15, 5, [
        ("T_9", 0.7755, 0.10, 0, -6, 0.55),  # a hand gets hold of them, and they give
        ("N_11", 0.4610, 0.200, 0.012, -15, 0.5),  # they start to roll
        ("T_9", 1.0600, 0.130, 0.245, 8, 0.42),  # roll on
        ("T_9", 1.1600, 0.420, 0.365, 11, 0.44),
        ("D_5", 1.4620, 0.255, 0.600, 5, 0.42),  # and slow down
        ("P_8", 2.9665, 0.10, CLUNKS[0], -2, 0.54),
        ("D_9", 0.5335, 0.10, CLUNKS[0] + 0.005, -2, 0.55),
        ("W_9", 0.4335, 0.10, CLUNKS[1], -7, 0.56),
        ("D_3", 1.6205, 0.10, CLUNKS[1] + 0.006, -4, 0.56),
        ("K_2", 3.9165, 0.10, CLUNKS[2], -10, 0.56),
        ("T_9", 0.7755, 0.10, CLUNKS[2] + 0.005, -9, 0.52),
        ("W_7", 2.9875, 0.20, CLUNKS[3], -3, 0.5),  # and lock
        ("D_18", 3.5060, 0.14, CLUNKS[3] + 0.0015, 2, 0.5),
        ("D_3", 5.7365, 0.14, CLUNKS[3] + 0.075, -5, 0.56),
        *teeth(-18, 0.5),
    ]),
}


# ------------------------------------------------------------------ the motor
#
# A smooth, low whirr that lies under the gun. It's played at 0.85 of its speed while firing, and from 0.3 up to that and
# back. So at speed 1 all pitches are 18% higher than they are meant to be.
# Whatever stands out comes back with every round of the loop, and is then all that is heard: a tooth that is louder, a
# swell, a speck in the noise. So nothing here does. Each pitch stays as loud all the way through (`evened`), and all that
# moves is a flutter that is too fast to count. Plain noise won't do: its pitches come and go by 6 dB.
# Firing for as long as a magazine lasts takes 10 s, which is one round of the loop.

MOTOR = 8.5  # seconds until it repeats
LEAD = 1.0  # run-up, for effects that need one
BLEND = 0.05  # what pack.py blends
# One barrel goes by for each shot: 20 a second at 0.85. All tones are multiples of this, and so of 20 Hz like those of a
# burst. A tone in between would beat with them, which is a swell again: 799 Hz on 800 makes one a second.
BARRELS = 20 / 0.85
FLUTTER = 3 * BARRELS  # 60 a second while firing, and 21 at 0.3: one for each barrel would be 7 there, slow enough to count


def around(x):
    """One round of a loop, as long as the project needs it."""
    return x[(np.arange(int((LEAD + len(x) / SR + BLEND + 0.1) * SR)) - int(LEAD * SR)) % len(x)]


def rushing(seed, *points):
    """Noise that comes around, as strong in each octave as a line through (Hz, dB) says."""
    hz = np.fft.rfftfreq(round(MOTOR * SR), 1 / SR)[1:]
    gain = db(np.interp(np.log2(hz), *zip(*[(np.log2(f), g) for f, g in points]))) / np.sqrt(hz)
    gen = np.random.default_rng(seed)
    return np.fft.irfft(np.concatenate([[0], gain * (gen.standard_normal(len(hz)) + 1j * gen.standard_normal(len(hz)))]))


def humming(seed, tones):
    """Tones of (multiple of BARRELS, dB). They tremble a little, too fast to wobble, or they would whistle."""
    gen, t = np.random.default_rng(seed), times(MOTOR)
    tremble = rushing([seed, 1], (29, -80), (30, 0), (70, 0), (71, -80))
    tremble *= 0.1 / tremble.std()
    return sum(db(gain) * np.sin(2 * np.pi * BARRELS * k * t + (k / 8) ** 0.5 * tremble + gen.uniform(0, 6.28)) for k, gain in tones)


def smoothed(power, ms):
    """The average over `ms` around each moment, for something that comes around."""
    n, window = round(ms * SR / 1000), np.zeros(len(power))
    window[:n] = np.hanning(n) / np.hanning(n).sum()
    return np.fft.irfft(np.fft.rfft(power) * np.fft.rfft(np.roll(window, -(n // 2))), len(power))


def evened(layers, ms=40, rounds=4):
    """Rides the level of each pitch, in bands as wide as an ear's, so that the sum of all layers is always as loud in each.
    And then that of everything, as it is heard. Returns the layers, to be played together at the levels they have."""
    layers, n = np.array(layers), round(MOTOR * SR)
    place = 21.4 * np.log10(1 + 0.00437 * np.fft.rfftfreq(n, 1 / SR))  # 1 apart is the width of an ear's band
    for _ in range(rounds):
        spectra, out = np.fft.rfft(layers), 0
        for middle in range(2, 42):
            band = np.fft.irfft(spectra * np.cos(np.pi / 2 * np.clip(np.abs(place - middle), 0, 1)) ** 2, n)
            power = smoothed(band.sum(0) ** 2, ms)
            out = out + band / np.sqrt(np.maximum(power / power.mean(), 1e-3))
        layers = out
    for ms in (40, 40, 2000 / FLUTTER, 2000 / FLUTTER):  # the last is as fast as it can be without taking out the flutter
        heard = filt(np.tile(layers.sum(0), 2), ("high", 1682, 0.707, 4), ("hp", 38, 0.5))[n:]
        power = smoothed(heard**2, ms)
        layers = layers / np.sqrt(power / power.mean())
    return layers


def motor():
    hum = humming(6300, [(8, 0), (16, -2), (24, -5), (32, -8), (40, -12), (12, -9), (20, -8), (28, -12)])
    # Barrels through the air, grease and bearings. Soft from 600 Hz on, where a sound that goes on gets tiring.
    whirr = rushing(6301, (90, -40), (110, -9), (150, -1), (200, 0), (480, 0), (750, -4), (850, -5), (1000, -40))
    air = rushing(6302, (700, -40), (850, -5), (1200, -7), (2400, -11), (5000, -18), (9000, -40))
    each = np.sqrt((whirr**2).mean())
    flutter = 1 + 0.25 * np.cos(2 * np.pi * FLUTTER * times(MOTOR))
    layers = evened([x * flutter for x in (hum / hum.std() * each, whirr, air)])
    layers = np.roll(layers, -np.abs(layers.sum(0)).argmin(), axis=1)  # the game starts it at once, so from silence
    # Not by `save`, which would change how loud they are next to each other.
    for name, x in zip(("hum", "whirr", "air"), layers * db(-3) / np.abs(layers.sum(0)).max()):
        write_wav(SRC / NAME / "Media" / f"Motor_{name}.wav", around(x))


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

    p.handling(2, HANDLING, tone=[("bell", 170, 1.3, 3), ("bell", 520, 1.3, 2), ("high", 4600, -5)])

    # All at 0 dB, as that is how they are even. It peaks at -3 dB, so that pack.py goes by the other sounds.
    m = p.track("MOTOR")
    for name in ("hum", "whirr", "air"):
        p.track(f"Motor {name}", into=m).play(f"Motor_{name}", 7 - LEAD)
    p.region("Motor", 7, 7 + MOTOR + BLEND)
    p.write()


if __name__ == "__main__":
    fired()
    hefts()
    motor()
    if "layers" not in sys.argv:
        project()

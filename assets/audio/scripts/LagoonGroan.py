"""LagoonGroan: the hull of a stuck cargo ship gives way under the sea. 4.6 s, once, as the flood starts.

Steel doesn't sing, it sticks and slips. Two plates hold until the load is too much, jump, and hold again: each jump is a dull
knock and a short shudder, and 5 to 38 of them a second make the groan. Slow ones are heard one by one, fast ones melt into a growl.
What they shake is the hull: 38 pitches from 58 to 950 Hz that fit no scale, and that bend as the load goes up and down.
To keep it from being a note, a whale or a synth:
    - three pairs of plates slip at their own speed, and their pitches move apart, across each other and back. The seeds
      were picked from 40 each, so that the strongest pitch is as weak as possible: 9 to 21% of any quarter of a second
    - each pitch wanders by itself, so that neighbours beat
    - the jumps are never evenly spaced, and no tone is played anywhere, only knocks
To keep it from being a rumble, the biggest plates (`keel`) pull at the others: when they jump, everything gets louder (`tugs`).

Timed for LagoonFlood.client.luau, where the camera shakes for 2.5 s, hardest at 0.4 s, while the leaks open into waterfalls:
    0 ms          the first rivet, and the load comes on
    0.38 s        the seam gives: the biggest bang, with the moan rising out of it
    0.4 to 1.3    up: the keel's jumps speed up from 5 to 13 a second, those along the crack from 10 to 38
    1.3 to 2.3    down again, slower and slower, with another bang at 1.47
    2.3 to 3.3    a second, weaker heave
    3.3 to 4.6    single slips, two last rivets, and a rumble that dies. The rush is at full volume by then

    python3 assets/audio/scripts/LagoonGroan.py           # layers and project
    python3 assets/audio/scripts/LagoonGroan.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "LagoonGroan"
LENGTH = 4.6  # seconds

# When something lets go, and how hard.
BANGS = [(0.000, 0.55), (0.380, 1.00), (1.470, 0.70), (2.330, 0.42), (3.310, 0.26)]
POPS = [(0.016, 0.5), (0.171, 0.35), (0.398, 0.8), (0.447, 0.45), (0.862, 0.55), (0.891, 0.3), (1.204, 0.35), (1.489, 0.6),
    (1.941, 0.45), (1.962, 0.25), (2.352, 0.4), (2.870, 0.3), (3.334, 0.3), (3.742, 0.16)]


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ steel


def wobble(seed, rate, sec=LENGTH):
    """A smooth, slow wander around 0, about 1 high."""
    steps = np.random.default_rng(seed).standard_normal(int(sec * rate) + 3)
    at = times(sec) * rate
    i = at.astype(int)
    along = (1 - np.cos(np.pi * (at - i))) / 2
    return steps[i] * (1 - along) + steps[i + 1] * along


def plates(push, seed, low, high, count, load, tau=0.16, lean=-2.0, bumps=3.0, stray=0.025):
    """`push` heard through steel plates: `count` pitches from `low` to `high` Hz, each as loud as the next before `lean` (dB per
    octave) and `bumps` (dB, up and down). They bend by `load`, an envelope around 1, some more than others, and stray by
    themselves. `tau` is how long the lowest one rings, higher ones are shorter."""
    gen, t, total = np.random.default_rng(seed), np.arange(len(push)) / SR, np.zeros(len(push))
    for k in range(count):
        f = low * (high / low) ** ((k + gen.random()) / count)
        path = f * load ** gen.uniform(0.7, 1.4) * (1 + stray * wobble([seed, k], gen.uniform(0.8, 2.5), len(push) / SR))
        turn = np.exp(2j * np.pi * np.cumsum(path) / SR)
        ring = np.exp(-t / (tau * (low / f) ** 0.7 * gen.uniform(0.6, 1.3)))
        # A pitch that moves while it rings: bring it down to 0 Hz, let it die away there, and bring it back.
        size = 2 ** int(np.ceil(np.log2(2 * len(push))))
        slow = np.fft.ifft(np.fft.fft(push * turn.conj(), size) * np.fft.fft(ring, size))[: len(push)]
        one = (slow * turn).real
        total += one / one.std() * db(lean * np.log2(f / low) + bumps * gen.uniform(-1, 1))
    return total


def slips(seed, speed, loud, buzz, uneven=0.3, soft=0.003, held=0.3):
    """Steel that sticks and slips `speed` times a second. The longer it holds, the harder it jumps. Each jump shudders `buzz` times
    a second until it holds again: that is the moan in it. `speed`, `loud` and `buzz` are envelopes. `soft` is how long each knock
    takes, in seconds: shorter is brighter. `held` is how much of the time until the next jump the shudder takes to die."""
    gen, out, at = np.random.default_rng(seed), np.zeros(len(speed) + SR // 4), 0.0
    while at < LENGTH - 0.05:
        i = int(at * SR)
        gap = max(1 / speed[i] * np.exp(uneven * gen.standard_normal()), 0.012)
        size = loud[i] * min(gap * 12, 1.6) ** 0.7 * np.exp(0.35 * gen.standard_normal())
        later = 0.0
        while later < gap * 0.95:
            n = int(soft * gen.uniform(0.7, 1.5) * SR)
            j = i + int(later * SR)
            bump = np.sin(np.linspace(0, np.pi, n)) ** 2 * (1 + 0.15 * gen.standard_normal(n))
            out[j : j + n] += bump * size * np.exp(-later / (gap * held)) * (1 if later == 0 else gen.uniform(0.35, 0.8))
            later += (1 / buzz[i]) * np.exp(0.05 * gen.standard_normal())
        at += gap
    return filt(out[: len(speed)], ("hp", 30))


def grind(seed, speed, loud):
    """Between two jumps the load builds up, and the plates creak: what fills the gaps."""
    gen, out, at = np.random.default_rng(seed), np.zeros(len(speed)), 0.0
    while at < LENGTH - 0.05:
        i = int(at * SR)
        n = min(int(SR / speed[i] * np.exp(0.3 * gen.standard_normal())) + 200, len(out) - i)
        out[i : i + n] = np.linspace(0.15, 1, n) ** 2
        at += n / SR
    return filt(noise(LENGTH, seed + 1, 1.4), ("lp", 900)) * out * loud


# ------------------------------------------------------------------ the layers

# How far the load bends the pitches. Each pair of plates has its own.
LOADS = {
    "keel": [(0, 0.88), (0.38, 0.82), (1.25, 1.28), (2.2, 0.84), (2.75, 1.06), (3.5, 0.78), (4.6, 0.68)],
    "side": [(0, 1.05), (0.38, 0.80), (0.95, 1.12), (1.47, 1.32), (1.9, 0.90), (2.6, 1.14), (3.3, 0.84), (4.6, 0.75)],
    "deck": [(0, 1.0), (0.5, 1.15), (1.1, 0.92), (1.6, 1.18), (2.4, 0.90), (2.9, 1.04), (4.6, 0.80)],
}


def smooth(*points):
    """Like `curve`, without corners."""
    half = SR // 8
    window = np.hanning(2 * half + 1)
    return convolve(np.pad(curve(LENGTH, *points), half, "edge"), window / window.sum())[2 * half :]


def tugs(seed, *keel):
    """How hard the keel pulls at the rest of the hull, around 1: when it jumps, everything does. Without this, each pair of plates
    stutters on its own, and together they blur into plain noise."""
    shaken = convolve(np.abs(slips(seed, *keel)), fall(0.4, 0.045))
    usual = convolve(np.pad(shaken, SR // 4, "edge"), np.hanning(SR // 2 + 1) / (SR // 4))[SR // 2 :][: len(shaken)]
    return 0.25 + 0.75 * np.clip(shaken / (usual + 0.02 * usual.max()), 0, 2.5)


# The keel's jumps a second, how loud it is, and how it shudders.
KEEL = 8801, smooth((0, 5), (0.38, 5), (1.2, 13), (2.1, 5), (2.7, 9), (3.4, 4.5), (4.6, 4)), \
    curve(LENGTH, (0, 0.25), (0.36, 0.35), (0.42, 0.9), (1.1, 1), (1.5, 0.85), (2.15, 0.28), (2.7, 0.75), (3.3, 0.38), (3.7, 0.14), (3.95, 0), (4.6, 0)), \
    68 * smooth(*LOADS["keel"]), 0.28, 0.0050


def keel():
    """The biggest plates: the moan itself. Slow, deep and heavy."""
    push = slips(*KEEL) + 0.006 * grind(KEEL[0] + 1, KEEL[1], KEEL[2])
    return drive(plates(push, KEEL[0] + 2, 58, 420, 13, smooth(*LOADS["keel"]), 0.18, -0.5, 4), 1.3)


def side(seed):
    """The plates along the crack. They slip fastest: a growl on the way up, and a stutter on the way down."""
    speed, load = smooth((0, 8), (0.38, 10), (1.0, 27), (1.35, 38), (1.9, 14), (2.3, 9), (2.65, 24), (3.2, 9), (3.8, 5), (4.6, 5)), smooth(*LOADS["side"])
    loud = curve(LENGTH, (0, 0.1), (0.38, 0.2), (0.5, 0.6), (1.2, 1), (1.45, 0.9), (1.85, 0.5), (2.25, 0.2), (2.65, 0.75), (3.2, 0.3), (3.9, 0.06), (4.2, 0)) * tugs(*KEEL)
    push = slips(seed, speed, loud, 117 * load, 0.30, 0.0026) + 0.006 * grind(seed + 1, speed, loud)
    return drive(plates(push, seed + 2, 140, 720, 13, load, 0.12, -0.8, 4), 1.3)


def deck(seed):
    """Smaller plates further up, that only complain now and then. What small speakers play of it."""
    speed, load = smooth((0, 14), (0.6, 22), (1.1, 11), (1.6, 31), (2.1, 12), (2.9, 20), (3.4, 8), (4.6, 6)), smooth(*LOADS["deck"])
    loud = curve(LENGTH, (0, 0.1), (0.4, 0.3), (0.65, 0.8), (1.0, 0.35), (1.3, 0.5), (1.6, 1), (2.0, 0.35), (2.5, 0.25), (2.9, 0.6), (3.3, 0.15), (3.9, 0)) * tugs(*KEEL)
    push = slips(seed, speed, loud, 186 * load, 0.35, 0.0014) + 0.008 * grind(seed + 1, speed, loud)
    return drive(plates(push, seed + 2, 320, 950, 12, load, 0.09, -1, 4), 1.3)


def bangs(seed):
    """A seam tears open: a blow on all of the hull at once. Dull, as the steel is thick and the sea leans on it."""
    parts = []
    for k, (at, size) in enumerate(BANGS):
        sec = 1.1
        blow = np.zeros(int(sec * SR))
        gen = np.random.default_rng(seed + k)
        for later, hard in [(0, 1), (0.009, 0.6), (0.023, 0.7), (0.041, 0.3)]:  # crushed, not struck
            n = int(gen.uniform(0.0016, 0.003) * SR)
            i = int(later * gen.uniform(0.8, 1.2) * SR)
            blow[i : i + n] += np.sin(np.linspace(0, np.pi, n)) * hard * (1 + 0.5 * gen.standard_normal(n))
        hull = plates(blow, seed + 20 + k, 65, 1300, 70, np.linspace(1.04, 0.95, len(blow)), 0.16, -2.6, 2.5, 0.01)
        weight = bands(sec, seed + 40 + k, [(62, 1.2, 0, 0.11, 0.003), (105, 1.2, 1, 0.08, 0.002), (180, 1.2, 0, 0.055, 0.002), (420, 1, -5, 0.025, 0.001)], 1.1)
        parts.append((at, drive(level(hull) + 0.8 * level(weight), 2.5) * fall(sec, 0.35), size))
    return mix(LENGTH, *parts)


def pops(seed):
    """Rivets. Each is a snap of thick steel, over in 40 ms, no two alike."""
    parts = []
    for k, (at, size) in enumerate(POPS):
        gen = np.random.default_rng([seed, k])
        low = gen.uniform(210, 420)
        body = metal(seed + k, low, low * 11, gen.uniform(0.008, 0.014), count=90, lean=-2.5)
        parts.append((at, drive(contact(0.15, seed + 30 + k, body, 4, 0.003, 0.0011, dry=0.2), 2), size))
    return mix(LENGTH, *parts)


def rumble(seed):
    """The whole ship shifts on the rock."""
    low = bands(LENGTH, seed, [(44, 1.5, 0, 9), (64, 1.5, 1, 9), (92, 1.5, 0, 9), (135, 1.4, -3, 9), (200, 1.3, -6, 9)], 1.1)
    uneven = lumps(LENGTH, seed + 1, 9, 3) * lumps(LENGTH, seed + 2, 2, 2)
    return low * uneven * curve(LENGTH, (0, 0.3), (0.38, 0.4), (0.5, 1), (1.3, 0.9), (2.4, 0.75), (3.2, 0.55), (3.8, 0.34), (4.3, 0.12), (4.6, 0))


def layers():
    layer("keel", keel())
    layer("side", side(9141))
    layer("deck", deck(8971))
    layer("bangs", bangs(8831))
    layer("pops", pops(8901))
    layer("rumble", rumble(8951))


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("GROAN", fx=[eq(("hp", 34)), comp(-10, 1.5, 15, 180), warm(20), limit(-1, -5)])
    p.track("Keel", db=-4, into=a, fx=[eq(("lp", 900))]).play("keel")
    p.track("Side", db=-1, into=a, fx=[eq(("hp", 100), ("lp", 1600))]).play("side")
    p.track("Deck", db=-4, into=a, fx=[eq(("hp", 220), ("lp", 2600))]).play("deck")
    p.track("Bangs", db=2, into=a, fx=[eq(("hp", 40), ("lp", 2200))]).play("bangs")
    p.track("Pops", db=-5, into=a, fx=[eq(("hp", 180), ("lp", 4500))]).play("pops")
    p.track("Rumble", db=-3, into=a, fx=[eq(("lp", 300))]).play("rumble")
    p.region(NAME, 0, LENGTH)
    p.write()


if __name__ == "__main__":
    layers()
    if "layers" not in sys.argv:
        project()

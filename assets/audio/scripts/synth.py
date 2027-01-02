"""Building blocks for sound layers, made from nothing but numbers.

    from synth import *
    save("AK47", "crack", crack(0.05, seed=1))     # src/AK47/Media/crack.wav

Every sound is a mono numpy array at 48 kHz. Lengths are in seconds, pitches in Hz. `tau` is
how long a sound takes to fall to 37%: it is 20 dB down after 2.3 tau and gone after 7. All noise
takes a `seed`, so that running a script again gives the same sound. Filters never ring early,
so an attack stays where it was put.
"""

import wave
from pathlib import Path

import numpy as np

SR = 48000
AUDIO = Path(__file__).resolve().parents[1]
SRC = AUDIO / "src"


# ------------------------------------------------------------------ files


def write_wav(path, x):
    """24-bit mono."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    whole = np.round(np.clip(x, -1, 1) * (2**23 - 1)).astype("<i4")
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1), f.setsampwidth(3), f.setframerate(SR)
        f.writeframes(whole.view(np.uint8).reshape(-1, 4)[:, :3].tobytes())


def read_wav(path):
    """The sound as mono, and its format: (channels, bits, sample rate)."""
    with wave.open(str(path), "rb") as f:
        channels, width, rate = f.getnchannels(), f.getsampwidth(), f.getframerate()
        raw = np.frombuffer(f.readframes(f.getnframes()), np.uint8).reshape(-1, width)
    whole = np.zeros((len(raw), 4), np.uint8)
    whole[:, 4 - width:] = raw
    x = whole.view("<i4")[:, 0].reshape(-1, channels) / 2**31
    return x.mean(axis=1), (channels, width * 8, rate)


def save(name, layer, x, peak=-6):
    """One layer of a project, at a fixed peak so that faders in REAPER mean the same everywhere."""
    write_wav(SRC / name / "Media" / f"{layer}.wav", level(fade(x), peak))


# ------------------------------------------------------------------ shaping


def db(x):
    return 10 ** (x / 20)


def level(x, peak=0):
    """Scaled so that its highest point is at `peak` dB."""
    return x * db(peak) / max(np.abs(x).max(), 1e-12)


def times(sec):
    return np.arange(int(round(sec * SR))) / SR


def fall(sec, tau, attack=0.0, hold=0.0):
    """Rises in a straight line for `attack`, stays for `hold`, then dies away."""
    t = times(sec)
    up = np.minimum(t / attack, 1) if attack else 1
    return up * np.exp(-np.maximum(t - attack - hold, 0) / tau)


def curve(sec, *points):
    """An envelope through (time, level) points, in straight lines."""
    return np.interp(times(sec), *zip(*points))


def fade(x, out=0.005):
    n = min(len(x), int(out * SR))
    x = x.copy()
    x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    return x


def seamless(x, overlap=0.05):
    """A loop: blends the end into the start, so it gets shorter by the overlap. Noise is blended at equal power. If both are the
    same sound, as in a motor that was made to come around, that would be 3 dB too loud, so they just take turns."""
    n = int(overlap * SR)
    along = np.linspace(0, np.pi / 2, n)
    up, down = np.sin(along), np.cos(along)
    if (x[:n] * x[-n:]).sum() > 0.5 * np.sqrt((x[:n] ** 2).sum() * (x[-n:] ** 2).sum()):
        up, down = up**2, down**2
    start = x[:n] * up + x[-n:] * down
    return np.concatenate([start, x[n:-n]])


def mix(sec, *parts):
    """Puts (start, sound, gain) parts together."""
    total = np.zeros(int(round(sec * SR)))
    for start, x, gain in parts:
        i = int(round(start * SR))
        x = x[: max(len(total) - i, 0)]
        total[i : i + len(x)] += x * gain
    return total


def drive(x, amount):
    """Rounds off the peaks, which makes a sound rougher and denser. 1 is mild, 10 is a lot."""
    return np.tanh(level(x) * amount) / np.tanh(amount)


# ------------------------------------------------------------------ filters


def _biquad(kind, f, q=0.707, gain=0.0):
    w, a = 2 * np.pi * min(f, SR * 0.49) / SR, 10 ** (gain / 40)
    c, s = np.cos(w), np.sin(w) / (2 * q)
    r = 2 * np.sqrt(a) * s
    return {
        "lp": ([(1 - c) / 2, 1 - c, (1 - c) / 2], [1 + s, -2 * c, 1 - s]),
        "hp": ([(1 + c) / 2, -1 - c, (1 + c) / 2], [1 + s, -2 * c, 1 - s]),
        "bp": ([s, 0, -s], [1 + s, -2 * c, 1 - s]),
        "bell": ([1 + s * a, -2 * c, 1 - s * a], [1 + s / a, -2 * c, 1 - s / a]),
        "low": (
            [a * (a + 1 - (a - 1) * c + r), 2 * a * (a - 1 - (a + 1) * c), a * (a + 1 - (a - 1) * c - r)],
            [a + 1 + (a - 1) * c + r, -2 * (a - 1 + (a + 1) * c), a + 1 + (a - 1) * c - r],
        ),
        "high": (
            [a * (a + 1 + (a - 1) * c + r), -2 * a * (a - 1 + (a + 1) * c), a * (a + 1 + (a - 1) * c - r)],
            [a + 1 - (a - 1) * c + r, 2 * (a - 1 - (a + 1) * c), a + 1 - (a - 1) * c - r],
        ),
    }[kind]


def filt(x, *filters):
    """Runs filters one after the other: ("hp", 200), ("bell", 900, 2, 6) for +6 dB at Q 2.
    Kinds: lp, hp, bp (peaks at 1), bell, low and high (shelves). Repeat lp or hp for steeper."""
    size = 2 ** int(np.ceil(np.log2(len(x) + SR // 2)))
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(size))
    shape = np.ones(len(z), complex)
    for spec in filters:
        b, a = _biquad(*spec)
        shape *= (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)
    return np.fft.irfft(np.fft.rfft(x, size) * shape, size)[: len(x)]


def convolve(x, y, sec=None):
    """`y` played by every sample of `x`, e.g. contact pulses through the ring of a piece."""
    n = len(x) + len(y) - 1
    size = 2 ** int(np.ceil(np.log2(n)))
    out = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(y, size), size)[:n]
    return out[: int(round(sec * SR))] if sec else out[: len(x)]


# ------------------------------------------------------------------ noise


def noise(sec, seed, spike=1.0):
    """White noise. `spike` above 1 makes it crackle: fewer, higher peaks, like turbulent gas."""
    x = np.random.default_rng(seed).standard_normal(int(round(sec * SR)))
    x = np.sign(x) * np.abs(x) ** spike
    return x / np.sqrt((x**2).mean())


def bands(sec, seed, table, spike=1.0):
    """Noise whose pitches die away at their own speed, as in every real bang: highs first.
    `table` has (Hz, Q, gain in dB, tau), and optionally an attack."""
    total = np.zeros(int(round(sec * SR)))
    for i, (f, q, gain, tau, *attack) in enumerate(table):
        x = filt(noise(sec, [seed, i], spike), ("bp", f, q))
        # Bands of noise get quieter as they get narrower: make them all equal first.
        x /= np.sqrt((x**2).mean())
        total += x * db(gain) * fall(sec, tau, *attack)
    return total


def lumps(sec, seed, rate, depth):
    """A slowly wandering level around 1, for tails that don't fade evenly. `depth` in dB."""
    steps = np.random.default_rng(seed).standard_normal(int(sec * rate) + 3)
    return db(depth * np.interp(times(sec) * rate, np.arange(len(steps)), steps))


def grains(sec, seed, rate, spread=1.0):
    """Single clicks at random times, `rate` a second: a number or an envelope. `spread` is how
    much their sizes differ."""
    gen = np.random.default_rng(seed)
    n = int(round(sec * SR))
    hits = gen.random(n) < np.broadcast_to(rate, n) / SR
    return hits * gen.choice([-1, 1], n) * np.exp(spread * gen.standard_normal(n) - spread)


# ------------------------------------------------------------------ bangs


def shock(ms, sec=None):
    """The wave of a bullet passing faster than sound: straight up, down, and up again."""
    n = max(int(ms / 1000 * SR), 4)
    x = np.linspace(1, -1, n)
    return np.pad(x, (0, max(int((sec or 0) * SR) - n, 0)))


def blast(ms, sec):
    """The pressure of an explosion: a jump, then a shallow, longer suction. `ms` is the jump."""
    t = times(sec) / (ms / 1000)
    return (1 - t) * np.exp(-t * 1.1)


def thump(sec, high, low, drop, tau, attack=0.0):
    """A tone that falls from `high` to `low`, with `drop` as the tau of the fall. Chest and weight."""
    t = times(sec)
    phase = 2 * np.pi * (low * t + (high - low) * drop * (1 - np.exp(-t / drop)))
    return np.sin(phase + (0 if attack else 0.6)) * fall(sec, tau, attack)


# ------------------------------------------------------------------ breaking


def splinters(sec, seed, rate, low=1100, high=7500, longest=0.0025, spread=0.5):
    """Something giving way: `rate` tiny breaks a second, a number or an envelope. Each one is a speck of noise at a place
    and a length of its own, so however many there are, no pitch comes out. `spread` is how much their sizes differ:
    0.3 is a dense tear, 1 is single snaps."""
    gen, out = np.random.default_rng([seed, 8]), np.zeros(int(round(sec * SR)))
    for i in np.flatnonzero(grains(sec, seed, rate, 0)):
        place = gen.random()
        f = low * (high / low) ** place
        # Small pieces are higher, and over sooner.
        tau = longest / 5 * gen.uniform(0.5, 1) * 2 ** (1 - 2 * place)
        speck = gen.standard_normal(int(7 * tau * SR)) * np.exp(-np.arange(int(7 * tau * SR)) / SR / tau)
        speck = filt(speck, ("bp", f, 0.8), ("hp", low * 0.7))
        speck = speck[: len(out) - i] * np.exp(spread * gen.standard_normal()) / np.sqrt((speck**2).sum())
        out[i : i + len(speck)] += speck
    return out


# ------------------------------------------------------------------ air guns


def tube(x, pitch, tau, highest=2500):
    """`x`, a puff or a pop, heard out of a pipe that is open at one end: it rings at `pitch` and at 3, 5 and 7 times
    that, which is what sounds hollow. `pitch` is an envelope in Hz, as `curve` gives: it falls while whatever is shot
    moves up the pipe. Keep `tau` at a few periods, or it's a flute. Pitches above `highest` leak out first."""
    leak = 1 - np.exp(-2 * np.pi * highest / SR)
    way = SR / (2 * np.broadcast_to(pitch, len(x)))  # there and back, in samples
    back = np.exp(-way / SR / tau)
    way = way - (1 - leak) / leak  # the leak is late by this much
    out, held = np.zeros(len(x)), 0.0
    for i in range(len(x)):
        at = i - way[i]
        if at >= 1:
            k = int(at)
            held += leak * (out[k] + (at - k) * (out[k + 1] - out[k]) - held)
        out[i] = x[i] - back[i] * held
    return out


# ------------------------------------------------------------------ handling
#
# What recordings of guns being handled look like: no notes at all. Each contact is a dozen small
# ones within a few ms, and is as dense as noise, mostly between 800 Hz and 8 kHz. All pitches die
# at about the same speed: 15 to 20 dB in the first 30 ms. Hands and cloth are heard in between.


def metal(seed, low=500, high=9000, tau=0.012, count=220, lean=-2.0, sec=0.12):
    """What loose steel parts in a hand do to a tap: many pitches, none of them in tune, loud or long
    enough to be heard as a note. Use it through `convolve`. `lean` tilts it, in dB per octave."""
    gen, t = np.random.default_rng(seed), times(sec)
    f = low * (high / low) ** ((np.arange(count) + gen.random(count)) / count)
    # Some stretches of the range are stronger than others, but never a single pitch.
    bumps = np.interp(np.linspace(0, 9, count), np.arange(10), np.clip(3 * gen.standard_normal(10), -6, 4))
    gains = db(lean * np.log2(f / 1500) + bumps + 2 * gen.standard_normal(count))
    taus = tau * gen.uniform(0.6, 1.05, count)
    turns = gen.random(count) * 2 * np.pi
    total = np.zeros(len(t))
    for k in range(count):
        total += gains[k] * np.sin(2 * np.pi * f[k] * t + turns[k]) * np.exp(-t / taus[k])
    return total / np.sqrt((total**2).sum())


def contact(sec, seed, body, touches=7, spread=0.006, hard=0.0012, dry=0.35):
    """Two parts meeting: `touches` small ones at random moments within about `spread` seconds, the
    first at once. `body` is what they shake, from `metal`. `hard` is how long each one lasts, and
    `dry` how much of its bare noise is heard."""
    gen = np.random.default_rng([seed, 1])
    taps = np.zeros(int(round(sec * SR)))
    moments = np.concatenate([[0], gen.exponential(spread, touches - 1)])
    sizes = np.concatenate([[1], gen.uniform(0.25, 0.95, touches - 1) * np.exp(-moments[1:] / (spread * 3))])
    for k, (at, size) in enumerate(zip(moments, sizes)):
        n = min(hard * 8, sec)
        burst = noise(n, [seed, 2, k], 1.3) * fall(n, hard * gen.uniform(0.6, 1.5))
        taps += mix(sec, (at, burst, size))
    bare = filt(taps, ("hp", 900), ("lp", 9000))
    shaken = convolve(taps, body)
    return level(level(shaken) + dry * level(bare))


def slide(sec, seed, speed, body, rough=90):
    """Parts dragging along each other. It catches and slips `rough` times a second, never evenly:
    a row of ticks, as a steady hiss sounds like sand.
    `speed` is an envelope from 0 to 1, as `curve` gives."""
    gen = np.random.default_rng([seed, 3])
    n = len(speed)
    grip, at = np.full(n, 0.06), 0.0
    while at < sec:
        i = int(at * SR)
        size = np.exp(0.7 * gen.standard_normal() - 0.5)
        m = min(int(SR * gen.uniform(0.001, 0.005)), n - i)
        grip[i : i + m] += size * np.exp(-np.linspace(0, 4, m))
        at += gen.exponential(1 / rough) + 0.002
    hiss = noise(sec, [seed, 4], 1.2) * grip * speed
    return level(level(convolve(hiss, body)) + 0.5 * level(filt(hiss, ("hp", 1800), ("lp", 8000))))


def heft(sec, seed, hz=170, tau=0.010):
    """The weight of the gun taking a knock, held in two hands: low and dead, without a pitch."""
    low = filt(noise(sec, [seed, 5]), ("hp", hz * 0.5), ("lp", hz * 1.6), ("lp", hz * 2.2))
    return level(low * fall(sec, tau, 0.001))


# ------------------------------------------------------------------ pieces that are struck
#
# These ring at a few clear pitches. Good inside a shot, or for a ping that should be heard. Not for
# handling sounds: on their own they sound like a xylophone.

# How each material rings: pitches above the lowest one, how long the lowest rings (tau), how
# much faster the higher ones stop, and how much quieter they are (dB per octave).
MATERIALS = {
    "steel": ([1, 1.58, 2.24, 2.76, 3.46, 4.11, 5.40, 6.77, 8.93], 0.030, 0.55, -1.5),  # solid block or bar
    "sheet": ([1, 1.34, 1.71, 2.09, 2.63, 3.22, 3.9, 4.8, 5.9, 7.3], 0.016, 0.45, -2.5),  # thin and hollow
    "wood": ([1, 1.52, 2.31, 3.18, 4.35, 5.9], 0.014, 0.9, -5),
    "plastic": ([1, 1.47, 2.05, 2.9, 3.8, 5.2], 0.007, 0.5, -3),
    "rubber": ([1, 1.6, 2.4], 0.022, 1.3, -10),
}


def ring(sec, material, pitch, seed, tau=1.0):
    """How a piece rings on its own. `tau` makes it longer or shorter than usual. Each pitch is a
    close pair, which beat against each other: a single one sounds like a bell."""
    ratios, base, faster, quieter = MATERIALS[material]
    gen, t = np.random.default_rng(seed), times(sec)
    total = np.zeros(len(t))
    for r in np.repeat(ratios, 2):
        f = pitch * r * (1 + 0.04 * gen.standard_normal())
        if f < SR * 0.45:
            gain = db(quieter * np.log2(r) + 2.5 * gen.standard_normal())
            total += gain * np.sin(2 * np.pi * f * t) * np.exp(-t * r**faster / (base * tau))
    return total


def hit(sec, material, pitch, seed, soft=0.15, tau=1.0, grit=0.3):
    """One piece struck by another. `soft` is how long they touch, in ms: 0.05 is steel on steel,
    0.5 a dull knock. `grit` is the noise of the contact itself."""
    n = max(int(soft / 1000 * SR), 2)
    push = np.sin(np.linspace(0, np.pi, n + 2)[1:-1])
    body = convolve(np.pad(push / push.sum(), (0, int(sec * SR) - n)), ring(sec, material, pitch, seed, tau))
    touch = filt(noise(sec, [seed, 7], 1.5) * fall(sec, 0.0012 + soft / 2000), ("hp", 700), ("lp", 1200 / soft**0.5 + 2500))
    return level(level(body) + grit * level(touch))


def scrape(sec, seed, speed, body, rate=5000):
    """Metal sliding on metal: thousands of tiny contacts. `speed` is an envelope from 0 to 1, as
    `curve` gives, and `body` the ring of the piece, as `ring` gives."""
    touches = grains(sec, seed, rate * np.maximum(speed, 0), 0.8) * speed**1.5
    return level(convolve(touches, body))

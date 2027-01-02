"""Harpoon gun: "tk-SHINGsss". A hard snap of air, steel sliding out of steel, and the hiss of an emptying valve.

No powder, so no shock wave and no boom. And no hollow tube as in the ball launchers: the shaft fills the barrel, and there is a
harpoon in the way of every note it could have. In order:
    0 ms       the sear lets go: two small, hard contacts. They are the front, as air alone is soft
    2 ms       the valve opens, for about 15 ms, and the gun knocks back in the hands
    17 ms      the piston behind the harpoon runs into its stop
    5 to 45    the shaft slides out, ever faster. It rings as it goes, higher the less of it is still held by the barrel,
               and is gone by 200 ms
    to the end the hiss, which gets lower and weaker as the pressure drops

The reel plays along with it in the game, at 300 to 1,500 Hz: after the first 50 ms hardly anything here is that low.
The shot is at 0 s in the project. Handling sounds go from 2 s on, a second apart, and the reel is at 5 s: recordings of real guns,
cut and layered. ../SOURCES.md says where they are from. Only the knocks underneath, and the rumble of the reel's drum, are synthesized.

    python3 assets/audio/scripts/HarpoonGun.py           # layers and project
    python3 assets/audio/scripts/HarpoonGun.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "HarpoonGun"
FIRED = 0.9  # seconds
OPENS = 0.0025  # when the valve does
STOPS = 0.017  # when the piston that pushes the harpoon does
LEAVES = 0.045  # when the harpoon is out of the barrel


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def shaft(sec, seed, speed, rise, low=2050, high=6300, count=30, tau=0.065, rough=160):
    """Steel sliding on steel, and ringing for it. Friction shakes `count` pitches, all of them climbing by `rise`, an envelope that
    starts at 1, and the higher ones only once it is fast. `speed` is how fast it slides, from 0 to 1. Each pitch goes on by itself
    for about `tau`: long enough to be metal and not sand, too short to be a bell. They are as loud as each other, and too
    close for one of them to be the note."""
    gen, t = np.random.default_rng([seed, 1]), times(sec)
    # It catches `rough` times a second, never evenly.
    grip = 0.5 + 0.5 * level(np.abs(filt(noise(sec, [seed, 2]), ("lp", rough), ("lp", rough))))
    rub = noise(sec, [seed, 3], 1.2) * grip
    total = np.zeros(len(t))
    for k in range(count):
        place = (k + gen.random()) / count
        # Not in step, or it's a laser: each pitch climbs by its own share.
        f = low * (high / low) ** place * rise ** gen.uniform(0.7, 1.3)
        turn = 2 * np.pi * np.cumsum(f) / SR + gen.uniform(0, 2 * np.pi)
        own = tau * gen.uniform(0.75, 1.15)
        # What the rubbing has put into this pitch so far, and how much of it is left.
        push = rub * speed ** (1 + 2 * place)
        held = (np.cumsum(push * np.exp(t / own - 1j * turn)) * np.exp(-t / own + 1j * turn)).real
        total += held / np.sqrt((held**2).sum()) * db(gen.standard_normal() - 6 * (2 * place - 1) ** 2)
    return total


def fired():
    # The sear, and the valve it sets free: small, hard steel, and dead at once.
    sear, plunger = metal(7001, 1300, 8500, 0.004, lean=-0.5), metal(7002, 500, 4500, 0.006, lean=-1.5)
    layer("Fired_sear", mix(0.1,
        (0, contact(0.06, 7003, sear, 4, 0.0010, 0.0005, dry=0.4), 1),
        (OPENS, contact(0.08, 7004, plunger, 5, 0.0020, 0.0010, dry=0.2), 0.8)))

    # High pressure through a small hole: wide, smooth, and as sudden as air gets.
    snap = bands(0.15, 7010, [
        (380, 0.9, -2, 1), (750, 0.9, -2, 1), (1500, 0.9, -1, 1), (2900, 0.9, 2, 1), (5000, 0.9, 3, 1), (8500, 0.9, 1, 1)], spike=0.9)
    push = np.pad(np.sin(np.linspace(0, np.pi, 48)), (0, round(0.15 * SR) - 48))  # one bulge of pressure, 1 ms: what makes it hit
    layer("Fired_snap", drive(snap, 1.5) * fall(0.15, 0.0065, 0.0003, 0.008) + 0.6 * push)

    # A heavy piston runs into its stop: the weight of the steel, and nothing that a gun with powder has. Dull, or it's a slide.
    block = metal(7601, 380, 3000, 0.008, lean=-2)
    layer("Fired_stop", drive(contact(0.1, 7651, block, 6, 0.0025, 0.0016, dry=0.1), 2))

    # The gun knocks back. Short and without a pitch: lows are for the launchers.
    layer("Fired_knock", mix(0.12, (0, heft(0.12, 7020, 205, 0.011), 1), (0, heft(0.12, 7021, 420, 0.008), 0.7)))

    speed = curve(0.4, (0, 0.15), (0.015, 0.6), (LEAVES - 0.005, 1), (LEAVES + 0.004, 0.25), (LEAVES + 0.03, 0), (0.4, 0))
    rise = curve(0.4, (0, 1), (0.02, 1.05), (LEAVES, 1.17), (0.13, 1.30), (0.4, 1.33))
    layer("Fired_zing", shaft(0.4, 7156, speed, rise))

    # It empties for the rest of the sound. Highs go first, as the pressure drops. It only comes up while the zing dies, as noise at
    # the same pitches turns steel into sand.
    hiss = bands(FIRED, 7040, [
        (1900, 1.2, -5, 0.150), (3000, 1.2, 0, 0.145), (4800, 1.2, 1, 0.130), (8800, 1.2, 1, 0.105)], spike=0.9)
    layer("Fired_hiss", hiss * lumps(FIRED, 7041, 22, 1.0) * curve(FIRED, (0, 0), (0.004, 0.15), (0.090, 0.18), (0.190, 1), (FIRED, 1)))


# ------------------------------------------------------------------ handling
#
# HarpoonIn lasts until HarpoonHome: the tail goes in the ring at the muzzle, the hand lets go of it, and from WINDS on the crank
# pulls the shaft down the barrel, two turns in 0.7 s, with the clicks of a ratchet.

WINDS = 0.25  # s after HarpoonIn
RATCHETS = [  # a dull contact and its speed, a click of a revolver, and how loud that tooth of the crank is
    ("D_3", 1.4575, 0.72, 0.3735, 0), ("W_2", 0.9965, 0.66, 0.4625, -2), ("D_17", 3.6885, 0.70, 0.4175, -1),
    ("P_6", 0.2785, 0.62, 0.5105, -2.5), ("N_11", 0.5835, 0.66, 0.3735, 0.5), ("D_17", 3.7455, 0.64, 0.5595, -1.5),
    ("D_2", 5.0685, 0.80, 0.4625, -0.5),
]


def recorded(name):
    return read_wav(SRC / NAME / "Media" / f"rec_{name}.wav")[0]


def cut(recording, start, sec, speed):
    """A piece of a recording, at another speed, and as strong as any other."""
    x = recorded(recording)
    at = start * SR + np.arange(round(sec * SR)) * speed
    x = np.interp(at, np.arange(len(x)), x) * np.minimum(times(sec) / 0.0004, 1)
    return fade(x / np.sqrt((x**2).sum()), sec * 0.5)


def crank():
    """42 clicks a second, to be played at half speed. Each tooth has its own, and no two turns are the same."""
    gen, n = np.random.default_rng(7201), round(MOTOR * SR)
    dull, bright = np.zeros(n), np.zeros(n)
    for i in range(round(MOTOR * 42)):
        recording, start, speed, click, gain = RATCHETS[i % len(RATCHETS)]
        at = i / 6 / len(RATCHETS) + (gen.uniform(-0.0012, 0.0012) if i else 0)
        gain, pitch = gain + gen.uniform(-1.5, 1.5), gen.uniform(0.95, 1.05)
        for total, x, late in (
            (dull, cut(recording, start, 0.022, speed * pitch), 0), (bright, cut("V_19", click, 0.014, 0.46 * pitch), 0.0005),
            # The pawl drops to the foot of the next tooth.
            (bright, cut("V_19", click - 0.0085, 0.012, 0.40 * pitch) * 0.45, 0.0105)):
            where = (round((at + late) * SR) + np.arange(len(x))) % n
            total[where] += x * db(gain)
    layer("HarpoonIn_crank", around(level(dull) + 0.5 * level(bright)))


def hefts():
    """The blow underneath each sound, which the recordings don't have."""
    layer("HarpoonIn_heft", mix(0.3, (0, heft(0.1, 7101, 240, 0.009), 1), (WINDS, heft(0.05, 7102, 200, 0.012), 0.4)))
    layer("HarpoonHome_heft", mix(0.3, (0, heft(0.2, 7103, 135, 0.018), 1), (0.046, heft(0.1, 7104, 190, 0.010), 0.5)))


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. K and O are pump shotguns, N is a Mossberg
# rifle, T a Savage and W a Tikka, P a PPSh, and D an AR-15.
HANDLING = {
    "HarpoonIn": (0.95, -2, [
        ("T_4", 0.5445, 0.06, 0, -8, 0.62),  # steel in a brass ring
        ("M_3", 0.7025, 0.05, 0.001, -10, 0.6),
        ("D_3", 1.4570, 0.06, 0.026, 0, 0.7),  # it drops into the cradle
        ("N_11", 0.4605, 0.220, WINDS, -14, 0.5),  # and slides, faster in the middle of each turn of the crank
        ("O_1", 1.4390, 0.200, WINDS + 0.150, -7, 0.64),
        ("N_11", 2.2305, 0.190, WINDS + 0.330, -10, 0.52),
        ("W_10", 0.4095, 0.160, WINDS + 0.510, 1, 0.5),  # the last bit, up to the clunk
    ]),
    "HarpoonHome": (0.35, 4, [
        ("W_8", 0.4705, 0.12, 0, 0, 0.58),  # it hits the breech
        ("N_6", 1.1865, 0.12, 0.001, 0, 0.6),
        ("D_18", 3.5060, 0.10, 0.002, 0, 0.55),
        ("P_6", 2.5475, 0.11, 0.046, -3, 0.66),  # and the catch takes it
        ("K_2", 3.9165, 0.09, 0.047, -7, 0.62),
        ("D_3", 5.7365, 0.14, 0.120, -5, 0.66),  # the line goes slack
    ]),
}


# ------------------------------------------------------------------ the reel
#
# Rope running off a drum, and a gear in grease. The game plays it at 1.3 falling to 0.9 as the line runs out, and at 0.5 rising
# to 0.8 as it winds in. It starts over each time, so only the first 0.8 s are ever heard: it is as loud and as bright at any
# moment as at any other, and nothing in it stands out.
#     rope     two dry parts rubbing, from recordings, at half their speed
#     gear     the same at a quarter, so low that it's a whirr. Each tooth of the gear leans into it a little
#     drum     its rumble. Synthesized, as the recordings have nothing that low
#     ratchet  the pawl. Contacts from recordings, without their edge and under all the rest. They are 39 to 62 a second as it
#              winds in, and 70 to 101 as it runs out: too many to hear a single one, so they are a purr

MOTOR = 4.0  # seconds until it repeats
LEAD, BLEND = 1.0, 0.05  # a run-up in the layers, and what pack.py blends
TEETH = 78  # a second, at speed 1
RATCHET = -4  # dB, next to all the rest
LOUD = -20.6  # dB as heard over both clips, before pack.py adds 1: as loud as the ratchet that was here before

# An AR-15's stock being pulled out and pushed in: the only long, even rubbing there is. Recording, from, to.
RUBS = [
    ("D_17", 2.05, 2.27), ("D_17", 3.46, 3.68), ("D_17", 6.57, 6.88), ("D_17", 6.92, 7.21),
    ("D_18", 1.62, 1.82), ("D_18", 3.24, 3.48), ("D_18", 4.85, 5.05),
]


def around(x):
    """One round of a loop, as long as the project needs it."""
    return x[(np.arange(int((LEAD + len(x) / SR + BLEND + 0.1) * SR)) - int(LEAD * SR)) % len(x)]


def sway(seed, rate):
    """Wanders around 0 by about 1, changing `rate` times a second, and comes around."""
    count = round(MOTOR * rate)
    steps = np.random.default_rng([seed, 6]).standard_normal(count)
    steps = (steps - steps.mean()) / steps.std()
    at = times(MOTOR) / MOTOR * count
    i = at.astype(int)
    along = (1 - np.cos(np.pi * (at - i))) / 2
    return steps[i % count] * (1 - along) + steps[(i + 1) % count] * along


def hiss(seed, *shape, spike=1.0):
    """Noise that comes around."""
    x = filt(np.tile(noise(MOTOR, seed, spike), 2), *shape)[int(MOTOR * SR) :]
    return x / np.sqrt((x**2).mean())


def heard(x):
    """As ears weigh it, like check.py. For something that comes around."""
    return filt(np.tile(x, 2), ("high", 1682, 0.707, 4), ("hp", 38, 0.5))[len(x) :]


def toned(x, *shape):
    """Filters something that comes around, and makes it as loud as any other."""
    x = filt(np.tile(x, 2), *shape)[len(x) :]
    return x / np.sqrt((heard(x) ** 2).mean())


def smoothed(power, sec):
    """The average over `sec` around each moment, for something that comes around."""
    n, window = round(sec * SR), np.zeros(len(power))
    window[:n] = np.hanning(n) / np.hanning(n).sum()
    return np.fft.irfft(np.fft.rfft(power) * np.fft.rfft(np.roll(window, -(n // 2))), len(power))


def others(gen, pool, count):
    """`count` out of a pool, never the same twice in a row."""
    k = -1
    for _ in range(count):
        k = gen.choice([i for i in range(len(pool)) if i != k])
        yield pool[k]


def rubbing(seed, speed, grain=0.25):
    """Goes on forever: pieces of RUBS at `speed`, each fading into the next. They are made even first, as hands aren't."""
    gen, out, n = np.random.default_rng(seed), np.zeros(round(MOTOR * SR)), round(grain * SR)
    along = (np.arange(n) + 0.5) / n
    for i, (name, start, end) in enumerate(others(gen, RUBS, round(2 * MOTOR / grain))):
        x = filt(recorded(name), ("hp", 250))[round(start * SR) : round(end * SR)]
        x = x / np.sqrt(smoothed(x**2, 0.02))
        rate = speed * gen.uniform(0.92, 1.08)
        at = gen.uniform(0, len(x) - 1 - n * rate) + np.arange(n) * rate
        out[(i * n // 2 + np.arange(n)) % len(out)] += np.interp(at, np.arange(len(x)), x) * np.sin(np.pi * along)
    return out


def ratchet(seed):
    """The dull contacts of the crank, in any order, rounded off: no edge, and gone when the next one comes."""
    gen, out, n = np.random.default_rng(seed), np.zeros(round(MOTOR * SR)), round(0.016 * SR)
    shape, late = np.interp(times(0.016), (0, 0.003, 0.006, 0.016), (0, 1, 0.6, 0)), 0.04 * sway(seed, 20)
    for i, (name, start, *_) in enumerate(others(gen, RATCHETS, round(MOTOR * TEETH))):
        x, at = recorded(name), start * SR + np.arange(n) * 0.6 * gen.uniform(0.9, 1.1)
        x = filt(np.interp(at, np.arange(len(x)), x), ("hp", 250), ("lp", 1100), ("lp", 1600)) * shape
        where = round((i + late[round(i / TEETH * SR)]) / TEETH * SR) + np.arange(n)
        out[where % len(out)] += x / np.sqrt((x**2).sum()) * db(gen.uniform(-1, 1))
    return out


def evened(layers, rounds=4):
    """Rides the level of each pitch, in bands as wide as an ear's, so that all layers together are always as loud in each, and
    then that of everything, as it is heard. Two teeth is as fast as that can be and leave the teeth alone."""
    layers, n = np.array(layers), round(MOTOR * SR)
    place = 21.4 * np.log10(1 + 0.00437 * np.fft.rfftfreq(n, 1 / SR))  # 1 apart is the width of an ear's band
    for _ in range(rounds):
        spectra, out = np.fft.rfft(layers), 0
        for middle in range(1, 42):
            band = np.fft.irfft(spectra * np.cos(np.pi / 2 * np.clip(np.abs(place - middle), 0, 1)) ** 2, n)
            power = smoothed(band.sum(0) ** 2, 0.05)
            out = out + band / np.sqrt(np.maximum(power / power.mean(), 1e-3))
        layers = out
    for _ in range(3):
        power = smoothed(heard(layers.sum(0)) ** 2, 2 / TEETH)
        layers = layers / np.sqrt(power / power.mean())
    return layers


def reel():
    tooth = np.cos(2 * np.pi * TEETH * (times(MOTOR) - 0.004))  # when a tick is at its loudest
    layers = {
        "rope": db(-2.5) * toned(rubbing(7331, 0.5), ("hp", 700), ("bell", 1900, 0.8, 3), ("lp", 4200), ("lp", 6500)) * (1 + 0.25 * tooth),
        "gear": db(-2) * toned(rubbing(7332, 0.25), ("hp", 300), ("bell", 600, 0.9, 4), ("lp", 1100), ("lp", 1500)) * (1 + 0.35 * tooth),
        "drum": db(-7) * toned(hiss(7333, ("hp", 90), ("bp", 190, 0.8), ("lp", 400))) * (1 + 0.15 * tooth),
    }
    bed = np.sqrt((heard(sum(layers.values())) ** 2).mean())
    layers["ratchet"] = db(RATCHET) * bed * toned(ratchet(7334))
    parts = evened(list(layers.values()))
    whole = parts.sum(0)
    parts = np.roll(parts, -(np.abs(whole) + np.abs(np.gradient(whole))).argmin(), axis=1)  # the game starts it at once, so from silence
    power = [(heard(np.interp(np.cumsum(np.linspace(*speeds, round(sec * SR))), np.arange(round(MOTOR * SR)), parts.sum(0))) ** 2).mean()
             for *speeds, sec in ((1.3, 0.9, 0.35), (0.5, 0.8, 1))]
    # Not by `save`, which would change how loud they are next to each other.
    for name, x in zip(layers, parts * db(LOUD) / np.sqrt(np.mean(power))):
        write_wav(SRC / NAME / "Media" / f"Motor_{name}.wav", around(x))


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 90), gain=-4), shape(15), limit(-1, -2)])
    p.track("Fired sear", db=4, into=a, fx=[eq(("hp", 500))]).play("Fired_sear")
    p.track("Fired snap", db=3, into=a, fx=[shape(60), eq(("hp", 250))]).play("Fired_snap", OPENS)
    p.track("Fired stop", db=0, into=a, fx=[eq(("hp", 250))]).play("Fired_stop", STOPS)
    p.track("Fired knock", db=10, into=a, fx=[warm(40), eq(("lp", 900))]).play("Fired_knock", OPENS)
    p.track("Fired zing", db=0.5, into=a, fx=[eq(("hp", 1900), ("lp", 9500))]).play("Fired_zing", 0.002)
    p.track("Fired hiss", db=-13, into=a, fx=[eq(("hp", 1500), ("lp", 12000))]).play("Fired_hiss", OPENS)
    # Open water, heard only where the reel is not.
    space = p.track("Fired space", db=-16, into=a, fx=[echoes((37, -8, 6000), (73, -13, 4500)), reverb(-4, 38, 70, dry=-5, hp=1400, lp=6000)])
    for t in p.tracks:
        if t.name in ("Fired snap", "Fired zing"):
            t.send(space, -6)
    p.region("Fired", 0, FIRED)

    h = p.handling(2, HANDLING, tone=[("bell", 260, 1.4, 2), ("bell", 900, 1.5, 2), ("high", 5000, -5)])
    p.track("Crank", db=-12, into=h).play("HarpoonIn_crank", 2 + WINDS, start=LEAD, sec=0.69, rate=0.48)

    # All at 0 dB and without effects, as that is how they are even, and as loud as they should be.
    m = p.track("REEL")
    for name in ("rope", "gear", "drum", "ratchet"):
        p.track(f"Reel {name}", into=m).play(f"Motor_{name}", 5 - LEAD)
    p.region("Motor", 5, 5 + MOTOR + BLEND)
    p.write()


if __name__ == "__main__":
    fired()
    hefts()
    crank()
    reel()
    if "layers" not in sys.argv:
        project()

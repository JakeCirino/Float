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
The shot is at 0 s in the project. Handling sounds go from 2 s on, a second apart.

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
    p.write()


if __name__ == "__main__":
    fired()
    if "layers" not in sys.argv:
        project()

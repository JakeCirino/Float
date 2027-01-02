"""Ball launchers: big air cannons, and three things to throw with them. One launcher, so one project for all three.

There is no powder here, so nothing cracks. A valve clacks, air swells behind the ball within a few ms, and the tube
answers with its own hollow note while the ball runs up it: odd overtones only, falling, and dead after a few periods.
What is left is breath. The ball decides the rest: how low the tube sounds, how long the push lasts, and what
is heard in front of it.
    Beach ball, at 0 s     "poonk": a short tube, a small puff, and loose vinyl flapping behind it
    Dodgeball, at 2 s      "thoomp": solid rubber slaps the tube, and plugs it
    Bowling ball, at 4 s   "THOOM": it grinds up the tube first, then all the air follows it out, for a second

Handling sounds, one set for all three, go from 7 s on, a second apart: recordings of real guns, cut and layered.
../SOURCES.md says where they are from.

    python3 assets/audio/scripts/BallLauncher.py           # layers and project
    python3 assets/audio/scripts/BallLauncher.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "BallLauncher"
# Where each shot is in the project, and how long it is, in seconds.
BEACH, DODGE, BOWL = (0, 0.5), (2, 0.6), (4, 1.2)
LEAVES = 0.040  # when the bowling ball is out of the tube


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


def puff(sec, seed, table, rise, hold, tau):
    """Air let go by a valve: it swells, stands, and runs out. Smooth noise, as crackling means fire."""
    return bands(sec, seed, [(f, q, gain, 1) for f, q, gain in table], spike=0.9) * fall(sec, tau, rise, hold)


def shove(sec, ms):
    """The ball gives way: one round bulge of pressure. No jump, as in `blast`: that is what makes a gun."""
    return np.pad(np.sin(np.linspace(0, np.pi, int(ms / 1000 * SR))), (0, int(sec * SR)))[: int(sec * SR)]


def clack(sec, seed, body, size=5):
    """The plunger of the valve jumps forward: small, dull steel. The first thing to be heard."""
    return contact(sec, seed, body, size, 0.003, 0.0014, dry=0.1)


# ------------------------------------------------------------------ beach ball


BEACH_FALL = curve(0.5, (0, 455), (0.050, 350), (0.5, 330))  # the note of the tube, in Hz


def beach_tube(seed):
    """Blown into a short, wide tube. Blown as much as pushed, so that its note is wide and breathy, and gone
    after a few periods. With one clean push and a longer ring it's a xylophone."""
    blown = puff(0.3, seed, [(350, 0.8, 1), (800, 0.8, 0), (1800, 0.8, -2)], 0.003, 0.006, 0.010)
    return tube(0.8 * level(blown) + 0.9 * shove(0.3, 1.2), BEACH_FALL[: len(blown)], 0.015, 2600)


def beach_air(seed):
    """The rest of the puff. It also comes out through the tube, for so short that it has a color but no note."""
    air = puff(0.5, seed, [(600, 0.8, 0), (1100, 0.8, 2), (2000, 0.8, 1), (3600, 0.8, -4)], 0.005, 0.022, 0.048)
    return tube(air, BEACH_FALL, 0.0016, 3000)


def beach_skin(seed):
    """Three studs of thin vinyl shaking itself out: soft, round flaps, slower and weaker each time.
    They are far apart and uneven, as an even row of them is a raspberry."""
    gen, at, flaps = np.random.default_rng(seed), 0.022, []
    for i in range(6):
        long = 0.016 * 1.06**i
        flap = noise(long, [seed, i], 0.9) * np.sin(np.linspace(0, np.pi, round(long * SR))) ** 2
        flaps.append((at, flap, 0.64**i * gen.uniform(0.75, 1)))
        at += gen.uniform(0.019, 0.031) * 1.13**i
    vinyl = metal(3007, 500, 5200, 0.005, count=160, lean=-1)
    return convolve(filt(mix(0.5, *flaps), ("hp", 700), ("lp", 5000)), vinyl)


def beach_ball():
    layer("Beach_valve", clack(0.08, 3002, metal(3001, 600, 4200, 0.005, lean=-2)))
    layer("Beach_tube", beach_tube(3306))
    layer("Beach_air", beach_air(3305))
    layer("Beach_skin", beach_skin(3313))
    layer("Beach_tail", bands(0.5, 3020, [
        (350, 1, 1, 0.075, 0.010), (700, 1, 2, 0.075, 0.008), (1400, 1, -1, 0.065, 0.006), (2800, 1, -8, 0.050, 0.005)]))


# ------------------------------------------------------------------ dodgeball


DODGE_FALL = curve(0.6, (0, 232), (0.065, 165), (0.6, 155))


def dodge_tube(seed):
    """A tighter fit than the beach ball: more pressure behind it, and a lower note."""
    blown = puff(0.35, seed, [(170, 0.8, 1), (400, 0.8, 1), (900, 0.8, -4)], 0.004, 0.018, 0.018)
    return tube(0.6 * level(blown) + 0.7 * shove(0.35, 2.4), DODGE_FALL[: len(blown)], 0.019, 1400)


def dodge_push(seed):
    """What makes it dense: air packed around the note, for as long as the note lasts."""
    push = puff(0.3, seed, [(140, 1.2, 1), (230, 1.2, 3), (370, 1.2, 3), (580, 1.2, 0)], 0.004, 0.022, 0.020)
    return drive(push, 1.5)


def dodge_air(seed):
    air = puff(0.6, seed, [(330, 0.8, 1), (650, 0.8, 2), (1200, 0.8, 0), (2300, 0.8, -6)], 0.008, 0.030, 0.062)
    return tube(air, DODGE_FALL, 0.003, 2500)


def dodgeball():
    layer("Dodge_valve", clack(0.08, 3102, metal(3101, 400, 3600, 0.006, lean=-2)))
    # Solid rubber slaps the rim: wide, dead, and over within 15 ms.
    hide = metal(3103, 260, 2200, 0.007, count=160, lean=-2.5)
    layer("Dodge_slap", drive(contact(0.1, 3104, hide, 7, 0.0025, 0.0026, dry=0.1), 3))
    layer("Dodge_tube", dodge_tube(3435))
    layer("Dodge_push", dodge_push(3422))
    layer("Dodge_air", dodge_air(3438))
    layer("Dodge_tail", bands(0.6, 3120, [
        (180, 1, 1, 0.095, 0.012), (350, 1, 2, 0.095, 0.010), (700, 1, 1, 0.085, 0.008), (1500, 1, -6, 0.065, 0.006)]))


# ------------------------------------------------------------------ bowling ball


AFTER = BOWL[1] - LEAVES
BOWL_FALL = curve(AFTER, (0, 104), (0.09, 64), (AFTER, 58))


def bowl_roll(seed):
    """Seven kilos on bare steel: it starts slowly, and grinds ever faster until it is out."""
    steel = metal(3203, 110, 2000, 0.014, count=200, lean=-2.8)
    speed = curve(0.1, (0, 0.2), (0.02, 0.5), (LEAVES, 1), (LEAVES + 0.015, 0.6), (0.085, 0), (0.1, 0))
    return drive(slide(0.1, seed, speed, steel, 220), 2)


def bowl_tube(seed):
    """The whole tube at once. Mostly driven by air and not by the one shove: a clean falling tone this low is a drum."""
    blown = puff(0.6, seed, [(70, 0.8, 1), (150, 0.8, 2), (330, 0.8, 0), (600, 0.8, -6)], 0.007, 0.030, 0.026)
    return tube(0.8 * level(blown) + 0.6 * shove(0.6, 5.0), BOWL_FALL[: len(blown)], 0.030, 1100)


def bowl_push(seed):
    """The weight of it. The bands from 150 Hz up are for small speakers, which play nothing below."""
    push = puff(0.5, seed, [(62, 1.2, 0), (105, 1.2, 2), (175, 1.2, 4), (290, 1.2, 3), (460, 1.2, -1)], 0.007, 0.040, 0.042)
    return drive(push, 2)


def bowl_air(seed):
    """The tank empties: it gets lower and weaker, and goes on for the rest of the sound."""
    gust = bands(AFTER, seed, [
        (160, 0.8, -3, 0.28, 0.025), (300, 0.8, 0, 0.28, 0.025), (560, 0.8, 1, 0.26, 0.025),
        (1000, 0.8, 3, 0.22, 0.022), (1900, 0.8, 2, 0.17, 0.020), (3600, 0.8, -3, 0.12, 0.018)], spike=0.9)
    return tube(gust, BOWL_FALL, 0.007, 3000)


def bowling_ball():
    sec = BOWL[1]
    layer("Bowl_valve", clack(0.12, 3202, metal(3201, 190, 2400, 0.010, lean=-2.5), 7))
    layer("Bowl_roll", bowl_roll(3518))
    layer("Bowl_tube", bowl_tube(3538))
    layer("Bowl_push", bowl_push(3508))
    layer("Bowl_air", bowl_air(3514))
    layer("Bowl_tail", bands(1.1, 3220, [
        (90, 1, 0, 0.19, 0.020), (180, 1, 2, 0.19, 0.016), (350, 1, 1, 0.17, 0.012), (750, 1, -4, 0.13, 0.010)]))


# ------------------------------------------------------------------ handling
#
# A pair of big gas canisters with a handle on top, as long as an arm: heavy steel bottles under pressure, each on a valve with a collar
# that locks. So one solid knock, deep with a short edge of steel, and one burst of gas right after it, nearly as loud. Little of the
# knock is at 500 to 2,000 Hz: that is what sounds empty.

OPENS, SHUTS = 0.050, 0.062  # s after MagOut and MagIn, when the gas comes: as soon as the knock is out of its way


def release(sec, seed, table, hold, tau, push, rest):
    """High pressure let go at once: as hard a start as air can have, full for `hold`, then it runs out. The highest pitches go first,
    as it slows down: `table` has for each the share of `tau` it gets. `push` is the pop under it, (ms, level), and `rest` what
    still leaks out after the burst, (dB, tau). It leaves through a short tube, like the shots: the same gas."""
    gas = 0
    for i, (f, q, gain, share) in enumerate(table):
        x = filt(noise(sec, [seed, i], 0.9), ("bp", f, q))
        burst = fall(sec, tau * share, 0.0004, hold) + db(rest[0]) * fall(sec, rest[1] * share, 0.0004, hold)
        gas = gas + x / np.sqrt((x**2).mean()) * db(gain) * burst
    return level(tube(level(gas), BEACH_FALL[: len(gas)], 0.0016, 3000)) + push[1] * shove(sec, push[0])


def hefts():
    """The weight of full bottles, which the recordings don't have: deep, and round up to 400 Hz. Dead at once, or they are empty."""
    layer("MagOut_heft", mix(0.4, (0, heft(0.15, 3604, 150, 0.014), 0.8), (0, heft(0.12, 3606, 360, 0.011), 1)))
    layer("MagIn_heft", mix(0.4, (0, heft(0.2, 3607, 125, 0.022), 1), (0, heft(0.15, 3603, 320, 0.014), 1)))


def gas():
    """A "psht" as the old ones come off, and a shorter "tss" as the lock opens the valves of the new ones."""
    layer("MagOut_gas", release(0.27, 3611, [
        (700, 0.8, -1, 1.3), (1500, 0.8, 1, 1.2), (2900, 0.8, 2, 1), (4800, 0.8, 3, 0.9), (7500, 0.8, 0, 0.75)], 0.011, 0.020, (3, 0.45), (-18, 0.050)))
    layer("MagIn_gas", release(0.2, 3612, [
        (1400, 0.8, -2, 1.2), (2800, 0.8, 1, 1.1), (4800, 0.8, 3, 1), (7800, 0.8, 0, 0.8)], 0.008, 0.013, (1.5, 0.35), (-22, 0.045)))


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. Steel only, at half speed: P is a PPSh and its drum, N a Mossberg
# rifle, M a Mosin Nagant, and T a Savage, W a Tikka and E an Arisaka, whose bolts lock by a turn, as a collar does.
HANDLING = {
    "MagOut": (0.36, 9, [
        ("P_6", 0.5445, 0.10, 0, 2, 0.56),  # the collar lets go
        ("T_6", 0.9105, 0.10, 0.0012, 0, 0.55),
        ("N_9", 0.8035, 0.10, 0.003, 2, 0.56),
        ("M_9", 0.9570, 0.10, 0.205, -19, 0.55),  # they swing free, far below
    ]),
    "MagIn": (0.3, 12, [
        ("P_6", 2.5475, 0.16, 0, 3, 0.52),  # home, and locked
        ("E_8", 2.2005, 0.12, 0.001, 1, 0.5),
        ("W_7", 2.9875, 0.14, 0.0015, 2, 0.5),
        ("N_9", 0.8035, 0.12, 0.003, 4, 0.52),
    ]),
}


# ------------------------------------------------------------------ the mix


def space(p, shot, db, lp, *taps):
    """The same open water as behind the guns, but less of it: a launcher is not loud enough to wake it all."""
    far = p.track(f"{shot} space", db=db, into=p.tracks[-1].into, fx=[echoes(*taps), reverb(-4, 42, 72, dry=-5, hp=120, lp=lp)])
    for t in p.tracks:
        if t.name in (f"{shot} tube", f"{shot} push", f"{shot} air"):
            t.send(far, -6)


def project():
    p = Project(NAME)

    at, sec = BEACH
    a = p.track("BEACH BALL FIRED", fx=[eq(("hp", 120)), limit(-1, -1)])
    p.track("Beach valve", db=-15, into=a).play("Beach_valve", at)
    p.track("Beach tube", db=0, into=a).play("Beach_tube", at)
    p.track("Beach air", db=-4, into=a, fx=[eq(("hp", 300), ("lp", 7000))]).play("Beach_air", at)
    p.track("Beach skin", db=-9, into=a, fx=[eq(("hp", 500), ("lp", 7000))]).play("Beach_skin", at)
    p.track("Beach tail", db=-22, into=a).play("Beach_tail", at + 0.012)
    space(p, "Beach", -14, 3200, (41, -9, 2600), (77, -13, 2000))
    p.region("BeachBallLauncher_Fired", at, at + sec)

    at, sec = DODGE
    a = p.track("DODGEBALL FIRED", fx=[eq(("hp", 70)), comp(-16, 2, attack=6, release=60, makeup=2), limit(-1, -5)])
    p.track("Dodge valve", db=-15, into=a).play("Dodge_valve", at)
    p.track("Dodge slap", db=-6, into=a).play("Dodge_slap", at)
    p.track("Dodge tube", db=0, into=a, fx=[warm(40)]).play("Dodge_tube", at + 0.001)
    p.track("Dodge push", db=-4, into=a, fx=[warm(30)]).play("Dodge_push", at + 0.001)
    p.track("Dodge air", db=-8, into=a, fx=[eq(("hp", 200), ("lp", 5000))]).play("Dodge_air", at)
    p.track("Dodge tail", db=-22, into=a).play("Dodge_tail", at + 0.015)
    space(p, "Dodge", -13, 2800, (43, -8, 2200), (81, -12, 1700))
    p.region("DodgeballLauncher_Fired", at, at + sec)

    at, sec = BOWL
    a = p.track("BOWLING BALL FIRED", fx=[eq(("hp", 32), ("bell", 210, 1.3, 3)), comp(-14, 2, attack=8, release=80, makeup=3), limit(-1, -5)])
    p.track("Bowl valve", db=-13, into=a).play("Bowl_valve", at)
    p.track("Bowl roll", db=-9, into=a, fx=[eq(("hp", 90), ("bell", 240, 1, -4), ("lp", 3000))]).play("Bowl_roll", at)
    p.track("Bowl tube", db=0, into=a, fx=[warm(40)]).play("Bowl_tube", at + LEAVES)
    p.track("Bowl push", db=-3, into=a, fx=[warm(30)]).play("Bowl_push", at + LEAVES)
    p.track("Bowl air", db=-6, into=a, fx=[eq(("hp", 120), ("lp", 6000))]).play("Bowl_air", at + LEAVES)
    p.track("Bowl tail", db=-20, into=a).play("Bowl_tail", at + LEAVES + 0.02)
    space(p, "Bowl", -12, 2400, (67, -8, 1800), (109, -12, 1300), (190, -16, 1000))
    p.region("BowlingBallLauncher_Fired", at, at + sec)

    h = p.handling(7, HANDLING, tone=[("bell", 180, 1.4, 3), ("bell", 1100, 1.7, -3.5), ("bell", 2900, 1.2, 3), ("high", 7000, -4)])
    p.track("Gas", db=4, into=h).play("MagOut_gas", 7 + OPENS).play("MagIn_gas", 8 + SHUTS, -4)
    p.write()


if __name__ == "__main__":
    beach_ball()
    dodgeball()
    bowling_ball()
    hefts()
    gas()
    if "layers" not in sys.argv:
        project()

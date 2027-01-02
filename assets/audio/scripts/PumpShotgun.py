"""Pump shotgun: a 12 gauge with a long barrel. One wide, rough, heavy blow that is loudest at once and then only
falls, and an open roll over the water behind it.

Its load leaves slower than a rifle bullet, and as a cloud: there is no single crack in front, but a broad
burst with eight small ones scattered through its first 4 ms. The weight is in the low mids, from 120 to 500 Hz,
where no rifle has as much. Nothing moves when it fires. The player works the pump at 0.32 s and 0.52 s, so
the blow is over by 0.25 s, and the tail below it is low and even. The shot is at 0 s in the project. Handling
sounds go from 3 s on, a second apart: recordings of real guns, cut and layered. ../SOURCES.md says where they are from.

    python3 assets/audio/scripts/PumpShotgun.py           # layers and project
    python3 assets/audio/scripts/PumpShotgun.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "PumpShotgun"
FIRED = 1.6  # seconds


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def fired():
    # Where a rifle has its crack: gas bursting out of a wide barrel, blunt instead of sharp.
    burst = bands(0.2, 1511, [
        (700, 1, 0, 0.026), (1300, 1, 3, 0.024), (2400, 1, 5, 0.019), (4400, 1, 2, 0.012), (8500, 1, -5, 0.005),
    ], spike=1.15)
    front = mix(0.2,
        (0, filt(blast(0.9, 0.05), ("lp", 5000)), 1.0),
        (0, level(burst), 1.7),
        (0.0045, filt(blast(1.1, 0.05), ("lp", 2500)), -0.35))  # back from the ground
    layer("Fired_front", front)

    # Eight pellets, just faster than sound and never together: a rough edge, not a crack.
    gen = np.random.default_rng(1512)
    moments, sizes = np.sort(gen.uniform(0.0002, 0.0040, 8)), gen.uniform(0.45, 1, 8)
    pellets = mix(0.05, *[(at, shock(0.14, 0.01), size) for at, size in zip(moments, sizes)])
    layer("Fired_pellets", filt(pellets, ("lp", 7000)))

    # The blow: a lot of slow gas through a wide hole. Loudest in the low mids, and falling from the start.
    # The seeds of this and the push are picked together from 3,000 pairs: their sum falls evenly in the lows, low
    # mids and mids alike. With others it has holes, and comes back behind them.
    gas = bands(0.6, 1573, [
        (95, 1.2, 0, 0.10, 0.0012), (160, 1.2, 4, 0.10, 0.0008), (270, 1.2, 6, 0.10, 0.0006),
        (440, 1.2, 6, 0.09, 0.0004), (760, 1.2, 0, 0.070), (1400, 1.2, -5, 0.050), (2900, 1, -11, 0.032),
    ], spike=1.0)
    layer("Fired_blast", mix(0.6, (0, blast(1.6, 0.6), 0.45), (0, drive(gas, 3) * fall(0.6, 0.120, 0, 0.035), 1)))

    # A heavy gun into the shoulder, in the same blow: higher than the Barrett's, and gone sooner.
    layer("Fired_thump", thump(0.3, 210, 84, 0.014, 0.032) * curve(0.3, (0, 1), (0.14, 1), (0.24, 0)))
    push = bands(0.5, 1669, [(90, 1.5, 0, 0.07), (140, 1.5, 2, 0.07), (215, 1.5, 2, 0.065), (330, 1.5, 0, 0.05)], spike=1.0)
    layer("Fired_push", drive(push, 2.5) * fall(0.5, 0.110, 0.003, 0.035))

    # Open water. The wash from close by is gone before the pump moves.
    near = bands(0.9, 1839, [
        (130, 1, 0, 0.085, 0.014), (250, 1, 3, 0.085, 0.012), (480, 1, 3, 0.080, 0.010),
        (950, 1, 0, 0.070, 0.008), (1900, 1, -5, 0.055, 0.006), (3800, 1, -12, 0.040, 0.005),
    ])
    layer("Fired_near", near)
    # What is left rolls away, low and without echoes. This seed is one of the two most even of 720: a swell would
    # sound like the pump.
    far = bands(FIRED, 1742, [
        (120, 0.8, 0, 0.52, 0.03), (230, 0.8, 3, 0.52, 0.03), (450, 0.8, 2, 0.47, 0.03),
        (900, 0.8, -2, 0.38, 0.02), (1900, 0.8, -9, 0.28, 0.02),
    ])
    layer("Fired_far", far * curve(FIRED, (0, 1), (1.2, 1), (FIRED, 0)))


# ------------------------------------------------------------------ handling
#
# The "chk-chk" that everyone knows, on a big gun of wood and steel: one solid contact for each stroke, and the rest well below it. Back is
# hollow and short, with its body at 200 to 1,000 Hz. Forward is lower and heavier, and locks. Metal is only in their first 10 ms: the
# dark contacts are of other guns, and all of them are slowed down a lot.


def hefts():
    """The knock underneath each sound, which the recordings don't have: higher on the way back than when it shuts."""
    layer("PumpBack_heft", heft(0.1, 1561, 300, 0.010))
    layer("PumpForward_heft", heft(0.2, 1563, 110, 0.019))
    layer("ShellIn_heft", heft(0.1, 1564, 210, 0.009))


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. K is a Model 12, O a Nova and H a Charles Daly, all pump shotguns.
# D is an AR-15 and P a PPSh. PumpBack is marked when the pump is all the way back, and PumpForward comes 0.2 s later: so the way
# forward ends there. ShellIn is heard once for each shell, every 0.55 s: short, dull and soft.
HANDLING = {
    "PumpBack": (0.2, 3, [
        ("O_0", 1.4630, 0.10, 0, -1, 0.55),  # it hits the back
        ("D_9", 0.5335, 0.10, 0.0025, 0, 0.8),  # its body, without a ring
        ("K_0", 1.4700, 0.05, 0.0016, -12, 0.5),  # the edge
        ("D_17", 0.6445, 0.08, 0.033, -4, 0.75),  # the forend settles
        ("O_6", 1.2965, 0.12, 0.075, -7, 0.52),  # runs forward, softly, up to the blow
    ]),
    "PumpForward": (0.3, 8, [
        ("K_5", 1.2160, 0.14, 0, 1, 0.55),  # it slams shut
        ("P_6", 2.5475, 0.12, 0.0015, 0, 0.55),
        ("D_6", 0.6755, 0.10, 0.0038, 1, 0.54),  # its weight
        ("O_5", 1.2285, 0.10, 0.032, -1, 0.64),  # and locks
        ("H_13", 0.2905, 0.038, 0.072, -1, 0.78),  # the forend settles
    ]),
    "ShellIn": (0.1, -5.5, [
        ("O_7", 1.6435, 0.045, 0, -3.5, 1),  # a plastic shell, pushed in
        ("O_3", 1.3870, 0.06, 0.001, -1.5, 0.85),
        ("O_3", 6.9030, 0.06, 0.014, 2.5, 0.8),  # and the catch behind it
    ]),
}


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 52), ("bell", 280, 1.8, 2.5), gain=-1), comp(-16, 2.2, attack=6, release=70, makeup=3.5), shape(12), limit(-1, -4)])
    p.track("Fired front", db=10, into=a, fx=[eq(("hp", 250), ("bell", 2500, 1.6, 3), gain=-3), shape(15)]).play("Fired_front")
    p.track("Fired pellets", db=5, into=a, fx=[eq(("hp", 1200))]).play("Fired_pellets")
    p.track("Fired blast", db=0, into=a, fx=[shape(15)]).play("Fired_blast")
    p.track("Fired thump", db=-9, into=a, fx=[warm(40), eq(("lp", 400))]).play("Fired_thump")
    p.track("Fired push", db=1, into=a, fx=[warm(30), eq(("lp", 700))]).play("Fired_push")
    p.track("Fired near", db=-10, into=a, fx=[eq(("hp", 80), ("lp", 4500))]).play("Fired_near", 0.015)
    p.track("Fired far", db=-20, into=a, fx=[eq(("hp", 80), ("lp", 2500))]).play("Fired_far", 0.04)
    space = p.track("Fired space", db=-9, into=a, fx=[echoes((43, -6, 2800), (74, -9, 2100), (118, -14, 1500)), reverb(-3, 50, 65, dry=-5, hp=120, lp=3600)])
    for t in p.tracks[1:4]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)

    p.handling(3, HANDLING, tone=[("bell", 280, 1.5, 2), ("bell", 900, 1.5, 2), ("high", 5500, -5)])
    p.write()


fired()
hefts()
if "layers" not in sys.argv:
    project()

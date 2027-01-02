"""Semi shotgun: the pump gun's 12 gauge, but short, hard and tight, with a heavy bolt that works by itself behind it.

The blow is a slab: it stands for 35 ms and then drops, where the pump gun's rolls off slowly. Its eight
pellets leave together, in one dense slap. Gas throws the bolt back (84 ms), the empty shell rattles out, and the bolt
slams shut on the next one (188 ms): a kilo of steel, dull and dead. By 0.4 s, when the next shot may come, nothing is
left but a thin tail. The shot is at 0 s in the project. Handling sounds go from 2 s on, a second apart: recordings of
real guns, cut and layered. ../SOURCES.md says where they are from.

    python3 assets/audio/scripts/SemiShotgun.py           # layers and project
    python3 assets/audio/scripts/SemiShotgun.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "SemiShotgun"
FIRED = 1.0  # seconds
BACK, SHUT = 0.084, 0.188  # when the bolt hits the back, and when it shuts


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def blasting(seed):
    """The gas: a wide hole, all of it at once. Held, then gone."""
    gas = bands(0.3, seed, [
        (120, 1.2, -1, 1), (210, 1.2, 3, 1), (360, 1.2, 5, 1), (620, 1.2, 5, 1),
        (1050, 1.2, 0, 1), (1900, 1.2, -5, 1), (3600, 1.2, -12, 1),
    ], spike=1.0)
    return mix(0.3, (0, blast(1.2, 0.3), 0.3), (0, drive(gas, 3) * fall(0.3, 0.020, 0.0025, 0.025), 1))


def slapping(seed):
    """What makes it hard: the middle of the blow, dense and even shorter."""
    slap = bands(0.2, seed, [(560, 1.5, 1, 1), (850, 1.5, 2, 1), (1250, 1.5, 1, 1), (1800, 1.5, -2, 1)], spike=1.0)
    return drive(slap, 4) * fall(0.2, 0.013, 0.0002, 0.012)


def pushing(seed):
    """Into the shoulder, and out of the way before the bolt comes back."""
    push = bands(0.2, seed, [(95, 1.5, 0, 1), (145, 1.5, 2, 1), (220, 1.5, 2, 1), (310, 1.5, 0, 1)], spike=1.0)
    return drive(push, 2.5) * curve(0.2, (0, 0), (0.004, 1), (0.026, 0.9), (0.050, 0.32), (0.085, 0))


def bolting_back(steel, edge, *seeds):
    """The bolt and its carrier reach the back of the gun: wide, soft-edged, dead. Driven, as a single spike in it is as
    high as the blast, and sounds like a second shot."""
    block, lock = metal(steel, 260, 3200, 0.008, lean=-2.4), metal(edge, 600, 4800, 0.006, lean=-2.0)
    return drive(mix(0.3,
        (BACK, contact(0.12, seeds[0], block, 8, 0.005, 0.0020, dry=0.15), 1.0),
        (BACK + 0.002, contact(0.1, seeds[1], lock, 6, 0.004, 0.0012, dry=0.2), 0.5)), 5)


def rattling(steel, seed):
    """The empty shell, a plastic tube with a brass foot, goes out through the gate: small, dry, uneven touches."""
    hull = metal(steel, 900, 6000, 0.004, lean=-1.5)
    return mix(0.3, *[(at, contact(0.05, seed + i, hull, 3, 0.002, 0.0009, dry=0.3), size)
        for i, (at, size) in enumerate(((0.108, 0.5), (0.117, 1.0), (0.125, 0.45), (0.138, 0.7), (0.152, 0.3)))])


def bolting_shut(steel, edge, *seeds):
    """Forward along its rails with the next shell, and home. The carrier runs on for 11 ms after the bolt has stopped."""
    block, lock = metal(steel, 260, 3200, 0.008, lean=-2.4), metal(edge, 600, 4800, 0.006, lean=-2.0)
    way = slide(0.03, seeds[0], curve(0.03, (0, 0), (0.022, 1), (0.026, 0.3), (0.03, 0)), lock, 400)
    return drive(mix(0.4,
        (SHUT - 0.026, way, 0.22),
        (SHUT, contact(0.12, seeds[0], lock, 7, 0.003, 0.0014, dry=0.2), 0.7),
        (SHUT + 0.001, contact(0.14, seeds[1], block, 8, 0.005, 0.0020, dry=0.15), 1.0),
        (SHUT + 0.011, contact(0.12, seeds[1] + 1, block, 7, 0.006, 0.0020, dry=0.15), 0.6)), 3)


def washing(seed):
    """Water close by: gone by 0.3 s."""
    return bands(0.7, seed, [
        (150, 1, -2, 0.070, 0.012), (280, 1, 1, 0.078, 0.010), (520, 1, 3, 0.080, 0.008),
        (1000, 1, 2, 0.072, 0.006), (2000, 1, -4, 0.056, 0.005), (3800, 1, -11, 0.040, 0.004),
    ])


def rolling(seed):
    """Water further away: thin and even."""
    far = bands(FIRED, seed, [
        (150, 0.8, -1, 0.26, 0.03), (270, 0.8, 2, 0.27, 0.03), (520, 0.8, 2, 0.25, 0.03),
        (1000, 0.8, -2, 0.21, 0.02), (2000, 0.8, -9, 0.16, 0.02),
    ])
    return far * curve(FIRED, (0, 1), (0.7, 1), (FIRED, 0))


def fired():
    # A blunt front, but one single jump: harder than the pump gun's burst, and with none of a rifle's crack.
    front = mix(0.12,
        (0, filt(blast(0.75, 0.05), ("lp", 5500)), 1.0),
        (0, bands(0.12, 2211, [(900, 1, 1, 0.008), (1700, 1, 2, 0.007), (3000, 1, 2, 0.005), (5000, 1, -4, 0.004)], spike=1.1), 0.5),
        (0.0036, filt(blast(0.9, 0.05), ("lp", 2500)), -0.4))  # back from the ground
    layer("Fired_front", front)
    gen = np.random.default_rng(2212)
    moments, sizes = np.sort(gen.uniform(0.0001, 0.0014, 8)), gen.uniform(0.45, 1, 8)
    pellets = mix(0.05, *[(at, shock(0.14, 0.01), size) for at, size in zip(moments, sizes)])
    layer("Fired_pellets", filt(pellets, ("lp", 7500)))

    # The seeds of blast and push are picked together from 4,000 pairs, and then the slap's from 30: their sum stands for
    # 35 ms and falls evenly, in the lows, mids and highs alike. With others it has holes.
    layer("Fired_blast", blasting(2394))
    layer("Fired_slap", slapping(2412))
    layer("Fired_thump", thump(0.2, 200, 88, 0.011, 0.032) * curve(0.2, (0, 1), (0.05, 1), (0.085, 0)))
    layer("Fired_push", pushing(2451))

    # Of 90 sets of seeds each, these are among the most even in pitch.
    layer("Fired_back", bolting_back(2895, 2822, 2914, 2815))
    layer("Fired_shell", rattling(2225, 2240))
    layer("Fired_shut", bolting_shut(2849, 2933, 2885, 2864))
    layer("Fired_weight", mix(0.4, (BACK, heft(0.12, 2236, 170, 0.012), 0.6), (SHUT, heft(0.12, 2237, 210, 0.010), 0.3)))

    # The pump gun's water, but less of it. These seeds have the smallest swells of 120 each.
    layer("Fired_near", washing(2537))
    layer("Fired_far", rolling(2682))


# ------------------------------------------------------------------ handling
#
# The pump gun's shells, but they go in past a steel gate that claps shut behind them. And the bolt of the shot: one dull slam, with the
# carrier running on 11 ms later, as in `bolting_shut`.


def hefts():
    """The knock underneath each sound, which the recordings don't have."""
    layer("ShellIn_heft", mix(0.17, (0, heft(0.08, 2261, 200, 0.008), 0.8), (0.05, heft(0.08, 2262, 260, 0.007), 0.5)))
    layer("BoltForward_heft", mix(0.3, (0, heft(0.2, 2263, 130, 0.015), 1), (0.011, heft(0.15, 2264, 170, 0.012), 0.5)))


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. K is a Model 12, O a Nova and H a Charles Daly, all pump
# shotguns. P is a PPSh, C an AK-47, D an AR-15 and W a Tikka rifle. ShellIn is heard once for each shell, every 0.55 s.
HANDLING = {
    "ShellIn": (0.17, -2, [
        ("K_3", 1.3350, 0.06, 0, -1, 0.85),  # a plastic shell, pushed in
        ("O_7", 1.6435, 0.04, 0.001, -6, 0.9),
        ("K_3", 1.9170, 0.09, 0.050, -4, 0.8),  # the gate claps shut
        ("H_3", 3.6420, 0.06, 0.0515, -4, 0.75),
    ]),
    "BoltForward": (0.3, 7, [
        ("P_8", 2.8195, 0.15, 0, 0, 0.66),  # it slams shut
        ("C_14", 1.5105, 0.15, 0.001, -3, 0.66),
        ("K_5", 1.2160, 0.15, 0.0015, -1, 0.64),
        ("D_18", 3.5050, 0.12, 0.011, -2, 0.8),  # the carrier runs on
        ("K_1", 1.0695, 0.14, 0.012, -4, 0.66),
        ("W_7", 2.9870, 0.10, 0.050, -15, 0.8),
    ]),
}


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 55), ("bell", 700, 1.5, 1.5), gain=-1), comp(-15, 2.2, attack=7, release=45, makeup=3), shape(15), limit(-1, -5)])
    p.track("Fired front", db=8.5, into=a, fx=[eq(("hp", 400), ("bell", 2600, 1.6, 5), gain=-4), shape(35)]).play("Fired_front")
    p.track("Fired pellets", db=9, into=a, fx=[eq(("hp", 1000))]).play("Fired_pellets")
    p.track("Fired blast", db=0, into=a, fx=[shape(20)]).play("Fired_blast")
    p.track("Fired slap", db=-5, into=a, fx=[shape(20)]).play("Fired_slap")
    p.track("Fired thump", db=-2, into=a, fx=[warm(40), eq(("lp", 400))]).play("Fired_thump")
    p.track("Fired push", db=1, into=a, fx=[warm(30), eq(("lp", 600))]).play("Fired_push")
    p.track("Fired bolt back", db=-10, into=a, fx=[eq(("hp", 180), ("lp", 4500))]).play("Fired_back")
    p.track("Fired shell", db=-9.5, into=a, fx=[eq(("hp", 800), ("lp", 7000))]).play("Fired_shell")
    p.track("Fired bolt shut", db=-13.5, into=a, fx=[eq(("hp", 260), ("lp", 5000))]).play("Fired_shut")
    p.track("Fired weight", db=-15, into=a).play("Fired_weight")
    p.track("Fired near", db=-10, into=a, fx=[eq(("hp", 100), ("lp", 4500))]).play("Fired_near", 0.012)
    p.track("Fired far", db=-22, into=a, fx=[eq(("hp", 100), ("lp", 2800))]).play("Fired_far", 0.03)
    space = p.track("Fired space", db=-10, into=a, fx=[echoes((39, -8, 2800), (63, -11, 2200), (134, -16, 1700)), reverb(-4, 42, 72, dry=-5, hp=130, lp=3800)])
    for t in p.tracks[1:5]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)

    p.handling(2, HANDLING, tone=[("bell", 300, 1.5, 3), ("bell", 750, 1.5, 2), ("high", 4500, -7)])
    p.write()


if __name__ == "__main__":
    fired()
    hefts()
    if "layers" not in sys.argv:
        project()

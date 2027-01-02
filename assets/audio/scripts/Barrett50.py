"""Barrett .50: a violent crack, and right behind it a boom that pushes on the chest. Then one dull clunk of
heavy steel, and the longest, lowest roll over the water of all.

It is loud in a different way from the Kar98. That one stays bright while it tears on. Here the brightness is gone
after 15 ms, and what goes on is pressure, from 35 to 350 Hz. Small speakers play nothing below 120 Hz, so the thump
is also there as overtones of itself. The barrel and bolt slam back at 0.17 s, once the blast is out of the way. The
shot is at 0 s in the project. Handling sounds go from 4 s on, a second apart.

    python3 assets/audio/scripts/Barrett50.py           # layers and project
    python3 assets/audio/scripts/Barrett50.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "Barrett50"
FIRED = 2.7  # seconds
SLAM = 0.170  # when the barrel and bolt reach the back


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def fired():
    # The widest bullet of all: a long shock wave, and hard noise for no longer than that.
    crack = mix(0.15,
        (0, shock(0.55, 0.01), 1.0),
        (0, bands(0.15, 1011, [(1400, 1, 2, 0.007), (2700, 1, 3, 0.006), (5000, 1, 3, 0.005), (9500, 1, 0, 0.0035)], spike=1.3), 0.55),
        (0.0041, shock(0.5, 0.01), -0.45))  # back from the ground
    layer("Fired_crack", crack)

    # The brake throws the gas out sideways, back past the shooter: a hard, short gust.
    brake = bands(0.3, 1012, [(600, 1, 1, 0.040), (1100, 1, 2, 0.034), (2100, 1, 1, 0.026), (4200, 1, -3, 0.017)], spike=1.0)
    layer("Fired_brake", drive(brake, 3) * fall(0.3, 0.050, 0.0006, 0.006))

    # About five times the Kar98's powder: the gas pushes for longer, and lower.
    # The seeds of this, the boom and the chest are picked together, so that their sum swells once, at
    # 45 ms, and falls evenly. With others it dips and comes back, like a second thump.
    gas = bands(0.9, 1061, [
        (70, 1.2, -2, 0.14, 0.002), (130, 1.2, 2, 0.14, 0.001), (230, 1.2, 5, 0.13, 0.0008),
        (400, 1.2, 4, 0.11, 0.0005), (760, 1.2, 1, 0.085), (1500, 1.2, -3, 0.055), (3200, 1, -9, 0.03),
    ], spike=1.0)
    layer("Fired_blast", mix(0.9, (0, blast(1.3, 0.9), 0.5), (0, drive(gas, 3) * fall(0.9, 0.095, 0, 0.030), 1)))

    # The pressure wave swells behind the crack, and falls from the chest down to the floor. As a tone it is short:
    # a long one is a bass drum from a dance track. Noise around the same pitches goes on in its place.
    layer("Fired_wave", thump(0.5, 135, 46, 0.035, 0.060, 0.006) * curve(0.5, (0, 1), (0.25, 1), (0.4, 0)))
    boom = bands(0.9, 1219, [(50, 1.6, 0, 0.13), (72, 1.6, 2, 0.12), (105, 1.6, 1, 0.10)], spike=1.0)
    layer("Fired_boom", drive(boom, 2) * fall(0.9, 0.105, 0.010, 0.03))
    # The same wave bent out of shape until it has overtones, with enough noise in it that they aren't a note.
    wave = thump(0.7, 128, 46, 0.045, 0.11, 0.007) * (1 + 0.5 * level(filt(noise(0.7, 1015), ("lp", 90), ("lp", 90))))
    dust = bands(0.7, 1175, [(140, 1.5, 0, 0.14), (200, 1.5, 2, 0.12), (290, 1.5, 2, 0.10)], spike=1.0)
    layer("Fired_chest", drive(0.7 * level(wave) + level(dust), 4) * fall(0.7, 0.070, 0.006, 0.02))

    # The barrel and bolt, several kilos of steel, reach the end of their travel: big, soft-edged and dead. One slam.
    # Most seeds have a second bump 30 ms later. These fall evenly.
    block = metal(1021, 190, 2600, 0.024, lean=-3, sec=0.2)
    edge = metal(1022, 700, 4200, 0.012, lean=-2.5)
    layer("Fired_slam", mix(0.45,
        (SLAM, contact(0.22, 1346, block, 7, 0.005, 0.0024, dry=0.1), 1.0),
        (SLAM + 0.001, contact(0.10, 1032, edge, 6, 0.004, 0.0012, dry=0.2), 0.45),
        (SLAM + 0.019, contact(0.20, 1446, block, 5, 0.006, 0.0020, dry=0.1), 0.25)))
    layer("Fired_weight", mix(0.45, (SLAM, heft(0.2, 1409, 120, 0.028), 1.0)))

    # Open water: first the wash from close by, and then the low roll from ever further away.
    near = bands(1.4, 1323, [
        (80, 1, 1, 0.20, 0.02), (160, 1, 3, 0.20, 0.018), (320, 1, 3, 0.18, 0.015),
        (650, 1, 1, 0.15, 0.012), (1300, 1, -3, 0.12, 0.009), (2700, 1, -9, 0.08, 0.006),
    ])
    layer("Fired_near", near)
    # This seed is the most even of ninety. With others it swells again at 1 s, like a second shot far away.
    far = bands(FIRED, 1206, [
        (75, 0.9, 1, 0.62, 0.05), (150, 0.8, 3, 0.60, 0.05), (300, 0.8, 2, 0.52, 0.04),
        (600, 0.8, -3, 0.42, 0.03), (1200, 0.8, -9, 0.32, 0.03),
    ])
    layer("Fired_far", far * lumps(FIRED, 1043, 4, 0.7) * curve(FIRED, (0, 1), (2.0, 1), (FIRED, 0)))


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 28), ("bell", 62, 1.2, 1), ("bell", 190, 1, -1), ("bell", 3000, 1.4, 2.5), gain=-1), comp(-12, 1.7, attack=6, release=60, makeup=3), shape(12), limit(-1, -6)])
    p.track("Fired crack", db=10, into=a, fx=[eq(("hp", 600), ("high", 4500, 3), gain=-3), shape(15)]).play("Fired_crack")
    p.track("Fired brake", db=1, into=a, fx=[eq(("hp", 400))]).play("Fired_brake")
    p.track("Fired blast", db=0, into=a, fx=[shape(6)]).play("Fired_blast")
    p.track("Fired wave", db=-3.5, into=a, fx=[warm(30), eq(("lp", 300))]).play("Fired_wave")
    p.track("Fired boom", db=-5, into=a, fx=[warm(30), eq(("lp", 250))]).play("Fired_boom")
    p.track("Fired chest", db=-0.5, into=a, fx=[warm(30), eq(("hp", 110), ("lp", 700))]).play("Fired_chest")
    p.track("Fired slam", db=-9.5, into=a, fx=[eq(("hp", 150), ("lp", 2400))]).play("Fired_slam")
    p.track("Fired weight", db=-8.5, into=a).play("Fired_weight")
    p.track("Fired near", db=-8.5, into=a, fx=[eq(("hp", 45), ("low", 160, 2), ("lp", 4500))]).play("Fired_near", 0.02)
    p.track("Fired far", db=-16, into=a, fx=[eq(("hp", 45), ("lp", 2200))]).play("Fired_far", 0.05)
    space = p.track("Fired space", db=-8, into=a, fx=[echoes((71, -6, 2400), (113, -9, 1900), (263, -14, 1300), (391, -17, 1000)), reverb(-3, 65, 65, dry=-5, hp=90, lp=3200)])
    for t in p.tracks[1:4]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)
    p.write()


fired()
if "layers" not in sys.argv:
    project()

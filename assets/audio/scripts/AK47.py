"""AK47: a rough, woody bark, and the dry steel clatter of its action.

It fires every 0.12 s and each shot cuts off the one before, so all that matters is in the first
0.12 s. The shot is at 0 s in the project.

Its handling sounds are made in two ways, to pick one:
    H1, from 2 s    all numbers: dense noise shaped after recordings of a real AK-47
    H2, from 7 s    recordings of real guns, cut and layered. ../SOURCES.md says where they are from

    python3 assets/audio/scripts/AK47.py           # layers and project
    python3 assets/audio/scripts/AK47.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "AK47"
FIRED = 0.85  # seconds
SOUNDS = {"MagOut": 0.28, "MagIn": 0.28, "BoltBack": 0.16, "BoltForward": 0.3}
STARTS = {"H1": 2, "H2": 7}


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


def places(version):
    """Where each sound starts in the project, a second apart."""
    return {sound: STARTS[version] + i for i, sound in enumerate(SOUNDS)}


# ------------------------------------------------------------------ the shot


def fired():
    # The bullet's shock wave, then the gas behind it. Loudest in the first 2 ms.
    crack = mix(0.12,
        (0, shock(0.35, 0.01), 1.0),
        (0, bands(0.12, 11, [(2600, 1, 0, 0.010), (5200, 1, 2, 0.008), (9500, 1, 0, 0.006)], spike=1.6), 0.34),
        (0, bands(0.12, 21, [(2400, 1, 0, 0.032), (4800, 1, 0, 0.026), (9000, 1, -3, 0.018)], spike=1.3), 0.09),
        (0.0016, shock(0.3, 0.01), -0.45))  # back from the ground
    layer("Fired_crack", crack)

    gas = bands(0.3, 12, [
        (110, 1.2, -2, 0.038, 0.001), (220, 1.2, 1, 0.036, 0.0007), (430, 1.2, 3, 0.032, 0.0005),
        (850, 1.2, 3, 0.029, 0.0003), (1700, 1.2, 1, 0.026), (3400, 1.2, -2, 0.021), (7000, 1, -7, 0.015),
    ], spike=1.35)
    layer("Fired_blast", mix(0.3, (0, blast(0.7, 0.3), 4), (0, gas, 1)))

    # What makes it an AK: a throaty rattle around 300 to 1,200 Hz, pushed until it breaks up.
    throat = bands(0.25, 13, [(330, 5, -1, 1), (540, 5, 1, 1), (830, 5, 2, 1), (1290, 5, 0, 1)], spike=1.2)
    t = times(0.25)
    layer("Fired_bark", drive(throat * (1 + 0.5 * np.sin(2 * np.pi * 95 * t)), 4) * fall(0.25, 0.030, 0.0005))

    layer("Fired_thump", thump(0.3, 190, 70, 0.014, 0.032))

    # The bolt carrier hits the back of the receiver, and slams shut again just before the next shot.
    layer("Fired_action", mix(0.3,
        (0.004, hit(0.1, "sheet", 1150, 14, 0.1), 0.35),
        (0.036, hit(0.15, "steel", 820, 15, 0.1, tau=0.6), 0.8),
        (0.041, hit(0.15, "sheet", 1500, 16, 0.08), 0.5),
        (0.084, hit(0.2, "steel", 1060, 17, 0.07, tau=0.7), 1.0),
        (0.091, hit(0.15, "sheet", 1900, 18, 0.06), 0.4)))

    # Open water and low walls: a dull wash that comes back in lumps.
    wash = bands(0.85, 19, [
        (110, 1, 0, 0.17, 0.012), (230, 1, 2, 0.17, 0.010), (480, 1, 2, 0.15, 0.008),
        (1000, 1, 0, 0.12, 0.006), (2200, 1, -5, 0.09, 0.005), (4500, 1, -12, 0.06, 0.004),
    ])
    layer("Fired_tail", wash * lumps(0.85, 20, 28, 3.5))


# ------------------------------------------------------------------ handling, from numbers
#
# The times between contacts, their levels and how fast they fade are those of the recordings in H2.
# The markers are at the moment of contact, so each sound starts with its first hit.


def handling():
    # Three spots of each piece, as no two taps land in the same place.
    thin = [metal(s, 1000, 14000, 0.004, lean=0.5) for s in (101, 102, 103)]  # catches, pins and levers
    sheet = [metal(s, 500, 11000, 0.007, lean=-1.2) for s in (104, 105, 106)]  # the magazine: hollow, and held in a hand
    block = [metal(s, 420, 12000, 0.007, lean=-0.4) for s in (107, 108, 109)]  # the bolt carrier inside the receiver

    # The catch snaps open, the magazine drags as it rocks forward, and its front edge comes free.
    layer("H1_MagOut_hits", mix(0.28,
        (0, contact(0.1, 1, thin[1], 4, 0.002, 0.0007), 1.0),
        (0.0015, contact(0.1, 2, sheet[2], 5, 0.005), 0.45),
        (0.024, contact(0.06, 3, sheet[0], 4, 0.004), 0.16),
        (0.052, contact(0.06, 4, sheet[1], 5, 0.006), 0.22),
        (0.098, contact(0.12, 5, sheet[2], 9, 0.007, 0.002), 0.60),
        (0.117, contact(0.1, 6, sheet[0], 6, 0.005, 0.0015), 0.38),
        (0.146, contact(0.1, 7, thin[1], 5, 0.006), 0.13),
        (0.171, contact(0.08, 8, sheet[2], 5, 0.008), 0.10)))
    layer("H1_MagOut_slide", slide(0.2, 9, curve(0.2, (0, 0.1), (0.03, 0.5), (0.09, 1), (0.12, 0.45), (0.2, 0)), sheet[0], 120))
    layer("H1_MagOut_heft", mix(0.28, (0, heft(0.08, 10, 190, 0.006), 0.35), (0.099, heft(0.12, 11, 150, 0.011), 1)))

    # Its front edge hooks in, it grinds back along the well, and the catch snaps over it.
    layer("H1_MagIn_hits", mix(0.28,
        (0, contact(0.1, 21, sheet[0], 7, 0.005, 0.0018), 0.55),
        (0.013, contact(0.08, 22, sheet[1], 5, 0.005), 0.28),
        (0.034, contact(0.06, 23, sheet[2], 4, 0.004), 0.14),
        (0.060, contact(0.12, 24, thin[0], 4, 0.0015, 0.0006), 1.0),
        (0.061, contact(0.14, 25, block[1], 9, 0.006, 0.0015), 0.75),
        (0.076, contact(0.1, 26, sheet[2], 6, 0.006), 0.26),
        (0.103, contact(0.08, 27, sheet[0], 5, 0.008), 0.09),
        (0.137, contact(0.08, 28, thin[1], 4, 0.007), 0.05)))
    layer("H1_MagIn_slide", slide(0.075, 29, curve(0.075, (0, 0.25), (0.02, 0.4), (0.055, 1), (0.062, 0.2), (0.075, 0)), sheet[0], 140))
    layer("H1_MagIn_heft", mix(0.28, (0, heft(0.08, 30, 200, 0.007), 0.5), (0.061, heft(0.14, 31, 140, 0.013), 1)))

    # The carrier hits the back. The hand lets go after 0.06 s, and it runs forward over the magazine.
    layer("H1_BoltBack_hits", mix(0.16,
        (0, contact(0.12, 41, block[2], 8, 0.004, 0.0012), 1.0),
        (0.0045, contact(0.1, 42, thin[0], 5, 0.004), 0.55),
        (0.017, contact(0.08, 43, block[1], 6, 0.006), 0.30),
        (0.039, contact(0.06, 44, thin[2], 4, 0.005), 0.12),
        (0.073, contact(0.05, 45, block[0], 5, 0.006), 0.14),
        (0.096, contact(0.05, 46, block[1], 6, 0.006), 0.20)))
    layer("H1_BoltBack_slide", slide(0.13, 47, curve(0.13, (0, 0.2), (0.03, 0.1), (0.055, 0.1), (0.118, 1), (0.13, 0)), block[0], 150))
    layer("H1_BoltBack_heft", heft(0.12, 48, 170, 0.010))

    # It slams shut, the loudest of the four. The bolt turns into its lock, and the handle rattles.
    layer("H1_BoltForward_hits", mix(0.3,
        (0, contact(0.16, 61, block[1], 12, 0.005, 0.0015), 1.0),
        (0.0008, contact(0.12, 62, thin[2], 6, 0.003, 0.0007), 0.8),
        (0.009, contact(0.12, 63, block[0], 8, 0.005, 0.0012), 0.5),
        (0.024, contact(0.1, 64, block[1], 6, 0.007), 0.22),
        (0.047, contact(0.1, 65, thin[2], 6, 0.008), 0.11),
        (0.083, contact(0.1, 66, block[0], 5, 0.010), 0.05)))
    layer("H1_BoltForward_heft", heft(0.2, 67, 130, 0.015))


# ------------------------------------------------------------------ handling, from recordings
#
# (recording, seconds into it, seconds to play, where in the sound, dB, speed). Below speed 1 it's
# deeper, for a heavier gun than was recorded. All were recorded close, and peak at about -3 dB.
# C is an AK-47, D an AR-15, G a Carl Gustav M45, P a PPSh and U an SKS: see fetch.py.

CUTS = {
    "MagOut": [
        ("C_11", 0.2985, 0.15, 0, 0, 1),  # its own catch
        ("G_9", 0.5145, 0.05, 0.018, 4, 0.9),  # drags
        ("C_11", 0.4605, 0.14, 0.088, 15, 0.95),  # and comes free of the front hook
        ("D_5", 1.3455, 0.10, 0.094, -7, 0.72),
        ("D_5", 1.5765, 0.11, 0.139, -16, 0.8),
    ],
    "MagIn": [
        ("D_4", 0.9535, 0.06, 0, 1, 0.72),  # the front edge finds its hook
        ("C_10", 0.2155, 0.06, 0.002, 14, 1),
        ("C_10", 0.3065, 0.20, 0.060, 0, 1),  # its own catch
        ("G_8", 0.5205, 0.15, 0.0615, -3, 0.78),
        ("P_6", 0.5445, 0.15, 0.063, -6, 0.85),
    ],
    "BoltBack": [
        ("C_0", 0.4545, 0.10, 0, 0, 1),  # it hits the back
        ("C_12", 0.3605, 0.10, 0.0012, 1, 0.88),
        ("U_3", 0.5995, 0.09, 0.004, -5, 0.8),
        ("C_13", 0.1470, 0.0665, 0.053, 2, 1),  # runs forward, up to the slam
        ("C_1", 0.2900, 0.0590, 0.060, 0, 0.95),
    ],
    "BoltForward": [
        ("C_1", 0.3505, 0.28, 0, -2, 0.94),  # it slams shut
        ("C_13", 0.2145, 0.28, 0.0015, 1, 0.78),
        ("U_2", 0.8135, 0.20, 0.003, -2, 0.72),
        ("C_14", 0.5040, 0.055, 0.046, -6, 0.9),  # the handle rattles
    ],
}


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 40), ("bell", 2800, 1.5, 2)), comp(-14, 2.5, attack=6, release=60, makeup=3), shape(25), limit(-1, -3)])
    p.track("Fired crack", db=2, into=a, fx=[eq(("hp", 700), ("high", 7000, 2))]).play("Fired_crack")
    p.track("Fired blast", db=-1, into=a, fx=[shape(35)]).play("Fired_blast")
    p.track("Fired bark", db=-5, into=a, fx=[warm(50), eq(("hp", 200), ("bell", 700, 1, 3))]).play("Fired_bark")
    p.track("Fired thump", db=-6, into=a, fx=[warm(40), eq(("lp", 400))]).play("Fired_thump")
    action = p.track("Fired action", db=-8, into=a, fx=[eq(("hp", 500), ("bell", 3200, 1, 3))]).play("Fired_action")
    tail = p.track("Fired tail", db=-10, into=a, fx=[eq(("hp", 70), ("lp", 5000))]).play("Fired_tail", 0.012)
    space = p.track("Fired space", db=-3, into=a, fx=[echoes((43, -4, 3500), (88, -7, 2500), (151, -9, 1800), (236, -12, 1200)), reverb(-3, 42, 70, dry=-3, hp=120, lp=5000)])
    for t in p.tracks[1:4]:
        t.send(space, -6)

    p.region("Fired", 0, FIRED)

    # Close to dry: these are heard at a third of the shot's level, so the quiet parts are brought up.
    h1 = p.track("H1 synthesized", fx=[eq(("hp", 90), ("bell", 260, 1.2, 2), ("high", 7500, -2)), comp(-18, 2.5, attack=1.5, release=40, makeup=5), warm(20), clip(-3, -1), limit(-1)])
    tracks = {
        "hits": p.track("H1 hits", db=0, into=h1),
        "slide": p.track("H1 slide", db=-13, into=h1, fx=[eq(("hp", 500))]),
        "heft": p.track("H1 heft", db=-12, into=h1),
    }
    for sound, start in places("H1").items():
        for kind, track in tracks.items():
            if (SRC / NAME / "Media" / f"H1_{sound}_{kind}.wav").exists():
                track.play(f"H1_{sound}_{kind}", start)
        p.region(f"H1_{sound}", start, start + SOUNDS[sound])

    h2 = p.track("H2 recorded", fx=[eq(("hp", 90), ("bell", 300, 1.5, 3), ("high", 7000, -4)), comp(-20, 3, attack=1.5, release=50, makeup=6), warm(20), clip(-3, -1), limit(-1)])
    tracks = [p.track(f"H2 recording {i + 1}", db=-3, into=h2) for i in range(5)]
    weight = p.track("H2 heft", db=-12, into=h2)
    for sound, start in places("H2").items():
        for track, (recording, cut, sec, at, gain, speed) in zip(tracks, CUTS[sound]):
            track.play(f"rec_{recording}", start + at, gain, start=cut, sec=sec, rate=speed, fade=0.0005, out=min(0.03, sec / 4))
        weight.play(f"H1_{sound}_heft", start, 4 if sound == "BoltForward" else 0)
        p.region(f"H2_{sound}", start, start + SOUNDS[sound])
    p.write()


fired()
handling()
if "layers" not in sys.argv:
    project()

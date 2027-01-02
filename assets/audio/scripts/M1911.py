"""M1911: a round, fat pop with a push behind it, and a heavy steel slide that slams back and home again.

A .45 is a wide, slow bullet, slower than sound. So there is no shock wave as the rifles have: the front is the gas
alone, hard but rounded off, with little above 4 kHz. The barrel is as long as a hand, and the blast is over as soon as
it's out: nothing but the slide and a thin tail after 0.1 s. The shot is at 0 s in the project. Handling sounds go from
2 s on, a second apart.

    python3 assets/audio/scripts/M1911.py           # layers and project
    python3 assets/audio/scripts/M1911.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "M1911"
FIRED = 0.75  # seconds
BACK, HOME = 0.045, 0.086  # when the slide hits the frame, and when it's home again


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def fired():
    # A jump in pressure, wider than any bullet's shock wave and with its corner taken off.
    front = mix(0.12,
        (0, filt(blast(1.1, 0.12), ("lp", 5000)), 1.0),
        (0, bands(0.12, 1911, [(650, 1, 1, 0.009), (1200, 1, 2, 0.008), (2100, 1, 1, 0.006), (3600, 1, -3, 0.004)], spike=1.3), 0.34),
        (0.0032, filt(blast(1.0, 0.1), ("lp", 2200)), -0.4))  # back from the ground
    layer("Fired_front", front)

    # Held for a moment, then gone: that's the pop. A rifle's blast fades more slowly than this.
    gas = bands(0.25, 1912, [
        (140, 1.2, -1, 1), (250, 1.2, 2, 1), (430, 1.2, 4, 1), (760, 1.2, 3, 1),
        (1300, 1.2, 2, 1), (2300, 1.2, -1.5, 1), (4000, 1.2, -10, 1),
    ], spike=1.1)
    layer("Fired_blast", mix(0.25, (0, blast(1.0, 0.25), 1.0), (0, drive(gas, 2.5) * fall(0.25, 0.012, 0.0004, 0.010), 1)))

    # The roundness: one short, falling knock in the middle, with noise at the same pitches so that it isn't a note.
    knock = bands(0.2, 1913, [(260, 2, 0, 1), (380, 2, 2, 1), (560, 2, 0, 1)], spike=1.0)
    layer("Fired_pop", mix(0.2, (0, thump(0.2, 520, 190, 0.007, 0.013), 0.8), (0, drive(knock, 2) * fall(0.2, 0.014, 0.0008, 0.008), 1)))

    # The push, into two hands and no shoulder: it's out of the way before the slide is home.
    push = bands(0.2, 1914, [(110, 1.5, -1, 1), (160, 1.5, 2, 1), (230, 1.5, 1, 1)], spike=1.0)
    layer("Fired_push", drive(push, 2) * curve(0.2, (0, 0), (0.004, 1), (0.018, 0.9), (0.034, 0.25), (0.055, 0)))
    layer("Fired_thump", thump(0.2, 220, 102, 0.010, 0.018) * curve(0.2, (0, 1), (0.035, 1), (0.065, 0)))

    # A pound of steel stops against the frame: low and dead. Coming home it locks around the barrel: tighter and
    # a little brighter. Few touches, close together, and no edge that could ring. Of 60 sets of seeds, these are among
    # the most even in pitch.
    block = [metal(s, 300, 5000, 0.006, lean=-2.2) for s in (19182, 19135)]
    lock = [metal(s, 700, 6000, 0.005, lean=-2.0) for s in (19117, 19134)]
    layer("Fired_back", mix(0.2,
        (BACK, contact(0.1, 19125, block[0], 6, 0.0025, 0.0016, dry=0.2), 1.0),
        (BACK + 0.0015, contact(0.08, 19131, lock[0], 4, 0.002, 0.001, dry=0.2), 0.4)))
    layer("Fired_home", mix(0.25,
        (HOME, contact(0.1, 19171, lock[1], 6, 0.002, 0.0012, dry=0.2), 1.0),
        (HOME + 0.001, contact(0.1, 19145, block[1], 6, 0.003, 0.0016, dry=0.2), 0.9),
        (HOME + 0.013, contact(0.06, 1935, lock[0], 4, 0.004, dry=0.2), 0.18)))
    layer("Fired_weight", mix(0.25, (BACK, heft(0.1, 1941, 170, 0.010), 1.0), (HOME, heft(0.1, 1942, 210, 0.008), 0.7)))

    # Open water and low walls. A pistol sends little out there: dull, and soon gone.
    wash = bands(FIRED, 1951, [
        (130, 1, -1, 0.11, 0.012), (260, 1, 2, 0.12, 0.010), (520, 1, 2, 0.11, 0.008),
        (1000, 1, 0, 0.09, 0.006), (2000, 1, -6, 0.065, 0.005), (3800, 1, -14, 0.045, 0.004),
    ])
    layer("Fired_tail", wash * lumps(FIRED, 1952, 14, 1.5))


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    a = p.track("FIRED", fx=[eq(("hp", 50), ("bell", 300, 1.2, 1), ("high", 5000, -3)), comp(-14, 2.2, attack=7, release=30, makeup=3), shape(15), limit(-1, -4)])
    p.track("Fired front", db=3, into=a, fx=[eq(("hp", 350))]).play("Fired_front")
    p.track("Fired blast", db=-1, into=a, fx=[shape(20)]).play("Fired_blast")
    p.track("Fired pop", db=-2, into=a, fx=[warm(30), eq(("hp", 120))]).play("Fired_pop")
    p.track("Fired push", db=-6, into=a, fx=[warm(30), eq(("lp", 400))]).play("Fired_push")
    p.track("Fired thump", db=-4, into=a, fx=[warm(40), eq(("lp", 400))]).play("Fired_thump")
    p.track("Fired slide back", db=-7, into=a, fx=[eq(("hp", 250), ("lp", 5000))]).play("Fired_back")
    p.track("Fired slide home", db=-14, into=a, fx=[eq(("hp", 300), ("lp", 6000))]).play("Fired_home")
    p.track("Fired weight", db=-13, into=a).play("Fired_weight")
    p.track("Fired tail", db=-17, into=a, fx=[eq(("hp", 90), ("lp", 4000))]).play("Fired_tail", 0.012)
    space = p.track("Fired space", db=-8, into=a, fx=[echoes((62, -9, 2800), (127, -16, 2000), (203, -19, 1500)), reverb(-5, 42, 75, dry=-4, hp=130, lp=4000)])
    for t in p.tracks[1:4]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)
    p.write()


fired()
if "layers" not in sys.argv:
    project()

"""M240: a hard, full punch, a two-part "ka-chunk" of heavy steel, and a belt of rounds rattling all the way through.

A full-power 7.62 round every 0.1 s, in bursts of 30 and more, so it is heard as a rhythm: each shot has to be
over, lows first, before the next. Low notes are gone by 0.06 s. What fills the rest is not boom, as in the RPK, but
the bolt and the belt. Shots are all the same file, so nothing in there is loud or clear enough to be counted.

The shot is at 0 s in the project. Handling sounds go from 2 s on, a second apart: recordings of real guns, cut and
layered. ../SOURCES.md says where they are from.

    python3 assets/audio/scripts/M240.py           # layers and project
    python3 assets/audio/scripts/M240.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "M240"
FIRED = 1.0  # seconds
KA, CHUNK = 0.043, 0.066  # when the bolt hits the back, and when it has fed the next round


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def fired():
    # A bigger bullet than the RPK's with more powder behind it: a wider shock wave, and a harder first 5 ms.
    crack = mix(0.1,
        (0, shock(0.46, 0.01), 1.0),
        (0, bands(0.1, 1511, [(1300, 1, 2, 0.008), (2400, 1, 2, 0.007), (4300, 1, 0, 0.005), (8000, 1, -4, 0.003)], spike=1.3), 0.50),
        (0.0031, shock(0.42, 0.01), -0.45))  # back from the ground
    layer("Fired_crack", crack)

    # Driven first and faded after, so that it is dense for 25 ms and then drops, instead of trailing off.
    gas = bands(0.25, 1705, [
        (120, 1.2, 0, 0.1), (210, 1.2, 3, 0.1), (370, 1.2, 4, 0.1), (680, 1.2, 2, 0.08),
        (1250, 1.2, 1, 0.06), (2300, 1.2, -1, 0.04), (4500, 1, -7, 0.02),
    ], spike=1.1)
    layer("Fired_blast", mix(0.25, (0, blast(1.1, 0.25), 1.2), (0, drive(gas, 3) * fall(0.25, 0.011, 0.0004, 0.023), 1)))

    # The heavy barrel: a fist at 80 to 250 Hz that lets go at once. Of 400 seeds, this one adds up best with the blast and
    # the thump: with others there are holes in the low notes.
    layer("Fired_thump", thump(0.2, 185, 76, 0.011, 0.024) * curve(0.2, (0, 1), (0.045, 1), (0.068, 0)))
    barrel = bands(0.2, 3127, [(95, 1.8, 2, 1), (145, 1.8, 2, 1), (230, 1.8, 1, 1)], spike=1.0)
    layer("Fired_barrel", drive(barrel, 2.5) * fall(0.2, 0.013, 0.003, 0.020) * curve(0.2, (0, 1), (0.05, 1), (0.075, 0)))

    # The bolt and its carrier, over a kilo: into the buffer, then forward again with a round from the belt. Both are
    # dense clusters of dull contacts, as a hard hit this loud would pass for another shot. The first is the lighter one.
    # The seeds are the densest of 150, with one bump and no pitch.
    block = lambda seed: metal(seed, 230, 3600, 0.011, lean=-3.2)
    plate = lambda seed: metal(seed, 700, 4200, 0.006, lean=-2.0)
    layer("Fired_ka", mix(0.25,
        (KA, contact(0.1, 2457, plate(2607), 8, 0.004, 0.0014, dry=0.15), 0.7),
        (KA + 0.001, contact(0.08, 7457, block(7607), 8, 0.004, 0.0020, dry=0.1), 0.8)))
    layer("Fired_chunk", mix(0.25,
        (CHUNK, contact(0.1, 2052, block(2202), 12, 0.0045, 0.0026, dry=0.1), 1.0),
        (CHUNK + 0.003, contact(0.08, 7052, plate(7202), 8, 0.005, 0.0012, dry=0.15), 0.55),
        (CHUNK + 0.012, contact(0.08, 8052, block(8202), 7, 0.005, 0.0022, dry=0.1), 0.3)))
    layer("Fired_weight", mix(0.25, (KA, heft(0.08, 1536, 260, 0.007), 0.5), (CHUNK, heft(0.08, 1537, 230, 0.008), 1.0)))

    # The belt: links and brass knocking against each other, held by a hand and by their own weight, so each
    # touch is dead at once. Many, tiny, and never evenly apart. After the last shot it swings and comes to rest.
    # Of 300 seeds this one has no touch that sticks out, which would be heard as a tick ten times a second.
    links = [metal(seed, 1100, 7000, 0.0035, lean=-1.2) for seed in range(1541, 1549)]
    touches = [contact(0.05, 1570 + i, links[i % 8], 2 + i // 8, 0.003, 0.0007, dry=0.5) for i in range(32)]
    gen, belt, at = np.random.default_rng(4047), [], 0.009
    while at < 0.42:
        # None where a burst cuts the shot off, or each new one would start with a click.
        if 0.091 < at < 0.104:
            at += 0.013
        late = max(at - 0.1, 0)
        size = gen.uniform(0.35, 1.0) * np.exp(-late / 0.085) * (0.6 if late else 1)
        link, kind = gen.integers(8), gen.integers(4)
        belt.append((at, touches[kind * 8 + link], size))
        at += gen.exponential(0.0045 + late * 0.05) + 0.0015
    # It is pulled along while the bolt moves, and quiet for a moment before the next shot.
    layer("Fired_belt", mix(0.5, *belt) * curve(0.5, (0, 0.6), (0.03, 1), (0.072, 1), (0.090, 0.4), (0.12, 0.6), (0.5, 0.6)))
    layer("Fired_drag", slide(0.3, 1552, curve(0.3, (0, 0.3), (0.02, 1), (0.09, 0.9), (0.14, 0.4), (0.3, 0)), links[0], 260))

    # Open water and low walls. It swells only after the gap, so that a burst stays dry and its last shot
    # rolls off. The seed is the most even of 300: with others the lows come back at 0.23 s.
    wash = bands(FIRED, 5111, [
        (120, 1, 0, 0.16, 0.05), (240, 1, 2, 0.16, 0.05), (480, 1, 2, 0.14, 0.04),
        (980, 1, -1, 0.11, 0.03), (2000, 1, -7, 0.08, 0.02), (4000, 1, -14, 0.05, 0.02),
    ])
    layer("Fired_tail", wash * lumps(FIRED, 1562, 14, 1.0))


# ------------------------------------------------------------------ handling
#
# No recording has a belt-fed gun, but they do have what it's made of: bolts shutting, steel magazines and the hinged steel
# plates under old rifles for the cover, and brass rounds touching steel for the belt. Between the RPK and the Barrett50 in size.
# No stocks, AR-15 magazines or shotgun shells: those are plastic, and made the cover sound like it. What is steel: an edge at 2 to 5 kHz in the
# first 20 ms, over a heavy body, and then many faint pitches that die together within 0.1 s.
# Three markers are at the end of a movement (CoverOpen, MagIn, CoverClosed), so those start with the blow. The belt has no
# markers: it is lifted out 0.28 to 0.52 s after CoverOpen, and laid in 0.2 to 0.48 s after MagIn.


def hefts():
    """The knock underneath each sound, which the recordings don't have."""
    layer("CoverOpen_heft", heft(0.2, 1610, 165, 0.012))
    layer("MagOut_heft", mix(0.42, (0, heft(0.1, 1611, 145, 0.010), 0.45), (0.135, heft(0.2, 1612, 120, 0.018), 1)))
    layer("MagIn_heft", mix(0.4, (0, heft(0.25, 1613, 112, 0.019), 1), (0.046, heft(0.12, 1614, 140, 0.012), 0.3)))
    layer("CoverClosed_heft", mix(0.3, (0, heft(0.25, 1615, 112, 0.021), 1)))
    layer("BoltBack_heft", heft(0.16, 1616, 115, 0.017))
    layer("BoltForward_heft", heft(0.3, 1617, 95, 0.025))


# Brass rounds touching steel, or each other: (recording, second, its peak in dB). None has more than 22% at one pitch.
BRASS = [
    ("B_0", 1.8920, -18.3), ("B_0", 5.6680, -24.4), ("B_0", 7.4300, -16.2), ("B_0", 8.1050, -20.8), ("C_15", 1.0740, -26.8),
    ("M_1", 4.0210, -11.0), ("M_1", 4.0460, -24.2), ("M_1", 6.1730, -14.8), ("M_1", 6.5190, -14.9),
]


def links(at, sec, touches, gain, seed):
    """The belt on the move, as cuts: one soft run that swells and fades, not single ticks. None is over `gain` dB."""
    gen, cuts, last = np.random.default_rng(seed), [], None
    for i in range(touches):
        k = gen.choice([k for k in range(len(BRASS)) if k != last])
        recording, cut, peak = BRASS[k]
        when = at + sec * (i + gen.uniform(0, 0.8)) / touches
        swell = 6 * (2 * (i + 0.5) / touches - 1) ** 2
        cuts.append((recording, cut, 0.07, round(when, 4), round(gain - peak - swell - gen.uniform(0, 4), 1), round(0.68 * gen.uniform(0.9, 1.1), 3)))
        last = k
    return cuts


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. B is an M1917, C an AK-47, D an AR-15 (its bolt), G a Carl
# Gustav, I a Marlin, K a Model 12, M a Mosin Nagant, P a PPSh, T a Savage, U an SKS and W a Tikka. In each blow the first cuts are the contact and its
# body, and I_4, B_10 and M_13 are the shimmer. They were picked together, out of thousands of mixes, for how each part of the blow fades.
HANDLING = {
    "CoverOpen": (0.55, 4, [
        ("G_8", 0.5210, 0.12, 0, -5.5, 0.68),  # swung all the way up, it stops against its hinge
        ("U_2", 0.8150, 0.12, 0.0052, -3.4, 0.61),
        ("T_8", 0.7270, 0.12, 0.0014, -7, 0.84),
        ("I_4", 0.6170, 0.14, 0.0038, -7.3, 0.65),
        ("B_10", 8.0250, 0.14, 0.006, -6, 0.65),
        ("M_9", 0.9570, 0.10, 0.078, -20, 0.6),  # and comes to rest
        *links(0.285, 0.23, 7, -22, 1620),  # the belt is lifted out
    ]),
    "MagOut": (0.42, 7, [
        ("P_6", 0.5445, 0.10, 0, 0, 0.68),  # the catch of the box
        ("W_7", 2.8884, 0.122, 0.012, 7, 0.8),  # it slides off, more and more
        ("G_2", 1.1550, 0.12, 0.135, -4, 0.71),  # and comes free
        ("P_6", 2.5470, 0.12, 0.136, -1.3, 0.58),
        ("W_9", 0.4335, 0.12, 0.1403, -0.5, 0.58),
        ("I_4", 0.6170, 0.14, 0.1355, -3.5, 0.61),
        *links(0.2, 0.2, 6, -21, 1621),  # with the belt hanging out of it
    ]),
    "MagIn": (0.6, 9, [
        ("G_2", 1.1550, 0.12, 0, 4, 0.58),  # a full box, pushed up against the gun
        ("P_6", 0.5445, 0.12, 0, -1.5, 0.63),
        ("W_9", 0.4335, 0.12, 0.0048, -1, 0.58),
        ("I_4", 0.6170, 0.14, 0.002, 1, 0.65),
        ("P_6", 2.5475, 0.12, 0.046, -7, 0.66),  # the catch, softer
        ("C_15", 1.8645, 0.12, 0.110, -16, 0.68),  # the rounds in it settle
        *links(0.2, 0.2, 6, -22, 1622),  # the belt is lifted
        ("M_8", 0.8175, 0.10, 0.455, -9, 0.62),  # and laid in the gun
        ("M_1", 6.1730, 0.07, 0.458, -4, 0.62),
        *links(0.49, 0.06, 2, -21, 1623),
    ]),
    "CoverClosed": (0.3, 5.8, [
        ("G_10", 0.4700, 0.12, 0, -0.1, 0.87),  # slapped shut
        ("P_6", 2.5470, 0.12, 0.0007, 2.7, 0.62),
        ("M_9", 0.9570, 0.12, 0.0014, -6.3, 0.71),
        ("M_13", 0.6300, 0.14, 0.0052, -0.5, 0.58),
        ("I_4", 0.6170, 0.14, 0.0031, -0.1, 0.67),
        ("W_7", 2.8916, 0.143, 0.157, 3, 0.66),  # the charging handle is drawn back
    ]),
    "BoltBack": (0.19, 4, [
        ("P_8", 2.9665, 0.09, 0, 0, 0.62),  # it hits the back
        ("W_9", 0.4335, 0.10, 0.0015, -1, 0.62),
        ("D_9", 0.5335, 0.08, 0.006, -3, 0.66),
        ("C_13", 0.1780, 0.0580, 0.061, 2, 0.66),  # runs forward, up to the slam
    ]),
    "BoltForward": (0.45, 6, [
        ("P_8", 2.8195, 0.18, 0, 0, 0.6),  # it slams shut
        ("K_1", 1.0695, 0.20, 0.0015, 0, 0.62),
        ("W_7", 2.9875, 0.18, 0.005, 0, 0.58),
        ("M_8", 0.8175, 0.10, 0.085, -14, 0.6),  # the cover shakes
        *links(0.11, 0.16, 4, -23, 1624),
    ]),
}


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    # A dip around 700 Hz: the RPK booms there and the AK47 barks just above. This is weight below, and steel above.
    a = p.track("FIRED", fx=[eq(("hp", 48), ("bell", 158, 0.8, -1), ("bell", 720, 1.4, -4), ("bell", 3800, 1.5, -2.5), ("high", 6000, -2)), comp(-14, 2, attack=8, release=40, makeup=3), shape(15), limit(-1, -6)])
    p.track("Fired crack", db=6, into=a, fx=[eq(("hp", 600), gain=-2), shape(12)]).play("Fired_crack")
    p.track("Fired blast", db=1.5, into=a, fx=[shape(20)]).play("Fired_blast")
    p.track("Fired thump", db=-4, into=a, fx=[warm(40), eq(("lp", 450))]).play("Fired_thump")
    p.track("Fired barrel", db=-5.5, into=a, fx=[warm(30), eq(("hp", 70), ("lp", 700))]).play("Fired_barrel")
    p.track("Fired ka", db=-6, into=a, fx=[eq(("hp", 240), ("lp", 3500))]).play("Fired_ka")
    p.track("Fired chunk", db=-6.5, into=a, fx=[warm(30), eq(("hp", 200), ("lp", 3800))]).play("Fired_chunk")
    p.track("Fired weight", db=-14, into=a).play("Fired_weight")
    p.track("Fired belt", db=-7.5, into=a, fx=[eq(("hp", 1000), ("lp", 5000))]).play("Fired_belt")
    p.track("Fired drag", db=-19, into=a, fx=[eq(("hp", 1000), ("lp", 7000))]).play("Fired_drag")
    p.track("Fired tail", db=-18.5, into=a, fx=[eq(("hp", 80), ("lp", 4500))]).play("Fired_tail", 0.03)
    space = p.track("Fired space", db=-10, into=a, fx=[echoes((58, -12, 3000), (137, -12, 2200), (203, -22, 1600), (317, -18, 1200)), reverb(-4, 50, 70, dry=-4, hp=150, lp=4200)])
    for t in p.tracks[1:3]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)

    p.handling(2, HANDLING, tone=[("bell", 200, 1.4, 3), ("bell", 600, 1.3, 2), ("high", 5200, -5)])
    p.write()


fired()
hefts()
if "layers" not in sys.argv:
    project()

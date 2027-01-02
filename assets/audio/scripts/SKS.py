"""SKS: a clean, sharp crack on a solid wooden body, and then the bolt: steel, unhurried, on its own.

The AK47's round, one shot for each click. At 0.25 s between shots there is room that the automatic rifles don't
have: the blast is out of the way by 0.07 s, and the bolt goes back and shuts after it, where the AK47
clatters underneath its own blast. The shot is at 0 s in the project. Handling sounds go from 2 s
on, a second apart: recordings of real guns, cut and layered. ../SOURCES.md says where they are from.

    python3 assets/audio/scripts/SKS.py           # layers and project
    python3 assets/audio/scripts/SKS.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "SKS"
FIRED = 1.1  # seconds
BACK, SHUT = 0.086, 0.160  # when the bolt hits the back, and when it shuts


def layer(name, x, peak=-6):
    save(NAME, name, x, peak)


# ------------------------------------------------------------------ the shot


def fired():
    # Mostly the shock wave itself, with little noise around it: clean, where the AK47's is ragged.
    crack = mix(0.12,
        (0, shock(0.32, 0.01), 1.0),
        (0, bands(0.12, 411, [(2100, 1, 1, 0.008), (3600, 1, 3, 0.006), (6200, 1, 1, 0.0045), (10500, 1, -3, 0.003)], spike=1.4), 0.42),
        (0, bands(0.12, 421, [(1900, 1, 0, 0.026), (3200, 1, 1, 0.024), (5200, 1, -2, 0.015)], spike=1.2), 0.10),
        (0.0026, shock(0.3, 0.01), -0.5))  # back from the ground
    layer("Fired_crack", crack)

    gas = bands(0.35, 412, [
        (120, 1.2, -3, 0.036, 0.001), (230, 1.2, 1, 0.038, 0.0007), (430, 1.2, 4, 0.042, 0.0005),
        (820, 1.2, 1, 0.032, 0.0003), (1600, 1.2, 2, 0.024), (3100, 1.2, 0, 0.019), (6500, 1, -6, 0.011),
    ], spike=1.2)
    layer("Fired_blast", mix(0.35, (0, blast(0.7, 0.35), 2.5), (0, gas, 1)))

    # The stock runs the whole length of the gun and takes the kick: a dead, wooden knock, without the
    # AK47's flutter and below its bark.
    stock = bands(0.3, 413, [(200, 2, -2, 0.050), (300, 2.5, 3, 0.055), (460, 2.5, 3, 0.048), (700, 2.5, -1, 0.032)], spike=1.0)
    layer("Fired_stock", drive(stock, 1.5) * fall(0.3, 0.09, 0.004))

    layer("Fired_thump", thump(0.3, 215, 82, 0.014, 0.028) * curve(0.3, (0, 1), (0.08, 1), (0.14, 0)))

    # The bolt reaches the back: a thud of steel, damped by the stock. It picks up a round on the way
    # forward and shuts: harder and brighter. Each is a cluster of noisy contacts.
    block = [metal(s, 480, 7000, 0.009, lean=-2.2) for s in (431, 432)]
    bright = [metal(s, 1100, 9500, 0.008, lean=-0.8) for s in (433, 434)]
    layer("Fired_back", mix(0.3,
        (BACK, contact(0.12, 441, block[0], 8, 0.004, 0.0014), 1.0),
        (BACK + 0.003, contact(0.1, 442, bright[0], 5, 0.004, 0.0008), 0.65),
        (BACK + 0.019, contact(0.08, 443, block[1], 5, 0.006), 0.22)))
    layer("Fired_shut", mix(0.35,
        (SHUT - 0.017, contact(0.05, 444, bright[1], 4, 0.004, 0.0008), 0.14),
        (SHUT, contact(0.14, 445, bright[0], 9, 0.004, 0.0010), 1.0),
        (SHUT + 0.0012, contact(0.14, 446, block[1], 8, 0.005, 0.0014), 0.8),
        (SHUT + 0.014, contact(0.1, 447, bright[1], 6, 0.006), 0.45),
        (SHUT + 0.034, contact(0.08, 448, block[0], 4, 0.007), 0.10)))

    # The metallic edge on both: sixty pitches close together in place of a ping, and gone in 30 ms.
    edge = metal(435, 2600, 6800, 0.015, count=60, lean=-0.5)
    layer("Fired_edge", mix(0.3,
        (BACK + 0.001, contact(0.1, 451, edge, 3, 0.002, 0.0006, dry=0.1), 0.5),
        (SHUT + 0.0005, contact(0.14, 452, edge, 4, 0.002, 0.0006, dry=0.1), 1.0)))

    layer("Fired_weight", mix(0.35, (BACK, heft(0.1, 453, 190, 0.011), 1.0), (SHUT, heft(0.1, 454, 230, 0.008), 0.45)))

    # The same open water and low walls: longer than the AK47's and smoother, as single shots have time to roll.
    wash = bands(FIRED, 425, [
        (110, 1, 0, 0.20, 0.014), (230, 1, 2, 0.21, 0.012), (470, 1, 3, 0.19, 0.010),
        (980, 1, 0, 0.16, 0.007), (2100, 1, -4, 0.12, 0.005), (4200, 1, -11, 0.07, 0.004),
    ])
    layer("Fired_tail", wash * lumps(FIRED, 429, 12, 2))


# ------------------------------------------------------------------ handling
#
# Milled steel in a full stock of wood: fewer rattles than the AK47, and a dry, wooden knock under each hit. What no other
# gun has is the clip: thin sheet steel, and ten rounds that are pressed off it.
#
# A reload has five sounds, so each is one contact, with what follows 15 dB or more below it. With two to seven in each it sounded
# too busy. The pieces of a contact start within 14 ms and hold it, which gives it weight. They aren't equally loud either: the bolt
# shutting is the loudest, then the rounds going home, and the clip is light.


def hefts():
    """The knock underneath each sound, which the recordings don't have: wood, above the AK47's."""
    layer("BoltOpen_heft", heft(0.12, 460, 200, 0.012))
    layer("ClipIn_heft", heft(0.08, 462, 260, 0.008))
    layer("RoundsIn_heft", mix(0.22, (0.078, heft(0.14, 464, 170, 0.014), 1)))
    layer("ClipOut_heft", heft(0.06, 466, 300, 0.006))
    layer("BoltBack_heft", heft(0.1, 467, 210, 0.010))
    layer("BoltForward_heft", heft(0.2, 468, 165, 0.018))


# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. U is an SKS, C an AK-47, D an AR-15, G a Carl
# Gustav, N a Mossberg rifle, O a pump shotgun (Nova), P a PPSh and T a Savage bolt action.
HANDLING = {
    "BoltOpen": (0.18, 1, [
        ("U_1", 0.9745, 0.09, 0, 0, 0.85),  # it hits the back
        ("T_2", 0.5355, 0.06, 0, -2, 0.85),
        ("D_3", 1.6205, 0.10, 0.004, -2, 0.85),
        ("U_1", 1.1105, 0.10, 0.058, -16, 0.8),  # and settles behind its catch, barely heard
    ]),
    "ClipIn": (0.14, -5, [
        ("U_0", 5.5695, 0.06, 0, 1, 0.9),  # thin steel finds its slot
        ("G_8", 1.8955, 0.05, 0.001, -6, 0.9),
        ("T_9", 1.7865, 0.06, 0.003, -7, 0.95),
        ("C_15", 1.8645, 0.08, 0, -19, 0.9),  # the rounds on it stir
    ]),
    "RoundsIn": (0.22, 1, [
        ("N_11", 2.2480, 0.094, 0, -10, 0.68),  # one push, without clicks: a magazine dragging, more and more
        ("O_7", 1.6435, 0.055, 0.078, -1, 0.85),  # the stack is down
        ("C_15", 1.1835, 0.10, 0.079, -1, 0.78),
        ("D_3", 1.6205, 0.12, 0.081, -2, 0.85),
        ("C_15", 1.8645, 0.10, 0.085, -18, 0.75),  # and stirs
    ]),
    "ClipOut": (0.1, -14, [
        ("U_0", 5.5695, 0.05, 0.001, -6, 1),  # flicked away
        ("G_8", 0.5245, 0.05, 0, -9, 0.95),
        ("T_2", 0.5355, 0.05, 0, -10, 1),
    ]),
    "BoltBack": (0.12, -3, [
        ("U_1", 1.1105, 0.08, 0, -3, 0.85),  # off its catch
        ("U_3", 0.5995, 0.06, 0.002, -5, 0.85),
        ("N_11", 2.2620, 0.05, 0.068, -16, 0.9),  # runs forward, up to the slam: a soft slide, without clicks
    ]),
    "BoltForward": (0.3, 6, [
        ("U_4", 1.7705, 0.20, 0, 2, 0.85),  # it slams shut
        ("P_6", 2.5475, 0.10, 0.003, -1, 0.8),
        ("D_18", 3.5055, 0.12, 0.009, 1, 0.85),  # big and hollow: the stock
        ("D_3", 1.6205, 0.14, 0.014, 4, 0.78),
        ("D_3", 5.7365, 0.14, 0.050, -8, 0.75),  # and the gun settles
    ]),
}


# ------------------------------------------------------------------ the mix


def project():
    p = Project(NAME)
    # `shape` clips the crack a little. Without that `limit` ducks it, and it loses its edge. With more it blurs.
    a = p.track("FIRED", fx=[eq(("hp", 42), ("bell", 330, 1.2, 1), ("bell", 1000, 1, -2), ("bell", 3000, 1.3, 3), gain=-1), comp(-15, 2.5, attack=10, release=60, makeup=3.5), shape(10), limit(-1, -6)])
    p.track("Fired crack", db=6.5, into=a, fx=[eq(("hp", 800), ("high", 4500, 4), gain=-3), shape(15)]).play("Fired_crack")
    p.track("Fired blast", db=-1, into=a, fx=[shape(20)]).play("Fired_blast")
    p.track("Fired stock", db=-2, into=a, fx=[warm(25), eq(("hp", 120))]).play("Fired_stock")
    p.track("Fired thump", db=-7, into=a, fx=[warm(40), eq(("lp", 400))]).play("Fired_thump")
    p.track("Fired bolt back", db=-6.5, into=a, fx=[eq(("hp", 400))]).play("Fired_back")
    p.track("Fired bolt shut", db=-17.5, into=a, fx=[eq(("hp", 500), ("bell", 2800, 1, 2))]).play("Fired_shut")
    p.track("Fired bolt edge", db=-17, into=a, fx=[eq(("hp", 1800))]).play("Fired_edge")
    p.track("Fired weight", db=-16, into=a).play("Fired_weight")
    p.track("Fired tail", db=-11, into=a, fx=[eq(("hp", 70), ("lp", 5000))]).play("Fired_tail", 0.014)
    space = p.track("Fired space", db=-4, into=a, fx=[echoes((52, -6, 3500), (121, -10, 2400), (214, -17, 1800), (337, -17, 1300)), reverb(-4, 50, 65, dry=-3, hp=120, lp=4800)])
    for t in p.tracks[1:4]:
        t.send(space, -6)
    p.region("Fired", 0, FIRED)

    p.handling(2, HANDLING, tone=[("bell", 330, 1.3, 4), ("high", 5500, -6)])
    p.write()


fired()
hefts()
if "layers" not in sys.argv:
    project()

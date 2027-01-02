"""Click: the trigger of a gun with nothing left in it. "Tk": a tiny catch lets go, and a small hammer falls on nothing.

Every gun shares it, from a pistol to a harpoon gun, so it is none of them: small, dull steel, with no spring, ring or slide that
would say which. It's played in both ears (2D), once for each pull of the trigger, so it is over before the finger is back.
The recordings are dry fires of real guns, slowed down a little. ../SOURCES.md says where they are from.

    python3 assets/audio/scripts/Click.py           # layers and project
    python3 assets/audio/scripts/Click.py layers    # only the layers, keeping changes made in REAPER
"""

import sys

from synth import *
from rpp import *

NAME = "Click"
FALLS = 0.014  # when the hammer does, after the trigger gave way

# Seconds long, dB of its heft, and its cuts: see `handling` in rpp.py. X is a Walther PPQ, M a Mosin Nagant, K a pump shotgun
# and N a Mossberg rifle.
HANDLING = {
    "Click": (0.06, -5, [
        ("X_25", 0.9325, 0.018, 0, -9, 0.8),  # the trigger
        ("M_10", 1.2065, 0.028, FALLS, -2, 0.5),  # the hammer
        ("K_7", 3.4665, 0.026, FALLS + 0.0006, -3, 0.56),
        ("N_18", 0.5935, 0.018, FALLS + 0.0010, -6, 0.6),
    ]),
}


def project():
    p = Project(NAME)
    p.handling(0, HANDLING, tone=[("bell", 1900, 1.8, 3), ("high", 5500, -6)])
    p.write()


if __name__ == "__main__":
    save(NAME, "Click_heft", mix(0.06, (FALLS, heft(0.06, 9101, 260, 0.007), 1)))
    if "layers" not in sys.argv:
        project()

"""One whole rifle cartridge, tip toward +Y. Pushed into the Kar98 by hand."""
from gunkit import *

BACK, TIP = -0.275, 0.275
SHOULDER, NECK, MOUTH = 0.055, 0.095, 0.145  # where the case narrows, and where it ends

g = Gun("RifleRound")

# Case and bullet in one spun shell: (radius, y) from the base to the tip.
g.add(lathe([
    (0.050, BACK), (0.050, BACK + 0.030),  # rim
    (0.041, BACK + 0.034), (0.050, BACK + 0.060),  # groove the extractor grabs
    (0.047, SHOULDER), (0.032, NECK), (0.032, MOUTH),  # body, shoulder, neck
    (0.022, 0.210), (0, TIP),  # bullet
], 8, "Y", "Mustard").paint("Rust", lambda c, n: c.y > MOUTH))

g.finish()

"""RifleCasing: an empty rifle case. Straight body, sloped shoulder, narrow neck with a
dark mouth. Shared by every rifle, and by the M240."""

from gunkit import *

R = 0.05  # half the width, at the rim
END = 0.175  # half the length

g = Gun("RifleCasing")
#           base       shoulder     neck          mouth         rim           inside
profile = [(R, -END), (0.045, 0.07), (0.029, 0.105), (0.029, END), (0.021, END), (0, 0.12)]
g.add(lathe(profile, 8, "Y", ["Mustard"] * 4 + ["Black"]).paint("Mustard", lambda c, n: n.y < -0.9))
g.finish()

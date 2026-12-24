"""Round mooring buoy: orange ball, raised white band, white rope eye in a top pocket.

The collider is a Ball, so every vertex stays inside a sphere of radius 2. The orange dips
below it only next to the band: the edges read as a step and the outline stays round.
"""
from propkit import *

p = Prop("MooringBuoy")

R = 2.0
SEGMENTS = 16
DIP = 0.955  # how far in the orange starts at the band's edges
BAND = 18  # latitude of the band's edges, in degrees
POCKET_R, POCKET_Z = 0.8, 1.0  # pocket floor
EYE_TOP = 1.996  # a hair under R, which leaves room for the eye's width at the pole


def on_ball(latitude, radius=R):
    """(radius, z) at a latitude in degrees."""
    a = math.radians(latitude)
    return radius * math.cos(a), radius * math.sin(a)


p.add(lathe([
    (0, -R), on_ball(-67), on_ball(-43), on_ball(-BAND - 1.5, R * DIP),
    on_ball(-BAND), (R, 0), on_ball(BAND),
    on_ball(BAND + 1.5, R * DIP), on_ball(41), on_ball(63),
    (POCKET_R, POCKET_Z),
], SEGMENTS, "Z", color=[
    "Orange", "Orange", "Orange", "White", "White", "White", "White", "Orange", "Orange", "Orange",
]))

# Rope eye: a fat arch across the pocket, its feet sunk into the floor.
# Nearly flat on top: only the crown can reach the pole.
BAR = 0.18
half = [(0.46, 0, -0.95), (0.46, 0, -0.36), (0.27, 0, -0.07)]
eye = tube(half + [(0, 0, 0)] + [(-x, y, z) for x, y, z in reversed(half)], BAR, 6, color="White")
p.add(eye.move(z=EYE_TOP - max(v.co.z for v in eye.bm.verts)))

far = max(v.co.length for s in p.shells for v in s.bm.verts)
assert far < R + 0.005, f"sticks out of the ball collider: {far:.3f}"

p.finish(smooth_angle=40)

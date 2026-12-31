"""Low tropical plant: broad pointed leaves that arch out from one foot."""

from palmkit import *

m = MapMesh("Bush")
rnd = random.Random(5)


def leaf(turn, r, length, rise, drop, width, colors, **more):
    a = math.radians(turn)
    length *= 1 - 0.12 * abs(math.sin(a))  # the plant is a bit wider along X
    m.add(blade((math.cos(a) * r, math.sin(a) * r, -0.45), turn, length, rise, drop, width, colors,
                roll=rnd.uniform(-12, 12), **more))


for i in range(6):  # low ring
    leaf(12 + 60 * i + rnd.uniform(-9, 9), 0.2, rnd.uniform(4.9, 5.5), 70, 50, 0.95,
         ("LeafDark", "LeafDeep", "LeafDark"), sway=rnd.uniform(-18, 18))
for i in range(5):  # taller ones inside
    leaf(40 + 72 * i + rnd.uniform(-10, 10), 0.3, rnd.uniform(6.4, 6.8), 81, 38, 0.95,
         ("LeafLight", "LeafDark", "LeafYellow"), spans=5, power=1.7, widest=0.56, fold=(12, 16), sway=rnd.uniform(-22, 22))
for turn, length, drop in ((105, 7.3, -42), (290, 5.8, -30)):  # young ones in the middle
    leaf(turn, 0.05, length, 88, drop, 0.62, ("LeafYellow", "LeafLight", "LeafYellow"), power=1.5)
m.finish(ground=0)

"""The beach bar's counter: a bamboo front with a teal band, a pale plank top and a foot rail."""

from barkit import *

m = MapMesh("BarCounter")

# Bamboo front: one corrugated sheet of poles, standing in a dark frame.
POLES, WIDE, FRONT = 30, 23.2, 0.66
step = WIDE / POLES
outline = [(-1.0, -WIDE / 2)]
for i in range(POLES):
    y = -WIDE / 2 + i * step
    outline += [(FRONT, y + 0.02 * step), (FRONT + 0.2, y + 0.28 * step), (FRONT + 0.2, y + 0.72 * step)]
outline += [(FRONT, WIDE / 2), (-1.0, WIDE / 2)]
bamboo = m.add(prism(outline, 3.1, "Z", (0, 0, 1.75), "WoodLight"))
for f in bamboo.bm.faces:
    c = f.calc_center_median()
    if f.normal.x > 0.1:
        pole = int((c.y + WIDE / 2) / step)
        f[bamboo.layer] = SWATCH[("StrawMid", "WoodLight", "Straw", "WoodLight", "StrawMid", "StrawDark")[pole * 5 % 6]]

# Posts at the ends and base boards.
for y in (-11.85, 11.85):
    m.add(box((2.08, 0.6, 3.4), (-0.06, y, 1.72), "WoodWarm", bevel=0.06))
m.add(box((2.0, 23.4, 0.42), (0.02, 0, 0.21), "WoodDark"))

# Teal band between two pale strips, tied to the posts.
m.add(box((0.3, 23.5, 1.0), (0.9, 0, 2.2), "Teal"))
for z in (1.62, 2.78):
    m.add(box((0.42, 23.5, 0.18), (0.88, 0, z), "WoodPale"))
# Painted diamonds along the band, one in each gap between the stools.
for i in range(6):
    y = (i - 2.5) * 3.4
    color = "Coral" if i % 2 == 0 else "White"
    m.add(prism([(y - 0.55, 2.2), (y, 1.84), (y + 0.55, 2.2), (y, 2.56)], 0.12, "X", (1.06, 0, 0), color))

# Top: a dark slab that three pale planks lie on, the front one round at the edge.
m.add(box((2.7, 25.1, 0.2), (0.1, 0, 3.4), "WoodWarm"))
for x, w, color in ((-0.99, 1.02, "WoodPale"), (0.07, 1.02, "WoodPale")):
    m.add(box((w, 25.6, 0.32), (x, 0, 3.64), color, bevel=0.05))
m.add(box((1.04, 25.6, 0.4), (1.18, 0, 3.6), "WoodPale", bevel=0.09))

# Foot rail on brackets.
m.add(cylinder(0.11, 23.6, "Y", 6, (1.42, 0, 0.72), "White", phase=0.5))
for y in (-11.2, -5.6, 0, 5.6, 11.2):
    m.add(box((0.7, 0.2, 0.2), (1.12, y, 0.72), "WoodDark"))

m.finish()

"""Back shelf of the beach bar: a cabinet with doors, two shelves above, and a plank back."""

from barkit import *

m = MapMesh("BarShelf")

# Back: upright planks, uneven at the top.
# Teal ones only where no teal bottle stands in front.
COLORS = ("Teal", "WoodWarm", "Teal", "WoodLight", "WoodWarm", "Teal", "WoodWarm", "WoodLight", "Teal", "WoodWarm", "Teal")
for i, color in enumerate(COLORS):
    y = (i - 5) * 2.0
    top = 7.5 - (0 if i % 3 == 1 else 0.12 + 0.07 * (i % 4))
    m.add(box((0.3 + (i % 2) * 0.06, 1.94, top - 0.1), (-0.85 - (i % 2) * 0.02, y, (top + 0.1) / 2), color))
m.add(box((0.2, 21.6, 6.9), (-0.86, 0, 3.6), "WoodDark"))  # what shows in the gaps

# Cabinet: body, plinth, pale top and seven doors.
m.add(box((1.75, 21.4, 2.3), (0.15, 0, 1.4), "WoodDark"))
m.add(box((1.6, 21.2, 0.3), (0.1, 0, 0.15), "Brown"))
m.add(box((2.02, 22, 0.24), (0.29, 0, 2.68), "WoodPale", bevel=0.05))
for i in range(7):
    y = (i - 3) * 3.02
    m.add(box((0.14, 2.8, 2.0), (1.06, y, 1.46), "WoodWarm").inset(0.3, -0.05, lambda c, n: n.x > 0.9, "WoodLight"))
    m.add(box((0.14, 0.2, 0.2), (1.18, y + (1.0 if i % 2 else -1.0), 1.75), "WoodPale"))

# Shelves on uprights, which stand between the bottles.
for z in (4.395, 6.295):
    m.add(box((1.6, 21.2, 0.25), (0.2, 0, z), "WoodPale"))
for y in (-10.4, 10.4):
    m.add(box((1.36, 0.3, 4.2), (0.1, y, 4.65), "WoodDark"))
for y in (-4.5, 4.5):
    for z in (4.395, 6.295):
        m.add(prism([(z - 0.1, -0.75), (z - 0.1, 0.7), (z - 0.3, 0.7), (z - 0.95, -0.55), (z - 0.95, -0.75)], 0.22, "Y", (0, y, 0), "WoodDark"))

m.finish()

"""Tall bookcase: a thick Brown frame under a flared crown, on a chunky base, with four
rows of fat Red and Blue books. The crown and base are the widest parts, so the books and
the framed back panel all stay inside them when the prop is used as a wall or a deck.
"""

from propkit import *

p = Prop("Bookcase")

SIDE, INNER = 1.86, 1.58  # x of an upright's two faces
FACE = 0.4  # y of the uprights' front and back
PANEL = -0.1  # y of the back panel's inside face
FLOOR, CEILING, SHELF = -3.08, 3.08, 0.2


def slab(rings, color="Brown"):
    """Stacked rectangles, each (half x, half y, z)."""
    return loft([[(sx * x, sy * y, z) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for x, y, z in rings], color)


class Row:
    """Fills one shelf from the viewer's left (+X) to the right."""

    def __init__(self, floor):
        self.z, self.x = floor, INNER

    def gap(self, width):
        self.x -= width
        return self

    def _book(self, w, h, front, color, label, back=PANEL - 0.05):
        """A book standing at the origin, its left bottom edge on x = 0."""
        shells = [box((w, front - back, h), (-w / 2, (front + back) / 2, h / 2), color)]
        if label:
            size, at = 0.2, h * label
            ring = [(-w / 2 + sx * (w / 2 - 0.07), front + 0.03, at + sz * size / 2) for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            shells.append(loft([ring, [(-w / 2, front - 0.12, at)]], "Blue" if color == "Red" else "Red"))
        return shells

    def stand(self, w, h, front, color, label=0):
        for s in self._book(w, h + 0.03, front, color, label):
            p.add(s.move(self.x, 0, self.z - 0.03))
        self.x -= w
        return self

    def lean(self, w, h, front, color, degrees, label=0):
        """Tips to the left, so its top corner rests on the last book."""
        foot = self.x - h * math.sin(math.radians(degrees)) + 0.02
        for s in self._book(w, h, front, color, label, PANEL - 0.03):
            p.add(s.rotate("Y", degrees).move(foot, 0, self.z - 0.02))
        self.x = foot - w * math.cos(math.radians(degrees))
        return self

    def lean_right(self, w, h, front, color, degrees, label=0):
        """Tips to the right, so its top corner rests on the next book."""
        a = math.radians(degrees)
        foot = self.x - w * math.cos(a)
        for s in self._book(w, h, front, color, label, PANEL - 0.03):
            p.add(s.move(w).rotate("Y", -degrees).move(foot, 0, self.z - 0.02))
        self.x = foot - h * math.sin(a) + 0.02
        return self

    def stack(self, width, books):
        """Books lying flat: (thickness, length, shift, front, color)."""
        z = self.z - 0.03
        for t, length, shift, front, color in books:
            back = PANEL - 0.05
            p.add(box((length, front - back, t), (self.x - width / 2 + shift, (front + back) / 2, z + t / 2), color))
            z += t
        self.x -= width
        return self


# frame: crown, base, uprights with their outer corners cut, back panel, shelves
p.add(slab([(1.89, 0.43, CEILING), (2, 0.5, 3.24), (2, 0.5, 3.42), (1.92, 0.42, 3.5)]))
p.add(slab([(2, 0.5, -3.5), (2, 0.5, -3.18), (1.89, 0.43, FLOOR)]))
c = 0.08
upright = prism([(INNER, -FACE), (SIDE - c, -FACE), (SIDE, -FACE + c), (SIDE, FACE - c), (SIDE - c, FACE), (INNER, FACE)], 6.3, "Z", color="Brown")
p.add(upright, upright.mirrored("X"))
p.add(box((2 * INNER + 0.1, 0.12, 6.24), (0, PANEL - 0.06, 0), "Brown"))
p.add(box((2 * INNER + 0.08, 0.2, 0.34), (0, -0.27, 0), "Brown"))  # rail across the back
floors = [FLOOR]
for height in (1.55, 1.42, 1.36):
    z = floors[-1] + height
    p.add(box((2 * INNER + 0.06, 0.5, SHELF), (0, 0.09, z + SHELF / 2), "Brown"))
    floors.append(z + SHELF)

# bottom: big fat volumes, one tipped against them from the left
(Row(floors[0]).gap(0.25).lean_right(0.36, 1.12, 0.22, "Red", 20).stand(0.6, 1.3, 0.28, "Blue", 0.72)
 .stand(0.46, 1.1, 0.18, "Red").stand(0.6, 1.36, 0.29, "Red", 0.72).stand(0.46, 1.2, 0.2, "Blue"))
# third: a flat stack, then a stepped run up to the right side
(Row(floors[1]).stack(1.2, [(0.3, 1.14, 0, 0.27, "Red"), (0.24, 0.96, 0.06, 0.19, "Blue"), (0.24, 1.04, -0.04, 0.25, "Red")])
 .gap(0.32).stand(0.36, 0.8, 0.18, "Blue").stand(0.42, 0.98, 0.27, "Red").stand(0.34, 1.12, 0.19, "Blue").stand(0.52, 1.24, 0.29, "Red", 0.72))
# second: two groups with a gap in the middle
(Row(floors[2]).stand(0.36, 1.08, 0.2, "Red").stand(0.52, 1.2, 0.29, "Blue", 0.72).stand(0.36, 0.94, 0.17, "Red").gap(0.62)
 .stand(0.4, 0.84, 0.2, "Blue").stand(0.52, 1.16, 0.29, "Red", 0.72).stand(0.38, 0.98, 0.19, "Blue"))
# top: a short group with one book tipped into open space, and a lone fat one
(Row(floors[3]).stand(0.5, 1.04, 0.28, "Red").stand(0.34, 0.84, 0.18, "Blue").stand(0.4, 1.0, 0.25, "Red")
 .lean(0.32, 0.94, 0.21, "Blue", 24).gap(0.36).stand(0.62, 0.72, 0.27, "Red", 0.64))

p.finish()

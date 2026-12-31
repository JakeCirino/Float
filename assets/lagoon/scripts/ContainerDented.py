"""The same container after the wreck: the -X side and its roof edge are caved in, and the
door on that side hangs ajar. Its corners are whole, so it still carries others."""

from shipkit import *

m = MapMesh("ContainerDented")
for side, parts in container(m, dented=True):
    if side < 0:
        for part in parts:
            def hang(c):
                free = (c.x + 3) / 3  # 0 at the hinges, 1 in the middle
                return Vector((c.x - 0.28 * free, c.y + free * (0.16 + 0.36 * (c.z + 3) / 6), c.z - 0.1 * free))
            part.deform(hang)
m.finish(tint="#2F7FB8")

"""Table coral: a lobed, wavy plate with growth rings on a short stem, and a smaller plate
growing out of its side. Seen mostly from above."""

from coralkit import *

m = MapMesh("CoralTable")


def plate(widths, radius, thick, center, tilt, turn, seed, rings):
    """`widths` are the shares of the edge each lobe takes. A lobe is 3 points: a notch and
    two points of the edge."""
    rnd = random.Random(seed)
    edge, a = [], 0
    for w in widths:
        step = 2 * math.pi * w / sum(widths)
        size, lift = rnd.uniform(0.88, 1.0), rnd.uniform(-0.07, 0.07)
        edge += [(a, 0.84 * size, lift - 0.05), (a + step * 0.28, size, lift + 0.05), (a + step * 0.7, size * rnd.uniform(0.94, 1.0), lift + 0.02)]
        a += step

    def ring(k, z, wave):
        """The outline at `k` of its size. The lobes and waves fade toward the middle."""
        out = []
        for a, r, lift in edge:
            r = radius * k * (r * wave + 0.9 * (1 - wave))
            out.append(Vector((r * math.cos(a), r * math.sin(a), z + lift * wave)))
        return out

    loops = [[Vector((0, 0, -thick * 2.4))], ring(0.93, -thick, 1)] + [ring(*r[:3]) for r in rings] + [[Vector((0, 0, rings[-1][1] + 0.03))]]
    s = paint_bands(loft(loops), len(edge), ["TintDark", "TintMid"] + [r[3] for r in rings])
    return s.rotate("Z", turn).rotate("X", tilt[0]).rotate("Y", tilt[1]).move(*center)


m.add(limb([(0.12, 0.05, -0.33), (0, 0, 0.62)], [0.42, 0.62], ["TintMid"], 6))
# Rings from the edge in: (part of the radius, height, how wavy, color of the band inside it).
m.add(plate([1.2, 0.8, 1.1, 0.7, 1.0], 1.66, 0.13, (-0.12, 0.05, 0.68), (5, -4), 10, 3, [
    (1.0, 0.03, 1, "TintWhite"), (0.8, 0.08, 0.9, "TintMid"), (0.72, 0.01, 0.8, "TintLight")]))
m.add(plate([1, 0.8, 1.1], 0.92, 0.09, (0.88, -0.8, 0.36), (-6, 6), -60, 5, [
    (1.0, 0.03, 1, "TintWhite"), (0.72, 0.06, 0.8, "TintLight")]))
m.add(plate([1, 1.3, 0.9], 0.78, 0.1, (-0.42, 0.34, 0.98), (-6, -7), 40, 8, [
    (1.0, 0.03, 1, "TintWhite"), (0.7, 0.05, 0.8, "TintLight")]))

m.finish(tint=TINTS["coral"], ground=0)

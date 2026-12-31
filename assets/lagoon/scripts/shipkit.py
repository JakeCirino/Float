"""Shared by the ship's meshes and the containers. Everything here takes Studio's axes:
X across, Y up, Z along the ship with the bow at +Z and the lagoon at -X."""

from mapkit import *


def sbox(size, center, color, bevel=0, **kw):
    """A box, with size and center in Studio's axes."""
    x, y, z = size
    return box((x, z, y), S(*center), color, bevel, **kw)


def span(lo, hi, color, bevel=0):
    """A box between two corners."""
    return sbox([h - l for l, h in zip(lo, hi)], [(h + l) / 2 for l, h in zip(lo, hi)], color, bevel)


def bar(a, b, width, color, sides=4):
    """A straight bar. Square ones are `width` thick, others `width` across."""
    return rod([a, b], width, color, sides)


def rod(path, width, color, sides=4, closed=False):
    """A bar along a path of points."""
    r = width / math.sqrt(2) if sides == 4 else width / 2
    return tube([S(*p) for p in path], r, sides, closed, color)


def side_prism(points, depth, color, x=0):
    """An outline of (z, y) points seen from the side, `depth` wide across the ship."""
    return prism([(-z, y) for z, y in points], depth, "X", (x, 0, 0), color)


def post(profile, x, z, color, segments=8, phase=0.0):
    """Something round and upright. The profile is [(radius, height), ...]."""
    return lathe(profile, segments, "Z", color, phase=phase).move(*S(x, 0, z))


def rail(m, path, foot, height, posts, color="ShipWhite", closed=False, width=0.16, mid=True):
    """A railing along a path of (x, z) points: posts at `posts`, a top bar and a middle one."""
    for h in (height, height * 0.52)[: 2 if mid else 1]:
        m.add(rod([(x, foot + h, z) for x, z in path], width, color, closed=closed))
    for x, z in posts:
        m.add(bar((x, foot - 0.1, z), (x, foot + height, z), width * 0.9, color, 3))


def ladder(m, a, b, half, steps, color="ShipWhite", tread="Gray"):
    """A steep ship's stair between two points, with the steps across X."""
    a, b = Vector(a), Vector(b)
    for s in (-1, 1):
        m.add(side_prism([(a.z - 0.2, a.y), (a.z + 0.2, a.y), (b.z + 0.2, b.y), (b.z - 0.2, b.y)], 0.12, color, a.x + s * half))
    for i in range(1, steps + 1):
        p = a.lerp(b, i / (steps + 1))
        m.add(sbox((2 * half, 0.13, 0.42), p, tread))


# ---------------------------------------------------------------- containers


def container(m, dented):
    """A closed container with its doors at +Z. It stands on its corner castings, and only
    those and the door bars reach the size box."""
    X, Y, Z = 3.6, 3.3, 7.55

    def cave(co):
        """Something big fell against the -X side and the roof's edge."""
        x, y, z = co.x, co.z, -co.y
        d = (z - 0.7) / 4.6
        if abs(d) >= 1:
            return co
        push = (1 - d * d) ** 1.3
        in_ = max(0, min(1, (3 - x) / 6.4))  # only the -X half gives way
        up = max(0, min(1, (y + 2.9) / 4.6))
        x += 1.5 * push * up * in_ ** 2
        y -= 1.0 * push * in_ ** 2.5 * max(0, min(1, y / 3))
        return S(x, y, z)

    # The skin is one tube with 6 ribs. The floor stays flat.
    ribs, slope, end = 6, 0.22, 7.02
    front = 6.4 if dented else end  # room behind the door that hangs in
    flat = (2 * end - 2 * ribs * slope) / (2 * ribs + 1)
    steps = [(-end, 1)]
    for i in range(ribs):
        a = -end + flat + i * 2 * (flat + slope)
        steps += [(a, 1), (a + slope, 0), (a + slope + flat, 0), (a + 2 * slope + flat, 1)]
    steps.append((end, 1))
    steps = [(min(z, front), out) for z, out in steps]
    rings = []
    for z, out in steps:
        x, y = 3.24 + 0.24 * out, 2.98 + 0.2 * out
        ring = [(x, y), (-x, y), (-x, -3.1), (x, -3.1)]
        if dented:
            ring = [(x, y), (-0.6, y), (-x, y), (-x, 1.5), (-x, -0.6), (-x, -3.1), (x, -3.1)]
        rings.append([S(px, py, z) for px, py in ring])
    skin = loft(rings, "TintWhite")
    groove = lambda c, n: abs(n.y) < 0.2 and n.z > -0.5 and (abs(c.x) < 3.3 if abs(n.x) > 0.7 else c.z < 3.02)
    skin.paint("TintLight", groove).paint("TintDark", lambda c, n: n.z < -0.9)
    if dented:
        skin.deform(cave)
    m.add(skin)

    # Frame: a portal at each end, and rails between them
    def portal(z0, z1):
        ring = lambda x, y, z: [S(x, y, z), S(-x, y, z), S(-x, -y, z), S(x, -y, z)]
        return loft([ring(3.55, 3.25, z0), ring(3.55, 3.25, z1), ring(3.05, 2.75, z1), ring(3.05, 2.75, z0)], "TintLight", closed=True)

    m.add(portal(-7.48, -6.95), portal(front - 0.07, 7.48))
    for s in (-1, 1):
        m.add(span((min(s * 3.12, s * 3.53), -3.23, -7.1), (max(s * 3.12, s * 3.53), -2.72, 7.1), "TintLight"))
        if dented and s < 0:
            path = [(-3.33, 3.04, z) for z in (-7.1, -3.9, -2.2, 0.2, 1.9, 3.9, 5.3, 7.1)]
            m.add(rod(path, 0.38, "TintLight").deform(cave))
        else:
            m.add(span((min(s * 3.12, s * 3.53), 2.84, -7.1), (max(s * 3.12, s * 3.53), 3.23, 7.1), "TintLight"))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                m.add(sbox((0.72, 0.6, 0.8), (sx * (X - 0.36), sy * (Y - 0.3), sz * (Z - 0.4)), "TintMid"))

    # Blind end
    m.add(span((-3.1, -2.8, -7.2), (3.1, 2.8, -6.9), "TintLight"))
    for i in range(4):
        m.add(span((-2.75 + i * 1.5, -2.76, -7.36), (-1.75 + i * 1.5, 2.76, -7.1), "TintWhite"))

    # Doors
    m.add(span((-3.1, -2.8, front - 0.1), (3.1, 2.8, front + 0.04), "TintDark"))
    for s in (-1, 1):
        parts = [span((min(s * 0.05, s * 3), -2.7, 7.0), (max(s * 0.05, s * 3), 2.7, 7.24), "TintWhite")]
        for x in (0.8, 2.2):
            parts.append(span((s * x - 0.1, -3.0, 7.15), (s * x + 0.1, 3.0, 7.5), "TintMid"))
        parts.append(span((s * 1.5 - 1.0, -0.62, 7.3), (s * 1.5 + 1.0, -0.38, 7.54), "TintDark"))
        m.add(*parts)
        yield s, parts

"""Trunk, fronds and leaves shared by PalmA, PalmB, PalmC and Bush.

A leaf is one closed shell. Its section is an upside-down V with some thickness: a ridge on
top, a lower ridge under it, and an edge that both sides share.
"""

from mapkit import *

REACH = 11.0  # no leaf may be further than this from the top of the trunk


def _path(start, turn, length, rise, drop, steps, sway=0.0, power=1.0):
    """Points and frames of a leaf's midrib. It leaves `start` toward `turn` degrees about the
    vertical, `rise` degrees above the horizon, and bends to `drop` degrees below it."""
    p, out, fine = Vector(start), [], 8
    for i in range(steps * fine + 1):
        t = i / (steps * fine)
        up = math.radians(rise - (rise + drop) * t**power)
        a = math.radians(turn + sway * t * t)
        along = Vector((math.cos(a) * math.cos(up), math.sin(a) * math.cos(up), math.sin(up)))
        if i % fine == 0:
            side = Vector((-math.sin(a), math.cos(a), 0))
            out.append((p.copy(), along, side, along.cross(side)))
        p += along * (length / (steps * fine))
    return out


def _edge(frame, half, fold, sign, forward=0.0, roll=0.0):
    p, along, side, up = frame
    a = math.radians(fold - sign * roll)
    return p + side * (sign * half * math.cos(a)) - up * (half * math.sin(a)) + along * forward


def frond(start, turn, length, rise, drop, width, colors, teeth=6, sway=0.0, roll=0.0, notch=0.45,
          fold=(20, 48), power=1.0, tips=0, thick=0.24):
    """A palm frond with `teeth` pointed leaflets on each side. `colors` is top, underside and
    the color of the last `tips` leaflets. `width` is from the midrib to a leaflet's point."""
    frames = _path(start, turn, length, rise, drop, 2 * teeth + 2, sway, power)
    top, under, tip = (propkit.SWATCH[c] for c in colors)
    verts, faces, paint = [], [], []

    def add(p):
        verts.append(p)
        return len(verts) - 1

    def face(ids, color):
        faces.append(ids)
        paint.append(color)

    def shape(t):
        """Half the width along the leaf: quickly wide, then long and tapering."""
        return width * min(1.0, 0.5 + 1.7 * t) * (1 - max(0.0, (t - 0.35) / 0.65) ** 1.7 * 0.72)

    bend = lambda t: fold[0] + (fold[1] - fold[0]) * t
    root = add(frames[0][0])
    rows = []
    for i in range(teeth + 1):  # one row of ridge, lower ridge and both notches between leaflets
        f = frames[2 * i + 1]
        t = (2 * i + 1) / (2 * teeth + 2)
        half = 0.2 if i == 0 else shape(t) * notch
        ridge, low = add(f[0] + f[3] * 0.05), add(f[0] - f[3] * thick * (1 - 0.6 * t))
        rows.append((ridge, low, add(_edge(f, half, bend(t), 1, roll=roll)), add(_edge(f, half, bend(t), -1, roll=roll))))
    for s, sign in ((2, 1), (3, -1)):
        ridge, low = rows[0][0], rows[0][1]
        face((root, ridge, rows[0][s]), top)
        face((root, rows[0][s], low), under)
        for i in range(teeth):
            a, b = rows[i], rows[i + 1]
            t = (2 * i + 2) / (2 * teeth + 2)
            # The leaflet's point is swept toward the end of the frond, and hangs a bit more.
            point = add(_edge(frames[2 * i + 2], shape(t), bend(t) + 9, sign, forward=length * (0.055 + 0.03 * t), roll=roll))
            # The two sides turn yellow one leaflet apart.
            c = tip if tips and i >= teeth - tips + (sign > 0) else top
            # Every face reaches the midrib, which is where the thickness is.
            for mid, color in ((0, c), (1, under)):
                face((a[mid], a[s], point), color)
                face((a[mid], point, b[mid]), color)
                face((b[mid], point, b[s]), color)
    end, last = add(frames[-1][0] + frames[-1][1] * length * 0.03), rows[-1]
    for s in (2, 3):
        face((last[0], last[s], end), tip if tips else top)
        face((last[1], end, last[s]), under)
    shell = Shell(verts, faces, None)
    for f, c in zip(shell.bm.faces, paint):
        f[shell.layer] = c
    return shell


def blade(start, turn, length, rise, drop, width, colors, spans=4, sway=0.0, roll=0.0, fold=(34, 14),
          power=1.0, tips=1, thick=0.16, widest=0.42):
    """A broad pointed leaf with a smooth edge, for the bush. `colors` as for `frond`."""
    frames = _path(start, turn, length, rise, drop, spans, sway, power)
    rings = [[frames[0][0]]]
    for i in range(1, spans):
        f, t = frames[i], i / spans
        half = width * math.sin(math.pi * t ** (math.log(0.5) / math.log(widest))) ** 0.8
        a = fold[0] + (fold[1] - fold[0]) * t
        rings.append([f[0], _edge(f, half, a, 1, roll=roll), f[0] - f[3] * thick, _edge(f, half, a, -1, roll=roll)])
    rings.append([frames[-1][0]])
    shell = loft(rings)
    top, under, tip = (propkit.SWATCH[c] for c in colors)
    for i, f in enumerate(shell.bm.faces):
        f[shell.layer] = under if i % 4 in (1, 2) else tip if i // 4 >= spans - tips else top
    return shell


def curve(points, t):
    """A Bezier curve through the first and last point, at 0 <= t <= 1."""
    pts = [Vector(p) for p in points]
    while len(pts) > 1:
        pts = [a.lerp(b, t) for a, b in zip(pts, pts[1:])]
    return pts[0]


def trunk(points, foot=0.85, top=0.5, swell=0.3, rings=9, sides=6, seed=1):
    """A trunk of stacked, slightly flaring pieces along a Bezier curve, with a dark ledge on
    each. Returns the shell and the middle of its top."""
    rnd = random.Random(seed)
    # Pieces get shorter toward the top.
    stops = [0.0]
    for i in range(rings):
        stops.append(stops[-1] + (1.25 - 0.5 * i / rings) * rnd.uniform(0.9, 1.1))
    stops = [s / stops[-1] for s in stops]
    out, colors = [], []

    def ring(t, r):
        p = curve(points, t)
        along = (curve(points, min(1, t + 0.01)) - curve(points, max(0, t - 0.01))).normalized()
        u = Vector((0, 1, 0)).cross(along).normalized()
        v = along.cross(u)
        out.append([p + (u * math.cos(a) + v * math.sin(a)) * r for a in (2 * math.pi * (k + 0.5) / sides for k in range(sides))])

    def radius(t):
        height = max(0.0, curve(points, t).z)
        return foot + (top - foot) * t**0.8 + swell * math.exp(-height / 1.3)

    for i in range(rings):
        a, b = stops[i], stops[i + 1]
        ledge = 0.28 / 22
        ring(a if i == 0 else a + ledge, radius(a) * (1.0 if i == 0 else 0.95))
        ring(b, radius(b) * 1.1)
        colors += ["Trunk", "TrunkDark"]
    for p in out[0]:
        p.z = points[0][2]  # flat underneath
    shell = loft(out)
    at = min((curve(points, i / 200) for i in range(80)), key=lambda p: abs(p.z))
    print(f"NOTE  the trunk meets the ground at {at.x:.2f}, {at.y:.2f}, and ends at {tuple(points[-1])}")
    for i, f in enumerate(shell.bm.faces):
        band = i // sides
        f[shell.layer] = propkit.SWATCH[colors[band] if band < len(colors) - 1 else "TrunkDark"]
    return shell, curve(points, 1)


def coconuts(m, crown, turns, radius=0.52, out=0.72, down=0.85, seed=3):
    rnd = random.Random(seed)
    for turn in turns:
        a, r = math.radians(turn), radius * rnd.uniform(0.92, 1.08)
        nut = lathe([(0, -r * 1.1), (r * 0.85, -r * 0.5), (r * 0.85, r * 0.45), (0, r)], 6, "Z", "Coconut")
        nut.rotate("X", rnd.uniform(-20, 20)).rotate("Y", rnd.uniform(-20, 20))
        m.add(nut.move(*(crown + Vector((math.cos(a) * out, math.sin(a) * out, -down - rnd.uniform(0, 0.25))))))


def check_reach(leaves, crown):
    far = max((v.co - crown).length for s in leaves for v in s.bm.verts)
    print(f"NOTE  furthest leaf {far:.2f} from the top of the trunk")
    assert far <= REACH, f"a leaf is {far:.2f} from the top of the trunk"


def crown_of(m, top, layers, seed):
    """Fronds in layers around `top`. Each layer is a dict of `frond` arguments, with `count`,
    `turn` (of the first one) and `reach`, how far from `top` its furthest point is."""
    rnd = random.Random(seed)
    leaves = []
    for layer in layers:
        layer = dict(layer)
        count, first, reach = layer.pop("count"), layer.pop("turn"), layer.pop("reach")
        tipped = layer.pop("tipped", ())
        base = layer.pop("base", 0.0)
        for i in range(count):
            turn = first + 360 * i / count + rnd.uniform(-9, 9)
            a = math.radians(turn)
            args = dict(layer)
            args["rise"] += rnd.uniform(-8, 8)
            args["drop"] += rnd.uniform(-9, 9)
            args["tips"] = tipped[i] if i < len(tipped) else 0
            args.update(turn=turn, sway=rnd.uniform(-20, 20), roll=rnd.uniform(-12, 12),
                        start=top + Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, base)))
            # Scale the length until the furthest point is where it should be.
            want, length = reach * rnd.uniform(0.94, 1.0), 12.0
            for _ in range(12):
                leaf = frond(length=length, **args)
                length *= want / max((v.co - top).length for v in leaf.bm.verts)
            leaves.append(leaf)
    m.add(*leaves)
    # A bud that hides where the fronds meet.
    m.add(lathe([(0, -0.5), (0.62, -0.1), (0.5, 0.5), (0, 1.3)], 6, "Z", "LeafDark").move(*top))
    check_reach(leaves, top)
    return leaves

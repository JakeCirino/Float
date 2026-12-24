"""Sandbags: a low wall, two courses laid like bricks.

Only one color, so the bags read through shape. Every bag is a fat pillow that rests flat,
bulges at the sides and pinches in at the ends, which leaves deep creases between them. The
upper row starts and ends with a bag turned crosswise, its tied neck showing.
"""

from bmesh.utils import face_split
from propkit import *

p = Prop("Sandbags")

# Cross-section of a full bag, as (across, up) from -1 to 1: flat on the ground, tucked well
# under, fattest below the middle, slumped shoulders. Bags with others on top are squashed flatter.
SECTION = [(-0.6, -1), (0.6, -1), (0.98, -0.5), (0.94, 0.25), (0.56, 0.92), (-0.56, 0.92), (-0.94, 0.25), (-0.98, -0.5)]
SQUASHED = [(u * 1.25 if v > 0.9 else u, v) for u, v in SECTION]
# At a sewn end the tuck runs out, so the fold above it goes round the end in a level line.
END = [(u, -0.9 if v == -0.5 else v) for u, v in SECTION]


def ring(x, width, low, high, lean=0.0, section=SECTION):
    """One section at x, `width` wide in total and reaching from z = low to high."""
    mid, half = (low + high) / 2, (high - low) / 2
    return [(x, u * width / 2 + lean, mid + v * half) for u, v in section]


def gather(x, radius, z, ruffle=0.0):
    """A round section of the neck. `ruffle` pulls in every other point, like gathered cloth."""
    out = []
    for i in range(8):
        t = math.radians(247.5 + 45 * i)
        r = radius * (1 - ruffle * (i % 2))
        out.append((x, r * math.cos(t), z + r * math.sin(t)))
    return out


def plump(shell):
    """Split every warped quad along the diagonal that bulges out, so no facet folds inward."""
    for f in list(shell.bm.faces):
        if len(f.verts) != 4:
            continue
        a, b, c, d = f.verts
        n = (c.co - a.co).cross(d.co - b.co).normalized()
        warp = n.dot((a.co + c.co) / 2 - (b.co + d.co) / 2)
        if abs(warp) > 0.004:
            face_split(f, *((a, c) if warp > 0 else (b, d)))
    shell._tidy()
    return shell


def bag(length, width, height, sag=0.0, crown=0.0, bulge=0.0, lean=0.0, section=SECTION):
    """A bag along X, centered, resting on z = 0. `sag` drops the middle of its underside into
    the gap below, `crown` lifts the middle of its top. Ends are sewn flat, like a pillow."""
    a, h = length / 2, height
    return plump(loft([
        ring(-a, width * 0.76, h * 0.23, h * 0.6, section=END),
        ring(-a * 0.76, width * 0.96, 0, h * 0.94, section=section),
        ring(a * 0.04, width + bulge, -sag, h + crown, lean, section),
        ring(a * 0.76, width * 0.96, 0, h * 0.94, section=section),
        ring(a, width * 0.76, h * 0.23, h * 0.6, section=END),
    ], "Sand"))


def tied_bag(length, width, height):
    """Like `bag`, but its +X end is gathered into a neck that flares into a thick ruffle."""
    a, h = length / 2, height
    return plump(loft([
        ring(-a, width * 0.72, h * 0.23, h * 0.64, section=END),
        ring(-a * 0.72, width, 0, h * 0.97),
        ring(a * 0.4, width, 0, h),
        gather(a * 0.76, 0.16, h * 0.54),
        gather(a * 0.92, 0.37, h * 0.56, ruffle=0.14),
        gather(a, 0.26, h * 0.56),
    ], "Sand"))


# Lower course: three bags, squashed wide by the ones on top.
for x, length, width, height, lean, tilt, yaw in (
        (-2.0, 2.1, 1.95, 1.0, 0.04, 1.5, 2), (0.02, 2.05, 1.88, 1.04, -0.05, -1.0, -3), (2.01, 2.08, 1.95, 0.98, 0.02, -2.0, 2)):
    p.add(bag(length, width, height, crown=0.1, bulge=0.06, lean=lean, section=SQUASHED).rotate("Y", tilt).rotate("Z", yaw).move(x, 0, -1.0))

# Upper course, half a bag along: two bags slumping into the joints below them.
for x, length, width, height, lean, tilt, yaw in (
        (-1.0, 2.08, 1.86, 1.0, -0.03, -2.0, -2.5), (1.02, 2.1, 1.9, 0.98, 0.04, 2.5, 3)):
    p.add(bag(length, width, height, sag=0.2, crown=0.03, bulge=0.05, lean=lean).rotate("Y", tilt).rotate("Z", yaw).move(x, 0, -0.02))

# Its ends: bags turned crosswise, one tied at the front and one at the back.
tied = []
for x, turn, tilt in ((-2.47, 94, 2), (2.48, -87, -2)):
    tied.append(p.add(tied_bag(2.02, 1.08, 1.07).rotate("X", tilt).rotate("Z", turn).move(x, 0, -0.1)))

# Stretch the pile the last few hundredths, so it fills its box exactly.
verts = [v.co for s in p.shells for v in s.bm.verts]
lo = [min(v[i] for v in verts) for i in range(3)]
hi = [max(v[i] for v in verts) for i in range(3)]
print("NOTE  before fitting", [(round(l, 3), round(h, 3)) for l, h in zip(lo, hi)])
for s in p.shells:
    s.deform(lambda v: [(v[i] - lo[i]) / (hi[i] - lo[i]) * p.size[i] - p.size[i] / 2 for i in range(3)])



NECKS = {v.co.to_tuple(3) for s in tied for v in list(s.bm.verts)[-24:]}


def crease(obj):
    """Shade the bags smooth, except for a crisp fold where they tuck under. Smoothing across
    that edge leaves a ragged line between light and shadow."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    for e in bm.edges:
        if any(v.co.to_tuple(3) in NECKS for v in e.verts):
            continue
        low, high = sorted(f.normal.z for f in e.link_faces)
        e.smooth = not (low < -0.45 < high and math.degrees(e.calc_face_angle(0)) > 25)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


join = p._join
p._join = lambda angle: crease(join(angle))
p.finish(smooth_angle=100)

"""Concrete highway (Jersey) barrier: one solid shell, striped and chipped by cutting it.

The stripes are cuts across the upper faces, painted, so nothing is stacked. Each cut
plane runs through the whole depth, so a stripe wraps over the top and down the back.
"""

from propkit import *

p = Prop("ConcreteBarrier")

FOOT, KNEE, TOP = -1.0, -0.3, 1.5  # z where the foot ends, the slope ends, the top
SLOTS = ((-2.75, -1.45), (1.45, 2.75))  # x range of each lifting slot

# half profile (y, z), from the foot up
half = [(1.0, FOOT), (0.56, KNEE), (0.42, TOP - 0.14), (0.28, TOP)]
profile = half + [(-y, z) for y, z in reversed(half)]
xs = [-4.0] + [x for slot in SLOTS for x in slot] + [4.0]

# The body with its slots open. Only the foot line gets points at the slot edges. n-gons
# are fine here, since the kit triangulates them.
verts, index = [], {}


def v(x, y, z):
    key = (x, y, z)
    if key not in index:
        index[key] = len(verts)
        verts.append(key)
    return index[key]


faces = []
for x in (-4.0, 4.0):
    faces.append([v(x, y, z) for y, z in profile])
    faces.append([v(x, 1, FOOT), v(x, -1, FOOT), v(x, -1, -1.5), v(x, 1, -1.5)])
for (y0, z0), (y1, z1) in zip(profile, profile[1:]):
    low = [v(x, y0, z0) for x in (xs if z0 == FOOT else (-4.0, 4.0))]
    high = [v(x, y1, z1) for x in (xs if z1 == FOOT else (-4.0, 4.0))]
    faces.append(low + high[::-1])
for i, (a, b) in enumerate(zip(xs, xs[1:])):
    if i % 2:  # slot roof
        faces.append([v(a, 1, FOOT), v(b, 1, FOOT), v(b, -1, FOOT), v(a, -1, FOOT)])
        continue
    for y in (1, -1):
        faces.append([v(a, y, FOOT), v(b, y, FOOT), v(b, y, -1.5), v(a, y, -1.5)])
    faces.append([v(a, 1, -1.5), v(b, 1, -1.5), v(b, -1, -1.5), v(a, -1, -1.5)])
    for x in (a, b):
        if abs(x) < 4:  # slot walls
            faces.append([v(x, 1, FOOT), v(x, -1, FOOT), v(x, -1, -1.5), v(x, 1, -1.5)])
body = p.add(Shell(verts, faces, "Gray"))


def cut(point, normal, where=None, chip=False):
    """Split the faces where `where(center, normal)` holds along a plane. `chip` throws
    away what is on the normal's side and closes the hole."""
    bm = body.bm
    fs = [f for f in bm.faces if where is None or where(f.calc_center_median(), f.normal)]
    geom = list({e for f in fs for e in (*f.verts, *f.edges)}) + fs
    out = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=point, plane_no=normal, clear_outer=chip)
    if chip:
        rim = [e for e in out["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        for f in bmesh.ops.holes_fill(bm, edges=rim, sides=0)["faces"]:
            f[body.layer] = SWATCH["Gray"]
    body._tidy()


# three wide stripes leaning toward +X, over everything above the knee but the ends
LEAN, WIDE = 0.6, 0.62  # x gained per z; half the width along x
upper = lambda c, n: c.z > KNEE and abs(n.x) < 0.9
stripes = (-2.45, 0.0, 2.45)
for x in stripes:
    for side in (-WIDE, WIDE):
        cut((x + side, 0, 0.6), (1, 0, -LEAN), upper)
body.paint("Yellow", lambda c, n: upper(c, n) and any(abs(c.x - LEAN * (c.z - 0.6) - x) < WIDE for x in stripes))

def bite(shell):
    """Subtract a shell from the body. Its own faces become the broken surface."""
    objs = []
    for b in (body.bm, shell.bm):
        mesh = bpy.data.meshes.new("tmp")
        b.to_mesh(mesh)
        objs.append(bpy.data.objects.new("tmp", mesh))
        bpy.context.scene.collection.objects.link(objs[-1])
    mod = objs[0].modifiers.new("cut", "BOOLEAN")
    mod.operation, mod.solver, mod.object = "DIFFERENCE", "EXACT", objs[1]
    done = objs[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
    body.bm = bmesh.new()
    body.bm.from_mesh(done.to_mesh())
    body.layer = body.bm.faces.layers.int["swatch"]
    body._tidy()
    for o in objs:
        bpy.data.objects.remove(o)


# Broken corners. The top one has two facets so it looks snapped, not beveled. The foot
# cuts lean outward going up, or they would slice the whole end off.
cut((3.3, 0, 1.5), (0.6, 0.3, 1), chip=True)
cut((4, 0, 0.72), (1, 0.2, 0.3), chip=True)
cut((-3.55, 0, 1.5), (-1, -0.35, 0.8), chip=True)
cut((4, 0.55, -1.0), (0.8, 1, -0.3), chip=True)
cut((-4, -0.55, -1.0), (-0.8, -1, -0.3), chip=True)
# and a notch knocked through the top edge between two stripes, skewed so it looks broken
bite(loft([[(x + 0.25 * y, y, z) for x, z in ((1.33, 1.52), (1.9, 1.12), (2.16, 1.52))] for y in (0.7, -0.7)], "Gray"))

p.finish(smooth_angle=10)  # flat facets: the slope change is what says "Jersey barrier"

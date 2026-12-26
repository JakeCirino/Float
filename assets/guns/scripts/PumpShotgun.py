"""PumpShotgun: a Remington 870 with an 18.5 in barrel, wood stock and ribbed wood pump.

Along Y, in studs (1 in is 0.127): butt -2.45, wrist -1.08, receiver -0.88 to 0.2, pump
0.72 to 1.53, magazine cap 1.64 to 1.78, muzzle 2.45.

The bolt is part of the Pump piece. In the real gun the pump's action bars push it, so the
two always move together, and pumping opens the ejection port with no third piece.
"""

from gunkit import *

BORE_Z = 0.385  # the barrel's axis
TUBE_Z = 0.195  # the magazine tube's axis
BARREL_R, TUBE_R = 0.062, 0.072

RECEIVER = (-0.88, 0.2)  # rear and front
RECEIVER_W = 0.115  # half width
CAVITY_W = 0.093  # half width of the space inside it
PORT = (-0.27, 0.1)  # ejection port, rear and front
LOADING = (-0.34, 0.11)  # loading port in the underside: a shell is 0.4 long, 0.14 wide

PUMP = (0.72, 1.53)
PUMP_TRAVEL = 0.5  # leaves 0.02 between the pump and the receiver
BAR = (0.077, 0.089)  # action bars, inner and outer x
GROOVES = 5

g = Gun("PumpShotgun")
g.point("Grip", (0, -1.08, 0.12))
g.point("LeftHand", (0, sum(PUMP) / 2, 0.05))
g.point("Muzzle", (0, 2.45, BORE_Z))
g.point("Eject", (RECEIVER_W, sum(PORT) / 2, 0.388))


def span(x, y, z, color=None):
    """A box from its (low, high) on each axis."""
    return box([b - a for a, b in (x, y, z)], [(a + b) / 2 for a, b in (x, y, z)], color)


# ---------------------------------------------------------------------- body

body = g.piece("Body")

# Receiver: a chamfered slab that slopes down to the stock at the rear.
def receiver_ring(y, top, w=RECEIVER_W, low=0.1, c=0.03):
    half = [(w - 0.02, low), (w, low + 0.02), (w, top - c), (w - c, top)]
    return [(x, y, z) for x, z in half] + [(-x, y, z) for x, z in reversed(half)]


rear, front = RECEIVER
receiver = loft([
    receiver_ring(rear, 0.405), receiver_ring(-0.81, 0.46), receiver_ring(-0.72, 0.47),
    receiver_ring(front - 0.015, 0.47), receiver_ring(front, 0.455, RECEIVER_W - 0.015, 0.115),
], "Black")
# Milled lines that catch the light where the player sees most of it: the left side, and a
# sighting groove along the top.
left = lambda c, n: n.x < -0.99 and abs(c.y + 0.27) < 0.05 and abs(c.z - 0.28) < 0.03
top = lambda c, n: n.z > 0.99 and abs(c.y + 0.27) < 0.05 and abs(c.x) < 0.01
receiver.inset(0.047, 0, left).inset(0.007, -0.01, left)
receiver.inset(0.045, 0, top).inset(0.007, -0.01, top)
bars = [span(sorted((s * 0.074, s * (CAVITY_W - 0.001))), (0.08, 0.3), (0.163, 0.227)) for s in (-1, 1)]
cut(
    receiver,
    # The loading port goes first: a cavity cut before it would be sealed in, which confuses
    # the later cuts.
    span((-0.072, 0.072), LOADING, (0.0, 0.2)),
    span((-CAVITY_W, CAVITY_W), (-0.79, 0.12), (0.118, 0.447)),  # room for the bolt and bars
    span((0.06, 0.2), PORT, (0.335, 0.438)),  # ejection port
    *bars,  # slots the action bars slide through
    color="Black",
)
body.add(receiver)

# Inside the loading port: the raised carrier, and the trigger housing behind it.
body.add(span((-0.06, 0.06), (-0.4, 0.06), (0.285, 0.305), "Gray"))
body.add(span((-0.066, 0.066), (-0.46, -0.36), (0.11, 0.295), "Black"))

# Pins and the safety button, right through the receiver.
for y in (-0.4, -0.7):  # low enough for the action bars to pass over them
    body.add(cylinder(0.016, 2 * RECEIVER_W + 0.012, "X", 6, (0, y, 0.143), "Gray"))

# Trigger guard, with the safety's cross-bolt in its rear web, and the trigger.
outer = [(-0.36, 0.11), (-0.36, 0.08), (-0.43, 0.02), (-0.47, -0.06), (-0.7, -0.06), (-0.75, 0.0), (-0.84, 0.07), (-0.84, 0.11)]
inner = [(-0.44, 0.085), (-0.44, 0.075), (-0.455, 0.02), (-0.485, -0.035), (-0.69, -0.035), (-0.725, 0.01), (-0.735, 0.075), (-0.735, 0.085)]
body.add(hollow_prism(outer, inner, 0.09, "X", color="Black"))
body.add(cylinder(0.018, 0.12, "X", 6, (0, -0.775, 0.065), "Gray"))
body.add(prism([(-0.6, 0.1), (-0.625, 0.03), (-0.6, -0.02), (-0.615, -0.022), (-0.65, 0.03), (-0.65, 0.1)], 0.035, "X", color="Gray"))

# Barrel, with a bright breech end that shows when the bolt is back, and the bead sight.
body.add(pipe(BARREL_R, 0.046, 2.45 - 0.17, center=(0, (2.45 + 0.17) / 2, BORE_Z), color="Black"))
body.add(pipe(0.06, 0.044, 0.1, segments=8, center=(0, 0.1, BORE_Z), color="Gray"))
body.add(cylinder(0.014, 0.03, "Z", 6, (0, 2.36, 0.455), "Gray"))
body.add(sphere(0.02, 6, 4, "Z", (0, 2.36, 0.48), "Gray"))

# Magazine tube, open at the rear where shells go in. The barrel's ring slips over it and
# the cap holds that on.
body.add(pipe(TUBE_R, 0.066, 1.66 - 0.1, center=(0, (1.66 + 0.1) / 2, TUBE_Z), color="Gray"))
body.add(cylinder(0.088, 0.08, "Y", 12, (0, 1.595, TUBE_Z), "Black"))
body.add(span((-0.03, 0.03), (1.56, 1.63), (0.25, 0.34), "Black"))
body.add(lathe([(0.084, 1.645), (0.084, 1.75), (0.066, 1.78)], 12, "Y", "Gray").move(0, 0, TUBE_Z))

# Stock: slices from the receiver to the butt, as (y, top, bottom, half width).
SLICES = [
    (-0.87, 0.39, 0.105, 0.1),
    (-0.96, 0.345, 0.06, 0.09),
    (-1.1, 0.265, -0.01, 0.085),
    (-1.22, 0.235, -0.085, 0.088),
    (-1.3, 0.255, -0.12, 0.092),
    (-1.4, 0.275, -0.13, 0.097),
    (-1.9, 0.225, -0.305, 0.112),
    (-2.36, 0.18, -0.47, 0.12),
]


def stock_ring(y, top, low, w):
    h, mid = (top - low) / 2, (top + low) / 2
    half = [(0, 1), (0.62, 0.86), (1, 0.45), (1, -0.4), (0.62, -0.86), (0, -1)]
    right = [(w * x, y, mid + h * z) for x, z in half]
    return right + [(-x, y, z) for x, y, z in reversed(right[1:-1])]


body.add(loft([stock_ring(*s) for s in SLICES], "Brown"))

# Butt pad, over a thin spacer.
body.add(loft([stock_ring(-2.35, 0.178, -0.466, 0.114), stock_ring(-2.385, 0.175, -0.476, 0.114)], "Gray"))
body.add(loft([stock_ring(-2.375, 0.18, -0.48, 0.123), stock_ring(-2.43, 0.175, -0.5, 0.123), stock_ring(-2.45, 0.15, -0.485, 0.105)], "Black"))

# ---------------------------------------------------------------------- pump

pump = g.piece("Pump", move=(0, -PUMP_TRAVEL, 0))


# Ribbed wood grip, hollow around the tube, with a trough on top for the barrel.
def pump_ring(y, sink=0.0):
    """The outside, sunk toward the tube by `sink` except in the trough."""
    half = [(0, 0.309), (0.1, 0.335), (0.15, 0.25), (0.15, 0.14), (0.095, 0.055), (0, 0.045)]
    out = []
    for i, (x, z) in enumerate(half):
        v = Vector((x, z - TUBE_Z))
        if i:
            v -= v.normalized() * sink
        out.append((v.x, y, v.y + TUBE_Z))
    return out + [(-x, y, z) for x, y, z in reversed(out[1:-1])]


def bore_ring(y, r=0.086):
    return [(r * math.sin(a), y, TUBE_Z + r * math.cos(a)) for a in (math.radians(36 * i) for i in range(10))]


low, high = PUMP
rings = [pump_ring(low, 0.02), pump_ring(low + 0.03)]
pitch = (high - low - 0.06) / GROOVES
for i in range(GROOVES):
    y = low + 0.03 + pitch * (i + 0.5)
    rings += [pump_ring(y - 0.026), pump_ring(y, 0.022), pump_ring(y + 0.026)]
rings += [pump_ring(high - 0.03), pump_ring(high, 0.02), bore_ring(high), bore_ring(low)]
pump.add(loft(rings, "Brown", closed=True))

# Action bars, back through the receiver's slots, and arms up to the bolt.
for s in (-1, 1):
    x = sorted((s * BAR[0], s * BAR[1]))
    pump.add(span(x, (-0.24, low + 0.1), (0.17, 0.22), "Gray"))
    pump.add(span([v - 0.004 * (1 if v > 0 else -1) for v in x], (-0.23, -0.05), (0.2, 0.332), "Gray"))

# Bolt, which fills the ejection port while the action is closed.
pump.add(span((-0.082, 0.082), (-0.26, 0.04), (0.325, 0.437), "Gray").bevel(0.014, where=lambda c, d: abs(d.y) > 0.9))

g.finish()

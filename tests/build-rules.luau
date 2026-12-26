--!strict
-- Run with: lune run tests/build-rules
local BuildRules = require("../src/shared/BuildRules")
local Config = require("../src/shared/Config")
local Shapes = require("../src/shared/Shapes")

local MAX = Config.Build.MaxRaftSize
local V = vector.create
local LEVEL = { V(1, 0, 0), V(0, 1, 0), V(0, 0, 1) }

local function def(shape: "Block" | "Cylinder" | "Ball", x: number, y: number, z: number): Config.RaftPartDef
	return {
		id = "Test", name = "Test", price = 1, density = 0.5, health = 1,
		size = { x, y, z }, shape = shape, material = "Wood", color = "#FFFFFF",
	}
end

-- Turns directions around an axis, by degrees.
local function turn(axes: { vector }, around: vector, degrees: number): { vector }
	local c, s = math.cos(math.rad(degrees)), math.sin(math.rad(degrees))
	local result = {}
	for i, v in axes do
		result[i] = v * c + vector.cross(around, v) * s + around * (vector.dot(around, v) * (1 - c))
	end
	return result
end

local cube = def("Block", 2, 2, 2)
local drum = def("Cylinder", 4, 4, 4)
local ball = def("Ball", 4, 4, 4)

-- Positions are of the center.
local function at(part: Config.RaftPartDef, x: number, y: number, z: number, axes: { vector }?): Shapes.Shape
	return BuildRules.shape(part, V(x, y, z), axes or LEVEL)
end

local function near(a: number, b: number, tolerance: number?): boolean
	return math.abs(a - b) <= (tolerance or 0.01)
end

local function gap(a: Shapes.Shape, b: Shapes.Shape): number
	local one, toward = Shapes.gap(a, b)
	local other, back = Shapes.gap(b, a)
	assert(near(one, other, 0.002), `gaps are the same both ways, not {one} and {other}`)
	assert(one <= 0 or vector.magnitude(toward + back) < 0.05, "directions are opposite")
	return one
end

-- Gaps
local diagonal = turn(LEVEL, V(0, 1, 0), 45)
assert(near(gap(at(cube, 0, 0, 0), at(cube, 5, 0, 0)), 3), "face to face")
assert(near(gap(at(cube, 0, 0, 0), at(cube, 2, 0.7, 0.3)), 0), "flush")
assert(near(gap(at(cube, 0, 0, 0), at(cube, 1.95, 0, 0)), -0.05), "a shallow overlap")
assert(gap(at(cube, 0, 0, 0), at(cube, 0, 0, 0)) < -0.05, "the same spot")
assert(gap(at(cube, 0, 0, 0), at(def("Block", 12, 12, 12), 1, 2, 3)) < -0.05, "one inside the other")
assert(near(gap(at(cube, 0, 0, 0), at(cube, 5, 0, 0, diagonal)), 4 - math.sqrt(2), 0.05), "edge to face")
assert(near(gap(at(cube, 0, 0, 0), at(cube, 4, 4, 0)), math.sqrt(8), 0.05), "edge to edge")
assert(near(gap(at(ball, 0, 0, 0), at(ball, 3, 4, 0)), 1), "balls")
assert(near(gap(at(drum, 0, 0, 0), at(drum, 0, 3, 4)), 1), "drums side by side")
assert(near(gap(at(drum, 0, 0, 0), at(cube, 4, 0, 0)), 1), "off the end of a drum")
assert(near(gap(at(drum, 0, 0, 0), at(drum, 0, 5, 0, turn(LEVEL, V(0, 1, 0), 30))), 1), "crossed drums")

-- Random pairs, checked by looking for a flat plane between them: the best plane
-- can't separate them by more than the gap, and the one the gap reports has to
-- separate them by all of it.
math.randomseed(1)
local function randomDirection(): vector
	while true do
		local v = V(math.random() * 2 - 1, math.random() * 2 - 1, math.random() * 2 - 1)
		if vector.magnitude(v) > 0.1 and vector.magnitude(v) < 1 then
			return vector.normalize(v)
		end
	end
end
local function randomShape(spread: number): Shapes.Shape
	local part = Config.RaftParts[math.random(#Config.RaftParts)]
	local axes = turn(LEVEL, randomDirection(), math.random() * 360)
	return BuildRules.shape(part, V(math.random(), math.random(), math.random()) * spread, axes)
end
local apart = 0
for _ = 1, 3000 do
	local a, b = randomShape(10), randomShape(10)
	local function separation(direction: vector): number
		return vector.dot(b.center - a.center, direction) - Shapes.reach(a, direction) - Shapes.reach(b, direction)
	end
	local distance, toward = Shapes.gap(a, b)
	local best = -math.huge
	for _ = 1, 100 do
		best = math.max(best, separation(randomDirection()))
	end
	assert(best <= distance + 0.01, `{a.kind} and {b.kind}: at least {best} apart, not {distance}`)
	if distance > 0 then
		apart += 1
		-- Rounded corners make the gap up to 2 * MARGIN * (sqrt(3) - 1) too big.
		assert(separation(toward) >= distance - 0.08, `{a.kind} and {b.kind}: {separation(toward)} apart, not {distance}`)
	end
end
assert(apart > 500 and apart < 2500, `the random pairs should be a mix, but {apart} are apart`)

-- Limits
local function problem(shape: Shapes.Shape, placed: { Shapes.Shape }?): string?
	return BuildRules.problem(shape, placed or {})
end
assert(not problem(at(cube, 1, 1, 1)), "fits in the corner")
assert(not problem(at(cube, 7.123, 1.456, 9.789, turn(LEVEL, V(0, 1, 0), 33))), "any position and angle will do")
assert(not problem(at(cube, MAX[1] - 1, MAX[2] - 1, MAX[3] - 1)), "fits in the far corner")
for i = 1, 3 do
	local low, high = { 5, 5, 5 }, { 5, 5, 5 }
	low[i], high[i] = 0.9, MAX[i] - 0.9
	assert(problem(at(cube, low[1], low[2], low[3])), "can't go past the near side")
	assert(problem(at(cube, high[1], high[2], high[3])), "can't go past the far side")
end
assert(problem(at(cube, 1, 1, 1, diagonal)), "a turned part needs more room")
for _, bad in { 0 / 0, math.huge, -math.huge } do
	assert(problem(at(cube, 5, bad, 5)), `{bad} is not a position`)
end

assert(problem(at(cube, 5, 5, 5), { at(cube, 4, 4, 4) }), "parts can't overlap")
assert(not problem(at(cube, 5, 5, 5), { at(cube, 3, 5, 5) }), "parts can sit flush")
assert(not problem(at(drum, 5, 5, 5), { at(cube, 5, 7.6, 7.6) }), "beside a drum's curve is free")
assert(problem(at(def("Block", 4, 4, 4), 5, 5, 5), { at(cube, 5, 7.6, 7.6) }), "but not beside a block's corner")

local full = {}
for i = 1, Config.Build.MaxParts do
	table.insert(full, at(def("Block", 1, 1, 1), i % 20 + 1, i // 20 + 1, 1))
end
assert(problem(at(cube, 10, 10, 10), full), "can't go over the part limit")
table.remove(full)
assert(not problem(at(cube, 10, 10, 10), full), "the last part still fits")

-- Rotations from clients
assert(BuildRules.isRotation(LEVEL) and BuildRules.isRotation(turn(LEVEL, randomDirection(), 77)))
assert(not BuildRules.isRotation({ V(2, 0, 0), V(0, 1, 0), V(0, 0, 1) }), "stretched")
assert(not BuildRules.isRotation({ V(1, 0, 0), V(0, 1, 0), V(0, 0, -1) }), "mirrored")
assert(not BuildRules.isRotation({ V(1, 0, 0), V(1, 0, 0), V(0, 0, 1) }), "flattened")
assert(not BuildRules.isRotation({ V(0 / 0, 0, 0), V(0, 1, 0), V(0, 0, 1) }), "NaN")

-- Aiming. The drum fills 8 to 12 on X and Z, and 0 to 4 on Y.
local function aimsAt(placed: { Shapes.Shape }, start: vector, direction: vector, wanted: vector?): boolean
	local spot = BuildRules.aim(placed, at(cube, 0, 0, 0), start, direction)
	if spot and wanted then
		return vector.magnitude(spot - wanted) < 0.02
	end
	return spot == wanted
end
local one = { at(drum, 10, 2, 10) }
assert(aimsAt({}, V(10.3, 9, 10.7), V(0, -1, 0), V(10.3, 1, 10.7)), "empty area: exactly there on the floor")
assert(aimsAt({}, V(10, 9, 10), V(0, 1, 0), nil), "at the sky")
assert(aimsAt({}, V(10, 9, 10), V(1, 0, 0), nil), "at the horizon")
assert(aimsAt({}, V(-50, 9, 999), V(0, -1, 0), V(1, 1, MAX[3] - 1)), "stays inside the area")
assert(aimsAt(one, V(10.4, 9, 10), V(0, -1, 0), V(10.4, 5, 10)), "from above: on top")
assert(aimsAt(one, V(10.4, 2, 20), V(0, 0, -1), V(10.4, 2, 13)), "from the front: in front")
assert(aimsAt(one, V(0, 1.5, 10.2), V(1, 0, 0), V(7, 1.5, 10.2)), "from the left: on the left")
assert(aimsAt(one, V(0, 0.2, 10), V(1, 0, 0), V(7, 1, 10)), "low on the side: rests on the floor")
assert(aimsAt(one, V(20, 9, 20), V(0, -1, 0), V(20, 1, 20)), "past the drum: on the floor")
assert(aimsAt(one, V(10, 9, 10), V(0, 1, 0), nil), "facing away from the drum")
assert(aimsAt({ one[1], at(drum, 10, 2, 16) }, V(10, 2, 23), V(0, 0, -1), V(10, 2, 19)), "the nearest of two")
local low = BuildRules.aim(one, at(cube, 0, 0, 0), V(10, 0.6, 20), V(0, 0, -1)) :: vector
assert(near(low.y, 1) and low.z > 12.5, "under a drum's curve: beside it, not below the floor")

-- Backing off. The second drum fills 12.5 to 16.5 on Z, so the cube can't fit between.
local two = { one[1], at(drum, 10, 2, 14.5) }
assert(aimsAt(two, V(10, 9, 12.05), V(0, -1, 0), V(10, 1, 12.05)), "no room anywhere near: stays at the pointer")
assert(problem(at(cube, 10, 1, 12.05), two), "and is refused there")
local between = BuildRules.aim(two, at(cube, 0, 0, 0), V(10, 9, 11.5), V(0, -1, 0)) :: vector
assert(not BuildRules.problem(at(cube, between.x, between.y, between.z), two), "rests on top of the gap")
local block = at(def("Block", 4, 2, 4), 10, 1, 10)
assert(aimsAt({ block }, V(12.4, 9, 10), V(0, -1, 0), V(13, 1, 10)), "on the floor right beside a part: against it")
local walls = { at(def("Block", 2, 4, 8), 5, 2, 10), at(def("Block", 8, 4, 8), 11.5, 2, 10) }
local narrow = BuildRules.aim(walls, at(cube, 0, 0, 0), V(6.25, 9, 10), V(0, -1, 0)) :: vector
assert(math.abs(narrow.x - 6.25) < 2, "stays near the pointer when nothing nearby fits")

-- Stacking on a deck that already has something tall on it, 9 to 11 on X and Z.
local deck = at(def("Block", 12, 1, 12), 10, 0.5, 10)
local stack = { deck, at(def("Block", 2, 6, 2), 10, 4, 10) }
assert(aimsAt(stack, V(11.3, 16, 10.4), V(0, -1, 0), V(12, 2, 10.4)), "on the deck beside it, level with the pointer")
assert(aimsAt(stack, V(13, 16, 10.4), V(0, -1, 0), V(13, 2, 10.4)), "further off: exactly at the pointer")
assert(aimsAt(stack, V(20, 1.4, 10.4), V(-1, 0, 0), V(12, 2, 10.4)), "low on its side: rests on the deck")
assert(aimsAt(stack, V(20, 4.4, 10.4), V(-1, 0, 0), V(12, 4.4, 10.4)), "high on its side: stays there")
assert(aimsAt(stack, V(10.4, 16, 10.4), V(0, -1, 0), V(10.4, 8, 10.4)), "on top of it")
local corner = { deck, stack[2], at(def("Block", 2, 6, 2), 12, 4, 12) }
assert(aimsAt(corner, V(11.2, 16, 10.7), V(0, -1, 0), V(12, 2, 10)), "into a corner: against both")
for x = 6, 14, 0.25 do
	assert(aimsAt({ deck }, V(x, 16, 16.2), V(0, -1, 0), V(x, 1, 17)), "along the floor beside it: doesn't drift sideways")
end
local seam = { at(cube, 5, 1, 5), at(cube, 7.005, 1, 5) }
assert(aimsAt(seam, V(6.0025, 9, 5), V(0, -1, 0), V(6.0025, 3, 5)), "at the seam between two parts: on top of them")

-- Wherever there is room, aiming at a part leaves the new one touching it.
local touched = 0
for _ = 1, 3000 do
	local target, held = randomShape(20), randomShape(1)
	target.center = V(12, 8, 12)
	local start = target.center + randomDirection() * 60
	local direction = target.center + randomDirection() - start
	local spot = BuildRules.aim({ target }, held, start, direction)
	if spot and Shapes.cast(target, start, direction) then
		held.center = spot
		if not BuildRules.problem(held, { target }) then
			assert(BuildRules.touches(held, target), `{held.kind} left {Shapes.gap(held, target)} from {target.kind}`)
			touched += 1
		end
	end
end
assert(touched > 1500, `only {touched} of the random parts fit`)

-- Touching
local function touch(a: Shapes.Shape, b: Shapes.Shape): boolean
	local result = BuildRules.touches(a, b)
	assert(result == BuildRules.touches(b, a), "touching works both ways")
	return result
end
assert(touch(at(cube, 0, 0, 0), at(cube, 2, 0.4, 0.9)), "side by side")
assert(touch(at(cube, 0, 0, 0), at(cube, 2.05, 0, 0)), "nearly side by side")
assert(not touch(at(cube, 0, 0, 0), at(cube, 2.3, 0, 0)), "a visible gap")
assert(touch(at(cube, 0, 0, 0), at(cube, 1 + math.sqrt(2), 0, 0, diagonal)), "an edge against a side")
assert(touch(at(drum, 0, 0, 0), at(drum, 0, 4, 0, diagonal)), "crossed drums")
assert(touch(at(ball, 0, 0, 0), at(cube, 0, 3, 0)), "on top of a ball")
assert(not touch(at(ball, 0, 0, 0), at(cube, 2, 3, 2)), "beside the top of a ball")

-- Pieces
assert(BuildRules.countPieces({}) == 0)
assert(BuildRules.countPieces({ at(cube, 0, 0, 0), at(cube, 4, 0, 0), at(cube, 8, 0, 0) }) == 3, "all apart")
assert(BuildRules.countPieces({ at(cube, 0, 0, 0), at(cube, 4, 0, 0), at(cube, 2, 0, 0) }) == 1, "joined by the last")
local ring = { at(cube, 0, 0, 0), at(cube, 2.05, 0, 0), at(cube, 2.05, 0, 2.05), at(cube, 0, 0, 2.05) }
assert(#BuildRules.touchingPairs(ring) >= 4, "every touching pair counts, even in a loop")
assert(BuildRules.countPieces(ring) == 1)
table.remove(ring, 1)
assert(BuildRules.countPieces(ring) == 1, "a loop holds together when it loses a part")

for _, part in Config.RaftParts do
	for i = 1, 3 do
		assert(part.size[i] <= MAX[i], `{part.id}: bigger than the biggest raft`)
	end
end

print("build-rules: OK")

--!strict
-- Run with: lune run tests/build-rules
local BuildRules = require("../src/shared/BuildRules")
local Config = require("../src/shared/Config")

local MAX = Config.Build.MaxRaftSize

local function def(shape: "Block" | "Cylinder" | "Ball", x: number, y: number, z: number): Config.RaftPartDef
	return {
		id = "Test", name = "Test", price = 1, density = 0.5, health = 1,
		size = { x, y, z }, shape = shape, material = "Wood", color = "#FFFFFF",
	}
end

local cube = def("Block", 2, 2, 2)
local drum = def("Cylinder", 4, 4, 4)
local ball = def("Ball", 4, 4, 4)

local function at(part: Config.RaftPartDef, x: number, y: number, z: number, orientation: number?): BuildRules.Box
	return BuildRules.box(part, { x, y, z }, orientation or 1)
end

-- Turning
assert(BuildRules.ORIENTATIONS == 24, "there are 24 ways to turn a box in quarter turns")
for orientation = 1, 24 do
	local x, y, z = table.unpack(BuildRules.axes(orientation))
	for i = 1, 3 do
		-- Z has to be X cross Y, or parts would come out mirrored.
		local j, k = i % 3 + 1, (i + 1) % 3 + 1
		assert(z[i] == x[j] * y[k] - x[k] * y[j], `orientation {orientation} is mirrored`)
	end
	for axis = 1, 3 do
		local turned = orientation
		for turns = 1, 4 do
			turned = BuildRules.turn(turned, axis)
			assert((turned == orientation) == (turns == 4), "four quarter turns should lead back, and no fewer")
		end
	end
end
local plank = def("Block", 6, 1, 2)
assert(table.concat(BuildRules.size(plank, 1), " ") == "6 1 2")
assert(table.concat(BuildRules.size(plank, BuildRules.turn(1, 2)), " ") == "2 1 6", "turning swaps X and Z")
assert(table.concat(BuildRules.size(plank, BuildRules.turn(1, 3)), " ") == "1 6 2", "tipping around Z stands X up")
assert(at(drum, 0, 0, 0).axis == 1 and at(drum, 0, 0, 0, BuildRules.turn(1, 3)).axis == 2, "cylinder axis follows the turn")

-- Snapping
assert(table.concat(BuildRules.snap({ 5.4, 1, 5.6 }, { 2, 2, 2 }), " ") == "4 0 5", "snaps to the nearest line")
assert(table.concat(BuildRules.snap({ -50, -50, -50 }, { 2, 2, 2 }), " ") == "0 0 0", "stays inside the near sides")
assert(
	table.concat(BuildRules.snap({ 999, 999, 999 }, { 2, 2, 2 }), " ") == `{MAX[1] - 2} {MAX[2] - 2} {MAX[3] - 2}`,
	"stays inside the far sides"
)
assert(BuildRules.isOnGrid({ 0, 3, 7 }))
for _, bad in { 0.5, 0 / 0, math.huge, -math.huge } do
	assert(not BuildRules.isOnGrid({ 0, bad, 0 }), `{bad} is not on the grid`)
end

-- Aiming. The drum fills 8 to 12 on X and Z, and 0 to 4 on Y.
local function aim(placed: { BuildRules.Box }, start: { number }, direction: { number }): string
	local spot = BuildRules.aim(placed, { 2, 2, 2 }, start, direction)
	return if spot then table.concat(spot, " ") else "nowhere"
end
local one = { at(drum, 8, 0, 8) }
assert(aim({}, { 10, 9, 10 }, { 0, -1, 0 }) == "9 0 9", "empty area: on the floor")
assert(aim({}, { 10, 9, 10 }, { 0, 1, 0 }) == "nowhere", "at the sky")
assert(aim({}, { 10, 9, 10 }, { 1, 0, 0 }) == "nowhere", "at the horizon")
assert(aim(one, { 10, 9, 10 }, { 0, -1, 0 }) == "9 4 9", "from above: on top")
assert(aim(one, { 10, 1, 20 }, { 0, 0, -1 }) == "9 0 12", "from the front: in front")
assert(aim(one, { 0, 1, 10 }, { 1, 0, 0 }) == "6 0 9", "from the left: on the left")
assert(aim(one, { 20, 9, 20 }, { 0, -1, 0 }) == "19 0 19", "past the drum: on the floor")
assert(aim(one, { 10, 9, 10 }, { 0, 1, 0 }) == "nowhere", "facing away from the drum")
assert(aim({ one[1], at(drum, 8, 0, 14) }, { 10, 1, 23 }, { 0, 0, -1 }) == "9 0 18", "the nearest of two")
-- This passes under the drum's curve and would reach the floor at Z = 11.9.
assert(aim(one, { 10, 8.1, 20 }, { 0, -1, -1 }) == "9 0 12", "low on a round part: in front, not on top of it")

-- Limits
assert(BuildRules.problem(at(cube, 0, 0, 0), {}) == nil)
assert(BuildRules.problem(at(cube, MAX[1] - 2, MAX[2] - 2, MAX[3] - 2), {}) == nil, "can fill the last corner")
for i = 1, 3 do
	local low, high = { 0, 0, 0 }, { 0, 0, 0 }
	low[i], high[i] = -1, MAX[i] - 1
	assert(BuildRules.problem(BuildRules.box(cube, low, 1), {}), "can't go past the near side")
	assert(BuildRules.problem(BuildRules.box(cube, high, 1), {}), "can't go past the far side")
end
assert(BuildRules.problem(at(cube, 1, 1, 1), { at(cube, 0, 0, 0) }), "parts can't overlap")
assert(BuildRules.problem(at(cube, 0, 0, 0), { at(cube, 0, 0, 0) }), "parts can't share a spot")
assert(BuildRules.problem(at(cube, 2, 0, 0), { at(cube, 0, 0, 0) }) == nil, "parts can sit side by side")

local full = {}
for i = 1, Config.Build.MaxParts do
	assert(BuildRules.problem(at(cube, 0, 0, 0), full) == nil or i > 1, "room for the first part")
	table.insert(full, at(def("Block", 1, 1, 1), i % MAX[1], i // MAX[1], 0))
end
assert(BuildRules.problem(at(cube, 0, 10, 10), full), "can't go over the part limit")
table.remove(full)
assert(BuildRules.problem(at(cube, 0, 10, 10), full) == nil, "the last part still fits")

-- Touching
local function touch(a: BuildRules.Box, b: BuildRules.Box): boolean
	local result = BuildRules.touches(a, b)
	assert(result == BuildRules.touches(b, a), "touching works both ways")
	return result
end
assert(touch(at(cube, 0, 0, 0), at(cube, 2, 0, 0)), "side by side")
assert(touch(at(cube, 0, 0, 0), at(cube, 1, 2, 1)), "stacked off-center")
assert(not touch(at(cube, 0, 0, 0), at(cube, 3, 0, 0)), "a stud apart")
assert(not touch(at(cube, 0, 0, 0), at(cube, 2, 2, 0)), "an edge isn't enough")
assert(not touch(at(cube, 0, 0, 0), at(cube, 2, 2, 2)), "a corner isn't enough")

-- The drum lies along X, so its top is highest at Z = 2.
assert(touch(at(drum, 0, 0, 0), at(cube, 0, 4, 1)), "on top of a drum")
assert(not touch(at(drum, 0, 0, 0), at(cube, 0, 4, -1)), "over a drum's edge, with a gap below")
assert(touch(at(drum, 0, 0, 0), at(cube, 4, 1, 1)), "against the end of a drum")
assert(
	not touch(at(def("Cylinder", 1, 8, 8), 0, 0, 0), at(def("Block", 1, 1, 1), 1, 0, 0)),
	"past the corner of a drum's round end"
)
assert(touch(at(drum, 0, 0, 0), at(drum, 0, 0, 4)), "drums side by side")
assert(not touch(at(drum, 0, 0, 0), at(drum, 0, 2, 4)), "drums side by side at different heights")
assert(touch(at(drum, 0, 0, 0), at(drum, 0, 4, 0, BuildRules.turn(1, 2))), "crossed drums")
assert(touch(at(ball, 0, 0, 0), at(cube, 1, 4, 1)), "on top of a ball")
assert(not touch(at(ball, 0, 0, 0), at(cube, -1, 4, -1)), "beside the top of a ball")

-- Pieces
assert(BuildRules.countPieces({}) == 0)
assert(BuildRules.countPieces({ at(cube, 0, 0, 0), at(cube, 4, 0, 0), at(cube, 8, 0, 0) }) == 3, "all apart")
assert(BuildRules.countPieces({ at(cube, 0, 0, 0), at(cube, 4, 0, 0), at(cube, 2, 0, 0) }) == 1, "joined by the last")
local ring = { at(cube, 0, 0, 0), at(cube, 2, 0, 0), at(cube, 2, 0, 2), at(cube, 0, 0, 2) }
assert(#BuildRules.touchingPairs(ring) == 4, "every touching pair counts, even in a loop")
assert(BuildRules.countPieces(ring) == 1)
table.remove(ring, 1)
assert(BuildRules.countPieces(ring) == 1, "a loop holds together when it loses a part")

-- The parts in the shop have to work with the grid.
for _, part in Config.RaftParts do
	for i = 1, 3 do
		assert(part.size[i] % Config.Build.GridStep == 0, `{part.id}: size must fit the grid`)
		assert(part.size[i] <= MAX[i], `{part.id}: bigger than the biggest raft`)
	end
end

print("build-rules: OK")

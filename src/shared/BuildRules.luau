--!strict
-- Where raft parts can go, and which ones touch. The client uses this to preview
-- a part and the server to check it, so both always give the same answer.
--
-- Positions are studs from the corner of the build area, as { X, Y, Z }.

local Config = require("./Config")

local EPSILON = 1e-6

export type Box = {
	min: { number },
	max: { number },
	shape: "Block" | "Cylinder" | "Ball",
	axis: number, -- the axis a cylinder runs along: 1, 2 or 3 for X, Y or Z
}

-- The 24 ways to turn a part in quarter turns, as the directions its own X, Y
-- and Z point. Requests refer to them by index; 1 is the part as defined.
type Orientation = { { number } }
local orientations: { Orientation } = { { { 1, 0, 0 }, { 0, 1, 0 }, { 0, 0, 1 } } }

-- For each orientation, the one a quarter turn around X, Y or Z leads to.
local turned: { { number } } = {}

local function quarterTurn(v: { number }, axis: number): { number }
	if axis == 1 then
		return { v[1], -v[3], v[2] }
	elseif axis == 2 then
		return { v[3], v[2], -v[1] }
	end
	return { -v[2], v[1], v[3] }
end

do
	local function key(o: Orientation): string
		return table.concat(o[1], ",") .. ";" .. table.concat(o[2], ",")
	end
	local indexes = { [key(orientations[1])] = 1 }
	local index = 1
	while index <= #orientations do
		local o = orientations[index]
		turned[index] = {}
		for axis = 1, 3 do
			local next = { quarterTurn(o[1], axis), quarterTurn(o[2], axis), quarterTurn(o[3], axis) }
			local nextKey = key(next)
			if not indexes[nextKey] then
				table.insert(orientations, next)
				indexes[nextKey] = #orientations
			end
			turned[index][axis] = indexes[nextKey]
		end
		index += 1
	end
end

local BuildRules = {}

BuildRules.ORIENTATIONS = #orientations

-- The directions a part's own X, Y and Z point.
function BuildRules.axes(orientation: number): Orientation
	return orientations[orientation]
end

-- The orientation after a quarter turn around X (1), Y (2) or Z (3).
function BuildRules.turn(orientation: number, axis: number): number
	return turned[orientation][axis]
end

-- The space a part takes up once turned, as { X, Y, Z }.
function BuildRules.size(def: Config.RaftPartDef, orientation: number): { number }
	local size = { 0, 0, 0 }
	for own, direction in orientations[orientation] do
		for i = 1, 3 do
			size[i] += math.abs(direction[i]) * def.size[own]
		end
	end
	return size
end

function BuildRules.box(def: Config.RaftPartDef, corner: { number }, orientation: number): Box
	local size = BuildRules.size(def, orientation)
	local along = orientations[orientation][1] -- cylinders run along their own X
	return {
		min = { corner[1], corner[2], corner[3] },
		max = { corner[1] + size[1], corner[2] + size[2], corner[3] + size[3] },
		shape = def.shape,
		axis = if along[1] ~= 0 then 1 elseif along[2] ~= 0 then 2 else 3,
	}
end

-- The grid corner that puts a part of this size nearest to a center point while
-- keeping it inside the build area.
function BuildRules.snap(center: { number }, size: { number }): { number }
	local step = Config.Build.GridStep
	local corner = {}
	for i = 1, 3 do
		local snapped = math.round((center[i] - size[i] / 2) / step) * step
		corner[i] = math.max(0, math.min(snapped, Config.Build.MaxRaftSize[i] - size[i]))
	end
	return corner
end

-- How far along a line it enters a box, and the axis of the side it enters by.
-- Returns nil if it misses or starts past that side.
local function enter(box: Box, start: { number }, direction: { number }): (number?, number)
	local near, far, side = -math.huge, math.huge, 1
	for i = 1, 3 do
		if direction[i] ~= 0 then
			local toMin = (box.min[i] - start[i]) / direction[i]
			local toMax = (box.max[i] - start[i]) / direction[i]
			if math.min(toMin, toMax) > near then
				near, side = math.min(toMin, toMax), i
			end
			far = math.min(far, math.max(toMin, toMax))
		elseif start[i] <= box.min[i] or start[i] >= box.max[i] then
			return nil, side
		end
	end
	return if near >= 0 and near < far then near else nil, side
end

-- Where a part of this size goes when the player points along a line: against
-- the side of the first part in the way, or else on the floor. Returns nil when
-- pointing at neither. Round parts count as their whole box, so that pointing
-- just under one's curve doesn't put the new part on top of it.
function BuildRules.aim(placed: { Box }, size: { number }, start: { number }, direction: { number }): { number }?
	local nearest, target, side = math.huge, nil :: Box?, 2
	for _, box in placed do
		local distance, axis = enter(box, start, direction)
		if distance and distance < nearest then
			nearest, target, side = distance, box, axis
		end
	end
	if not target then
		if start[2] <= 0 or direction[2] >= 0 then
			return nil
		end
		nearest = -start[2] / direction[2]
	end

	local center = {}
	for i = 1, 3 do
		center[i] = start[i] + direction[i] * nearest
	end
	if not target then
		center[2] = size[2] / 2
	elseif direction[side] > 0 then
		center[side] = target.min[side] - size[side] / 2
	else
		center[side] = target.max[side] + size[side] / 2
	end
	return BuildRules.snap(center, size)
end

-- Whether a position from a client is a real point on the grid. NaN and infinity
-- fail too, since their remainder is NaN.
function BuildRules.isOnGrid(corner: { number }): boolean
	for i = 1, 3 do
		if corner[i] % Config.Build.GridStep ~= 0 then
			return false
		end
	end
	return true
end

-- Returns why a part can't be added to the ones already placed, or nil if it can.
function BuildRules.problem(box: Box, placed: { Box }): string?
	if #placed >= Config.Build.MaxParts then
		return `Your raft is at the {Config.Build.MaxParts} part limit`
	end
	for i = 1, 3 do
		if box.min[i] < 0 or box.max[i] > Config.Build.MaxRaftSize[i] then
			return "That is outside your build area"
		end
	end
	for _, other in placed do
		local overlaps = true
		for i = 1, 3 do
			if box.max[i] <= other.min[i] + EPSILON or box.min[i] >= other.max[i] - EPSILON then
				overlaps = false
				break
			end
		end
		if overlaps then
			return "Another part is in the way"
		end
	end
	return nil
end

type Patch = { center: { number }, half: { number }, round: boolean }

-- The area of a part's surface that lies against a flat plane facing along
-- `axis`, on the other two axes. Curved sides only meet a plane along a line or
-- at a point, so they get a sliver as wide as TouchGap allows.
local function patchAgainst(box: Box, axis: number): Patch
	local center, half = {}, {}
	for i = 1, 3 do
		if i ~= axis then
			table.insert(center, (box.min[i] + box.max[i]) / 2)
			local halfSize = (box.max[i] - box.min[i]) / 2
			if box.shape == "Ball" or (box.shape == "Cylinder" and axis ~= box.axis and i ~= box.axis) then
				local gap = math.min(Config.Build.TouchGap, halfSize)
				halfSize = math.sqrt(halfSize ^ 2 - (halfSize - gap) ^ 2)
			end
			table.insert(half, halfSize)
		end
	end
	local round = box.shape == "Ball" or (box.shape == "Cylinder" and axis == box.axis)
	return { center = center, half = half, round = round }
end

local function patchesMeet(a: Patch, b: Patch): boolean
	local x = math.abs(a.center[1] - b.center[1])
	local y = math.abs(a.center[2] - b.center[2])
	if a.round and b.round then
		return math.sqrt(x ^ 2 + y ^ 2) < a.half[1] + b.half[1] - EPSILON
	elseif a.round then
		a, b = b, a
	end
	if b.round then
		x, y = math.max(0, x - a.half[1]), math.max(0, y - a.half[2])
		return math.sqrt(x ^ 2 + y ^ 2) < b.half[1] - EPSILON
	end
	return x < a.half[1] + b.half[1] - EPSILON and y < a.half[2] + b.half[2] - EPSILON
end

-- Whether two parts that don't overlap are touching. Meeting only at an edge or a
-- corner doesn't count, and neither does the empty corner of a round part's box.
function BuildRules.touches(a: Box, b: Box): boolean
	for axis = 1, 3 do
		local meet = math.abs(a.max[axis] - b.min[axis]) < EPSILON or math.abs(b.max[axis] - a.min[axis]) < EPSILON
		if meet and patchesMeet(patchAgainst(a, axis), patchAgainst(b, axis)) then
			return true
		end
	end
	return false
end

-- Every pair of parts that touch, by index.
function BuildRules.touchingPairs(boxes: { Box }): { { number } }
	local pairs = {}
	for i = 1, #boxes do
		for j = i + 1, #boxes do
			if BuildRules.touches(boxes[i], boxes[j]) then
				table.insert(pairs, { i, j })
			end
		end
	end
	return pairs
end

-- How many separate pieces the parts make once touching ones are joined.
function BuildRules.countPieces(boxes: { Box }): number
	local groups = {}
	for i = 1, #boxes do
		groups[i] = i
	end
	local pieces = #boxes
	for _, pair in BuildRules.touchingPairs(boxes) do
		local from, to = groups[pair[1]], groups[pair[2]]
		if from ~= to then
			pieces -= 1
			for i, group in groups do
				if group == from then
					groups[i] = to
				end
			end
		end
	end
	return pieces
end

return BuildRules

--!strict
-- Where raft parts can go, and which ones touch. The client uses this to preview
-- a part and the server to check it, so both always give the same answer.
--
-- Parts can go anywhere in the build area, at any angle. Positions are studs from
-- the corner of the area.

local Config = require("./Config")
local Shapes = require("./Shapes")

export type Shape = Shapes.Shape

-- Parts placed against each other end up between 0 and CONTACT studs apart.
local CONTACT = 0.005
-- How much parts can overlap, or stick out of the area, before it counts. Covers
-- rounding, as positions lose a little precision on the way to the server.
local SLACK = 0.02

local DIRECTIONS = { vector.create(1, 0, 0), vector.create(0, 1, 0), vector.create(0, 0, 1) }
local UP = DIRECTIONS[2]
local AREA = vector.create(table.unpack(Config.Build.MaxRaftSize))

local BuildRules = {}

-- The space a part takes up. `axes` are the directions its own X, Y and Z point.
function BuildRules.shape(def: Config.RaftPartDef, center: vector, axes: { vector }): Shape
	local half = { def.size[1] / 2, def.size[2] / 2, def.size[3] / 2 }
	return {
		kind = def.shape,
		center = center,
		axes = axes,
		half = half,
		radius = vector.magnitude(vector.create(half[1], half[2], half[3])),
	}
end

-- Whether three directions from a client really are the axes of a turned part.
-- Written so that NaN fails.
function BuildRules.isRotation(axes: { vector }): boolean
	for i = 1, 3 do
		if not (math.abs(vector.dot(axes[i], axes[i]) - 1) < 1e-3) then
			return false
		end
	end
	-- Z has to be X cross Y, or the part would be skewed or mirrored.
	return vector.magnitude(vector.cross(axes[1], axes[2]) - axes[3]) < 1e-2
end

-- How far a part reaches from its center along X, Y and Z.
local function getExtents(shape: Shape): vector
	return vector.create(
		Shapes.reach(shape, DIRECTIONS[1]),
		Shapes.reach(shape, DIRECTIONS[2]),
		Shapes.reach(shape, DIRECTIONS[3])
	)
end

local function moveTo(shape: Shape, center: vector): Shape
	local moved = table.clone(shape)
	moved.center = center
	return moved
end

local function overlaps(a: Shape, b: Shape): boolean
	return not Shapes.isFar(a, b, 0) and Shapes.gap(a, b) < -SLACK
end

-- Moves a part in a straight line until it touches another, and returns where its
-- center ends up. That is `finish` if it slides past.
local function slide(shape: Shape, start: vector, finish: vector, other: Shape): vector
	local distance = vector.magnitude(finish - start)
	if distance < CONTACT then
		return finish
	end
	local center, heading = start, (finish - start) / distance
	for _ = 1, 32 do
		local gap, toward = Shapes.gap(moveTo(shape, center), other)
		if gap <= CONTACT then
			break
		end
		-- It can't touch before closing the gap in the direction of the gap.
		local closing = vector.dot(heading, toward)
		local step = if closing > 0 then (gap - CONTACT / 2) / closing else math.huge
		if step >= distance then
			return finish
		end
		center += heading * step
		distance -= step
	end
	return center
end

-- Where a part's center goes when the player points along a line: against the
-- surface of the first part in the way, or else on the floor. If it doesn't fit
-- there it backs off until it does, unless that would take it far from where the
-- player is pointing. Stays inside the build area. Returns nil when pointing at
-- neither. Where `shape` is doesn't matter, only its size and angle.
function BuildRules.aim(placed: { Shape }, shape: Shape, start: vector, direction: vector): vector?
	local extents = getExtents(shape)
	local function keepInside(center: vector): vector
		return vector.max(extents, vector.min(center, AREA - extents))
	end
	local function findBlocker(center: vector): Shape?
		local moved = moveTo(shape, center)
		for _, other in placed do
			if overlaps(moved, other) then
				return other
			end
		end
		return nil
	end

	local nearest, target, away = math.huge, nil :: Shape?, UP
	for _, other in placed do
		local distance, facing = Shapes.cast(other, start, direction)
		if distance and distance < nearest then
			nearest, target, away = distance, other, facing
		end
	end

	local spot
	if target then
		spot = keepInside(start + direction * nearest)
	elseif start.y > 0 and direction.y < 0 then
		spot = keepInside(start + direction * (-start.y / direction.y) + UP * extents.y)
		target = findBlocker(spot)
		if not target then
			return spot
		end
		-- Back off along the floor, to the side of the part it is already on.
		away = (spot - target.center) * vector.create(1, 0, 1)
		if vector.magnitude(away) < 1e-3 then
			return spot
		end
		away = vector.normalize(away)
	else
		return nil
	end

	local function settle(against: Shape): vector
		local clear = keepInside(spot + away * (vector.magnitude(spot - against.center) + against.radius + shape.radius))
		return slide(shape, clear, spot, against)
	end
	local first = settle(target)
	local center = first
	for _ = 1, 4 do
		local blocker = findBlocker(center)
		if not blocker then
			return center
		end
		center = settle(blocker)
		if vector.magnitude(center - first) > shape.radius then
			break
		end
	end
	return first
end

-- Returns why a part can't be added to the ones already placed, or nil if it can.
function BuildRules.problem(shape: Shape, placed: { Shape }): string?
	if #placed >= Config.Build.MaxParts then
		return `Your raft is at the {Config.Build.MaxParts} part limit`
	end
	local extents = getExtents(shape)
	local low, high = shape.center - extents, AREA - shape.center - extents
	for _, room in { low.x, low.y, low.z, high.x, high.y, high.z } do
		if not (room >= -SLACK) then -- this way around, NaN counts as outside
			return "That is outside your build area"
		end
	end
	for _, other in placed do
		if overlaps(shape, other) then
			return "Another part is in the way"
		end
	end
	return nil
end

-- Whether two parts that don't overlap are touching, or near enough to count.
function BuildRules.touches(a: Shape, b: Shape): boolean
	local most = Config.Build.TouchGap
	return not Shapes.isFar(a, b, most) and Shapes.gap(a, b) <= most
end

-- Every pair of parts that touch, by index.
function BuildRules.touchingPairs(shapes: { Shape }): { { number } }
	local pairs = {}
	for i = 1, #shapes do
		for j = i + 1, #shapes do
			if BuildRules.touches(shapes[i], shapes[j]) then
				table.insert(pairs, { i, j })
			end
		end
	end
	return pairs
end

-- How many separate pieces the parts make once touching ones are joined.
function BuildRules.countPieces(shapes: { Shape }): number
	local groups = {}
	for i = 1, #shapes do
		groups[i] = i
	end
	local pieces = #shapes
	for _, pair in BuildRules.touchingPairs(shapes) do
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

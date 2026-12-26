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

-- Parts placed against each other have a hairline gap between them. Growing them a
-- little closes it, so that pointing at the seam doesn't hit whatever is behind.
local function grow(shape: Shape, by: number): Shape
	local grown = table.clone(shape)
	grown.half = { shape.half[1] + by, shape.half[2] + by, shape.half[3] + by }
	return grown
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

-- Moves a part that is in the way of another out of it in the given direction, and
-- returns where its center ends up: touching, on that side.
local function pushOut(shape: Shape, center: vector, other: Shape, direction: vector): vector
	local reach = Shapes.reach(shape, direction) + Shapes.reach(other, direction)
	local clear = center + direction * (reach + CONTACT / 2 - vector.dot(center - other.center, direction))
	return slide(shape, clear, center, other) -- between turned or round parts there is still room
end

-- The ways a part might slide along a surface to get clear of another: square to
-- the sides of either one, or straight away from its middle.
local function getWaysAround(shape: Shape, center: vector, other: Shape, surface: vector): { vector }
	local ways = {}
	local function add(direction: vector)
		local along = direction - surface * vector.dot(direction, surface)
		if vector.magnitude(along) < 0.1 then
			return
		end
		along = vector.normalize(along)
		for _, way in ways do
			if vector.dot(way, along) > 0.9999 then
				return -- parts are often lined up, so this saves a lot of measuring
			end
		end
		table.insert(ways, along)
	end
	for i = 1, 3 do
		add(shape.axes[i])
		add(-shape.axes[i])
		add(other.axes[i])
		add(-other.axes[i])
	end
	add(center - other.center)
	return ways
end

-- Where a part's center goes when the player points along a line: on the surface
-- they point at, which is the first part in the way or else the floor. If other
-- parts are in the way there, it slides along the surface as little as it can to
-- fit beside them, and if there is no room for that it goes on top. When it doesn't
-- fit anywhere near the pointer it stays at the pointer, overlapping. Stays inside
-- the build area. Returns nil when pointing at neither. Where `shape` is doesn't
-- matter, only its size and angle.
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

	local nearest, target, surface = math.huge, nil :: Shape?, UP
	for _, other in placed do
		local distance, facing = Shapes.cast(grow(other, CONTACT), start, direction)
		if distance and distance < nearest then
			nearest, target, surface = distance, other, facing
		end
	end

	local spot
	if target then
		local point = start + direction * nearest
		spot = keepInside(pushOut(shape, point, target, surface))
		-- The edge of the area may have moved it off the surface again.
		spot = slide(shape, spot, keepInside(point), target)
	elseif start.y > 0 and direction.y < 0 then
		spot = keepInside(start + direction * (-start.y / direction.y) + UP * extents.y)
	else
		return nil
	end

	-- The nearest place to `spot` that clears `blocker`, going any of these ways.
	-- One that clears every other part too beats a nearer one that doesn't.
	local function getClear(center: vector, blocker: Shape, ways: { vector }): vector?
		local best, least, bestFits = nil :: vector?, math.huge, false
		for _, way in ways do
			local pushed = pushOut(shape, center, blocker, way)
			local moved = vector.magnitude(pushed - spot)
			local inside = vector.magnitude(keepInside(pushed) - pushed) < CONTACT
			if inside and moved <= shape.radius and (moved < least or not bestFits) then
				local fits = findBlocker(pushed) == nil
				if (fits and not bestFits) or (fits == bestFits and moved < least) then
					best, least, bestFits = pushed, moved, fits
				end
			end
		end
		return best
	end

	local function getOut(getWays: (vector, Shape) -> { vector }): vector?
		local center: vector? = spot
		for _ = 1, 4 do
			local blocker = center and findBlocker(center)
			if not center or not blocker then
				return center
			end
			center = getClear(center, blocker, getWays(center, blocker))
		end
		return if center and not findBlocker(center) then center else nil
	end

	local beside = getOut(function(center, blocker)
		local ways = getWaysAround(shape, center, blocker, surface)
		if blocker == target then
			-- Only when the floor or the edge of the area pushed it back into the part.
			table.insert(ways, surface)
			local level = surface * vector.create(1, 0, 1)
			if vector.magnitude(level) > 0.1 then
				table.insert(ways, vector.normalize(level))
			end
		end
		return ways
	end)
	return beside or getOut(function()
		return { surface }
	end) or spot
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

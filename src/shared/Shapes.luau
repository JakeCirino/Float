--!strict
-- Blocks, cylinders and balls at any angle: how far apart two are, and where a
-- line hits one. Free of Roblox APIs so Lune can test it; `vector` is the same
-- thing as a Vector3 in Roblox.

export type Shape = {
	kind: "Block" | "Cylinder" | "Ball",
	center: vector,
	axes: { vector }, -- the directions its own X, Y and Z point; cylinders run along X
	half: { number }, -- half its size along each of those
	radius: number, -- of a ball around all of it, to rule out far apart shapes cheaply
}

-- Shapes are measured from a slightly smaller core. Two that just touch then have
-- cores a known distance apart, which is far easier to measure than zero. It also
-- rounds sharp corners by a few hundredths of a stud, which is too little to see.
local MARGIN = 0.05
local MAX_STEPS = 32

local dot, cross = vector.dot, vector.cross

local Shapes = {}

-- The point furthest along a direction, from the shape's center.
local function furthest(shape: Shape, direction: vector, margin: number): vector
	local axes, half = shape.axes, shape.half
	if shape.kind == "Block" then
		local point = vector.zero
		for i = 1, 3 do
			local reach = half[i] - margin
			point += axes[i] * (if dot(direction, axes[i]) >= 0 then reach else -reach)
		end
		return point
	end

	local point = vector.zero
	local outward = direction
	if shape.kind == "Cylinder" then
		local along = dot(direction, axes[1])
		local reach = half[1] - margin
		point = axes[1] * (if along >= 0 then reach else -reach)
		outward = direction - axes[1] * along
	end
	local length = vector.magnitude(outward)
	-- Straight along a cylinder, what is left is only rounding error.
	if length <= 1e-4 * vector.magnitude(direction) then
		return point
	end
	return point + outward * ((half[2] - margin) / length)
end

-- How far a shape reaches from its center along a direction of length 1.
function Shapes.reach(shape: Shape, direction: vector): number
	return dot(furthest(shape, direction, 0), direction)
end

-- The next functions find the point of a line, triangle or tetrahedron nearest to
-- zero, and which of its corners that point depends on.
local function nearestOnLine(a: vector, b: vector): (vector, { vector })
	local ab = b - a
	local t = -dot(a, ab) / dot(ab, ab)
	if t > 0 and t < 1 then
		return a + ab * t, { a, b }
	elseif t >= 1 then
		return b, { b }
	end
	return a, { a }
end

local function nearestOnTriangle(a: vector, b: vector, c: vector): (vector, { vector })
	local normal = cross(b - a, c - a)
	local area = dot(normal, normal)
	if
		area > 1e-10
		and dot(cross(a, b), normal) >= 0
		and dot(cross(b, c), normal) >= 0
		and dot(cross(c, a), normal) >= 0
	then
		return normal * (dot(a, normal) / area), { a, b, c }
	end
	local best, corners = nearestOnLine(a, b)
	for _, other in { a, b } do
		local point, its = nearestOnLine(other, c)
		if dot(point, point) < dot(best, best) then
			best, corners = point, its
		end
	end
	return best, corners
end

-- Returns zero when the tetrahedron contains it.
local function nearestOnTetrahedron(p: { vector }): (vector, { vector })
	local best, corners = nil :: vector?, p
	for skipped = 1, 4 do
		local a, b, c = p[skipped % 4 + 1], p[(skipped + 1) % 4 + 1], p[(skipped + 2) % 4 + 1]
		local normal = cross(b - a, c - a)
		-- Only sides that zero is beyond can have the nearest point.
		if dot(-a, normal) * dot(p[skipped] - a, normal) <= 0 then
			local point, its = nearestOnTriangle(a, b, c)
			if not best or dot(point, point) < dot(best, best) then
				best, corners = point, its
			end
		end
	end
	return best or vector.zero, corners
end

-- The gap between two shapes, and the direction from the first to the second. The
-- gap is negative when they overlap: right for shallow overlaps, and otherwise
-- just -2 * MARGIN. This is the GJK algorithm.
function Shapes.gap(a: Shape, b: Shape): (number, vector)
	local between = a.center - b.center
	local nearest = if dot(between, between) > 1e-6 then between else vector.create(1, 0, 0)
	local corners: { vector } = {}
	for step = 1, MAX_STEPS do
		local corner = between + furthest(a, -nearest, MARGIN) - furthest(b, nearest, MARGIN)
		local squared = dot(nearest, nearest)
		if step > 1 and squared - dot(nearest, corner) <= 1e-4 * squared then
			break -- nothing is noticeably nearer
		end
		table.insert(corners, corner)
		local point
		if #corners == 1 then
			point = corner
		elseif #corners == 2 then
			point, corners = nearestOnLine(corners[1], corners[2])
		elseif #corners == 3 then
			point, corners = nearestOnTriangle(corners[1], corners[2], corners[3])
		else
			point, corners = nearestOnTetrahedron(corners)
		end
		if dot(point, point) < 1e-8 then
			return -2 * MARGIN, vector.zero
		elseif step > 1 and dot(point, point) >= squared then
			break -- as near as rounding allows
		end
		nearest = point
	end
	local distance = vector.magnitude(nearest)
	return distance - 2 * MARGIN, nearest / -distance
end

-- Whether two shapes are too far apart to be within `gap` of each other. Much
-- cheaper than measuring.
function Shapes.isFar(a: Shape, b: Shape, gap: number): boolean
	return vector.magnitude(a.center - b.center) > a.radius + b.radius + gap
end

-- Where a line enters a shape, as a multiple of its direction, and which way the
-- surface faces there. Returns nil if it misses, or starts inside or past it.
function Shapes.cast(shape: Shape, start: vector, direction: vector): (number?, vector)
	local offset = start - shape.center
	local near, far, normal = -math.huge, math.huge, vector.zero

	-- Flat sides: all of a block's, and the ends of a cylinder.
	local flat = if shape.kind == "Block" then 3 elseif shape.kind == "Cylinder" then 1 else 0
	for i = 1, flat do
		local axis, half = shape.axes[i], shape.half[i]
		local at, speed = dot(offset, axis), dot(direction, axis)
		if math.abs(speed) > 1e-9 then
			local enter = (-math.sign(speed) * half - at) / speed
			if enter > near then
				near, normal = enter, axis * -math.sign(speed)
			end
			far = math.min(far, (math.sign(speed) * half - at) / speed)
		elseif math.abs(at) >= half then
			return nil, normal
		end
	end

	if shape.kind ~= "Block" then
		local from, along = offset, direction
		if shape.kind == "Cylinder" then
			local axis = shape.axes[1]
			from -= axis * dot(offset, axis)
			along -= axis * dot(direction, axis)
		end
		local a, b, c = dot(along, along), dot(from, along), dot(from, from) - shape.half[2] ^ 2
		if a > 1e-9 then
			local root = b * b - a * c
			if root <= 0 then
				return nil, normal
			end
			local enter = (-b - math.sqrt(root)) / a
			if enter > near then
				near, normal = enter, vector.normalize(from + along * enter)
			end
			far = math.min(far, (-b + math.sqrt(root)) / a)
		elseif c >= 0 then
			return nil, normal
		end
	end
	return if near >= 0 and near < far then near else nil, normal
end

return Shapes

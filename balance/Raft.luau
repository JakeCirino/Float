--!strict
--!native
--!optimize 2
-- A raft without Roblox: how it floats and leans, what shots hit, and what breaks off.
--
-- Positions are in the raft's own frame, the way it was built, so parts never move. What changes
-- is each piece's `up`: which way the sky is, seen from the raft. settle() turns and lifts a piece
-- until the water carries it, so rafts capsize here too. It skips to where the raft comes to rest:
-- there are no waves, and nothing takes time.

local Assume = require("./Assumptions")
local BuildRules = require("../src/shared/BuildRules")
local Config = require("../src/shared/Config")
local Floatability = require("../src/shared/Floatability")
local Place = require("./Place")
local Shapes = require("../src/shared/Shapes")

local dot, cross = vector.dot, vector.cross
local Y = vector.create(0, 1, 0)

-- A bit of a part's volume, for working out how much of it is underwater.
type Cell = {
	center: vector,
	x: vector, -- its sides, as long as it is wide that way
	y: vector,
	z: vector,
	tall: number, -- its height whichever way it is turned, for balls; 0 for the rest
	volume: number,
}

export type Part = {
	def: Config.RaftPartDef,
	health: number,
	mass: number,
	lift: number, -- its floatability
	center: vector, -- of its mass
	middle: vector, -- of its size, where players aim
	shapes: { Shapes.Shape }, -- what shots hit
	cells: { Cell },
	touching: { number }, -- by index in the raft
	piece: Piece?, -- nil once it is destroyed
}

-- Parts that are welded together.
export type Piece = {
	parts: { Part },
	cells: { Cell },
	mass: number,
	volume: number,
	center: vector, -- of mass
	radius: number, -- of a ball around all of it
	up: vector,
	height: number, -- of `center` over the water, once settled
	bottom: number, -- how far it reaches below `center` as built, for standing on the floor
	place: vector, -- where `center` is in the arena; only X and Z
	velocity: vector,
	riders: { vector }, -- where players stand
}

export type Raft = {
	plan: Place.RaftPlan,
	price: number,
	yaw: number, -- radians it is turned in the arena
	parts: { Part },
	pieces: { Piece }, -- the ones afloat
}

local STEPS = 200 -- most tries to find where a piece settles
local MAX_TURN = 0.1 -- radians per try
local GRID = 1.5 -- studs between the spots tried for standing on
local MAX_SPOTS = 12 -- to try, before giving up on a piece
local STEEPEST = 0.7 -- how much a spot has to face up, where 1 is flat

-- Steps on a grid, nearest first.
local STEPS_OUT: { { x: number, z: number, away: number } } = {}
for x = -12, 12 do
	for z = -12, 12 do
		table.insert(STEPS_OUT, { x = x, z = z, away = math.sqrt(x * x + z * z) })
	end
end
table.sort(STEPS_OUT, function(a, b)
	return a.away < b.away
end)

local Raft = {}

local defs: { [string]: Config.RaftPartDef } = {}
for _, def in Config.RaftParts do
	defs[def.id] = def
end

local AXES = { X = vector.create(1, 0, 0), Y = Y, Z = vector.create(0, 0, 1) }

-- Reads a turn like "-Z+Y": which way the part's own X and Y point.
local function readTurn(turn: string): { vector }
	local function read(at: number): vector
		return AXES[turn:sub(at + 1, at + 1)] * (if turn:sub(at, at) == "-" then -1 else 1)
	end
	local x, y = read(1), read(3)
	return { x, y, cross(x, y) }
end

local function addCells(cells: { Cell }, shape: Shapes.Shape)
	local axes = shape.axes
	local size = { shape.half[1] * 2, shape.half[2] * 2, shape.half[3] * 2 }
	if shape.kind == "Ball" then
		local volume = math.pi / 6 * size[1] ^ 3
		table.insert(cells, { center = shape.center, x = vector.zero, y = vector.zero, z = vector.zero, tall = size[1] * 2 / 3, volume = volume })
		return
	end
	local full = size[1] * size[2] * size[3] * (if shape.kind == "Cylinder" then math.pi / 4 else 1)

	-- Where the cells go along each side, as shares of it from the middle. Two of them are put
	-- where they resist tipping as much as the solid part does.
	local spots = {}
	for i = 1, 3 do
		spots[i] = if size[i] >= 8 then { -0.375, -0.125, 0.125, 0.375 } elseif size[i] >= 2 then { -0.2887, 0.2887 } else { 0 }
		if shape.kind == "Cylinder" and i > 1 then
			spots[i] = { -0.25, 0.25 }
			size[i] *= math.sqrt(math.pi / 4)
		end
	end
	local count = #spots[1] * #spots[2] * #spots[3]
	for _, a in spots[1] do
		for _, b in spots[2] do
			for _, c in spots[3] do
				table.insert(cells, {
					center = shape.center
						+ axes[1] * (a * shape.half[1] * 2)
						+ axes[2] * (b * shape.half[2] * 2)
						+ axes[3] * (c * shape.half[3] * 2),
					x = axes[1] * (size[1] / #spots[1]),
					y = axes[2] * (size[2] / #spots[2]),
					z = axes[3] * (size[3] / #spots[3]),
					tall = 0,
					volume = full / count,
				})
			end
		end
	end
end

local function createPart(def: Config.RaftPartDef, middle: vector, axes: { vector }): Part
	local shapes: { Shapes.Shape } = {}
	if def.colliders then
		for _, collider in def.colliders do
			local size, offset = collider.size, collider.offset
			local center = middle + axes[1] * offset[1] + axes[2] * offset[2] + axes[3] * offset[3]
			table.insert(shapes, BuildRules.shape({ size = size, shape = "Block" } :: any, center, axes))
		end
	else
		table.insert(shapes, BuildRules.shape(def, middle, axes))
	end
	local cells = {}
	for _, shape in shapes do
		addCells(cells, shape)
	end
	local volume, moment = 0, vector.zero
	for _, cell in cells do
		volume += cell.volume
		moment += cell.center * cell.volume
	end
	return {
		def = def,
		health = def.health,
		mass = volume * Floatability.physicalDensity(def),
		lift = Floatability.ofPart(def),
		center = moment / volume,
		middle = middle,
		shapes = shapes,
		cells = cells,
		touching = {},
		piece = nil,
	}
end

local function createPiece(parts: { Part }): Piece
	local piece: Piece = {
		parts = parts,
		cells = {},
		mass = 0,
		volume = 0,
		center = vector.zero,
		radius = 0,
		up = Y,
		height = 0,
		bottom = 0,
		place = vector.zero,
		velocity = vector.zero,
		riders = {},
	}
	local moment = vector.zero
	for _, part in parts do
		part.piece = piece
		piece.mass += part.mass
		moment += part.center * part.mass
		for _, cell in part.cells do
			table.insert(piece.cells, cell)
			piece.volume += cell.volume
		end
	end
	piece.center = moment / piece.mass
	for _, part in parts do
		for _, shape in part.shapes do
			piece.radius = math.max(piece.radius, vector.magnitude(shape.center - piece.center) + shape.radius)
			piece.bottom = math.max(piece.bottom, piece.center.y - shape.center.y + Shapes.reach(shape, Y))
		end
	end
	return piece
end

-- Turns and lifts a piece until its weight, its riders and the water balance. Returns whether it
-- floats at all.
local function settle(piece: Piece): boolean
	local mass, moment = piece.mass, piece.center * piece.mass
	for _, rider in piece.riders do
		mass += Assume.PlayerMass
		moment += rider * Assume.PlayerMass
	end
	if piece.volume <= mass then
		return false
	end
	local center = moment / mass
	local up = piece.up
	local height = piece.height + dot(center - piece.center, up)
	for _ = 1, STEPS do
		local lift, torque = 0, vector.zero
		-- How much lift changes when it rises, and torque when it turns.
		local stiffness, turnStiffness = 0, mass
		for _, cell in piece.cells do
			local arm = cell.center - center
			local level = dot(arm, up)
			local tall = math.abs(dot(cell.x, up)) + math.abs(dot(cell.y, up)) + math.abs(dot(cell.z, up)) + cell.tall
			local wet = 0.5 - (height + level) / tall
			if wet > 0 then
				local push = cell.volume
				if wet < 1 then
					push *= wet
					local change = cell.volume / tall
					stiffness += change
					turnStiffness += change * (dot(arm, arm) - level * level)
				end
				lift += push
				torque += cross(arm, up) * push
			end
		end
		local off, twist = lift - mass, vector.magnitude(torque)
		if math.abs(off) < 2e-3 * mass and twist < 4e-3 * mass then
			break
		end
		height += math.clamp(off / math.max(stiffness, mass / 5), -1, 1)
		up = vector.normalize(up - cross(torque * math.min(1 / turnStiffness, MAX_TURN / math.max(twist, 1e-9)), up))
	end
	piece.up = up
	piece.height = height - dot(center - piece.center, up)
	return true
end

-- Turns a direction in the raft's frame into one in the arena, or back.
local function turn(piece: Piece, yaw: number, direction: vector, back: boolean): vector
	local function spin(v: vector, angle: number): vector
		local c, s = math.cos(angle), math.sin(angle)
		return vector.create(v.x * c + v.z * s, v.y, v.z * c - v.x * s)
	end
	if back then
		direction = spin(direction, -yaw)
	end
	local up = piece.up
	local result
	if up.y < -0.999 then
		result = vector.create(direction.x, -direction.y, -direction.z)
	else
		local axis = cross(up, Y) * (if back then -1 else 1)
		local once = cross(axis, direction)
		result = direction + once + cross(axis, once) / (1 + up.y)
	end
	return if back then result else spin(result, yaw)
end

-- Where a piece's center of mass is in the arena. Before the water gets there, it is on the floor.
local function getCenter(piece: Piece, level: number): vector
	return vector.create(piece.place.x, math.max(level + piece.height, Place.FloorY + piece.bottom), piece.place.z)
end

-- Turns a point in the raft's frame into one in the arena, when the water is this high.
function Raft.toArena(raft: Raft, piece: Piece, point: vector, level: number): vector
	return getCenter(piece, level) + turn(piece, raft.yaw, point - piece.center, false)
end

-- How far a point is over the water once the piece floats: below 0 it is under it.
function Raft.getHeight(piece: Piece, point: vector): number
	return piece.height + dot(point - piece.center, piece.up)
end

-- Puts a player on the best spot of a piece, as RaftBuilder.findDeck does: flat, open to the sky
-- and near the middle of the weight. Returns it, or nil if nowhere stays dry with them on it.
function Raft.board(piece: Piece): vector?
	local up = piece.up
	local side = vector.normalize(cross(up, if math.abs(up.x) < 0.9 then AXES.X else AXES.Z))
	local ahead = cross(side, up)
	local before, height = piece.up, piece.height
	local tries = 0
	for _, step in STEPS_OUT do
		if step.away * GRID > piece.radius or tries >= MAX_SPOTS then
			break
		end
		local start = piece.center + side * (step.x * GRID) + ahead * (step.z * GRID) + up * (piece.radius + 1)
		local distance, facing = math.huge, 0
		for _, part in piece.parts do
			for _, shape in part.shapes do
				local out = shape.center - start
				if dot(out, out) - dot(out, up) ^ 2 < shape.radius ^ 2 then
					local at, normal = Shapes.cast(shape, start, -up)
					if at and at < distance then
						distance, facing = at, dot(normal, up)
					end
				end
			end
		end
		if distance == math.huge or facing < STEEPEST then
			continue
		end
		local spot = start - up * distance
		if Raft.getHeight(piece, spot) < -Config.Round.WetDepth then
			continue -- and it would only get lower with someone on it
		end
		tries += 1
		table.insert(piece.riders, spot)
		if settle(piece) and Raft.getHeight(piece, spot) > -Config.Round.WetDepth and dot(piece.up, before) > STEEPEST then
			return spot
		end
		table.remove(piece.riders)
		piece.up, piece.height = before, height
	end
	return nil
end

function Raft.leave(piece: Piece, spot: vector)
	local at = table.find(piece.riders, spot)
	if at then
		table.remove(piece.riders, at)
		settle(piece)
	end
end

-- Works out which parts still hold together. Returns a piece for each group of them.
local function split(parts: { Part }, all: { Part }): { Piece }
	local pieces: { Piece } = {}
	local seen: { [Part]: true } = {}
	for _, first in parts do
		if seen[first] then
			continue
		end
		seen[first] = true
		local group = { first }
		local at = 1
		while group[at] do
			for _, index in group[at].touching do
				local other = all[index]
				if not seen[other] and other.health > 0 then
					seen[other] = true
					table.insert(group, other)
				end
			end
			at += 1
		end
		table.insert(pieces, createPiece(group))
	end
	return pieces
end

local function getParts(plan: Place.RaftPlan): { Part }
	local parts, shapes = {}, {}
	local low = vector.create(math.huge, math.huge, math.huge)
	for i, entry in plan.parts do
		local id, x, y, z, turned = table.unpack(entry)
		local def = assert(defs[id], `{plan.name}: {id} isn't in the shop`)
		local axes = readTurn(turned)
		parts[i] = createPart(def, vector.create(x, y, z), axes)
		local shape = BuildRules.shape(def, vector.create(x, y, z), axes)
		shapes[i] = shape
		low = vector.min(low, shape.center - vector.create(Shapes.reach(shape, AXES.X), Shapes.reach(shape, Y), Shapes.reach(shape, AXES.Z)))
	end
	-- Only rafts that the server would let someone build.
	local placed = {}
	for i, shape in shapes do
		shape.center -= low
		local problem = BuildRules.problem(shape, placed)
		assert(not problem, `{plan.name}: {parts[i].def.name} can't be placed: {problem}`)
		placed[i] = shape
	end
	for _, pair in BuildRules.touchingPairs(shapes) do
		table.insert(parts[pair[1]].touching, pair[2])
		table.insert(parts[pair[2]].touching, pair[1])
	end
	return parts
end

type Template = { parts: { Part }, price: number, up: vector, height: number, spot: vector?, floats: boolean }
local templates: { [Place.RaftPlan]: Template } = {}

-- Call after changing Config, as rafts are only worked out once.
function Raft.forget()
	table.clear(templates)
end

local function getTemplate(plan: Place.RaftPlan): Template
	local known = templates[plan]
	if known then
		return known
	end
	local parts = getParts(plan)
	local price = 0
	for _, part in parts do
		price += part.def.price
	end
	local piece = split(parts, parts)[1]
	assert(#piece.parts == #parts, `{plan.name} isn't in one piece`)
	piece.up = vector.normalize(vector.create(0.03, 1, 0.02)) -- or it could balance on its head
	piece.height = piece.bottom / 2
	local floats = settle(piece)
	local spot = if floats then Raft.board(piece) else nil
	local template = { parts = parts, price = price, up = piece.up, height = piece.height, spot = spot, floats = floats }
	templates[plan] = template
	return template
end

function Raft.getPrice(plan: Place.RaftPlan): number
	return getTemplate(plan).price
end

-- Returns a raft at a place in the arena, and where its owner stands: nil if it can't carry them.
function Raft.create(plan: Place.RaftPlan, x: number, z: number, yaw: number): (Raft, vector?)
	local template = getTemplate(plan)
	local parts = {}
	for i, part in template.parts do
		parts[i] = table.clone(part)
	end
	local raft: Raft = { plan = plan, price = template.price, yaw = yaw, parts = parts, pieces = {} }
	local piece = createPiece(parts)
	piece.place = vector.create(x, 0, z)
	piece.up, piece.height = template.up, template.height
	if template.floats then
		table.insert(raft.pieces, piece)
	end
	if template.spot then
		table.insert(piece.riders, template.spot)
	end
	return raft, template.spot
end

-- The heaviest piece, which is the one that shoves are measured by.
function Raft.getBody(raft: Raft): Piece?
	local body: Piece? = nil
	for _, piece in raft.pieces do
		if not body or piece.mass > body.mass then
			body = piece
		end
	end
	return body
end

-- Takes away a destroyed part. Its piece is replaced by what is left of it, without riders.
function Raft.lose(raft: Raft, part: Part)
	local old = assert(part.piece, "that part is gone already")
	part.health = 0
	part.piece = nil
	table.remove(raft.pieces, table.find(raft.pieces, old))
	local rest = {}
	for _, other in old.parts do
		if other ~= part then
			table.insert(rest, other)
		end
	end
	for _, piece in split(rest, raft.parts) do
		local center = Raft.toArena(raft, old, piece.center, 0)
		piece.place = vector.create(center.x, 0, center.z)
		piece.up, piece.height = old.up, Raft.getHeight(old, piece.center)
		piece.velocity = old.velocity
		if settle(piece) then
			table.insert(raft.pieces, piece)
		else
			for _, sunk in piece.parts do
				sunk.piece = nil
			end
		end
	end
end

-- Finds the first part that a straight line hits, and how far along that is as a multiple of
-- `path`. `size` is the radius of what flies along it.
function Raft.cast(raft: Raft, origin: vector, path: vector, size: number, level: number): (Part?, number)
	local hit: Part?, nearest = nil, 1
	local length = dot(path, path)
	for _, piece in raft.pieces do
		local out = getCenter(piece, level) - origin
		local along = math.clamp(dot(out, path) / length, 0, 1)
		local miss = out - path * along
		if dot(miss, miss) > (piece.radius + size) ^ 2 then
			continue
		end
		local start = piece.center - turn(piece, raft.yaw, out, true)
		local heading = turn(piece, raft.yaw, path, true)
		for _, part in piece.parts do
			for _, shape in part.shapes do
				local offset = shape.center - start
				local off = offset - heading * (dot(offset, heading) / length)
				if dot(off, off) > (shape.radius + size * 2) ^ 2 then
					continue
				end
				if size > 0 then
					shape = table.clone(shape)
					shape.half = { shape.half[1] + size, shape.half[2] + size, shape.half[3] + size }
				end
				local at = Shapes.cast(shape, start, heading)
				if at and at < nearest then
					hit, nearest = part, at
				end
			end
		end
	end
	return hit, nearest
end

return Raft

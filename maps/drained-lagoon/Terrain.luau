--!strict
-- Makes the terrain of the drained lagoon: the ring of land, the ocean and the sea floor.
-- Terrain can't be copied between places like parts can, so this makes it again anywhere.
--
-- To run it in Studio's edit mode, paste it into a temporary ModuleScript, then in the
-- command bar: require(that:Clone()).build(). Then save the place, and delete the module.
--
-- Everything is worked out from offsets from the middle of the lagoon: east is +X. The shape
-- comes from the concept page linked in .kiro/specs/drained-lagoon-map/design.md.

local CENTER = Vector3.new(280, 0, 18) -- its X, and its Z less 2, have to be multiples of 4
local CLEAR_ALL = true -- false keeps whatever terrain is outside the ocean

local SEA_LEVEL = 28
local BOTTOM = -36 -- the lowest solid terrain

-- Where the rock starts, and so where the invisible walls are. It follows the sides of
-- WaterVolume (100 x 102), 4 studs in, with the corners cut off.
local WALL_X, WALL_Z = 96, 98
local WALL_CORNER = 186 -- |x| + |z| along the slanted corners
local WALL_LEAN = 2.2 -- how far out it leans by sea level. Over 3.4 shows the edge of the water

-- The gap on the east side, in radians to each side of +X: low up to the first, gone at the second.
local GAP_LOW, GAP_END = 0.28, 0.38
local GAP_HEIGHT = 3
local GAP_WATER = 112 -- the ocean starts at this X in the gap, inside the ship's hull

-- The bank the ship sits on. It hides the edge of the water below the hull, so its face stays
-- close to the invisible wall.
local BANK_HEIGHT, BANK_WANDER = 13, 3
local BANK_LEAN = 1.6
local BANK_TOP, BANK_END = 24, 38 -- studs from the wall where it starts to drop, and where it's gone

-- The ground is level under the lobby deck, 2 studs into it.
local DECK = { x = -128, z = 0, halfX = 24, halfZ = 32, ground = 34 }

local LAND_REACH = 235 -- studs from the wall where the sea floor stops following the ring
local OCEAN_REACH = 1100 -- radius of the ocean
local ISLETS = { -- x, z, radius, height above the sea
	{ 640, -600, 135, 78 },
	{ 790, -400, 85, 42 },
	{ -760, -560, 115, 58 },
	{ -560, -800, 80, 36 },
	{ 860, 330, 95, 52 },
	{ 190, -930, 95, 44 },
}

-- Terrain material slots. 2 to 22 are Roblox's own.
local SLOTS = {
	Sand = { 30, Enum.Material.Sand, Color3.fromRGB(255, 230, 178) },
	WetSand = { 31, Enum.Material.Sand, Color3.fromRGB(232, 206, 150) },
	Shallows = { 32, Enum.Material.Sand, Color3.fromRGB(250, 243, 218) },
	Bank = { 40, Enum.Material.Sand, Color3.fromRGB(202, 218, 202) },
	Shelf = { 33, Enum.Material.Sand, Color3.fromRGB(154, 194, 186) },
	Slope = { 41, Enum.Material.Sand, Color3.fromRGB(104, 158, 166) },
	Deep = { 34, Enum.Material.Sand, Color3.fromRGB(60, 120, 140) },
	Abyss = { 35, Enum.Material.Sand, Color3.fromRGB(24, 78, 112) },
	Grass = { 36, Enum.Material.Grass, Color3.fromRGB(121, 184, 74) },
	Rock = { 37, Enum.Material.Rock, Color3.fromRGB(196, 154, 112) },
	DarkRock = { 38, Enum.Material.Rock, Color3.fromRGB(150, 114, 84) },
	Coral = { 39, Enum.Material.Rock, Color3.fromRGB(217, 131, 111) },
}

-- Height of the land by distance from the wall
local PROFILE = {
	{ 0, 31.5 }, { 5.6, 32 }, { 9, 33.5 }, { 15, 35.4 }, { 22, 36 }, { 30, 36.2 }, { 38, 35.6 },
	{ 46, 33.4 }, { 53, 30 }, { 60, 27 }, { 70, 23 }, { 84, 17 }, { 104, 8 }, { 140, -5 }, { 210, -16 },
}

local CELL = 4 -- terrain voxel size in studs
-- Terrain is drawn, and collides, this far outside the cells it fills. So a cell that is half
-- full, on top of full ones, has its surface 4 studs above its bottom.
local SWELL = 2
local TILE = 32 -- cells written at a time

local terrain = workspace.Terrain

local function mix(a: number, b: number, share: number): number
	return a + (b - a) * share
end

local function smoothstep(from: number, to: number, value: number): number
	local share = math.clamp((value - from) / (to - from), 0, 1)
	return share * share * (3 - 2 * share)
end

local function hash(x: number, y: number, z: number): number
	local value = math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453
	return value - math.floor(value)
end

-- The concept's noise, from -1 to 1
local function noise(x: number, y: number, z: number): number
	local a, b, c = math.floor(x), math.floor(y), math.floor(z)
	local u, v, w = x - a, y - b, z - c
	u, v, w = u * u * (3 - 2 * u), v * v * (3 - 2 * v), w * w * (3 - 2 * w)
	local near = mix(
		mix(hash(a, b, c), hash(a + 1, b, c), u), mix(hash(a, b + 1, c), hash(a + 1, b + 1, c), u), v)
	local far = mix(
		mix(hash(a, b, c + 1), hash(a + 1, b, c + 1), u), mix(hash(a, b + 1, c + 1), hash(a + 1, b + 1, c + 1), u), v)
	return mix(near, far, w) * 2 - 1
end

local function getProfile(distance: number): number
	for i = 2, #PROFILE do
		local from, to = PROFILE[i - 1], PROFILE[i]
		if distance <= to[1] then
			return mix(from[2], to[2], math.max(0, (distance - from[1]) / (to[1] - from[1])))
		end
	end
	return PROFILE[#PROFILE][2]
end

-- Studs behind the invisible walls. Negative inside the lagoon.
local function getWallDistance(x: number, z: number): number
	x, z = math.abs(x), math.abs(z)
	-- Terrain bulges more across the grid, so the corners need another 2.5.
	return math.max(x - WALL_X, z - WALL_Z, (x + z - WALL_CORNER) / math.sqrt(2) - 2.5)
end

-- 1 in the ship's gap, 0 everywhere else
local function getGap(x: number, z: number): number
	return if x > 0 then 1 - smoothstep(GAP_LOW, GAP_END, math.abs(math.atan2(z, x))) else 0
end

local function getIslet(x: number, z: number): number
	local height = -math.huge
	for _, islet in ISLETS do
		local distance = math.sqrt((x - islet[1]) ^ 2 + (z - islet[2]) ^ 2) / islet[3]
		if distance < 1.6 then
			distance *= 1 + noise(x * 0.02, 5, z * 0.02) * 0.35
			local rise = smoothstep(1.15, 0.25, distance)
			height = math.max(height, mix(-30, SEA_LEVEL + islet[4], rise) + noise(x * 0.05, 2, z * 0.05) * 5 * rise)
		end
	end
	return height
end

-- Height of the ground outside the walls, and how far along PROFILE it is
local function getGround(x: number, z: number, wallDistance: number): (number, number)
	local radius = math.sqrt(x * x + z * z)
	if radius > 480 then
		return math.max(mix(-16, -29, smoothstep(480, 800, radius)), getIslet(x, z)), math.huge
	end
	local cos, sin = x / radius, z / radius

	-- Straight next to the walls, and rounder further out.
	local inner = (math.abs(cos / 98) ^ 8 + math.abs(sin / 100) ^ 8) ^ (-1 / 8) + noise(cos * 5, 3, sin * 5) * 3
	local out = mix(wallDistance, radius - inner, smoothstep(4, 20, wallDistance))
	local distance = out
	if distance > 38 then
		distance = 38 + (distance - 38) / (1 + noise(cos * 1.7 + 9, 0, sin * 1.7) * 0.55)
	end

	-- Above the sea, the edge of the land wanders outward from the walls.
	local ledge = (noise(x * 0.07, 11, z * 0.07) * 0.5 + 0.5) * 7 * (1 - smoothstep(8, 22, distance))
	local height = getProfile(distance - ledge)
	if distance > 8 and distance < 60 then
		height += noise(x * 0.05, 0, z * 0.05) * 2.2 * smoothstep(8, 16, distance)
	end
	height = mix(height, -16, smoothstep(LAND_REACH - 45, LAND_REACH, out))

	local besideX = math.max(0, math.abs(x - DECK.x) - DECK.halfX)
	local besideZ = math.max(0, math.abs(z - DECK.z) - DECK.halfZ)
	local flat = 1 - smoothstep(4, 24, math.sqrt(besideX * besideX + besideZ * besideZ))
	height = mix(height, DECK.ground, flat * smoothstep(3, 8, wallDistance))

	local gap = getGap(x, z)
	local bank = BANK_HEIGHT + noise(x * 0.09, 21, z * 0.09) * BANK_WANDER
	local low = mix(bank, GAP_HEIGHT + noise(x * 0.1, 0, z * 0.1), smoothstep(BANK_TOP, BANK_END, wallDistance))
	return mix(height, math.min(height, low), gap), distance
end

-- How far behind the invisible wall the face of the rock is
local function getLean(x: number, y: number, z: number): number
	local bumps = noise(x * 0.13, y * 0.17, z * 0.13) * 1.3 + noise(x * 0.31, y * 0.3 + 9, z * 0.31) * 0.6
	local most = mix(WALL_LEAN + 0.2, BANK_LEAN, getGap(x, z))
	return math.clamp(0.8 + (WALL_LEAN - 0.8) * (y / SEA_LEVEL) ^ 2 + bumps, 1.3, most)
end

local function getRock(x: number, y: number, z: number): number
	if y < 26 and noise(x * 0.09, y * 0.13 + 5, z * 0.09) > 0.38 then
		return SLOTS.Coral[1]
	end
	return if noise(x * 0.12, y * 0.45, z * 0.12) > -0.1 then SLOTS.Rock[1] else SLOTS.DarkRock[1]
end

-- The material on top of the ground outside the walls
local function getCover(x: number, z: number, height: number, distance: number, gap: number): number
	if distance == math.huge and height > SEA_LEVEL then
		return if height > SEA_LEVEL + 9 then SLOTS.Grass[1] else SLOTS.Sand[1]
	elseif height > SEA_LEVEL then
		local patch = noise(x * 0.045 + 4, 0, z * 0.045) + (if distance > 18 and distance < 36 then 0.12 else -0.15)
		local isUnderDeck = math.abs(x - DECK.x) < DECK.halfX + 6 and math.abs(z - DECK.z) < DECK.halfZ + 6
		if distance > 12 and distance < 44 and gap < 0.2 and patch > 0.06 and not isUnderDeck then
			return SLOTS.Grass[1]
		end
		return if height > SEA_LEVEL + 1.5 then SLOTS.Sand[1] else SLOTS.WetSand[1]
	end
	local depth = SEA_LEVEL - height + noise(x * 0.03, 8, z * 0.03) * 4 + (hash(x, 1, z) - 0.5) * 5
	return if depth < 12 then SLOTS.Shallows[1]
		elseif depth < 20 then SLOTS.Bank[1]
		elseif depth < 29 then SLOTS.Shelf[1]
		elseif depth < 39 then SLOTS.Slope[1]
		elseif depth < 50 then SLOTS.Deep[1]
		else SLOTS.Abyss[1]
end

-- Writes a square of terrain with its low corner at this offset from the middle.
local function writeTile(lowX: number, lowZ: number)
	local grounds, distances, walls, highest = {}, {}, {}, SEA_LEVEL
	local isEmpty = true
	for i = 1, TILE do
		grounds[i], distances[i], walls[i] = {}, {}, {}
		for k = 1, TILE do
			local x, z = lowX + (i - 0.5) * CELL, lowZ + (k - 0.5) * CELL
			local wall = getWallDistance(x, z)
			local ground, distance = -CELL, 0
			if wall > -4 then
				ground, distance = getGround(x, z, wall)
			end
			if x * x + z * z < OCEAN_REACH * OCEAN_REACH then
				isEmpty = false
			end
			grounds[i][k], distances[i][k], walls[i][k] = ground, distance, wall
			highest = math.max(highest, ground)
		end
	end
	if isEmpty then
		return
	end

	local layers = math.ceil((highest - BOTTOM) / CELL) + 1
	local slots, solids, liquids = {}, {}, {}
	for i = 1, TILE do
		local x = lowX + (i - 0.5) * CELL
		slots[i], solids[i], liquids[i] = {}, {}, {}
		for j = 1, layers do
			local low = BOTTOM + (j - 1) * CELL
			local slotRow, solidRow, liquidRow = table.create(TILE, 0), table.create(TILE, 0), table.create(TILE, 0)
			slots[i][j], solids[i][j], liquids[i][j] = slotRow, solidRow, liquidRow
			for k = 1, TILE do
				local z = lowZ + (k - 0.5) * CELL
				if x * x + z * z >= OCEAN_REACH * OCEAN_REACH then
					continue
				end
				local ground, distance, wall = grounds[i][k], distances[i][k], walls[i][k]
				local solid = math.clamp((ground - SWELL - low) / CELL, 0, 1)
				local isRock = false
				if wall < 14 and wall > -4 and solid > 0 and low >= -CELL then
					solid = math.min(solid, math.clamp(0.5 + (wall - SWELL - getLean(x, low + CELL / 2, z)) / CELL, 0, 1))
					isRock = wall < 9 and ground > GAP_HEIGHT + 4 and low + CELL < ground + 2 and low < 32
				end
				if solid > 0.02 then
					solidRow[k] = solid
					slotRow[k] = if isRock or low < ground - 3 * CELL
						then getRock(x, low, z)
						elseif wall < 0 then SLOTS.Sand[1]
						else getCover(x, z, ground, distance, getGap(x, z))
				end
				-- The ring keeps the ocean out of the lagoon, and the ship does in its gap.
				local isOcean = distance > 26 or (getGap(x, z) > 0 and x > GAP_WATER)
				if wall > 0 and isOcean and low < SEA_LEVEL and solid < 1 then
					liquidRow[k] = 1
				end
			end
		end
	end
	local corner = CENTER + Vector3.new(lowX, BOTTOM, lowZ)
	local size = Vector3.new(TILE, layers, TILE) * CELL
	terrain:WriteVoxelChannels(Region3.new(corner, corner + size), CELL, {
		SolidMaterialIndex = slots,
		SolidOccupancy = solids,
		LiquidOccupancy = liquids,
	} :: any)
end

local Terrain = {}

function Terrain.build()
	for _, slot in SLOTS :: { [string]: any } do
		terrain:SetMaterialSlot(slot[1], slot[2], "", slot[3])
	end
	if CLEAR_ALL then
		terrain:Clear()
	end
	-- Offsets in Z are 2 off the terrain grid, as the lagoon is 51 cells long.
	local step = TILE * CELL
	local reach = math.ceil(OCEAN_REACH / step) * step
	for lowX = -reach, reach - step, step do
		for lowZ = -reach + 2, reach + 2 - step, step do
			writeTile(lowX, lowZ)
			task.wait()
		end
	end
end

return Terrain

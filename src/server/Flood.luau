--!strict
-- The water in the arena. The arena's WaterVolume is the space it fills, so the
-- basin can be moved and resized in Studio. Its sides have to line up with the
-- 4-stud terrain grid.
--
-- This only moves the water. Buoyancy and WaveMotion do the lifting. The terrain
-- moves in steps, and the volume's Level attribute is where the surface would be
-- without them, so WaveMotion can lift rafts smoothly.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Arena = require(ReplicatedStorage.Shared.Arena)

local CELL = 4 -- terrain voxel size in studs

-- Seconds between steps of the terrain. Players' machines redraw terrain in chunks
-- in the background. At 0.1 or less they can't keep up with an arena this big, and
-- chunks of water go missing or freeze at an old height.
local STEP_SECONDS = 0.2

local volume = Arena.get():WaitForChild("WaterVolume") :: BasePart
local corner = volume.Position - volume.Size / 2
local cells = volume.Size / CELL

local height = 0 -- studs the water should stand above the bottom of the volume
local drawnHeight = 0 -- studs it stands in the terrain, up to a step ahead
local lastStep = 0 -- os.clock() when the terrain last moved
local lastStepHeight = 0 -- what `height` was then

local Flood = {}

Flood.depth = volume.Size.Y -- studs of water when it is full

-- Fills each layer of the basin evenly, from the first to the last one given.
local function writeLayers(first: number, last: number)
	local occupancy = {}
	for x = 1, cells.X do
		local plane = {}
		for y = first, last do
			local share = math.clamp(drawnHeight / CELL - y, 0, 1)
			plane[y - first + 1] = table.create(cells.Z, share)
		end
		occupancy[x] = plane
	end
	local low = corner + Vector3.yAxis * (first * CELL)
	local high = corner + Vector3.new(volume.Size.X, (last + 1) * CELL, volume.Size.Z)
	workspace.Terrain:WriteVoxelChannels(Region3.new(low, high), CELL, { LiquidOccupancy = occupancy } :: any)
end

-- Moves the surface to this many studs above the bottom of the basin. Call it every
-- frame while the water moves: the terrain follows in steps.
function Flood.setHeight(target: number)
	target = math.clamp(target, 0, Flood.depth)
	if target ~= height then
		height = target
		volume:SetAttribute("Level", corner.Y + height)
	end
	if height == drawnHeight or os.clock() - lastStep < STEP_SECONDS then
		return
	end
	-- Draw where the water will be by the next step, going by how far it moved since
	-- the last one. If the terrain were behind instead, flat parts would sit clear of
	-- it, with no engine buoyancy for WaveMotion to correct.
	local drawn = math.clamp(height + (height - lastStepHeight), 0, Flood.depth)
	lastStep, lastStepHeight = os.clock(), height
	local topLayer = cells.Y - 1
	local first = math.min(math.floor(math.min(drawnHeight, drawn) / CELL), topLayer)
	local last = math.min(math.floor(math.max(drawnHeight, drawn) / CELL), topLayer)
	drawnHeight = drawn
	writeLayers(first, last)
end

function Flood.drain()
	height, drawnHeight, lastStepHeight = 0, 0, 0
	volume:SetAttribute("Level", nil)
	writeLayers(0, cells.Y - 1)
end

-- How far below the surface a point is: negative above it, or outside the basin.
function Flood.getDepthAt(position: Vector3): number
	local inside = position - corner
	if height == 0 or inside.X < 0 or inside.Z < 0 or inside.X > volume.Size.X or inside.Z > volume.Size.Z then
		return -math.huge
	end
	return height - inside.Y
end

return Flood

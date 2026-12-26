--!strict
-- The water in the arena. Workspace.Arena.WaterVolume is the space it fills, so the
-- basin can be moved and resized in Studio. Its sides have to line up with the
-- 4-stud terrain grid.
--
-- This only moves the water. Buoyancy and WaveMotion do the lifting.

local CELL = 4 -- terrain voxel size in studs

local arena = workspace:WaitForChild("Arena")
local volume = arena:WaitForChild("WaterVolume") :: BasePart
local corner = volume.Position - volume.Size / 2
local cells = volume.Size / CELL

local height = 0 -- studs the water stands above the bottom of the volume

local Flood = {}

Flood.depth = volume.Size.Y -- studs of water when it is full

-- Fills each layer of the basin evenly, from the first to the last one given.
local function writeLayers(first: number, last: number)
	local occupancy = {}
	for x = 1, cells.X do
		local plane = {}
		for y = first, last do
			local share = math.clamp(height / CELL - y, 0, 1)
			plane[y - first + 1] = table.create(cells.Z, share)
		end
		occupancy[x] = plane
	end
	local low = corner + Vector3.yAxis * (first * CELL)
	local high = corner + Vector3.new(volume.Size.X, (last + 1) * CELL, volume.Size.Z)
	workspace.Terrain:WriteVoxelChannels(Region3.new(low, high), CELL, { LiquidOccupancy = occupancy } :: any)
end

-- Moves the surface to this many studs above the bottom of the basin.
function Flood.setHeight(target: number)
	target = math.clamp(target, 0, Flood.depth)
	if target == height then
		return
	end
	local topLayer = cells.Y - 1
	local first = math.min(math.floor(math.min(height, target) / CELL), topLayer)
	local last = math.min(math.floor(math.max(height, target) / CELL), topLayer)
	height = target
	writeLayers(first, last)
end

function Flood.drain()
	height = 0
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

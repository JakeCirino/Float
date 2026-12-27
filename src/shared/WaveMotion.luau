--!strict
-- Makes rafts ride the waves in Shared.Waves.
--
-- Roblox's buoyancy treats terrain water as flat; its waves are only visual.
-- Each frame this works out how much more or less of every raft part would be
-- underwater with the waves, and applies that difference in buoyancy. Engine
-- buoyancy still does the rest, so density, damage and lost parts matter
-- the same as in calm water.
--
-- The flood raises the terrain in steps, which would kick light rafts into the
-- air. A second push covers that: the difference in buoyancy between where the
-- terrain is and where the flood says the surface should be.
--
-- Run this on the server and on every client. The engine hands a raft to a
-- nearby player's machine to simulate, and each machine pushes only the rafts
-- it simulates. Don't pin rafts to the server with SetNetworkOwner(nil): they
-- stop feeling the weight of players, whose characters are simulated on their
-- own machines.

local RunService = game:GetService("RunService")

local Config = require(script.Parent.Config)
local Waves = require(script.Parent.Waves)

local WATER_DENSITY = 1 -- Roblox terrain water
local CELL = 4 -- terrain voxel size in studs
local REFRESH_SECONDS = 0.25 -- how often to look for the water level and new rafts
local SEARCH_BELOW, SEARCH_ABOVE = 24, 16 -- studs around a raft to look for water

-- Light, wide parts are so buoyant that a once-per-frame push would overshoot
-- and shake them. This caps push * dt^2 / mass; keep it well below 1.
local MAX_STIFFNESS = 0.3

-- Each part is treated as four upright columns so that waves tilt it. Columns
-- this far from the middle, as a share of the part's width, resist tipping
-- exactly as much as the solid block does (1 / sqrt(12)).
local SPREAD = 0.2887
local COLUMNS = { Vector2.new(1, 1), Vector2.new(1, -1), Vector2.new(-1, 1), Vector2.new(-1, -1) }

local WaveMotion = {}

-- Finds the calm water surface in the terrain column at this position, or nil
-- if it has no water that many studs below or above.
local function findWaterLevel(position: Vector3, below: number, above: number): number?
	local x = math.floor(position.X / CELL) * CELL
	local z = math.floor(position.Z / CELL) * CELL
	local bottom = math.floor((position.Y - below) / CELL) * CELL
	local top = math.ceil((position.Y + above) / CELL) * CELL
	local region = Region3.new(Vector3.new(x, bottom, z), Vector3.new(x + CELL, top, z + CELL))
	local channels = workspace.Terrain:ReadVoxelChannels(region, CELL, { "LiquidOccupancy" }) :: any
	local column = channels.LiquidOccupancy[1]
	for y = #column, 1, -1 do
		local occupancy = column[y][1]
		if occupancy > 0 then
			return bottom + (y - 1 + occupancy) * CELL
		end
	end
	return nil
end

type Flood = {
	volume: BasePart,
	terrainLevel: number, -- where the terrain, and so the engine's buoyancy, has the surface
	level: number, -- where it should be
}

-- The flood in the arena, or nil if it is dry or hasn't streamed in.
local function findFlood(): Flood?
	local arena = workspace:FindFirstChild("Arena")
	local volume = arena and arena:FindFirstChild("WaterVolume") :: BasePart?
	local level = volume and volume:GetAttribute("Level") :: number?
	if not volume or not level then
		return nil
	end
	-- The flood is flat, so one column tells where all of it is.
	local terrainLevel = findWaterLevel(volume.Position, volume.Size.Y / 2, volume.Size.Y / 2)
	return if terrainLevel then { volume = volume, terrainLevel = terrainLevel, level = level } else nil
end

local function isInside(volume: BasePart, position: Vector3): boolean
	local offset = position - volume.Position
	return math.abs(offset.X) <= volume.Size.X / 2 and math.abs(offset.Z) <= volume.Size.Z / 2
end

-- Whether this machine is the one simulating the assembly, and so the one that has to
-- push it. The root can't be anchored.
local function isSimulatedHere(root: BasePart): boolean
	if RunService:IsServer() then
		return root:GetNetworkOwner() == nil
	end
	-- Seconds since the last physics update from elsewhere: 0 if there are none.
	return root.ReceiveAge == 0
end

type Totals = {
	stiffness: number,
	liftForce: number,
	liftTorque: Vector3,
	stepForce: number, -- from the terrain's level to the flood's
	stepTorque: Vector3,
	wetVolume: number,
	dampForce: number,
	dampTorque: Vector3,
}

-- Adds up the pushes on a part split into columns. `up` is the axis the columns
-- stand along and `sideA` and `sideB` the other two, all scaled to the part's
-- size. `volume` is the volume of each column. The engine floats parts at
-- `terrainLevel`, and this moves them to `level` plus the waves.
local function addColumns(
	totals: Totals, position: Vector3, up: Vector3, sideA: Vector3, sideB: Vector3, volume: number,
	root: BasePart, center: Vector3, terrainLevel: number, level: number, time: number
)
	if up.Y < 0 then
		up = -up
	end
	local lift = WATER_DENSITY * workspace.Gravity * volume
	totals.stiffness += #COLUMNS * lift / up.Y

	for _, column in COLUMNS do
		local middle = position + sideA * (column.X * SPREAD) + sideB * (column.Y * SPREAD)
		local bottom = middle - up / 2
		local offset, waveVelocity = Waves.sample(middle.X, middle.Z, time)
		-- Share of the column underwater: as the engine has it, in calm water, and
		-- with the waves.
		local terrainShare = math.clamp((terrainLevel - bottom.Y) / up.Y, 0, 1)
		local calmShare = math.clamp((level - bottom.Y) / up.Y, 0, 1)
		local waveShare = math.clamp((level + offset - bottom.Y) / up.Y, 0, 1)

		-- Buoyancy pushes on the middle of the underwater section, which moves
		-- sideways as the part leans.
		local waveArm = bottom + up * (waveShare / 2) - center
		local calmArm = bottom + up * (calmShare / 2) - center
		totals.liftForce += lift * (waveShare - calmShare)
		totals.liftTorque += waveArm:Cross(Vector3.yAxis * (lift * waveShare))
			- calmArm:Cross(Vector3.yAxis * (lift * calmShare))

		if terrainShare ~= calmShare then
			local terrainArm = bottom + up * (terrainShare / 2) - center
			totals.stepForce += lift * (calmShare - terrainShare)
			totals.stepTorque += calmArm:Cross(Vector3.yAxis * (lift * calmShare))
				- terrainArm:Cross(Vector3.yAxis * (lift * terrainShare))
		end

		if waveShare > 0 then
			local wet = volume * waveShare
			local drag = wet * (waveVelocity - root:GetVelocityAtPosition(middle).Y)
			totals.wetVolume += wet
			totals.dampForce += drag
			totals.dampTorque += (middle - center):Cross(Vector3.yAxis * drag)
			-- Water also resists spinning, not just rising and falling. Sideways
			-- drift is slowed in pushAssembly.
			local arm = bottom + up * (waveShare / 2) - center
			local spin = root.AssemblyAngularVelocity:Cross(arm)
			totals.dampTorque -= arm:Cross(Vector3.new(spin.X, 0, spin.Z) * wet)
		end
	end
end

local function pushAssembly(
	root: BasePart, parts: { BasePart }, terrainLevel: number, level: number, time: number, dt: number
)
	local mass = root.AssemblyMass
	local center = root.AssemblyCenterOfMass
	local totals: Totals = {
		stiffness = 0,
		liftForce = 0,
		liftTorque = Vector3.zero,
		stepForce = 0,
		stepTorque = Vector3.zero,
		wetVolume = 0,
		dampForce = 0,
		dampTorque = Vector3.zero,
	}

	for _, part in parts do
		local cframe, size, position = part.CFrame, part.Size, part.Position
		local x, y, z = cframe.XVector * size.X, cframe.YVector * size.Y, cframe.ZVector * size.Z
		local volume = part.Mass / part.CurrentPhysicalProperties.Density / #COLUMNS

		-- Stand the columns along the part's upright axis. Past 30 degrees of
		-- lean, blend in the next axis: switching suddenly would kick the part.
		local weightX = math.max(0, cframe.XVector.Y ^ 2 - 0.25)
		local weightY = math.max(0, cframe.YVector.Y ^ 2 - 0.25)
		local weightZ = math.max(0, cframe.ZVector.Y ^ 2 - 0.25)

		if part:IsA("Part") and part.Shape == Enum.PartType.Cylinder then
			-- A cylinder on its side is round, so water can't roll it: measure
			-- straight up through its axis and don't spread columns sideways.
			local axisY = cframe.XVector.Y
			weightY = math.max(0, 1 - axisY ^ 2 - 0.25)
			weightZ = 0
			if weightY > 0 then
				y = (Vector3.yAxis - cframe.XVector * axisY).Unit * size.Y
				z = Vector3.zero
			end
		end

		local perWeight = volume / (weightX + weightY + weightZ)
		if weightX > 0 then
			addColumns(totals, position, x, cframe.YVector * size.Y, cframe.ZVector * size.Z, perWeight * weightX, root, center, terrainLevel, level, time)
		end
		if weightY > 0 then
			addColumns(totals, position, y, x, z, perWeight * weightY, root, center, terrainLevel, level, time)
		end
		if weightZ > 0 then
			addColumns(totals, position, z, x, y, perWeight * weightZ, root, center, terrainLevel, level, time)
		end
	end

	local liftScale = math.min(1, MAX_STIFFNESS * mass / (totals.stiffness * dt * dt)) * dt
	local dampScale = if totals.wetVolume > 0 then mass * Config.WaveDamping * dt / totals.wetVolume else 0
	-- The step push has no cap: while a part touches the terrain water it stays the
	-- same however the part moves, so it can't overshoot.
	root:ApplyImpulse(Vector3.yAxis * (totals.liftForce * liftScale + totals.stepForce * dt + totals.dampForce * dampScale))
	root:ApplyAngularImpulse(totals.liftTorque * liftScale + totals.stepTorque * dt + totals.dampTorque * dampScale)

	-- A character swimming against something on a raft pushes it without pushing
	-- back on the deck, so the raft would speed off. This drag grows with the
	-- square of speed: gentle nudges still work, but hard shoves die down fast. For a
	-- moment after a ball hits it is much weaker, or the ball would hardly move the raft.
	local raft = root:FindFirstAncestorOfClass("Model")
	local shovedUntil = raft and raft:GetAttribute("ShovedUntil") :: number?
	local resistance = if shovedUntil and time < shovedUntil then Config.Balls.ShovedDrag else Config.DriftDrag
	local velocity = root.AssemblyLinearVelocity
	local drift = Vector3.new(velocity.X, 0, velocity.Z)
	local afloat = math.min(1, totals.wetVolume * WATER_DENSITY / mass) -- 0 when out of the water
	local slowing = resistance * afloat * drift.Magnitude * dt
	-- Dividing by 1 + slowing means it can never overshoot and reverse the raft.
	root:ApplyImpulse(-drift * (mass * slowing / (1 + slowing)))
end

-- Lets a raft that a ball just hit slide more easily for a while. The server calls this, and
-- so does the machine simulating the raft: the shove would be mostly gone by the time it
-- heard from the server.
function WaveMotion.loosen(raft: Model)
	raft:SetAttribute("ShovedUntil", workspace:GetServerTimeNow() + Config.Balls.ShovedSeconds)
end

-- Moves every raft part (anything with a PartId) inside the folder, including
-- ones added later or broken off a raft. Returns a function that stops it.
function WaveMotion.start(folder: Instance): () -> ()
	local parts: { [BasePart]: true } = {}
	local levels: { [BasePart]: number } = {} -- by assembly root
	local sinceRefresh = math.huge

	local function add(instance: Instance)
		if instance:IsA("BasePart") and instance:GetAttribute("PartId") then
			parts[instance] = true
		end
	end

	local added = folder.DescendantAdded:Connect(add)
	local removing = folder.DescendantRemoving:Connect(function(instance)
		parts[instance :: any] = nil
	end)
	for _, instance in folder:GetDescendants() do
		add(instance)
	end

	local stepped = RunService.PreSimulation:Connect(function(dt)
		local assemblies: { [BasePart]: { BasePart } } = {}
		for part in parts do
			local root = part.AssemblyRootPart
			if root and not root.Anchored then
				local list = assemblies[root]
				if list then
					table.insert(list, part)
				else
					assemblies[root] = { part }
				end
			end
		end

		sinceRefresh += dt
		if sinceRefresh >= REFRESH_SECONDS then
			sinceRefresh = 0
			table.clear(levels)
			for root in assemblies do
				local level = findWaterLevel(root.Position, SEARCH_BELOW, SEARCH_ABOVE)
				if level then
					levels[root] = level
				end
			end
		end

		local time = workspace:GetServerTimeNow()
		local flood = findFlood()
		for root, list in assemblies do
			if not isSimulatedHere(root) then
				continue
			end
			if flood and isInside(flood.volume, root.Position) then
				pushAssembly(root, list, flood.terrainLevel, flood.level, time, dt)
			elseif levels[root] then
				pushAssembly(root, list, levels[root], levels[root], time, dt)
			end
		end
	end)

	return function()
		added:Disconnect()
		removing:Disconnect()
		stepped:Disconnect()
	end
end

return WaveMotion

--!strict
-- Looks up raft part definitions and builds the physical Part for them.

local Config = require(script.Parent.Config)

local WATER_DENSITY = 1 -- Roblox terrain water

local defsById: { [string]: Config.RaftPartDef } = {}
for _, def in Config.RaftParts do
	defsById[def.id] = def
end

local RaftPart = {}

-- Returns nil for an unknown id, since ids can come from clients.
function RaftPart.getDef(id: string): Config.RaftPartDef?
	return defsById[id]
end

-- Returns an unparented, unanchored Part. Price and floatability stay in
-- Config (look them up with PartId); only health changes per part.
function RaftPart.create(id: string): Part
	local def = defsById[id]
	assert(def, `unknown raft part "{id}"`)

	local part = Instance.new("Part")
	part.Name = def.name
	part.Shape = (Enum.PartType :: any)[def.shape]
	part.Size = Vector3.new(def.size[1], def.size[2], def.size[3])
	part.Material = (Enum.Material :: any)[def.material]
	part.Color = Color3.fromHex(def.color)
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth

	-- A floating body's submerged share is its density relative to the water.
	local density = WATER_DENSITY * (1 - def.floatability)
	part.CustomPhysicalProperties = PhysicalProperties.new(density, 0.5, 0.2)

	part:SetAttribute("PartId", def.id)
	part:SetAttribute("MaxHealth", def.health)
	part:SetAttribute("Health", def.health)
	return part
end

return RaftPart

--!strict
-- Looks up raft part definitions and builds the physical parts for them.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BuildRules = require(script.Parent.BuildRules)
local Config = require(script.Parent.Config)
local Floatability = require(script.Parent.Floatability)

local meshes = ReplicatedStorage:WaitForChild("PropMeshes")

local defsById: { [string]: Config.RaftPartDef } = {}
for _, def in Config.RaftParts do
	defsById[def.id] = def
end

local RaftPart = {}

-- Returns nil for an unknown id, since ids can come from clients.
function RaftPart.getDef(id: string): Config.RaftPartDef?
	return defsById[id]
end

local function weldTo(part: BasePart, other: BasePart)
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = part
	weld.Part1 = other
	weld.Parent = other
end

-- Returns just the look of a part, centered on the origin and as big as the part.
function RaftPart.createMesh(id: string): MeshPart
	local def = defsById[id]
	assert(def, `unknown raft part "{id}"`)

	local mesh = meshes:WaitForChild(def.mesh or def.id):Clone() :: MeshPart
	mesh.Name = "Mesh"
	mesh.Size = Vector3.new(table.unpack(def.size))
	mesh.CFrame = CFrame.identity
	mesh.Anchored = false
	mesh.CanCollide = false
	mesh.CanQuery = false
	mesh.CanTouch = false
	mesh.Massless = true
	if def.color then
		mesh.Color = Color3.fromHex(def.color)
	end
	return mesh
end

-- Returns an unparented, unanchored part. It is an invisible collider with the
-- mesh welded on, since a MeshPart's own mass and lift come from the volume of its
-- mesh. Hollow parts have more colliders, named Wall. Move it with PivotTo, which
-- brings the rest along. Price stays in Config (look it up with PartId); only
-- health changes per part.
function RaftPart.create(id: string): Part
	local def = defsById[id]
	assert(def, `unknown raft part "{id}"`)

	local colliders = def.colliders or { { size = def.size, offset = { 0, 0, 0 } } }
	local density = def.density
	if def.colliders then
		-- Thin walls have less volume than a solid block, so make them lighter for
		-- the part to carry as much as its float rating promises.
		local volume = 0
		for _, collider in colliders do
			volume += collider.size[1] * collider.size[2] * collider.size[3]
		end
		density = 1 - Floatability.ofPart(def) / volume
	end

	local main: Part
	for i, collider in colliders do
		local part = Instance.new("Part")
		part.Shape = (Enum.PartType :: any)[def.shape]
		part.Size = Vector3.new(table.unpack(collider.size))
		part.CFrame = CFrame.new(table.unpack(collider.offset))
		part.Material = (Enum.Material :: any)[def.material]
		part.Transparency = 1
		part.CustomPhysicalProperties = PhysicalProperties.new(density, 0.5, 0.2)
		part:SetAttribute("PartId", def.id) -- WaveMotion pushes everything that has one
		if i == 1 then
			main = part
			main.Name = def.name
			main.PivotOffset = main.CFrame:Inverse() -- the middle of the whole part
			main:SetAttribute("MaxHealth", def.health)
			main:SetAttribute("Health", def.health)
		else
			part.Name = "Wall"
			weldTo(main, part)
			part.Parent = main
		end
	end

	local mesh = RaftPart.createMesh(id)
	weldTo(main, mesh)
	mesh.Parent = main
	return main
end

-- Where a part taking up this box goes in the world. `origin` is the corner of
-- the build area.
function RaftPart.cframe(origin: CFrame, box: BuildRules.Box, orientation: number): CFrame
	local x, y, z = table.unpack(BuildRules.axes(orientation))
	return origin
		* CFrame.fromMatrix(
			(Vector3.new(table.unpack(box.min)) + Vector3.new(table.unpack(box.max))) / 2,
			Vector3.new(table.unpack(x)),
			Vector3.new(table.unpack(y)),
			Vector3.new(table.unpack(z))
		)
end

return RaftPart

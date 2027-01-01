--!strict
-- The arena that rounds are played in: the folder in Workspace that Config.Arena names.
-- Everything else asks here, so that arenas can be swapped by changing that one name.
--
-- The place streams. On a player's machine the folder is always there, but the parts in it
-- may not have arrived yet, or may have gone again. Ask each time instead of keeping what
-- getAreas() and findFor() return, and expect them to come up empty.

local CollectionService = game:GetService("CollectionService")

local Config = require(script.Parent.Config)

-- Waiting here means that get() never has to, so it can be called every frame.
local arena = workspace:WaitForChild(Config.Arena)

local EYE_HEIGHT = 4 -- studs above a pad to look around the room from

local wallParams = RaycastParams.new()
wallParams.FilterType = Enum.RaycastFilterType.Include
wallParams.FilterDescendantsInstances = { arena }
wallParams.RespectCanCollide = true

local Arena = {}

function Arena.get(): Instance
	return arena
end

-- The pads players build on, one for each room, in the order that they fill up.
function Arena.getAreas(): { BasePart }
	local areas: { BasePart } = {}
	for _, area in CollectionService:GetTagged("BuildArea") do
		if area:IsA("BasePart") and area:IsDescendantOf(arena) then
			table.insert(areas, area)
		end
	end
	-- GetTagged has no set order.
	table.sort(areas, function(a, b)
		return a.Name < b.Name
	end)
	return areas
end

-- The thing with this tag that belongs to a room, such as its RoomDoor or RoomPool: the one
-- whose `Area` is the room's pad. Nil if the arena has none.
function Arena.findFor(area: BasePart, tag: string): Instance?
	for _, instance in CollectionService:GetTagged(tag) do
		local link = instance:FindFirstChild("Area")
		if link and link:IsA("ObjectValue") and link.Value == area and instance:IsDescendantOf(arena) then
			return instance
		end
	end
	return nil
end

-- The direction from a room out through its door.
function Arena.getWayOut(center: Vector3, door: BasePart): Vector3
	local across = if door.Size.X < door.Size.Z then door.CFrame.RightVector else door.CFrame.LookVector
	return if across:Dot(center - door.Position) > 0 then -across else across
end

-- Whether a point is in a room: nothing stands between it and the middle of the pad, and it isn't
-- out through the doorway. `center` is the middle of the pad's top, as the pad itself may not have
-- streamed in. Leave out the door if there is none.
function Arena.isInRoom(center: Vector3, door: BasePart?, point: Vector3): boolean
	if door and Arena.getWayOut(center, door):Dot(point - door.Position) > 0 then
		return false
	end
	local eye = center + Vector3.yAxis * EYE_HEIGHT
	return workspace:Raycast(eye, point - eye, wallParams) == nil
end

return Arena

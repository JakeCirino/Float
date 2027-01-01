--!strict
-- The doors of the rooms: whose they are, whether they are open, and what the signs say.
--
-- A door carries OwnerId (nil for an empty room) and Open, and its owner's raft has DoorOpen,
-- as clients may have the raft but not the door. They always change together, and only here.
-- Clients open and shut the doors themselves (see RoomDoors there), as every character is moved
-- by its own player's machine. In an arena without doors none of this does anything.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Arena = require(ReplicatedStorage.Shared.Arena)
local Characters = require(script.Parent.Characters)
local RaftBuilder = require(script.Parent.RaftBuilder)

local remotes = ReplicatedStorage.Shared.Remotes

local BODY = 1.5 -- studs from the middle of a character to where it no longer touches the door
local OUTSIDE_DISTANCE = 5 -- studs from the middle of the door to where visitors are put
local OUTSIDE_SPACING = 3 -- between visitors who are put out together
local RECHECK_SECONDS = 0.5 -- until whoever slipped in while the door was closing is put out too

local OPEN_COLOR = Color3.fromHex("#8CC63F")
local LOCKED_COLOR = Color3.fromHex("#F4C531")
local EMPTY_TRANSPARENCY = 0.5 -- of the text of rooms nobody has, so that names stand out

type Room = { area: BasePart, door: BasePart, raft: Model }
local rooms: { [Player]: Room } = {}

local RoomDoors = {}

-- Fills in the door's sign, and its row on every sign in the hallways. Without a name the room
-- is empty.
local function showOwner(area: BasePart, door: BasePart, name: string?, open: boolean)
	local places: { any } = {}
	local panel = door:FindFirstChild("Panel", true)
	if panel then
		table.insert(places, panel)
	end
	for _, sign in CollectionService:GetTagged("RoomSign") do
		for _, link in sign:GetDescendants() do
			if link:IsA("ObjectValue") and link.Name == "Area" and link.Value == area then
				table.insert(places, link.Parent)
			end
		end
	end
	for _, place in places do
		place.Owner.Text = name or "Empty"
		place.Owner.TextTransparency = if name then 0 else EMPTY_TRANSPARENCY
		place.State.Visible = name ~= nil
		place.State.Text = if open then "Open" else "Locked"
		place.State.TextColor3 = if open then OPEN_COLOR else LOCKED_COLOR
	end
end

-- Whether a character is in the room, or standing in the doorway where the door shuts.
local function isInTheWay(area: BasePart, door: BasePart, position: Vector3): boolean
	local center = area.Position + Vector3.yAxis * area.Size.Y / 2
	if Arena.isInRoom(center, door, position) then
		return true
	end
	local out = Arena.getWayOut(center, door)
	local offset = (position - door.Position) * Vector3.new(1, 0, 1)
	local depth = math.abs(offset:Dot(out))
	local aside = (offset - out * offset:Dot(out)).Magnitude
	return depth < math.min(door.Size.X, door.Size.Z) / 2 + BODY
		and aside < math.max(door.Size.X, door.Size.Z) / 2 + BODY
end

-- Moves everyone but the owner to the hallway. Only players who are building can be in someone's
-- room: anyone else is in the lobby, or on their raft in the flood.
local function putVisitorsOut(area: BasePart, door: BasePart, owner: Player)
	local center = area.Position
	local out = Arena.getWayOut(center, door)
	local count = 0
	for _, visitor in Players:GetPlayers() do
		local raft = RaftBuilder.getRaft(visitor)
		local humanoid = Characters.getLivingHumanoid(visitor)
		if visitor == owner or not raft or raft:GetAttribute("Finished") or not humanoid then
			continue
		end
		if isInTheWay(area, door, (humanoid.RootPart :: BasePart).Position) then
			local aside = Vector3.yAxis:Cross(out) * ((count + 1) % 3 - 1) * OUTSIDE_SPACING
			local floor = door.Position - Vector3.yAxis * door.Size.Y / 2
			Characters.standAt(visitor, floor + out * OUTSIDE_DISTANCE + aside, out)
			count += 1
		end
	end
end

local function lock(area: BasePart, door: BasePart, owner: Player)
	door:SetAttribute("Open", false)
	putVisitorsOut(area, door, owner)
	-- The server is a little behind on where players are.
	task.delay(RECHECK_SECONDS, function()
		if not door:GetAttribute("Open") then
			putVisitorsOut(area, door, owner)
		end
	end)
end

local function setOpen(player: Player, on: boolean)
	local room = rooms[player]
	if not room or room.raft:GetAttribute("DoorOpen") == on then
		return
	end
	room.raft:SetAttribute("DoorOpen", on)
	showOwner(room.area, room.door, player.DisplayName, on)
	if on then
		room.door:SetAttribute("Open", true)
	else
		lock(room.area, room.door, player)
	end
end

-- Gives a room to a player who has just got a raft in it, with the door locked. It is empty
-- again once that raft is gone, whether they left or the round is over.
function RoomDoors.setOwner(area: BasePart, player: Player)
	local raft = RaftBuilder.getRaft(player)
	local door = Arena.findFor(area, "RoomDoor") :: BasePart?
	if not raft or not door then
		return
	end
	local room: Room = { area = area, door = door, raft = raft }
	rooms[player] = room
	raft:SetAttribute("DoorOpen", false)
	door:SetAttribute("OwnerId", player.UserId)
	door:SetAttribute("Open", false)
	showOwner(area, door, player.DisplayName, false)

	raft.Destroying:Connect(function()
		if rooms[player] == room then
			rooms[player] = nil
		end
		door:SetAttribute("OwnerId", nil)
		showOwner(area, door, nil, false)
		lock(area, door, player)
	end)
end

function RoomDoors.start()
	for _, area in Arena.getAreas() do
		local door = Arena.findFor(area, "RoomDoor") :: BasePart?
		if door then
			door:SetAttribute("Open", false)
			showOwner(area, door, nil, false)
		end
	end
	RaftBuilder.onToggle(remotes.SetDoorOpen, setOpen)
end

return RoomDoors

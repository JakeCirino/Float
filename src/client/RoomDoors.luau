--!strict
-- Opens and shuts the doors of the rooms on this machine, and shows the player the way to their
-- own one while they are out. RoomDoors on the server decides which doors are open.
--
-- Every character is moved by its own player's machine, so whether a door blocks here is what
-- decides if this player gets through. That is why owners can walk through their door while it
-- is locked, and still see it shut.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Arena = require(ReplicatedStorage.Shared.Arena)
local BuildGui = require(script.Parent.BuildGui)
local Config = require(ReplicatedStorage.Shared.Config)
local OwnRaft = require(script.Parent.OwnRaft)

local state = ReplicatedStorage.Shared:WaitForChild("RoundState")
local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("RoomGui") :: any
local marker = gui.DoorMarker

local TAG = "RoomDoor"
local OPEN_SIGN_HEIGHT = 0.18 -- share of the door an open one's sign covers, to stay above people's heads
local OPEN_SIGN_TOP = 0.01
local MARKER_MARGIN = 8 -- pixels between the marker and the edge of the screen

local MAX_SIZE = Config.Build.MaxRaftSize

local ownDoor: BasePart? = nil -- nil if it has none, or it hasn't streamed in

local RoomDoors = {}

-- The sign still shows when the door doesn't, so on an open one it shrinks to a strip along the top.
local function showSign(door: BasePart, open: boolean)
	local panel = door:FindFirstChild("Panel", true) :: Frame?
	if not panel then
		return
	end
	-- Kept on the sign itself, so that it goes when the door streams out.
	if not panel:GetAttribute("ShutSize") then
		panel:SetAttribute("ShutSize", panel.Size)
		panel:SetAttribute("ShutPosition", panel.Position)
	end
	local size = panel:GetAttribute("ShutSize") :: UDim2
	local position = panel:GetAttribute("ShutPosition") :: UDim2
	panel.Size = if open then UDim2.new(size.X, UDim.new(OPEN_SIGN_HEIGHT, 0)) else size
	panel.Position = if open then UDim2.new(position.X, UDim.new(OPEN_SIGN_TOP, 0)) else position
end

local function update(door: BasePart)
	local buildPhase = state:GetAttribute("Phase") == "Build"
	local open = buildPhase and door:GetAttribute("Open") == true
	local passable = open
	if door:GetAttribute("OwnerId") == player.UserId then
		-- In the editor it has to block, or the camera would leave the room through it.
		passable = buildPhase and not OwnRaft.is("Building")
	end
	door.CanCollide = not passable
	door.LocalTransparencyModifier = if open then 1 else 0
	showSign(door, open)
end

local function updateAll()
	ownDoor = nil
	for _, door in CollectionService:GetTagged(TAG) do
		if door:IsA("BasePart") and door:IsDescendantOf(workspace) then
			update(door)
			if door:GetAttribute("OwnerId") == player.UserId then
				ownDoor = door
			end
		end
	end
end

-- Doors come and go as the place streams.
local function watch(door: Instance)
	door:GetAttributeChangedSignal("Open"):Connect(updateAll)
	door:GetAttributeChangedSignal("OwnerId"):Connect(updateAll)
end

-- Where the player's own door is, or their room if the door hasn't streamed in. Nil while they
-- are home, or have no room.
local function findWayHome(): Vector3?
	local raft = OwnRaft.get()
	local character = player.Character
	if not raft or not character or OwnRaft.is("Building") or OwnRaft.is("Finished") then
		return nil
	end
	if state:GetAttribute("Phase") ~= "Build" then
		return nil
	end
	local origin = raft:GetAttribute("Origin") :: CFrame
	local center = origin * Vector3.new(MAX_SIZE[1] / 2, 0, MAX_SIZE[3] / 2)
	local door = ownDoor
	if Arena.isInRoom(center, door, character:GetPivot().Position) then
		return nil
	end
	return if door then door.Position + Vector3.yAxis * door.Size.Y / 2 else center
end

-- Points the marker at a place, or at the edge of the screen it is past. It stays below the
-- buttons at the top, and above the thumbstick and jump button.
local function placeMarker(place: Vector3)
	local camera = workspace.CurrentCamera
	local screen = gui.AbsoluteSize
	local half = math.max(marker.AbsoluteSize.X, marker.Label.AbsoluteSize.X) / 2 + MARKER_MARGIN
	local top = gui.Top.AbsolutePosition.Y - gui.AbsolutePosition.Y + gui.Top.AbsoluteSize.Y
		+ marker.AbsoluteSize.Y + MARKER_MARGIN
	local bottom = math.max(top, screen.Y - math.max(MARKER_MARGIN, BuildGui.getControlsHeight()))

	local point = camera:WorldToScreenPoint(place)
	local x, y = point.X - gui.AbsolutePosition.X, point.Y - gui.AbsolutePosition.Y
	if point.Z <= 0 then
		-- Points behind the camera land on the wrong side, so go by which way to turn.
		local right = camera.CFrame:PointToObjectSpace(place).X > 0
		x, y = if right then math.huge else -math.huge, screen.Y / 2
	end
	marker.Arrow.Rotation = if x < 0 then 90 elseif x > screen.X then -90 else 0
	marker.Position = UDim2.fromOffset(math.clamp(x, half, screen.X - half), math.clamp(y, top, bottom))
end

function RoomDoors.start()
	for _, door in CollectionService:GetTagged(TAG) do
		watch(door)
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(function(door)
		watch(door)
		updateAll()
	end)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(updateAll)
	state:GetAttributeChangedSignal("Phase"):Connect(updateAll)
	OwnRaft.watch(updateAll)

	RunService:BindToRenderStep("DoorMarker", Enum.RenderPriority.Camera.Value + 2, function()
		local place = findWayHome()
		marker.Visible = place ~= nil
		if place then
			placeMarker(place)
		end
	end)
end

return RoomDoors

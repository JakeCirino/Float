--!strict
-- Hides everyone else's raft until the flood starts, unless their door is open, so nobody can
-- see what the others are building. This works in any arena, however high its walls are.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local state = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("RoundState")
local rafts = workspace:WaitForChild("Rafts")
local player = Players.LocalPlayer

local RaftPrivacy = {}

local function isPrivate(raft: Instance): boolean
	local owner = raft:GetAttribute("OwnerId") -- the example rafts have none
	return state:GetAttribute("Phase") == "Build"
		and owner ~= nil
		and owner ~= player.UserId
		and not raft:GetAttribute("DoorOpen")
end

-- Only changes how it looks on this machine, so the raft itself isn't affected.
local function update(instance: Instance, hidden: boolean)
	if instance:IsA("BasePart") or instance:IsA("Decal") then
		instance.LocalTransparencyModifier = if hidden then 1 else 0
	end
end

local function updateRaft(raft: Instance)
	local hidden = isPrivate(raft)
	for _, instance in raft:GetDescendants() do
		update(instance, hidden)
	end
end

local function watch(raft: Instance)
	raft.DescendantAdded:Connect(function(instance)
		update(instance, isPrivate(raft))
	end)
	raft:GetAttributeChangedSignal("DoorOpen"):Connect(function()
		updateRaft(raft)
	end)
	updateRaft(raft)
end

function RaftPrivacy.start()
	rafts.ChildAdded:Connect(watch)
	for _, raft in rafts:GetChildren() do
		watch(raft)
	end
	state:GetAttributeChangedSignal("Phase"):Connect(function()
		for _, raft in rafts:GetChildren() do
			updateRaft(raft)
		end
	end)
end

return RaftPrivacy

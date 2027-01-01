--!strict
-- The player's own raft, which they have from the build phase until the end of the round. What
-- it is up to (Building, Ready, DoorOpen and so on) is in its attributes: see RaftBuilder on the
-- server.

local Players = game:GetService("Players")

local rafts = workspace:WaitForChild("Rafts")
local player = Players.LocalPlayer

local raft: Model? = nil
local listeners: { () -> () } = {}

local OwnRaft = {}

function OwnRaft.get(): Model?
	return raft
end

-- Whether an attribute of the raft is true. False without a raft.
function OwnRaft.is(attribute: string): boolean
	return raft ~= nil and raft:GetAttribute(attribute) == true
end

function OwnRaft.hasParts(): boolean
	return raft ~= nil and raft:FindFirstChildWhichIsA("BasePart") ~= nil
end

-- Calls `listener` now, and whenever the raft comes, goes, or changes its parts or attributes.
-- Listeners are called in the order they were added.
function OwnRaft.watch(listener: () -> ())
	table.insert(listeners, listener)
	listener()
end

local function changed()
	for _, listener in listeners do
		listener()
	end
end

local function add(child: Instance)
	if child:IsA("Model") and child:GetAttribute("OwnerId") == player.UserId then
		raft = child
		child.AttributeChanged:Connect(changed)
		child.ChildAdded:Connect(changed)
		child.ChildRemoved:Connect(changed)
		changed()
	end
end

rafts.ChildAdded:Connect(add)
rafts.ChildRemoved:Connect(function(child)
	if child == raft then
		raft = nil
		changed()
	end
end)
for _, child in rafts:GetChildren() do
	add(child)
end

return OwnRaft

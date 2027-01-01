--!strict
-- Keys and gamepad buttons for what is in the row above the build panel: building, testing, the
-- door and being ready. The buttons themselves are in RoomController. They work next to
-- BuildInput, so the keys must differ from the ones there, unless only one of the two is active.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RoomInput = {}

local Key = Enum.KeyCode

local context = Instance.new("InputContext")
context.Name = "RoomContext"
context.Enabled = false

local function addAction(name: string, keys: { Enum.KeyCode }): InputAction
	local action = Instance.new("InputAction")
	action.Name = name
	action.Type = Enum.InputActionType.Bool
	for _, key in keys do
		local binding = Instance.new("InputBinding")
		binding.Name = key.Name
		binding.KeyCode = key
		binding.Parent = action
	end
	action.Parent = context
	return action
end

RoomInput.actions = {
	build = addAction("Build", { Key.B, Key.DPadUp }),
	test = addAction("Test", { Key.G, Key.DPadDown }),
	door = addAction("Door", { Key.F, Key.ButtonL2 }),
	ready = addAction("Ready", { Key.R, Key.ButtonX }), -- these turn and remove parts in the editor
}
context.Parent = ReplicatedStorage

function RoomInput.setEnabled(enabled: boolean)
	context.Enabled = enabled
end

return RoomInput

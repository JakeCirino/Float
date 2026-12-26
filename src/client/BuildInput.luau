--!strict
-- Build controls for mouse and keyboard, gamepad and touch. They only fire while
-- the player is building.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BuildInput = {}

local context = Instance.new("InputContext")
context.Name = "BuildContext"
context.Enabled = false

local function addAction(name: string, keys: { Enum.KeyCode }, button: GuiButton?): InputAction
	local action = Instance.new("InputAction")
	action.Name = name
	action.Type = Enum.InputActionType.Bool
	for _, key in keys do
		local binding = Instance.new("InputBinding")
		binding.Name = key.Name
		binding.KeyCode = key
		binding.Parent = action
	end
	if button then
		local binding = Instance.new("InputBinding")
		binding.Name = "Button"
		binding.UIButton = button
		binding.Parent = action
	end
	action.Parent = context
	return action
end

export type Actions = {
	place: InputAction,
	turn: InputAction,
	tip: InputAction,
	remove: InputAction,
	putAway: InputAction,
	nextPart: InputAction,
	previousPart: InputAction,
	switchTab: InputAction,
}
export type Buttons = { place: GuiButton, turn: GuiButton, tip: GuiButton, remove: GuiButton }

function BuildInput.create(buttons: Buttons): Actions
	local Key = Enum.KeyCode
	local actions: Actions = {
		place = addAction("Place", { Key.MouseLeftButton, Key.ButtonR2 }, buttons.place),
		turn = addAction("Turn", { Key.R, Key.ButtonR1 }, buttons.turn),
		tip = addAction("Tip", { Key.T, Key.ButtonL1 }, buttons.tip),
		remove = addAction("RemovePart", { Key.X, Key.ButtonX }, buttons.remove),
		putAway = addAction("PutAway", { Key.Q, Key.ButtonB }),
		-- Mouse and touch players pick from the cards instead.
		nextPart = addAction("NextPart", { Key.DPadRight }),
		previousPart = addAction("PreviousPart", { Key.DPadLeft }),
		switchTab = addAction("SwitchTab", { Key.E, Key.ButtonY }),
	}
	context.Parent = ReplicatedStorage
	return actions
end

function BuildInput.setEnabled(enabled: boolean)
	context.Enabled = enabled
end

return BuildInput

--!strict
-- The row of buttons players have during the build phase: Build, Test, the door and Ready, and
-- Done in the build panel. The layout is StarterGui.RoomGui in the place.
--
-- The buttons only ask the server. What they show comes from the attributes of the raft, so a
-- request that is ignored can't leave them wrong.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local BuildGui = require(script.Parent.BuildGui)
local OwnRaft = require(script.Parent.OwnRaft)
local RoomInput = require(script.Parent.RoomInput)

local remotes = ReplicatedStorage.Shared:WaitForChild("Remotes") :: any
local state = ReplicatedStorage.Shared:WaitForChild("RoundState")
local gui = Players.LocalPlayer:WaitForChild("PlayerGui"):WaitForChild("RoomGui") :: any
local hint = gui.Top.Hint
local buttons = gui.Top.Buttons
local actions = RoomInput.actions

local ON_COLOR = Color3.fromHex("#8CC63F")
local UNAVAILABLE = 0.5 -- transparency of the text on buttons that need a part first

local textColor = buttons.Ready.Label.TextColor3

local RoomController = {}

local function update()
	local raft = OwnRaft.get()
	local shown = raft ~= nil and state:GetAttribute("Phase") == "Build" and not OwnRaft.is("Finished")
	gui.Enabled = shown
	RoomInput.setEnabled(shown)
	if not raft or not shown then
		BuildGui.deselectIn(gui)
		return
	end

	local building, testing = OwnRaft.is("Building"), OwnRaft.is("Testing")
	local hasParts = OwnRaft.hasParts()
	local missing = if hasParts then 0 else UNAVAILABLE

	hint.Visible = not building and not hasParts
	buttons.Build.Visible = not building
	buttons.Build.Label.Text = if testing then "Back to building" else "Build"
	buttons.Build.Outline.Enabled = not hasParts

	-- The server leaves these two out if the room has no pool or no door.
	buttons.Test.Visible = raft:GetAttribute("Testing") ~= nil and not testing
	buttons.Test.Label.TextTransparency = missing
	actions.test.Enabled = buttons.Test.Visible
	local open = raft:GetAttribute("DoorOpen")
	buttons.Door.Visible = open ~= nil
	buttons.Door.Label.Text = if open then "Door: Open" else "Door: Locked"
	buttons.Door.Label.TextColor3 = if open then ON_COLOR else textColor
	actions.door.Enabled = buttons.Door.Visible

	local ready = OwnRaft.is("Ready")
	buttons.Ready.Visible = not building and not testing
	buttons.Ready.Label.Text = if ready then "Ready ✓" else "Ready"
	buttons.Ready.Label.TextColor3 = if ready then ON_COLOR else textColor
	buttons.Ready.Label.TextTransparency = missing
	actions.ready.Enabled = buttons.Ready.Visible
end

-- Asks the server to switch one of the raft's attributes.
local function toggle(remote: RemoteEvent, attribute: string)
	if OwnRaft.get() then
		remote:FireServer(not OwnRaft.is(attribute))
	end
end

function RoomController.start()
	local function connect(clicked: { GuiButton }, action: InputAction, press: () -> ())
		for _, button in clicked do
			button.Activated:Connect(press)
		end
		action.Pressed:Connect(function()
			-- With a button selected, a gamepad is moving through the menu.
			if UserInputService.PreferredInput ~= Enum.PreferredInput.Gamepad or not GuiService.SelectedObject then
				press()
			end
		end)
	end
	connect({ buttons.Build, BuildGui.finishButton }, actions.build, function()
		-- The server opens the editor once the test is over.
		if OwnRaft.is("Testing") then
			toggle(remotes.SetTesting, "Testing")
		else
			toggle(remotes.SetBuilding, "Building")
		end
	end)
	connect({ buttons.Test }, actions.test, function()
		toggle(remotes.SetTesting, "Testing")
	end)
	connect({ buttons.Door }, actions.door, function()
		toggle(remotes.SetDoorOpen, "DoorOpen")
	end)
	connect({ buttons.Ready }, actions.ready, function()
		toggle(remotes.SetReady, "Ready")
	end)

	BuildGui.followDevice({
		[buttons.Build] = actions.build,
		[buttons.Test] = actions.test,
		[buttons.Door] = actions.door,
		[buttons.Ready] = actions.ready,
		[BuildGui.finishButton] = actions.build,
	})
	state:GetAttributeChangedSignal("Phase"):Connect(update)
	OwnRaft.watch(update)
end

return RoomController

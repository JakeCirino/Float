--!strict
-- Fills in and updates the build panel. The panel itself is StarterGui.BuildGui
-- in the place, so its layout and colors can be edited in Studio.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local RaftPart = require(ReplicatedStorage.Shared.RaftPart)

local gui = Players.LocalPlayer:WaitForChild("PlayerGui"):WaitForChild("BuildGui") :: any
local panel = gui.Panel
local message = gui.Message
local toolButtons = panel.Tools.Left

local PREVIEW_VIEW = Vector3.new(1, 0.8, -1.4).Unit -- where the card cameras look from; -Z is the front
local PREVIEW_FOV = 30

-- On screens smaller than this the panel shrinks to leave room for the game.
local FULL_SIZE_SCREEN = Vector2.new(560, 720)
local MIN_SCALE = 0.7
local MARGIN = 12 -- pixels between the panel and the edge of the screen

-- Roblox's jump button and thumbstick: 70 pixels on phones and 120 on tablets.
local PHONE_SIZE = 500 -- shortest side of the biggest phone screen
local PHONE_JUMP_BUTTON, TABLET_JUMP_BUTTON = 70, 120

local BuildGui = {}

BuildGui.buttons = {
	place = gui.Place :: TextButton,
	turn = toolButtons.TurnTool :: TextButton,
	tip = toolButtons.TipTool :: TextButton,
	remove = toolButtons.RemoveTool :: TextButton,
}
BuildGui.finishButton = panel.Tools.Finish :: TextButton

local cards: { [string]: any } = {}
local buttonColor = BuildGui.buttons.remove.BackgroundColor3
local messageColor = message.TextColor3

local function showPreview(preview: ViewportFrame, id: string)
	local mesh = RaftPart.createMesh(id)
	mesh.Parent = preview

	local camera = Instance.new("Camera")
	camera.FieldOfView = PREVIEW_FOV
	local distance = mesh.Size.Magnitude / 2 / math.sin(math.rad(PREVIEW_FOV / 2))
	camera.CFrame = CFrame.lookAt(PREVIEW_VIEW * distance, Vector3.zero)
	camera.Parent = preview
	preview.CurrentCamera = camera
end

-- Makes a card for every part. Calls onPick with its id when one is chosen.
function BuildGui.createCards(onPick: (id: string) -> ())
	local template = panel.Parts.PartCard
	template.Parent = nil
	for i, def in Config.RaftParts do
		local card = template:Clone()
		card.Name = def.id
		card.LayoutOrder = i
		card.PartName.Text = def.name
		card.Price.Text = `${def.price}`
		showPreview(card.Preview, def.id)
		card.Activated:Connect(function()
			onPick(def.id)
		end)
		card.Parent = panel.Parts
		cards[def.id] = card
	end
end

function BuildGui.setVisible(visible: boolean)
	gui.Enabled = visible
end

-- Marks the held part's card and scrolls to it if it is out of view.
function BuildGui.setSelected(id: string?)
	for cardId, card in cards do
		card.Outline.Enabled = cardId == id
	end
	local card = if id then cards[id] else nil
	if card then
		local list: ScrollingFrame = panel.Parts
		local left = card.AbsolutePosition.X - list.AbsolutePosition.X
		local past = left + card.AbsoluteSize.X - list.AbsoluteWindowSize.X
		if left < 0 then
			list.CanvasPosition += Vector2.new(left, 0)
		elseif past > 0 then
			list.CanvasPosition += Vector2.new(past, 0)
		end
	end
end

function BuildGui.setRemoving(removing: boolean)
	BuildGui.buttons.remove.BackgroundColor3 = if removing then Color3.fromHex("#D13B34") else buttonColor
	BuildGui.buttons.place.Text = if removing then "Remove" else "Place"
end

-- Shows the touch Place button, which mouse and gamepad players don't need.
function BuildGui.setPlaceButton(needed: boolean)
	gui.Place.Visible = needed and UserInputService.PreferredInput == Enum.PreferredInput.Touch
end

function BuildGui.setMessage(text: string, color: Color3?)
	message.Text = text
	message.TextColor3 = color or messageColor
end

function BuildGui.setCount(count: number, pieces: number)
	local text = `{count}/{Config.Build.MaxParts} parts`
	if pieces > 1 then
		text ..= `, {pieces} pieces`
	end
	toolButtons.Count.Text = text
	BuildGui.finishButton.TextTransparency = if count > 0 then 0 else 0.5
end

-- Whether a point on the screen, as from GetMouseLocation, is over the panel.
function BuildGui.isOver(point: Vector2): boolean
	-- GUI positions start below the top bar, but mouse positions don't.
	local relative = point - GuiService:GetGuiInset() - panel.AbsolutePosition
	local size = panel.AbsoluteSize
	return relative.X >= 0 and relative.Y >= 0 and relative.X <= size.X and relative.Y <= size.Y
end

-- How much of the bottom of the screen the panel takes up, in pixels.
function BuildGui.getCoveredHeight(): number
	local top = panel.AbsolutePosition.Y + GuiService:GetGuiInset().Y
	return math.max(workspace.CurrentCamera.ViewportSize.Y - top, 0)
end

-- Sizes the panel for the screen. Touch players get taller buttons and messages
-- out of the way at the top, since the panel takes up so much of a phone. It also
-- stays clear of the thumbstick and jump button: between them when the screen is
-- wide, and above them when it is tall.
local function fitScreen()
	local screen = workspace.CurrentCamera.ViewportSize
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local jumpButton = if math.min(screen.X, screen.Y) <= PHONE_SIZE then PHONE_JUMP_BUTTON else TABLET_JUMP_BUTTON
	local controls = jumpButton * 1.8

	local scale = math.clamp(math.min(screen.X / FULL_SIZE_SCREEN.X, screen.Y / FULL_SIZE_SCREEN.Y), MIN_SCALE, 1)
	local toolHeight = if touch then 44 / scale else 36
	local height = toolHeight + 152
	local side, bottom, placeBottom = MARGIN, MARGIN, controls
	if touch and screen.X > screen.Y then
		side, bottom = jumpButton * 1.6, MARGIN / 3
	elseif touch then
		bottom = controls
		placeBottom = controls + height * scale + MARGIN
	end

	-- UIScale also shrinks the width, so ask for more to still fill the screen.
	panel.UIScale.Scale = scale
	panel.Size = UDim2.new(1 / scale, -2 * side / scale, 0, height)
	panel.Position = UDim2.new(0.5, 0, 1, -bottom)
	panel.Tools.Size = UDim2.new(1, 0, 0, toolHeight)
	panel.Parts.Position = UDim2.fromOffset(0, toolHeight + 8)
	panel.Parts.Size = UDim2.new(1, 0, 1, -toolHeight - 8)

	message.AnchorPoint = Vector2.new(0.5, if touch then 0 else 1)
	message.Position = if touch
		then UDim2.new(0.5, 0, 0, 4)
		else UDim2.new(0.5, 0, 1, -(bottom + height * scale + 8))
	gui.Place.Position = UDim2.new(1, -16, 1, -placeBottom)
end

-- Keeps the key hints and layout right for the device in use.
function BuildGui.followDevice(hints: { [TextButton]: InputAction })
	local function update()
		for button, action in hints do
			local key = (button :: any).Key
			local binding = action.PreferredBinding
			local code = if binding then binding.KeyCode else Enum.KeyCode.None
			key.Visible = code ~= Enum.KeyCode.None
			if key.Visible then
				key.Text = UserInputService:GetStringForKeyCode(code):gsub("^Button", "")
			end
		end
		fitScreen()
	end
	for _, action in hints do
		action:GetPropertyChangedSignal("PreferredBinding"):Connect(update)
	end
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(update)
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(fitScreen)
	update()
end

return BuildGui

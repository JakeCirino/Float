--!strict
-- Fills in and updates the build panel. The panel itself is StarterGui.BuildGui
-- in the place, so its layout and colors can be edited in Studio.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)
local GunRules = require(ReplicatedStorage.Shared.GunRules)
local MoneyRules = require(ReplicatedStorage.Shared.MoneyRules)
local RaftPart = require(ReplicatedStorage.Shared.RaftPart)

local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
local gui = playerGui:WaitForChild("BuildGui") :: any
local roomButtons = (playerGui:WaitForChild("RoomGui") :: any).Top.Buttons
local panel = gui.Panel
local message = gui.Message
local header = panel.Header
local toolButtons = panel.Tools.Left

local PREVIEW_VIEW = Vector3.new(1, 0.8, -1.4).Unit -- where the card cameras look from; -Z is the front
local PREVIEW_FOV = 30
local MIN_GUN_LENGTH = 2.5 -- studs a gun card shows, so pistols look smaller than rifles

-- On screens smaller than this the panel shrinks to leave room for the game.
local FULL_SIZE_SCREEN = Vector2.new(560, 720)
local MIN_SCALE = 0.7
local MARGIN = 12 -- pixels between the panel and the edge of the screen
local HEADER_GAP = 8 -- between the panel and the tabs above it
local TOUCH_MESSAGE_TOP = 46 -- where messages start on touch screens, just below the buttons of RoomGui

-- Roblox's jump button and thumbstick: 70 pixels on phones and 120 on tablets.
local PHONE_SIZE = 500 -- shortest side of the biggest phone screen
local PHONE_JUMP_BUTTON, TABLET_JUMP_BUTTON = 70, 120
local CONTROLS_HEIGHT = 1.8 -- from the bottom of the screen to just above them, in jump buttons

local BOUGHT_COLOR = Color3.fromHex("#8CC63F")
local TOO_MUCH_COLOR = Color3.fromHex("#FF6B62")

export type Tab = "Raft" | "Weapons"
type Card = { id: string, price: number, button: any }

local BuildGui = {}

BuildGui.buttons = {
	place = gui.Place :: TextButton,
	turn = toolButtons.TurnTool :: TextButton,
	tip = toolButtons.TipTool :: TextButton,
	remove = toolButtons.RemoveTool :: TextButton,
}
BuildGui.finishButton = panel.Tools.Finish :: TextButton
BuildGui.tabs = header.Tabs :: Frame

local partCards: { Card } = {}
local gunCards: { Card } = {}
local cardTemplate = panel.Parts.Card
cardTemplate.Parent = nil
local priceColor = cardTemplate.Price.TextColor3
local openTabColors = { back = header.Tabs.Raft.BackgroundColor3, text = header.Tabs.Raft.TextColor3 }
local closedTabColors = { back = header.Tabs.Weapons.BackgroundColor3, text = header.Tabs.Weapons.TextColor3 }
local partCount, gunCount = "", 0
local openTab: Tab = "Raft"
local buttonColor = BuildGui.buttons.remove.BackgroundColor3
local messageColor = message.TextColor3

local function addCamera(preview: ViewportFrame, cframe: CFrame)
	local camera = Instance.new("Camera")
	camera.FieldOfView = PREVIEW_FOV
	camera.CFrame = cframe
	camera.Parent = preview
	preview.CurrentCamera = camera
end

local function showPart(preview: ViewportFrame, id: string)
	local mesh = RaftPart.createMesh(id)
	mesh.Parent = preview
	local distance = mesh.Size.Magnitude / 2 / math.sin(math.rad(PREVIEW_FOV / 2))
	addCamera(preview, CFrame.lookAt(PREVIEW_VIEW * distance, Vector3.zero))
end

-- Shows a gun from its right side, with the muzzle to the right.
local function showGun(preview: ViewportFrame, id: string)
	local model = Instance.new("Model")
	for _, part in ReplicatedStorage:WaitForChild("Guns"):WaitForChild(id):GetChildren() do
		if part:IsA("MeshPart") then
			part:Clone().Parent = model
		end
	end
	model.Parent = preview

	local middle, size = model:GetBoundingBox()
	local slope = math.tan(math.rad(PREVIEW_FOV / 2))
	-- Not AbsoluteSize, which isn't worked out while the panel is hidden.
	local aspect = (cardTemplate.Size.X.Offset + preview.Size.X.Offset) / preview.Size.Y.Offset
	local length = math.max(size.Z, MIN_GUN_LENGTH)
	local distance = math.max(length / aspect, size.Y) / 2 / slope + size.X / 2
	addCamera(preview, CFrame.lookAt(middle.Position + Vector3.xAxis * distance, middle.Position))
end

local function addCard(list: ScrollingFrame, cards: { Card }, def: { id: string, name: string, price: number }): any
	local button = cardTemplate:Clone()
	button.Name = def.id
	button.LayoutOrder = #cards + 1
	button.Title.Text = def.name
	button.Price.Text = `${def.price}`
	button.Parent = list
	table.insert(cards, { id = def.id, price = def.price, button = button })
	return button
end

-- Makes a card for every part. Calls onPick with its id when one is chosen.
function BuildGui.createCards(onPick: (id: string) -> ())
	for _, def in Config.RaftParts do
		local button = addCard(panel.Parts, partCards, def)
		showPart(button.Preview, def.id)
		button.Activated:Connect(function()
			onPick(def.id)
		end)
	end
end

-- The same for guns. Also calls onPoint when the mouse moves over one.
function BuildGui.createGunCards(onPick: (id: string) -> (), onPoint: (id: string) -> ())
	for _, def in Config.Guns do
		local button = addCard(panel.Guns, gunCards, def)
		showGun(button.Preview, def.id)
		button.Activated:Connect(function()
			onPick(def.id)
		end)
		button.MouseEnter:Connect(function()
			onPoint(def.id)
		end)
	end
end

local function showCount()
	toolButtons.Count.Text = if openTab == "Raft" then partCount
		elseif gunCount == 1 then "1 weapon"
		else `{gunCount} weapons`
end

function BuildGui.setTab(tab: Tab)
	openTab = tab
	for _, button in { header.Tabs.Raft, header.Tabs.Weapons } do
		local colors = if button.Name == tab then openTabColors else closedTabColors
		button.BackgroundColor3 = colors.back
		button.TextColor3 = colors.text
	end
	local raft = tab == "Raft"
	panel.Parts.Visible = raft
	panel.Guns.Visible = not raft
	for _, name in { "turn", "tip", "remove" } do
		BuildGui.buttons[name].Visible = raft
	end
	showCount()
end

-- Shows what the player has and spent, and which prices they can pay. `raft` is theirs,
-- which is where the guns they bought are kept.
function BuildGui.setMoney(money: number, spent: number, raft: Model)
	header.Money.Amount.Text = `${money}`
	header.Money.Spent.Text = `Spent ${spent} of ${Config.Money.MaxSpend}`
	gunCount = 0
	for _, cards in { partCards, gunCards } do
		for _, card in cards do
			local label = card.button.Price
			if raft:GetAttribute(GunRules.boughtAttribute(card.id)) then
				gunCount += 1
				label.Text = "Bought"
				label.TextColor3 = BOUGHT_COLOR
			else
				label.Text = `${card.price}`
				label.TextColor3 = if MoneyRules.problem(card.price, money, spent) then TOO_MUCH_COLOR else priceColor
			end
		end
	end
	showCount()
end

-- Hiding a gui doesn't deselect the button in it that a gamepad has selected, and with one
-- selected the D-pad only moves through menus.
function BuildGui.deselectIn(hidden: ScreenGui)
	local selected = GuiService.SelectedObject
	if selected and selected:IsDescendantOf(hidden) then
		GuiService.SelectedObject = nil
	end
end

function BuildGui.setVisible(visible: boolean)
	gui.Enabled = visible
	if not visible then
		BuildGui.deselectIn(gui)
	end
end

-- Marks one card and scrolls to it if it is out of view.
local function selectCard(list: ScrollingFrame, cards: { Card }, id: string?)
	for _, card in cards do
		local button = card.button
		button.Outline.Enabled = card.id == id
		if card.id == id then
			local left = button.AbsolutePosition.X - list.AbsolutePosition.X
			local past = left + button.AbsoluteSize.X - list.AbsoluteWindowSize.X
			if left < 0 then
				list.CanvasPosition += Vector2.new(left, 0)
			elseif past > 0 then
				list.CanvasPosition += Vector2.new(past, 0)
			end
		end
	end
end

function BuildGui.setSelected(id: string?)
	selectCard(panel.Parts, partCards, id)
end

function BuildGui.setGunSelected(id: string?)
	selectCard(panel.Guns, gunCards, id)
end

-- Returns the id that comes `by` places after this one, going around at the ends.
function BuildGui.cycle(defs: { { id: string } }, id: string?, by: number): string
	local index = if by > 0 then 0 else #defs + 1
	for i, def in defs do
		if def.id == id then
			index = i
		end
	end
	return defs[(index + by - 1) % #defs + 1].id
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
	partCount = text
	showCount()
end

-- Whether a point on the screen, as from GetMouseLocation, is over the panel, what is
-- on top of it, or a button of RoomGui.
function BuildGui.isOver(point: Vector2): boolean
	-- GUI positions start below the top bar, but mouse positions don't.
	local below = point - GuiService:GetGuiInset()
	local frames: { any } = { panel, header.Tabs, header.Money }
	for _, button in roomButtons:GetChildren() do
		if button:IsA("GuiButton") and button.Visible then
			table.insert(frames, button)
		end
	end
	for _, frame in frames do
		local relative = below - frame.AbsolutePosition
		local size = frame.AbsoluteSize
		if relative.X >= 0 and relative.Y >= 0 and relative.X <= size.X and relative.Y <= size.Y then
			return true
		end
	end
	return false
end

-- How much of the bottom of the screen the panel takes up, in pixels.
function BuildGui.getCoveredHeight(): number
	local top = panel.AbsolutePosition.Y + GuiService:GetGuiInset().Y
	return math.max(workspace.CurrentCamera.ViewportSize.Y - top, 0)
end

local function getJumpButtonSize(): number
	local screen = workspace.CurrentCamera.ViewportSize
	return if math.min(screen.X, screen.Y) <= PHONE_SIZE then PHONE_JUMP_BUTTON else TABLET_JUMP_BUTTON
end

-- How much of the bottom of the screen Roblox's thumbstick and jump button take up, in
-- pixels. Nothing if the player isn't using touch.
function BuildGui.getControlsHeight(): number
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	return if touch then getJumpButtonSize() * CONTROLS_HEIGHT else 0
end

-- Sizes the panel for the screen. Touch players get taller buttons and messages
-- out of the way near the top, since the panel takes up so much of a phone. It also
-- stays clear of the thumbstick and jump button: between them when the screen is
-- wide, and above them when it is tall.
local function fitScreen()
	local screen = workspace.CurrentCamera.ViewportSize
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local jumpButton = getJumpButtonSize()
	local controls = jumpButton * CONTROLS_HEIGHT

	local scale = math.clamp(math.min(screen.X / FULL_SIZE_SCREEN.X, screen.Y / FULL_SIZE_SCREEN.Y), MIN_SCALE, 1)
	local toolHeight = if touch then 44 / scale else 36
	local height = toolHeight + 152
	local top = (height + HEADER_GAP + toolHeight) * scale -- of the header, from the bottom of the panel
	local side, bottom, placeBottom = MARGIN, MARGIN, controls
	if touch and screen.X > screen.Y then
		side, bottom = jumpButton * 1.6, MARGIN / 3
	elseif touch then
		bottom = controls
		placeBottom = controls + top + MARGIN
	end

	-- UIScale also shrinks the width, so ask for more to still fill the screen.
	panel.UIScale.Scale = scale
	panel.Size = UDim2.new(1 / scale, -2 * side / scale, 0, height)
	panel.Position = UDim2.new(0.5, 0, 1, -bottom)
	header.Size = UDim2.new(header.Size.X, UDim.new(0, toolHeight))
	header.Position = UDim2.new(header.Position.X, UDim.new(0, -panel.UIPadding.PaddingTop.Offset - HEADER_GAP))
	panel.Tools.Size = UDim2.new(1, 0, 0, toolHeight)
	for _, list in { panel.Parts, panel.Guns } do
		list.Position = UDim2.fromOffset(0, toolHeight + 8)
		list.Size = UDim2.new(1, 0, 1, -toolHeight - 8)
	end

	message.AnchorPoint = Vector2.new(0.5, if touch then 0 else 1)
	message.Position = if touch
		then UDim2.new(0.5, 0, 0, TOUCH_MESSAGE_TOP)
		else UDim2.new(0.5, 0, 1, -(bottom + top + 8))
	gui.Place.Position = UDim2.new(1, -16, 1, -placeBottom)
end

-- Keeps the key hints and layout right for the device in use. Each hint is the label
-- named Key inside something.
function BuildGui.followDevice(hints: { [GuiObject]: InputAction })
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

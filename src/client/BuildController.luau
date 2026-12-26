--!strict
-- Lets the player pick raft parts, aim them and place them at any position and angle,
-- and switch to the tab where they buy weapons (see WeaponShop).
--
-- The part being aimed is only a local preview. Placed parts come back from the
-- server as children of the player's raft model.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local BuildCamera = require(script.Parent.BuildCamera)
local BuildGui = require(script.Parent.BuildGui)
local BuildInput = require(script.Parent.BuildInput)
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local Config = require(ReplicatedStorage.Shared.Config)
local Floatability = require(ReplicatedStorage.Shared.Floatability)
local MoneyRules = require(ReplicatedStorage.Shared.MoneyRules)
local RaftPart = require(ReplicatedStorage.Shared.RaftPart)
local WeaponShop = require(script.Parent.WeaponShop)

local remotes = ReplicatedStorage.Shared:WaitForChild("Remotes") :: any
local rafts = workspace:WaitForChild("Rafts")
local player = Players.LocalPlayer

local REACH = 500 -- studs from the camera to look for a part to remove
local ERROR_SECONDS = 2 -- how long a refusal from the server stays up
local WARNING_SECONDS = 6 -- how long players are told that their money won't be saved
local TURN_SPEED = math.rad(120) -- per second, while Turn or Tip is held

local GOOD = Color3.fromHex("#8CC63F")
local LOOSE = Color3.fromHex("#F4C531")
local BAD = Color3.fromHex("#FF6B62")

type Session = {
	raft: Model,
	origin: CFrame, -- corner of the build area
	shapes: { [Instance]: BuildRules.Shape },
	limits: Part,
	connections: { RBXScriptConnection },
}
type Preview = { id: string, part: Part, outline: SelectionBox }

local actions = BuildInput.create(BuildGui.buttons)
local session: Session? = nil
local preview: Preview? = nil -- the part in hand
local offset: CFrame? = nil -- where it would go, if it is allowed there
local rotation = CFrame.identity
local removing = false
local shopping = false -- the Weapons tab is open
local hovered: Instance? = nil -- the placed part that would be removed
local touchRay: Ray? = nil -- where a touch player last tapped
local errorText, errorUntil = "", 0
local warned = false -- about money that won't be saved

local raycastParams = RaycastParams.new()
raycastParams.FilterType = Enum.RaycastFilterType.Include

local removeOutline = Instance.new("SelectionBox")
removeOutline.Color3 = BAD
removeOutline.SurfaceColor3 = BAD
removeOutline.SurfaceTransparency = 0.7
removeOutline.LineThickness = 0.06

local BuildController = {}

local function showError(text: string, seconds: number?)
	errorText, errorUntil = text, os.clock() + (seconds or ERROR_SECONDS)
end

local function getMoney(current: Session): (number, number)
	return player:GetAttribute("Money") or 0, current.raft:GetAttribute("Spent") or 0
end

-- Outlines the space the player can build in, which is also the biggest a raft
-- can be.
local function showLimits(origin: CFrame): Part
	local size = Vector3.new(table.unpack(Config.Build.MaxRaftSize))
	local limits = Instance.new("Part")
	limits.Name = "BuildLimits"
	limits.Anchored = true
	limits.CanCollide = false
	limits.CanQuery = false
	limits.CanTouch = false
	limits.Transparency = 1
	limits.Size = size
	limits.CFrame = origin * CFrame.new(size / 2)
	local outline = Instance.new("SelectionBox")
	outline.Color3 = Color3.fromHex("#F2F2EC")
	outline.Transparency = 0.5
	outline.LineThickness = 0.04
	outline.Adornee = limits
	outline.Parent = limits
	limits.Parent = workspace
	return limits
end

local function getShapes(current: Session): { BuildRules.Shape }
	local shapes = {}
	for _, shape in current.shapes do
		table.insert(shapes, shape)
	end
	return shapes
end

-- The line from the camera through whatever the player is pointing with.
local function getAimRay(): Ray
	local camera = workspace.CurrentCamera
	local input = UserInputService.PreferredInput
	if input == Enum.PreferredInput.Touch and touchRay then
		return touchRay
	elseif input == Enum.PreferredInput.KeyboardAndMouse then
		local mouse = UserInputService:GetMouseLocation()
		return camera:ViewportPointToRay(mouse.X, mouse.Y)
	end
	local middle = camera.ViewportSize / 2
	return camera:ViewportPointToRay(middle.X, middle.Y)
end

-- Works out where the held part goes, or nil when aiming at nothing.
local function aim(current: Session, def: Config.RaftPartDef): CFrame?
	local ray = getAimRay()
	local start = current.origin:PointToObjectSpace(ray.Origin) :: any
	local direction = current.origin:VectorToObjectSpace(ray.Direction) :: any
	local center = BuildRules.aim(getShapes(current), RaftPart.shape(def, rotation), start, direction)
	return if center then rotation + (center :: any) else nil
end

local function describe(def: Config.RaftPartDef): string
	return `{def.name}: {Floatability.rate(Floatability.ofPart(def))} float, {def.health} health`
end

local function updatePreview(current: Session, held: Preview)
	local def = RaftPart.getDef(held.id) :: Config.RaftPartDef
	local spot = aim(current, def)
	offset = nil
	if not spot then
		held.part.Parent = nil
		BuildGui.setMessage(describe(def))
		return
	end

	local shape = RaftPart.shape(def, spot)
	local shapes = getShapes(current)
	local problem = BuildRules.problem(shape, shapes) or MoneyRules.problem(def.price, getMoney(current))
	local color = GOOD
	if problem then
		color = BAD
		BuildGui.setMessage(problem, BAD)
	else
		offset = spot
		local attached = #shapes == 0
		for _, other in shapes do
			attached = attached or BuildRules.touches(shape, other)
		end
		if attached then
			BuildGui.setMessage(describe(def))
		else
			color = LOOSE
			BuildGui.setMessage("Not touching your raft, so it won't be attached", LOOSE)
		end
	end
	held.outline.Color3 = color
	held.outline.SurfaceColor3 = color
	held.part:PivotTo(current.origin * spot)
	held.part.Parent = workspace
end

local function updateRemoving(current: Session)
	local ray = getAimRay()
	local hit = workspace:Raycast(ray.Origin, ray.Direction * REACH, raycastParams)
	-- The walls of hollow parts are inside the part itself.
	local part = if hit and hit.Instance.Name == "Wall" then hit.Instance.Parent else hit and hit.Instance
	hovered = if part and current.shapes[part] then part else nil
	removeOutline.Adornee = if hovered then hovered:FindFirstChild("Mesh") :: any else nil
	BuildGui.setMessage(if hovered then `Remove {hovered.Name}` else "Point at a part to remove it")
end

-- Turns the held part while the player holds Turn or Tip. Tip leans it away from
-- the camera.
local function updateRotation(current: Session, dt: number)
	local angle = TURN_SPEED * dt
	if actions.turn:GetState() then
		rotation = (CFrame.Angles(0, angle, 0) * rotation):Orthonormalize()
	end
	if actions.tip:GetState() then
		local right = current.origin:VectorToObjectSpace(workspace.CurrentCamera.CFrame.RightVector)
		rotation = (CFrame.fromAxisAngle(right, -angle) * rotation):Orthonormalize()
	end
end

local function update(dt: number)
	local current = session
	if not current then
		return
	end
	if shopping then
		BuildGui.setMessage(WeaponShop.describe())
	elseif removing then
		updateRemoving(current)
	elseif preview then
		updateRotation(current, dt)
		updatePreview(current, preview)
	else
		BuildGui.setMessage(if next(current.shapes) then "Pick a part to add" else "Pick a part to start your raft")
	end
	if os.clock() < errorUntil then
		BuildGui.setMessage(errorText, BAD)
	end
end

-- Puts a part in the player's hand, the right way up, or empties it.
local function setPreview(id: string?)
	if preview then
		preview.part:Destroy()
		preview = nil
	end
	offset = nil
	rotation = CFrame.identity
	if id then
		local part = RaftPart.create(id)
		part.Name = "BuildPreview"
		local mesh = part:FindFirstChild("Mesh") :: MeshPart
		mesh.Transparency = 0.35
		mesh.CastShadow = false
		part.Anchored = true
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		for _, child in part:GetChildren() do
			if child:IsA("BasePart") then
				child.CanCollide = false
				child.CanQuery = false
				child.CanTouch = false
			end
		end
		local outline = Instance.new("SelectionBox")
		outline.LineThickness = 0.06
		outline.SurfaceTransparency = 0.75
		outline.Adornee = mesh -- the mesh covers all of a hollow part
		outline.Parent = part
		preview = { id = id, part = part, outline = outline }
	end
	BuildGui.setSelected(id)
	BuildGui.setPlaceButton(removing or id ~= nil)
end

local function setRemoving(on: boolean)
	removing = on
	hovered = nil
	removeOutline.Adornee = nil
	BuildGui.setRemoving(on)
	if on then
		setPreview(nil)
	end
	BuildGui.setPlaceButton(on or preview ~= nil)
end

-- Picking the part already in hand puts it away.
local function pick(id: string)
	if not session then
		return
	end
	local again = preview ~= nil and preview.id == id
	setRemoving(false)
	setPreview(if again then nil else id)
end

local function cycle(by: number)
	if shopping then
		WeaponShop.cycle(by)
	else
		pick(BuildGui.cycle(Config.RaftParts, if preview then preview.id else nil, by))
	end
end

local function openTab(tab: BuildGui.Tab)
	shopping = tab == "Weapons"
	if shopping then
		setRemoving(false)
		setPreview(nil)
		WeaponShop.look(nil)
	end
	BuildGui.setTab(tab)
end

local function confirm()
	if removing then
		if hovered then
			remotes.RemovePart:FireServer(hovered)
		end
	elseif preview and offset then
		local problem = remotes.PlacePart:InvokeServer(preview.id, offset)
		if problem then
			showError(problem)
		end
	end
end

local function stopBuilding()
	local current = session
	if not current then
		return
	end
	session = nil
	for _, connection in current.connections do
		connection:Disconnect()
	end
	current.limits:Destroy()
	setRemoving(false)
	setPreview(nil)
	touchRay = nil
	errorUntil = 0
	BuildInput.setEnabled(false)
	BuildCamera.stop()
	BuildGui.setVisible(false)
end

local function startBuilding(raft: Model)
	stopBuilding()
	local origin = raft:GetAttribute("Origin") :: CFrame
	local current: Session = {
		raft = raft,
		origin = origin,
		shapes = {},
		limits = showLimits(origin),
		connections = {},
	}
	session = current
	raycastParams.FilterDescendantsInstances = { raft }

	local function showCount()
		local shapes = getShapes(current)
		BuildGui.setCount(#shapes, BuildRules.countPieces(shapes))
	end
	local function add(part: Instance)
		local def = RaftPart.getDef(part:GetAttribute("PartId") :: string)
		local at = part:GetAttribute("Offset") :: CFrame?
		if def and at then
			current.shapes[part] = RaftPart.shape(def, at)
			showCount()
		end
	end
	table.insert(current.connections, raft.ChildAdded:Connect(add))
	table.insert(current.connections, raft.ChildRemoved:Connect(function(part)
		current.shapes[part] = nil
		showCount()
	end))
	table.insert(current.connections, raft:GetAttributeChangedSignal("Finished"):Connect(stopBuilding))
	for _, part in raft:GetChildren() do
		add(part)
	end

	local function showMoney()
		local money, spent = getMoney(current)
		BuildGui.setMoney(money, spent, raft)
	end
	table.insert(current.connections, raft.AttributeChanged:Connect(showMoney))
	table.insert(current.connections, player:GetAttributeChangedSignal("Money"):Connect(showMoney))
	if player:GetAttribute("MoneyUnsaved") and not warned then
		warned = true
		showError("Your money couldn't be loaded, so this visit won't be saved", WARNING_SECONDS)
	end

	showCount()
	showMoney()
	openTab("Raft")
	BuildInput.setEnabled(true)
	BuildCamera.start(origin)
	BuildGui.setVisible(true)
end

function BuildController.start()
	removeOutline.Parent = workspace
	BuildGui.setVisible(false)
	BuildGui.createCards(pick)
	WeaponShop.start(showError)

	BuildGui.followDevice({
		[BuildGui.buttons.turn] = actions.turn,
		[BuildGui.buttons.tip] = actions.tip,
		[BuildGui.buttons.remove] = actions.remove,
		[BuildGui.tabs] = actions.switchTab,
	})
	actions.place.Pressed:Connect(function()
		local input = UserInputService.PreferredInput
		if input == Enum.PreferredInput.KeyboardAndMouse and BuildGui.isOver(UserInputService:GetMouseLocation()) then
			return
		elseif input == Enum.PreferredInput.Gamepad and GuiService.SelectedObject then
			return -- the button press is for the menu
		end
		if not shopping then
			confirm()
		elseif input == Enum.PreferredInput.Gamepad then
			WeaponShop.toggleLooking()
		end
	end)
	actions.remove.Pressed:Connect(function()
		if not shopping then
			setRemoving(not removing)
		end
	end)
	actions.putAway.Pressed:Connect(function()
		setRemoving(false)
		setPreview(nil)
	end)
	actions.nextPart.Pressed:Connect(function()
		cycle(1)
	end)
	actions.previousPart.Pressed:Connect(function()
		cycle(-1)
	end)
	actions.switchTab.Pressed:Connect(function()
		openTab(if shopping then "Raft" else "Weapons")
	end)
	for _, tab in { "Raft", "Weapons" } :: { BuildGui.Tab } do
		(BuildGui.tabs :: any)[tab].Activated:Connect(function()
			openTab(tab)
		end)
	end
	BuildGui.finishButton.Activated:Connect(function()
		remotes.FinishRaft:FireServer()
	end)

	-- Keep the ray rather than the screen point, so the part stays put while the
	-- player drags to look around it.
	UserInputService.TouchTapInWorld:Connect(function(position, processedByUI)
		if not processedByUI then
			-- Unlike other touch positions, this one includes the top bar.
			touchRay = workspace.CurrentCamera:ViewportPointToRay(position.X, position.Y)
		end
	end)

	local function check(raft: Instance)
		if raft:IsA("Model") and raft:GetAttribute("OwnerId") == player.UserId and not raft:GetAttribute("Finished") then
			startBuilding(raft)
		end
	end
	rafts.ChildAdded:Connect(check)
	rafts.ChildRemoved:Connect(function(raft)
		if session and session.raft == raft then
			stopBuilding()
		end
	end)
	for _, raft in rafts:GetChildren() do
		check(raft)
	end

	-- After BuildCamera moves the camera, or the preview would trail behind the pointer.
	RunService:BindToRenderStep("BuildPreview", Enum.RenderPriority.Camera.Value + 2, update)
end

return BuildController

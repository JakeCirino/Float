--!strict
-- While the player builds, keeps the camera on their build area and their
-- character still. Roblox's own camera scripts do the moving, so turning and
-- zooming work as usual on every device.

local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterPlayer = game:GetService("StarterPlayer")

local BuildGui = require(script.Parent.BuildGui)
local Config = require(ReplicatedStorage.Shared.Config)

local FOCUS_HEIGHT = 1 -- studs above the floor
local MIN_CAMERA_HEIGHT = 1 -- studs above the floor
local PITCH = math.rad(-30)
local START_DISTANCE = 38 -- studs from the focus
local MIN_DISTANCE = 8
local WALKING_DISTANCE = 12.5 -- where Roblox puts the camera when a player joins
local WALL_FADE = 0.8 -- how see-through walls in front of the camera get
local WALL_NEAR = 8 -- studs from the focus toward the camera before a wall is in front

local player = Players.LocalPlayer

type View = {
	focus: Part,
	connections: { RBXScriptConnection },
}
local view: View? = nil

local BuildCamera = {}

-- There is no way to set the zoom directly, but the camera scripts keep it
-- between the player's limits, so closing the limits for a moment moves it.
local function zoomTo(distance: number, minAfter: number)
	local current = view
	player.CameraMaxZoomDistance = distance
	player.CameraMinZoomDistance = distance
	RunService.PreRender:Wait() -- the camera scripts have run by then; task.wait can be too early
	if view == current then
		player.CameraMinZoomDistance = minAfter
		player.CameraMaxZoomDistance = StarterPlayer.CameraMaxZoomDistance
	end
end

-- How far back the whole width of the build area fits on screen, which on an
-- upright phone is further than usual.
local function getStartDistance(camera: Camera): number
	local halfWidth = Config.Build.MaxRaftSize[1] / 2
	local screen = camera.ViewportSize
	local slope = math.tan(math.rad(camera.FieldOfView / 2)) * screen.X / screen.Y
	return math.max(START_DISTANCE, halfWidth + halfWidth / slope)
end

local function lookAtArea(current: View)
	local camera = workspace.CurrentCamera
	local distance = getStartDistance(camera)
	camera.CameraSubject = current.focus

	-- On touch screens the camera scripts turn to face the build area from wherever
	-- they last were, such as the lobby. Taking over for a frame makes them forget.
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = current.focus.CFrame * CFrame.Angles(PITCH, 0, 0) * CFrame.new(0, 0, distance)
	RunService.PreRender:Wait()
	if view ~= current then
		return
	end
	camera.CameraType = Enum.CameraType.Custom

	zoomTo(distance, MIN_DISTANCE)
	if view == current then
		-- The camera scripts keep the direction and work out the position.
		camera.CFrame = current.focus.CFrame * CFrame.Angles(PITCH, 0, 0)
	end
end

-- Centers the build area in the space above the panel, not on the whole screen.
-- The camera scripts work out the position again every frame, so this doesn't
-- add up.
local function clearPanel()
	local current = view
	if not current then
		return
	end
	local camera = workspace.CurrentCamera
	local cframe = camera.CFrame
	local focus = current.focus.Position
	local distance = (cframe.Position - focus).Magnitude
	local covered = BuildGui.getCoveredHeight() / camera.ViewportSize.Y
	local drop = distance * math.tan(math.rad(camera.FieldOfView / 2)) * covered

	-- Looking from low down, stop before the camera goes through the floor.
	local room = cframe.Position.Y - (focus.Y - FOCUS_HEIGHT) - MIN_CAMERA_HEIGHT
	drop = math.min(drop, math.max(room, 0) / math.max(cframe.UpVector.Y, 0.01))
	camera.CFrame = cframe * CFrame.new(0, -drop, 0)
end

-- Fades the arena walls on the camera's side of the build area. The camera would
-- otherwise jump inside the room, as it does with anything solid in the way.
local function fadeWalls()
	local current = view
	if not current then
		return
	end
	local look = workspace.CurrentCamera.CFrame.LookVector
	local back = -Vector3.new(look.X, 0, look.Z)
	back = if back.Magnitude > 0.01 then back.Unit else Vector3.zero
	for _, wall in CollectionService:GetTagged("ArenaWall") do
		local inFront = (wall.Position - current.focus.Position):Dot(back) > WALL_NEAR
		wall.LocalTransparencyModifier = if inFront then WALL_FADE else 0
	end
end

-- Holds the character still while building, and frees it otherwise. This works on
-- the character rather than the controls so that it covers every device, and
-- clicking to move.
local function updateMovement(character: Model)
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	local canMove = view == nil
	humanoid.WalkSpeed = if canMove then StarterPlayer.CharacterWalkSpeed else 0
	humanoid.JumpHeight = if canMove then StarterPlayer.CharacterJumpHeight else 0
	humanoid.AutoRotate = canMove -- or they would still turn on the spot
end

-- `origin` is the corner of the build area.
function BuildCamera.start(origin: CFrame)
	BuildCamera.stop()

	local size = Config.Build.MaxRaftSize
	local focus = Instance.new("Part")
	focus.Name = "BuildFocus"
	focus.Anchored = true
	focus.CanCollide = false
	focus.CanQuery = false
	focus.CanTouch = false
	focus.Transparency = 1
	focus.Size = Vector3.one
	focus.CFrame = origin * CFrame.new(size[1] / 2, FOCUS_HEIGHT, size[3] / 2)
	focus.Parent = workspace

	local camera = workspace.CurrentCamera
	local current: View = {
		focus = focus,
		connections = {
			-- Roblox points the camera at the character whenever it spawns, and
			-- resets its angle too.
			camera:GetPropertyChangedSignal("CameraSubject"):Connect(function()
				if view and camera.CameraSubject ~= view.focus then
					lookAtArea(view)
				end
			end),
			player.CharacterAdded:Connect(function(character)
				updateMovement(character)
				if view then
					lookAtArea(view)
				end
			end),
		},
	}
	view = current

	if player.Character then
		task.spawn(updateMovement, player.Character)
	end
	RunService:BindToRenderStep("BuildCamera", Enum.RenderPriority.Camera.Value + 1, clearPanel)
	RunService:BindToRenderStep("BuildWalls", Enum.RenderPriority.Camera.Value - 1, fadeWalls)
	GuiService.TouchControlsEnabled = false -- hides the thumbstick and jump button
	task.spawn(lookAtArea, current)
end

-- Moves the camera back to where it is when a player joins, unless they are building.
function BuildCamera.resetZoom()
	if not view then
		task.spawn(zoomTo, WALKING_DISTANCE, StarterPlayer.CameraMinZoomDistance)
	end
end

function BuildCamera.stop()
	local current = view
	if not current then
		return
	end
	view = nil
	RunService:UnbindFromRenderStep("BuildCamera")
	RunService:UnbindFromRenderStep("BuildWalls")
	for _, wall in CollectionService:GetTagged("ArenaWall") do
		wall.LocalTransparencyModifier = 0
	end
	for _, connection in current.connections do
		connection:Disconnect()
	end
	workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	GuiService.TouchControlsEnabled = true

	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if character and humanoid then
		updateMovement(character)
		workspace.CurrentCamera.CameraSubject = humanoid
	end
	current.focus:Destroy()
	BuildCamera.resetZoom()
end

return BuildCamera

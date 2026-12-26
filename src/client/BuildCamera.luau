--!strict
-- While the player builds, keeps the camera on their build area and their
-- character still. Roblox's own camera scripts do the moving, so turning and
-- zooming work as usual on every device.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterPlayer = game:GetService("StarterPlayer")

local Config = require(ReplicatedStorage.Shared.Config)

local FOCUS_HEIGHT = 1 -- studs above the floor; low, so the raft shows above the panel
local PITCH = math.rad(-30)
local START_DISTANCE = 38 -- studs from the focus
local MIN_DISTANCE = 8
local WALKING_DISTANCE = 12.5 -- where Roblox puts the camera when a player joins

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
	camera.CameraSubject = current.focus
	zoomTo(getStartDistance(camera), MIN_DISTANCE)
	if view == current then
		-- The camera scripts keep the direction and work out the position.
		camera.CFrame = current.focus.CFrame * CFrame.Angles(PITCH, 0, 0)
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
	GuiService.TouchControlsEnabled = false -- hides the thumbstick and jump button
	task.spawn(lookAtArea, current)
end

function BuildCamera.stop()
	local current = view
	if not current then
		return
	end
	view = nil
	for _, connection in current.connections do
		connection:Disconnect()
	end
	GuiService.TouchControlsEnabled = true

	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if character and humanoid then
		updateMovement(character)
		workspace.CurrentCamera.CameraSubject = humanoid
	end
	current.focus:Destroy()
	task.spawn(zoomTo, WALKING_DISTANCE, StarterPlayer.CameraMinZoomDistance)
end

return BuildCamera

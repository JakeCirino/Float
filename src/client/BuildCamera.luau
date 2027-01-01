--!strict
-- While the player builds, keeps the camera on their build area, inside whatever walls the
-- arena has around it, and their character still. Roblox's own camera scripts do the
-- moving, so turning and zooming work as usual on every device.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterPlayer = game:GetService("StarterPlayer")

local Arena = require(ReplicatedStorage.Shared.Arena)
local BuildGui = require(script.Parent.BuildGui)
local Config = require(ReplicatedStorage.Shared.Config)

local FOCUS_HEIGHT = 1 -- studs above the floor
local MIN_CAMERA_HEIGHT = 1 -- studs above the floor
local START_DISTANCE = 26 -- studs from the focus
local MIN_DISTANCE = 8
local WALKING_DISTANCE = 12.5 -- where Roblox puts the camera when a player joins
local WALKING_PITCH = math.rad(-10) -- how far down players look once they stop building
local MIN_START_PITCH = math.rad(50) -- for arenas where walls don't make it steeper
local MAX_START_PITCH = math.rad(78) -- the camera scripts allow 80, and turn sideways if it starts beyond that
local WALL_GAP = 3 -- studs the camera keeps from walls
local WALL_CHECK_HEIGHT = 4 -- studs above the focus to look for walls; lower ones don't block the view
local WALL_CHECK_DISTANCE = 100 -- studs from the focus to look for them

local player = Players.LocalPlayer

type View = {
	focus: Part,
	connections: { RBXScriptConnection },
}
local view: View? = nil

local wallParams = RaycastParams.new()
wallParams.FilterType = Enum.RaycastFilterType.Include
wallParams.FilterDescendantsInstances = { Arena.get() }
wallParams.RespectCanCollide = true

local BuildCamera = {}

-- There is no way to set the zoom directly, but the camera scripts keep it
-- between the player's limits, so closing the limits for a moment moves it.
local function zoomTo(distance: number, minAfter: number, maxAfter: number)
	local current = view
	player.CameraMaxZoomDistance = distance
	player.CameraMinZoomDistance = distance
	RunService.PreRender:Wait() -- the camera scripts have run by then; task.wait can be too early
	if view == current then
		player.CameraMinZoomDistance = minAfter
		player.CameraMaxZoomDistance = maxAfter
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

-- How far placeCamera() lowers the camera for each stud it is from the focus.
local function getPanelDrop(camera: Camera): number
	return math.tan(math.rad(camera.FieldOfView / 2)) * BuildGui.getCoveredHeight() / camera.ViewportSize.Y
end

-- How far the camera can go sideways from the focus before it is too close to a wall.
-- Arenas come in every shape and size, so this looks for walls instead of knowing them.
local function getReach(focus: Vector3, sideways: Vector3): number
	if sideways.Magnitude < 0.01 then
		return math.huge -- straight above
	end
	local start = focus + Vector3.yAxis * WALL_CHECK_HEIGHT
	local hit = workspace:Spherecast(start, WALL_GAP, sideways.Unit * WALL_CHECK_DISTANCE, wallParams)
	return if hit then hit.Distance else math.huge
end

-- The lowest angle to look down from that far away without leaving the room.
local function getStartPitch(camera: Camera, focus: CFrame, distance: number): number
	local drop = getPanelDrop(camera)
	local reach = getReach(focus.Position, -focus.LookVector) / (distance * math.sqrt(1 + drop * drop))
	return -math.clamp(math.atan(drop) + math.acos(math.min(reach, 1)), MIN_START_PITCH, MAX_START_PITCH)
end

local function lookAtArea(current: View)
	local camera = workspace.CurrentCamera
	local distance = getStartDistance(camera)
	local facing = current.focus.CFrame * CFrame.Angles(getStartPitch(camera, current.focus.CFrame, distance), 0, 0)
	camera.CameraSubject = current.focus

	-- On touch screens the camera scripts turn to face the build area from wherever
	-- they last were, such as the lobby. Taking over for a frame makes them forget.
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = facing * CFrame.new(0, 0, distance)
	RunService.PreRender:Wait()
	if view ~= current then
		return
	end
	camera.CameraType = Enum.CameraType.Custom

	-- Zooming out further would only show the rest of the arena.
	zoomTo(distance, MIN_DISTANCE, distance)
	if view == current then
		-- The camera scripts keep the direction and work out the position.
		camera.CFrame = facing
	end
end

-- Centers the build area in the space above the panel, not on the whole screen, and
-- moves the camera closer where it would leave the room, so the walls never block the
-- view. The camera scripts work out the position again every frame, so this doesn't add up.
local function placeCamera()
	local current = view
	if not current then
		return
	end
	local camera = workspace.CurrentCamera
	local cframe = camera.CFrame
	local focus = current.focus.Position
	local offset = cframe.Position - focus
	local drop = offset.Magnitude * getPanelDrop(camera)
	offset -= cframe.UpVector * drop

	local sideways = offset * Vector3.new(1, 0, 1)
	local scale = math.min(1, getReach(focus, sideways) / math.max(sideways.Magnitude, 0.01))
	offset *= scale

	-- Looking from low down, stop before the camera goes through the floor.
	local missing = MIN_CAMERA_HEIGHT - FOCUS_HEIGHT - offset.Y
	local raise = math.clamp(missing / math.max(cframe.UpVector.Y, 0.01), 0, drop * scale)
	camera.CFrame = cframe.Rotation + focus + offset + cframe.UpVector * raise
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
	RunService:BindToRenderStep("BuildCamera", Enum.RenderPriority.Camera.Value + 1, placeCamera)
	GuiService.TouchControlsEnabled = false -- hides the thumbstick and jump button
	task.spawn(lookAtArea, current)
end

-- Moves the camera back to where it is when a player joins, unless they are building.
function BuildCamera.resetZoom()
	if not view then
		task.spawn(zoomTo, WALKING_DISTANCE, StarterPlayer.CameraMinZoomDistance, StarterPlayer.CameraMaxZoomDistance)
	end
end

function BuildCamera.stop()
	local current = view
	if not current then
		return
	end
	view = nil
	RunService:UnbindFromRenderStep("BuildCamera")
	for _, connection in current.connections do
		connection:Disconnect()
	end
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Custom
	GuiService.TouchControlsEnabled = true

	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if character and humanoid then
		updateMovement(character)
		camera.CameraSubject = humanoid
	end
	-- Look ahead, or they would start the flood looking at their feet.
	local _, yaw = camera.CFrame:ToOrientation()
	camera.CFrame = CFrame.new(camera.CFrame.Position) * CFrame.fromOrientation(WALKING_PITCH, yaw, 0)
	current.focus:Destroy()
	BuildCamera.resetZoom()
end

return BuildCamera

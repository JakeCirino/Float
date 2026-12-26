--!strict
-- Puts the player in first person, with a pair of arms in view, while they are in
-- the flood.
--
-- The arms are ReplicatedStorage.Viewmodel in the place, wearing the player's own
-- skin color and shirt. Only this player sees them, and they touch nothing. They
-- are carried by the camera, so springs give them weight instead of the physics
-- engine: see Viewmodel in Config.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local BuildCamera = require(script.Parent.BuildCamera)
local Config = require(ReplicatedStorage.Shared.Config)

local settings = Config.Viewmodel
local MAX_TURN_LAG = math.rad(settings.MaxTurnLag)
local MAX_STEP = 1 / 30 -- seconds; the springs would blow up over a longer frame
local BOB_FADE = 8 -- how fast the walking motion starts and stops, per second
local FIRST_PERSON_ZOOM = 1 -- studs from the camera to the head, at most
local WIDE_SCREEN = 4 / 3 -- on narrower screens than this the arms move inward to fit

local player = Players.LocalPlayer

type Spring = { offset: Vector3, velocity: Vector3 }
type View = {
	model: Model,
	arms: { [BasePart]: CFrame }, -- where each one rests, from the camera
	turn: Spring, -- radians the arms are behind the camera: X is pitch, Y is yaw
	move: Spring, -- studs the arms are out of place
	lastLook: CFrame,
	lastVelocity: Vector3,
	stride: number, -- radians; half a turn is one step
	walking: number, -- 0 standing still, 1 at full speed
	connections: { RBXScriptConnection },
}
local view: View? = nil

local Viewmodel = {}

local function stepSpring(spring: Spring, limit: number, dt: number)
	local force = -spring.offset * settings.Stiffness - spring.velocity * settings.Damping
	spring.velocity += force * dt
	spring.offset += spring.velocity * dt
	if spring.offset.Magnitude > limit then
		spring.offset = spring.offset.Unit * limit
	end
end

-- Moves the arms to the camera, trailing behind by however far the springs let them.
local function update(dt: number)
	local current = view
	if not current then
		return
	end
	local camera = workspace.CurrentCamera
	local look = camera.CFrame
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = humanoid and humanoid.RootPart
	local zoom = (look.Position - camera.Focus.Position).Magnitude
	if not humanoid or not root or humanoid.Health <= 0 or zoom > FIRST_PERSON_ZOOM then
		current.model.Parent = nil
		return
	end
	dt = math.min(dt, MAX_STEP)

	-- Turning and speeding up leave the arms behind, and the springs bring them back.
	local pitch, yaw = current.lastLook:ToObjectSpace(look):ToOrientation()
	current.turn.offset -= Vector3.new(pitch, yaw, 0) * settings.TurnLag
	stepSpring(current.turn, MAX_TURN_LAG, dt)
	local velocity = root.AssemblyLinearVelocity
	local change = look:VectorToObjectSpace(velocity - current.lastVelocity)
	current.move.velocity -= change * settings.MoveLag * math.sqrt(settings.Stiffness)
	stepSpring(current.move, settings.MaxMoveLag, dt)
	current.lastLook, current.lastVelocity = look, velocity

	-- Goes by how the player is moving, not by velocity, or a drifting raft would
	-- make them walk on the spot.
	local onGround = humanoid.FloorMaterial ~= Enum.Material.Air
	local speed = if onGround then humanoid.MoveDirection.Magnitude * humanoid.WalkSpeed else 0
	current.stride = (current.stride + speed * dt / settings.StepLength * math.pi) % (2 * math.pi)
	local walking = if speed > 0 then 1 else 0
	current.walking += (walking - current.walking) * math.min(BOB_FADE * dt, 1)
	local sway = settings.StepSway * current.walking
	local bob = Vector3.new(math.sin(current.stride), -math.abs(math.sin(current.stride)), 0) * sway

	local lag = current.turn.offset
	local carried = look * CFrame.Angles(lag.X, lag.Y, 0) * CFrame.new(current.move.offset + bob)
	local fit = math.min(camera.ViewportSize.X / camera.ViewportSize.Y / WIDE_SCREEN, 1)
	for arm, rest in current.arms do
		arm.CFrame = carried * CFrame.new(rest.X * (fit - 1), 0, 0) * rest
	end
	current.model.Parent = camera
end

-- Gives the arms the character's skin and shirt, now and as they load.
local function dress(current: View, character: Model)
	local function wear(item: Instance)
		if item:IsA("Shirt") or item:IsA("BodyColors") then
			local old = current.model:FindFirstChildOfClass(item.ClassName)
			if old then
				old:Destroy()
			end
			item:Clone().Parent = current.model
		end
	end
	table.insert(current.connections, character.ChildAdded:Connect(wear))
	for _, item in character:GetChildren() do
		wear(item)
	end
end

local function hide()
	local current = view
	if not current then
		return
	end
	view = nil
	RunService:UnbindFromRenderStep("Viewmodel")
	for _, connection in current.connections do
		connection:Disconnect()
	end
	current.model:Destroy()
	player.CameraMode = Enum.CameraMode.Classic
	BuildCamera.resetZoom() -- or the camera would stay zoomed in
end

local function show()
	hide()
	local model = ReplicatedStorage:WaitForChild("Viewmodel"):Clone() :: any
	local eye = model.Eye :: BasePart
	local arms = {}
	for _, arm in model:GetChildren() do
		if arm:IsA("BasePart") and arm ~= eye then
			arms[arm] = eye.CFrame:ToObjectSpace(arm.CFrame)
		end
	end
	eye:Destroy()
	-- It is only there for the arms to show a shirt.
	model.Humanoid.EvaluateStateMachine = false

	local current: View = {
		model = model,
		arms = arms,
		turn = { offset = Vector3.zero, velocity = Vector3.zero },
		move = { offset = Vector3.zero, velocity = Vector3.zero },
		lastLook = workspace.CurrentCamera.CFrame,
		lastVelocity = Vector3.zero,
		stride = 0,
		walking = 0,
		connections = {},
	}
	view = current
	table.insert(current.connections, player.CharacterAdded:Connect(function(character)
		dress(current, character)
	end))
	if player.Character then
		dress(current, player.Character)
	end
	player.CameraMode = Enum.CameraMode.LockFirstPerson
	-- After anything else that moves the camera, or the arms would shake.
	RunService:BindToRenderStep("Viewmodel", Enum.RenderPriority.Camera.Value + 10, update)
end

function Viewmodel.start()
	local function check()
		if player:GetAttribute("InRound") then
			show()
		else
			hide()
		end
	end
	player:GetAttributeChangedSignal("InRound"):Connect(check)
	check()
end

return Viewmodel

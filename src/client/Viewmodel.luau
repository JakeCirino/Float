--!strict
-- Puts the player in first person, with a pair of arms in view, while they are in
-- the flood. When they hold a gun, the arms hold it too.
--
-- The arms are ReplicatedStorage.Viewmodel in the place, wearing the player's own
-- skin color and shirt. Only this player sees them, and they touch nothing. They
-- are carried by the camera, so springs give them weight instead of the physics
-- engine: see Viewmodel in Config.
--
-- Guns are copied from ReplicatedStorage.Guns, where they sit as they should be held:
-- move them there, relative to the Eye. The right hand goes to the Handle and the left
-- hand to its LeftHand attachment.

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
local KICK_TURN = 0.4 -- radians the gun tips up for each stud it kicks back

local player = Players.LocalPlayer

type Spring = { offset: Vector3, velocity: Vector3 }
type View = {
	model: Model,
	eye: CFrame, -- where the camera goes in the place
	arms: { [BasePart]: CFrame }, -- where each empty arm rests, from the camera
	rests: { [BasePart]: CFrame }, -- where everything rests right now
	tool: Tool?, -- what the player is holding
	handle: BasePart?, -- of the gun in view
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

-- Points an arm from its shoulder to a spot the hand should be on, stretching it if
-- it is too short. The shoulders are out of view, so it doesn't show.
local function reach(arm: BasePart, rest: CFrame, hand: Vector3): (Vector3, CFrame)
	local shoulder = rest * Vector3.new(0, arm.Size.Y / 2, 0)
	local up = (shoulder - hand).Unit
	local length = (shoulder - hand).Magnitude
	local right = (rest.XVector - up * rest.XVector:Dot(up)).Unit
	return Vector3.new(arm.Size.X, length, arm.Size.Z), CFrame.fromMatrix((shoulder + hand) / 2, right, up)
end

-- Puts a gun in the arms, or takes it away.
local function hold(current: View, tool: Tool?)
	for part in current.rests do
		if not current.arms[part] then
			part:Destroy()
		end
	end
	local template = ReplicatedStorage.Viewmodel
	for arm in current.arms do
		arm.Size = template[arm.Name].Size
	end
	current.tool = tool
	current.handle = nil
	current.rests = table.clone(current.arms)

	local gun = tool and ReplicatedStorage.Guns:FindFirstChild(tool.Name)
	if not tool or not gun then
		return
	end
	for _, part in tool:GetDescendants() do
		if part:IsA("BasePart") then
			part.LocalTransparencyModifier = 1 -- this is the one other players see
		end
	end
	for _, original in gun:GetChildren() do
		if original:IsA("BasePart") then
			local part = original:Clone()
			local weld = part:FindFirstChildOfClass("WeldConstraint")
			if weld then
				weld:Destroy() -- it would still hold on to the original
			end
			part.Anchored = true
			part.Parent = current.model
			current.rests[part] = current.eye:ToObjectSpace(original.CFrame)
			if part.Name == "Handle" then
				current.handle = part
			end
		end
	end
	local rest = current.rests[current.handle :: BasePart]
	local hands = { ["Right Arm"] = rest.Position, ["Left Arm"] = rest * gun.Handle.LeftHand.Position }
	for arm, armRest in current.arms do
		arm.Size, current.rests[arm] = reach(arm, armRest, hands[arm.Name])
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
	local tool = (character :: Model):FindFirstChildOfClass("Tool")
	if tool ~= current.tool then
		hold(current, tool)
	end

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
	-- Hands on a gun move in with it, or they would let go.
	local gunX = if current.handle then current.rests[current.handle].X else nil
	for part, rest in current.rests do
		part.CFrame = carried * CFrame.new((gunX or rest.X) * (fit - 1), 0, 0) * rest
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
	local eyeFrame = eye.CFrame
	eye:Destroy()
	-- It is only there for the arms to show a shirt.
	model.Humanoid.EvaluateStateMachine = false

	local current: View = {
		model = model,
		eye = eyeFrame,
		arms = arms,
		rests = table.clone(arms),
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

-- The handle of the gun in view, or nil if there is none.
function Viewmodel.getHandle(): BasePart?
	return if view and view.model.Parent then view.handle else nil
end

-- Knocks the arms back and up, as studs per second. The springs bring them back.
function Viewmodel.kick(speed: number)
	if view then
		view.move.velocity += Vector3.zAxis * speed
		view.turn.velocity += Vector3.xAxis * (speed * KICK_TURN)
	end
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

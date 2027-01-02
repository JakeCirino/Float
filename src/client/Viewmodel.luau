--!strict
-- Puts the player in first person, with their character's arms in view, while they are in
-- the flood. When they hold a gun, the arms hold it too.
--
-- Empty arms are ReplicatedStorage.Viewmodel in the place. Every gun has a rig of its own
-- in ReplicatedStorage.GunRigs, with the gun and both arms in it, so that one animation
-- can move all of them. The arms in both are plain stand-ins: CharacterArms puts the
-- character's own on them. Only this player sees them, and they touch nothing. They are
-- carried by the camera, so springs give them weight instead of the physics engine: see
-- Viewmodel in Config.
--
-- A rig's Root is where the camera goes, and its joints do the rest. GunController says
-- which moment of which clip to show. Clips are Animations in the rig's Clips folder, with
-- their Length and markers as attributes. Markers that make a sound have an AudioPlayer in
-- its Sounds folder. One that repeats goes on for as long as certain clips do, such as the
-- whir of a motor. All of it is made by assets/guns/animations.

local ContentProvider = game:GetService("ContentProvider")
local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local BuildCamera = require(script.Parent.BuildCamera)
local CharacterArms = require(script.Parent.CharacterArms)
local Config = require(ReplicatedStorage.Shared.Config)

local settings = Config.Viewmodel
local MAX_TURN_LAG = math.rad(settings.MaxTurnLag)
local MAX_STEP = 1 / 30 -- seconds; the springs would blow up over a longer frame
local BOB_FADE = 8 -- how fast the walking motion starts and stops, per second
local FIRST_PERSON_ZOOM = 1 -- studs from the camera to the head, at most
local WIDE_SCREEN = 4 / 3 -- on narrower screens than this the arms move inward to fit
local KICK_TURN = 0.4 -- radians the gun tips up for each stud it kicks back
local HIDDEN = Vector3.new(0, -50, 0) -- where guns wait, from the camera, until they are posed
local SCOPED = Vector3.new(0, -3, 0) -- and while the player looks through their scope: just out of
-- view, so that the flash is too, and tracers come from under the scope
local MOTOR_FADE = 0.15 -- seconds a motor takes to go quiet once it is off, or it would sound cut off

local player = Players.LocalPlayer

type Spring = { offset: Vector3, velocity: Vector3 }
type Rig = {
	model: Model,
	root: BasePart,
	handle: BasePart,
	clips: Instance,
	sounds: Instance,
	joints: { Motor6D },
	side: number, -- studs the gun is held to the right of the camera
	tracks: { [string]: AnimationTrack },
	playing: AnimationTrack?,
	over: AnimationTrack?, -- playing on top of that one
	posed: boolean, -- false until it shows the right moment of a clip
	heardClip: string?, -- the clip whose sounds have been played, and how far into it
	heardUntil: number,
	motorVolume: number?, -- of its motor when it isn't fading; no gun has two
	motorTurnedAt: number, -- when the motor was last on
}
type View = {
	model: Model, -- the empty arms
	arms: { [BasePart]: CFrame }, -- where each empty arm rests, from the camera
	rigs: { [string]: Rig }, -- of every gun held so far, by name
	dressed: { [Model]: true }, -- which of these models have the character's arms as they are now
	tool: Tool?, -- what the player is holding
	rig: Rig?, -- of the gun in view
	turn: Spring, -- radians the arms are behind the camera: X is pitch, Y is yaw
	move: Spring, -- studs the arms are out of place
	lastLook: CFrame,
	lastVelocity: Vector3,
	stride: number, -- radians; half a turn is one step
	walking: number, -- 0 standing still, 1 at full speed
	connections: { RBXScriptConnection },
}
local view: View? = nil
local scoped = false

local Viewmodel = {}

local function stepSpring(spring: Spring, limit: number, dt: number)
	local force = -spring.offset * settings.Stiffness - spring.velocity * settings.Damping
	spring.velocity += force * dt
	spring.offset += spring.velocity * dt
	if spring.offset.Magnitude > limit then
		spring.offset = spring.offset.Unit * limit
	end
end

-- Gives a model the character's arms, unless it has them already.
local function dress(current: View, model: Model, character: Model)
	if not current.dressed[model] and CharacterArms.wear(model, character) then
		current.dressed[model] = true
	end
end

local function createRig(name: string): Rig?
	local template = ReplicatedStorage.GunRigs:FindFirstChild(name)
	if not template then
		return nil
	end
	local model = template:Clone() :: any
	local joints = {}
	for _, joint in model:GetDescendants() do
		if joint:IsA("Motor6D") then
			table.insert(joints, joint)
		end
	end
	return {
		model = model,
		root = model.Root,
		handle = model.Handle,
		clips = model.Clips,
		sounds = model.Sounds,
		joints = joints,
		side = model.Root.CFrame:PointToObjectSpace(model.Handle.Position).X,
		tracks = {},
		posed = false,
		heardUntil = 0,
		motorTurnedAt = 0,
	}
end

-- Puts a gun in the arms, or takes it away.
local function hold(current: View, tool: Tool?)
	if current.rig then
		-- They only pause out of view, and would go on once the gun is taken out again.
		for _, sound in current.rig.model:GetDescendants() do
			if sound:IsA("AudioPlayer") then
				sound:Stop()
			end
		end
		current.rig.model.Parent = nil
	end
	current.tool = tool
	current.rig = nil
	if not tool then
		return
	end
	local rig = current.rigs[tool.Name] or createRig(tool.Name)
	if not rig then
		return
	end
	for _, part in tool:GetDescendants() do
		if part:IsA("BasePart") or part:IsA("Decal") then -- a hidden part still shows its decals
			part.LocalTransparencyModifier = 1 -- this is the one other players see
		end
	end
	rig.posed = false
	rig.heardClip = nil
	current.rigs[tool.Name] = rig
	current.rig = rig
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
		if current.rig then
			current.rig.model.Parent = nil
		end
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
	local rig = current.rig
	if rig then
		local hidden = if not rig.posed then HIDDEN elseif scoped then SCOPED else Vector3.zero
		rig.root.CFrame = carried * CFrame.new(rig.side * (fit - 1), 0, 0) * CFrame.new(hidden)
		dress(current, rig.model, character :: Model)
		rig.model.Parent = camera
		current.model.Parent = nil
		return
	end
	for part, rest in current.arms do
		part.CFrame = carried * CFrame.new(rest.X * (fit - 1), 0, 0) * rest
	end
	dress(current, current.model, character :: Model)
	current.model.Parent = camera
end

-- Has the arms copied again whenever the character gets other ones, or another shirt.
local function watch(current: View, character: Model)
	table.clear(current.dressed)
	table.insert(current.connections, character.ChildAdded:Connect(function(item)
		if item:IsA("BasePart") or item:IsA("Shirt") or item:IsA("BodyColors") then
			table.clear(current.dressed)
		end
	end))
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
	for _, rig in current.rigs do
		rig.model:Destroy()
	end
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
	-- It is only there for the arms to show their shirt.
	model.Humanoid.EvaluateStateMachine = false

	local current: View = {
		model = model,
		arms = arms,
		rigs = {},
		dressed = {},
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
		watch(current, character)
	end))
	if player.Character then
		watch(current, player.Character)
	end
	player.CameraMode = Enum.CameraMode.LockFirstPerson
	-- After anything else that moves the camera, or the arms would shake.
	RunService:BindToRenderStep("Viewmodel", Enum.RenderPriority.Camera.Value + 10, update)
end

-- The handle of the gun in view, or nil if there is none.
function Viewmodel.getHandle(): BasePart?
	local rig = view and view.rig
	return if rig and rig.model.Parent then rig.handle else nil
end

-- Clips that aren't published yet only play in Studio, from the KeyframeSequence inside.
local function getTrack(rig: Rig, name: string): AnimationTrack?
	local track = rig.tracks[name]
	local clip = rig.clips:FindFirstChild(name)
	if track or not clip or not clip:IsA("Animation") then
		return track
	end
	if clip.AnimationId == "" then
		local source = clip:FindFirstChildOfClass("KeyframeSequence")
		if not source or not RunService:IsStudio() then
			return nil
		end
		clip.AnimationId = KeyframeSequenceProvider:RegisterKeyframeSequence(source)
	end
	local animator = (rig.model :: any).Humanoid.Animator :: Animator
	rig.tracks[name] = animator:LoadAnimation(clip)
	return rig.tracks[name]
end

-- Plays the sounds of the markers passed since the last call. No clip means that it is over.
local function playSounds(rig: Rig, clip: Instance?, elapsed: number)
	local from = rig.heardUntil
	if not clip or clip.Name ~= rig.heardClip or elapsed < from then
		from = -1 -- another clip, or the same one again
	end
	rig.heardClip, rig.heardUntil = clip and clip.Name, elapsed
	if not clip then
		return
	end
	for _, sound in rig.sounds:GetChildren() :: { any } do
		local at = clip:GetAttribute(sound.Name) :: number?
		if at and at > from and at <= elapsed then
			sound.TimePosition = sound.PlaybackRegion.Min
			sound:Play()
		end
	end
end

-- Keeps the repeating sounds of a clip going, and fades out those of others. They have an
-- attribute for each of their clips: pitch at the start, pitch at the end, seconds in between.
local function playMotors(rig: Rig, name: string?, elapsed: number)
	for _, sound in rig.sounds:GetChildren() :: { any } do
		if not sound.Looping then
			continue
		end
		local volume = rig.motorVolume or sound.Volume
		rig.motorVolume = volume
		local pitches = name and sound:GetAttribute(name) :: Vector3?
		if pitches and elapsed < pitches.Z then
			rig.motorTurnedAt = os.clock()
			sound.Volume = volume -- it may have been fading
			sound.PlaybackSpeed = pitches.X + (pitches.Y - pitches.X) * elapsed / pitches.Z
			if not sound.IsPlaying then
				sound.TimePosition = sound.PlaybackRegion.Min
				sound:Play()
			end
		elseif sound.IsPlaying then
			local left = 1 - (os.clock() - rig.motorTurnedAt) / MOTOR_FADE
			sound.Volume = volume * math.max(left, 0)
			if left <= 0 then
				sound:Stop()
			end
		end
	end
end

-- Shows a second clip on top of the first one, for the pieces that are in it.
local function poseOver(rig: Rig, name: string?, elapsed: number)
	local track = if name then getTrack(rig, name) else nil
	if rig.over and rig.over ~= track then
		rig.over:Stop(0)
	end
	rig.over = track
	if track and track.Length > 0 then
		track.Priority = Enum.AnimationPriority.Action2 -- clips have Action
		if not track.IsPlaying then
			track:Play(0, 1, 0)
		end
		track.TimePosition = math.min(elapsed, track.Length - 0.001)
	end
end

-- Shows the gun as it is `elapsed` seconds into a clip, or at rest once that is over. `over`
-- is a clip to show on top of it, such as barrels that still spin when a reload begins.
function Viewmodel.pose(name: string?, elapsed: number, over: string?, overElapsed: number?)
	local rig = view and view.rig
	if not rig or not rig.model.Parent then
		return
	end
	local clip = name and rig.clips:FindFirstChild(name)
	local length = clip and clip:GetAttribute("Length") :: number or 0
	playSounds(rig, if elapsed < length then clip else nil, elapsed)
	playMotors(rig, over or name, if over then overElapsed or 0 else elapsed)
	-- All of them the first time, or each would hold the gun up when it is first needed.
	if next(rig.tracks) == nil then
		for _, each in rig.clips:GetChildren() do
			getTrack(rig, each.Name)
		end
	end
	local track = if name and elapsed < length then getTrack(rig, name) else nil
	if track and track.Length == 0 then
		return -- still loading, so leave the gun as it is
	end
	if rig.playing and rig.playing ~= track then
		rig.playing:Stop(0)
		-- Joints stay where a clip left them, and its last frame is hardly ever drawn. The
		-- next clip only moves the ones that it needs.
		for _, joint in rig.joints do
			joint.Transform = CFrame.identity
		end
	end
	rig.playing = track
	if track then
		if not track.IsPlaying then
			track:Play(0, 1, 0)
		end
		track.TimePosition = math.min(elapsed, track.Length - 0.001) -- the very end counts as stopped
	end
	poseOver(rig, over, overElapsed or 0)
	rig.posed = true
end

-- When something happens in a clip of the gun in view, in seconds. See GunClips.
function Viewmodel.getMark(name: string, mark: string): number?
	local rig = view and view.rig
	local clip = rig and rig.clips:FindFirstChild(name)
	return clip and clip:GetAttribute(mark) :: number?
end

-- Shows or hides a piece of the gun in view, such as a harpoon that isn't in it.
function Viewmodel.showPiece(name: string, shown: boolean)
	local rig = view and view.rig
	local piece = rig and rig.model:FindFirstChild(name) :: BasePart?
	if piece then
		piece.Transparency = if shown then 0 else 1
	end
end

-- Takes the gun out of view while the player looks through its scope.
function Viewmodel.setScoped(on: boolean)
	scoped = on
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
	-- Or guns would pop in the first time they are drawn.
	task.spawn(function()
		ContentProvider:PreloadAsync({ ReplicatedStorage:WaitForChild("GunRigs") })
	end)
end

return Viewmodel

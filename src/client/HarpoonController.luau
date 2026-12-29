--!strict
-- Draws everyone's harpoons and their lines, and knows whether the player's own is stuck in a raft.
--
-- The server decides where harpoons go: see Harpoons there. The player's own is drawn from the moment
-- they shoot, along the path the server will most likely find, and stops at whatever it runs into. Then
-- it waits for the server to say whether it is stuck.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(shared:WaitForChild("Config"))
local GunEffects = require(script.Parent:WaitForChild("GunEffects"))
local GunRules = require(shared:WaitForChild("GunRules"))

local remotes = shared:WaitForChild("Remotes") :: any
local templates = ReplicatedStorage:WaitForChild("GunEffects") :: any
local player = Players.LocalPlayer

local BURIED = 0.5 -- studs of the tip that are inside what it is stuck in
local EYE = Vector3.new(-0.125, 0, -0.725) -- where the line is tied to the harpoon, from its middle
-- How far the line hangs down, as a share of its length: while it flies out, stuck, and pulled tight.
local SAG = { Flying = 0.02, Stuck = 0.05, Pulled = 0 }
local SAG_FADE = 10 -- how fast that changes, per second

type Shown = {
	model: BasePart,
	line: Beam,
	near: Attachment, -- the ends of the line
	far: Attachment,
	state: "Flying" | "Stuck" | "Pulled",
	confirmed: boolean, -- the server says that it is stuck
	sag: number,
	-- While it flies:
	def: Config.GunDef,
	tip: Vector3,
	velocity: Vector3,
	flown: number,
	stopped: boolean, -- it ran into something, or out of line
	-- Once it is stuck:
	part: BasePart?,
	spot: CFrame, -- where its tip is on the part, or in the world without one
}
local harpoons: { [Player]: Shown } = {}
local findHandle: (shooter: Player) -> BasePart?

local HarpoonController = {}

local function remove(shooter: Player)
	local shown = harpoons[shooter]
	if shown then
		harpoons[shooter] = nil
		shown.model:Destroy()
		shown.near:Destroy() -- the line is in it
		shown.far:Destroy()
	end
end

local function shoot(shooter: Player, def: Config.GunDef, eye: Vector3, direction: Vector3)
	remove(shooter)
	local harpoon = assert(def.harpoon)
	local near, far = Instance.new("Attachment"), Instance.new("Attachment")
	near.Parent, far.Parent = workspace.Terrain, workspace.Terrain
	local line = templates.HarpoonLine:Clone() :: Beam
	line.Attachment0, line.Attachment1 = near, far
	line.Parent = near
	local model = templates.Harpoon:Clone() :: BasePart
	model.Anchored = true
	model.CFrame = CFrame.lookAlong(eye, direction)
	model.Parent = workspace.CurrentCamera -- where nothing gets in the way of shots
	harpoons[shooter] = {
		model = model,
		line = line,
		near = near,
		far = far,
		state = "Flying",
		confirmed = false,
		sag = 0,
		def = def,
		tip = eye,
		velocity = direction * harpoon.speed,
		flown = 0,
		stopped = false,
		spot = CFrame.identity,
	}
end

-- As Harpoons does on the server.
local function fly(shown: Shown, dt: number)
	if shown.stopped then
		return
	end
	local characters = {}
	for _, other in Players:GetPlayers() do
		table.insert(characters, other.Character)
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = characters
	params.IgnoreWater = true

	shown.velocity -= Vector3.yAxis * ((shown.def.harpoon :: Config.HarpoonDef).drop * dt)
	local path = shown.velocity * dt
	local hit = workspace:Raycast(shown.tip, path, params)
	shown.tip = if hit then hit.Position else shown.tip + path
	shown.flown += path.Magnitude
	if hit then
		-- Rafts move while it waits for the server.
		local part = hit.Instance :: BasePart
		shown.part = part
		shown.spot = part.CFrame:ToObjectSpace(CFrame.lookAlong(hit.Position, shown.velocity))
	end
	shown.stopped = hit ~= nil or shown.flown >= shown.def.range
end

local function update(shooter: Player, shown: Shown, dt: number)
	local tip: CFrame
	if shown.state == "Flying" then
		fly(shown, dt)
	end
	local part = shown.part
	if part then
		tip = part.CFrame * shown.spot
	else
		tip = CFrame.lookAlong(shown.tip, shown.velocity)
	end
	local buried = if part then BURIED else 0
	shown.model.CFrame = tip * CFrame.new(0, 0, shown.model.Size.Z / 2 - buried)

	local handle = findHandle(shooter) :: any
	local from: Vector3? = handle and handle:FindFirstChild("LineEye") and handle.LineEye.WorldPosition
	shown.line.Enabled = from ~= nil
	if not from then
		return
	end
	local to = shown.model.CFrame * EYE
	shown.sag += (SAG[shown.state] - shown.sag) * math.min(SAG_FADE * dt, 1)
	-- A beam leaves both ends along their X axis, so point those below the straight line.
	local path = to - from
	local hang = Vector3.yAxis * (path.Magnitude * shown.sag)
	local leaving, arriving = path / 3 - hang, path / 3 + hang
	local turn = CFrame.Angles(0, math.rad(90), 0) -- from facing along -Z to X
	shown.near.WorldCFrame = CFrame.lookAlong(from, leaving) * turn
	shown.far.WorldCFrame = CFrame.lookAlong(to, arriving) * turn
	shown.line.CurveSize0, shown.line.CurveSize1 = leaving.Magnitude, arriving.Magnitude
end

-- Shows the player's own harpoon leaving. The server hears of it separately.
function HarpoonController.shoot(def: Config.GunDef, eye: Vector3, direction: Vector3)
	shoot(player, def, eye, direction)
end

-- Whether the player can pull with their harpoon.
function HarpoonController.isStuck(): boolean
	local shown = harpoons[player]
	return shown ~= nil and shown.confirmed and shown.state == "Stuck"
end

-- Pulls the player's line tight.
function HarpoonController.pull()
	local shown = harpoons[player]
	if shown then
		shown.state = "Pulled"
	end
end

-- Takes the player's harpoon away, such as after a shot that the server turned down.
function HarpoonController.remove()
	remove(player)
end

-- `getHandle` returns the gun to draw a player's line from. `onStuck` and `onGone` are called when
-- that happens to the player's own harpoon.
function HarpoonController.start(getHandle: (shooter: Player) -> BasePart?, onStuck: () -> (), onGone: () -> ())
	findHandle = getHandle

	local moves: { [string]: (shooter: Player, ...any) -> () } = {
		Shot = function(shooter, eye: Vector3, direction: Vector3, id: string)
			local def = GunRules.getDef(id)
			if shooter ~= player and def then
				shoot(shooter, def, eye, direction)
			end
		end,
		Stuck = function(shooter, part: BasePart?, spot: CFrame)
			local shown = harpoons[shooter]
			if not shown or not part then
				return -- the raft lost that part just now
			end
			shown.state, shown.confirmed = "Stuck", true
			shown.part, shown.spot = part, spot
			local at = part.CFrame * spot
			GunEffects.burst("Impact", at.Position, -at.LookVector)
			if shooter == player then
				onStuck()
			end
		end,
		Pulled = function(shooter)
			local shown = harpoons[shooter]
			if shown then
				shown.state = "Pulled"
			end
		end,
		Gone = function(shooter)
			remove(shooter)
			if shooter == player then
				onGone()
			end
		end,
	}
	remotes.HarpoonMoved.OnClientEvent:Connect(function(shooter: Player?, move: string, ...)
		if shooter then
			moves[move](shooter, ...)
		end
	end)
	Players.PlayerRemoving:Connect(remove)

	-- After Viewmodel has moved the gun, or the line would trail behind it.
	RunService:BindToRenderStep("Harpoons", Enum.RenderPriority.Camera.Value + 11, function(dt)
		for shooter, shown in harpoons do
			update(shooter, shown, dt)
		end
	end)
end

return HarpoonController

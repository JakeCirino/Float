--!strict
-- The harpoons that harpoon guns shoot. One flies until it sticks in someone else's raft, and stays
-- there on its line until the player pulls, which yanks the raft toward them by that spot. It never
-- hurts anything.
--
-- The server decides all of it. A flying harpoon is only a path here, checked against the rafts every
-- frame. Players' machines draw it, and the line, from what HarpoonMoved tells them: see
-- HarpoonController.
--
-- The pull is a LineForce, so the engine applies it on whichever machine simulates the raft. Its other
-- end is on the terrain and not on the shooter, or the engine would tie the two together.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local GunRules = require(ReplicatedStorage.Shared.GunRules)
local GunState = require(ReplicatedStorage.Shared.GunState)
local RaftDamage = require(script.Parent.RaftDamage)
local Shoves = require(script.Parent.Shoves)

local remotes = ReplicatedStorage.Shared.Remotes

-- Studs from the shooter where a pull ends, or it would drag the raft on past them.
local CLOSE = 6

-- Times the line's length that it can stretch to once it is stuck, as rafts drift.
local STRETCH = 1.15

type Harpoon = {
	player: Player,
	tool: Tool,
	gun: GunState.Gun,
	def: Config.HarpoonDef,
	-- While it flies:
	position: Vector3,
	velocity: Vector3,
	flown: number, -- studs
	-- Once it is stuck:
	part: BasePart?,
	spot: Attachment?, -- where, on that part
	stuckAt: number, -- all times are os.clock()
	-- Once the player pulls:
	pulledAt: number?,
	anchor: Attachment?, -- where to, on the terrain
}
local harpoons: { [Player]: Harpoon } = {}

local Harpoons = {}

-- Shows or hides the harpoon in the gun that other players see.
function Harpoons.showLoaded(tool: Tool, gun: GunState.Gun)
	local loaded = gun.loaded > 0 or gun.reload ~= nil
	for _, name in { "Harpoon", "Line" } do
		local piece = tool:FindFirstChild(name)
		if piece and piece:IsA("BasePart") then
			piece.Transparency = if loaded then 0 else 1
		end
	end
end

-- Takes the harpoon and its line away, and lets the gun load the next one.
local function finish(harpoon: Harpoon)
	harpoons[harpoon.player] = nil
	for _, attachment in { harpoon.spot, harpoon.anchor } :: { Attachment } do
		attachment:Destroy() -- the force is in one of them
	end
	GunState.recover(harpoon.gun, os.clock())
	Harpoons.showLoaded(harpoon.tool, harpoon.gun)
	remotes.HarpoonMoved:FireAllClients(harpoon.player, "Gone")
end

local function getHead(harpoon: Harpoon): BasePart?
	local character = harpoon.player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not character or not humanoid or humanoid.Health <= 0 or harpoon.tool.Parent ~= character then
		return nil
	end
	return character:FindFirstChild("Head") :: BasePart?
end

local function stick(harpoon: Harpoon, part: BasePart, position: Vector3)
	local spot = Instance.new("Attachment")
	spot.Name = "Harpoon"
	spot.Parent = part
	spot.WorldCFrame = CFrame.lookAlong(position, harpoon.velocity.Unit)
	harpoon.part = part
	harpoon.spot = spot
	harpoon.stuckAt = os.clock()
	remotes.HarpoonMoved:FireAllClients(harpoon.player, "Stuck", part, spot.CFrame)
end

-- Moves a flying harpoon by one frame. Returns false once it can't hit anything anymore.
local function fly(harpoon: Harpoon, params: RaycastParams, dt: number): boolean
	harpoon.velocity -= Vector3.yAxis * (harpoon.def.drop * dt)
	local path = harpoon.velocity * dt
	local hit = workspace:Raycast(harpoon.position, path, params)
	if hit then
		local part = RaftDamage.findPart(hit.Instance)
		if not part or RaftDamage.getOwner(part) == harpoon.player.UserId then
			return false
		end
		stick(harpoon, part, hit.Position)
		return true
	end
	harpoon.position += path
	harpoon.flown += path.Magnitude
	return harpoon.flown < harpoon.gun.def.range
end

-- Returns false once the harpoon is done.
local function update(harpoon: Harpoon, params: RaycastParams, now: number, dt: number): boolean
	local head = getHead(harpoon)
	if not head or not (harpoon.gun.out or harpoon.pulledAt) then
		return false
	elseif not harpoon.part then
		return fly(harpoon, params, dt)
	end
	local spot = harpoon.spot
	-- Parts that are shot to pieces take it along.
	if not spot or not harpoon.part.Parent or not spot.Parent then
		return false
	end
	local distance = (spot.WorldPosition - head.Position).Magnitude
	if harpoon.pulledAt then
		return now - harpoon.pulledAt < harpoon.def.pullSeconds and distance > CLOSE
	end
	return now - harpoon.stuckAt < harpoon.def.holdSeconds and distance < harpoon.gun.def.range * STRETCH
end

-- Shoots a harpoon from the player's eye. Check first that they may shoot.
function Harpoons.launch(player: Player, tool: Tool, gun: GunState.Gun, eye: Vector3, direction: Vector3)
	local def = assert(gun.def.harpoon, `{gun.def.id} doesn't shoot harpoons`)
	harpoons[player] = {
		player = player,
		tool = tool,
		gun = gun,
		def = def,
		position = eye,
		velocity = direction * def.speed,
		flown = 0,
		stuckAt = 0,
	}
	Harpoons.showLoaded(tool, gun)
	remotes.HarpoonMoved:FireAllClients(player, "Shot", eye, direction, gun.def.id)
end

-- Pulls with the player's harpoon, and returns whether it was stuck in something.
function Harpoons.pull(player: Player, gun: GunState.Gun): boolean
	local harpoon = harpoons[player]
	local head = harpoon and getHead(harpoon)
	if not harpoon or not head or harpoon.gun ~= gun or harpoon.pulledAt then
		return false
	end
	local part, spot = harpoon.part, harpoon.spot
	local now = os.clock()
	if not part or not spot or not part:IsDescendantOf(workspace) or not GunState.pull(gun, now) then
		return false
	end
	harpoon.pulledAt = now
	Shoves.loosen(part)
	Shoves.pay(player, gun.def, part)

	local anchor = Instance.new("Attachment")
	anchor.Name = "HarpoonAnchor"
	anchor.Parent = workspace.Terrain
	anchor.WorldPosition = head.Position
	harpoon.anchor = anchor
	local force = Instance.new("LineForce")
	force.Magnitude = GunRules.pullForce(harpoon.def, part.AssemblyMass)
	force.ApplyAtCenterOfMass = false
	force.ReactionForceEnabled = false
	force.Attachment0 = spot
	force.Attachment1 = anchor
	force.Parent = spot
	Harpoons.showLoaded(harpoon.tool, gun)
	remotes.HarpoonMoved:FireAllClients(player, "Pulled")
	return true
end

-- Removes every harpoon.
function Harpoons.clear()
	for _, harpoon in table.clone(harpoons) do
		finish(harpoon)
	end
end

-- `getParams` says what harpoons fly through.
function Harpoons.start(getParams: () -> RaycastParams)
	RunService.Heartbeat:Connect(function(dt)
		if next(harpoons) == nil then
			return
		end
		local now = os.clock()
		local params = getParams()
		for _, harpoon in table.clone(harpoons) do
			if not update(harpoon, params, now, dt) then
				finish(harpoon)
			end
		end
	end)
end

return Harpoons

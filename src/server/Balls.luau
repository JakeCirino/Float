--!strict
-- The balls that launchers throw. They are ordinary physics parts: each gets its speed when it
-- is launched, and the engine does the rest. The shooter's machine simulates it from start to
-- end, as balls stutter when the engine moves them between machines. Nothing here steers them,
-- holds them up or changes how they bounce. What makes the three kinds different is their size,
-- density, bounce and speed in Config.
--
-- This also tells Shoves which rafts they hit, and removes them. Balls never hurt anything.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local RaftDamage = require(script.Parent.RaftDamage)
local Shoves = require(script.Parent.Shoves)

local remotes = ReplicatedStorage.Shared.Remotes
local settings = Config.Balls

-- Collision groups, as balls go through players.
local BALLS, CHARACTERS = "Balls", "Characters"

local FRICTION = 0.5 -- as for raft parts
local TICK = 0.1 -- seconds between checks of which balls are spent or too old
local GAP = 0.1 -- studs left between a new ball and what is in its way

-- A ball this slow for this long is spent: drifting into a raft isn't a hit anymore.
local SPENT_SPEED = 15 -- studs per second
local SPENT_SECONDS = 0.5

-- How far a ball can be from what it touched, in seconds of flight at launch speed. The shooter's
-- machine says that it touched, while the server still sees it on its way: up to 0.2 seconds behind
-- without any added lag. Too little here, and real hits don't count.
local MAX_HIT_SECONDS = 0.5

type Ball = {
	player: Player,
	gun: Config.GunDef, -- the launcher it came from
	part: Part,
	madeAt: number, -- all times are os.clock()
	slowAt: number?, -- since when it has been slow
	spent: boolean,
	landed: boolean, -- has hit something
	hit: { [Model]: true }, -- rafts it has hit, as each counts once
	paid: boolean, -- each ball pays once, however often it bounces and whatever else it hits
}
local balls: { Ball } = {} -- oldest first

local folder: Folder
local pathParams: RaycastParams

local Balls = {}

-- Like raft parts, an invisible collider with the look welded on.
local function create(def: Config.BallDef, position: Vector3): Part
	local size = Vector3.one * def.size
	local part = Instance.new("Part")
	part.Name = def.mesh
	part.Shape = Enum.PartType.Ball
	part.Size = size
	part.Position = position
	part.CustomPhysicalProperties = PhysicalProperties.new(def.density, FRICTION, def.bounce)
	part.CollisionGroup = BALLS

	local meshes = ReplicatedStorage:FindFirstChild("BallMeshes")
	local template = meshes and meshes:FindFirstChild(def.mesh)
	if template and template:IsA("BasePart") then
		part.Transparency = 1
		local mesh = template:Clone()
		mesh.Name = "Mesh"
		mesh.Size = size
		mesh.CFrame = part.CFrame
		mesh.Anchored = false
		mesh.CanCollide = false
		mesh.CanQuery = false
		mesh.CanTouch = false
		mesh.Massless = true
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = part
		weld.Part1 = mesh
		weld.Parent = mesh
		mesh.Parent = part
	else
		warn(`[float] ReplicatedStorage.BallMeshes has no {def.mesh}`)
	end
	return part
end

-- A player's machine can be the one that says this, so it can't be trusted. All it can do is
-- loosen a raft, and earn the shooter what a ball that hits is worth.
local function onTouched(ball: Ball, hit: BasePart)
	local part = ball.part
	if not part.Parent or not hit.CanCollide or hit.CollisionGroup == CHARACTERS then
		return
	elseif hit:IsA("Terrain") then
		ball.landed = true
		return
	end
	local point = hit:GetClosestPointOnSurface(part.Position)
	local away = part.Position - point
	local speed = (ball.gun.ball :: Config.BallDef).speed
	if not (away.Magnitude <= part.Size.X / 2 + speed * MAX_HIT_SECONDS) then
		return
	end

	local thump = not ball.landed
	ball.landed = true
	local raftPart = RaftDamage.findPart(hit)
	local raft = raftPart and raftPart:FindFirstAncestorOfClass("Model")
	if raftPart and raft and not ball.spent and not ball.hit[raft] then
		ball.hit[raft] = true
		thump = true
		Shoves.loosen(raftPart)
		ball.paid = ball.paid or Shoves.pay(ball.player, ball.gun, raftPart)
	end
	if thump then
		remotes.BallHit:FireAllClients(point, if away.Magnitude > 0.01 then away.Unit else Vector3.yAxis)
	end
end

-- Returns where a new ball fits, in front of the eye and short of anything in the way.
local function findStart(eye: Vector3, direction: Vector3, radius: number): Vector3
	local distance = settings.StartAhead + radius
	-- Spherecast misses what the sphere already touches at the eye, such as a wall right in
	-- front of it. At least the middle of the ball should stay on this side of that.
	local wall = workspace:Raycast(eye, direction * (distance + radius), pathParams)
	local blocked = workspace:Spherecast(eye, radius, direction * distance, pathParams)
	if wall then
		distance = math.min(distance, wall.Distance - radius - GAP)
	end
	if blocked then
		distance = math.min(distance, blocked.Distance - GAP)
	end
	return eye + direction * math.max(distance, 0)
end

-- Throws a launcher's ball from the player's eye. Check first that they may shoot.
function Balls.launch(player: Player, gun: Config.GunDef, eye: Vector3, direction: Vector3)
	local def = assert(gun.ball, `{gun.id} doesn't launch balls`)
	if #balls >= settings.Max then
		local oldest = table.remove(balls, 1) :: Ball
		oldest.part:Destroy()
	end
	local part = create(def, findStart(eye, direction, def.size / 2))
	local ball: Ball = {
		player = player,
		gun = gun,
		part = part,
		madeAt = os.clock(),
		spent = false,
		landed = false,
		hit = {},
		paid = false,
	}
	table.insert(balls, ball)
	part.Touched:Connect(function(hit)
		onTouched(ball, hit)
	end)
	part.Parent = folder
	-- Not an impulse, as that is lost when the ball changes machines in the same frame.
	part.AssemblyLinearVelocity = direction * def.speed
	part:SetNetworkOwner(player)
end

local function update(ball: Ball, now: number)
	if ball.spent then
		return
	elseif ball.part.AssemblyLinearVelocity.Magnitude >= SPENT_SPEED then
		ball.slowAt = nil
	elseif not ball.slowAt then
		ball.slowAt = now
	elseif now - ball.slowAt >= SPENT_SECONDS then
		ball.spent = true
		ball.part:SetAttribute("Spent", true) -- for BallController
	end
end

-- Removes every ball.
function Balls.clear()
	for _, ball in balls do
		ball.part:Destroy()
	end
	table.clear(balls)
end

local function joinCharacters(character: Model)
	local function join(instance: Instance)
		if instance:IsA("BasePart") then
			instance.CollisionGroup = CHARACTERS
		end
	end
	character.DescendantAdded:Connect(join)
	for _, instance in character:GetDescendants() do
		join(instance)
	end
end

function Balls.start()
	for _, group in { BALLS, CHARACTERS } do
		if not workspace:IsCollisionGroupRegistered(group) then
			workspace:RegisterCollisionGroup(group)
		end
	end
	workspace:CollisionGroupSetCollidable(BALLS, CHARACTERS, false)

	folder = Instance.new("Folder")
	folder.Name = "Balls"
	folder.Parent = workspace
	pathParams = RaycastParams.new()
	pathParams.ExcludeInstances = { folder }
	pathParams.IgnoreWater = true
	pathParams.RespectCanCollide = true
	pathParams.CollisionGroup = BALLS -- so it goes through players, like balls do

	local function join(player: Player)
		player.CharacterAdded:Connect(joinCharacters)
		if player.Character then
			joinCharacters(player.Character)
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		join(player)
	end

	local sinceTick = 0
	RunService.Heartbeat:Connect(function(dt)
		sinceTick += dt
		if sinceTick < TICK then
			return
		end
		sinceTick = 0
		local now = os.clock()
		for i = #balls, 1, -1 do
			local ball = balls[i]
			-- Balls that fall out of the world are gone already.
			if not ball.part.Parent or now - ball.madeAt >= settings.Seconds then
				table.remove(balls, i)
				ball.part:Destroy()
			else
				update(ball, now)
			end
		end
	end)
end

return Balls

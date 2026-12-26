--!strict
-- Hands out guns for the flood and decides what every shot hits.
--
-- Players hold their gun as a Tool, copied from ReplicatedStorage.Guns, so Roblox does
-- the hotbar, equipping and the arm other players see. Clients only ask to shoot from
-- where they are looking. The server checks that, finds what is hit, and tells everyone
-- through ShotFired so that they can draw it.
--
-- Bullets are instant, so there is nothing to simulate until they land. Then they push
-- what they hit.
--
-- Money isn't decided yet, so everyone gets every gun: charge for them in give().
-- Whether weapons hurt players isn't either: for now shots go straight through them.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local GunRules = require(ReplicatedStorage.Shared.GunRules)
local RaftDamage = require(script.Parent.RaftDamage)
local WaveMotion = require(ReplicatedStorage.Shared.WaveMotion)

local remotes = ReplicatedStorage.Shared.Remotes
local templates = ReplicatedStorage:WaitForChild("Guns")

-- Studs a shot can start from where the server has the player's head. They are a
-- little ahead of it on their own screen, more so on a moving raft.
local MAX_EYE_ERROR = 8

local Result = GunRules.Result
local random = Random.new()
local readyAt: { [Player]: number } = {} -- when each player can shoot again

local Guns = {}

local function take(player: Player)
	for _, holder in { player:FindFirstChildOfClass("Backpack") :: Instance?, player.Character } do
		for _, tool in holder:GetChildren() do
			if tool:IsA("Tool") and GunRules.getDef(tool.Name) then
				tool:Destroy()
			end
		end
	end
end

local function give(player: Player)
	take(player)
	local backpack = player:WaitForChild("Backpack", 5)
	if not backpack then
		return
	end
	for _, def in Config.Guns do
		local tool = templates[def.id]:Clone() :: Tool
		tool.ToolTip = def.name
		tool.Parent = backpack
	end
end

local function update(player: Player)
	if player:GetAttribute("InRound") and player.Character then
		give(player)
	else
		take(player)
	end
end

-- Returns the gun the player is holding, if they are in a state to shoot it.
local function getHeldGun(player: Player): (Config.GunDef?, BasePart?)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not character or not humanoid or humanoid.Health <= 0 or not player:GetAttribute("InRound") then
		return nil
	end
	local tool = character:FindFirstChildOfClass("Tool")
	local head = character:FindFirstChild("Head")
	if not tool or not head or not head:IsA("BasePart") then
		return nil
	end
	return GunRules.getDef(tool.Name), head
end

local function stray(aim: CFrame, degrees: number): Vector3
	-- The square root spreads pellets evenly, instead of bunching them in the middle.
	local angle = math.rad(degrees) * math.sqrt(random:NextNumber())
	return (aim * CFrame.Angles(0, 0, random:NextNumber(0, 2 * math.pi)) * CFrame.Angles(angle, 0, 0)).LookVector
end

-- Both arguments come from the client, so nothing about them can be assumed.
local function shoot(player: Player, origin: unknown, direction: unknown)
	local def, head = getHeldGun(player)
	if not def or not head or typeof(origin) ~= "Vector3" or typeof(direction) ~= "Vector3" then
		return
	end
	-- Written so that NaN, which fails every comparison, is turned down too.
	if not ((origin - head.Position).Magnitude <= MAX_EYE_ERROR and math.abs(direction.Magnitude - 1) < 0.01) then
		return
	end
	local nextShot = GunRules.tryShot(os.clock(), readyAt[player] or 0, def.cooldown)
	if not nextShot then
		return
	end
	readyAt[player] = nextShot

	local characters = {}
	for _, other in Players:GetPlayers() do
		table.insert(characters, other.Character)
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = characters
	params.IgnoreWater = true -- floats are mostly under it

	-- Separate lists instead of one table per pellet, because ShotFired can only carry
	-- 1000 bytes.
	local ends, normals, parts, results = {}, {}, {}, {}
	local aim = CFrame.lookAlong(origin, direction)
	for i = 1, def.pellets do
		local path = stray(aim, def.spread) * def.range
		local hit = workspace:Raycast(origin, path, params)
		local part = hit and RaftDamage.findPart(hit.Instance)
		ends[i] = if hit then hit.Position else origin + path
		normals[i] = if hit then hit.Normal else Vector3.zero
		parts[i] = part or false
		results[i] = if hit then Result.Hit else Result.Missed
	end

	-- After every pellet has landed, so that they all hit the raft as it was.
	for i = 1, def.pellets do
		local part = parts[i]
		if not part then
			continue
		end
		local root = part.AssemblyRootPart
		if root and not root.Anchored and WaveMotion.isSimulatedHere(root) then
			part:ApplyImpulseAtPosition((ends[i] - origin).Unit * def.push, ends[i])
		end
		if part.Parent and not RaftDamage.isOwnedBy(part, player) then
			results[i] = if RaftDamage.damage(part, def.damage) then Result.Destroyed else Result.Damaged
		end
	end
	remotes.ShotFired:FireAllClients(player, def.id, ends, normals, parts, results)
end

function Guns.start()
	remotes.Shoot.OnServerEvent:Connect(shoot)

	local function join(player: Player)
		player.CharacterAdded:Connect(function()
			update(player)
		end)
		player:GetAttributeChangedSignal("InRound"):Connect(function()
			update(player)
		end)
		update(player)
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		task.spawn(join, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		readyAt[player] = nil
	end)
end

return Guns

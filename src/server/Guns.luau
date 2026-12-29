--!strict
-- Sells guns while players build, hands them out for the flood and decides what every
-- shot hits.
--
-- Players hold their gun as a Tool, copied from ReplicatedStorage.Guns, so Roblox does
-- the hotbar, equipping and the arm other players see. Clients only ask to shoot from
-- where they are looking. The server checks that, finds what is hit, and tells everyone
-- through ShotFired so that they can draw it.
--
-- Ammo and reloads are counted here and on the player's own machine at once: see GunState.
-- When a shot is turned down, SyncGun tells that machine what the gun is really doing.
--
-- Bullets are instant and only take health: they never push what they hit. They go
-- straight through players: weapons only affect rafts. Ball launchers and harpoon guns are guns
-- too, but what they shoot is up to Balls and Harpoons.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Balls = require(script.Parent.Balls)
local Config = require(ReplicatedStorage.Shared.Config)
local GunRules = require(ReplicatedStorage.Shared.GunRules)
local GunState = require(ReplicatedStorage.Shared.GunState)
local Harpoons = require(script.Parent.Harpoons)
local RaftBuilder = require(script.Parent.RaftBuilder)
local RaftDamage = require(script.Parent.RaftDamage)
local Wallet = require(script.Parent.Wallet)

local remotes = ReplicatedStorage.Shared.Remotes
local templates = ReplicatedStorage:WaitForChild("Guns")

-- Studs a shot can start from where the server has the player's head. They are a
-- little ahead of it on their own screen, more so on a moving raft.
local MAX_EYE_ERROR = 8

-- Seconds a shot, or a gun starting to spin, may arrive early, since messages from a
-- player don't arrive as evenly as they were sent.
local EARLY_SECONDS = 0.1

local Result = GunRules.Result
local random = Random.new()
local guns: { [Tool]: GunState.Gun } = {}

local Guns = {}

local function take(player: Player)
	for _, holder in { player:FindFirstChildOfClass("Backpack") :: Instance?, player.Character } do
		for _, tool in holder:GetChildren() do
			if tool:IsA("Tool") and GunRules.getDef(tool.Name) then
				guns[tool] = nil
				tool:Destroy()
			end
		end
	end
end

-- Buys a gun, or sells it back if the player has it. The id comes from the client, so
-- nothing about it can be assumed. Returns why it failed, or nil if it worked.
local function toggle(player: Player, id: unknown): string?
	local def = if typeof(id) == "string" then GunRules.getDef(id) else nil
	if not def then
		return "That isn't for sale"
	end
	local raft = RaftBuilder.getOpenRaft(player)
	if not raft then
		return "You can't buy anything right now"
	end
	local bought = GunRules.boughtAttribute(def.id)
	if raft:GetAttribute(bought) then
		raft:SetAttribute(bought, nil)
		Wallet.refund(player, raft, def.price)
		return nil
	end
	local problem = Wallet.buy(player, raft, def.price)
	if not problem then
		raft:SetAttribute(bought, true)
	end
	return problem
end

-- With rounds off there is no shop, so everyone gets every gun.
local function has(player: Player, def: Config.GunDef): boolean
	local raft = RaftBuilder.getRaft(player)
	return not Config.Round.Enabled or (raft ~= nil and raft:GetAttribute(GunRules.boughtAttribute(def.id)) == true)
end

local function give(player: Player)
	take(player)
	local backpack = player:WaitForChild("Backpack", 5)
	if not backpack then
		return
	end
	for _, def in Config.Guns do
		if not has(player, def) then
			continue
		end
		local tool = templates[def.id]:Clone() :: Tool
		local gun = GunState.create(def)
		guns[tool] = gun
		tool.ToolTip = def.name
		tool.Equipped:Connect(function()
			GunState.draw(gun, os.clock())
			if def.harpoon then
				Harpoons.showLoaded(tool, gun)
			end
		end)
		tool.Unequipped:Connect(function()
			GunState.putAway(gun, os.clock())
		end)
		-- A character that is removed takes the gun in its hand along.
		tool.Destroying:Connect(function()
			guns[tool] = nil
		end)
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

-- Returns the gun the player is holding, if they are in a state to use it.
local function getHeldGun(player: Player): (GunState.Gun?, Tool?, BasePart?)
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
	return guns[tool], tool, head
end

local function sync(player: Player, tool: Tool, gun: GunState.Gun)
	remotes.SyncGun:FireClient(player, tool, GunState.pack(gun, os.clock()))
end

local function stray(aim: CFrame, degrees: number): Vector3
	-- The square root spreads pellets evenly, instead of bunching them in the middle.
	local angle = math.rad(degrees) * math.sqrt(random:NextNumber())
	return (aim * CFrame.Angles(0, 0, random:NextNumber(0, 2 * math.pi)) * CFrame.Angles(angle, 0, 0)).LookVector
end

-- The player's machine only asks this after letting the gun slow down, which the server isn't
-- told. So whatever the gun was doing, it spins up from the start. Someone who never asks again
-- stays ready to shoot, but so does everyone who keeps holding the button.
local function windUp(player: Player)
	local gun, tool = getHeldGun(player)
	if not gun or not tool or not gun.def.windUp then
		return
	end
	local now = os.clock()
	GunState.release(gun, now)
	if not GunState.windUp(gun, now, EARLY_SECONDS) then
		sync(player, tool, gun)
	end
end

-- Shots go through players.
local function createParams(): RaycastParams
	local ignored: { Instance } = {}
	for _, player in Players:GetPlayers() do
		table.insert(ignored, player.Character :: Instance)
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignored
	params.IgnoreWater = true -- floats are mostly under it
	return params
end

-- The arguments come from the client, so nothing about them can be assumed.
local function shoot(player: Player, origin: unknown, direction: unknown)
	local gun, tool, head = getHeldGun(player)
	if not gun or not tool or not head or typeof(origin) ~= "Vector3" or typeof(direction) ~= "Vector3" then
		return
	end
	-- Written so that NaN, which fails every comparison, is turned down too.
	if not ((origin - head.Position).Magnitude <= MAX_EYE_ERROR and math.abs(direction.Magnitude - 1) < 0.01) then
		return
	end
	if not GunState.shoot(gun, os.clock(), EARLY_SECONDS) then
		sync(player, tool, gun)
		return
	end
	local def = gun.def
	local aim = CFrame.lookAlong(origin, direction)
	if def.ball then
		Balls.launch(player, def, origin, stray(aim, def.spread))
		remotes.ShotFired:FireAllClients(player, def.id, {}, {}, {}) -- for the flash and sound
		return
	elseif def.harpoon then
		Harpoons.launch(player, tool, gun, origin, stray(aim, def.spread))
		remotes.ShotFired:FireAllClients(player, def.id, {}, {}, {})
		return
	end
	local params = createParams()

	-- Separate lists instead of one table per pellet, because ShotFired can only carry
	-- 1000 bytes.
	local ends, normals, parts, results = {}, {}, {}, {}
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
	local pay, payFrom = 0, nil :: Vector3?
	for i = 1, def.pellets do
		local part = parts[i]
		if not part then
			continue
		end
		local owner = RaftDamage.getOwner(part)
		if part.Parent and owner ~= player.UserId then
			local destroyed, removed = RaftDamage.damage(part, def.damage)
			results[i] = if destroyed then Result.Destroyed else Result.Damaged
			if owner then
				pay += removed * Config.Money.PerHealth
				payFrom = ends[i]
			end
		end
	end
	if pay > 0 then
		Wallet.earn(player, pay, "Damage", payFrom)
	end
	remotes.ShotFired:FireAllClients(player, def.id, ends, normals, results)
end

local function pullHarpoon(player: Player)
	local gun, tool = getHeldGun(player)
	if gun and tool and not Harpoons.pull(player, gun) then
		sync(player, tool, gun)
	end
end

local function reload(player: Player)
	local gun, tool = getHeldGun(player)
	if gun and tool and not GunState.startReload(gun, os.clock()) then
		sync(player, tool, gun)
	end
end

-- `rounds` is how many the player's machine stopped the reload at.
local function stopReload(player: Player, rounds: unknown)
	local gun = getHeldGun(player)
	if gun and typeof(rounds) == "number" and rounds % 1 == 0 then
		GunState.stopReload(gun, os.clock(), rounds)
	end
end

function Guns.start()
	Harpoons.start(createParams)
	remotes.ToggleGun.OnServerInvoke = toggle
	remotes.WindUp.OnServerEvent:Connect(windUp)
	remotes.Shoot.OnServerEvent:Connect(shoot)
	remotes.PullHarpoon.OnServerEvent:Connect(pullHarpoon)
	remotes.Reload.OnServerEvent:Connect(reload)
	remotes.StopReload.OnServerEvent:Connect(stopReload)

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
end

return Guns

--!strict
-- Measures how far balls move rafts, and pays for it by the raft's weight times the distance.
--
-- Each raft has at most one open shove: who did it, with which launcher, and where the raft
-- was. It is paid once the raft has gone Balls.ShovedSeconds without another hit, when someone
-- else or another launcher hits the raft, or when the flood ends. Only the straight line
-- across the water counts.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local MoneyRules = require(ReplicatedStorage.Shared.MoneyRules)
local Wallet = require(script.Parent.Wallet)
local WaveMotion = require(ReplicatedStorage.Shared.WaveMotion)

type Shove = {
	player: Player?, -- who gets paid, or nil if nobody does, as for their own raft
	gun: Config.GunDef, -- the launcher that did it
	from: Vector3?, -- the raft's center of mass; nil to take it on the next frame
	endsAt: number, -- os.clock()
}
local shoves: { [Model]: Shove } = {}
local paid: { [Player]: { [string]: number } } = {} -- this round, by the id of the launcher

local Shoves = {}

-- The root of the raft's heaviest piece, so that what has broken off doesn't count.
local function findBody(raft: Model): BasePart?
	local body: BasePart?, most = nil, 0
	for _, part in raft:GetChildren() do
		local root = if part:IsA("BasePart") then part.AssemblyRootPart else nil
		if root and root.AssemblyMass > most then
			body, most = root, root.AssemblyMass
		end
	end
	return body
end

local function pay(raft: Model, shove: Shove)
	local player, from, body = shove.player, shove.from, findBody(raft)
	if not player or not from or not body then
		return
	end
	local moved = (body.AssemblyCenterOfMass - from) * Vector3.new(1, 0, 1)
	local earned = paid[player] or {}
	paid[player] = earned
	local before = earned[shove.gun.id] or 0
	local amount = MoneyRules.shovePay(body.AssemblyMass, moved.Magnitude, shove.gun.price, before)
	earned[shove.gun.id] = before + amount
	Wallet.earn(player, amount, "Shove", body.AssemblyCenterOfMass)
end

-- Call when a ball from a player's launcher hits a raft part.
function Shoves.hit(player: Player, gun: Config.GunDef, part: BasePart)
	local raft = part:FindFirstAncestorOfClass("Model")
	local body = raft and findBody(raft)
	if not raft or not body or part.AssemblyRootPart ~= body then
		return
	end
	WaveMotion.loosen(raft)

	-- Rafts without an owner are the examples in the place.
	local owner = raft:GetAttribute("OwnerId")
	local payee = if owner and owner ~= player.UserId and player.Parent then player else nil
	local endsAt = os.clock() + Config.Balls.ShovedSeconds
	local shove = shoves[raft]
	if shove and shove.player == payee and shove.gun == gun then
		shove.endsAt = endsAt
		return
	elseif shove then
		pay(raft, shove)
	end
	shoves[raft] = { player = payee, gun = gun, from = body.AssemblyCenterOfMass, endsAt = endsAt }
end

-- Call before a part of a raft is destroyed. That moves its center of mass without moving
-- the raft, so the shove is paid up to here and goes on from the new center.
function Shoves.losePart(raft: Model)
	local shove = shoves[raft]
	if shove then
		pay(raft, shove)
		shove.from = nil
	end
end

-- Pays a player who is leaving, and whoever is shoving their raft.
function Shoves.leave(player: Player)
	for raft, shove in shoves do
		if shove.player == player or raft:GetAttribute("OwnerId") == player.UserId then
			pay(raft, shove)
			shoves[raft] = nil
		end
	end
	paid[player] = nil
end

-- Pays every open shove and forgets this round.
function Shoves.finish()
	for raft, shove in shoves do
		pay(raft, shove)
		raft:SetAttribute("ShovedUntil", nil)
	end
	table.clear(shoves)
	table.clear(paid)
end

function Shoves.start()
	RunService.Heartbeat:Connect(function()
		local now = os.clock()
		for raft, shove in shoves do
			if not raft.Parent then
				shoves[raft] = nil
			elseif now >= shove.endsAt then
				pay(raft, shove)
				shoves[raft] = nil
			elseif not shove.from then
				local body = findBody(raft)
				shove.from = body and body.AssemblyCenterOfMass
			end
		end
	end)
end

return Shoves

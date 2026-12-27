--!strict
-- Every player's money: loading, spending, earning and saving it.
--
-- Clients see it as attributes on their Player: Money, Earned (what this round paid so
-- far) and MoneyUnsaved (set when it couldn't be loaded). What they spent this round is
-- the Spent attribute of their raft, so it is gone when the raft is.
--
-- Each save adds what changed since the last one instead of writing the total. A player
-- who switches servers can be on both for a moment, and added changes can come in any
-- order. If money is ever sold for Robux, this needs session locks as well.

local DataStoreService = game:GetService("DataStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local MoneyRules = require(ReplicatedStorage.Shared.MoneyRules)

local STORE = if RunService:IsStudio() then "WalletsStudio" else "Wallets"
local ATTEMPTS = 3
local SAVE_INTERVAL = 180 -- seconds

-- What a payment is for, when the player should see it come in: see MoneyEffects.
export type Reason = "Damage" | "Shove" | "Survival"

type Wallet = {
	money: number, -- whole dollars
	-- What was earned but doesn't make a dollar yet, for each reason, so that what players
	-- see coming in for one never has cents of another in it.
	fractions: { [string]: number },
	unsaved: number, -- how much `money` changed since the last save
	temporary: boolean, -- couldn't be loaded, so it must never be saved
	saving: boolean,
}
local wallets: { [Player]: Wallet } = {}
local remotes = ReplicatedStorage.Shared.Remotes
local closing = 0 -- wallets of players who left that are still being saved

local Wallet = {}

-- Runs a data store request until it works, waiting longer after each failure.
local function try(request: () -> any): (boolean, any)
	local ok, result
	for attempt = 1, ATTEMPTS do
		ok, result = pcall(request)
		if ok then
			break
		elseif attempt < ATTEMPTS then
			task.wait(2 ^ (attempt - 1) * (1 + math.random()))
		end
	end
	return ok, result
end

local function getKey(player: Player): string
	return `User_{player.UserId}` -- Roblox can only delete a player's data if the ID is in the key
end

local function change(player: Player, wallet: Wallet, amount: number)
	wallet.money += amount
	wallet.unsaved += amount
	player:SetAttribute("Money", wallet.money)
end

local function save(player: Player, wallet: Wallet)
	while wallet.saving do
		task.wait()
	end
	local amount = wallet.unsaved
	if wallet.temporary or amount == 0 then
		return
	end
	wallet.saving = true
	wallet.unsaved = 0
	local ok, problem = try(function()
		DataStoreService:GetDataStore(STORE):UpdateAsync(getKey(player), function(saved: any)
			local money = if saved then saved.money else 0
			return { money = math.max(money + amount, 0) }, { player.UserId }
		end)
		return nil
	end)
	if not ok then
		wallet.unsaved += amount
		warn(`[float] couldn't save {player.Name}'s money: {problem}`)
	end
	wallet.saving = false
end

local function load(player: Player)
	local ok, result = try(function()
		local options = Instance.new("DataStoreGetOptions")
		options.UseCache = false -- it could be out of date for someone coming back
		return (DataStoreService:GetDataStore(STORE):GetAsync(getKey(player), options))
	end)
	if not player.Parent then
		return
	end
	local wallet: Wallet = { money = 0, fractions = {}, unsaved = 0, temporary = not ok, saving = false }
	wallets[player] = wallet
	if ok and result then
		wallet.money = result.money
		change(player, wallet, 0)
	else
		change(player, wallet, Config.Money.Start)
	end
	if not ok then
		warn(`[float] {player.Name}'s money won't be saved, because it couldn't be loaded: {result}`)
		player:SetAttribute("MoneyUnsaved", true)
		return
	end

	-- The first wait is random so that servers don't all save at once.
	task.wait(math.random() * SAVE_INTERVAL)
	while wallets[player] == wallet do
		save(player, wallet)
		task.wait(SAVE_INTERVAL)
	end
end

function Wallet.isLoaded(player: Player): boolean
	return wallets[player] ~= nil
end

-- Forgets what the last round paid.
function Wallet.startRound(player: Player)
	player:SetAttribute("Earned", nil)
end

-- Pays the player for something they did this round. The amount can have fractions.
-- With a reason, it is shown to them, coming out of `position` if there is one.
function Wallet.earn(player: Player, amount: number, reason: Reason?, position: Vector3?)
	local wallet = wallets[player]
	if not wallet then
		return
	end
	local kind = reason or "Other"
	local whole, rest = MoneyRules.split((wallet.fractions[kind] or 0) + amount)
	wallet.fractions[kind] = rest
	if whole > 0 then
		change(player, wallet, whole)
		player:SetAttribute("Earned", (player:GetAttribute("Earned") :: number? or 0) + whole)
		if reason then
			remotes.Paid:FireClient(player, whole, reason, position)
		end
	end
end

local function getSpent(raft: Model): number
	return raft:GetAttribute("Spent") :: number? or 0
end

-- Charges the player for something for this round. Returns why they can't have it, or
-- nil if they paid.
function Wallet.buy(player: Player, raft: Model, price: number): string?
	local wallet = wallets[player]
	if not wallet then
		return "Your money is still loading"
	end
	local spent = getSpent(raft)
	local problem = MoneyRules.problem(price, wallet.money, spent)
	if not problem then
		change(player, wallet, -price)
		raft:SetAttribute("Spent", spent + price)
	end
	return problem
end

function Wallet.refund(player: Player, raft: Model, price: number)
	local wallet = wallets[player]
	if wallet then
		change(player, wallet, price)
		raft:SetAttribute("Spent", getSpent(raft) - price)
	end
end

function Wallet.refundAll(player: Player, raft: Model)
	Wallet.refund(player, raft, getSpent(raft))
end

function Wallet.join(player: Player)
	task.spawn(load, player)
end

-- Saves and forgets the money of a player who is leaving. Refund them first.
function Wallet.leave(player: Player)
	local wallet = wallets[player]
	if not wallet then
		return
	end
	wallets[player] = nil
	closing += 1
	save(player, wallet)
	closing -= 1
end

-- Waits for everyone who left to be saved, before the server shuts down.
function Wallet.waitForSaves()
	while closing > 0 do
		task.wait()
	end
end

return Wallet

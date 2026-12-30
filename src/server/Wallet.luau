--!strict
-- Every player's money: loading, spending, earning and saving it.
--
-- Clients see it as attributes on their Player: Money, Earned (what this round paid so
-- far) and MoneyUnsaved (set when it won't be saved). What they spent this round is
-- the Spent attribute of their raft, so it is gone when the raft is.
--
-- ProfileStore saves it, and lets only one server at a time use a player's data. Some of what
-- this relies on isn't in its docs: see .kiro/specs/saving-and-receipts before updating it.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.Config)
local MoneyRules = require(ReplicatedStorage.Shared.MoneyRules)
local ProfileStore = require(ServerScriptService.ProfileStore)
local ReceiptRules = require(ReplicatedStorage.Shared.ReceiptRules)

local STORE = if RunService:IsStudio() then "PlayersStudio" else "Players"
-- A server that crashed holds on to its players' data for about 45 seconds, so this has to be
-- longer.
local LOAD_SECONDS = 60
local RETRY_SECONDS = 10 -- between tries to save a purchase

-- What a payment is for, when the player should see it come in: see MoneyEffects.
export type Reason = "Damage" | "Shove" | "Survival"

type PlayerData = {
	money: number, -- whole dollars
	purchases: { string }, -- receipts that were paid out, oldest first: see ReceiptRules
}
type Profile = ProfileStore.Profile<PlayerData>

type Wallet = {
	data: PlayerData, -- the profile's, or a table that is never saved
	profile: Profile?, -- nil when the money is temporary, because it couldn't be loaded
	-- What was earned but doesn't make a dollar yet, for each reason, so that what players
	-- see coming in for one never has cents of another in it.
	fractions: { [string]: number },
}
local wallets: { [Player]: Wallet } = {}
local remotes = ReplicatedStorage.Shared.Remotes

local function newPlayerData(): PlayerData
	return { money = Config.Money.Start, purchases = {} }
end

local store = ProfileStore.New(STORE, newPlayerData() :: any) -- its types only take plain tables
local beforeLastSave: (player: Player) -> () = function() end

local Wallet = {}

local function getKey(player: Player): string
	return `User_{player.UserId}` -- Roblox can only delete a player's data if the ID is in the key
end

local function change(player: Player, wallet: Wallet, amount: number)
	wallet.data.money += amount
	player:SetAttribute("Money", wallet.data.money)
end

-- Waits up to `seconds`, or until `isDone` says to stop.
local function waitUntil(seconds: number, isDone: () -> boolean)
	local deadline = os.clock() + seconds
	while os.clock() < deadline and not isDone() do
		task.wait(0.1)
	end
end

-- Gives the player their wallet. Without a profile, the money in it is temporary.
local function open(player: Player, profile: Profile?)
	if not player.Parent then
		if profile then
			profile:EndSession()
		end
		return
	end

	if profile then
		profile:AddUserId(player.UserId)
		profile:Reconcile()
		profile.OnLastSave:Connect(function()
			beforeLastSave(player)
		end)
		profile.OnSessionEnd:Connect(function()
			wallets[player] = nil
			if player.Parent then
				player:Kick("This server can't save your money anymore. Please rejoin.")
			end
		end)
	else
		warn(`[float] {player.Name}'s money won't be saved, because it couldn't be loaded`)
	end
	local data = if profile then profile.Data else newPlayerData()
	local wallet: Wallet = { data = data, profile = profile, fractions = {} }
	wallets[player] = wallet
	change(player, wallet, 0)
	-- In Studio without access to data stores, ProfileStore only pretends to save.
	if not profile or ProfileStore.DataStoreState ~= "Access" then
		player:SetAttribute("MoneyUnsaved", true)
	end
end

local function load(player: Player)
	local loading = true
	-- ProfileStore only checks Cancel between tries, which can be 20 seconds apart, so this doesn't
	-- wait for it. Once Cancel returns true, StartSessionAsync never returns a profile.
	task.delay(LOAD_SECONDS, function()
		if loading then
			loading = false
			open(player, nil)
		end
	end)
	-- It errors if this server still has the data open from the player's last visit.
	local ok, result = pcall(function(): Profile?
		return store:StartSessionAsync(getKey(player), {
			Cancel = function()
				return not player.Parent or not loading
			end,
		})
	end)
	if not ok then
		warn(`[float] couldn't load {player.Name}'s money: {result}`)
	end
	-- Nothing may yield before the profile's events are connected, or its session could end unnoticed.
	if loading then
		loading = false
		open(player, if ok then result else nil)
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
	local problem = MoneyRules.problem(price, wallet.data.money, spent)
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

-- Saves and forgets the money of a player who is leaving.
function Wallet.leave(player: Player)
	local wallet = wallets[player]
	if wallet and wallet.profile then
		wallet.profile:EndSession() -- first, as the refund still needs the wallet
	end
	wallets[player] = nil
end

-- Sets what gives a player back what they spent on an unfinished raft. It runs right before
-- their data is saved for the last time, also when the server shuts down. It must not yield,
-- or the refund comes too late.
function Wallet.beforeLastSave(callback: (player: Player) -> ())
	beforeLastSave = callback
end

-- Gives the player money they bought, once for each purchase. Returns true only once that is
-- known to be saved, which can take a while.
function Wallet.redeem(player: Player, purchaseId: string, money: number): boolean
	while not wallets[player] do
		if not player.Parent then
			return false
		end
		task.wait()
	end
	local wallet = wallets[player]
	local profile = wallet.profile
	-- Without access to data stores, a save would look like it worked.
	if not profile or ProfileStore.DataStoreState ~= "Access" then
		return false
	end

	-- Nothing may yield between these two, or a save could have one without the other.
	if ReceiptRules.record(wallet.data.purchases, purchaseId) then
		change(player, wallet, money)
	end

	-- LastSavedData is a copy of what the data store has, so it only has the receipt after a save.
	local function isSaved(): boolean
		return ReceiptRules.has(profile.LastSavedData.purchases or {}, purchaseId)
	end
	while profile:IsActive() and not isSaved() do
		profile:Save()
		waitUntil(RETRY_SECONDS, function()
			return isSaved() or not profile:IsActive()
		end)
	end
	-- If the session ended meanwhile, its last save has the receipt too, but may not be done yet.
	waitUntil(RETRY_SECONDS, isSaved)
	return isSaved()
end

return Wallet

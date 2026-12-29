--!strict
-- The Weapons tab of the build panel: which gun the player is looking at, and buying and
-- selling it. BuildController decides when the tab is open.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BuildGui = require(script.Parent.BuildGui)
local Config = require(ReplicatedStorage.Shared.Config)
local GunRules = require(ReplicatedStorage.Shared.GunRules)

local remotes = ReplicatedStorage.Shared:WaitForChild("Remotes") :: any

local looking: string? = nil
local showProblem: (problem: string) -> ()

local WeaponShop = {}

function WeaponShop.look(id: string?)
	looking = id
	BuildGui.setGunSelected(id)
end

-- Buys the gun, or sells it if the player has it.
local function toggle(id: string)
	WeaponShop.look(id)
	local problem = remotes.ToggleGun:InvokeServer(id)
	if problem then
		showProblem(problem)
	end
end

-- The same for the gun the player is looking at, for gamepads.
function WeaponShop.toggleLooking()
	if looking then
		toggle(looking)
	end
end

function WeaponShop.cycle(by: number)
	WeaponShop.look(BuildGui.cycle(Config.Guns, looking, by))
end

function WeaponShop.describe(): string
	local def = if looking then GunRules.getDef(looking) else nil
	if not def then
		return "Pick a weapon to buy it, and again to sell it"
	end
	local rate = string.format("%.1f", 1 / def.cooldown):gsub("%.0$", "")
	if def.ball then
		local push = string.format("%.0f", GunRules.push(def.ball, Config.Balls.TypicalRaft))
		return `{def.name}: shoves a typical raft at {push} studs/s, {rate} shots a second, {def.magazine} balls`
	end
	if def.harpoon then
		return `{def.name}: sticks in a raft up to {def.range} studs away and yanks it toward you, {def.magazine + def.spare} harpoons`
	end
	local damage = if def.pellets > 1 then `{def.pellets} x {def.damage}` else `{def.damage}`
	local text = `{def.name}: {damage} damage, {rate} shots a second, {def.magazine} rounds`
	return if def.zoom then `{text}, {def.zoom}x scope` else text
end

-- `onProblem` gets the reason when the server turns something down.
function WeaponShop.start(onProblem: (problem: string) -> ())
	showProblem = onProblem
	BuildGui.createGunCards(toggle, WeaponShop.look)
end

return WeaponShop

--!strict
-- Decides who plays a round, and what they buy.

local Assume = require("./Assumptions")
local Config = require("../src/shared/Config")
local Match = require("./Match")
local Place = require("./Place")
local Raft = require("./Raft")

-- How someone splits their money: the share that goes to weapons.
export type Style = { name: string, weapons: number }

local LEAST = 0.6 -- of the best price they could pay; bots pick at random from there up
local MAX_GUNS = 3

local Bots = {}

Bots.Styles = {
	{ name = "Only raft", weapons = 0 },
	{ name = "Mostly raft", weapons = 0.25 },
	{ name = "Half and half", weapons = 0.5 },
	{ name = "Mostly weapons", weapons = 0.75 },
} :: { Style }

function Bots.pickSkill(): Assume.Skill
	local at = math.random()
	for _, name in { "Low", "Average", "High" } do
		at -= (Assume.Mix :: { [string]: number })[name]
		if at <= 0 then
			return Assume.Skills[name]
		end
	end
	return Assume.Skills.Average
end

-- Picks one of the things that cost at most this much, but not a much cheaper one.
local function pick<T>(things: { T }, money: number, getPrice: (T) -> number): T?
	local most = 0
	for _, thing in things do
		local price = getPrice(thing)
		if price <= money then
			most = math.max(most, price)
		end
	end
	local choices = {}
	for _, thing in things do
		local price = getPrice(thing)
		if price <= money and price >= most * LEAST then
			table.insert(choices, thing)
		end
	end
	return if #choices > 0 then choices[math.random(#choices)] else nil
end

-- Buys a raft and weapons for up to this much. Bots only pick rafts they have time to build. Returns
-- what they play with and what it cost.
function Bots.buy(money: number, style: Style, skill: Assume.Skill): (Match.Entrant, number)
	money = math.min(money, Config.Money.MaxSpend)
	local buildSeconds = Config.Round.BuildSeconds - (if style.weapons > 0 then Assume.SecondsPerGun else 0)
	local plans, cheapest = {}, Place.Rafts[1]
	for _, plan in Place.Rafts do
		if #plan.parts * skill.secondsPerPart <= buildSeconds then
			table.insert(plans, plan)
		end
		if Raft.getPrice(plan) < Raft.getPrice(cheapest) then
			cheapest = plan
		end
	end
	local plan = pick(plans, money * (1 - style.weapons), Raft.getPrice) or cheapest
	local spent = Raft.getPrice(plan)

	local guns: { Config.GunDef } = {}
	while style.weapons > 0 and #guns < MAX_GUNS do
		local rest = {}
		for _, def in Config.Guns do
			if not table.find(guns, def) then
				table.insert(rest, def)
			end
		end
		local gun = pick(rest, money - spent, function(def)
			return def.price
		end)
		if not gun or #plan.parts * skill.secondsPerPart + #guns * Assume.SecondsPerGun > Config.Round.BuildSeconds then
			break
		end
		table.insert(guns, gun)
		spent += gun.price
	end
	table.sort(guns, function(a, b)
		return a.price > b.price
	end)
	return { skill = skill, plan = plan, guns = guns }, spent
end

-- Puts a list in random order, as some rooms are in the middle of the arena.
function Bots.shuffle<T>(list: { T }): { T }
	for i = #list, 2, -1 do
		local j = math.random(i)
		list[i], list[j] = list[j], list[i]
	end
	return list
end

return Bots

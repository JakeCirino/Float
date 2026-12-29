--!strict
-- What each weapon earns when it is used.

local Assume = require("../Assumptions")
local Bots = require("../Bots")
local Config = require("../../src/shared/Config")
local Match = require("../Match")
local Place = require("../Place")
local Raft = require("../Raft")
local Report = require("../Report")

-- A weapon is worth a look when what it earns back of its price is this far from the middle one,
-- as a factor.
local ODD = 1.5

type Use = { pay: Report.Mean, hits: number, pellets: number, shots: number, damage: Report.Mean, destroyed: Report.Mean }

local function newUse(): Use
	return { pay = Report.mean(), hits = 0, pellets = 0, shots = 0, damage = Report.mean(), destroyed = Report.mean() }
end

local function count(use: Use, result: Match.GunResult)
	use.pay:add(result.pay)
	use.damage:add(result.damage)
	use.destroyed:add(result.destroyed)
	use.hits += result.hits
	use.pellets += result.pellets
	use.shots += result.shots
end

local function getRaft(): Place.RaftPlan
	return Place.Rafts[math.random(#Place.Rafts)]
end

-- One armed player among 11 who can't shoot back, for a whole flood.
local function useAlone(def: Config.GunDef, skill: Assume.Skill, rounds: number): Use
	local use = newUse()
	for round = 1, rounds do
		math.randomseed(round)
		local entrants: { Match.Entrant } = {}
		for i = 1, #Place.Rooms do
			entrants[i] = { skill = skill, plan = getRaft(), guns = {} }
		end
		local shooter = math.random(#entrants)
		entrants[shooter].guns = { def }
		count(use, Match.run(entrants, round)[shooter].guns[def.id])
	end
	return use
end

-- Everyone has one weapon, and every weapon is in as many rounds. Returns what they did by id.
local function useInRounds(options: Report.Options): { [string]: Use }
	local uses: { [string]: Use } = {}
	for _, def in Config.Guns do
		uses[def.id] = newUse()
	end
	local deck: { Config.GunDef } = {}
	for round = 1, options.rounds * 2 do
		math.randomseed(round)
		local entrants: { Match.Entrant } = {}
		for i = 1, options.players do
			if #deck == 0 then
				deck = Bots.shuffle(table.clone(Config.Guns))
			end
			entrants[i] = { skill = Bots.pickSkill(), plan = getRaft(), guns = { table.remove(deck) :: Config.GunDef } }
		end
		for _, result in Match.run(entrants, round) do
			for id, gun in result.guns do
				count(uses[id], gun)
			end
		end
	end
	return uses
end

return function(options: Report.Options): { Report.Table }
	Raft.forget()
	local inRounds = useInRounds(options)
	local pay, usage, back = {}, {}, {}
	for _, def in Config.Guns do
		local low = useAlone(def, Assume.Skills.Low, options.rounds // 3)
		local average = useAlone(def, Assume.Skills.Average, options.rounds // 3)
		local high = useAlone(def, Assume.Skills.High, options.rounds // 3)
		local real = inRounds[def.id]
		local share = real.pay:get() / def.price
		table.insert(back, share)
		table.insert(pay, {
			def.name, def.price, low.pay:get(), average.pay:get(), high.pay:get(),
			real.pay:get(), share, real.pay:get() - def.price,
		})
		local shots = average.shots / average.pay.count
		table.insert(usage, {
			def.name, average.hits / average.pellets, shots, average.pay:get() / shots, average.pay:get() / shots * def.magazine,
			average.pay:get() / Config.Round.FloodSeconds * 60, average.damage:get(), average.destroyed:get(),
		})
	end

	local sorted = table.clone(back)
	table.sort(sorted)
	local middle = sorted[(#sorted + 1) // 2]
	local notes = {
		"A flood of shooting: nobody shoots back, so it is about the most that a player of that skill makes.",
		`In a round: {options.players} players of mixed skill, each on a random raft with one random weapon. They sink, too.`,
		"Net leaves out what the weapon does for winning, which pays " .. Report.money(Config.Money.Win) .. ".",
	}
	for i, def in Config.Guns do
		if back[i] > middle * ODD then
			table.insert(notes, `LOOK: {def.name} earns back {Report.percent(back[i])} of its price, against {Report.percent(middle)} for the middle weapon.`)
		elseif back[i] < middle / ODD then
			table.insert(notes, `LOOK: {def.name} earns back only {Report.percent(back[i])} of its price, against {Report.percent(middle)} for the middle weapon.`)
		end
	end
	return {
		{
			title = "What a weapon earns per round, on average",
			columns = {
				{ name = "Weapon" },
				{ name = "Price", format = "money" },
				{ name = "Flood, low skill", format = "money" },
				{ name = "Average", format = "money" },
				{ name = "High", format = "money" },
				{ name = "In a round", format = "money" },
				{ name = "Of its price", format = "percent" },
				{ name = "Net", format = "money" },
			},
			rows = pay,
			notes = notes,
		},
		{
			title = "How it gets there: a flood of shooting with average skill",
			columns = {
				{ name = "Weapon" },
				{ name = "Hits", format = "percent" },
				{ name = "Shots", format = "whole" },
				{ name = "Per shot", format = "hundredths" },
				{ name = "Per magazine", format = "money" },
				{ name = "Per minute", format = "money" },
				{ name = "Damage", format = "whole" },
				{ name = "Parts destroyed", format = "tenths" },
			},
			rows = usage,
		},
	}
end

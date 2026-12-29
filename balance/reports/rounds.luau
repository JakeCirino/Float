--!strict
-- Whether spending on the raft or on weapons wins, with every way of splitting the money in the same
-- rounds.

local Bots = require("../Bots")
local Config = require("../../src/shared/Config")
local Match = require("../Match")
local Report = require("../Report")

local MONEY = { 500, 800, 1300, 2000 } -- to try, besides the --money given
local ODD = 1.4 -- a way that wins this many times its fair share is worth a look

type Tally = {
	raft: Report.Mean, weapons: Report.Mean, survived: Report.Mean, alive: Report.Mean, won: Report.Mean,
	earned: Report.Mean, net: Report.Mean, partsLost: Report.Mean,
}

-- Plays the rounds and adds them up by style, along with how often there was a winner.
local function play(options: Report.Options, money: number): ({ [string]: Tally }, number)
	local tallies: { [string]: Tally } = {}
	for _, style in Bots.Styles do
		tallies[style.name] = {
			raft = Report.mean(), weapons = Report.mean(), survived = Report.mean(), alive = Report.mean(),
			won = Report.mean(), earned = Report.mean(), net = Report.mean(), partsLost = Report.mean(),
		}
	end
	local decided = 0
	for round = 1, options.rounds do
		math.randomseed(round)
		local styles = {}
		for i = 1, options.players do
			styles[i] = Bots.Styles[(i + round) % #Bots.Styles + 1]
		end
		Bots.shuffle(styles)
		local entrants, spent = {}, {}
		for i, style in styles do
			entrants[i], spent[i] = Bots.buy(money, style, Bots.pickSkill())
		end
		for i, result in Match.run(entrants, round) do
			local tally = tallies[styles[i].name]
			local weapons = 0
			for _, gun in result.entrant.guns do
				weapons += gun.price
			end
			local pay = result.pay
			local earned = Config.Money.PerRound + pay.Survival + pay.Damage + pay.Shove + pay.Win
			tally.raft:add(spent[i] - weapons)
			tally.weapons:add(weapons)
			tally.survived:add(result.survived)
			tally.alive:add(if result.alive then 1 else 0)
			tally.won:add(if result.won then 1 else 0)
			tally.earned:add(earned)
			tally.net:add(earned - spent[i])
			tally.partsLost:add(result.partsLost)
			decided += if result.won then 1 else 0
		end
	end
	return tallies, decided / options.rounds
end

return function(options: Report.Options): { Report.Table }
	local tallies, decided = play(options, options.money)
	local rows, notes = {}, {}
	local all = Report.mean()
	for _, tally in tallies do
		all:add(tally.alive:get())
	end
	for _, style in Bots.Styles do
		local tally = tallies[style.name]
		table.insert(rows, {
			style.name, tally.raft:get(), tally.weapons:get(), tally.survived:get(), tally.partsLost:get(),
			tally.alive:get(), tally.won:get(), tally.earned:get(), tally.net:get(),
		})
	end
	table.insert(notes, `{Report.percent(decided)} of the rounds had a last one alive. In the others, time ran out or nobody was left.`)
	table.insert(notes, `Alive and won are within {string.format("%.0f", Report.margin(0.5, options.rounds * options.players / #Bots.Styles) * 100)} points, 19 times out of 20.`)
	for _, style in Bots.Styles do
		local alive = tallies[style.name].alive:get()
		if alive > all:get() * ODD then
			table.insert(notes, `LOOK: "{style.name}" survives {Report.percent(alive)} of rounds, against {Report.percent(all:get())} for everyone.`)
		elseif alive * ODD < all:get() then
			table.insert(notes, `LOOK: "{style.name}" survives only {Report.percent(alive)} of rounds, against {Report.percent(all:get())} for everyone.`)
		end
	end

	local columns: { Report.Column } = { { name = "Alive at the end" } }
	local byMoney: { { any } } = {}
	for i, style in Bots.Styles do
		byMoney[i] = { style.name }
	end
	for _, money in MONEY do
		table.insert(columns, { name = `with {Report.money(money)}`, format = "percent" })
		local result = play(options, money)
		for i, style in Bots.Styles do
			table.insert(byMoney[i], result[style.name].alive:get())
		end
	end
	return {
		{
			title = `Raft or weapons: {options.players} players with {Report.money(options.money)} each ({options.rounds} rounds)`,
			columns = {
				{ name = "Spends on" },
				{ name = "Raft", format = "money" },
				{ name = "Weapons", format = "money" },
				{ name = "Lasts, s", format = "whole" },
				{ name = "Parts lost", format = "tenths" },
				{ name = "Alive at the end", format = "percent" },
				{ name = "Won", format = "percent" },
				{ name = "Earned", format = "money" },
				{ name = "Earned - spent", format = "money" },
			},
			rows = rows,
			notes = notes,
		},
		{ title = "The same, by how much everyone has to spend", columns = columns, rows = byMoney },
	}
end

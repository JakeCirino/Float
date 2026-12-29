--!strict
-- How rich players get when they keep playing, by how they spend.

local Bots = require("../Bots")
local Config = require("../../src/shared/Config")
local Match = require("../Match")
local Report = require("../Report")

local LENGTH = 15 -- rounds in a row
local SHOWN = { 1, 2, 3, 5, 10, 15 }
local HABITS = {
	{ name = "spends it all", share = 1 },
	{ name = "saves half", share = 0.5 },
}

type Player = { style: Bots.Style, habit: number, money: number }

return function(options: Report.Options): { Report.Table }
	local kinds, names = {}, {}
	for h, habit in HABITS do
		for _, style in Bots.Styles do
			table.insert(kinds, { style = style, habit = h })
			table.insert(names, `{style.name}, {habit.name}`)
		end
	end
	local before: { { Report.Mean } } = {} -- money when building starts, by kind and round
	local spending, earning, rich = {}, {}, {}
	for k in kinds do
		before[k] = {}
		for round = 1, LENGTH do
			before[k][round] = Report.mean()
		end
		spending[k], earning[k], rich[k] = Report.mean(), Report.mean(), Report.mean()
	end

	local sessions = math.max(options.rounds // 5, 10)
	for session = 1, sessions do
		math.randomseed(session)
		local players: { Player } = {}
		local kindOf = {}
		local skills = {}
		for i = 1, options.players do
			local k = (i + session * options.players) % #kinds + 1
			kindOf[i] = k
			players[i] = { style = kinds[k].style, habit = kinds[k].habit, money = Config.Money.Start }
			skills[i] = Bots.pickSkill()
		end
		for round = 1, LENGTH do
			math.randomseed(session * 1000 + round)
			local entrants, seats = {}, {}
			for i = 1, #players do
				seats[i] = i
			end
			Bots.shuffle(seats)
			for seat, i in seats do
				local player, k = players[i], kindOf[i]
				player.money += Config.Money.PerRound
				before[k][round]:add(player.money)
				-- Nobody saves on the raft they need: the cheapest one and a pistol.
				local budget = math.max(player.money * HABITS[player.habit].share, math.min(player.money, Config.Money.PerRound))
				local entrant, spent = Bots.buy(budget, player.style, skills[i])
				entrants[seat] = entrant
				player.money -= spent
				spending[k]:add(spent)
			end
			for seat, result in Match.run(entrants, session * 1000 + round) do
				local i = seats[seat]
				local earned = result.pay.Survival + result.pay.Damage + result.pay.Shove + result.pay.Win
				players[i].money += earned
				earning[kindOf[i]]:add(earned + Config.Money.PerRound)
			end
		end
		for i, player in players do
			rich[kindOf[i]]:add(if player.money + Config.Money.PerRound >= Config.Money.MaxSpend then 1 else 0)
		end
	end

	local columns: { Report.Column } = {
		{ name = "Player" },
		{ name = "Earns a round", format = "money" },
		{ name = "Spends a round", format = "money" },
	}
	for _, round in SHOWN do
		table.insert(columns, { name = `Round {round}`, format = "money" })
	end
	table.insert(columns, { name = `Can spend {Report.money(Config.Money.MaxSpend)}`, format = "percent" })
	local rows = {}
	for k, name in names do
		local row: { any } = { name, earning[k]:get(), spending[k]:get() }
		for _, round in SHOWN do
			table.insert(row, before[k][round]:get())
		end
		table.insert(row, rich[k]:get())
		table.insert(rows, row)
	end
	return {
		{
			title = `Money when building starts, over {LENGTH} rounds in a row ({sessions} times {options.players} players)`,
			columns = columns,
			rows = rows,
			notes = {
				"The last column is how many could spend the most that a round allows, by the end.",
				`Bots only build what they have time for in {Config.Round.BuildSeconds} seconds, so rich ones can't spend everything.`,
			},
		},
	}
end

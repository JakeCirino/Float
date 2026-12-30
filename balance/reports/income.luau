--!strict
-- What a round pays without hitting anything, and how much of real income that is.

local Bots = require("../Bots")
local Config = require("../../src/shared/Config")
local Match = require("../Match")
local Report = require("../Report")

local Money = Config.Money

local function getSetupSeconds(): number
	return Config.Round.LobbySeconds + Config.Round.BuildSeconds
end

local function byTime(): Report.Table
	local rows = {}
	for _, share in { 0.25, 0.5, 0.75, 1 } do
		local seconds = Config.Round.FloodSeconds * share
		local pay = Money.PerRound + seconds * Money.PerSecond
		local minutes = (getSetupSeconds() + seconds) / 60
		table.insert(rows, { `{Report.whole(seconds)} s`, Money.PerRound, seconds * Money.PerSecond, pay, pay / minutes, pay + Money.Win })
	end
	return {
		title = "Passive income by how long someone lasts (from the config alone)",
		columns = {
			{ name = "Lasts" },
			{ name = "Playing", format = "money" },
			{ name = "Surviving", format = "money" },
			{ name = "Passive", format = "money" },
			{ name = "Per minute", format = "money" },
			{ name = "If they win", format = "money" },
		},
		rows = rows,
		notes = { "Per minute counts the lobby and building too, and assumes that the round ends when they do." },
	}
end

local function byPlayers(options: Report.Options): Report.Table
	local rows = {}
	for _, players in { 2, 4, 8, 12, 16 } do
		local survival, damage, shove, win = Report.mean(), Report.mean(), Report.mean(), Report.mean()
		local survived, minutes, decided = Report.mean(), Report.mean(), Report.mean()
		for round = 1, options.rounds do
			math.randomseed(round)
			local entrants = {}
			for i = 1, players do
				entrants[i] = Bots.buy(options.money, Bots.Styles[math.random(#Bots.Styles)], Bots.pickSkill())
			end
			local longest, won = 0, false
			for _, result in Match.run(entrants, round) do
				survival:add(result.pay.Survival)
				damage:add(result.pay.Damage)
				shove:add(result.pay.Shove)
				win:add(result.pay.Win)
				survived:add(result.survived)
				longest = math.max(longest, result.survived)
				won = won or result.won
			end
			minutes:add((getSetupSeconds() + longest) / 60)
			decided:add(if won then 1 else 0)
		end
		local passive = Money.PerRound + survival:get()
		local total = passive + damage:get() + shove:get() + win:get()
		table.insert(rows, {
			players, survived:get(), decided:get(), passive, damage:get(), shove:get(), win:get(), total,
			passive / total, total / minutes:get(),
		})
	end
	return {
		title = `What a round pays, on average over everyone ({options.rounds} rounds each, {Report.money(options.money)} to spend)`,
		columns = {
			{ name = "Players", format = "whole" },
			{ name = "Lasts, s", format = "whole" },
			{ name = "Has a winner", format = "percent" },
			{ name = "Passive", format = "money" },
			{ name = "Damage", format = "money" },
			{ name = "Shoves", format = "money" },
			{ name = "Winning", format = "money" },
			{ name = "Total", format = "money" },
			{ name = "Passive share", format = "percent" },
			{ name = "Per minute", format = "money" },
		},
		rows = rows,
		notes = { "Damage and shoves include everyone who bought no weapons." },
	}
end

return function(options: Report.Options): { Report.Table }
	return { byTime(), byPlayers(options) }
end

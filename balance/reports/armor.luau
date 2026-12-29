--!strict
-- What armor is worth: puts a wall of each tough part around the same raft, and sees how much longer
-- its owner stays dry under fire.

local Assume = require("../Assumptions")
local Config = require("../../src/shared/Config")
local GunRules = require("../../src/shared/GunRules")
local Match = require("../Match")
local Place = require("../Place")
local Raft = require("../Raft")
local Report = require("../Report")

local TOUGH = 90 -- health a part needs to be tried
local ATTACKERS, WEAPON = 3, "M4A4" -- of average skill
local HALF = 6 -- studs from the middle of the raft to its sides
local LONGEST = 18 -- studs of wall on each side that still fit in a build area

-- A square of four Dock Floats.
local CORE: { { any } } = {
	{ "DockFloat", -3, 0, -3, "+X+Y" },
	{ "DockFloat", 3, 0, -3, "+X+Y" },
	{ "DockFloat", -3, 0, 3, "+X+Y" },
	{ "DockFloat", 3, 0, 3, "+X+Y" },
}
local BOTTOM = -1 -- of the floats

-- Stands a part along each side, against the floats and level with their bottom: upright as in the
-- shop, or on its edge if it is flat. Each side starts at a corner and may stick out past the next
-- one, so there are no holes. Uses fewer if the floats can't carry that many.
local function surround(def: Config.RaftPartDef): (Place.RaftPlan?, number)
	local size = def.size
	local flat = size[2] < size[1] and size[2] < size[3]
	local out = if flat then 2 elseif size[1] < size[3] then 1 else 3
	local long = if not flat then 4 - out elseif size[1] >= size[3] then 1 else 3
	local tall = 6 - out - long
	local most = math.max(math.min(math.ceil((HALF * 2 - 1) / size[long]), LONGEST // size[long]), 1)
	for each = most, 1, -1 do
		if 2 * math.max(HALF + size[out], each * size[long] - HALF) > Config.Build.MaxRaftSize[1] then
			continue
		end
		local parts = table.clone(CORE)
		for side = 0, 3 do
			local onX, sign = side % 2 == 0, if side < 2 then 1 else -1
			local outward = (if sign > 0 then "+" else "-") .. (if onX then "X" else "Z")
			local points = { [out] = outward, [tall] = "+Y", [long] = if onX then "+Z" else "+X" }
			local away = (HALF + size[out] / 2) * sign
			-- Turning the same way round at every corner keeps the walls out of each other.
			local from = if onX then sign else -sign
			for i = 1, each do
				local slide = from * (HALF - (i - 0.5) * size[long])
				table.insert(parts, {
					def.id,
					if onX then away else slide,
					BOTTOM + size[tall] / 2,
					if onX then slide else away,
					points[1] .. points[2],
				})
			end
		end
		local plan = { name = `Dock Floats and {def.name}`, parts = parts }
		local _, spot = Raft.create(plan, 0, 0, 0)
		if spot then
			return plan, each * 4
		end
	end
	return nil, 0
end

-- Average seconds that the owner stands on their raft, and what the attackers make.
local function defend(plan: Place.RaftPlan, rounds: number): (number, number)
	local dry, pay = Report.mean(), Report.mean()
	local gun = GunRules.getDef(WEAPON) :: Config.GunDef
	for round = 1, rounds do
		local entrants: { Match.Entrant } = { { skill = Assume.Skills.Average, plan = plan, guns = {} } }
		for i = 1, ATTACKERS do
			entrants[i + 1] = { skill = Assume.Skills.Average, plan = { name = "Attacker", parts = CORE }, guns = { gun }, enemy = 1 }
		end
		local results = Match.run(entrants, round)
		dry:add(results[1].dry)
		for i = 1, ATTACKERS do
			pay:add(results[i + 1].pay.Damage)
		end
	end
	return dry:get(), pay:get() * ATTACKERS
end

return function(options: Report.Options): { Report.Table }
	local rounds = options.rounds // 3
	local core = { name = "Dock Floats", parts = CORE }
	local bare, barePay = defend(core, rounds)
	local rows: { { any } } = { { "Nothing", 0, 0, 0, bare, 0, false, barePay } }
	local found: { { any } } = {}
	local sunk = {}
	for _, def in Config.RaftParts do
		if def.health < TOUGH then
			continue
		end
		local plan, count = surround(def)
		if not plan then
			table.insert(sunk, def.name)
			continue
		end
		local dry, pay = defend(plan, rounds)
		local cost = count * def.price
		table.insert(found, { def.name, count, cost, count * def.health, dry, dry - bare, (dry - bare) / cost * 100, pay })
	end
	table.sort(found, function(a, b)
		return a[7] > b[7]
	end)
	table.move(found, 1, #found, 2, rows)
	local notes = {
		`The raft is four Dock Floats, for {Report.money(Raft.getPrice(core))}. {ATTACKERS} players of average skill shoot it with an {WEAPON} each.`,
		`A flood is {Config.Round.FloodSeconds} seconds, so nothing lasts longer.`,
		"Walls stand against all four sides, or as much of them as the floats can carry. The best seconds per $100 come first.",
	}
	if #sunk > 0 then
		table.insert(notes, "Too big or too heavy for this raft: " .. table.concat(sunk, ", ") .. ".")
	end
	return {
		{
			title = `What a wall around a raft is worth ({rounds} rounds each)`,
			columns = {
				{ name = "Wall" },
				{ name = "Parts", format = "whole" },
				{ name = "Cost", format = "money" },
				{ name = "Health", format = "whole" },
				{ name = "Stays dry, s", format = "tenths" },
				{ name = "Gained, s", format = "tenths" },
				{ name = "Per $100", format = "tenths" },
				{ name = "Attackers make", format = "money" },
			},
			rows = rows,
			notes = notes,
		},
	}
end

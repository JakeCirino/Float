--!strict
-- What raft parts cost next to what they do: lift, health, and health that needs floats to carry it.

local Config = require("../../src/shared/Config")
local Floatability = require("../../src/shared/Floatability")
local GunRules = require("../../src/shared/GunRules")
local GunState = require("../../src/shared/GunState")
local Report = require("../Report")

-- How .kiro/specs/raft-props set the prices, in dollars.
local PER_LIFT, PER_HEALTH, PER_WEIGHT = 2, 0.25, 1
local ODD = 1.35 -- a part this many times over or under that is worth a look
local FEW_DOLLARS = 10 -- but not for a difference this small, as prices are rounded to 5
local GREAT = 25 -- the lift of parts that people buy to float

local REFERENCE = "M4A4" -- shoots at the parts

-- What a point of lift costs: the middle one of the parts that people buy for it.
local function getLiftPrice(): number
	local prices = {}
	for _, def in Config.RaftParts do
		local lift = Floatability.ofPart(def)
		if lift >= GREAT then
			table.insert(prices, def.price / lift)
		end
	end
	table.sort(prices)
	return prices[(#prices + 1) // 2]
end

-- Seconds of shooting to destroy this much health if every shot hits, reloads included.
local function getSeconds(gun: Config.GunDef, health: number): number
	local shots = math.ceil(health / GunRules.damagePerShot(gun))
	local reloads = (shots - 1) // gun.magazine
	return (shots - 1) * gun.cooldown + reloads * (GunState.reloadSeconds(gun, gun.magazine) - gun.cooldown)
end

return function(_options: Report.Options): { Report.Table }
	local gun = GunRules.getDef(REFERENCE) :: Config.GunDef
	local liftPrice = getLiftPrice()
	local rows, high, low = {}, {}, {}
	local closest, closestShare = "", 0
	for _, def in Config.RaftParts do
		local lift = Floatability.ofPart(def)
		local worth = def.health * PER_HEALTH + (if lift > 0 then lift * PER_LIFT else lift * PER_WEIGHT)
		local full = def.price + math.max(-lift, 0) * liftPrice
		local pay = def.health * Config.Money.PerHealth
		table.insert(rows, {
			def.name, def.price, lift, def.health,
			if lift > 0 then def.price / lift else false,
			def.health / def.price, full, def.health / full,
			def.price / math.max(worth, 1), getSeconds(gun, def.health), pay / def.price,
		})
		if pay / def.price > closestShare then
			closest, closestShare = def.name, pay / def.price
		end
		if math.abs(def.price - worth) > FEW_DOLLARS then
			local line = `{def.name} {Report.money(def.price)} (formula: {Report.money(worth)})`
			if def.price > worth * ODD then
				table.insert(high, line)
			elseif def.price * ODD < worth then
				table.insert(low, line)
			end
		end
	end
	local notes = {
		`Lift is the weight a part can carry. A point of it costs {string.format("$%.2f", liftPrice)}: the middle one of the parts with {GREAT} or more.`,
		"Full price adds the lift it takes to carry parts that sink.",
		"Of formula is the price over what the formula in .kiro/specs/raft-props makes it.",
		`Lasts is under fire from one {gun.name} that never misses. Pays is what destroying it earns, as a share of its price: over 100% friends could farm it.`,
		`{closest} comes closest to that, at {Report.percent(closestShare)}.`,
	}
	if #high > 0 then
		table.insert(notes, "LOOK, pricey: " .. table.concat(high, ", ") .. ".")
	end
	if #low > 0 then
		table.insert(notes, "LOOK, cheap: " .. table.concat(low, ", ") .. ".")
	end
	return {
		{
			title = "Raft parts: cost, lift and health",
			columns = {
				{ name = "Part" },
				{ name = "Price", format = "money" },
				{ name = "Lift", format = "whole" },
				{ name = "Health", format = "whole" },
				{ name = "$ per lift", format = "hundredths" },
				{ name = "Health per $", format = "tenths" },
				{ name = "Full price", format = "money" },
				{ name = "Health per full $", format = "tenths" },
				{ name = "Of formula", format = "percent" },
				{ name = "Lasts, s", format = "tenths" },
				{ name = "Pays", format = "percent" },
			},
			rows = rows,
			notes = notes,
		},
	}
end

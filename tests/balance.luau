--!strict
-- Run with: lune run tests/balance
-- Checks the simulator in balance/ against what was measured in Studio, not the game's balance.
local Assume = require("../balance/Assumptions")
local Config = require("../src/shared/Config")
local GunRules = require("../src/shared/GunRules")
local Match = require("../balance/Match")
local Place = require("../balance/Place")
local Raft = require("../balance/Raft")

local plans: { [string]: Place.RaftPlan } = {}
for _, plan in Place.Rafts do
	plans[plan.name] = plan
end

-- Rafts afloat in the test pool on 2026-12-28 with nobody on them: weight, and how far the center
-- of it was over the water, averaged over the waves.
local afloat = {
	["Bathroom Break"] = { 66.0, 0.67 },
	["Couch Surfer"] = { 127.1, 0.73 },
	["Game Night"] = { 355.2, 2.07 },
	["Kitchen Nightmare"] = { 240.3, 1.28 },
	["Last Resort"] = { 31.4, 0.58 },
	["Out of Office"] = { 217.9, 1.09 },
	["Spa Day"] = { 117.9, 0.01 },
	["Spring Break"] = { 24.0, 0.86 },
}
local compared = 0
for name, measured in afloat do
	local raft, spot = Raft.create(plans[name], 0, 0, 0)
	assert(spot, `{name}: someone should be able to stand on it`)
	local piece = raft.pieces[1]
	Raft.leave(piece, spot)
	-- A raft with another weight has parts that were tuned since, so it can't be compared.
	if math.abs(piece.mass - measured[1]) < 0.1 then
		compared += 1
		assert(math.abs(piece.height - measured[2]) < 0.1, `{name} floats at {piece.height}, not {measured[2]}`)
	end
end

-- Losing one of its six Dock Floats turned Game Night over, 2.3 studs under water.
local raft = Raft.create(plans["Game Night"], 0, 0, 0)
Raft.lose(raft, raft.parts[2])
local body = Raft.getBody(raft)
if math.abs(355.2 - 18 - (body and body.mass or 0)) < 0.1 then
	assert(body and body.height < -1.5, "losing a corner should capsize a top-heavy raft")
end

-- What someone earns has to be what the rules pay for what they did, and never more than they can
-- shoot. The same seed plays the same round.
local function play(seed: number): { Match.Result }
	math.randomseed(seed)
	local entrants: { Match.Entrant } = {}
	for i = 1, #Place.Rooms do
		local plan = Place.Rafts[math.random(#Place.Rafts)]
		entrants[i] = { skill = Assume.Skills.Average, plan = plan, guns = { Config.Guns[(i + seed) % #Config.Guns + 1] } }
	end
	return Match.run(entrants, seed)
end
for seed = 1, 20 do
	local again = play(seed)
	for i, result in play(seed) do
		local pay = result.pay
		assert(pay.Damage == again[i].pay.Damage and result.survived == again[i].survived, "a seed should always play the same")
		assert(result.survived <= Config.Round.FloodSeconds + 0.2 and result.dry <= result.survived + 0.2)
		assert(math.abs(pay.Survival - result.survived * Config.Money.PerSecond) < 0.5, "surviving should pay by the second")
		for id, gun in result.guns do
			local def = GunRules.getDef(id) :: Config.GunDef
			assert(gun.shots <= def.magazine + def.spare, `{id} shot more than it has`)
			assert(gun.hits <= gun.pellets and gun.damage <= gun.hits * def.damage)
			if GunRules.isShover(def) then
				assert(gun.damage == 0 and gun.pay <= gun.hits * (def.pay or 0) + 1e-6, `{id} should pay by the hit`)
				assert(math.abs(gun.pay - pay.Shove) < 1e-6)
			else
				assert(math.abs(gun.pay - gun.damage * Config.Money.PerHealth) < 1e-6, `{id} should pay by damage`)
				assert(math.abs(gun.pay - pay.Damage) < 1e-6)
			end
		end
	end
end

-- One magazine of each launcher at 25 studs, on average over the six rafts it was measured on. See
-- .kiro/specs/ball-launchers/design.md.
local measuredPay = { BeachBallLauncher = 40, DodgeballLauncher = 34, BowlingBallLauncher = 56 }
local perShove = 0.04 -- times weight times studs, which is what shoves paid when it was measured
local rooms, wallsX, wallsZ, spares = Place.Rooms, Place.WallsX, Place.WallsZ, {}
Place.Rooms, Place.WallsX, Place.WallsZ = { { 0, 0 }, { 25, 0 } }, { 1e4 }, { 1e4 }
local flood, knockedOff = table.clone(Config.Round), Assume.KnockedOff
Config.Round.RiseSeconds, Config.Round.FloodSeconds, Assume.KnockedOff = 0.1, 12, 0
local steady = table.clone(Assume.Skills.High)
steady.firing, steady.aimsAtFloats = 1, 0
for id, expected in measuredPay do
	local def = GunRules.getDef(id) :: Config.GunDef
	spares[def], def.spare = def.spare, 0
	local total, count = 0, 0
	for _, name in { "Spa Day", "Dumpster Fire", "Out of Office", "Main Stage", "Cargo Cult", "Dock Fortress" } do
		for seed = 1, 20 do
			local shooter = { skill = steady, plan = plans["Couch Surfer"], guns = { def } }
			total += Match.run({ shooter, { skill = steady, plan = plans[name], guns = {} } }, seed)[1].guns[id].moved
			count += 1
		end
	end
	local pay = total / count * perShove
	assert(math.abs(pay / expected - 1) < 0.35, `a magazine of {def.name} would have paid {pay}, but {expected} was measured`)
end

-- One pull of the harpoon gun: weight of the raft, and studs it moved. See
-- .kiro/specs/harpoon-gun/design.md. Some rafts have fewer parts here than in the place, so only
-- those of about the same weight are compared.
local pulled = { ["Spa Day"] = { 118, 13.3 }, ["Couch Surfer"] = { 127, 11.5 }, ["Dumpster Fire"] = { 168, 10.5 }, ["Cargo Cult"] = { 427, 5.4 }, ["Dock Fortress"] = { 450, 5.8 } }
local harpoonGun = GunRules.getDef("HarpoonGun") :: Config.GunDef
spares[harpoonGun], harpoonGun.spare = harpoonGun.spare, 0
if harpoonGun.harpoon.pull == 8000 and harpoonGun.harpoon.pullSeconds == 1 then -- as when it was measured
	for name, measured in pulled do
		local weight, studs = Raft.create(plans[name], 0, 0, 0).pieces[1].mass, measured[2]
		if math.abs(weight / measured[1] - 1) > 0.1 then
			continue
		end
		local shooter = { skill = steady, plan = plans["Bathroom Break"], guns = { harpoonGun } }
		local total, hits = 0, 0
		for seed = 1, 20 do
			local result = Match.run({ shooter, { skill = steady, plan = plans[name], guns = {} } }, seed)[1]
			total += result.guns.HarpoonGun.moved
			hits += result.guns.HarpoonGun.hits
		end
		local moved = total / hits / weight
		assert(math.abs(moved / studs - 1) < 0.35, `a pull moves {name} by {moved} studs, but {studs} was measured`)
	end
end
for def, spare in spares do
	def.spare = spare
end
Config.Round.RiseSeconds, Config.Round.FloodSeconds, Assume.KnockedOff = flood.RiseSeconds, flood.FloodSeconds, knockedOff
Place.Rooms, Place.WallsX, Place.WallsZ = rooms, wallsX, wallsZ

-- Every report should work with whatever is in the config.
local reports = {
	require("../balance/reports/income"),
	require("../balance/reports/guns"),
	require("../balance/reports/parts"),
	require("../balance/reports/armor"),
	require("../balance/reports/rounds"),
	require("../balance/reports/economy"),
}
for _, report in reports do
	for _, result in report({ rounds = 30, players = 12, money = 800 }) do
		assert(#result.rows > 0, `{result.title}: nothing in it`)
		for _, row in result.rows do
			assert(#row == #result.columns, `{result.title}: {row[1]} has {#row} cells for {#result.columns} columns`)
		end
	end
end

print(`balance: {compared} of 8 rafts float as measured, OK`)

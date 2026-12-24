--!strict
-- Run with: lune run tests/raft-parts
local Config = require("../src/shared/Config")

local function lift(def: Config.RaftPartDef): number
	local volume = def.size[1] * def.size[2] * def.size[3]
	if def.shape == "Cylinder" then
		volume *= math.pi / 4
	end
	return volume * def.floatability
end

local seen: { [string]: boolean } = {}
for _, def in Config.RaftParts do
	assert(not seen[def.id], `{def.id}: duplicate id`)
	seen[def.id] = true
	assert(def.price > 0, `{def.id}: price must be positive`)
	assert(def.health > 0, `{def.id}: health must be positive`)
	assert(def.floatability < 1, `{def.id}: floatability must be below 1`)
	assert(#def.size == 3, `{def.id}: size needs X, Y and Z`)
	for _, studs in def.size do
		assert(studs > 0, `{def.id}: size must be positive`)
	end
	if def.shape == "Cylinder" then
		assert(def.size[2] == def.size[3], `{def.id}: cylinder Y and Z must match`)
	end
end

-- Every part should be worth buying: nothing else may be at least as good on
-- price, lift and health all at once.
for _, a in Config.RaftParts do
	for _, b in Config.RaftParts do
		if a ~= b then
			local outclassed = b.price <= a.price and lift(b) >= lift(a) and b.health >= a.health
			assert(not outclassed, `{a.id} is outclassed by {b.id}`)
		end
	end
end

print(`raft-parts: {#Config.RaftParts} parts OK`)

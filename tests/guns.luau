--!strict
-- Run with: lune run tests/guns
local Config = require("../src/shared/Config")
local GunRules = require("../src/shared/GunRules")

local seen = {}
for i, def in Config.Guns do
	assert(not seen[def.id], `two guns are called {def.id}`)
	seen[def.id] = true
	assert(GunRules.getDef(def.id) == def, `{def.id} can't be looked up`)
	assert(def.damage > 0 and def.cooldown > 0 and def.range > 0, `{def.id} should be able to hurt something`)
	-- ShotFired carries at most 1000 bytes, and each pellet takes about 40.
	assert(def.pellets >= 1 and def.pellets <= 20, `{def.id} has too many pellets to send`)
	assert(def.magazine > 0 and def.spare % def.magazine == 0, `{def.id} should have full magazines to spare`)
	assert((def.cycles or 0) < def.cooldown, `{def.id} should be cycled before its next shot`)
	assert((def.windUp or 1) > 0 and (def.automatic or not def.windUp), `{def.id} should be held to spin, and take a moment to`)
	assert(not (def.windUp and def.zoom), `{def.id} can't have a scope and spin: they share a button`)
	assert((def.zoom or 2) > 1, `{def.id}'s scope should make things look closer`)
	assert(def.reload.counts <= def.reload.time, `{def.id} should be loaded before its reload ends`)
	assert((def.reload.start == nil) == (def.reload.finish == nil), `{def.id} needs both a start and a finish, or neither`)

	for j = 1, i - 1 do
		local cheaper = Config.Guns[j]
		assert(def.price >= cheaper.price, `{def.id} should come after cheaper guns`)
		assert(
			GunRules.sustainedDamage(def) > GunRules.sustainedDamage(cheaper),
			`{def.id} costs more than {cheaper.id}, so it should do more damage over time`
		)
	end
	for _, other in Config.Guns do
		if other ~= def and other.price <= def.price then
			assert(
				GunRules.damagePerShot(def) > GunRules.damagePerShot(other)
					or GunRules.burstDamage(def) > GunRules.burstDamage(other)
					or GunRules.sustainedDamage(def) > GunRules.sustainedDamage(other)
					or def.spread < other.spread,
				`{def.id} is no better than {other.id} at anything, and doesn't cost less`
			)
		end
	end
end

-- The Minigun's clips are made for these numbers: see GunState.release.
local minigun = GunRules.getDef("Minigun")
assert(minigun and minigun.windUp == 0.5 and minigun.cooldown == 0.05, "the Minigun's clips need changing too")
local effects = Config.GunEffects
assert(effects.QuietBurstSeconds <= effects.BurstSeconds, "hits without a sound shouldn't last longer")

assert(GunRules.getDef("Banana") == nil, "only guns should be found")

print("guns: OK")

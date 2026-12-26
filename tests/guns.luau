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
	local cheaper = Config.Guns[i - 1]
	if cheaper then
		assert(def.price > cheaper.price, `{def.id} should come after cheaper guns`)
		assert(
			GunRules.damagePerSecond(def) > GunRules.damagePerSecond(cheaper),
			`{def.id} costs more than {cheaper.id}, so it should do more damage`
		)
	end
end
assert(GunRules.getDef("Banana") == nil, "only guns should be found")

assert(GunRules.tryShot(10, 0, 0.5) == 10.5, "a rested gun should shoot")
assert(GunRules.tryShot(10, 10.4, 0.5) == nil, "a gun shouldn't shoot during its cooldown")
assert(GunRules.tryShot(10, 10.05, 0.5) == 10.55, "a shot that is barely early should count, and delay the next")

-- Someone sending shots as fast as they can still only gets the normal rate.
local shots, readyAt = 0, 0
for tick = 0, 999 do
	local nextShot = GunRules.tryShot(tick / 100, readyAt, 0.5)
	if nextShot then
		shots, readyAt = shots + 1, nextShot
	end
end
assert(shots <= 21, `spamming got {shots} shots in 10 seconds instead of 20`)

print("guns: OK")

--!strict
-- Run with: lune run tests/guns
local Config = require("../src/shared/Config")
local GunRules = require("../src/shared/GunRules")

local seen = {}
local shooters = {} -- everything but ball launchers and harpoon guns, which nobody buys for damage
local launchers = {}
for i, def in Config.Guns do
	assert(not seen[def.id], `two guns are called {def.id}`)
	seen[def.id] = true
	assert(GunRules.getDef(def.id) == def, `{def.id} can't be looked up`)
	assert(def.cooldown > 0, `{def.id} should take a moment between shots`)
	if def.ball then
		launchers[def.id] = def
		assert(def.damage == 0 and def.pellets == 0 and def.range == 0, `{def.id} should only push`)
		assert(not def.casing, `{def.id} has no casings to throw out`)
	elseif def.harpoon then
		local harpoon = def.harpoon
		assert(def.damage == 0 and def.pellets == 0 and not def.casing, `{def.id} should only pull`)
		assert(def.magazine == 1 and not def.reload.start, `{def.id} has one line, so it takes one harpoon`)
		assert(def.range > 0 and harpoon.speed > 0 and harpoon.pull > 0, `{def.id} should be able to pull something`)
		-- Or it would lift a small raft out of the water instead of moving it.
		assert(harpoon.pull < 196.2 * 60, `{def.id} pulls hard enough to lift a raft`)
		local flight = def.range / harpoon.speed
		assert(harpoon.drop * flight ^ 2 / 2 < 6, `{def.id}'s harpoon should land near the crosshair`)
		assert(GunRules.pullSpeed(harpoon, 100) > GunRules.pullSpeed(harpoon, 400), "light rafts should be pulled harder")
		assert(GunRules.pullForce(harpoon, 200) == harpoon.pull, `{def.id} should pull most rafts with all its force`)
		assert(GunRules.pullSpeed(harpoon, 25) <= harpoon.limit * harpoon.pullSeconds, `{def.id} shouldn't fling the lightest rafts`)
	else
		table.insert(shooters, def)
		assert(def.damage > 0 and def.range > 0, `{def.id} should be able to hurt something`)
		-- ShotFired carries at most 1000 bytes, and each pellet takes about 40.
		assert(def.pellets >= 1 and def.pellets <= 20, `{def.id} has too many pellets to send`)
		assert(def.casing, `{def.id} should throw out casings`)
	end
	assert(def.magazine > 0 and def.spare % def.magazine == 0, `{def.id} should have full magazines to spare`)
	assert((def.cycles or 0) < def.cooldown, `{def.id} should be cycled before its next shot`)
	assert((def.windUp or 1) > 0 and (def.automatic or not def.windUp), `{def.id} should be held to spin, and take a moment to`)
	assert(not (def.windUp and def.zoom), `{def.id} can't have a scope and spin: they share a button`)
	assert((def.zoom or 2) > 1, `{def.id}'s scope should make things look closer`)
	assert(def.reload.counts <= def.reload.time, `{def.id} should be loaded before its reload ends`)
	assert((def.reload.start == nil) == (def.reload.finish == nil), `{def.id} needs both a start and a finish, or neither`)

	assert(i == 1 or def.price >= Config.Guns[i - 1].price, `{def.id} should come after cheaper guns`)
end

for i, def in shooters do
	for j = 1, i - 1 do
		local cheaper = shooters[j]
		assert(
			GunRules.sustainedDamage(def) > GunRules.sustainedDamage(cheaper),
			`{def.id} costs more than {cheaper.id}, so it should do more damage over time`
		)
	end
	for _, other in shooters do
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

-- What the spec promises: mass, whether it floats, drop at 60 studs, and the speed a
-- hit gives a raft of 218.
local function near(a: number, b: number, share: number): boolean
	return math.abs(a - b) <= b * share
end
local promised = {
	BeachBallLauncher = { mass = 4.2, floats = true, drop = 29.2, push = 3.3 },
	DodgeballLauncher = { mass = 5.1, floats = true, drop = 24.5, push = 4.1 },
	BowlingBallLauncher = { mass = 26.0, floats = false, drop = 35.3, push = 12.0 },
}
for id, spec in promised do
	local def = launchers[id]
	assert(def, `{id} is missing`)
	local ball = def.ball
	assert(ball.size > 0 and ball.speed > 0, `{id}'s ball should be able to hit something`)
	assert(ball.bounce >= 0 and ball.bounce <= 1, `{id}'s bounce should be a share`)
	assert(near(GunRules.ballMass(ball), spec.mass, 0.02), `{id}'s ball weighs {GunRules.ballMass(ball)}`)
	assert((ball.density < 1) == spec.floats, `{id}'s ball should {if spec.floats then "float" else "sink"}`)
	local drop = 196.2 * (60 / ball.speed) ^ 2 / 2
	assert(near(drop, spec.drop, 0.03), `{id}'s ball drops {drop} studs over 60`)
	assert(near(GunRules.push(ball, 218), spec.push, 0.1), `{id} pushes at {GunRules.push(ball, 218)}`)
	assert(GunRules.push(ball, 100) > GunRules.push(ball, 400), "light rafts should be pushed harder")
end
local balls = Config.Balls
assert(balls.ShovedDrag < Config.DriftDrag, "a raft that was hit should slide more easily")
assert(balls.ShovedSeconds < balls.Seconds, "balls should last long enough to count")
assert(balls.Max >= 12, "everyone should be able to have a ball in the air")

-- The Minigun's clips are made for these numbers: see GunState.release.
local minigun = GunRules.getDef("Minigun")
assert(minigun and minigun.windUp == 0.5 and minigun.cooldown == 0.05, "the Minigun's clips need changing too")
local effects = Config.GunEffects
assert(effects.QuietBurstSeconds <= effects.BurstSeconds, "hits without a sound shouldn't last longer")

assert(GunRules.isShover(launchers.BeachBallLauncher) and not GunRules.isShover(shooters[1]))
assert(GunRules.getDef("Banana") == nil, "only guns should be found")

print("guns: OK")

--!strict
-- Run with: lune run tests/gun-state
local Config = require("../src/shared/Config")
local GunState = require("../src/shared/GunState")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

local base: Config.GunDef = {
	id = "Test", name = "Test", price = 1, damage = 1, pellets = 1, cooldown = 0.5, automatic = false,
	spread = 0, range = 1, push = 0, kick = 0, magazine = 3, spare = 4, equip = 0.4,
	reload = { time = 2, counts = 1 }, casing = "",
}
local shellsDef = table.clone(base)
shellsDef.spare = 9
shellsDef.locksOpen = true
shellsDef.reload = { time = 0.5, counts = 0.3, start = 0.4, finish = 0.8 }

local function drawn(def: Config.GunDef): GunState.Gun
	local gun = GunState.create(def)
	GunState.draw(gun, 0)
	return gun
end

-- Drawing and cooldown.
local gun = drawn(base)
assert(not GunState.shoot(gun, 0.3, 0), "a gun shouldn't shoot while it is being drawn")
assert(GunState.getClip(gun, 0.3) == "Equip", "drawing should show")
assert(GunState.shoot(gun, 0.4, 0) and gun.loaded == 2, "a drawn gun should shoot")
assert(not GunState.shoot(gun, 0.8, 0), "a gun shouldn't shoot during its cooldown")
assert(not GunState.shoot(gun, 0.75, 0.1), "nor far too early")
assert(GunState.shoot(gun, 0.85, 0.1) and near(gun.readyAt, 1.4), "a barely early shot should delay the next")

-- The last shot starts a reload once the gun has cooled down.
assert(GunState.shoot(gun, 1.4, 0) and gun.loaded == 0)
assert(GunState.getClip(gun, 1.6) == "Fire", "the shot should finish before the reload")
assert(GunState.getClip(gun, 2) == "Reload")
GunState.advance(gun, 2.8)
assert(gun.loaded == 0, "rounds shouldn't count before they are in")
GunState.advance(gun, 2.95)
assert(gun.loaded == 3 and gun.spare == 1, "they should count once they are")
assert(not GunState.shoot(gun, 3, 0), "the gun shouldn't shoot until the clip ends")
assert(GunState.shoot(gun, 3.95, 0) and gun.reload == nil)

-- Reloading early only takes what is missing, and here only one is left.
assert(GunState.startReload(gun, 4) and not GunState.startReload(gun, 4), "one reload at a time")
GunState.advance(gun, 10)
assert(gun.loaded == 3 and gun.spare == 0 and gun.reload == nil)
assert(not GunState.startReload(gun, 10), "a full gun has nothing to reload")
for i = 1, 3 do
	assert(GunState.shoot(gun, 10 + i, 0))
end
assert(gun.reload == nil and not GunState.shoot(gun, 20, 0) and not GunState.startReload(gun, 20), "it is out of ammo")

-- Putting a gun away cancels a reload, but keeps rounds that counted, and its cooldown.
gun = drawn(base)
assert(GunState.shoot(gun, 1, 0) and GunState.startReload(gun, 1))
GunState.putAway(gun, 2.4)
assert(gun.loaded == 2 and gun.spare == 4 and gun.reload == nil)
GunState.draw(gun, 3)
assert(GunState.startReload(gun, 3))
GunState.putAway(gun, 4.5)
assert(gun.loaded == 3 and gun.spare == 3)
local bolt = table.clone(base)
bolt.cooldown = 5
gun = drawn(bolt)
assert(GunState.shoot(gun, 1, 0))
GunState.putAway(gun, 1.1)
GunState.draw(gun, 1.2)
assert(not GunState.shoot(gun, 2, 0), "switching back and forth shouldn't skip the cooldown")

-- A gun worked by hand that is put away too soon has to be cycled when it is back.
bolt.cooldown, bolt.cycles = 1.2, 0.5
gun = drawn(bolt)
assert(GunState.shoot(gun, 1, 0))
GunState.putAway(gun, 1.4)
GunState.draw(gun, 5)
assert(GunState.getClip(gun, 5.3) == "Equip" and near(gun.readyAt, 5.4 + 1.2))
local clip, elapsed = GunState.getClip(gun, 5.5)
assert(clip == "Fire" and near(elapsed, 0.1), "the bolt should be worked once it is drawn")
GunState.putAway(gun, 5.2)
GunState.draw(gun, 6)
assert(near(gun.readyAt, 6.4 + 1.2), "putting it away while it is drawn shouldn't skip that")
GunState.putAway(gun, 6.95)
GunState.draw(gun, 7)
assert(GunState.getClip(gun, 7.45) == nil and near(gun.readyAt, 7.6), "it is only cycled once, but still cools down")
-- On its last round, that comes before the reload.
gun = drawn(bolt)
gun.loaded = 1
assert(GunState.shoot(gun, 1, 0) and gun.loaded == 0)
GunState.putAway(gun, 1.1)
GunState.draw(gun, 2)
assert(gun.reload and near(gun.reload.startsAt, 2.4 + 1.2) and GunState.getClip(gun, 2.5) == "Fire")

-- An empty gun reloads when it is taken out again.
gun = drawn(base)
gun.loaded = 0
GunState.draw(gun, 0)
assert(gun.reload and near(gun.readyAt, 2.4), "after it has been drawn")

-- One at a time: 0.4, then 0.5 each, then 0.8.
gun = drawn(shellsDef)
gun.loaded = 0
gun.readyAt = 0
assert(GunState.startReload(gun, 0) and near(gun.readyAt, 0.4 + 3 * 0.5 + 0.8))
for _, check in { { 0.69, 0 }, { 0.71, 1 }, { 1.21, 2 }, { 1.71, 3 } } do
	GunState.advance(gun, check[1])
	assert(gun.loaded == check[2], `{gun.loaded} rounds at {check[1]} instead of {check[2]}`)
end
assert(gun.spare == 6)
local clips = {}
for t = 0, 26 do
	local clip = GunState.getClip(gun, t / 10) :: string
	if clips[#clips] ~= clip then
		table.insert(clips, clip)
	end
end
assert(table.concat(clips, " ") == "ReloadStart ReloadLoop ReloadEnd", table.concat(clips, " "))

-- Shooting stops it after the current round, if there is one in the gun.
gun = drawn(shellsDef)
gun.loaded = 0
gun.readyAt = 0
GunState.startReload(gun, 0)
assert(GunState.stopReload(gun, 0.5) == nil, "there is nothing to shoot yet")
assert(GunState.stopReload(gun, 1) == 2 and near(gun.readyAt, 0.4 + 2 * 0.5 + 0.8))
assert(GunState.stopReload(gun, 1.1) == nil, "it only stops once")
GunState.advance(gun, 5)
assert(gun.loaded == 2 and gun.spare == 7)
assert(GunState.startReload(gun, 5) and GunState.getClip(gun, 5) == "EarlyReloadStart")

-- The server goes along with a player who is a round off, but no further.
for _, check in { { 1, 1 }, { 2, 2 }, { 0, 1 }, { -5, 1 }, { 1000, 2 } } do
	gun = drawn(shellsDef)
	gun.loaded = 0
	gun.readyAt = 0
	GunState.startReload(gun, 0)
	local got = GunState.stopReload(gun, 0.6, check[1])
	assert(got == check[2], `asking to stop at {check[1]} gave {got} instead of {check[2]}`)
end

-- Someone sending shots as fast as they can still only gets the normal rate.
local fast = table.clone(base)
fast.magazine = 1000
gun = drawn(fast)
local shots = 0
for tick = 40, 1039 do
	if GunState.shoot(gun, tick / 100, 0.1) then
		shots += 1
	end
end
assert(shots <= 21, `spamming got {shots} shots in 10 seconds instead of 20`)

-- Holding the button gets the full rate, even though frames miss the exact moment.
fast.cooldown = 0.12
gun = drawn(fast)
shots = 0
for frame = 24, 624 do
	if GunState.shoot(gun, frame / 60, 0) then
		shots += 1
	end
end
assert(shots >= 83, `holding the button got {shots} shots in 10 seconds instead of 83`)

-- Scopes: not while drawing or reloading, but working the bolt is fine.
local scopedDef = table.clone(base)
scopedDef.zoom = 4
gun = drawn(scopedDef)
assert(not GunState.canScope(gun, 0.3), "a gun shouldn't be scoped while it is being drawn")
assert(GunState.canScope(gun, 0.5), "a drawn gun should be able to scope")
GunState.shoot(gun, 0.5, 0)
assert(GunState.canScope(gun, 0.6), "shooting should keep the scope up")
GunState.startReload(gun, 0.6)
assert(GunState.canScope(gun, 0.9), "the scope should stay up until the reload begins")
assert(not GunState.canScope(gun, 1.1), "a gun shouldn't be scoped while it reloads")
GunState.advance(gun, 3.1)
assert(GunState.canScope(gun, 3.1), "the scope should come back after a reload")
assert(not GunState.canScope(drawn(base), 1), "a gun without a scope shouldn't get one")

-- A gun that is sent to another clock carries on the same.
gun = drawn(shellsDef)
GunState.shoot(gun, 1, 0)
GunState.startReload(gun, 2)
local copy = GunState.create(shellsDef)
GunState.apply(copy, GunState.pack(gun, 2.3), 102.3)
assert(near(copy.readyAt, gun.readyAt + 100))
GunState.advance(gun, 2.75)
GunState.advance(copy, 102.75)
assert(gun.loaded == 3 and copy.loaded == 3 and copy.spare == gun.spare)

print("gun-state: OK")

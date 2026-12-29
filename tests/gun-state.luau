--!strict
-- Run with: lune run tests/gun-state
local Config = require("../src/shared/Config")
local GunState = require("../src/shared/GunState")

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-6
end

local base: Config.GunDef = {
	id = "Test", name = "Test", price = 1, damage = 1, pellets = 1, cooldown = 0.5, automatic = false,
	spread = 0, range = 1, kick = 0, magazine = 3, spare = 4, equip = 0.4,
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

-- A harpoon has to come back before the next one is loaded.
local harpoons = table.clone(base)
harpoons.magazine, harpoons.spare = 1, 2
harpoons.harpoon = { speed = 1, drop = 0, pull = 1, limit = 1, pullSeconds = 0.6, holdSeconds = 8 }
gun = drawn(harpoons)
assert(not GunState.pull(gun, 1) and not GunState.recover(gun, 1), "there is nothing to bring back yet")
assert(GunState.shoot(gun, 1, 0) and gun.out and not gun.reload, "it shouldn't reload while its harpoon is out")
assert(not GunState.startReload(gun, 5) and not GunState.shoot(gun, 5, 0))
assert(GunState.getClip(gun, 5) == "Fire" and GunState.pack(gun, 5).out)
assert(GunState.pull(gun, 6) and not gun.out and not GunState.pull(gun, 6), "it should pull once")
assert(GunState.getClip(gun, 6.3) == "Pull" and GunState.getClip(gun, 6.7) == "Reload")
assert(near(gun.readyAt, 6 + 0.6 + 2), "the reload should wait for the pull")
assert(GunState.shoot(gun, 9, 0) and GunState.recover(gun, 10) and gun.reload and near(gun.readyAt, 12))
assert(GunState.shoot(gun, 12, 0) and gun.spare == 0 and GunState.pull(gun, 13))
assert(gun.reload == nil and GunState.getClip(gun, 13.1) == "Pull", "it should pull with its last harpoon too")
gun = drawn(harpoons)
assert(GunState.shoot(gun, 1, 0))
GunState.putAway(gun, 2)
assert(not gun.out, "putting it away should cut the line")
GunState.draw(gun, 3)
assert(gun.reload and not GunState.pull(gun, 3.5))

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

-- Guns that spin: 0.5 seconds before the first shot, and nothing for a quick tap.
local spinner = table.clone(base)
spinner.automatic, spinner.cooldown, spinner.windUp = true, 0.05, 0.5
spinner.magazine, spinner.spare, spinner.reload = 200, 400, { time = 4.5, counts = 2.8 }

local function spinning(def: Config.GunDef): GunState.Gun
	local gun = drawn(def)
	assert(GunState.windUp(gun, 1, 0) and not GunState.windUp(gun, 1.1, 0), "it should start spinning once")
	return gun
end
local function shows(gun: GunState.Gun, now: number, clip: string?, elapsed: number)
	local gotClip, gotElapsed = GunState.getClip(gun, now)
	assert(
		gotClip == clip and near(gotElapsed, elapsed),
		`at {now} it shows {gotClip} {gotElapsed} instead of {clip} {elapsed}`
	)
end

assert(not GunState.windUp(drawn(base), 1, 0), "other guns don't spin")
assert(not GunState.windUp(drawn(spinner), 0.3, 0), "nor does one that is being drawn")
gun = drawn(spinner)
assert(not GunState.shoot(gun, 1, 0.1), "it shouldn't shoot without spinning")
gun = spinning(spinner)
assert(not GunState.shoot(gun, 1.45, 0), "it shouldn't shoot before it is at full speed")
assert(not GunState.shoot(gun, 1.39, 0.1), "nor far too early")
shows(gun, 1.2, "SpinUp", 0.2)
assert(GunState.shoot(gun, 1.5, 0) and GunState.shoot(gun, 1.55, 0) and gun.loaded == 198)
gun = spinning(spinner)
assert(GunState.shoot(gun, 1.42, 0.1) and near(gun.readyAt, 1.55), "a barely early first shot should delay the next")
gun = spinning(spinner)
GunState.release(gun, 1.1)
assert(not GunState.shoot(gun, 1.6, 0) and gun.loaded == 200, "a quick tap shouldn't shoot")

-- Frames that miss the exact moment don't show: Fire never ends, or gives way, in a burst.
gun = spinning(spinner)
shots = 0
for frame = 0, 599 do
	local now = 1.5 + frame / 60
	if GunState.shoot(gun, now, 0) then
		shots += 1
	end
	if gun.loaded > 0 then
		local clip, elapsed = GunState.getClip(gun, now)
		local phase = (now - 1.5) % 0.05
		assert(clip == "Fire" and elapsed >= 0 and elapsed < 0.05, `{clip} {elapsed} during a burst`)
		local off = math.abs(elapsed - phase)
		assert(math.min(off, 0.05 - off) < 1e-6, "the barrels should turn evenly")
	end
end
assert(shots >= 199, `holding the button got {shots} shots in 10 seconds instead of 200`)

-- Letting go in a burst finishes the turn, then slows down. The next burst spins up again.
gun = spinning(spinner)
assert(GunState.shoot(gun, 1.5, 0))
GunState.release(gun, 1.52)
shows(gun, 1.53, "Fire", 0.03)
shows(gun, 1.56, "SpinDown", 0.01)
assert(not GunState.shoot(gun, 1.56, 0), "letting go should end the burst")
assert(GunState.windUp(gun, 1.6, 0) and not GunState.shoot(gun, 2.05, 0) and GunState.shoot(gun, 2.1, 0))

-- Letting go while it spins up carries on in SpinDown at the same speed and angle.
local function angle(clip: string, elapsed: number): number
	if clip == "SpinUp" then
		return 1200 * elapsed ^ 2
	end
	return 1200 * elapsed - 1000 * elapsed ^ 2
end
for tenths = 0, 49 do
	gun = spinning(spinner)
	local letGo = 1 + tenths / 100
	GunState.release(gun, letGo)
	local at = (gun.spin :: any).slowsAt :: number
	assert(at >= letGo - 1e-6 and at <= letGo + 0.16, "it should slow down soon after")
	local down, from = GunState.getClip(gun, at)
	local up = at - 1
	assert(down == "SpinDown" and near(2 * up, 1 - from / 0.6), `the speed jumps after {letGo}`)
	local jump = (angle("SpinUp", up) - angle("SpinDown", from)) % 60
	assert(math.min(jump, 60 - jump) < 1e-3, `the barrels jump {jump} degrees after {letGo}`)
	if at > letGo + 1e-3 then
		shows(gun, letGo, "SpinUp", letGo - 1)
	end
end

-- Reloading, putting it away and running empty stop it.
gun = spinning(spinner)
assert(GunState.shoot(gun, 1.5, 0) and GunState.startReload(gun, 1.55))
shows(gun, 1.6, "Reload", 0.05)
assert(not GunState.shoot(gun, 6.1, 0) and GunState.windUp(gun, 6.1, 0) and gun.loaded == 200)
gun = spinning(spinner)
GunState.putAway(gun, 1.2)
GunState.draw(gun, 1.3)
shows(gun, 1.4, "Equip", 0.1)
assert(not GunState.shoot(gun, 1.75, 0) and GunState.windUp(gun, 1.75, 0))
gun = drawn(spinner)
gun.loaded, gun.spare = 1, 0
assert(GunState.windUp(gun, 1, 0) and GunState.shoot(gun, 1.5, 0) and gun.reload == nil)
shows(gun, 1.52, "Fire", 0.02)
shows(gun, 1.65, "SpinDown", 0.1)
assert(not GunState.windUp(gun, 3, 0), "an empty gun shouldn't spin")

-- It can spin without shooting for as long as the player likes, and then shoots right away.
gun = spinning(spinner)
shows(gun, 4.97, "Fire", 0.02)
assert(gun.loaded == 200 and gun.shotAt == nil, "spinning shouldn't use rounds")
assert(GunState.shoot(gun, 5.03, 0) and not GunState.shoot(gun, 5.07, 0) and GunState.shoot(gun, 5.08, 0))
shows(gun, 5.09, "Fire", 0.04) -- the first shot shouldn't make the barrels jump
assert(GunState.shoot(gun, 9, 0), "nor should it have to spin up again after a pause")
gun = spinning(spinner)
GunState.release(gun, 5.03)
shows(gun, 5.04, "Fire", 0.04)
shows(gun, 5.06, "SpinDown", 0.01)
assert(not GunState.shoot(gun, 5.06, 0), "letting go should end it")
gun = spinning(spinner)
assert(GunState.startReload(gun, 5) == false and GunState.shoot(gun, 5, 0) and GunState.startReload(gun, 5.05))
assert(not GunState.windUp(gun, 7, 0) and GunState.windUp(gun, 9.55, 0), "it should spin up again after a reload")

-- Asking to spin a moment before the gun is ready counts from when it is.
gun = drawn(spinner)
assert(GunState.windUp(gun, 0.35, 0.1) and near((gun.spin :: any).woundAt, 0.9))

-- Someone sending shots as fast as they can gets the normal rate, and still has to spin up.
gun = spinning(spinner)
shots = 0
for tick = 0, 5000 do
	local now = 1 + tick / 1000
	if GunState.shoot(gun, now, 0.1) then
		assert(now >= 1.4 - 1e-6, `it shot after {now - 1} seconds of spinning`)
		shots += 1
	end
end
assert(shots <= 93, `spamming got {shots} shots in 5 seconds instead of 90`)

-- An honest player's shots all count, on a connection with up to 50 ms of jitter. Both
-- machines run at 60 frames a second, and messages arrive in order.
local seed = 1
local function random(): number
	seed = (seed * 16807) % 2147483647
	return seed / 2147483647
end
for _ = 1, 20 do
	local mine, theirs = drawn(spinner), drawn(spinner)
	local messages: { { at: number, shot: boolean } } = {}
	local arrivedAt, sent, counted = 0, 0, 0
	local offset = random() / 60
	for frame = 60, 1200 do
		local now = frame / 60
		-- Bursts of 2 seconds with short breaks, down to a single frame. Every other time the
		-- gun keeps spinning through a longer break.
		local burst = math.floor(frame / 121)
		local spinsOn = burst % 2 == 1
		local held = frame % 121 >= (if spinsOn then 40 else 1 + burst)
		if not held and not spinsOn then
			GunState.release(mine, now)
		end
		local spins = (held or spinsOn) and GunState.windUp(mine, now, 0)
		local shoots = held and GunState.shoot(mine, now, 0)
		if spins or shoots then
			arrivedAt = math.max(arrivedAt, now + 0.08 + random() * 0.05)
			table.insert(messages, { at = arrivedAt, shot = shoots })
			sent += if shoots then 1 else 0
		end
		local serverNow = now + offset
		while messages[1] and messages[1].at <= serverNow do
			local message = table.remove(messages, 1) :: any
			if message.shot then
				assert(GunState.shoot(theirs, serverNow, 0.1), `an honest shot was refused at {serverNow}`)
				counted += 1
			else
				GunState.release(theirs, serverNow)
				assert(GunState.windUp(theirs, serverNow, 0.1), `spinning up was refused at {serverNow}`)
			end
		end
	end
	assert(sent > 150 and sent - counted <= 5, `only {counted} of {sent} shots arrived`)
end

-- When the server disagrees, the player's machine spins up again or waits, but never shoots sooner.
gun = spinning(spinner)
assert(GunState.shoot(gun, 1.5, 0))
GunState.apply(gun, GunState.pack(drawn(spinner), 1.52), 1.52)
assert(not GunState.shoot(gun, 1.6, 0) and GunState.windUp(gun, 1.6, 0), "it should have to spin up again")
gun = spinning(spinner)
assert(GunState.shoot(gun, 1.5, 0))
local other = spinning(spinner)
assert(GunState.shoot(other, 1.5, 0) and GunState.startReload(other, 1.55))
GunState.apply(gun, GunState.pack(other, 1.6), 1.6)
shows(gun, 1.7, "Reload", 0.15)
GunState.advance(gun, 6.1)
assert((GunState.getClip(gun, 6.1)) == "SpinDown" and select(2, GunState.getClip(gun, 6.1)) > 0.6, "it should be at rest")
gun = spinning(spinner)
assert(GunState.shoot(gun, 1.5, 0))
GunState.apply(gun, GunState.pack(drawn(spinner), 1.52), 1.52)
assert(GunState.windUp(gun, 1.6, 0))
other = spinning(spinner)
GunState.apply(gun, GunState.pack(other, 1.9), 1.7)
assert(near((gun.spin :: any).woundAt, 2.1), "an answer about the last burst shouldn't cut this one short")
other = drawn(spinner)
assert(GunState.windUp(other, 1.9, 0))
GunState.apply(gun, GunState.pack(other, 1.9), 1.7)
assert(near((gun.spin :: any).woundAt, 2.2))

-- A reload starts right away, so the barrels slow down while it plays.
gun = spinning(spinner)
assert(GunState.shoot(gun, 1.5, 0) and GunState.startReload(gun, 1.52))
assert(GunState.getSpinDown(gun, 1.54) == nil, "the last shot isn't over yet")
shows(gun, 1.65, "Reload", 0.1)
assert(near(GunState.getSpinDown(gun, 1.65) or -1, 0.1), "the barrels should slow down from full speed")
assert(GunState.getSpinDown(gun, 2.2) == nil, "the barrels should have stopped")
gun = spinning(spinner)
assert(GunState.shoot(gun, 1.5, 0))
GunState.release(gun, 1.52)
assert(GunState.getSpinDown(gun, 1.7) == nil, "without a reload, the clip is SpinDown itself")
assert(GunState.startReload(gun, 1.7) and near(GunState.getSpinDown(gun, 1.75) or -1, 0.2), "it should carry on from there")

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

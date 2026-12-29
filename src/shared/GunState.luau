--!strict
-- Counts one gun's rounds and times its shots, reloads and drawing.
--
-- The server runs this to decide, and the player's machine runs the same thing so that
-- nobody waits for an answer. Each uses its own clock: pass `now` in seconds. If they
-- ever disagree, the server sends pack() and the player's machine takes it with apply().
--
-- Guns with a windUp only shoot while they are spinning. windUp() starts that and release()
-- ends it, as do reloading, running empty and putting the gun away. They can stay at full
-- speed without shooting for as long as the player likes.
--
-- Harpoon guns can't reload while their harpoon is out. The server says when it is stuck in
-- something. Then pull() brings it back, or recover() if it missed or came loose.

local Config = require("./Config")

export type Reload = {
	startsAt: number, -- ahead of now while the gun still has to cycle or be drawn
	rounds: number, -- how many it will load
	loaded: number, -- how many of those are in the gun
	early: boolean, -- the gun wasn't empty
}
export type Spin = {
	woundAt: number, -- when it is at full speed and can shoot
	slowsAt: number?, -- when it starts to slow down, once the player lets go
}
export type Gun = {
	def: Config.GunDef,
	loaded: number,
	spare: number,
	readyAt: number, -- when it can shoot
	cooledAt: number, -- when the last shot's cooldown ends, even if the gun is put away
	drawnAt: number,
	shotAt: number?, -- kept while the gun is away only if it still has to be cycled
	reload: Reload?,
	spin: Spin?, -- only for guns with a windUp; kept while it slows down
	out: boolean?, -- its harpoon has been shot and isn't back yet
	pulledAt: number?, -- when it last pulled with its harpoon
}
-- A gun with times counted from now, to send to a machine with another clock.
export type Packed = { loaded: number, spare: number, readyIn: number, reload: Reload?, woundIn: number?, out: boolean? }

-- Frames rarely land on the moment a gun is ready. Up to this many seconds late, the next
-- shot is timed from that moment, or fast guns would lose part of a frame on every shot.
local CATCH_UP = 1 / 30

-- Seconds a gun takes to stop spinning: the length of its SpinDown clip.
local SPIN_DOWN = 0.6

local GunState = {}

function GunState.create(def: Config.GunDef): Gun
	return {
		def = def,
		loaded = def.magazine,
		spare = def.spare,
		readyAt = 0,
		cooledAt = 0,
		drawnAt = -math.huge,
	}
end

-- Seconds a reload takes, from its first clip to its last.
function GunState.reloadSeconds(def: Config.GunDef, rounds: number): number
	local reload = def.reload
	if reload.start then
		return reload.start + reload.time * rounds + (reload.finish or 0)
	end
	return reload.time
end

-- Moves rounds into the gun once the reload has got that far.
local function advance(gun: Gun, now: number)
	local reload = gun.reload
	if not reload then
		return
	end
	local def = gun.def.reload
	local elapsed = now - reload.startsAt - def.counts
	local done = if elapsed >= 0 then reload.rounds else 0
	if def.start then
		done = math.clamp(math.floor((elapsed - def.start) / def.time) + 1, 0, reload.rounds)
	end
	if done > reload.loaded then
		gun.loaded += done - reload.loaded
		gun.spare -= done - reload.loaded
		reload.loaded = done
	end
	if now >= gun.readyAt then
		gun.reload = nil
	end
end
GunState.advance = advance

-- Whether the gun is spinning up or at full speed.
local function isSpinning(gun: Gun): boolean
	return gun.spin ~= nil and gun.spin.slowsAt == nil
end

-- Starts spinning up a gun that has to, and returns whether it did. Asking up to `early`
-- seconds too soon is fine, but it only counts from when the gun is ready.
function GunState.windUp(gun: Gun, now: number, early: number): boolean
	local windUp = gun.def.windUp
	if not windUp or isSpinning(gun) or now < gun.readyAt - early then
		return false
	end
	local from = math.max(now, gun.readyAt)
	advance(gun, from)
	if gun.loaded <= 0 then
		return false
	end
	gun.spin = { woundAt = from + windUp }
	return true
end

-- Lets a gun that spins slow down. Does nothing to others.
function GunState.release(gun: Gun, now: number)
	local spin, windUp = gun.spin, gun.def.windUp
	if not spin or not windUp or spin.slowsAt then
		return
	end
	if now >= spin.woundAt then
		-- Once the last shot's turn is over, or the one it is in if it isn't shooting. The tiny
		-- bit less is for rounding, or it could wait a whole turn more.
		local turns = (math.max(now, gun.readyAt) - spin.woundAt) / gun.def.cooldown
		spin.slowsAt = spin.woundAt + math.ceil(turns - 1e-4) * gun.def.cooldown
		return
	end
	-- SpinDown takes over where its speed is the same. The barrels have to be in the same
	-- place too, or they would jump, so wait for the next moment that they are. They look the
	-- same after every shot's worth of turning. Speed changes evenly, so at a share `speed` of
	-- full speed, the two clips are speed ^ 2 * turns of those apart.
	local startedAt = spin.woundAt - windUp
	local turns = (windUp + SPIN_DOWN) / (2 * gun.def.cooldown)
	local speed = math.clamp((now - startedAt) / windUp, 0, 1)
	speed = math.min(math.sqrt(math.ceil(speed ^ 2 * turns) / turns), 1)
	spin.slowsAt = startedAt + windUp * speed
end

-- Returns whether a reload began. It waits for the gun to be ready first.
function GunState.startReload(gun: Gun, now: number): boolean
	advance(gun, now)
	local rounds = math.min(gun.def.magazine - gun.loaded, gun.spare)
	if gun.reload or gun.out or rounds <= 0 then
		return false
	end
	GunState.release(gun, now)
	local startsAt = math.max(now, gun.readyAt)
	gun.reload = { startsAt = startsAt, rounds = rounds, loaded = 0, early = gun.loaded > 0 }
	gun.readyAt = startsAt + GunState.reloadSeconds(gun.def, rounds)
	return true
end

-- Brings a harpoon back that missed or came loose, and loads the next one. Returns whether it was out.
function GunState.recover(gun: Gun, now: number): boolean
	if not gun.out then
		return false
	end
	gun.out = nil
	GunState.startReload(gun, now)
	return true
end

-- Pulls with a harpoon that is stuck in something, and then loads the next one. Returns whether it
-- was out.
function GunState.pull(gun: Gun, now: number): boolean
	local harpoon = gun.def.harpoon
	if not harpoon or not gun.out then
		return false
	end
	gun.pulledAt = now
	gun.readyAt = math.max(gun.readyAt, now + harpoon.pullSeconds)
	return GunState.recover(gun, now)
end

-- Ends a one-at-a-time reload after the current round, if there is something to shoot.
-- Returns how many rounds that makes, or nil if nothing changed. The server passes what
-- the player's machine got as `asked`, and goes along if it is only a round off.
function GunState.stopReload(gun: Gun, now: number, asked: number?): number?
	advance(gun, now)
	local reload, def = gun.reload, gun.def.reload
	if not reload or not def.start or (gun.loaded == 0 and not asked) then
		return nil
	end
	local rounds = math.max(math.ceil((now - reload.startsAt - def.start) / def.time), 1)
	if asked then
		rounds = math.max(math.clamp(asked, rounds - 1, rounds + 1), reload.loaded, 1)
	end
	if rounds >= reload.rounds then
		return nil
	end
	reload.rounds = rounds
	gun.readyAt = reload.startsAt + GunState.reloadSeconds(gun.def, rounds)
	return rounds
end

-- Takes a round if the gun can shoot, and returns whether it did. A gun that is empty
-- after that starts to reload. Shots can be up to `early` seconds too soon. They push the
-- next one back, so nobody can shoot faster than the cooldown for long.
function GunState.shoot(gun: Gun, now: number, early: number): boolean
	local readyAt = gun.readyAt
	if gun.def.windUp then
		if not gun.spin or not isSpinning(gun) then
			return false
		end
		readyAt = math.max(readyAt, gun.spin.woundAt)
	end
	if now < readyAt - early then
		return false
	end
	advance(gun, math.max(now, readyAt))
	if gun.loaded <= 0 then
		return false
	end
	gun.loaded -= 1
	gun.shotAt = now
	gun.out = if gun.def.harpoon then true else nil
	local from = if now - readyAt < CATCH_UP then readyAt else now
	gun.readyAt = from + gun.def.cooldown
	gun.cooledAt = gun.readyAt
	if gun.loaded == 0 and not GunState.startReload(gun, now) then
		GunState.release(gun, now)
	end
	return true
end

function GunState.draw(gun: Gun, now: number)
	gun.reload = nil
	gun.spin = nil
	gun.out, gun.pulledAt = nil, nil
	gun.drawnAt = now
	local drawn = now + gun.def.equip
	if gun.shotAt then
		-- Put away before it was cycled, so that comes first, from the start.
		gun.shotAt = drawn
		gun.cooledAt = drawn + gun.def.cooldown
	end
	gun.readyAt = math.max(drawn, gun.cooledAt)
	if gun.loaded == 0 then
		GunState.startReload(gun, now)
	end
end

-- Cancels a reload. Rounds that had counted stay in the gun, and a harpoon that is out is lost.
function GunState.putAway(gun: Gun, now: number)
	advance(gun, now)
	gun.reload = nil
	gun.spin = nil
	gun.out, gun.pulledAt = nil, nil
	if gun.shotAt and now - gun.shotAt >= (gun.def.cycles or 0) then
		gun.shotAt = nil
	end
end

-- Seconds into SpinDown, for a gun that is still slowing down or done with it.
local function getSlowed(gun: Gun, now: number): number?
	local spin, windUp = gun.spin, gun.def.windUp
	if not spin or not windUp or not spin.slowsAt or now < spin.slowsAt then
		return nil
	end
	local speed = math.min((spin.slowsAt - (spin.woundAt - windUp)) / windUp, 1)
	return now - spin.slowsAt + SPIN_DOWN * (1 - speed)
end

-- Reloading doesn't wait for a gun to stop spinning. Until it has, this returns how many
-- seconds into SpinDown it is, to show along with the reload.
function GunState.getSpinDown(gun: Gun, now: number): number?
	local slowed = if gun.reload and now >= gun.reload.startsAt then getSlowed(gun, now) else nil
	return if slowed and slowed < SPIN_DOWN then slowed else nil
end

-- Returns the animation the gun should be showing and how many seconds into it. Fire
-- and SpinDown go on after their clip is over, so check that. While a gun spins at full
-- speed, Fire starts over every cooldown, whether or not it is shooting.
function GunState.getClip(gun: Gun, now: number): (string?, number)
	local reload, def, spin = gun.reload, gun.def.reload, gun.spin
	if reload and now >= reload.startsAt then
		-- The usual clips of these guns start with the slide or bolt locked back.
		local early = if reload.early and gun.def.locksOpen then "Early" else ""
		local elapsed = now - reload.startsAt
		if not def.start then
			return early .. "Reload", elapsed
		elseif elapsed < def.start then
			return early .. "ReloadStart", elapsed
		end
		elapsed -= def.start
		if elapsed < def.time * reload.rounds then
			return early .. "ReloadLoop", elapsed % def.time
		end
		return early .. "ReloadEnd", elapsed - def.time * reload.rounds
	elseif now < gun.drawnAt + gun.def.equip then
		return "Equip", now - gun.drawnAt
	elseif gun.pulledAt and gun.def.harpoon and now < gun.pulledAt + gun.def.harpoon.pullSeconds then
		return "Pull", now - gun.pulledAt
	elseif spin and gun.def.windUp then
		local slowed = getSlowed(gun, now)
		if slowed then
			return "SpinDown", slowed
		elseif now < spin.woundAt then
			return "SpinUp", math.max(now - (spin.woundAt - gun.def.windUp), 0)
		end
		return "Fire", (now - spin.woundAt) % gun.def.cooldown
	elseif gun.shotAt then
		return "Fire", now - gun.shotAt
	end
	return nil, 0
end

-- Whether the player can look through the gun's scope. Reloading and drawing take it away
-- from their eye, but working the bolt doesn't.
function GunState.canScope(gun: Gun, now: number): boolean
	local clip = GunState.getClip(gun, now)
	return gun.def.zoom ~= nil and (clip == nil or clip == "Fire")
end

function GunState.pack(gun: Gun, now: number): Packed
	advance(gun, now)
	local reload = gun.reload and table.clone(gun.reload)
	if reload then
		reload.startsAt -= now
	end
	return {
		loaded = gun.loaded,
		spare = gun.spare,
		readyIn = gun.readyAt - now,
		reload = reload,
		woundIn = if gun.spin and isSpinning(gun) then gun.spin.woundAt - now else nil,
		out = gun.out,
	}
end

function GunState.apply(gun: Gun, packed: Packed, now: number)
	-- Only ever later: the answer may be about the burst before this one.
	if gun.spin and packed.woundIn then
		gun.spin.woundAt = math.max(gun.spin.woundAt, now + packed.woundIn)
	else
		GunState.release(gun, now)
	end
	gun.loaded, gun.spare = packed.loaded, packed.spare
	gun.out = packed.out
	gun.readyAt = now + packed.readyIn
	gun.reload = packed.reload and table.clone(packed.reload)
	if gun.reload then
		gun.reload.startsAt += now
	end
end

return GunState

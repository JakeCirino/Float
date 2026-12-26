--!strict
-- Counts one gun's rounds and times its shots, reloads and drawing.
--
-- The server runs this to decide, and the player's machine runs the same thing so that
-- nobody waits for an answer. Each uses its own clock: pass `now` in seconds. If they
-- ever disagree, the server sends pack() and the player's machine takes it with apply().

local Config = require("./Config")

export type Reload = {
	startsAt: number, -- ahead of now while the gun still has to cycle or be drawn
	rounds: number, -- how many it will load
	loaded: number, -- how many of those are in the gun
	early: boolean, -- the gun wasn't empty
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
}
-- A gun with times counted from now, to send to a machine with another clock.
export type Packed = { loaded: number, spare: number, readyIn: number, reload: Reload? }

-- Frames rarely land on the moment a gun is ready. Up to this many seconds late, the next
-- shot is timed from that moment, or fast guns would lose part of a frame on every shot.
local CATCH_UP = 1 / 30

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

-- Returns whether a reload began. It waits for the gun to be ready first.
function GunState.startReload(gun: Gun, now: number): boolean
	advance(gun, now)
	local rounds = math.min(gun.def.magazine - gun.loaded, gun.spare)
	if gun.reload or rounds <= 0 then
		return false
	end
	local startsAt = math.max(now, gun.readyAt)
	gun.reload = { startsAt = startsAt, rounds = rounds, loaded = 0, early = gun.loaded > 0 }
	gun.readyAt = startsAt + GunState.reloadSeconds(gun.def, rounds)
	return true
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
	if now < gun.readyAt - early then
		return false
	end
	advance(gun, math.max(now, gun.readyAt))
	if gun.loaded <= 0 then
		return false
	end
	gun.loaded -= 1
	gun.shotAt = now
	local from = if now - gun.readyAt < CATCH_UP then gun.readyAt else now
	gun.readyAt = from + gun.def.cooldown
	gun.cooledAt = gun.readyAt
	if gun.loaded == 0 then
		GunState.startReload(gun, now)
	end
	return true
end

function GunState.draw(gun: Gun, now: number)
	gun.reload = nil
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

-- Cancels a reload. Rounds that had counted stay in the gun.
function GunState.putAway(gun: Gun, now: number)
	advance(gun, now)
	gun.reload = nil
	if gun.shotAt and now - gun.shotAt >= (gun.def.cycles or 0) then
		gun.shotAt = nil
	end
end

-- Returns the animation the gun should be showing and how many seconds into it. Fire
-- goes on after its clip is over, so check that.
function GunState.getClip(gun: Gun, now: number): (string?, number)
	local reload, def = gun.reload, gun.def.reload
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
	return { loaded = gun.loaded, spare = gun.spare, readyIn = gun.readyAt - now, reload = reload }
end

function GunState.apply(gun: Gun, packed: Packed, now: number)
	gun.loaded, gun.spare = packed.loaded, packed.spare
	gun.readyAt = now + packed.readyIn
	gun.reload = packed.reload and table.clone(packed.reload)
	if gun.reload then
		gun.reload.startsAt += now
	end
end

return GunState

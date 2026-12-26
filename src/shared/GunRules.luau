--!strict
-- The rules of guns that don't need Roblox.

local Config = require("./Config")

-- Seconds a shot may arrive early, since messages from a player don't arrive as evenly
-- as they were sent.
local EARLY_SECONDS = 0.1

local defsById: { [string]: Config.GunDef } = {}
for _, def in Config.Guns do
	defsById[def.id] = def
end

local GunRules = {}

-- What a pellet did, from least to most.
GunRules.Result = {
	Missed = 0, -- hit nothing
	Hit = 1, -- hit something it can't hurt
	Damaged = 2,
	Destroyed = 3,
}

-- Returns nil for anything that isn't a gun.
function GunRules.getDef(id: string): Config.GunDef?
	return defsById[id]
end

function GunRules.damagePerSecond(def: Config.GunDef): number
	return def.damage * def.pellets / def.cooldown
end

-- Checks a shot against the time the player can next shoot. Returns when they can
-- shoot after it, or nil if it is too soon. Shots that come early push the next one
-- back, so nobody can shoot faster than the cooldown for long.
function GunRules.tryShot(now: number, readyAt: number, cooldown: number): number?
	if now < readyAt - EARLY_SECONDS then
		return nil
	end
	return math.max(now, readyAt) + cooldown
end

return GunRules

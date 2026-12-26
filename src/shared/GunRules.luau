--!strict
-- The rules of guns that don't need Roblox.

local Config = require("./Config")
local GunState = require("./GunState")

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

-- The attribute on a player's raft that says they bought this gun.
function GunRules.boughtAttribute(id: string): string
	return `Gun_{id}`
end

-- What one shot does if every pellet hits.
function GunRules.damagePerShot(def: Config.GunDef): number
	return def.damage * def.pellets
end

-- Until the magazine is empty.
function GunRules.burstDamage(def: Config.GunDef): number
	return GunRules.damagePerShot(def) / def.cooldown
end

-- Per second, counting the reload after every magazine.
function GunRules.sustainedDamage(def: Config.GunDef): number
	local seconds = def.magazine * def.cooldown + GunState.reloadSeconds(def, def.magazine)
	return GunRules.damagePerShot(def) * def.magazine / seconds
end

return GunRules

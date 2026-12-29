--!strict
-- The rules of guns that don't need Roblox.

local Config = require("./Config")
local GunState = require("./GunState")

local defsById: { [string]: Config.GunDef } = {}
for _, def in Config.Guns do
	defsById[def.id] = def
end

local RAFT_BOUNCE = 0.2 -- the elasticity RaftPart gives every part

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

-- Whether it moves rafts instead of hurting them, and earns money for that.
function GunRules.isShover(def: Config.GunDef): boolean
	return def.ball ~= nil or def.harpoon ~= nil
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

function GunRules.ballMass(ball: Config.BallDef): number
	return ball.density * math.pi / 6 * ball.size ^ 3
end

-- Studs per second that a clean hit gives a raft of this weight, from the mass of both and how
-- much they bounce, which the engine averages.
function GunRules.push(ball: Config.BallDef, raftWeight: number): number
	local mass = GunRules.ballMass(ball)
	return (1 + (ball.bounce + RAFT_BOUNCE) / 2) * mass * ball.speed / (mass + raftWeight)
end

-- How hard a harpoon pulls on a raft of this weight.
function GunRules.pullForce(harpoon: Config.HarpoonDef, raftWeight: number): number
	return math.min(harpoon.pull, harpoon.limit * raftWeight)
end

-- Studs per second that a harpoon's pull would give a raft of this weight without any water.
function GunRules.pullSpeed(harpoon: Config.HarpoonDef, raftWeight: number): number
	return GunRules.pullForce(harpoon, raftWeight) * harpoon.pullSeconds / raftWeight
end

return GunRules

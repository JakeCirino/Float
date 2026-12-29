--!strict
-- The floatability score behind the rating players see: how much weight a part can carry on
-- top of its own before it goes under. Below 0 the part sinks and other parts
-- have to carry it. Add up the scores of a raft's parts to get the raft's.

local Config = require("./Config")

local WATER_DENSITY = 1 -- Roblox terrain water

local Floatability = {}

function Floatability.ofPart(def: Config.RaftPartDef): number
	local volume = def.size[1] * def.size[2] * def.size[3]
	if def.shape == "Cylinder" then
		volume *= math.pi / 4
	elseif def.shape == "Ball" then
		volume *= math.pi / 6
	end
	return volume * (WATER_DENSITY - def.density)
end

-- The density of the physical part. Hollow parts are made of thin boxes, which have less volume
-- than a solid block, so they are lighter for the part to carry as much as its score promises.
function Floatability.physicalDensity(def: Config.RaftPartDef): number
	if not def.colliders then
		return def.density
	end
	local volume = 0
	for _, collider in def.colliders do
		volume += collider.size[1] * collider.size[2] * collider.size[3]
	end
	return WATER_DENSITY - Floatability.ofPart(def) / volume
end

-- Turns one part's score into a word from Poor to Excellent.
function Floatability.rate(score: number): string
	local name = Config.FloatRatings[1].name
	for _, rating in Config.FloatRatings do
		if score >= rating.min then
			name = rating.name
		end
	end
	return name
end

return Floatability

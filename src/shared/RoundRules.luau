--!strict
-- The rules of a round that don't need Roblox: when building ends, how high the
-- water is, when the round is over, and who won.

local Config = require("./Config")

local RoundRules = {}

-- When the build phase ends once everyone is ready: soon, but never later than it would have.
function RoundRules.readyDeadline(endsAt: number, now: number): number
	return math.min(endsAt, now + Config.Round.AllReadySeconds)
end

-- How far the water has risen after this many seconds of flood. `depth` is how far
-- it rises in total.
function RoundRules.waterHeight(elapsed: number, depth: number): number
	return depth * math.clamp(elapsed / Config.Round.RiseSeconds, 0, 1)
end

-- Whether the flood can stop before time runs out. Someone playing alone keeps
-- going until they die, or there would be nothing to test.
function RoundRules.isDecided(started: number, alive: number): boolean
	return alive == 0 or RoundRules.isWon(started, alive)
end

-- Whether whoever is left won. Nobody wins alone.
function RoundRules.isWon(started: number, alive: number): boolean
	return started > 1 and alive == 1
end

-- Sums up a finished round from the names of whoever is still alive.
function RoundRules.describeResult(started: number, alive: { string }): string
	if #alive == 0 then
		return "Nobody survived"
	elseif #alive > 1 then
		return `Time's up: {#alive} players survived`
	elseif started > 1 then
		return `{alive[1]} wins!`
	end
	return `{alive[1]} survived`
end

return RoundRules

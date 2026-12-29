--!strict
-- What the simulator can't read from the game's code: how people play, and a few things only the
-- engine knows. Change them here, or for one run with --set Assume.<path>=<value>.
--
-- "Guess" means nobody has measured it. Trust a result more if it holds with these moved.

export type Skill = {
	name: string,
	aim: number, -- degrees a typical shot is off by, from the player and the bobbing deck
	firing: number, -- share of the time spent shooting, instead of looking around
	click: number, -- seconds lost between shots of guns that aren't automatic
	aimsAtFloats: number, -- how often they pick the part that holds the raft up, instead of any part
	secondsPerPart: number, -- to pick a part and place it
}

-- Guesses.
local Skills: { [string]: Skill } = {
	Low = { name = "Low", aim = 2.5, firing = 0.5, click = 0.1, aimsAtFloats = 0.1, secondsPerPart = 2.5 },
	Average = { name = "Average", aim = 1.5, firing = 0.65, click = 0.06, aimsAtFloats = 0.35, secondsPerPart = 1.8 },
	High = { name = "High", aim = 0.7, firing = 0.85, click = 0.02, aimsAtFloats = 0.8, secondsPerPart = 1.2 },
}

return {
	Skills = Skills,
	Mix = { Low = 0.3, Average = 0.5, High = 0.2 }, -- of the players in a round; guess

	BurstSeconds = 3, -- shooting before a pause to look around; guess
	ScopeHelp = 0.5, -- a scope divides `aim` by its zoom to this power; guess
	SecondsPerGun = 1.5, -- to buy one while building; guess

	ClimbSeconds = 2, -- in the water after being thrown off, until back on a raft; guess
	SwimSpeed = 14, -- studs per second; guess, a bit under the walking speed of 16
	BoardsOthers = 0.5, -- chance that someone whose raft is gone swims to another one; guess
	FallDegrees = 40, -- a raft that turns this far at once throws its player off; guess
	KnockedOff = 0.02, -- chance that a ball does, for each stud per second its hit is worth; guess

	-- Measured in Studio on 2026-12-28.
	PlayerMass = 13.86,
	EyeHeight = 4.4, -- studs above the feet

	-- Share of a ball's push, as GunRules.push works it out, that a raft really gets. Set so that a
	-- magazine pays what was measured in .kiro/specs/ball-launchers/design.md: tests/balance.luau
	-- compares them.
	ShovePower = 0.1,

	-- The same for the force of a harpoon's pull. Set so that rafts move as far as was measured in
	-- .kiro/specs/harpoon-gun/design.md: tests/balance.luau compares them.
	PullPower = 0.4,
	PullSeconds = 0.4, -- from when a harpoon is stuck until the player pulls; guess
}
